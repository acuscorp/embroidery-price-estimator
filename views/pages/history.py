from datetime import date
import json
import re
import sqlite3

import pandas as pd
import streamlit as st

from exports.pdf_export import build_quote_pdfs
from repositories.quote_repository import delete_quote, get_quote, list_quotes
from views.pages.quote import _start_new_quote


def _queue_quote_load(quote_id):
    quote = get_quote(quote_id)
    if not quote:
        st.session_state["history_error"] = (
            "La cotización seleccionada ya no existe."
        )
        return
    st.session_state.pending_quote_load = json.loads(quote["datos_json"])
    st.session_state.pending_quote_source = "history"
    st.session_state.pending_quote_metadata = {
        "folio": quote["folio"],
        "client_id": quote.get("client_id"),
        "cliente": quote["cliente"] or "",
        "telefono": quote["telefono"] or "",
        "correo": quote["correo"] or "",
        "estado": quote["estado"],
    }
    st.session_state.app_page = "Cotizador"


def _sync_history_date_range(min_date: date, max_date: date) -> tuple[date, date]:
    prev_bounds = st.session_state.get("history_date_bounds")
    existing = st.session_state.get("history_date_range")

    if isinstance(existing, (tuple, list)) and len(existing) in (1, 2):
        cur_start = existing[0]
        cur_end = existing[-1]
        if isinstance(cur_start, date) and isinstance(cur_end, date):
            if (
                isinstance(prev_bounds, tuple)
                and len(prev_bounds) == 2
                and cur_end == prev_bounds[1]
                and max_date > prev_bounds[1]
            ):
                cur_end = max_date
            if (
                isinstance(prev_bounds, tuple)
                and len(prev_bounds) == 2
                and cur_start == prev_bounds[0]
                and min_date < prev_bounds[0]
            ):
                cur_start = min_date
            cur_start = max(min_date, min(max_date, cur_start))
            cur_end = max(min_date, min(max_date, cur_end))
            if cur_start > cur_end:
                cur_start, cur_end = min_date, max_date
            st.session_state["history_date_range"] = (cur_start, cur_end)
        else:
            st.session_state["history_date_range"] = (min_date, max_date)
    else:
        st.session_state["history_date_range"] = (min_date, max_date)

    st.session_state["history_date_bounds"] = (min_date, max_date)
    return st.session_state["history_date_range"]


def render_history_page():
    history_error = st.session_state.pop("history_error", None)
    if history_error:
        st.error(history_error)
    history_notice = st.session_state.pop("history_notice", None)
    if history_notice:
        st.success(history_notice)

    st.header("Historial de cotizaciones")
    st.caption(
        "Busca por nombre, apellido o folio, filtra por fecha, descarga su PDF o elimina cotizaciones."
    )
    quotes = list_quotes()
    if not quotes:
        st.session_state.pop("history_date_range", None)
        st.session_state.pop("history_date_bounds", None)
        st.info("Todavía no hay cotizaciones guardadas.")
        return

    quote_dates = [
        date.fromisoformat(quote["fecha_cotizacion"][:10])
        for quote in quotes
        if quote.get("fecha_cotizacion")
    ]
    min_date = min(quote_dates) if quote_dates else date.today()
    max_date = max(quote_dates) if quote_dates else date.today()
    _sync_history_date_range(min_date, max_date)

    filter_cols = st.columns([2, 1])
    with filter_cols[0]:
        search = st.text_input(
            "Buscar por nombre, apellido o folio",
            placeholder="Escribe el nombre o folio",
            key="history_search",
        ).strip().casefold()
    with filter_cols[1]:
        date_range = st.date_input(
            "Rango de fecha de cotización",
            min_value=min_date,
            max_value=max_date,
            key="history_date_range",
        )
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_date, end_date = date_range
    elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
        start_date = end_date = date_range[0]
    else:
        start_date = end_date = date_range

    filtered = []
    for quote in quotes:
        quote_date = date.fromisoformat(quote["fecha_cotizacion"][:10])
        searchable = (
            f"{quote.get('cliente') or ''} {quote.get('folio') or ''}".casefold()
        )
        if start_date <= quote_date <= end_date and (
            not search or search in searchable
        ):
            filtered.append(quote)

    st.caption(f"{len(filtered)} cotización(es) encontrada(s)")
    if not filtered:
        st.info("No se encontraron cotizaciones con esos filtros.")
        return

    quote_ids = {quote["id"] for quote in filtered}
    if st.session_state.get("history_quote_id") not in quote_ids:
        st.session_state["history_quote_id"] = filtered[0]["id"]
    display_df = pd.DataFrame(filtered)
    display_df["modalidad"] = display_df.get(
        "modalidad_cotizacion", pd.Series(["detallada"] * len(display_df))
    ).map(lambda m: "Rápida" if str(m) == "rapida" else "Detallada")
    display_df["costo_real"] = display_df.get(
        "estado_costo_real", pd.Series(["completo"] * len(display_df))
    ).map(lambda s: "Pendiente" if str(s) == "pendiente" else "Completo")
    display = display_df[[
        "id",
        "folio",
        "cliente",
        "modalidad",
        "costo_real",
        "estado",
        "fecha_cotizacion",
        "fecha_entrega",
        "precio_unitario",
        "precio_total",
    ]].copy()
    for column in ("precio_unitario", "precio_total"):
        display[column] = display[column].map(
            lambda value: f"${value:,.2f}" if pd.notna(value) else ""
        )
    st.dataframe(display, width="stretch", hide_index=True)

    quote_id = st.selectbox(
        "Seleccionar cotización",
        options=[quote["id"] for quote in filtered],
        format_func=lambda selected_id: next(
            (
                f'{quote["folio"]} — {quote["cliente"] or "Sin cliente"} '
                f'[{"Rápida" if quote.get("modalidad_cotizacion") == "rapida" else "Detallada"} · '
                f'Costo real: {"Pendiente" if quote.get("estado_costo_real") == "pendiente" else "Completo"}] '
                f'({quote["estado"]})'
            )
            for quote in filtered
            if quote["id"] == selected_id
        ),
        key="history_quote_id",
    )

    selected_full = get_quote(quote_id)
    selected_folio = (
        selected_full["folio"]
        if selected_full
        else next(
            (q["folio"] for q in filtered if q["id"] == quote_id),
            "cotizacion",
        )
    )
    safe_folio = (
        re.sub(r"[^A-Za-z0-9_-]+", "_", selected_folio).strip("_")
        or "cotizacion"
    )

    action_cols = st.columns([1.2, 1.2, 1.2, 1.4])
    action_cols[0].button(
        "Abrir en Cotizador",
        width="stretch",
        type="primary",
        on_click=_queue_quote_load,
        args=(quote_id,),
    )

    if selected_full and selected_full.get("datos_json"):
        try:
            saved_snapshot = json.loads(selected_full["datos_json"])
            saved_snapshot.setdefault("folio", selected_full["folio"])
            saved_snapshot.setdefault(
                "fecha_cotizacion", selected_full.get("fecha_cotizacion")
            )
            client_pdf, internal_pdf = build_quote_pdfs(saved_snapshot)
        except (ValueError, KeyError, TypeError) as error:
            action_cols[1].warning(f"PDF no disponible: {error}")
        else:
            action_cols[1].download_button(
                "PDF para cliente",
                data=client_pdf,
                file_name=f"cotizacion_{safe_folio}_cliente.pdf",
                mime="application/pdf",
                width="stretch",
                key=f"history_client_pdf_{quote_id}",
            )
            action_cols[2].download_button(
                "PDF interno",
                data=internal_pdf,
                file_name=f"cotizacion_{safe_folio}_interna.pdf",
                mime="application/pdf",
                width="stretch",
                key=f"history_internal_pdf_{quote_id}",
            )

    with action_cols[3]:
        confirm_delete = st.checkbox(
            "Confirmo eliminar esta cotización",
            key=f"confirm_delete_quote_{quote_id}",
        )
        if st.button(
            "Eliminar cotización",
            width="stretch",
            disabled=not confirm_delete,
            key=f"delete_quote_btn_{quote_id}",
        ):
            try:
                delete_quote(quote_id)
            except (ValueError, sqlite3.Error) as error:
                st.session_state["history_error"] = (
                    f"No se pudo eliminar la cotización: {error}"
                )
            else:
                st.session_state.pop(f"confirm_delete_quote_{quote_id}", None)
                if st.session_state.get("quote_folio") == selected_folio:
                    _start_new_quote()
                st.session_state["history_notice"] = (
                    f"Cotización {selected_folio} eliminada."
                )
            st.rerun()

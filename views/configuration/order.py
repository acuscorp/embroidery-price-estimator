from datetime import datetime
import sqlite3

import streamlit as st

from repositories.client_repository import (
    client_display_name,
    create_client,
    get_client,
    list_clients,
)
from views.configuration.state import ensure_configuration_state

MANUAL_CLIENT_OPTION = "manual"

CLIENT_STATE_DEFAULTS = {
    "quote_cliente_nombres": "",
    "quote_cliente_apellidos": "",
    "quote_cliente_empresa": "",
    "quote_telefono": "",
    "quote_correo": "",
    "quote_cliente_direccion": "",
    "quote_cliente_notas": "",
}


def get_machine_config():
    ensure_configuration_state()
    return {
        "heads": st.session_state.heads,
        "machine_heads_note": st.session_state.machine_heads_note,
    }


def render_machine_config():
    st.header("Configuración predeterminada de máquina")
    st.caption(
        "Valores predeterminados de tu bordadora para nuevas cotizaciones "
        "(puedes ajustarlos por diseño o por cotización cuando lo necesites)."
    )
    cols = st.columns(2)
    with cols[0]:
        st.number_input(
            "Cabezales predeterminados",
            min_value=1,
            max_value=30,
            step=1,
            key="heads",
        )
    with cols[1]:
        st.checkbox(
            "Los cabezales trabajan simultáneamente por defecto",
            key="machine_heads_note",
        )
    st.caption(
        "Si un pedido o prenda especial requiere trabajar con un solo cabezal o "
        "sin simultaneidad, podrás indicarlo directamente en la cotización."
    )
    return get_machine_config()


def _client_option_label(client):
    label = client_display_name(client)
    if client.get("telefono"):
        label += f" · {client['telefono']}"
    if not client["activo"]:
        label += " (Archivado)"
    return label


def _populate_client_fields_from_record(client):
    st.session_state["quote_cliente_nombres"] = client.get("nombres", "") or ""
    st.session_state["quote_cliente_apellidos"] = (
        client.get("apellidos", "") or ""
    )
    st.session_state["quote_cliente_empresa"] = client.get("empresa", "") or ""
    st.session_state["quote_telefono"] = client.get("telefono", "") or ""
    st.session_state["quote_correo"] = client.get("correo", "") or ""
    st.session_state["quote_cliente_direccion"] = (
        client.get("direccion", "") or ""
    )
    st.session_state["quote_cliente_notas"] = client.get("notas", "") or ""
    st.session_state["quote_cliente"] = client_display_name(client)


def _compose_manual_display_name(nombres, apellidos, empresa):
    person_name = " ".join(
        part.strip()
        for part in (nombres or "", apellidos or "")
        if part and part.strip()
    )
    comp = (empresa or "").strip()
    if person_name and comp:
        return f"{person_name} — {comp}"
    return person_name or comp


def _on_client_selected():
    selected_id = st.session_state["quote_client_selector"]
    if selected_id == MANUAL_CLIENT_OPTION:
        st.session_state["quote_client_id"] = None
        for key, default in CLIENT_STATE_DEFAULTS.items():
            st.session_state[key] = default
        st.session_state["quote_cliente"] = ""
        return

    selected_client = get_client(selected_id)
    if selected_client is None:
        raise ValueError("La ficha seleccionada ya no está disponible.")
    st.session_state["quote_client_id"] = selected_client["id"]
    _populate_client_fields_from_record(selected_client)


def _register_client_from_quote():
    nombres = st.session_state.get("quote_cliente_nombres", "").strip()
    apellidos = st.session_state.get("quote_cliente_apellidos", "").strip()
    empresa = st.session_state.get("quote_cliente_empresa", "").strip()
    if not nombres and not empresa:
        st.session_state["quote_client_error"] = (
            "Captura al menos el nombre del cliente o el nombre de la empresa."
        )
        return
    payload = {
        "nombres": nombres,
        "apellidos": apellidos,
        "empresa": empresa,
        "telefono": st.session_state.get("quote_telefono", "").strip(),
        "correo": st.session_state.get("quote_correo", "").strip(),
        "direccion": st.session_state.get(
            "quote_cliente_direccion", ""
        ).strip(),
        "notas": st.session_state.get("quote_cliente_notas", "").strip(),
    }
    try:
        new_id = create_client(payload)
    except sqlite3.Error as error:
        st.session_state["quote_client_error"] = (
            f"No se pudo registrar el cliente: {error}"
        )
    else:
        st.session_state["quote_client_id"] = new_id
        st.session_state["quote_client_selector"] = new_id
        st.session_state.pop("quote_client_error", None)
        st.session_state["quote_client_success"] = (
            "Cliente registrado en el catálogo y vinculado a esta cotización."
        )


def render_order_config(
    default_heads=2,
    default_simultaneous=True,
    default_apply_vat=False,
    default_vat_rate=16.0,
):
    st.header("Cliente, entrega y condiciones del pedido")
    if "quote_client_error" in st.session_state:
        st.error(st.session_state.pop("quote_client_error"))
    if "quote_client_success" in st.session_state:
        st.success(st.session_state.pop("quote_client_success"))

    # Migración suave si había texto previo en quote_cliente sin nombres/apellidos
    legacy_full = str(st.session_state.get("quote_cliente", "") or "").strip()
    for key, default in CLIENT_STATE_DEFAULTS.items():
        st.session_state.setdefault(key, default)
    if (
        legacy_full
        and not st.session_state["quote_cliente_nombres"].strip()
        and not st.session_state["quote_cliente_apellidos"].strip()
        and not st.session_state["quote_cliente_empresa"].strip()
    ):
        parts = legacy_full.split(None, 1)
        st.session_state["quote_cliente_nombres"] = parts[0]
        st.session_state["quote_cliente_apellidos"] = (
            parts[1] if len(parts) > 1 else ""
        )

    current_client_id = st.session_state.get("quote_client_id")
    clients = list_clients()
    selected_client = (
        get_client(current_client_id) if current_client_id is not None else None
    )
    if current_client_id is not None and selected_client is None:
        st.session_state["quote_client_id"] = None
    if selected_client and all(
        client["id"] != current_client_id for client in clients
    ):
        clients.append(selected_client)

    client_options = [MANUAL_CLIENT_OPTION] + [
        client["id"] for client in clients
    ]
    selected_option = (
        current_client_id
        if current_client_id in client_options
        else MANUAL_CLIENT_OPTION
    )
    st.session_state["quote_client_selector"] = selected_option
    if selected_client:
        _populate_client_fields_from_record(selected_client)

    cols = st.columns(2)
    with cols[0]:
        folio = st.text_input(
            "Folio",
            key="quote_folio",
            disabled=True,
        )
        if not folio:
            st.caption("Se genera automáticamente al guardar.")
    with cols[1]:
        status_options = ["Borrador", "Enviada", "Aprobada", "Cancelada"]
        current_status = st.session_state.get("quote_estado", "Borrador")
        if current_status not in status_options:
            current_status = "Borrador"
        status = st.selectbox(
            "Estado",
            status_options,
            index=status_options.index(current_status),
            key="quote_estado",
        )

    client_id = st.selectbox(
        "Ficha de cliente",
        options=client_options,
        format_func=lambda option: (
            "Nuevo cliente / Captura manual"
            if option == MANUAL_CLIENT_OPTION
            else next(
                _client_option_label(client)
                for client in clients
                if client["id"] == option
            )
        ),
        key="quote_client_selector",
        on_change=_on_client_selected,
        help="Selecciona un cliente registrado escribiendo para buscar, o deja 'Nuevo cliente / Captura manual' para llenar todos sus datos aquí mismo.",
    )
    selected_client = (
        next((client for client in clients if client["id"] == client_id), None)
        if client_id != MANUAL_CLIENT_OPTION
        else None
    )
    is_locked = selected_client is not None

    name_cols = st.columns(3)
    with name_cols[0]:
        nombres = st.text_input(
            "Nombre(s)",
            key="quote_cliente_nombres",
            disabled=is_locked,
            placeholder="Ej. Eulalia",
        )
    with name_cols[1]:
        apellidos = st.text_input(
            "Apellidos",
            key="quote_cliente_apellidos",
            disabled=is_locked,
            placeholder="Ej. González",
        )
    with name_cols[2]:
        empresa = st.text_input(
            "Empresa / Negocio (opcional)",
            key="quote_cliente_empresa",
            disabled=is_locked,
            placeholder="Nombre comercial o institución",
        )

    contact_cols = st.columns(2)
    with contact_cols[0]:
        phone = st.text_input(
            "Teléfono / WhatsApp",
            key="quote_telefono",
            disabled=is_locked,
            placeholder="Ej. 351 000 0000",
        )
    with contact_cols[1]:
        email = st.text_input(
            "Correo electrónico",
            key="quote_correo",
            disabled=is_locked,
            placeholder="cliente@correo.com",
        )

    extra_client_cols = st.columns(2)
    with extra_client_cols[0]:
        direccion = st.text_area(
            "Dirección de entrega (opcional)",
            key="quote_cliente_direccion",
            disabled=is_locked,
            height=68,
            placeholder="Calle, número, colonia, ciudad o punto de entrega",
        )
    with extra_client_cols[1]:
        notas_cliente = st.text_area(
            "Notas del cliente (opcional)",
            key="quote_cliente_notas",
            disabled=is_locked,
            height=68,
            placeholder="Referencias, preferencias o detalles del cliente",
        )

    st.session_state.setdefault("quote_auto_register_client", True)
    auto_register_client = False
    if is_locked:
        st.caption(
            "Datos tomados de la ficha registrada. Para editar la ficha permanente, "
            "usa la sección 'Clientes' del menú lateral."
        )
    else:
        reg_cols = st.columns([3, 2])
        with reg_cols[0]:
            auto_register_client = st.checkbox(
                "Registrar este nuevo cliente en el catálogo al guardar la cotización",
                key="quote_auto_register_client",
            )
        with reg_cols[1]:
            st.button(
                "Guardar ficha de cliente ahora",
                on_click=_register_client_from_quote,
                disabled=not (nombres.strip() or empresa.strip()),
                use_container_width=True,
                key="register_client_inline_btn",
            )

    display_name = (
        client_display_name(selected_client)
        if selected_client
        else _compose_manual_display_name(nombres, apellidos, empresa)
    )
    st.session_state["quote_cliente"] = display_name

    st.session_state.setdefault("quote_heads", int(default_heads))
    st.session_state.setdefault(
        "quote_machine_heads_note", bool(default_simultaneous)
    )
    st.session_state.setdefault("quote_order_manual_out_minutes", 0.0)
    st.session_state.setdefault("quote_apply_vat", bool(default_apply_vat))
    st.session_state.setdefault("quote_vat_rate_pct", float(default_vat_rate))

    op_cols = st.columns(4)
    with op_cols[0]:
        today = datetime.now().date()
        existing_delivery = st.session_state.get("delivery_date", today)
        min_date = min(today, existing_delivery)
        delivery_date = st.date_input(
            "Fecha estimada de entrega",
            value=existing_delivery,
            min_value=min_date,
            key="delivery_date",
        )
    with op_cols[1]:
        order_manual_out_minutes = st.number_input(
            "Trabajo manual general del pedido fuera de ciclo (min)",
            min_value=0.0,
            step=1.0,
            format="%.2f",
            key="quote_order_manual_out_minutes",
            help="Tiempo manual dedicado a todo el pedido con la máquina detenida (ej. 15 min globales de preparación/empaque).",
        )
    with op_cols[2]:
        apply_vat = st.checkbox(
            "Agregar IVA a esta cotización",
            key="quote_apply_vat",
        )
    with op_cols[3]:
        vat_rate_pct = st.number_input(
            "Tasa IVA (%)",
            min_value=0.0,
            max_value=100.0,
            step=1.0,
            format="%.2f",
            disabled=not apply_vat,
            key="quote_vat_rate_pct",
        )

    client_snapshot = {
        "id": selected_client["id"] if selected_client else None,
        "nombres": (
            selected_client["nombres"] if selected_client else nombres.strip()
        ),
        "apellidos": (
            selected_client["apellidos"]
            if selected_client
            else apellidos.strip()
        ),
        "empresa": (
            selected_client["empresa"] if selected_client else empresa.strip()
        ),
        "telefono": (
            selected_client["telefono"] if selected_client else phone.strip()
        ),
        "correo": (
            selected_client["correo"] if selected_client else email.strip()
        ),
        "direccion": (
            selected_client["direccion"]
            if selected_client
            else direccion.strip()
        ),
        "notas": (
            selected_client["notas"]
            if selected_client
            else notas_cliente.strip()
        ),
    }

    return {
        "quote_folio": folio,
        "client_name": display_name,
        "quote_status": status,
        "client_phone": client_snapshot["telefono"],
        "client_email": client_snapshot["correo"],
        "client_address": client_snapshot["direccion"],
        "client_notes": client_snapshot["notas"],
        "client_snapshot": client_snapshot,
        "client_id": selected_client["id"] if selected_client else None,
        "auto_register_client": bool(auto_register_client and not is_locked),
        "heads": int(st.session_state["quote_heads"]),
        "machine_heads_note": bool(st.session_state["quote_machine_heads_note"]),
        "order_manual_out_minutes": float(order_manual_out_minutes),
        "apply_vat": bool(apply_vat),
        "vat_rate_pct": float(vat_rate_pct),
        "delivery_date": delivery_date,
    }

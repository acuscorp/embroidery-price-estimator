import sqlite3

import streamlit as st

from views.configuration.financial import render_financial_config
from views.configuration.margin import render_general_margin_and_volume_config
from views.configuration.materials import render_material_config
from views.configuration.order import render_machine_config
from views.configuration.state import (
    ensure_configuration_state,
    persist_configuration_state,
)


def render_catalogs_and_tax_config():
    st.header("Categorías, costos directos frecuentes e impuestos (IVA)")
    col_cat, col_ext = st.columns(2)
    with col_cat:
        st.subheader("Categorías de diseños")
        st.caption("Agrega o edita categorías sin tocar el código (ej. 3000 — Uniformes).")
        edited_cats = st.data_editor(
            st.session_state.cfg_design_categories,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Código": st.column_config.TextColumn("Código", required=True),
                "Categoría": st.column_config.TextColumn("Categoría", required=True),
            },
            key="cfg_design_categories_editor",
        )
        st.session_state.cfg_design_categories = edited_cats

    with col_ext:
        st.subheader("Plantilla de otros costos directos")
        st.caption("Conceptos iniciales sugeridos al abrir una nueva cotización.")
        edited_templates = st.data_editor(
            st.session_state.cfg_direct_cost_templates,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Concepto": st.column_config.TextColumn("Concepto", required=True),
                "Importe sugerido ($)": st.column_config.NumberColumn(
                    "Importe sugerido ($)", min_value=0.0, step=10.0, format="$%.2f"
                ),
            },
            key="cfg_direct_cost_templates_editor",
        )
        st.session_state.cfg_direct_cost_templates = edited_templates

    tax_cols = st.columns(3)
    with tax_cols[0]:
        st.number_input(
            "Porcentaje de IVA (%)",
            min_value=0.0,
            max_value=100.0,
            step=1.0,
            format="%.2f",
            key="vat_rate_pct",
        )
    with tax_cols[1]:
        st.checkbox(
            "Activar IVA por defecto en nuevas cotizaciones",
            key="apply_vat_default",
        )
    with tax_cols[2]:
        st.text_input(
            "Leyenda comercial al pie del PDF",
            key="quote_footer_note",
        )


def render_configuration_page():
    ensure_configuration_state()
    st.header("Configuración General del Taller")
    st.caption(
        "Edita y guarda en la base SQLite todos los parámetros del negocio. "
        "Cada cotización nueva toma una copia de estos valores y cada cotización "
        "guardada conserva su propio snapshot histórico."
    )
    render_financial_config()
    st.divider()
    render_material_config()
    st.divider()
    render_machine_config()
    st.divider()
    render_general_margin_and_volume_config()
    st.divider()
    render_catalogs_and_tax_config()
    st.divider()
    if st.button("Guardar configuración en base de datos", type="primary", use_container_width=True):
        try:
            persist_configuration_state()
        except (TypeError, ValueError, sqlite3.Error) as error:
            st.error(f"No se pudo guardar la configuración: {error}")
        else:
            st.success("Configuración general guardada en SQLite (cotizaciones.db).")

import pandas as pd
import streamlit as st

from repositories.configuration_repository import DEFAULT_CONFIGURATION
from services.quote_calculations import calculate_direct_costs


DEFAULT_EXTRAS = [
    {
        "Concepto": row["Concepto"],
        "Activo": False,
        "Importe ($)": float(row.get("Importe sugerido ($)", 0.0) or 0.0),
    }
    for row in DEFAULT_CONFIGURATION["direct_cost_templates"]
]


def build_initial_quote_extras(templates):
    rows = []
    for row in (templates or DEFAULT_CONFIGURATION["direct_cost_templates"]):
        concept = str(row.get("Concepto", "")).strip()
        if not concept:
            continue
        if "digitaliz" in concept.casefold() or "ponchado" in concept.casefold():
            continue
        suggested = float(row.get("Importe sugerido ($)", 0.0) or 0.0)
        rows.append({
            "Concepto": concept,
            "Activo": False,
            "Importe ($)": suggested,
        })
    return pd.DataFrame(rows, columns=["Concepto", "Activo", "Importe ($)"])


def get_direct_cost_config(templates=None):
    if "quote_extras" not in st.session_state:
        st.session_state.quote_extras = build_initial_quote_extras(templates)
    return st.session_state.quote_extras, calculate_direct_costs(
        st.session_state.quote_extras
    )


def render_direct_cost_config(templates=None):
    st.header("Otros costos directos del pedido")
    st.caption(
        "Importes totales opcionales por categoría, como empaque especial, envío "
        "o proceso externo. Se agregan aparte al cliente y se incluyen en el "
        "costo real interno. El ponchado se captura por separado en cada diseño."
    )
    extras, _ = get_direct_cost_config(templates)
    extras = st.data_editor(
        extras,
        num_rows="dynamic",
        width="stretch",
        column_config={
            "Concepto": st.column_config.TextColumn("Concepto", required=True),
            "Activo": st.column_config.CheckboxColumn("Activo", default=False),
            "Importe ($)": st.column_config.NumberColumn(
                "Importe ($)", min_value=0.0, step=10.0, format="$%.2f"
            ),
        },
        key="quote_extras_editor",
    )
    st.session_state.quote_extras = extras
    return get_direct_cost_config(templates)

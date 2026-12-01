import pandas as pd
import streamlit as st

from repositories.configuration_repository import DATA_STATUS_OPTIONS
from services.quote_calculations import calculate_design_materials
from views.configuration.state import ensure_configuration_state


def get_material_config():
    ensure_configuration_state()
    return st.session_state.materials.drop(
        columns=["Consumo por pieza"], errors="ignore"
    )


def render_material_config():
    st.header("Materiales directos y parámetros de corte/merma")
    st.write(
        "Configura precios, presentaciones de compra, unidades y mermas base. "
        "Puedes agregar, desactivar o editar materiales y definir la holgura "
        "sugerida para el corte de pellón."
    )
    ensure_configuration_state()
    units = st.session_state.get(
        "material_units",
        ["m", "cm²", "m²", "pieza", "ml", "g", "unidad"],
    )
    materials = get_material_config()
    materials = st.data_editor(
        materials,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Material": st.column_config.TextColumn("Material", required=True),
            "Activo": st.column_config.CheckboxColumn("Activo", default=True),
            "Precio presentación ($)": st.column_config.NumberColumn(
                "Precio presentación ($)", min_value=0.0, step=1.0, format="$%.2f"
            ),
            "Contenido presentación": st.column_config.NumberColumn(
                "Contenido total presentación",
                min_value=0.0,
                step=1.0,
                format="%.2f",
            ),
            "Unidad": st.column_config.SelectboxColumn(
                "Unidad",
                options=units,
                default=units[0],
                required=True,
            ),
            "Merma (%)": st.column_config.NumberColumn(
                "Merma catálogo (%)",
                min_value=0.0,
                max_value=200.0,
                step=0.5,
                format="%.2f",
            ),
            "Estado": st.column_config.SelectboxColumn(
                "Estado",
                options=DATA_STATUS_OPTIONS,
                default="Confirmado",
                required=True,
            ),
            "Detalle presentación": st.column_config.TextColumn(
                "Referencia presentación (ej. 144 × 200 m)"
            ),
        },
        key="materials_editor",
    )
    st.session_state.materials = materials

    param_cols = st.columns(3)
    with param_cols[0]:
        st.number_input(
            "Holgura sugerida de pellón por lado (cm)",
            min_value=0.0,
            max_value=50.0,
            step=0.5,
            format="%.2f",
            key="backing_margin_cm_per_side",
            help="Se suma arriba, abajo, izquierda y derecha al tamaño del diseño para sugerir el corte del pellón.",
        )
    with param_cols[1]:
        st.number_input(
            "Merma sugerida de hilo Wilcom (%)",
            min_value=0.0,
            max_value=100.0,
            step=0.5,
            format="%.2f",
            key="thread_waste_pct_default",
            help="Porcentaje adicional opcional sobre 'Total thread' y 'Total bobbin' de Wilcom por colas/enhebrado.",
        )
    with param_cols[2]:
        st.text_input(
            "Unidades disponibles (separadas por coma)",
            key="cfg_material_units_text",
            help="Ejemplo: m, cm², m², pieza, ml, g, unidad",
        )

    with st.expander("Calculadora auxiliar de presentaciones compuestas (bobinas / rollos de pellón)"):
        calc_cols = st.columns(2)
        with calc_cols[0]:
            st.markdown("**Cajas o paquetes (ej. bobinas)**")
            pkg_qty = st.number_input(
                "Cantidad de piezas/bobinas", min_value=1, value=144, step=1,
                key="aux_pkg_qty",
            )
            pkg_unit_len = st.number_input(
                "Contenido por pieza (m / u)", min_value=0.0, value=200.0, step=10.0,
                key="aux_pkg_len",
            )
            st.caption(
                f"Contenido total a capturar: **{pkg_qty * pkg_unit_len:,.2f}**"
            )
        with calc_cols[1]:
            st.markdown("**Rollo por dimensiones (ej. pellón)**")
            roll_len_m = st.number_input(
                "Largo del rollo (m)", min_value=0.0, value=100.0, step=1.0,
                key="aux_roll_len_m",
            )
            roll_wid_m = st.number_input(
                "Ancho del rollo (m)", min_value=0.0, value=1.4, step=0.1,
                key="aux_roll_wid_m",
            )
            area_m2 = roll_len_m * roll_wid_m
            area_cm2 = area_m2 * 10000.0
            st.caption(
                f"Área total: **{area_cm2:,.0f} cm²** ({area_m2:,.2f} m²)"
            )

    return materials


def render_design_materials(item, materials, prefix):
    existing = {
        str(row.get("Material", "")).strip(): float(row.get("Consumo por pieza", 0.0) or 0.0)
        for row in item.get("materiales", [])
        if str(row.get("Material", "")).strip()
    }
    rows = []
    seen = set()
    for _, row in materials.iterrows():
        mat_name = str(row.get("Material", "")).strip()
        if not mat_name or mat_name in seen:
            continue
        seen.add(mat_name)
        rows.append({
            "Material": mat_name,
            "Consumo por pieza": existing.get(mat_name, 0.0),
        })
    for mat_name, value in existing.items():
        if mat_name not in seen and value > 0:
            rows.append({"Material": mat_name, "Consumo por pieza": value})

    consumption = pd.DataFrame(rows, columns=["Material", "Consumo por pieza"])
    st.caption(
        "Consumo por pieza de este diseño (si capturas hilo de Wilcom o corte de "
        "pellón arriba, se actualizan aquí automáticamente; también puedes "
        "ajustar cualquier otro material)."
    )
    consumption = st.data_editor(
        consumption,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Material": st.column_config.TextColumn(disabled=True),
            "Consumo por pieza": st.column_config.NumberColumn(
                min_value=0.0, step=0.01, format="%.2f", required=True
            ),
        },
        key=prefix + "materials_editor",
    )
    item["materiales"] = consumption.to_dict(orient="records")
    details, total = calculate_design_materials(
        materials, item["materiales"], item["cantidad"]
    )
    if not details.empty:
        st.dataframe(
            details,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Costo por unidad ($)": st.column_config.NumberColumn(
                    format="$%.6f"
                ),
                "Costo total ($)": st.column_config.NumberColumn(
                    format="$%.4f"
                ),
            },
        )
    return details, total

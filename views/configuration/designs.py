import sqlite3
from typing import List
from uuid import uuid4

import pandas as pd
import streamlit as st

from models.designs import DesignQuoteLine
from repositories.configuration_repository import get_design_categories
from repositories.design_repository import (
    create_category,
    create_design,
    create_subcategory,
    design_code,
    get_design,
    list_designs,
    list_subcategories,
)
from services.quote_calculations import (
    calculate_backing_consumption_cm2,
    format_hms,
    hms_to_minutes,
    minutes_to_hms,
    resolve_embroidery_run_minutes,
    suggest_backing_cut_dimensions,
    sync_design_technical_materials,
)
from views.configuration.materials import render_design_materials


def _create_quote_subcategory(prefix):
    name = st.session_state.get(prefix + "new_subcategory_name", "").strip()
    try:
        subcategory_id = create_subcategory(name)
    except (ValueError, sqlite3.Error) as error:
        st.session_state["design_catalog_error"] = str(error)
    else:
        st.session_state[prefix + "subcategory_id"] = subcategory_id
        st.session_state[prefix + "new_subcategory_name"] = ""
        st.session_state.pop("design_catalog_error", None)


def _use_general_subcategory(prefix):
    existing = next(
        (
            sub["id"]
            for sub in list_subcategories()
            if sub["nombre"].strip().casefold() == "general"
        ),
        None,
    )
    if existing is None:
        try:
            existing = create_subcategory("General")
        except (ValueError, sqlite3.Error) as error:
            st.session_state["design_catalog_error"] = str(error)
            return
    st.session_state[prefix + "subcategory_id"] = existing
    st.session_state.pop("design_catalog_error", None)


def _create_quote_category(prefix):
    name = st.session_state.get(prefix + "new_category_name", "").strip()
    try:
        category_id = create_category(name)
    except (ValueError, sqlite3.Error) as error:
        st.session_state["design_catalog_error"] = str(error)
    else:
        st.session_state[prefix + "category"] = category_id
        st.session_state[prefix + "new_category_name"] = ""
        st.session_state.pop("design_catalog_error", None)


def _save_design_to_catalog(prefix, category_id, subcategory_id, name):
    wilcom_min = hms_to_minutes(
        st.session_state.get(prefix + "wilcom_hours", 0),
        st.session_state.get(prefix + "wilcom_minutes", 0),
        st.session_state.get(prefix + "wilcom_seconds", 0),
    )
    real_min = hms_to_minutes(
        st.session_state.get(prefix + "real_hours", 0),
        st.session_state.get(prefix + "real_minutes", 0),
        st.session_state.get(prefix + "real_seconds", 0),
    )
    effective_run_min = real_min if real_min > 0 else wilcom_min
    configuration = {
        "ancho_cm": st.session_state[prefix + "width_cm"],
        "alto_cm": st.session_state[prefix + "height_cm"],
        "bordado_minutos": effective_run_min,
        "wilcom_horas": int(st.session_state.get(prefix + "wilcom_hours", 0)),
        "wilcom_minutos": int(st.session_state.get(prefix + "wilcom_minutes", 0)),
        "wilcom_segundos": int(st.session_state.get(prefix + "wilcom_seconds", 0)),
        "real_horas": int(st.session_state.get(prefix + "real_hours", 0)),
        "real_minutos": int(st.session_state.get(prefix + "real_minutes", 0)),
        "real_segundos": int(st.session_state.get(prefix + "real_seconds", 0)),
        "preparacion_minutos": st.session_state[prefix + "setup_minutes"],
        "minutos_adicionales": st.session_state.get(prefix + "extra_minutes", 0.0),
        "manual_fuera_pieza_min": st.session_state.get(
            prefix + "piece_manual_minutes", 0.0
        ),
        "manual_dentro_ciclo_min": st.session_state.get(
            prefix + "in_cycle_minutes", 0.0
        ),
        "puntadas": int(st.session_state.get(prefix + "stitches", 0)),
        "colores": int(st.session_state.get(prefix + "colors", 1)),
        "paradas": int(st.session_state.get(prefix + "stops", 1)),
        "cortes": int(st.session_state.get(prefix + "trims", 0)),
        "cambios_color": int(st.session_state.get(prefix + "color_changes", 0)),
        "formato_maquina": st.session_state.get(prefix + "machine_format", ""),
        "archivo_origen": st.session_state.get(prefix + "source_filename", ""),
        "hilo_superior_m": float(st.session_state.get(prefix + "top_thread_m", 0.0)),
        "hilo_bobina_m": float(st.session_state.get(prefix + "bobbin_thread_m", 0.0)),
        "merma_hilo_pct": float(
            st.session_state.get(prefix + "thread_waste_pct", 0.0)
        ),
        "pellon_usar_corte": bool(
            st.session_state.get(prefix + "use_backing_cut", True)
        ),
        "pellon_modo_corte": st.session_state.get(
            prefix + "backing_cut_mode", "sugerido"
        ),
        "pellon_ancho_corte_cm": float(
            st.session_state.get(prefix + "backing_cut_w", 0.0)
        ),
        "pellon_alto_corte_cm": float(
            st.session_state.get(prefix + "backing_cut_h", 0.0)
        ),
        "pellon_capas": int(st.session_state.get(prefix + "backing_layers", 1)),
        "pellon_merma_pct": float(
            st.session_state.get(prefix + "backing_waste_pct", 0.0)
        ),
        "materiales": st.session_state.get(
            prefix + "materials_editor", pd.DataFrame()
        ).to_dict(orient="records"),
    }
    try:
        catalog_id = create_design(
            category_id, subcategory_id, name, configuration
        )
    except (ValueError, sqlite3.Error) as error:
        st.session_state["design_catalog_error"] = str(error)
    else:
        st.session_state[prefix + "catalog_id"] = catalog_id
        st.session_state.pop("design_catalog_error", None)


def _on_quote_design_selected(prefix):
    design_id = st.session_state.get(prefix + "catalog_id")
    if design_id is None:
        return
    design = get_design(design_id)
    if design is None:
        raise ValueError("El diseño seleccionado ya no está disponible.")
    cfg = design["configuracion"]
    w_cm = float(cfg.get("ancho_cm", 0.0))
    h_cm = float(cfg.get("alto_cm", 0.0))
    legacy_min = float(cfg.get("bordado_minutos", 12.0))
    lh, lm, ls = minutes_to_hms(legacy_min)
    has_wilcom_hms = any(
        cfg.get(k, 0) for k in ("wilcom_horas", "wilcom_minutos", "wilcom_segundos")
    )

    values = {
        "category": design["category_id"],
        "subcategory_id": design["subcategory_id"],
        "name": design["nombre"],
        "code": design["codigo"],
        "design_number": design["design_number"],
        "width_cm": w_cm,
        "height_cm": h_cm,
        "width_mm": round(w_cm * 10.0, 2),
        "height_mm": round(h_cm * 10.0, 2),
        "wilcom_hours": int(cfg.get("wilcom_horas", lh if not has_wilcom_hms else 0)),
        "wilcom_minutes": int(
            cfg.get("wilcom_minutos", lm if not has_wilcom_hms else 0)
        ),
        "wilcom_seconds": int(
            cfg.get("wilcom_segundos", ls if not has_wilcom_hms else 0)
        ),
        "real_hours": int(cfg.get("real_horas", 0)),
        "real_minutes": int(cfg.get("real_minutos", 0)),
        "real_seconds": int(cfg.get("real_segundos", 0)),
        "setup_minutes": float(cfg.get("preparacion_minutos", 0.0)),
        "extra_minutes": float(cfg.get("minutos_adicionales", 0.0)),
        "piece_manual_minutes": float(cfg.get("manual_fuera_pieza_min", 0.0)),
        "in_cycle_minutes": float(cfg.get("manual_dentro_ciclo_min", 0.0)),
        "stitches": int(cfg.get("puntadas", 0)),
        "colors": int(cfg.get("colores", 1)),
        "stops": int(cfg.get("paradas", 1)),
        "trims": int(cfg.get("cortes", 0)),
        "color_changes": int(cfg.get("cambios_color", 0)),
        "machine_format": str(cfg.get("formato_maquina", "")),
        "source_filename": str(cfg.get("archivo_origen", "")),
        "top_thread_m": float(cfg.get("hilo_superior_m", 0.0)),
        "bobbin_thread_m": float(cfg.get("hilo_bobina_m", 0.0)),
        "thread_waste_pct": float(cfg.get("merma_hilo_pct", 0.0)),
        "use_backing_cut": bool(cfg.get("pellon_usar_corte", False)),
        "backing_cut_mode": str(cfg.get("pellon_modo_corte", "sugerido")),
        "backing_cut_w": float(cfg.get("pellon_ancho_corte_cm", 0.0)),
        "backing_cut_h": float(cfg.get("pellon_alto_corte_cm", 0.0)),
        "backing_layers": int(cfg.get("pellon_capas", 1)),
        "backing_waste_pct": float(cfg.get("pellon_merma_pct", 0.0)),
    }
    for field, value in values.items():
        st.session_state[prefix + field] = value
    st.session_state[prefix + "materials"] = cfg.get("materiales", [])
    st.session_state.pop(prefix + "materials_editor", None)


def new_design_item(
    default_heads: int = 2,
    default_simultaneous: bool = True,
    default_thread_waste_pct: float = 0.0,
) -> DesignQuoteLine:
    categories = get_design_categories()
    first_cat = next(iter(categories), "0000")
    return {
        "id": uuid4().hex,
        "catalog_id": None,
        "category_id": first_cat,
        "subcategory_id": None,
        "design_number": None,
        "categoria_codigo": first_cat,
        "nombre": "",
        "ancho_cm": 0.0,
        "alto_cm": 0.0,
        "cantidad": 10,
        "digitalizacion_importe": 0.0,
        "cabezales_usados": int(default_heads),
        "cabezales_simultaneos": bool(default_simultaneous),
        "bordado_minutos": 12.0,
        "wilcom_horas": 0,
        "wilcom_minutos": 12,
        "wilcom_segundos": 0,
        "real_horas": 0,
        "real_minutos": 0,
        "real_segundos": 0,
        "preparacion_minutos": 0.0,
        "minutos_adicionales": 0.0,
        "manual_fuera_pieza_min": 0.0,
        "manual_dentro_ciclo_min": 0.0,
        "puntadas": 0,
        "colores": 1,
        "paradas": 1,
        "cortes": 0,
        "cambios_color": 0,
        "formato_maquina": "",
        "archivo_origen": "",
        "hilo_superior_m": 0.0,
        "hilo_bobina_m": 0.0,
        "merma_hilo_pct": float(default_thread_waste_pct),
        "pellon_usar_corte": True,
        "pellon_modo_corte": "sugerido",
        "pellon_ancho_corte_cm": 0.0,
        "pellon_alto_corte_cm": 0.0,
        "pellon_capas": 1,
        "pellon_merma_pct": 0.0,
        "materiales": [],
    }


def render_designs(
    materials,
    *,
    default_heads: int = 2,
    default_simultaneous: bool = True,
    backing_margin_cm: float = 3.5,
    default_thread_waste_pct: float = 0.0,
    quick_mode: bool = False,
) -> List[DesignQuoteLine]:
    if quick_mode:
        st.header("Diseños a cotizar por tiempo (trazabilidad mínima)")
    else:
        st.header("Diseños, datos de Wilcom, tiempos y materiales")
    if "design_catalog_error" in st.session_state:
        st.error(st.session_state.pop("design_catalog_error"))
    if quick_mode:
        st.caption(
            "Captura únicamente clasificación, nombre, piezas iguales, medidas y "
            "tiempo de corrida (hh:mm:ss). Cada diseño aplica su propio tramo de "
            "tarifa y los insumos reales quedan pendientes para completarse después."
        )
    else:
        st.caption(
            "Captura medidas en mm (directo de Wilcom) o cm, el tiempo de corrida en "
            "hh:mm:ss, los cabezales usados, los metros de hilo de Wilcom y el corte "
            "real de pellón."
        )
    categories = get_design_categories()
    if "quote_design_items" not in st.session_state:
        st.session_state.quote_design_items = [
            new_design_item(
                default_heads=default_heads,
                default_simultaneous=default_simultaneous,
                default_thread_waste_pct=default_thread_waste_pct,
            )
        ]

    designs: List[DesignQuoteLine] = st.session_state.quote_design_items
    if st.button("Agregar otro diseño a la cotización", type="primary", key="add_quote_design"):
        designs.append(
            new_design_item(
                default_heads=default_heads,
                default_simultaneous=default_simultaneous,
                default_thread_waste_pct=default_thread_waste_pct,
            )
        )
        st.session_state.quote_design_items = designs

    catalog = list_designs()
    catalog_by_id = {design["id"]: design for design in catalog}
    catalog_ids = set(catalog_by_id)
    subcategories = list_subcategories()
    subcategory_ids = {subcategory["id"] for subcategory in subcategories}
    rendered: List[DesignQuoteLine] = []
    remove_ids = []

    for index, item in enumerate(designs):
        item_id = item["id"]
        prefix = f"design_{item_id}_"

        init_w_cm = float(item.get("ancho_cm", 0.0))
        init_h_cm = float(item.get("alto_cm", 0.0))
        legacy_h, legacy_m, legacy_s = minutes_to_hms(
            float(item.get("bordado_minutos", 12.0))
        )
        has_saved_hms = any(
            item.get(k) is not None
            for k in ("wilcom_horas", "wilcom_minutos", "wilcom_segundos")
        )
        first_category = next(iter(categories), "0000")
        item_cat = item.get("category_id") or item.get("categoria_codigo") or first_category
        if item_cat not in categories:
            categories[item_cat] = f"Categoría {item_cat}"

        defaults = {
            "catalog_id": item.get("catalog_id"),
            "category": item_cat,
            "subcategory_id": item.get("subcategory_id"),
            "design_number": item.get("design_number"),
            "code": item.get("codigo", ""),
            "name": item.get("nombre", ""),
            "dim_unit": "mm (Wilcom)",
            "width_cm": init_w_cm,
            "height_cm": init_h_cm,
            "width_mm": round(init_w_cm * 10.0, 2),
            "height_mm": round(init_h_cm * 10.0, 2),
            "quantity": int(item.get("cantidad", 10)),
            "digitalization_charge": float(
                item.get("digitalizacion_importe", 0.0) or 0.0
            ),
            "heads_used": int(item.get("cabezales_usados", default_heads)),
            "simultaneous": bool(
                item.get("cabezales_simultaneos", default_simultaneous)
            ),
            "wilcom_hours": int(
                item.get("wilcom_horas", legacy_h if not has_saved_hms else 0)
            ),
            "wilcom_minutes": int(
                item.get("wilcom_minutos", legacy_m if not has_saved_hms else 0)
            ),
            "wilcom_seconds": int(
                item.get("wilcom_segundos", legacy_s if not has_saved_hms else 0)
            ),
            "real_hours": int(item.get("real_horas", 0)),
            "real_minutes": int(item.get("real_minutos", 0)),
            "real_seconds": int(item.get("real_segundos", 0)),
            "setup_minutes": float(item.get("preparacion_minutos", 0.0)),
            "extra_minutes": float(item.get("minutos_adicionales", 0.0)),
            "piece_manual_minutes": float(item.get("manual_fuera_pieza_min", 0.0)),
            "in_cycle_minutes": float(item.get("manual_dentro_ciclo_min", 0.0)),
            "stitches": int(item.get("puntadas", 0)),
            "colors": int(item.get("colores", 1)),
            "stops": int(item.get("paradas", 1)),
            "trims": int(item.get("cortes", 0)),
            "color_changes": int(item.get("cambios_color", 0)),
            "machine_format": str(item.get("formato_maquina", "")),
            "source_filename": str(item.get("archivo_origen", "")),
            "top_thread_m": float(item.get("hilo_superior_m", 0.0)),
            "bobbin_thread_m": float(item.get("hilo_bobina_m", 0.0)),
            "thread_waste_pct": float(
                item.get("merma_hilo_pct", default_thread_waste_pct)
            ),
            "use_backing_cut": bool(item.get("pellon_usar_corte", True)),
            "backing_cut_mode": str(item.get("pellon_modo_corte", "sugerido")),
            "backing_cut_w": float(item.get("pellon_ancho_corte_cm", 0.0)),
            "backing_cut_h": float(item.get("pellon_alto_corte_cm", 0.0)),
            "backing_layers": int(item.get("pellon_capas", 1)),
            "backing_waste_pct": float(item.get("pellon_merma_pct", 0.0)),
        }
        for field, value in defaults.items():
            st.session_state.setdefault(prefix + field, value)
        if st.session_state[prefix + "catalog_id"] not in catalog_ids:
            st.session_state[prefix + "catalog_id"] = None
        if st.session_state[prefix + "subcategory_id"] not in subcategory_ids:
            st.session_state[prefix + "subcategory_id"] = None

        with st.container(border=True):
            title = f"Diseño {index + 1}"
            selected_id = st.session_state[prefix + "catalog_id"]
            if selected_id in catalog_by_id:
                selected_rec = catalog_by_id[selected_id]
                title = f"{selected_rec['codigo']} — {selected_rec['nombre']}"
            st.subheader(title)

            catalog_id = st.selectbox(
                "Diseño guardado (opcional)",
                options=[None] + [design["id"] for design in catalog],
                format_func=lambda value: (
                    "Capturar un diseño nuevo"
                    if value is None
                    else next(
                        f"{design['codigo']} — {design['nombre']}"
                        for design in catalog
                        if design["id"] == value
                    )
                ),
                key=prefix + "catalog_id",
                on_change=_on_quote_design_selected,
                args=(prefix,),
            )
            selected = catalog_by_id.get(catalog_id)
            if selected:
                category_code = selected["category_id"]
                subcategory_id = selected["subcategory_id"]
                code = selected["codigo"]
                design_number = selected["design_number"]
                cat_label = categories.get(category_code, category_code)
                st.caption(
                    f"Código: **{code}** · {cat_label} / {selected['subcategory_name']}"
                )
                name = st.text_input(
                    "Nombre para esta cotización",
                    key=prefix + "name",
                ).strip()
            else:
                cols = st.columns([1, 2, 2])
                with cols[0]:
                    category_code = st.selectbox(
                        "Categoría",
                        options=list(categories),
                        format_func=lambda value: (
                            f"{value} — {categories.get(value, value)}"
                        ),
                        key=prefix + "category",
                    )
                with cols[1]:
                    subcategory_options = [None] + [
                        sub["id"] for sub in subcategories
                    ]
                    subcategory_id = st.selectbox(
                        "Subcategoría",
                        options=subcategory_options,
                        format_func=lambda value: (
                            "Seleccionar subcategoría"
                            if value is None
                            else next(
                                f"{sub['id']:04d} — {sub['nombre']}"
                                for sub in subcategories
                                if sub["id"] == value
                            )
                        ),
                        key=prefix + "subcategory_id",
                    )
                with cols[2]:
                    name = st.text_input(
                        "Nombre del diseño",
                        placeholder="Ej. Mis XV Leslie",
                        key=prefix + "name",
                    ).strip()
                design_number = st.session_state[prefix + "design_number"]
                code = st.session_state[prefix + "code"]
                if category_code and subcategory_id:
                    if design_number:
                        code = design_code(
                            category_code, subcategory_id, design_number
                        )
                    else:
                        code = f"{category_code}-{subcategory_id:04d}-pendiente"
                if subcategory_id is None:
                    st.caption(
                        "Selecciona una subcategoría existente, usa 'General' con un clic o crea una nueva."
                    )
                    st.button(
                        "Usar subcategoría 'General'",
                        key=prefix + "use_general_subcategory",
                        on_click=_use_general_subcategory,
                        args=(prefix,),
                    )
                with st.expander("Crear categoría"):
                    st.text_input(
                        "Nombre de la nueva categoría",
                        key=prefix + "new_category_name",
                        placeholder="Ej. Uniformes",
                    )
                    st.button(
                        "Agregar categoría",
                        key=prefix + "create_category",
                        on_click=_create_quote_category,
                        args=(prefix,),
                    )
                with st.expander(
                    "Crear subcategoría",
                    expanded=(not subcategories),
                ):
                    st.text_input(
                        "Nombre de la nueva subcategoría",
                        key=prefix + "new_subcategory_name",
                        placeholder="Ej. Vestido XV o Logo pecho",
                    )
                    st.button(
                        "Agregar subcategoría",
                        key=prefix + "create_subcategory",
                        on_click=_create_quote_subcategory,
                        args=(prefix,),
                    )
                if name:
                    st.button(
                        "Guardar diseño en catálogo",
                        disabled=subcategory_id is None,
                        key=prefix + "save_to_catalog",
                        on_click=_save_design_to_catalog,
                        args=(prefix, category_code, subcategory_id, name),
                    )

            if quick_mode:
                q_cols = st.columns([1.1, 1.1, 1.1, 1.1, 0.9, 0.9, 0.9])
                with q_cols[0]:
                    quantity = st.number_input(
                        "Piezas iguales",
                        min_value=1,
                        step=1,
                        key=prefix + "quantity",
                    )
                with q_cols[1]:
                    dim_unit = st.selectbox(
                        "Unidad medidas",
                        options=["mm (Wilcom)", "cm"],
                        key=prefix + "dim_unit",
                    )
                if dim_unit == "mm (Wilcom)":
                    with q_cols[2]:
                        w_mm = st.number_input(
                            "Width / Ancho (mm)",
                            min_value=0.0,
                            step=1.0,
                            format="%.1f",
                            key=prefix + "width_mm",
                        )
                    with q_cols[3]:
                        h_mm = st.number_input(
                            "Height / Alto (mm)",
                            min_value=0.0,
                            step=1.0,
                            format="%.1f",
                            key=prefix + "height_mm",
                        )
                    width_cm = round(w_mm / 10.0, 3)
                    height_cm = round(h_mm / 10.0, 3)
                    st.session_state[prefix + "width_cm"] = width_cm
                    st.session_state[prefix + "height_cm"] = height_cm
                else:
                    with q_cols[2]:
                        width_cm = st.number_input(
                            "Ancho (cm)",
                            min_value=0.0,
                            step=0.1,
                            format="%.2f",
                            key=prefix + "width_cm",
                        )
                    with q_cols[3]:
                        height_cm = st.number_input(
                            "Alto (cm)",
                            min_value=0.0,
                            step=0.1,
                            format="%.2f",
                            key=prefix + "height_cm",
                        )
                    st.session_state[prefix + "width_mm"] = round(
                        width_cm * 10.0, 2
                    )
                    st.session_state[prefix + "height_mm"] = round(
                        height_cm * 10.0, 2
                    )
                with q_cols[4]:
                    w_hours = st.number_input(
                        "Horas corrida",
                        min_value=0,
                        max_value=99,
                        step=1,
                        key=prefix + "wilcom_hours",
                    )
                with q_cols[5]:
                    w_mins = st.number_input(
                        "Min corrida",
                        min_value=0,
                        max_value=59,
                        step=1,
                        key=prefix + "wilcom_minutes",
                    )
                with q_cols[6]:
                    w_secs = st.number_input(
                        "Seg corrida",
                        min_value=0,
                        max_value=59,
                        step=1,
                        key=prefix + "wilcom_seconds",
                    )

                heads_used = int(
                    st.session_state.get(prefix + "heads_used", default_heads)
                )
                simultaneous = bool(
                    st.session_state.get(
                        prefix + "simultaneous", default_simultaneous
                    )
                )
                setup_minutes = float(
                    st.session_state.get(prefix + "setup_minutes", 0.0)
                )
                piece_manual_minutes = float(
                    st.session_state.get(prefix + "piece_manual_minutes", 0.0)
                )
                in_cycle_minutes = float(
                    st.session_state.get(prefix + "in_cycle_minutes", 0.0)
                )
                top_thread_m = float(
                    st.session_state.get(prefix + "top_thread_m", 0.0)
                )
                bobbin_thread_m = float(
                    st.session_state.get(prefix + "bobbin_thread_m", 0.0)
                )
                thread_waste_pct = float(
                    st.session_state.get(
                        prefix + "thread_waste_pct", default_thread_waste_pct
                    )
                )
                stitches = int(st.session_state.get(prefix + "stitches", 0))
                trims = int(st.session_state.get(prefix + "trims", 0))
                colors = int(st.session_state.get(prefix + "colors", 1))
                stops = int(st.session_state.get(prefix + "stops", 1))
                source_filename = str(
                    st.session_state.get(prefix + "source_filename", "")
                )
                r_hours = int(st.session_state.get(prefix + "real_hours", 0))
                r_mins = int(st.session_state.get(prefix + "real_minutes", 0))
                r_secs = int(st.session_state.get(prefix + "real_seconds", 0))
                use_backing_cut = bool(
                    st.session_state.get(prefix + "use_backing_cut", True)
                )
                backing_mode = str(
                    st.session_state.get(prefix + "backing_cut_mode", "sugerido")
                )
                cut_w = float(st.session_state.get(prefix + "backing_cut_w", 0.0))
                cut_h = float(st.session_state.get(prefix + "backing_cut_h", 0.0))
                backing_layers = int(
                    st.session_state.get(prefix + "backing_layers", 1)
                )
                backing_waste_pct = float(
                    st.session_state.get(prefix + "backing_waste_pct", 0.0)
                )
                item["cantidad"] = int(quantity)
                item["materiales"] = st.session_state.get(
                    prefix + "materials", item.get("materiales", [])
                )
            else:
                # Cantidad, cabezales y medidas (mm o cm)
                top_cols = st.columns([1, 1, 1.3, 1, 1, 1])
                with top_cols[0]:
                    quantity = st.number_input(
                        "Piezas a cotizar",
                        min_value=1,
                        step=1,
                        key=prefix + "quantity",
                    )
                with top_cols[1]:
                    heads_used = st.number_input(
                        "Cabezales usados",
                        min_value=1,
                        max_value=30,
                        step=1,
                        key=prefix + "heads_used",
                    )
                with top_cols[2]:
                    simultaneous = st.checkbox(
                        "Cabezales simultáneos",
                        key=prefix + "simultaneous",
                    )
                with top_cols[3]:
                    dim_unit = st.selectbox(
                        "Unidad medidas",
                        options=["mm (Wilcom)", "cm"],
                        key=prefix + "dim_unit",
                    )
                if dim_unit == "mm (Wilcom)":
                    with top_cols[4]:
                        w_mm = st.number_input(
                            "Width / Ancho (mm)",
                            min_value=0.0,
                            step=1.0,
                            format="%.1f",
                            key=prefix + "width_mm",
                        )
                    with top_cols[5]:
                        h_mm = st.number_input(
                            "Height / Alto (mm)",
                            min_value=0.0,
                            step=1.0,
                            format="%.1f",
                            key=prefix + "height_mm",
                        )
                    width_cm = round(w_mm / 10.0, 3)
                    height_cm = round(h_mm / 10.0, 3)
                    st.session_state[prefix + "width_cm"] = width_cm
                    st.session_state[prefix + "height_cm"] = height_cm
                else:
                    with top_cols[4]:
                        width_cm = st.number_input(
                            "Ancho (cm)",
                            min_value=0.0,
                            step=0.1,
                            format="%.2f",
                            key=prefix + "width_cm",
                        )
                    with top_cols[5]:
                        height_cm = st.number_input(
                            "Alto (cm)",
                            min_value=0.0,
                            step=0.1,
                            format="%.2f",
                            key=prefix + "height_cm",
                        )
                    st.session_state[prefix + "width_mm"] = round(width_cm * 10.0, 2)
                    st.session_state[prefix + "height_mm"] = round(height_cm * 10.0, 2)

                # Tiempos: Wilcom Run Time (hh:mm:ss) + tiempos manuales
                st.markdown("**Tiempo de corrida (Wilcom `Run Time` hh:mm:ss) y trabajo manual**")
                t_cols = st.columns([1, 1, 1, 1.3, 1.3, 1.3])
                with t_cols[0]:
                    w_hours = st.number_input(
                        "Horas corrida", min_value=0, max_value=99, step=1,
                        key=prefix + "wilcom_hours",
                    )
                with t_cols[1]:
                    w_mins = st.number_input(
                        "Min corrida", min_value=0, max_value=59, step=1,
                        key=prefix + "wilcom_minutes",
                    )
                with t_cols[2]:
                    w_secs = st.number_input(
                        "Seg corrida", min_value=0, max_value=59, step=1,
                        key=prefix + "wilcom_seconds",
                    )
                with t_cols[3]:
                    setup_minutes = st.number_input(
                        "Preparación fija fuera ciclo (min)",
                        min_value=0.0,
                        step=0.5,
                        format="%.2f",
                        key=prefix + "setup_minutes",
                        help="Tiempo con máquina detenida que ocurre una sola vez en este diseño (montar hilos, archivo, ajuste).",
                    )
                with t_cols[4]:
                    piece_manual_minutes = st.number_input(
                        "Manual fuera ciclo / pieza (min)",
                        min_value=0.0,
                        step=0.25,
                        format="%.2f",
                        key=prefix + "piece_manual_minutes",
                        help="Minutos por pieza con máquina detenida (ej. embastidar/recortar si la máquina espera).",
                    )
                with t_cols[5]:
                    in_cycle_minutes = st.number_input(
                        "Manual dentro de ciclo (min, info)",
                        min_value=0.0,
                        step=0.5,
                        format="%.2f",
                        key=prefix + "in_cycle_minutes",
                        help="Trabajo que realizas mientras la máquina está bordando. No duplica cobro.",
                    )

                with st.expander("Datos técnicos de Wilcom (Hilos, Puntadas, Tiempo real en máquina) y Corte de Pellón", expanded=True):
                    wil_cols = st.columns(5)
                    with wil_cols[0]:
                        top_thread_m = st.number_input(
                            "Total thread / Hilo sup. (m)",
                            min_value=0.0,
                            step=0.5,
                            format="%.2f",
                            key=prefix + "top_thread_m",
                        )
                    with wil_cols[1]:
                        bobbin_thread_m = st.number_input(
                            "Total bobbin / Bobina (m)",
                            min_value=0.0,
                            step=0.5,
                            format="%.2f",
                            key=prefix + "bobbin_thread_m",
                        )
                    with wil_cols[2]:
                        thread_waste_pct = st.number_input(
                            "Merma hilo (%)",
                            min_value=0.0,
                            max_value=100.0,
                            step=0.5,
                            format="%.2f",
                            key=prefix + "thread_waste_pct",
                        )
                    with wil_cols[3]:
                        stitches = st.number_input(
                            "Stitches / Puntadas",
                            min_value=0,
                            step=100,
                            key=prefix + "stitches",
                        )
                    with wil_cols[4]:
                        trims = st.number_input(
                            "Trims / Cortes",
                            min_value=0,
                            step=1,
                            key=prefix + "trims",
                        )

                    meta_cols = st.columns([1, 1, 2, 1, 1, 1])
                    with meta_cols[0]:
                        colors = st.number_input(
                            "Colors", min_value=1, step=1, key=prefix + "colors"
                        )
                    with meta_cols[1]:
                        stops = st.number_input(
                            "Stops", min_value=1, step=1, key=prefix + "stops"
                        )
                    with meta_cols[2]:
                        source_filename = st.text_input(
                            "Archivo (.EMB / .DST)",
                            placeholder="Ej. xv leslie.EMB",
                            key=prefix + "source_filename",
                        )
                    with meta_cols[3]:
                        r_hours = st.number_input(
                            "Real h (opc.)", min_value=0, max_value=99, step=1,
                            key=prefix + "real_hours",
                            help="Si ya cronometraste el tiempo real en tu máquina, captúralo aquí y tendrá prioridad sobre Wilcom.",
                        )
                    with meta_cols[4]:
                        r_mins = st.number_input(
                            "Real min", min_value=0, max_value=59, step=1,
                            key=prefix + "real_minutes",
                        )
                    with meta_cols[5]:
                        r_secs = st.number_input(
                            "Real seg", min_value=0, max_value=59, step=1,
                            key=prefix + "real_seconds",
                        )

                    st.markdown("**Corte real de Pellón por pieza**")
                    sug_w, sug_h = suggest_backing_cut_dimensions(
                        width_cm, height_cm, backing_margin_cm
                    )
                    p_cols = st.columns([1.3, 1.3, 1, 1, 1, 1])
                    with p_cols[0]:
                        use_backing_cut = st.checkbox(
                            "Calcular pellón por corte",
                            key=prefix + "use_backing_cut",
                        )
                    with p_cols[1]:
                        backing_mode = st.selectbox(
                            "Modo de medida de corte",
                            options=["sugerido", "manual"],
                            format_func=lambda m: (
                                f"Sugerido (+{backing_margin_cm:g} cm/lado)"
                                if m == "sugerido"
                                else "Medida manual del corte"
                            ),
                            disabled=not use_backing_cut,
                            key=prefix + "backing_cut_mode",
                        )
                    if backing_mode == "sugerido" and (width_cm > 0 or height_cm > 0):
                        st.session_state[prefix + "backing_cut_w"] = sug_w
                        st.session_state[prefix + "backing_cut_h"] = sug_h
                    with p_cols[2]:
                        cut_w = st.number_input(
                            "Ancho corte (cm)",
                            min_value=0.0,
                            step=0.5,
                            format="%.2f",
                            disabled=not use_backing_cut or backing_mode == "sugerido",
                            key=prefix + "backing_cut_w",
                        )
                    with p_cols[3]:
                        cut_h = st.number_input(
                            "Alto corte (cm)",
                            min_value=0.0,
                            step=0.5,
                            format="%.2f",
                            disabled=not use_backing_cut or backing_mode == "sugerido",
                            key=prefix + "backing_cut_h",
                        )
                    with p_cols[4]:
                        backing_layers = st.number_input(
                            "Capas",
                            min_value=1,
                            max_value=10,
                            step=1,
                            disabled=not use_backing_cut,
                            key=prefix + "backing_layers",
                        )
                    with p_cols[5]:
                        backing_waste_pct = st.number_input(
                            "Desperdicio (%)",
                            min_value=0.0,
                            max_value=200.0,
                            step=1.0,
                            format="%.1f",
                            disabled=not use_backing_cut,
                            key=prefix + "backing_waste_pct",
                        )
                    if use_backing_cut and cut_w > 0 and cut_h > 0:
                        area_piece = calculate_backing_consumption_cm2(
                            cut_w, cut_h, backing_layers, backing_waste_pct
                        )
                        st.caption(
                            f"Corte de pellón: **{cut_w:g} × {cut_h:g} cm** × "
                            f"{backing_layers} capa(s) = **{area_piece:,.1f} cm²/pieza**"
                        )

                # Sincronizar automáticamente hilo superior, bobina y pellón hacia la tabla de materiales
                existing_materials = st.session_state.get(
                    prefix + "materials", item.get("materiales", [])
                )
                if top_thread_m > 0 or bobbin_thread_m > 0 or (use_backing_cut and cut_w > 0 and cut_h > 0):
                    synced_materials = sync_design_technical_materials(
                        materials,
                        existing_materials,
                        top_thread_m=top_thread_m,
                        bobbin_thread_m=bobbin_thread_m,
                        thread_waste_pct=thread_waste_pct,
                        use_backing_cut=use_backing_cut,
                        backing_cut_width_cm=cut_w,
                        backing_cut_height_cm=cut_h,
                        backing_layers=backing_layers,
                        backing_waste_pct=backing_waste_pct,
                    )
                    if synced_materials != existing_materials:
                        st.session_state[prefix + "materials"] = synced_materials
                        st.session_state.pop(prefix + "materials_editor", None)
                        existing_materials = synced_materials

                item["cantidad"] = int(quantity)
                item["materiales"] = existing_materials
                render_design_materials(item, materials, prefix)
                st.session_state[prefix + "materials"] = item["materiales"]

            digitalization_charge = st.number_input(
                "Digitalización / Ponchado para este diseño ($, opcional)",
                min_value=0.0,
                step=10.0,
                format="%.2f",
                key=prefix + "digitalization_charge",
                help="Se cobra una vez por diseño, no por pieza. Se agrega aparte al cliente y entra al costo real interno.",
            )

            candidate = {
                "wilcom_horas": int(w_hours),
                "wilcom_minutos": int(w_mins),
                "wilcom_segundos": int(w_secs),
                "real_horas": int(r_hours),
                "real_minutos": int(r_mins),
                "real_segundos": int(r_secs),
                "bordado_minutos": hms_to_minutes(w_hours, w_mins, w_secs),
            }
            eff_run_min, run_src = resolve_embroidery_run_minutes(candidate)
            eff_heads = int(heads_used) if simultaneous else 1
            if quick_mode:
                st.caption(
                    f"Resumen rápido del diseño: **{width_cm:g} × {height_cm:g} cm** "
                    f"({width_cm * 10:g} × {height_cm * 10:g} mm) · "
                    f"Tiempo por corrida: **{format_hms(eff_run_min)}** "
                    f"({eff_run_min:.2f} min) · **{int(quantity)} pieza(s) iguales**"
                )
            else:
                st.caption(
                    f"Resumen operativo del diseño: **{width_cm:g} × {height_cm:g} cm** "
                    f"({width_cm * 10:g} × {height_cm * 10:g} mm) · "
                    f"Corrida efectiva ({'tiempo real' if run_src == 'real' else 'Wilcom'}): "
                    f"**{format_hms(eff_run_min)}** ({eff_run_min:.2f} min) · "
                    f"Cabezales efectivos por corrida: **{eff_heads}**"
                )

            rendered.append({
                "id": item_id,
                "catalog_id": catalog_id,
                "codigo": code,
                "category_id": category_code,
                "subcategory_id": subcategory_id,
                "design_number": design_number,
                "categoria_codigo": category_code,
                "categoria_nombre": categories.get(category_code, category_code),
                "nombre": name,
                "ancho_cm": float(width_cm),
                "alto_cm": float(height_cm),
                "cantidad": int(quantity),
                "digitalizacion_importe": float(digitalization_charge),
                "cabezales_usados": int(heads_used),
                "cabezales_simultaneos": bool(simultaneous),
                "bordado_minutos": float(eff_run_min),
                "wilcom_horas": int(w_hours),
                "wilcom_minutos": int(w_mins),
                "wilcom_segundos": int(w_secs),
                "real_horas": int(r_hours),
                "real_minutos": int(r_mins),
                "real_segundos": int(r_secs),
                "preparacion_minutos": float(setup_minutes),
                "minutos_adicionales": float(
                    st.session_state.get(prefix + "extra_minutes", 0.0)
                ),
                "manual_fuera_pieza_min": float(piece_manual_minutes),
                "manual_dentro_ciclo_min": float(in_cycle_minutes),
                "puntadas": int(stitches),
                "colores": int(colors),
                "paradas": int(stops),
                "cortes": int(trims),
                "cambios_color": int(
                    st.session_state.get(prefix + "color_changes", 0)
                ),
                "formato_maquina": str(
                    st.session_state.get(prefix + "machine_format", "")
                ),
                "archivo_origen": str(source_filename),
                "hilo_superior_m": float(top_thread_m),
                "hilo_bobina_m": float(bobbin_thread_m),
                "merma_hilo_pct": float(thread_waste_pct),
                "pellon_usar_corte": bool(use_backing_cut),
                "pellon_modo_corte": str(backing_mode),
                "pellon_ancho_corte_cm": float(cut_w),
                "pellon_alto_corte_cm": float(cut_h),
                "pellon_capas": int(backing_layers),
                "pellon_merma_pct": float(backing_waste_pct),
                "materiales": item["materiales"],
            })
            if len(designs) > 1 and st.button(
                "Quitar este diseño",
                key=prefix + "remove",
            ):
                remove_ids.append(item_id)

    if remove_ids:
        rendered = [row for row in rendered if row["id"] not in remove_ids]
        for rem_id in remove_ids:
            rem_prefix = f"design_{rem_id}_"
            for key in [
                k for k in list(st.session_state.keys()) if k.startswith(rem_prefix)
            ]:
                st.session_state.pop(key, None)
        st.session_state.quote_design_items = rendered
        st.rerun()
    st.session_state.quote_design_items = rendered
    return rendered

import copy
from datetime import date, datetime
import json

import pandas as pd
import streamlit as st

from exports.pdf_export import build_quote_pdfs
from models.designs import LEGACY_DESIGN_CATEGORIES
from repositories.client_repository import create_client
from repositories.configuration_repository import (
    DATA_STATUS_OPTIONS,
    MATERIAL_COLUMNS,
    MONTHLY_COST_COLUMNS,
    with_default_configuration,
)
from repositories.quote_repository import (
    get_quote,
    quote_exists,
    save_quote,
)
from services.quote_calculations import (
    calculate_multi_design_quote,
    calculate_volume_schedule,
    collect_data_certainty_notices,
    minutes_to_hms,
    validate_quote,
)
from views.configuration.designs import new_design_item, render_designs
from views.configuration.direct_costs import (
    build_initial_quote_extras,
    get_direct_cost_config,
    render_direct_cost_config,
)
from views.configuration.financial import (
    SCENARIO_LABELS,
    calculate_financial_config,
)
from views.configuration.margin import render_quote_adjustments_config
from views.configuration.order import render_order_config
from views.configuration.state import (
    load_resolved_configuration,
    parse_quantities_text,
)


def _fresh_quote_context(base_config=None):
    cfg = with_default_configuration(base_config) if base_config else load_resolved_configuration()
    return {
        "monthly_costs": pd.DataFrame(
            cfg["monthly_costs"], columns=MONTHLY_COST_COLUMNS
        ),
        "materials": pd.DataFrame(cfg["materials"], columns=MATERIAL_COLUMNS),
        "monthly_goal_min": float(cfg["monthly_goal_min"]),
        "monthly_goal_desired": float(cfg["monthly_goal_desired"]),
        "active_goal_scenario": str(cfg["active_goal_scenario"]),
        "monthly_goal": float(cfg["monthly_goal"]),
        "idle_pct": float(cfg["idle_pct"]),
        "idle_pct_status": str(cfg["idle_pct_status"]),
        "work_hours": float(cfg["work_hours"]),
        "work_days": int(cfg["work_days"]),
        "operator_monthly_pay": float(cfg["operator_monthly_pay"]),
        "separate_operator_resource": bool(cfg["separate_operator_resource"]),
        "material_units": list(cfg["material_units"]),
        "backing_margin_cm_per_side": float(cfg["backing_margin_cm_per_side"]),
        "thread_waste_pct_default": float(cfg["thread_waste_pct_default"]),
        "heads": int(cfg["heads"]),
        "machine_heads_note": bool(cfg["machine_heads_note"]),
        "apply_extra_margin_default": bool(cfg["apply_extra_margin_default"]),
        "extra_margin_pct_default": int(cfg["extra_margin_pct_default"]),
        "apply_discount_default": bool(cfg["apply_discount_default"]),
        "discount_pct_default": int(cfg["discount_pct_default"]),
        "volume_quantities": list(cfg["volume_quantities"]),
        "direct_cost_templates": copy.deepcopy(cfg["direct_cost_templates"]),
        "vat_rate_pct": float(cfg["vat_rate_pct"]),
        "apply_vat_default": bool(cfg["apply_vat_default"]),
        "personal_tax_note_enabled": bool(cfg["personal_tax_note_enabled"]),
        "quote_footer_note": str(cfg["quote_footer_note"]),
    }


def _ensure_quote_context():
    if "quote_ctx" not in st.session_state:
        ctx = _fresh_quote_context()
        st.session_state["quote_ctx"] = ctx
        st.session_state["quote_extras"] = build_initial_quote_extras(
            ctx["direct_cost_templates"]
        )
        st.session_state["quote_scenario_selector"] = ctx["active_goal_scenario"]
        st.session_state["quote_goal_min_input"] = ctx["monthly_goal_min"]
        st.session_state["quote_goal_desired_input"] = ctx["monthly_goal_desired"]
        st.session_state["quote_custom_goal_input"] = ctx["monthly_goal"]
        st.session_state["quote_idle_pct_input"] = ctx["idle_pct"]
        st.session_state["quote_work_hours_input"] = ctx["work_hours"]
        st.session_state["quote_work_days_input"] = ctx["work_days"]
        st.session_state["quote_operator_pay_input"] = ctx["operator_monthly_pay"]
        st.session_state["quote_heads"] = ctx["heads"]
        st.session_state["quote_machine_heads_note"] = ctx["machine_heads_note"]
        st.session_state["quote_apply_extra_margin"] = ctx[
            "apply_extra_margin_default"
        ]
        st.session_state["quote_extra_margin_pct"] = ctx[
            "extra_margin_pct_default"
        ]
        st.session_state["quote_apply_discount"] = ctx[
            "apply_discount_default"
        ]
        st.session_state["quote_discount_pct"] = ctx["discount_pct_default"]
        st.session_state["quote_apply_vat"] = ctx["apply_vat_default"]
        st.session_state["quote_vat_rate_pct"] = ctx["vat_rate_pct"]
        st.session_state["quote_volume_quantities_text"] = ", ".join(
            str(q) for q in ctx["volume_quantities"]
        )
    return st.session_state["quote_ctx"]


def _start_new_quote():
    keys_to_clear = [
        key
        for key in list(st.session_state.keys())
        if key.startswith(("quote_", "design_", "confirm_update_quote_"))
        or key
        in {
            "pending_quote_load",
            "pending_quote_metadata",
            "delivery_date",
        }
    ]
    for key in keys_to_clear:
        st.session_state.pop(key, None)


def _restore_quote():
    if "pending_quote_load" in st.session_state:
        loaded = copy.deepcopy(st.session_state.pop("pending_quote_load"))
        widget_values = loaded.get("widget_values") or {}

        restored_cfg = {
            "monthly_costs": loaded.get("monthly_costs"),
            "materials": loaded.get("materials"),
            "margin_tiers": loaded.get("margin_tiers"),
            "monthly_goal": widget_values.get(
                "monthly_goal", loaded.get("objetivo_mensual")
            ),
            "monthly_goal_min": widget_values.get("monthly_goal_min"),
            "monthly_goal_desired": widget_values.get("monthly_goal_desired"),
            "active_goal_scenario": widget_values.get(
                "active_goal_scenario", "personalizado"
            ),
            "idle_pct": widget_values.get("idle_pct"),
            "idle_pct_status": widget_values.get("idle_pct_status"),
            "work_hours": widget_values.get("work_hours"),
            "work_days": widget_values.get("work_days"),
            "operator_monthly_pay": widget_values.get(
                "operator_monthly_pay", loaded.get("pago_mensual_operador")
            ),
            "separate_operator_resource": widget_values.get(
                "separate_operator_resource",
                "separate_operator_resource" not in widget_values
                and "monthly_goal_min" not in widget_values,
            ),
            "heads": widget_values.get("heads", loaded.get("cabezales", 2)),
            "machine_heads_note": widget_values.get("machine_heads_note", True),
            "apply_extra_margin_default": widget_values.get(
                "apply_extra_margin",
                loaded.get("aplica_margen_adicional", False),
            ),
            "extra_margin_pct_default": widget_values.get(
                "extra_margin_pct",
                int(round(float(loaded.get("margen_pct", 0) or 0))),
            ),
            "apply_discount_default": widget_values.get(
                "apply_discount",
                loaded.get("aplica_descuento", False),
            ),
            "discount_pct_default": widget_values.get(
                "discount_pct",
                int(round(float(loaded.get("descuento_pct", 0) or 0))),
            ),
            "backing_margin_cm_per_side": widget_values.get(
                "backing_margin_cm_per_side"
            ),
            "thread_waste_pct_default": widget_values.get(
                "thread_waste_pct_default"
            ),
            "volume_quantities": widget_values.get("volume_quantities"),
            "vat_rate_pct": widget_values.get(
                "vat_rate_pct", loaded.get("iva_pct", 16.0)
            ),
            "apply_vat_default": widget_values.get(
                "apply_vat", loaded.get("aplica_iva", False)
            ),
            "quote_footer_note": widget_values.get("quote_footer_note"),
        }
        ctx = _fresh_quote_context(restored_cfg)
        st.session_state["quote_ctx"] = ctx
        st.session_state["quote_loaded_from_history"] = True

        st.session_state["quote_scenario_selector"] = ctx["active_goal_scenario"]
        st.session_state["quote_goal_min_input"] = ctx["monthly_goal_min"]
        st.session_state["quote_goal_desired_input"] = ctx["monthly_goal_desired"]
        st.session_state["quote_custom_goal_input"] = ctx["monthly_goal"]
        st.session_state["quote_idle_pct_input"] = ctx["idle_pct"]
        st.session_state["quote_work_hours_input"] = ctx["work_hours"]
        st.session_state["quote_work_days_input"] = ctx["work_days"]
        st.session_state["quote_operator_pay_input"] = ctx["operator_monthly_pay"]
        st.session_state["quote_heads"] = ctx["heads"]
        st.session_state["quote_machine_heads_note"] = ctx["machine_heads_note"]
        st.session_state["quote_apply_extra_margin"] = ctx[
            "apply_extra_margin_default"
        ]
        st.session_state["quote_extra_margin_pct"] = ctx[
            "extra_margin_pct_default"
        ]
        st.session_state["quote_apply_discount"] = ctx[
            "apply_discount_default"
        ]
        st.session_state["quote_discount_pct"] = ctx["discount_pct_default"]
        st.session_state["quote_order_manual_out_minutes"] = float(
            widget_values.get(
                "order_manual_out_minutes",
                loaded.get("minutos_manuales_pedido_fuera_ciclo", 0.0),
            )
            or 0.0
        )
        st.session_state["quote_apply_vat"] = bool(
            widget_values.get("apply_vat", loaded.get("aplica_iva", False))
        )
        st.session_state["quote_vat_rate_pct"] = float(
            widget_values.get("vat_rate_pct", loaded.get("iva_pct", 16.0))
        )
        st.session_state["quote_volume_quantities_text"] = ", ".join(
            str(q) for q in ctx["volume_quantities"]
        )

        delivery_val = widget_values.get(
            "delivery_date", loaded.get("fecha_entrega")
        )
        if isinstance(delivery_val, str) and delivery_val:
            st.session_state["delivery_date"] = date.fromisoformat(
                delivery_val[:10]
            )

        if "extras" in loaded and isinstance(loaded["extras"], list):
            st.session_state["quote_extras"] = pd.DataFrame(
                loaded["extras"], columns=["Concepto", "Activo", "Importe ($)"]
            )
        else:
            st.session_state["quote_extras"] = build_initial_quote_extras(
                ctx["direct_cost_templates"]
            )
        for editor_key in (
            "quote_extras_editor",
            "quote_monthly_costs_override_editor",
            "quote_materials_override_editor",
            "quote_margin_editor",
        ):
            st.session_state.pop(editor_key, None)

        legacy_materials = loaded.get("materials", [])
        legacy_consumption = {
            row.get("Material", ""): row.get("Consumo por pieza", 0.0)
            for row in legacy_materials
            if isinstance(row, dict)
        }
        design_items = loaded.get("design_items")
        if not design_items:
            legacy_item = new_design_item(
                default_heads=ctx["heads"],
                default_simultaneous=ctx["machine_heads_note"],
                default_thread_waste_pct=ctx["thread_waste_pct_default"],
            )
            legacy_item.update({
                "cantidad": widget_values.get("quantity", 10),
                "bordado_minutos": widget_values.get(
                    "embroidery_minutes_per_run", 12.0
                ),
                "preparacion_minutos": widget_values.get("setup_minutes", 0.0),
                "minutos_adicionales": widget_values.get(
                    "extra_operator_minutes", 0.0
                ),
            })
            design_items = [legacy_item]

        for old_key in [
            k for k in list(st.session_state.keys()) if k.startswith("design_")
        ]:
            st.session_state.pop(old_key, None)

        st.session_state.quote_design_items = design_items
        for item in design_items:
            prefix = f"design_{item['id']}_"
            if "materiales" not in item:
                item["materiales"] = [
                    {
                        "Material": row.get("Material", ""),
                        "Consumo por pieza": legacy_consumption.get(
                            row.get("Material", ""), 0.0
                        ),
                    }
                    for row in legacy_materials
                    if isinstance(row, dict) and row.get("Material")
                ]
            w_cm = float(item.get("ancho_cm", 0.0))
            h_cm = float(item.get("alto_cm", 0.0))
            lh, lm, ls = minutes_to_hms(float(item.get("bordado_minutos", 12.0)))
            has_hms = any(
                item.get(k) is not None
                for k in ("wilcom_horas", "wilcom_minutos", "wilcom_segundos")
            )
            st.session_state[prefix + "catalog_id"] = item.get("catalog_id")
            st.session_state[prefix + "category"] = item.get(
                "category_id",
                LEGACY_DESIGN_CATEGORIES.get(
                    item.get("categoria_codigo", "0000"),
                    item.get("categoria_codigo", "0000"),
                ),
            )
            st.session_state[prefix + "subcategory_id"] = item.get(
                "subcategory_id"
            )
            st.session_state[prefix + "design_number"] = item.get(
                "design_number"
            )
            st.session_state[prefix + "code"] = item.get("codigo", "")
            st.session_state[prefix + "name"] = item.get("nombre", "")
            st.session_state[prefix + "width_cm"] = w_cm
            st.session_state[prefix + "height_cm"] = h_cm
            st.session_state[prefix + "width_mm"] = round(w_cm * 10.0, 2)
            st.session_state[prefix + "height_mm"] = round(h_cm * 10.0, 2)
            st.session_state[prefix + "quantity"] = int(item.get("cantidad", 10))
            st.session_state[prefix + "heads_used"] = int(
                item.get("cabezales_usados", ctx["heads"])
            )
            st.session_state[prefix + "simultaneous"] = bool(
                item.get("cabezales_simultaneos", ctx["machine_heads_note"])
            )
            st.session_state[prefix + "wilcom_hours"] = int(
                item.get("wilcom_horas", lh if not has_hms else 0)
            )
            st.session_state[prefix + "wilcom_minutes"] = int(
                item.get("wilcom_minutos", lm if not has_hms else 0)
            )
            st.session_state[prefix + "wilcom_seconds"] = int(
                item.get("wilcom_segundos", ls if not has_hms else 0)
            )
            st.session_state[prefix + "real_hours"] = int(
                item.get("real_horas", 0)
            )
            st.session_state[prefix + "real_minutes"] = int(
                item.get("real_minutos", 0)
            )
            st.session_state[prefix + "real_seconds"] = int(
                item.get("real_segundos", 0)
            )
            st.session_state[prefix + "setup_minutes"] = float(
                item.get("preparacion_minutos", 0.0)
            )
            st.session_state[prefix + "extra_minutes"] = float(
                item.get("minutos_adicionales", 0.0)
            )
            st.session_state[prefix + "piece_manual_minutes"] = float(
                item.get("manual_fuera_pieza_min", 0.0)
            )
            st.session_state[prefix + "in_cycle_minutes"] = float(
                item.get("manual_dentro_ciclo_min", 0.0)
            )
            st.session_state[prefix + "stitches"] = int(item.get("puntadas", 0))
            st.session_state[prefix + "colors"] = int(item.get("colores", 1))
            st.session_state[prefix + "stops"] = int(item.get("paradas", 1))
            st.session_state[prefix + "trims"] = int(item.get("cortes", 0))
            st.session_state[prefix + "source_filename"] = str(
                item.get("archivo_origen", "")
            )
            st.session_state[prefix + "top_thread_m"] = float(
                item.get("hilo_superior_m", 0.0)
            )
            st.session_state[prefix + "bobbin_thread_m"] = float(
                item.get("hilo_bobina_m", 0.0)
            )
            st.session_state[prefix + "thread_waste_pct"] = float(
                item.get("merma_hilo_pct", 0.0)
            )
            st.session_state[prefix + "use_backing_cut"] = bool(
                item.get("pellon_usar_corte", False)
            )
            st.session_state[prefix + "backing_cut_mode"] = str(
                item.get("pellon_modo_corte", "manual")
            )
            st.session_state[prefix + "backing_cut_w"] = float(
                item.get("pellon_ancho_corte_cm", 0.0)
            )
            st.session_state[prefix + "backing_cut_h"] = float(
                item.get("pellon_alto_corte_cm", 0.0)
            )
            st.session_state[prefix + "backing_layers"] = int(
                item.get("pellon_capas", 1)
            )
            st.session_state[prefix + "backing_waste_pct"] = float(
                item.get("pellon_merma_pct", 0.0)
            )
            st.session_state[prefix + "materials"] = item.get("materiales", [])

        c_snap = loaded.get("cliente_snapshot")
        if isinstance(c_snap, dict):
            st.session_state["quote_cliente_nombres"] = str(
                c_snap.get("nombres", "") or ""
            )
            st.session_state["quote_cliente_apellidos"] = str(
                c_snap.get("apellidos", "") or ""
            )
            st.session_state["quote_cliente_empresa"] = str(
                c_snap.get("empresa", "") or ""
            )
            st.session_state["quote_telefono"] = str(
                c_snap.get("telefono", loaded.get("telefono", "")) or ""
            )
            st.session_state["quote_correo"] = str(
                c_snap.get("correo", loaded.get("correo", "")) or ""
            )
            st.session_state["quote_cliente_direccion"] = str(
                c_snap.get("direccion", loaded.get("direccion", "")) or ""
            )
            st.session_state["quote_cliente_notas"] = str(
                c_snap.get("notas", loaded.get("notas_cliente", "")) or ""
            )
        else:
            legacy_name = str(loaded.get("cliente", "") or "").strip()
            parts = legacy_name.split(None, 1)
            st.session_state["quote_cliente_nombres"] = (
                parts[0] if parts else ""
            )
            st.session_state["quote_cliente_apellidos"] = (
                parts[1] if len(parts) > 1 else ""
            )
            st.session_state["quote_cliente_empresa"] = ""
            st.session_state["quote_cliente_direccion"] = ""
            st.session_state["quote_cliente_notas"] = ""

    if "pending_quote_metadata" in st.session_state:
        metadata = st.session_state.pop("pending_quote_metadata")
        for name, value in metadata.items():
            st.session_state[f"quote_{name}"] = value
        st.session_state["quote_client_id"] = metadata.get("client_id")


def _render_quote_scenario_and_overrides(ctx):
    st.subheader("Escenario de meta y excepciones para esta cotización")
    scen_cols = st.columns(4)
    with scen_cols[0]:
        scenario = st.selectbox(
            "Escenario para cotizar al cliente",
            options=list(SCENARIO_LABELS),
            format_func=lambda key: SCENARIO_LABELS[key],
            key="quote_scenario_selector",
        )
    with scen_cols[1]:
        goal_min = st.number_input(
            "Meta Mínima ($/mes)",
            min_value=0.0,
            step=500.0,
            format="%.2f",
            key="quote_goal_min_input",
        )
    with scen_cols[2]:
        goal_desired = st.number_input(
            "Meta Deseada ($/mes)",
            min_value=0.0,
            step=500.0,
            format="%.2f",
            key="quote_goal_desired_input",
        )
    with scen_cols[3]:
        if scenario == "personalizado":
            custom_goal = st.number_input(
                "Meta personalizada ($/mes)",
                min_value=0.0,
                step=500.0,
                format="%.2f",
                key="quote_custom_goal_input",
            )
        else:
            custom_goal = (
                goal_min if scenario == "minimo" else goal_desired
            )
            st.metric("Meta aplicada en tarifa", f"${custom_goal:,.2f}")

    ctx["active_goal_scenario"] = scenario
    ctx["monthly_goal_min"] = float(goal_min)
    ctx["monthly_goal_desired"] = float(goal_desired)
    ctx["monthly_goal"] = float(custom_goal)

    with st.expander("Excepciones operativas/económicas solo para esta cotización (no alteran Configuración General)"):
        ov_cols = st.columns(4)
        with ov_cols[0]:
            ctx["work_hours"] = float(
                st.number_input(
                    "Horas/día",
                    min_value=0.1,
                    max_value=24.0,
                    step=0.5,
                    format="%.2f",
                    key="quote_work_hours_input",
                )
            )
        with ov_cols[1]:
            ctx["work_days"] = int(
                st.number_input(
                    "Días/mes",
                    min_value=1,
                    max_value=31,
                    step=1,
                    key="quote_work_days_input",
                )
            )
        with ov_cols[2]:
            ctx["idle_pct"] = float(
                st.number_input(
                    "Tiempo improductivo (%)",
                    min_value=0.0,
                    max_value=95.0,
                    step=0.5,
                    format="%.2f",
                    key="quote_idle_pct_input",
                )
            )
        with ov_cols[3]:
            ctx["operator_monthly_pay"] = float(
                st.number_input(
                    "Sueldo operador externo ($)",
                    min_value=0.0,
                    step=500.0,
                    format="%.2f",
                    key="quote_operator_pay_input",
                )
            )

        st.markdown("**Excepciones en gastos mensuales para esta cotización**")
        ctx["monthly_costs"] = st.data_editor(
            ctx["monthly_costs"],
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Concepto": st.column_config.TextColumn("Concepto", required=True),
                "Activo": st.column_config.CheckboxColumn("Activo", default=True),
                "Costo mensual ($)": st.column_config.NumberColumn(
                    min_value=0.0, step=10.0, format="$%.2f"
                ),
                "Estado": st.column_config.SelectboxColumn(
                    options=DATA_STATUS_OPTIONS, default="Confirmado"
                ),
            },
            key="quote_monthly_costs_override_editor",
        )
        st.markdown("**Excepciones en precios de materiales para esta cotización**")
        ctx["materials"] = st.data_editor(
            ctx["materials"],
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Precio presentación ($)": st.column_config.NumberColumn(
                    min_value=0.0, step=1.0, format="$%.2f"
                ),
                "Contenido presentación": st.column_config.NumberColumn(
                    min_value=0.0, step=1.0, format="%.2f"
                ),
                "Merma (%)": st.column_config.NumberColumn(
                    min_value=0.0, step=0.5, format="%.2f"
                ),
            },
            key="quote_materials_override_editor",
        )


def _build_quote_payload(
    design_items,
    order,
    financial,
    materials_total,
    extras_total,
    adjustments,
    footer_note,
):
    quantity = max(1, sum(item["cantidad"] for item in design_items))
    cost_total = sum(item["cost_total"] for item in design_items)
    gross_before_discount = sum(
        item.get("gross_price_total", item["price_total"])
        for item in design_items
    )
    discount_amount = sum(
        item.get("discount_amount", 0.0) for item in design_items
    )
    subtotal_sin_iva = sum(item["price_total"] for item in design_items)
    breakeven_total = sum(item["breakeven_total"] for item in design_items)
    min_subtotal = sum(item["min_price_total"] for item in design_items)
    desired_subtotal = sum(item["desired_price_total"] for item in design_items)

    apply_margin = bool(adjustments["apply_extra_margin"])
    eff_margin_pct = int(adjustments["extra_margin_pct"]) if apply_margin else 0
    apply_discount = bool(adjustments["apply_discount"])
    eff_discount_pct = int(adjustments["discount_pct"]) if apply_discount else 0

    apply_vat = bool(order.get("apply_vat", False))
    vat_rate_pct = float(order.get("vat_rate_pct", 16.0))
    vat_amount = subtotal_sin_iva * (vat_rate_pct / 100.0) if apply_vat else 0.0
    total_con_iva = subtotal_sin_iva + vat_amount

    total_shop_minutes = sum(item["shop_minutes"] for item in design_items)
    total_billable_minutes = sum(
        item["combined_order_minutes"] for item in design_items
    )
    return {
        "snapshot_version": 2,
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "escenario_objetivo": financial.get("active_goal_scenario", "deseado"),
        "objetivo_mensual_capturado": financial["goal_entered"],
        "objetivo_mensual_minimo": financial["monthly_goal_min"],
        "objetivo_mensual_deseado": financial["monthly_goal_desired"],
        "objetivo_mensual": financial["monthly_goal"],
        "cantidad": quantity,
        "cabezales": int(order["heads"]),
        "corridas": sum(item["runs"] for item in design_items),
        "minutos_maquina": sum(
            item["machine_minutes"] for item in design_items
        ),
        "minutos_manuales_fuera_ciclo": sum(
            item["setup_out_minutes"]
            + item["piece_manual_out_minutes"]
            + item["order_manual_share_minutes"]
            for item in design_items
        ),
        "minutos_manuales_pedido_fuera_ciclo": float(
            order.get("order_manual_out_minutes", 0.0)
        ),
        "minutos_manuales_dentro_ciclo": sum(
            item["in_cycle_manual_minutes"] for item in design_items
        ),
        "minutos_taller": total_shop_minutes,
        "minutos_operador": sum(
            item["operator_minutes"] for item in design_items
        ),
        "minutos_recurso_combinados": total_billable_minutes,
        "tarifa_equilibrio_minuto": financial["breakeven_rate"],
        "tarifa_minima_minuto": financial["min_rate"],
        "tarifa_deseada_minuto": financial["desired_rate"],
        "tarifa_unica_minuto_recurso": financial["allocation_rate"],
        "costos_indirectos_mensuales": financial["monthly_pool"],
        "pago_mensual_operador": financial["monthly_labor_pool"],
        "costo_capacidad_combinada_pedido": sum(
            item["allocation_cost"] for item in design_items
        ),
        "materiales": materials_total,
        "otros_directos": extras_total,
        "costo_equilibrio_total": breakeven_total,
        "costo_equilibrio_unitario": breakeven_total / quantity,
        "precio_minimo_sin_iva": min_subtotal,
        "precio_deseado_sin_iva": desired_subtotal,
        "costo_total": cost_total,
        "costo_unitario_base": cost_total / quantity,
        "aplica_margen_adicional": apply_margin,
        "margen_pct": float(eff_margin_pct),
        "aplica_descuento": apply_discount,
        "descuento_pct": float(eff_discount_pct),
        "subtotal_antes_descuento": gross_before_discount,
        "descuento_importe": discount_amount,
        "subtotal_sin_iva": subtotal_sin_iva,
        "aplica_iva": apply_vat,
        "iva_pct": vat_rate_pct,
        "iva_importe": vat_amount,
        "precio_total": total_con_iva,
        "precio_unitario": total_con_iva / quantity,
        "leyenda_pie_pdf": footer_note,
        "fecha_entrega": order["delivery_date"].isoformat(),
        "cliente": order["client_name"],
        "telefono": order["client_phone"],
        "correo": order["client_email"],
        "direccion": order.get("client_address", ""),
        "notas_cliente": order.get("client_notes", ""),
        "cliente_snapshot": dict(order.get("client_snapshot") or {}),
        "estado": order["quote_status"],
        "folio": order["quote_folio"],
        "client_id": order["client_id"],
        "disenos": design_items,
    }


def render_quote_page():
    top_bar = st.columns([1.5, 4.5])
    with top_bar[0]:
        st.button(
            "Nueva cotización (usar Configuración General)",
            on_click=_start_new_quote,
            key="start_new_quote",
            use_container_width=True,
        )
    _restore_quote()
    ctx = _ensure_quote_context()

    if st.session_state.get("quote_loaded_from_history"):
        with top_bar[1]:
            st.info(
                "Estás viendo una cotización cargada del Historial con los "
                "costos, materiales y tarifas guardados en su snapshot original. "
                "Usa 'Nueva cotización' para volver a los valores vigentes del taller."
            )

    pending_folio = st.session_state.pop("pending_quote_folio", None)
    if pending_folio:
        st.session_state["quote_folio"] = pending_folio
    confirmation_key = st.session_state.pop(
        "quote_confirmation_key_to_reset", None
    )
    if confirmation_key:
        st.session_state[confirmation_key] = False
    saved_message = st.session_state.pop("quote_saved_message", None)
    if saved_message:
        st.success(saved_message)

    _render_quote_scenario_and_overrides(ctx)
    financial = calculate_financial_config(context=ctx)
    st.caption(
        f"Tarifas por minuto en esta cotización ({financial['productive_minutes']:,.0f} min/mes) — "
        f"**Tu costo (Equilibrio):** ${financial['breakeven_rate']:,.4f}/min · "
        f"**Escenario Mínimo:** ${financial['min_rate']:,.4f}/min · "
        f"**Escenario Deseado:** ${financial['desired_rate']:,.4f}/min"
    )

    order = render_order_config(
        default_heads=ctx["heads"],
        default_simultaneous=ctx["machine_heads_note"],
        default_apply_vat=ctx["apply_vat_default"],
        default_vat_rate=ctx["vat_rate_pct"],
    )
    materials = ctx["materials"]
    design_items = render_designs(
        materials,
        default_heads=order["heads"],
        default_simultaneous=order["machine_heads_note"],
        backing_margin_cm=ctx["backing_margin_cm_per_side"],
        default_thread_waste_pct=ctx["thread_waste_pct_default"],
    )
    render_direct_cost_config(templates=ctx["direct_cost_templates"])
    extras, extras_total = get_direct_cost_config(
        templates=ctx["direct_cost_templates"]
    )
    adjustments = render_quote_adjustments_config(
        default_apply_margin=ctx["apply_extra_margin_default"],
        default_margin_pct=ctx["extra_margin_pct_default"],
        default_apply_discount=ctx["apply_discount_default"],
        default_discount_pct=ctx["discount_pct_default"],
    )

    calculated_items, material_detail, materials_total = (
        calculate_multi_design_quote(
            design_items,
            materials,
            extras_total,
            financial,
            default_heads=order["heads"],
            default_simultaneous=order["machine_heads_note"],
            order_manual_out_minutes=order["order_manual_out_minutes"],
            apply_extra_margin=adjustments["apply_extra_margin"],
            extra_margin_pct=adjustments["extra_margin_pct"],
            apply_discount=adjustments["apply_discount"],
            discount_pct=adjustments["discount_pct"],
        )
    )

    designs_complete = bool(design_items) and all(
        item["nombre"].strip()
        and item["subcategory_id"] is not None
        and item["codigo"].startswith(
            f"{item['category_id']}-{item['subcategory_id']:04d}-"
        )
        and item["ancho_cm"] > 0
        and item["alto_cm"] > 0
        for item in design_items
    )

    vat_factor = (
        1.0 + (order["vat_rate_pct"] / 100.0) if order["apply_vat"] else 1.0
    )

    st.header("Resultado comparativo por diseño")
    display = pd.DataFrame([
        {
            "Código": item["codigo"],
            "Diseño": item["nombre"] or "Sin nombre",
            "Piezas": item["cantidad"],
            "Cab. ef.": item["effective_heads"],
            "Corridas": item["runs"],
            "Min taller": item["shop_minutes"],
            "Materiales ($)": item["materiales_total"],
            "Tu costo / pza ($)": item["breakeven_unit"],
            "Mínimo / pza ($)": item["min_price_unit"] * vat_factor,
            "Deseado / pza ($)": item["desired_price_unit"] * vat_factor,
            "Precio cotizado / pza ($)": item["price_unit"] * vat_factor,
            "Importe línea ($)": item["price_total"] * vat_factor,
        }
        for item in calculated_items
    ])
    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Min taller": st.column_config.NumberColumn(format="%.2f"),
            "Materiales ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Tu costo / pza ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Mínimo / pza ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Deseado / pza ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Precio cotizado / pza ($)": st.column_config.NumberColumn(
                format="$%.2f"
            ),
            "Importe línea ($)": st.column_config.NumberColumn(format="$%.2f"),
        },
    )

    st.subheader("Tabulador de tu costo y precios por cantidad")
    vol_text = st.text_input(
        "Cantidades a simular en el tabulador",
        key="quote_volume_quantities_text",
        help="Separa las cantidades con coma, ej. 1, 2, 3, 4, 6, 10, 12, 24, 50, 100.",
    )
    try:
        sim_quantities = parse_quantities_text(
            vol_text, fallback=ctx["volume_quantities"]
        )
    except ValueError as err:
        st.warning(str(err))
        sim_quantities = list(ctx["volume_quantities"])

    for idx, item in enumerate(calculated_items, start=1):
        label = item["nombre"] or f"Diseño {idx}"
        with st.expander(
            f"Tabulador por volumen — {item['codigo'] or 'Sin código'} · {label}",
            expanded=(idx == 1),
        ):
            schedule_df = calculate_volume_schedule(
                item,
                materials,
                financial,
                None,
                sim_quantities,
                default_heads=order["heads"],
                default_simultaneous=order["machine_heads_note"],
                fixed_direct_cost=item["otros_directos_asignados"],
                order_manual_minutes=order["order_manual_out_minutes"]
                / max(1, len(calculated_items)),
                apply_extra_margin=adjustments["apply_extra_margin"],
                extra_margin_pct=adjustments["extra_margin_pct"],
                apply_discount=adjustments["apply_discount"],
                discount_pct=adjustments["discount_pct"],
                apply_vat=order["apply_vat"],
                vat_rate_pct=order["vat_rate_pct"],
            )
            st.dataframe(
                schedule_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Minutos taller": st.column_config.NumberColumn(
                        format="%.2f"
                    ),
                    "Materiales ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Tu costo / pza ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Tu costo total ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Precio Mínimo / pza ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Total Mínimo ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Precio Deseado / pza ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Total Deseado ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                },
            )

    with st.expander("Desglose técnico completo de materiales, tiempos y otros costos directos"):
        total_machine_min = sum(i["machine_minutes"] for i in calculated_items)
        total_out_manual_min = sum(
            i["setup_out_minutes"]
            + i["piece_manual_out_minutes"]
            + i["order_manual_share_minutes"]
            for i in calculated_items
        )
        total_in_cycle_min = sum(
            i["in_cycle_manual_minutes"] for i in calculated_items
        )
        total_shop_min = sum(i["shop_minutes"] for i in calculated_items)
        dcols = st.columns(4)
        dcols[0].metric("Minutos de máquina", f"{total_machine_min:,.2f} min")
        dcols[1].metric(
            "Manual fuera de ciclo (cobrable)",
            f"{total_out_manual_min:,.2f} min",
        )
        dcols[2].metric(
            "Manual dentro de ciclo (informativo)",
            f"{total_in_cycle_min:,.2f} min",
        )
        dcols[3].metric(
            "Total minutos de taller", f"{total_shop_min:,.2f} min"
        )
        if not material_detail.empty:
            st.markdown("**Detalle consolidado de materiales**")
            st.dataframe(
                material_detail,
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

    quote = _build_quote_payload(
        calculated_items,
        order,
        financial,
        materials_total,
        extras_total,
        adjustments,
        ctx["quote_footer_note"],
    )

    st.subheader("Total de la cotización")
    summary_cols = st.columns(4)
    summary_cols[0].metric("Piezas totales", f"{quote['cantidad']:,}")
    summary_cols[1].metric(
        "Tu Costo Real total (Equilibrio)",
        f"${quote['costo_equilibrio_total']:,.2f}",
        f"${quote['costo_equilibrio_unitario']:,.2f} / pza",
    )
    summary_cols[2].metric(
        "Referencia Escenario Mínimo",
        f"${quote['precio_minimo_sin_iva'] * vat_factor:,.2f}",
        f"${(quote['precio_minimo_sin_iva'] * vat_factor) / quote['cantidad']:,.2f} / pza",
    )
    summary_cols[3].metric(
        "Referencia Escenario Deseado",
        f"${quote['precio_deseado_sin_iva'] * vat_factor:,.2f}",
        f"${(quote['precio_deseado_sin_iva'] * vat_factor) / quote['cantidad']:,.2f} / pza",
    )

    has_discount_active = (
        quote["aplica_descuento"] and int(quote["descuento_pct"]) > 0
    )
    if has_discount_active:
        disc_cols = st.columns(3)
        disc_cols[0].metric(
            "Importe antes de descuento",
            f"${quote['subtotal_antes_descuento']:,.2f}",
        )
        disc_cols[1].metric(
            f"Descuento ({int(quote['descuento_pct'])}%)",
            f"-${quote['descuento_importe']:,.2f}",
        )
        disc_cols[2].metric(
            "Subtotal con descuento (sin IVA)",
            f"${quote['subtotal_sin_iva']:,.2f}",
        )

    if quote["aplica_iva"]:
        price_cols = st.columns(4)
        price_cols[0].metric(
            "Subtotal sin IVA", f"${quote['subtotal_sin_iva']:,.2f}"
        )
        price_cols[1].metric(
            f"IVA ({quote['iva_pct']:.2f}%)", f"${quote['iva_importe']:,.2f}"
        )
        price_cols[2].metric(
            "Precio promedio c/IVA", f"${quote['precio_unitario']:,.2f}"
        )
        price_cols[3].metric(
            "TOTAL COTIZADO (c/IVA)", f"${quote['precio_total']:,.2f}"
        )
    else:
        price_cols = st.columns(2)
        price_cols[0].metric(
            "Precio promedio por pieza (sin IVA)",
            f"${quote['precio_unitario']:,.2f}",
        )
        price_cols[1].metric(
            "TOTAL COTIZADO (sin IVA)", f"${quote['precio_total']:,.2f}"
        )

    issues = validate_quote(
        order["machine_heads_note"],
        order["heads"],
        material_detail,
        financial["combined_productive_minutes"],
        None,
        material_catalog=materials,
        design_items=design_items,
        monthly_costs=ctx["monthly_costs"],
        idle_pct_status=ctx["idle_pct_status"],
        calculated_items=calculated_items,
    )
    certainty = collect_data_certainty_notices(
        monthly_costs=ctx["monthly_costs"],
        material_catalog=materials,
        idle_pct_status=ctx["idle_pct_status"],
        personal_tax_note_enabled=ctx["personal_tax_note_enabled"],
    )
    if issues:
        for issue in issues:
            st.warning(issue)
    else:
        st.success(
            "Cotización validada sin errores ni costos pendientes."
        )
    for note in certainty["notes"]:
        st.info(note)

    csv_bytes = pd.DataFrame(calculated_items).to_csv(
        index=False
    ).encode("utf-8-sig")
    snapshot = dict(quote)
    snapshot.update({
        "monthly_costs": ctx["monthly_costs"].to_dict(orient="records"),
        "materials": materials.to_dict(orient="records"),
        "extras": extras.to_dict(orient="records"),
        "design_items": design_items,
        "avisos_validacion": issues,
        "notas_supuestos": certainty["notes"],
        "widget_values": {
            "monthly_goal": financial["monthly_goal_input"],
            "monthly_goal_min": financial["monthly_goal_min"],
            "monthly_goal_desired": financial["monthly_goal_desired"],
            "active_goal_scenario": financial["active_goal_scenario"],
            "idle_pct": financial["idle_pct"],
            "idle_pct_status": ctx["idle_pct_status"],
            "work_hours": financial["work_hours"],
            "work_days": financial["work_days"],
            "operator_monthly_pay": financial["operator_monthly_pay"],
            "separate_operator_resource": financial[
                "separate_operator_resource"
            ],
            "heads": order["heads"],
            "machine_heads_note": order["machine_heads_note"],
            "order_manual_out_minutes": order["order_manual_out_minutes"],
            "apply_extra_margin": adjustments["apply_extra_margin"],
            "extra_margin_pct": adjustments["extra_margin_pct"],
            "apply_discount": adjustments["apply_discount"],
            "discount_pct": adjustments["discount_pct"],
            "backing_margin_cm_per_side": ctx["backing_margin_cm_per_side"],
            "thread_waste_pct_default": ctx["thread_waste_pct_default"],
            "volume_quantities": sim_quantities,
            "apply_vat": order["apply_vat"],
            "vat_rate_pct": order["vat_rate_pct"],
            "quote_footer_note": ctx["quote_footer_note"],
            "delivery_date": order["delivery_date"].isoformat(),
        },
    })

    st.divider()
    st.subheader("Guardar y descargar")
    folio = order["quote_folio"].strip()
    updating = bool(folio and quote_exists(folio))
    confirmation = True
    if updating:
        st.warning(
            "Este folio ya existe. Al continuar, se actualizarán los datos "
            "guardados de esa cotización."
        )
        confirmation = st.checkbox(
            "Confirmo actualizar la cotización existente",
            key=f"confirm_update_quote_{folio}",
        )
    missing_requirements = []
    client_snap = order.get("client_snapshot") or {}
    has_valid_client = bool(
        order["client_id"] is not None
        or str(client_snap.get("nombres", "")).strip()
        or str(client_snap.get("empresa", "")).strip()
    )
    if not has_valid_client:
        missing_requirements.append(
            "Capturar Nombre(s) o Empresa del cliente, o seleccionar una ficha existente."
        )
    if not design_items:
        missing_requirements.append("Agregar al menos un diseño.")
    elif not designs_complete:
        for index, item in enumerate(design_items, start=1):
            if not item["nombre"].strip():
                missing_requirements.append(
                    f"Escribir el nombre del diseño {index}."
                )
            if item["subcategory_id"] is None:
                missing_requirements.append(
                    f"Seleccionar la subcategoría del diseño {index}."
                )
            if item["ancho_cm"] <= 0 or item["alto_cm"] <= 0:
                missing_requirements.append(
                    f"Capturar ancho y alto mayores a cero para el diseño {index}."
                )
    if updating and not confirmation:
        missing_requirements.append(
            "Confirmar la actualización de la cotización existente."
        )
    if st.button(
        "Confirmar actualización" if updating else "Guardar cotización",
        use_container_width=True,
        disabled=bool(missing_requirements),
        key="save_quote",
    ):
        resolved_client_id = order["client_id"]
        if resolved_client_id is None and order.get("auto_register_client"):
            resolved_client_id = create_client(order["client_snapshot"])
            snapshot["client_id"] = resolved_client_id
            if isinstance(snapshot.get("cliente_snapshot"), dict):
                snapshot["cliente_snapshot"]["id"] = resolved_client_id

        saved_quote_id = save_quote(
            folio,
            order["client_name"].strip(),
            order["client_phone"].strip(),
            order["client_email"].strip(),
            order["quote_status"],
            order["delivery_date"],
            snapshot,
            client_id=resolved_client_id,
        )
        saved_quote = get_quote(saved_quote_id)
        folio = saved_quote["folio"]
        message = (
            f"Cotización actualizada con folio {folio}."
            if updating
            else f"Cotización guardada con folio {folio}."
        )
        st.session_state["pending_quote_load"] = json.loads(
            saved_quote["datos_json"]
        )
        st.session_state["pending_quote_folio"] = folio
        st.session_state["quote_saved_message"] = message
        if updating:
            st.session_state["quote_confirmation_key_to_reset"] = (
                f"confirm_update_quote_{folio}"
            )
        st.rerun()
    if missing_requirements:
        st.caption("Para habilitar el guardado falta:")
        for requirement in missing_requirements:
            st.markdown(f"- {requirement}")
    client_pdf, internal_pdf = build_quote_pdfs(snapshot)
    cols = st.columns(3)
    cols[0].download_button(
        "PDF para cliente",
        data=client_pdf,
        file_name="cotizacion_cliente.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )
    cols[1].download_button(
        "PDF interno",
        data=internal_pdf,
        file_name="cotizacion_interna.pdf",
        mime="application/pdf",
        use_container_width=True,
    )
    cols[2].download_button(
        "Diseños CSV",
        data=csv_bytes,
        file_name="cotizacion_disenos.csv",
        mime="text/csv",
        use_container_width=True,
    )

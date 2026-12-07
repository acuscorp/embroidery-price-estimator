import copy
from datetime import date, datetime
import json
import re
import sqlite3

import pandas as pd
import streamlit as st

from exports.pdf_export import build_quote_pdfs
from models.designs import LEGACY_DESIGN_CATEGORIES
from repositories.client_repository import create_client
from repositories.configuration_repository import (
    MATERIAL_COLUMNS,
    MONTHLY_COST_COLUMNS,
    QUOTE_MODES,
    TIME_RATE_TIER_COLUMNS,
    get_design_categories,
    with_default_configuration,
)
from repositories.quote_repository import (
    delete_quote_by_folio,
    get_quote,
    quote_exists,
    save_quote,
)
from services.quote_calculations import (
    calculate_multi_design_quote,
    calculate_quick_multi_design_quote,
    collect_data_certainty_notices,
    evaluate_locked_quote_real_cost,
    minutes_to_hms,
    validate_quote,
    validate_time_rate_tiers,
)
from views.configuration.designs import new_design_item, render_designs
from views.configuration.direct_costs import (
    build_initial_quote_extras,
    get_direct_cost_config,
    render_direct_cost_config,
)
from views.configuration.financial import (
    calculate_financial_config,
)
from views.configuration.margin import render_quote_adjustments_config
from views.configuration.order import render_order_config
from views.configuration.state import (
    load_resolved_configuration,
)


QUOTE_MODE_LABELS = {
    "rapida": "Cotización Rápida (por tiempo)",
    "detallada": "Cotización Detallada",
}


def _fresh_quote_context(base_config=None):
    cfg = (
        with_default_configuration(base_config)
        if base_config
        else load_resolved_configuration()
    )
    return {
        "monthly_costs": pd.DataFrame(
            cfg["monthly_costs"], columns=MONTHLY_COST_COLUMNS
        ),
        "materials": pd.DataFrame(cfg["materials"], columns=MATERIAL_COLUMNS),
        "time_rate_tiers": pd.DataFrame(
            cfg["time_rate_tiers"], columns=TIME_RATE_TIER_COLUMNS
        ),
        "default_quote_mode": str(cfg.get("default_quote_mode", "rapida")),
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
        "direct_cost_templates": copy.deepcopy(cfg["direct_cost_templates"]),
        "vat_rate_pct": float(cfg["vat_rate_pct"]),
        "apply_vat_default": bool(cfg["apply_vat_default"]),
        "personal_tax_note_enabled": bool(cfg["personal_tax_note_enabled"]),
        "quote_footer_note": str(cfg["quote_footer_note"]),
    }


def _extract_commercial_snapshot(payload):
    existing_locked = payload.get("comercial_respetado")
    if isinstance(existing_locked, dict) and "precio_total" in existing_locked:
        return copy.deepcopy(existing_locked)

    lines_map = []
    for item in payload.get("disenos", []):
        if not isinstance(item, dict):
            continue
        lines_map.append({
            "id": item.get("id"),
            "codigo": item.get("codigo", ""),
            "cantidad": int(item.get("cantidad", 1) or 1),
            "gross_price_unit": float(
                item.get("gross_price_unit", item.get("price_unit", 0.0)) or 0.0
            ),
            "gross_price_total": float(
                item.get("gross_price_total", item.get("price_total", 0.0)) or 0.0
            ),
            "discount_amount": float(item.get("discount_amount", 0.0) or 0.0),
            "price_unit": float(item.get("price_unit", 0.0) or 0.0),
            "price_total": float(item.get("price_total", 0.0) or 0.0),
            "descuento_pct": float(item.get("descuento_pct", 0.0) or 0.0),
            "margen_pct": float(item.get("margen_pct", 0.0) or 0.0),
            "max_discount_pct": int(item.get("max_discount_pct", 0) or 0),
            "tarifa_minuto_aplicada": float(
                item.get("tarifa_minuto_aplicada", 0.0) or 0.0
            ),
            "tramo_tiempo_aplicado": str(
                item.get("tramo_tiempo_aplicado", "") or ""
            ),
            "digitalizacion_importe": float(item.get("digitalizacion_importe", 0.0) or 0.0),
        })
    subtotal_sin_iva = float(
        payload.get("subtotal_sin_iva", payload.get("precio_total", 0.0)) or 0.0
    )
    return {
        "aplica_margen_adicional": bool(
            payload.get("aplica_margen_adicional", False)
        ),
        "margen_pct": float(payload.get("margen_pct", 0.0) or 0.0),
        "aplica_descuento": bool(payload.get("aplica_descuento", False)),
        "descuento_pct": float(payload.get("descuento_pct", 0.0) or 0.0),
        "descuento_maximo_pct": float(
            payload.get("descuento_maximo_pct", 0.0) or 0.0
        ),
        "descuento_maximo_importe": float(
            payload.get("descuento_maximo_importe", 0.0) or 0.0
        ),
        "subtotal_antes_descuento": float(
            payload.get("subtotal_antes_descuento", subtotal_sin_iva) or 0.0
        ),
        "descuento_importe": float(payload.get("descuento_importe", 0.0) or 0.0),
        "subtotal_sin_iva": subtotal_sin_iva,
        "aplica_iva": bool(payload.get("aplica_iva", False)),
        "iva_pct": float(payload.get("iva_pct", 16.0) or 16.0),
        "iva_importe": float(payload.get("iva_importe", 0.0) or 0.0),
        "precio_total": float(payload.get("precio_total", subtotal_sin_iva) or 0.0),
        "precio_unitario": float(payload.get("precio_unitario", 0.0) or 0.0),
        "lineas": lines_map,
        "cargos_directos_categoria": copy.deepcopy(payload.get("cargos_directos_categoria", [])),
        "digitalizacion_total": float(payload.get("digitalizacion_total", 0.0) or 0.0),
        "cargos_directos_total": float(payload.get("cargos_directos_total", 0.0) or 0.0),
    }


def _ensure_quote_context():
    if "quote_ctx" not in st.session_state:
        ctx = _fresh_quote_context()
        st.session_state["quote_ctx"] = ctx
        st.session_state["quote_extras"] = build_initial_quote_extras(
            ctx["direct_cost_templates"]
        )
        default_mode = (
            ctx["default_quote_mode"]
            if ctx["default_quote_mode"] in QUOTE_MODES
            else "rapida"
        )
        st.session_state["quote_active_mode"] = default_mode
        st.session_state["quote_mode_selector"] = default_mode
        st.session_state["quote_real_cost_status"] = (
            "pendiente" if default_mode == "rapida" else "completo"
        )
        st.session_state["quote_locked_commercial"] = None
        st.session_state["quote_complete_real_cost_toggle"] = False
        st.session_state["quote_unlock_commercial_price"] = False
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
    return st.session_state["quote_ctx"]


def _start_new_quote():
    keys_to_clear = [
        key
        for key in list(st.session_state.keys())
        if key.startswith(
            (
                "quote_",
                "design_",
                "confirm_update_quote_",
                "confirm_delete_active_quote_",
            )
        )
        or key
        in {
            "pending_quote_load",
            "pending_quote_metadata",
            "pending_quote_source",
            "delivery_date",
        }
    ]
    for key in keys_to_clear:
        st.session_state.pop(key, None)


def _restore_quote():
    if "pending_quote_load" in st.session_state:
        loaded = copy.deepcopy(st.session_state.pop("pending_quote_load"))
        widget_values = loaded.get("widget_values") or {}

        loaded_mode = (
            str(loaded.get("modalidad_cotizacion") or "detallada")
            .strip()
            .casefold()
        )
        if loaded_mode not in QUOTE_MODES:
            loaded_mode = "detallada"
        default_cost_status = (
            "pendiente" if loaded_mode == "rapida" else "completo"
        )
        loaded_cost_status = (
            str(loaded.get("estado_costo_real") or default_cost_status)
            .strip()
            .casefold()
        )
        if loaded_cost_status not in ("pendiente", "completo"):
            loaded_cost_status = default_cost_status
        loaded_price_locked = bool(
            loaded.get("precio_comercial_bloqueado", False)
        )

        restored_cfg = {
            "monthly_costs": loaded.get("monthly_costs"),
            "materials": loaded.get("materials"),
            "margin_tiers": loaded.get("margin_tiers"),
            "time_rate_tiers": loaded.get("time_rate_tiers"),
            "default_quote_mode": loaded_mode,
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
        load_source = st.session_state.pop("pending_quote_source", "history")
        st.session_state["quote_loaded_from_history"] = (
            load_source == "history"
        )
        if "client_id" in loaded:
            st.session_state["quote_client_id"] = loaded.get("client_id")

        st.session_state["quote_active_mode"] = loaded_mode
        st.session_state["quote_mode_selector"] = loaded_mode
        st.session_state["quote_real_cost_status"] = loaded_cost_status
        st.session_state["quote_locked_commercial"] = (
            _extract_commercial_snapshot(loaded)
            if loaded_mode == "rapida"
            else None
        )
        st.session_state["quote_complete_real_cost_toggle"] = bool(
            loaded_mode == "rapida"
            and (loaded_cost_status == "completo" or loaded_price_locked)
        )
        st.session_state["quote_unlock_commercial_price"] = False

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
            "quote_time_tiers_override_editor",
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


def _apply_locked_commercial_to_items(calculated_items, locked_commercial):
    locked_lines = locked_commercial.get("lineas") or []
    by_id = {
        row.get("id"): row for row in locked_lines if row.get("id") is not None
    }
    merged = []
    for idx, item in enumerate(calculated_items):
        locked_row = by_id.get(item.get("id"))
        if locked_row is None and idx < len(locked_lines):
            locked_row = locked_lines[idx]
        updated = dict(item)
        if locked_row:
            qty = max(1, int(updated.get("cantidad", 1)))
            locked_total = float(locked_row.get("price_total", 0.0))
            locked_gross_total = float(
                locked_row.get("gross_price_total", locked_total)
            )
            updated["gross_price_total"] = locked_gross_total
            updated["gross_price_unit"] = locked_gross_total / qty
            updated["discount_amount"] = float(
                locked_row.get("discount_amount", 0.0)
            )
            updated["price_total"] = locked_total
            updated["price_unit"] = locked_total / qty
            updated["descuento_pct"] = float(
                locked_row.get("descuento_pct", 0.0)
            )
            updated["margen_pct"] = float(locked_row.get("margen_pct", 0.0))
            updated["max_discount_pct"] = int(
                locked_row.get("max_discount_pct", 0)
            )
            if locked_row.get("tarifa_minuto_aplicada"):
                updated["tarifa_minuto_aplicada"] = float(
                    locked_row["tarifa_minuto_aplicada"]
                )
            if locked_row.get("tramo_tiempo_aplicado"):
                updated["tramo_tiempo_aplicado"] = str(
                    locked_row["tramo_tiempo_aplicado"]
                )
            updated["digitalizacion_importe"] = float(
                locked_row.get(
                    "digitalizacion_importe",
                    updated.get("digitalizacion_importe", 0.0),
                ) or 0.0
            )
            updated["digitalizacion_importe"] = float(
                locked_row.get("digitalizacion_importe", updated.get("digitalizacion_importe", 0.0)) or 0.0
            )
        merged.append(updated)
    return merged


def _merge_time_price_lines(costed_items, commercial_items):
    """Use quick-mode sale prices while retaining detailed internal costing."""
    by_id = {row.get("id"): row for row in commercial_items}
    result = []
    price_fields = (
        "gross_price_total", "gross_price_unit", "discount_amount",
        "price_total", "price_unit", "descuento_pct", "margen_pct",
        "max_discount_pct", "tarifa_minuto_aplicada",
        "tramo_tiempo_aplicado", "meta_tramo_aplicada",
        "min_price_total", "desired_price_total",
    )
    for index, cost_row in enumerate(costed_items):
        price_row = by_id.get(cost_row.get("id"))
        if price_row is None and index < len(commercial_items):
            price_row = commercial_items[index]
        merged = dict(cost_row)
        if price_row:
            for field in price_fields:
                if field in price_row:
                    merged[field] = price_row[field]
        result.append(merged)
    return result


def _build_quote_payload(
    design_items,
    order,
    financial,
    materials_total,
    extras_total,
    adjustments,
    footer_note,
    *,
    quote_mode="detallada",
    real_cost_status="completo",
    locked_commercial=None,
    real_cost_eval=None,
    extras_rows=None,
):
    quantity = max(1, sum(item["cantidad"] for item in design_items))
    cost_total = sum(float(item.get("cost_total") or 0.0) for item in design_items)
    gross_before_discount = sum(
        float(item.get("gross_price_total", item["price_total"]) or 0.0)
        for item in design_items
    )
    discount_amount = sum(
        float(item.get("discount_amount", 0.0) or 0.0) for item in design_items
    )
    subtotal_diseno_neto = sum(
        float(item.get("price_total") or 0.0) for item in design_items
    )
    digitization_total = sum(
        float(item.get("digitalizacion_importe", 0.0) or 0.0)
        for item in design_items
    )
    category_charges = [
        {"concepto": str(row.get("Concepto", "Cargo directo")),
         "importe": float(row.get("Importe ($)", 0.0) or 0.0)}
        for row in (extras_rows or [])
        if bool(row.get("Activo", True)) and float(row.get("Importe ($)", 0.0) or 0.0) > 0
    ]
    category_total = sum(row["importe"] for row in category_charges)
    direct_charges_total = digitization_total + category_total
    subtotal_sin_iva = subtotal_diseno_neto + direct_charges_total
    min_subtotal = sum(
        float(item.get("min_price_total") or 0.0) for item in design_items
    )
    desired_subtotal = sum(
        float(item.get("desired_price_total") or 0.0) for item in design_items
    )

    is_cost_pending = real_cost_status == "pendiente"
    if is_cost_pending:
        breakeven_total = None
        breakeven_unit = None
    elif real_cost_eval is not None:
        breakeven_total = float(real_cost_eval["costo_equilibrio_total"])
        breakeven_unit = breakeven_total / quantity
    else:
        breakeven_total = sum(
            float(item.get("breakeven_total") or 0.0) for item in design_items
        )
        breakeven_unit = breakeven_total / quantity

    apply_margin = bool(adjustments["apply_extra_margin"])
    eff_margin_pct = int(adjustments["extra_margin_pct"]) if apply_margin else 0
    apply_discount = bool(adjustments["apply_discount"])
    eff_discount_pct = (
        min(int(item.get("descuento_pct", 0)) for item in design_items)
        if apply_discount and design_items
        else 0
    )
    max_discount_pct = (
        min(int(item.get("max_discount_pct", 0)) for item in design_items)
        if design_items
        else 0
    )

    apply_vat = bool(order.get("apply_vat", False))
    vat_rate_pct = float(order.get("vat_rate_pct", 16.0))
    vat_amount = subtotal_sin_iva * (vat_rate_pct / 100.0) if apply_vat else 0.0
    total_con_iva = subtotal_sin_iva + vat_amount
    unit_price = total_con_iva / quantity

    is_price_locked = locked_commercial is not None
    if is_price_locked:
        apply_margin = bool(
            locked_commercial.get("aplica_margen_adicional", False)
        )
        eff_margin_pct = int(
            round(float(locked_commercial.get("margen_pct", 0.0) or 0.0))
        )
        apply_discount = bool(locked_commercial.get("aplica_descuento", False))
        eff_discount_pct = int(
            round(float(locked_commercial.get("descuento_pct", 0.0) or 0.0))
        )
        max_discount_pct = int(
            round(
                float(locked_commercial.get("descuento_maximo_pct", 0.0) or 0.0)
            )
        )
        gross_before_discount = float(
            locked_commercial["subtotal_antes_descuento"]
        )
        discount_amount = float(locked_commercial["descuento_importe"])
        subtotal_sin_iva = float(locked_commercial["subtotal_sin_iva"])
        apply_vat = bool(locked_commercial["aplica_iva"])
        vat_rate_pct = float(locked_commercial["iva_pct"])
        vat_amount = float(locked_commercial["iva_importe"])
        total_con_iva = float(locked_commercial["precio_total"])
        unit_price = float(
            locked_commercial.get("precio_unitario", total_con_iva / quantity)
        )

    if is_cost_pending or breakeven_total is None:
        utilidad_real_total = None
    elif real_cost_eval is not None:
        utilidad_real_total = float(real_cost_eval["utilidad_real_total"])
    else:
        utilidad_real_total = subtotal_sin_iva - breakeven_total

    total_shop_minutes = sum(item["shop_minutes"] for item in design_items)
    total_billable_minutes = sum(
        item["combined_order_minutes"] for item in design_items
    )
    return {
        "snapshot_version": 3,
        "modalidad_cotizacion": quote_mode,
        "estado_costo_real": real_cost_status,
        "precio_comercial_bloqueado": is_price_locked,
        "comercial_respetado": (
            copy.deepcopy(locked_commercial) if is_price_locked else None
        ),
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
        "cargos_directos_categoria": category_charges,
        "digitalizacion_total": digitization_total,
        "cargos_directos_total": direct_charges_total,
        "subtotal_diseno_sin_iva": subtotal_diseno_neto,
        "costo_equilibrio_total": breakeven_total,
        "costo_equilibrio_unitario": breakeven_unit,
        "utilidad_real_total": utilidad_real_total,
        "precio_minimo_sin_iva": min_subtotal,
        "precio_deseado_sin_iva": desired_subtotal,
        "costo_total": cost_total,
        "costo_unitario_base": cost_total / quantity,
        "aplica_margen_adicional": apply_margin,
        "margen_pct": float(eff_margin_pct),
        "aplica_descuento": apply_discount,
        "descuento_pct": float(eff_discount_pct),
        "descuento_maximo_pct": float(max_discount_pct),
        "descuento_maximo_importe": (
            gross_before_discount * max_discount_pct / 100.0
        ),
        "subtotal_antes_descuento": gross_before_discount,
        "descuento_importe": discount_amount,
        "subtotal_sin_iva": subtotal_sin_iva,
        "aplica_iva": apply_vat,
        "iva_pct": vat_rate_pct,
        "iva_importe": vat_amount,
        "precio_total": total_con_iva,
        "precio_unitario": unit_price,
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
            width="stretch",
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
    deleted_message = st.session_state.pop("quote_deleted_message", None)
    if deleted_message:
        st.success(deleted_message)

    existing_folio = str(st.session_state.get("quote_folio") or "").strip()
    is_saved_quote = bool(existing_folio and quote_exists(existing_folio))

    with st.container(border=True):
        if not is_saved_quote:
            st.session_state.setdefault(
                "quote_mode_selector",
                st.session_state.get("quote_active_mode", "rapida"),
            )
            st.radio(
                "Modalidad de cotización",
                options=QUOTE_MODES,
                format_func=lambda m: QUOTE_MODE_LABELS[m],
                horizontal=True,
                key="quote_mode_selector",
                help=(
                    "Cotización Rápida calcula el precio al cliente por tiempo y "
                    "tramo de piezas iguales dejando el costo real pendiente; "
                    "Cotización Detallada solicita todos los insumos y entrega el "
                    "costo real desde el inicio."
                ),
            )
            active_mode = st.session_state["quote_mode_selector"]
            st.session_state["quote_active_mode"] = active_mode
            completing_real_cost = False
            locking_commercial_price = False
            effective_cost_status = (
                "pendiente" if active_mode == "rapida" else "completo"
            )
            if active_mode == "rapida":
                st.caption(
                    "Estado interno al guardar: **Costo real: Pendiente** "
                    "(podrás completar los insumos y tiempos reales más adelante "
                    "respetando el precio cotizado al cliente)."
                )
            else:
                st.caption(
                    "Estado interno al guardar: **Costo real: Completo**."
                )
        else:
            active_mode = st.session_state.get(
                "quote_active_mode", "detallada"
            )
            saved_cost_status = st.session_state.get(
                "quote_real_cost_status",
                "pendiente" if active_mode == "rapida" else "completo",
            )
            if active_mode == "rapida":
                badge = (
                    "Costo real: Pendiente"
                    if saved_cost_status == "pendiente"
                    else "Costo real: Completo"
                )
                st.markdown(
                    f"**Modalidad registrada:** {QUOTE_MODE_LABELS['rapida']} · "
                    f"**Estado actual:** `{badge}`"
                )
                completing_real_cost = st.checkbox(
                    "Completar / editar datos de costo real de producción "
                    "(respetando el precio ya cotizado al cliente)",
                    key="quote_complete_real_cost_toggle",
                )
                if completing_real_cost:
                    unlock_price = st.checkbox(
                        "Desbloquear y recalcular el precio comercial del cliente",
                        key="quote_unlock_commercial_price",
                    )
                    locking_commercial_price = not unlock_price
                    effective_cost_status = "completo"
                else:
                    locking_commercial_price = False
                    effective_cost_status = saved_cost_status
            else:
                st.markdown(
                    f"**Modalidad registrada:** {QUOTE_MODE_LABELS['detallada']} · "
                    "**Estado actual:** `Costo real: Completo`"
                )
                completing_real_cost = False
                locking_commercial_price = False
                effective_cost_status = "completo"

    render_compact_quick_ui = (active_mode == "rapida") and (
        not completing_real_cost
    )

    financial = calculate_financial_config(context=ctx)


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
        quick_mode=render_compact_quick_ui,
    )

    with st.expander(
        "Digitalización por diseño y otros costos directos por categoría",
        expanded=False,
    ):
        render_direct_cost_config(templates=ctx["direct_cost_templates"])
    extras, extras_total = get_direct_cost_config(
        templates=ctx["direct_cost_templates"]
    )

    real_cost_eval = None
    locked_commercial_active = None

    if render_compact_quick_ui:
        base_items, _ = calculate_quick_multi_design_quote(
            design_items,
            0.0,
            financial,
            ctx["time_rate_tiers"],
        )
        max_discount_pct = min(
            (item["max_discount_pct"] for item in base_items),
            default=0,
        )
        adjustments = render_quote_adjustments_config(
            default_apply_margin=ctx["apply_extra_margin_default"],
            default_margin_pct=ctx["extra_margin_pct_default"],
            default_apply_discount=ctx["apply_discount_default"],
            default_discount_pct=ctx["discount_pct_default"],
            max_discount_pct=max_discount_pct,
        )
        calculated_items, materials_total = calculate_quick_multi_design_quote(
            design_items,
            0.0,
            financial,
            ctx["time_rate_tiers"],
            apply_extra_margin=adjustments["apply_extra_margin"],
            extra_margin_pct=adjustments["extra_margin_pct"],
            apply_discount=adjustments["apply_discount"],
            discount_pct=adjustments["discount_pct"],
        )
        material_detail = pd.DataFrame()
    else:
        _, _, _ = calculate_multi_design_quote(
            design_items,
            materials,
            extras_total,
            financial,
            default_heads=order["heads"],
            default_simultaneous=order["machine_heads_note"],
            order_manual_out_minutes=order["order_manual_out_minutes"],
        )
        base_items, _ = calculate_quick_multi_design_quote(
            design_items, 0.0, financial, ctx["time_rate_tiers"]
        )
        max_discount_pct = min(
            (item["max_discount_pct"] for item in base_items),
            default=0,
        )
        if locking_commercial_price and st.session_state.get(
            "quote_locked_commercial"
        ):
            locked_commercial_active = copy.deepcopy(
                st.session_state["quote_locked_commercial"]
            )
            st.info(
                "El precio comercial ofrecido al cliente se mantiene congelado "
                "($0.00 de variación). Los insumos y tiempos capturados abajo "
                "calculan únicamente tu Costo Real de producción y tu utilidad real."
            )
            adjustments = {
                "apply_extra_margin": bool(
                    locked_commercial_active.get(
                        "aplica_margen_adicional", False
                    )
                ),
                "extra_margin_pct": int(
                    round(
                        float(locked_commercial_active.get("margen_pct", 0) or 0)
                    )
                ),
                "apply_discount": bool(
                    locked_commercial_active.get("aplica_descuento", False)
                ),
                "discount_pct": int(
                    round(
                        float(
                            locked_commercial_active.get("descuento_pct", 0) or 0
                        )
                    )
                ),
                "max_discount_pct": int(
                    round(
                        float(
                            locked_commercial_active.get(
                                "descuento_maximo_pct", 0
                            )
                            or 0
                        )
                    )
                ),
            }
        else:
            adjustments = render_quote_adjustments_config(
                default_apply_margin=ctx["apply_extra_margin_default"],
                default_margin_pct=ctx["extra_margin_pct_default"],
                default_apply_discount=ctx["apply_discount_default"],
                default_discount_pct=ctx["discount_pct_default"],
                max_discount_pct=max_discount_pct,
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
        if locked_commercial_active is None:
            time_price_items, _ = calculate_quick_multi_design_quote(
                design_items,
                0.0,
                financial,
                ctx["time_rate_tiers"],
                apply_extra_margin=adjustments["apply_extra_margin"],
                extra_margin_pct=adjustments["extra_margin_pct"],
                apply_discount=adjustments["apply_discount"],
                discount_pct=adjustments["discount_pct"],
            )
            calculated_items = _merge_time_price_lines(calculated_items, time_price_items)
        if locked_commercial_active is not None:
            calculated_items = _apply_locked_commercial_to_items(
                calculated_items, locked_commercial_active
            )
            real_cost_eval = evaluate_locked_quote_real_cost(
                locked_commercial_active, calculated_items, financial
            )

    active_category_ids = set(get_design_categories())
    designs_complete = bool(design_items) and all(
        item["nombre"].strip()
        and item.get("category_id") in active_category_ids
        and item["subcategory_id"] is not None
        and str(item.get("codigo", "")).startswith(
            f"{item['category_id']}-{item['subcategory_id']:04d}-"
        )
        and item["ancho_cm"] > 0
        and item["alto_cm"] > 0
        and (
            not render_compact_quick_ui
            or float(item.get("bordado_minutos", 0.0) or 0.0) > 0
        )
        for item in design_items
    )

    effective_apply_vat = (
        bool(locked_commercial_active["aplica_iva"])
        if locked_commercial_active is not None
        else bool(order["apply_vat"])
    )
    effective_vat_rate = (
        float(locked_commercial_active["iva_pct"])
        if locked_commercial_active is not None
        else float(order["vat_rate_pct"])
    )
    vat_factor = (
        1.0 + (effective_vat_rate / 100.0) if effective_apply_vat else 1.0
    )

    st.subheader("Costos y precios por diseño")
    if render_compact_quick_ui:
        quick_prices = pd.DataFrame([
            {
                "Diseño": f"{item['codigo']} · {item['nombre'] or 'Sin nombre'}",
                "Piezas iguales": item["cantidad"],
                "Minutos corrida": item["bordado_minutos_efectivos"],
                "Tramo aplicado": item.get("tramo_tiempo_aplicado", "-"),
                "Tarifa tramo ($/min)": item.get("tarifa_minuto_aplicada", 0.0),
                "Precio base / pza ($)": item["gross_price_unit"] * vat_factor,
                "Descuento máximo (%)": item["max_discount_pct"],
                "Descuento aplicado (%)": item["descuento_pct"],
                "Precio final / pza ($)": item["price_unit"] * vat_factor,
                "Importe línea ($)": item["price_total"] * vat_factor,
            }
            for item in calculated_items
        ])
        if calculated_items:
            st.dataframe(
                quick_prices,
                width="stretch",
                hide_index=True,
                column_config={
                    "Piezas iguales": st.column_config.NumberColumn(format="%d"),
                    "Minutos corrida": st.column_config.NumberColumn(
                        format="%.2f"
                    ),
                    "Tarifa tramo ($/min)": st.column_config.NumberColumn(
                        format="$%.4f"
                    ),
                    "Precio base / pza ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Descuento máximo (%)": st.column_config.NumberColumn(
                        format="%.0f%%"
                    ),
                    "Descuento aplicado (%)": st.column_config.NumberColumn(
                        format="%.0f%%"
                    ),
                    "Precio final / pza ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Importe línea ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                },
            )
    else:
        design_prices = pd.DataFrame([
            {
                "Diseño": f"{item['codigo']} · {item['nombre'] or 'Sin nombre'}",
                "Piezas": item["cantidad"],
                "Corridas": item["runs"],
                "Minutos taller": item["shop_minutes"],
                "Tu costo / pza ($)": item["breakeven_unit"],
                "Tu costo total ($)": item["breakeven_total"],
                "Precio base / pza ($)": item["gross_price_unit"] * vat_factor,
                "Descuento máximo (%)": item["max_discount_pct"],
                "Descuento aplicado (%)": item["descuento_pct"],
                "Precio final / pza ($)": item["price_unit"] * vat_factor,
                "Importe línea ($)": item["price_total"] * vat_factor,
            }
            for item in calculated_items
        ])
        if calculated_items:
            st.dataframe(
                design_prices,
                width="stretch",
                hide_index=True,
                column_config={
                    "Piezas": st.column_config.NumberColumn(format="%d"),
                    "Corridas": st.column_config.NumberColumn(format="%d"),
                    "Minutos taller": st.column_config.NumberColumn(
                        format="%.2f"
                    ),
                    "Tu costo / pza ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Tu costo total ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Precio base / pza ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Descuento máximo (%)": st.column_config.NumberColumn(
                        format="%.0f%%"
                    ),
                    "Descuento aplicado (%)": st.column_config.NumberColumn(
                        format="%.0f%%"
                    ),
                    "Precio final / pza ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                    "Importe línea ($)": st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                },
            )
        else:
            st.info("Agrega un diseño para ver sus costos y precios.")

        if active_mode == "detallada":
            with st.expander(
                "Desglose técnico completo de materiales, tiempos y otros costos directos",
                expanded=True,
            ):
                total_machine_min = sum(
                    i["machine_minutes"] for i in calculated_items
                )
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
                dcols[0].metric(
                    "Minutos de máquina", f"{total_machine_min:,.2f} min"
                )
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
                        width="stretch",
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
        quote_mode=active_mode,
        real_cost_status=effective_cost_status,
        locked_commercial=locked_commercial_active,
        real_cost_eval=real_cost_eval,
        extras_rows=extras.to_dict(orient="records"),
    )

    st.subheader("Total de la cotización")
    summary_cols = st.columns(4)
    summary_cols[0].metric("Piezas totales", f"{quote['cantidad']:,}")
    if effective_cost_status == "pendiente":
        summary_cols[1].metric("Tu Costo Real", "Pendiente")
    else:
        summary_cols[1].metric(
            "Tu Costo Real total (Equilibrio)",
            f"${quote['costo_equilibrio_total']:,.2f}",
            f"${quote['costo_equilibrio_unitario']:,.2f} / pza",
        )
    summary_cols[2].metric(
        "Precio base",
        f"${quote['subtotal_antes_descuento'] * vat_factor:,.2f}",
        f"${(quote['subtotal_antes_descuento'] * vat_factor) / quote['cantidad']:,.2f} / pza",
    )
    if locked_commercial_active is not None and real_cost_eval is not None:
        summary_cols[3].metric(
            "Tu Utilidad libre real",
            f"${real_cost_eval['utilidad_real_total']:,.2f}",
            f"${real_cost_eval['utilidad_real_unitaria']:,.2f} / pza (sin IVA)",
        )
    else:
        summary_cols[3].metric(
            "Límite de descuento",
            f"{quote['descuento_maximo_pct']:.0f}%",
            f"${quote['descuento_maximo_importe']:,.2f} sin IVA",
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

    tier_issues = (
        validate_time_rate_tiers(ctx["time_rate_tiers"])
        if render_compact_quick_ui
        else []
    )
    if render_compact_quick_ui:
        certainty = collect_data_certainty_notices(
            monthly_costs=ctx["monthly_costs"],
            material_catalog=None,
            idle_pct_status=ctx["idle_pct_status"],
            personal_tax_note_enabled=ctx["personal_tax_note_enabled"],
        )
        issues = list(tier_issues) + list(certainty["warnings"])
        if financial["combined_productive_minutes"] <= 0:
            issues.append(
                "La capacidad productiva mensual debe ser mayor que cero."
            )
    else:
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
            calculated_items=(
                None if locked_commercial_active is not None else calculated_items
            ),
        )
        certainty = collect_data_certainty_notices(
            monthly_costs=ctx["monthly_costs"],
            material_catalog=materials,
            idle_pct_status=ctx["idle_pct_status"],
            personal_tax_note_enabled=ctx["personal_tax_note_enabled"],
        )

    if real_cost_eval is not None:
        for alert in real_cost_eval["alertas_rentabilidad"]:
            issues.append(alert)
            if real_cost_eval["debajo_equilibrio"]:
                st.error(alert)
            else:
                st.warning(alert)

    for issue in issues:
        if real_cost_eval is not None and issue in real_cost_eval["alertas_rentabilidad"]:
            continue
        st.warning(issue)
    if not issues:
        if effective_cost_status == "pendiente":
            st.info(
                "Cotización rápida lista para enviar al cliente (Costo real de producción: Pendiente)."
            )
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
        "time_rate_tiers": ctx["time_rate_tiers"].to_dict(orient="records"),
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
            "apply_extra_margin": quote["aplica_margen_adicional"],
            "extra_margin_pct": int(round(quote["margen_pct"])),
            "apply_discount": quote["aplica_descuento"],
            "discount_pct": int(round(quote["descuento_pct"])),
            "backing_margin_cm_per_side": ctx["backing_margin_cm_per_side"],
            "thread_waste_pct_default": ctx["thread_waste_pct_default"],
            "apply_vat": quote["aplica_iva"],
            "vat_rate_pct": quote["iva_pct"],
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
        if locked_commercial_active is not None:
            st.info(
                "Al guardar se actualizará el Costo Real interno a 'Completo' "
                "conservando intacto el precio ofrecido al cliente."
            )
        else:
            st.warning(
                "Este folio ya existe. Al continuar, se actualizarán los datos "
                "guardados de esa cotización."
            )
        confirmation = st.checkbox(
            "Confirmo actualizar la cotización existente",
            key=f"confirm_update_quote_{folio}",
        )
    missing_requirements = []
    if tier_issues:
        missing_requirements.append(
            "Corregir la tabla de tramos por tiempo antes de guardar."
        )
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
            if not item.get("category_id"):
                missing_requirements.append(
                    f"Seleccionar la categoría del diseño {index}."
                )
            elif item.get("category_id") not in active_category_ids:
                missing_requirements.append(
                    f"La categoría del diseño {index} está archivada; "
                    "reactívala o selecciona otra categoría."
                )
            if item["subcategory_id"] is None:
                missing_requirements.append(
                    f"Seleccionar la subcategoría del diseño {index}."
                )
            elif item.get("category_id") and not str(
                item.get("codigo", "")
            ).startswith(
                f"{item['category_id']}-{item['subcategory_id']:04d}-"
            ):
                missing_requirements.append(
                    f"El código del diseño {index} no coincide con su "
                    "categoría y subcategoría; vuelve a seleccionar ambas."
                )
            if item["ancho_cm"] <= 0 or item["alto_cm"] <= 0:
                missing_requirements.append(
                    f"Capturar ancho y alto mayores a cero para el diseño {index}."
                )
            if (
                render_compact_quick_ui
                and float(item.get("bordado_minutos", 0.0) or 0.0) <= 0
            ):
                missing_requirements.append(
                    f"Capturar un tiempo de corrida mayor a 0:00:00 para el diseño {index}."
                )
    if updating and not confirmation:
        missing_requirements.append(
            "Confirmar la actualización de la cotización existente."
        )

    save_btn_label = (
        "Guardar costo real completado"
        if (updating and locked_commercial_active is not None)
        else ("Confirmar actualización" if updating else "Guardar cotización")
    )
    if st.button(
        save_btn_label,
        width="stretch",
        disabled=bool(missing_requirements),
        key="save_quote",
    ):
        try:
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
            if saved_quote is None:
                raise ValueError(
                    "La cotización se guardó, pero no se pudo volver a leer."
                )
        except (ValueError, sqlite3.Error) as error:
            st.error(f"No se pudo guardar la cotización: {error}")
        else:
            folio = saved_quote["folio"]
            if updating and locked_commercial_active is not None:
                message = (
                    f"Costo real completado en la cotización {folio} "
                    "respetando el precio ofrecido al cliente."
                )
            elif updating:
                message = f"Cotización actualizada con folio {folio}."
            else:
                cost_tag = (
                    "Costo real: Pendiente"
                    if effective_cost_status == "pendiente"
                    else "Costo real: Completo"
                )
                message = f"Cotización guardada con folio {folio} ({cost_tag})."
            st.session_state["pending_quote_load"] = json.loads(
                saved_quote["datos_json"]
            )
            st.session_state["pending_quote_source"] = (
                "history"
                if st.session_state.get("quote_loaded_from_history")
                else "save"
            )
            st.session_state["pending_quote_metadata"] = {
                "folio": folio,
                "client_id": saved_quote.get("client_id"),
                "cliente": saved_quote["cliente"] or "",
                "telefono": saved_quote["telefono"] or "",
                "correo": saved_quote["correo"] or "",
                "estado": saved_quote["estado"],
            }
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

    safe_folio = (
        re.sub(r"[^A-Za-z0-9_-]+", "_", folio).strip("_")
        if folio
        else "borrador"
    )
    client_pdf, internal_pdf = build_quote_pdfs(snapshot)
    cols = st.columns(3)
    cols[0].download_button(
        "PDF para cliente",
        data=client_pdf,
        file_name=f"cotizacion_{safe_folio}_cliente.pdf",
        mime="application/pdf",
        type="primary",
        width="stretch",
    )
    cols[1].download_button(
        "PDF interno",
        data=internal_pdf,
        file_name=f"cotizacion_{safe_folio}_interna.pdf",
        mime="application/pdf",
        width="stretch",
    )
    cols[2].download_button(
        "Diseños CSV",
        data=csv_bytes,
        file_name=f"cotizacion_{safe_folio}_disenos.csv",
        mime="text/csv",
        width="stretch",
    )

    if updating:
        with st.expander(f"Eliminar cotización guardada ({folio})"):
            confirm_del_active = st.checkbox(
                f"Confirmo eliminar definitivamente la cotización {folio}",
                key=f"confirm_delete_active_quote_{folio}",
            )
            if st.button(
                "Eliminar esta cotización",
                key="delete_active_quote_btn",
                disabled=not confirm_del_active,
                width="stretch",
            ):
                try:
                    delete_quote_by_folio(folio)
                except (ValueError, sqlite3.Error) as error:
                    st.error(f"No se pudo eliminar la cotización: {error}")
                else:
                    _start_new_quote()
                    st.session_state["quote_deleted_message"] = (
                        f"Cotización {folio} eliminada."
                    )
                    st.rerun()

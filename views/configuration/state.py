import copy

import pandas as pd
import streamlit as st

from repositories.configuration_repository import (
    DIRECT_COST_TEMPLATE_COLUMNS,
    MATERIAL_COLUMNS,
    MONTHLY_COST_COLUMNS,
    QUOTE_MODES,
    TIME_RATE_TIER_COLUMNS,
    get_design_categories,
    get_configuration,
    save_configuration,
    with_default_configuration,
)
from services.quote_calculations import validate_time_rate_tiers


def load_resolved_configuration():
    return with_default_configuration(get_configuration())


def ensure_configuration_state():
    if st.session_state.get("configuration_state_loaded"):
        return

    configuration = load_resolved_configuration()
    st.session_state["monthly_costs"] = pd.DataFrame(
        configuration["monthly_costs"], columns=MONTHLY_COST_COLUMNS
    )
    st.session_state["materials"] = pd.DataFrame(
        configuration["materials"], columns=MATERIAL_COLUMNS
    )
    st.session_state["cfg_direct_cost_templates"] = pd.DataFrame(
        configuration["direct_cost_templates"],
        columns=DIRECT_COST_TEMPLATE_COLUMNS,
    )
    st.session_state["time_rate_tiers"] = pd.DataFrame(
        configuration["time_rate_tiers"],
        columns=TIME_RATE_TIER_COLUMNS,
    )
    scalar_keys = (
        "monthly_goal_min",
        "monthly_goal_desired",
        "active_goal_scenario",
        "monthly_goal",
        "idle_pct",
        "idle_pct_status",
        "work_hours",
        "work_days",
        "operator_monthly_pay",
        "separate_operator_resource",
        "default_quote_mode",
        "material_units",
        "backing_margin_cm_per_side",
        "thread_waste_pct_default",
        "heads",
        "machine_heads_note",
        "apply_extra_margin_default",
        "extra_margin_pct_default",
        "apply_discount_default",
        "discount_pct_default",
        "volume_quantities",
        "vat_rate_pct",
        "apply_vat_default",
        "personal_tax_note_enabled",
        "quote_footer_note",
    )
    for name in scalar_keys:
        st.session_state[name] = copy.deepcopy(configuration[name])
    st.session_state["cfg_volume_quantities_text"] = ", ".join(
        str(q) for q in configuration["volume_quantities"]
    )
    st.session_state["cfg_material_units_text"] = ", ".join(
        configuration["material_units"]
    )
    st.session_state["configuration_state_loaded"] = True


def reload_configuration_state():
    for key in (
        "monthly_cost_editor",
        "materials_editor",
        "cfg_direct_cost_templates_editor",
        "time_rate_tiers_editor",
    ):
        st.session_state.pop(key, None)
    st.session_state["configuration_state_loaded"] = False
    ensure_configuration_state()


def parse_quantities_text(raw_text, fallback=None):
    parts = [
        token.strip()
        for token in str(raw_text or "").replace(";", ",").split(",")
        if token.strip()
    ]
    parsed = []
    for token in parts:
        val = int(token)
        if val < 1:
            raise ValueError("Las cantidades del tabulador deben ser enteros >= 1.")
        parsed.append(val)
    unique_sorted = sorted(set(parsed))
    if not unique_sorted:
        return list(fallback or [1, 2, 3, 4, 6, 10, 12, 24, 50, 100])
    return unique_sorted


def persist_configuration_state():
    ensure_configuration_state()
    volume_quantities = parse_quantities_text(
        st.session_state.get("cfg_volume_quantities_text", "")
    )
    units_raw = [
        u.strip()
        for u in str(st.session_state.get("cfg_material_units_text", "")).split(",")
        if u.strip()
    ]
    if not units_raw:
        raise ValueError("Debes definir al menos una unidad de material.")

    design_categories = get_design_categories()
    if not design_categories:
        raise ValueError("Debes conservar al menos una categoría de diseño.")

    raw_time_tiers = st.session_state.time_rate_tiers.to_dict(orient="records")
    tier_issues = validate_time_rate_tiers(raw_time_tiers)
    if tier_issues:
        raise ValueError(" ".join(tier_issues))
    default_mode = str(
        st.session_state.get("default_quote_mode", "rapida")
    ).strip().casefold()
    if default_mode not in QUOTE_MODES:
        default_mode = "rapida"

    scenario = st.session_state.get("active_goal_scenario", "deseado")
    if scenario == "minimo":
        active_goal = float(st.session_state.monthly_goal_min)
    elif scenario == "deseado":
        active_goal = float(st.session_state.monthly_goal_desired)
    else:
        active_goal = float(st.session_state.monthly_goal)
    st.session_state.monthly_goal = active_goal

    configuration = {
        "monthly_costs": st.session_state.monthly_costs.to_dict(orient="records"),
        "monthly_goal_min": float(st.session_state.monthly_goal_min),
        "monthly_goal_desired": float(st.session_state.monthly_goal_desired),
        "active_goal_scenario": scenario,
        "monthly_goal": active_goal,
        "idle_pct": float(st.session_state.idle_pct),
        "idle_pct_status": st.session_state.idle_pct_status,
        "work_hours": float(st.session_state.work_hours),
        "work_days": int(st.session_state.work_days),
        "operator_monthly_pay": float(st.session_state.operator_monthly_pay),
        "separate_operator_resource": bool(
            st.session_state.separate_operator_resource
        ),
        "default_quote_mode": default_mode,
        "time_rate_tiers": raw_time_tiers,
        "materials": st.session_state.materials.to_dict(orient="records"),
        "material_units": list(dict.fromkeys(units_raw)),
        "backing_margin_cm_per_side": float(
            st.session_state.backing_margin_cm_per_side
        ),
        "thread_waste_pct_default": float(
            st.session_state.thread_waste_pct_default
        ),
        "heads": int(st.session_state.heads),
        "machine_heads_note": bool(st.session_state.machine_heads_note),
        "apply_extra_margin_default": bool(
            st.session_state.apply_extra_margin_default
        ),
        "extra_margin_pct_default": int(
            st.session_state.extra_margin_pct_default
        ),
        "apply_discount_default": bool(
            st.session_state.apply_discount_default
        ),
        "discount_pct_default": int(st.session_state.discount_pct_default),
        "volume_quantities": volume_quantities,
        "direct_cost_templates": (
            st.session_state.cfg_direct_cost_templates.to_dict(orient="records")
        ),
        "design_categories": design_categories,
        "vat_rate_pct": float(st.session_state.vat_rate_pct),
        "apply_vat_default": bool(st.session_state.apply_vat_default),
        "personal_tax_note_enabled": bool(
            st.session_state.personal_tax_note_enabled
        ),
        "quote_footer_note": str(st.session_state.quote_footer_note).strip(),
    }
    save_configuration(configuration)
    st.session_state["volume_quantities"] = volume_quantities
    st.session_state["material_units"] = list(dict.fromkeys(units_raw))

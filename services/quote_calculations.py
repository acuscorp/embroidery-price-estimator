import math
from decimal import Decimal, ROUND_FLOOR
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    import pandas as pd
except ImportError:  # pragma: no cover - fallback when pandas is unavailable
    pd = None

from models.designs import DesignPriceResult
from services.domain_rules import prorate_cents


MATERIAL_DETAIL_COLUMNS = [
    "Material",
    "Activo",
    "Contenido presentación",
    "Consumo/pieza",
    "Merma (%)",
    "Consumo total",
    "Unidad",
    "Costo por unidad ($)",
    "Costo total ($)",
]


def _to_records(table: Any) -> List[Dict[str, Any]]:
    if table is None:
        return []
    if isinstance(table, list):
        return [dict(row) for row in table if isinstance(row, dict)]
    if pd is not None and isinstance(table, pd.DataFrame):
        if table.empty:
            return []
        return table.to_dict(orient="records")
    return list(table)


def _to_table(rows: List[Dict[str, Any]], columns: Sequence[str]) -> Any:
    if pd is not None:
        return pd.DataFrame(rows, columns=list(columns))
    return rows


def _finite_float(value: Any) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, str) and not value.strip():
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def _non_negative_float(value: Any, default: float = 0.0) -> float:
    parsed = _finite_float(value)
    if parsed is None:
        return default
    return max(0.0, parsed)


def hms_to_minutes(hours: int = 0, minutes: int = 0, seconds: float = 0.0) -> float:
    h = max(0, int(hours or 0))
    m = max(0, int(minutes or 0))
    s = _non_negative_float(seconds, 0.0)
    return h * 60.0 + m + (s / 60.0)


def minutes_to_hms(total_minutes: float) -> Tuple[int, int, int]:
    total_seconds = max(0, int(round(_non_negative_float(total_minutes) * 60.0)))
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    return hours, minutes, seconds


def format_hms(total_minutes: float) -> str:
    hours, minutes, seconds = minutes_to_hms(total_minutes)
    return f"{hours}:{minutes:02d}:{seconds:02d}"


def resolve_embroidery_run_minutes(item: Dict[str, Any]) -> Tuple[float, str]:
    real_minutes = hms_to_minutes(
        item.get("real_horas", 0),
        item.get("real_minutos", 0),
        item.get("real_segundos", 0),
    )
    if real_minutes > 0:
        return real_minutes, "real"

    wilcom_minutes = hms_to_minutes(
        item.get("wilcom_horas", 0),
        item.get("wilcom_minutos", 0),
        item.get("wilcom_segundos", 0),
    )
    if wilcom_minutes > 0:
        return wilcom_minutes, "wilcom"

    fallback = _non_negative_float(item.get("bordado_minutos"), 0.0)
    return fallback, "manual"


def suggest_backing_cut_dimensions(
    design_width_cm: float,
    design_height_cm: float,
    margin_cm_per_side: float = 3.5,
) -> Tuple[float, float]:
    w = _non_negative_float(design_width_cm)
    h = _non_negative_float(design_height_cm)
    margin = _non_negative_float(margin_cm_per_side)
    if w <= 0 and h <= 0:
        return 0.0, 0.0
    return round(w + 2.0 * margin, 2), round(h + 2.0 * margin, 2)


def calculate_backing_consumption_cm2(
    cut_width_cm: float,
    cut_height_cm: float,
    layers: int = 1,
    waste_pct: float = 0.0,
) -> float:
    w = _non_negative_float(cut_width_cm)
    h = _non_negative_float(cut_height_cm)
    layer_count = max(1, int(layers or 1))
    waste = _non_negative_float(waste_pct)
    return w * h * layer_count * (1.0 + waste / 100.0)


def sync_design_technical_materials(
    material_catalog: Any,
    existing_materials: Sequence[Dict[str, Any]],
    *,
    top_thread_m: float = 0.0,
    bobbin_thread_m: float = 0.0,
    thread_waste_pct: float = 0.0,
    use_backing_cut: bool = False,
    backing_cut_width_cm: float = 0.0,
    backing_cut_height_cm: float = 0.0,
    backing_layers: int = 1,
    backing_waste_pct: float = 0.0,
) -> List[Dict[str, Any]]:
    catalog_rows = _to_records(material_catalog)
    existing_by_name = {
        str(row.get("Material", "")).strip(): _non_negative_float(
            row.get("Consumo por pieza", 0.0)
        )
        for row in (existing_materials or [])
        if str(row.get("Material", "")).strip()
    }
    thread_factor = 1.0 + (_non_negative_float(thread_waste_pct) / 100.0)
    top_m = _non_negative_float(top_thread_m)
    bobbin_m = _non_negative_float(bobbin_thread_m)
    backing_cm2 = (
        calculate_backing_consumption_cm2(
            backing_cut_width_cm,
            backing_cut_height_cm,
            backing_layers,
            backing_waste_pct,
        )
        if use_backing_cut
        else 0.0
    )

    synced: List[Dict[str, Any]] = []
    seen = set()
    for row in catalog_rows:
        name = str(row.get("Material", "")).strip()
        if not name or name in seen:
            continue
        seen.add(name)
        lowered = name.casefold()
        consumption = existing_by_name.get(name, 0.0)
        if "hilo superior" in lowered and top_m > 0:
            consumption = round(top_m * thread_factor, 4)
        elif "bobina" in lowered and bobbin_m > 0:
            consumption = round(bobbin_m * thread_factor, 4)
        elif ("pellón" in lowered or "pellon" in lowered) and use_backing_cut and backing_cm2 > 0:
            unit = str(row.get("Unidad", "cm²")).strip()
            if unit == "m²":
                consumption = round(backing_cm2 / 10000.0, 6)
            else:
                consumption = round(backing_cm2, 2)
        synced.append({"Material": name, "Consumo por pieza": consumption})

    for name, consumption in existing_by_name.items():
        if name not in seen and consumption > 0:
            synced.append({"Material": name, "Consumo por pieza": consumption})

    return synced


def calculate_financials(
    monthly_costs: Any,
    monthly_goal_input: Optional[float],
    idle_pct: float,
    work_hours: float,
    work_days: float,
    operator_monthly_pay: float,
    *,
    monthly_goal_min: Optional[float] = None,
    monthly_goal_desired: Optional[float] = None,
    separate_operator_resource: bool = False,
) -> Dict[str, Any]:
    rows = _to_records(monthly_costs)
    monthly_pool = 0.0
    for row in rows:
        active = bool(row.get("Activo", False))
        if active:
            monthly_pool += _non_negative_float(row.get("Costo mensual ($)"), 0.0)

    goal_entered = _finite_float(monthly_goal_input) is not None
    monthly_goal = _non_negative_float(monthly_goal_input, 0.0) if goal_entered else 0.0
    goal_min = (
        _non_negative_float(monthly_goal_min, monthly_goal)
        if monthly_goal_min is not None
        else monthly_goal
    )
    goal_desired = (
        _non_negative_float(monthly_goal_desired, monthly_goal)
        if monthly_goal_desired is not None
        else monthly_goal
    )

    hours = _non_negative_float(work_hours)
    days = _non_negative_float(work_days)
    idle = min(100.0, _non_negative_float(idle_pct))
    productive_minutes = hours * 60.0 * days * (1.0 - idle / 100.0)
    monthly_labor_pool = _non_negative_float(operator_monthly_pay)

    capacity_denominator = (
        productive_minutes * 2.0
        if separate_operator_resource
        else productive_minutes
    )

    breakeven_recovery = monthly_pool + monthly_labor_pool
    min_recovery = breakeven_recovery + goal_min
    desired_recovery = breakeven_recovery + goal_desired
    monthly_recovery = breakeven_recovery + monthly_goal

    def _rate(amount: float) -> float:
        return amount / capacity_denominator if capacity_denominator > 0 else 0.0

    return {
        "monthly_pool": monthly_pool,
        "goal_entered": goal_entered,
        "monthly_goal": monthly_goal,
        "monthly_goal_min": goal_min,
        "monthly_goal_desired": goal_desired,
        "monthly_labor_pool": monthly_labor_pool,
        "productive_minutes": productive_minutes,
        "combined_productive_minutes": capacity_denominator,
        "separate_operator_resource": bool(separate_operator_resource),
        "breakeven_recovery": breakeven_recovery,
        "min_recovery": min_recovery,
        "desired_recovery": desired_recovery,
        "monthly_recovery": monthly_recovery,
        "breakeven_rate": _rate(breakeven_recovery),
        "min_rate": _rate(min_recovery),
        "desired_rate": _rate(desired_recovery),
        "allocation_rate": _rate(monthly_recovery),
    }


def calculate_order_times(
    quantity: int,
    heads: int,
    embroidery_minutes_per_run: float,
    setup_minutes: float,
    extra_operator_minutes: float,
    *,
    simultaneous_heads: bool = True,
    piece_manual_minutes: float = 0.0,
    order_manual_share_minutes: float = 0.0,
    in_cycle_manual_minutes: float = 0.0,
    separate_operator_resource: bool = False,
) -> Dict[str, Any]:
    qty = max(1, int(quantity))
    requested_heads = max(1, int(heads))
    effective_heads = requested_heads if simultaneous_heads else 1
    runs = math.ceil(qty / effective_heads)

    run_minutes = _non_negative_float(embroidery_minutes_per_run)
    setup_out = _non_negative_float(setup_minutes)
    extra_out = _non_negative_float(extra_operator_minutes)
    piece_out_total = qty * _non_negative_float(piece_manual_minutes)
    order_share_out = _non_negative_float(order_manual_share_minutes)
    in_cycle = _non_negative_float(in_cycle_manual_minutes)

    machine_minutes = runs * run_minutes
    out_of_cycle_manual = setup_out + extra_out + piece_out_total + order_share_out
    shop_minutes = machine_minutes + out_of_cycle_manual
    operator_minutes = machine_minutes + out_of_cycle_manual
    billable_minutes = (
        machine_minutes + operator_minutes
        if separate_operator_resource
        else shop_minutes
    )
    return {
        "effective_heads": effective_heads,
        "runs": runs,
        "machine_minutes": machine_minutes,
        "setup_out_minutes": setup_out + extra_out,
        "piece_manual_out_minutes": piece_out_total,
        "order_manual_share_minutes": order_share_out,
        "in_cycle_manual_minutes": in_cycle,
        "shop_minutes": shop_minutes,
        "operator_minutes": operator_minutes,
        "combined_order_minutes": billable_minutes,
    }


def calculate_material_costs(materials: Any, quantity: int) -> Tuple[Any, float]:
    qty = max(0, int(quantity))
    rows = []
    for row in _to_records(materials):
        name = str(row.get("Material", "")).strip()
        if not name:
            continue
        active = bool(row.get("Activo", True))
        price = _non_negative_float(row.get("Precio presentación ($)"), 0.0)
        content = _non_negative_float(row.get("Contenido presentación"), 0.0)
        consumption = _non_negative_float(row.get("Consumo por pieza"), 0.0)
        waste_pct = _non_negative_float(row.get("Merma (%)"), 0.0)
        unit_cost = price / content if content > 0 else 0.0
        effective_piece_consumption = consumption * (1.0 + waste_pct / 100.0)
        total_consumption = effective_piece_consumption * qty
        line_cost = total_consumption * unit_cost if active else 0.0
        rows.append({
            "Material": name,
            "Activo": active,
            "Contenido presentación": content,
            "Consumo/pieza": consumption,
            "Merma (%)": waste_pct,
            "Consumo total": total_consumption,
            "Unidad": str(row.get("Unidad", "unidad")),
            "Costo por unidad ($)": unit_cost,
            "Costo total ($)": line_cost,
        })
    total = float(sum(r["Costo total ($)"] for r in rows))
    return _to_table(rows, MATERIAL_DETAIL_COLUMNS), total


def calculate_design_materials(
    material_catalog: Any,
    design_materials: Sequence[Dict[str, Any]],
    quantity: int,
) -> Tuple[Any, float]:
    catalog_rows = _to_records(material_catalog)
    consumption_by_name: Dict[str, float] = {}
    for row in (design_materials or []):
        if not isinstance(row, dict):
            continue
        name = str(row.get("Material", "")).strip()
        if not name:
            continue
        consumption_by_name[name] = consumption_by_name.get(name, 0.0) + _non_negative_float(
            row.get("Consumo por pieza"), 0.0
        )

    merged_rows = []
    seen = set()
    for cat_row in catalog_rows:
        name = str(cat_row.get("Material", "")).strip()
        if not name or name in seen or name not in consumption_by_name:
            continue
        seen.add(name)
        item_row = dict(cat_row)
        item_row["Consumo por pieza"] = consumption_by_name[name]
        merged_rows.append(item_row)

    return calculate_material_costs(merged_rows, quantity)


def calculate_direct_costs(extras: Any) -> float:
    total = 0.0
    for row in _to_records(extras):
        if bool(row.get("Activo", False)):
            total += _non_negative_float(row.get("Importe ($)"), 0.0)
    return float(total)


def calculate_order_costs(
    order_minutes: float,
    allocation_rate: float,
    material_total: float,
    extras_total: float,
    quantity: int,
) -> Dict[str, Any]:
    qty = max(1, int(quantity))
    allocation_cost = _non_negative_float(order_minutes) * _non_negative_float(allocation_rate)
    mat_total = _non_negative_float(material_total)
    ext_total = _non_negative_float(extras_total)
    total = allocation_cost + mat_total + ext_total
    unit = total / qty
    summary_rows = [
        {
            "Concepto": "Tiempo productivo del taller",
            "Importe total ($)": allocation_cost,
            "Costo por pieza ($)": allocation_cost / qty,
        },
        {
            "Concepto": "Materiales directos",
            "Importe total ($)": mat_total,
            "Costo por pieza ($)": mat_total / qty,
        },
        {
            "Concepto": "Otros costos directos",
            "Importe total ($)": ext_total,
            "Costo por pieza ($)": ext_total / qty,
        },
        {
            "Concepto": "TOTAL BASE DEL PEDIDO",
            "Importe total ($)": total,
            "Costo por pieza ($)": unit,
        },
    ]
    summary = _to_table(
        summary_rows,
        ["Concepto", "Importe total ($)", "Costo por pieza ($)"],
    )
    return {
        "allocation_cost": allocation_cost,
        "total": total,
        "unit": unit,
        "summary": summary,
    }


def find_applicable_margin(margin_tiers: Any, quantity: int) -> Optional[float]:
    for row in _to_records(margin_tiers):
        desde = _finite_float(row.get("Desde piezas"))
        hasta = _finite_float(row.get("Hasta piezas"))
        margen = _finite_float(row.get("Margen (%)"))
        if (
            desde is not None
            and hasta is not None
            and margen is not None
            and desde <= quantity <= hasta
            and 0.0 <= margen < 100.0
        ):
            return float(margen)
    return None


def calculate_sale_price(
    cost_total: float,
    quantity: int,
    margin_pct: float,
) -> Tuple[float, float]:
    qty = max(1, int(quantity))
    margin = _finite_float(margin_pct)
    if margin is None or margin < 0.0 or margin >= 100.0:
        raise ValueError("El margen debe ser mayor o igual a 0% y menor que 100%.")
    price_total = _non_negative_float(cost_total) / (1.0 - margin / 100.0)
    return price_total, price_total / qty


def apply_general_adjustments(
    base_total: float,
    quantity: int,
    extra_margin_pct: int = 0,
    discount_pct: int = 0,
) -> Dict[str, float]:
    qty = max(1, int(quantity))
    margin_int = max(0, int(round(float(extra_margin_pct or 0))))
    disc_int = min(99, max(0, int(round(float(discount_pct or 0)))))
    base = _non_negative_float(base_total)
    gross_total = base * (1.0 + margin_int / 100.0)
    discount_amount = gross_total * (disc_int / 100.0)
    net_total = gross_total - discount_amount
    return {
        "gross_total": gross_total,
        "gross_unit": gross_total / qty,
        "discount_amount": discount_amount,
        "net_total": net_total,
        "net_unit": net_total / qty,
    }


def calculate_max_discount_pct(minimum_total: float, base_total: float) -> int:
    minimum = Decimal(str(_non_negative_float(minimum_total)))
    base = Decimal(str(_non_negative_float(base_total)))
    if base <= minimum or base <= 0:
        return 0

    discount_pct = (
        (base - minimum) * Decimal(100) / base
    ).to_integral_value(rounding=ROUND_FLOOR)
    return min(99, max(0, int(discount_pct)))


def calculate_design_line(
    quantity: int,
    heads: int,
    embroidery_minutes_per_run: float,
    setup_minutes: float,
    extra_operator_minutes: float,
    allocation_rate: float,
    material_total: float,
    additional_cost: float,
    margin_pct: float = 0.0,
    *,
    simultaneous_heads: bool = True,
    piece_manual_minutes: float = 0.0,
    order_manual_share_minutes: float = 0.0,
    in_cycle_manual_minutes: float = 0.0,
    breakeven_rate: Optional[float] = None,
    min_rate: Optional[float] = None,
    desired_rate: Optional[float] = None,
    separate_operator_resource: bool = False,
    use_general_markup: bool = False,
    extra_margin_pct: int = 0,
    discount_pct: int = 0,
) -> DesignPriceResult:
    qty = max(1, int(quantity))
    times = calculate_order_times(
        qty,
        heads,
        embroidery_minutes_per_run,
        setup_minutes,
        extra_operator_minutes,
        simultaneous_heads=simultaneous_heads,
        piece_manual_minutes=piece_manual_minutes,
        order_manual_share_minutes=order_manual_share_minutes,
        in_cycle_manual_minutes=in_cycle_manual_minutes,
        separate_operator_resource=separate_operator_resource,
    )
    billable_minutes = times["combined_order_minutes"]
    mat_total = _non_negative_float(material_total)
    add_cost = _non_negative_float(additional_cost)
    active_rate = _non_negative_float(allocation_rate)

    eq_rate = _non_negative_float(breakeven_rate, active_rate)
    m_rate = _non_negative_float(min_rate, active_rate)
    d_rate = _non_negative_float(desired_rate, active_rate)

    allocation_cost = billable_minutes * active_rate
    cost_total = allocation_cost + mat_total + add_cost
    breakeven_total = (billable_minutes * eq_rate) + mat_total + add_cost
    min_base_total = (billable_minutes * m_rate) + mat_total + add_cost
    desired_base_total = (billable_minutes * d_rate) + mat_total + add_cost

    if use_general_markup:
        active_adj = apply_general_adjustments(
            cost_total, qty, extra_margin_pct, discount_pct
        )
        min_adj = apply_general_adjustments(
            min_base_total, qty, extra_margin_pct, discount_pct
        )
        des_adj = apply_general_adjustments(
            desired_base_total, qty, extra_margin_pct, discount_pct
        )
        gross_price_total = active_adj["gross_total"]
        gross_price_unit = active_adj["gross_unit"]
        discount_amount = active_adj["discount_amount"]
        price_total = active_adj["net_total"]
        price_unit = active_adj["net_unit"]
        min_price_total = min_adj["net_total"]
        min_price_unit = min_adj["net_unit"]
        desired_price_total = des_adj["net_total"]
        desired_price_unit = des_adj["net_unit"]
    else:
        price_total, price_unit = calculate_sale_price(cost_total, qty, margin_pct)
        min_price_total, min_price_unit = calculate_sale_price(
            min_base_total, qty, margin_pct
        )
        desired_price_total, desired_price_unit = calculate_sale_price(
            desired_base_total, qty, margin_pct
        )
        gross_price_total = price_total
        gross_price_unit = price_unit
        discount_amount = 0.0

    return {
        **times,
        "allocation_cost": allocation_cost,
        "cost_total": cost_total,
        "cost_unit": cost_total / qty,
        "gross_price_total": gross_price_total,
        "gross_price_unit": gross_price_unit,
        "discount_amount": discount_amount,
        "price_total": price_total,
        "price_unit": price_unit,
        "breakeven_total": breakeven_total,
        "breakeven_unit": breakeven_total / qty,
        "min_base_total": min_base_total,
        "min_price_total": min_price_total,
        "min_price_unit": min_price_unit,
        "desired_base_total": desired_base_total,
        "desired_price_total": desired_price_total,
        "desired_price_unit": desired_price_unit,
    }


def calculate_volume_schedule(
    design_item: Dict[str, Any],
    material_catalog: Any,
    financial: Dict[str, Any],
    margin_tiers: Any = None,
    quantities: Sequence[int] = (),
    *,
    default_heads: int = 2,
    default_simultaneous: bool = True,
    fallback_margin_pct: float = 0.0,
    fixed_direct_cost: float = 0.0,
    order_manual_minutes: float = 0.0,
    apply_extra_margin: bool = False,
    extra_margin_pct: int = 0,
    apply_discount: bool = False,
    discount_pct: int = 0,
    apply_vat: bool = False,
    vat_rate_pct: float = 16.0,
) -> Any:
    target_quantities = sorted({
        max(1, int(q))
        for q in (list(quantities or []) + [design_item.get("cantidad", 1)])
        if q is not None and int(q) >= 1
    })
    run_minutes, _ = resolve_embroidery_run_minutes(design_item)
    heads = int(design_item.get("cabezales_usados") or default_heads or 1)
    simultaneous = bool(
        design_item.get("cabezales_simultaneos", default_simultaneous)
    )
    eff_margin_pct = int(extra_margin_pct) if apply_extra_margin else 0
    eff_discount_pct = int(discount_pct) if apply_discount else 0
    vat_factor = 1.0 + (_non_negative_float(vat_rate_pct) / 100.0) if apply_vat else 1.0

    schedule_rows = []
    for qty in target_quantities:
        _, mat_total = calculate_design_materials(
            material_catalog,
            design_item.get("materiales", []),
            qty,
        )
        result = calculate_design_line(
            qty,
            heads,
            run_minutes,
            design_item.get("preparacion_minutos", 0.0),
            design_item.get("minutos_adicionales", 0.0),
            financial["allocation_rate"],
            mat_total,
            fixed_direct_cost,
            0.0,
            simultaneous_heads=simultaneous,
            piece_manual_minutes=design_item.get("manual_fuera_pieza_min", 0.0),
            order_manual_share_minutes=order_manual_minutes,
            in_cycle_manual_minutes=design_item.get("manual_dentro_ciclo_min", 0.0),
            breakeven_rate=financial.get("breakeven_rate", 0.0),
            min_rate=financial.get("min_rate", financial["allocation_rate"]),
            desired_rate=financial.get("desired_rate", financial["allocation_rate"]),
            separate_operator_resource=financial.get("separate_operator_resource", False),
            use_general_markup=True,
            extra_margin_pct=eff_margin_pct,
            discount_pct=eff_discount_pct,
        )
        max_discount_pct = calculate_max_discount_pct(
            result["min_base_total"], result["cost_total"]
        )
        applied_discount_pct = min(eff_discount_pct, max_discount_pct)
        if applied_discount_pct != eff_discount_pct:
            result = calculate_design_line(
                qty,
                heads,
                run_minutes,
                design_item.get("preparacion_minutos", 0.0),
                design_item.get("minutos_adicionales", 0.0),
                financial["allocation_rate"],
                mat_total,
                fixed_direct_cost,
                0.0,
                simultaneous_heads=simultaneous,
                piece_manual_minutes=design_item.get(
                    "manual_fuera_pieza_min", 0.0
                ),
                order_manual_share_minutes=order_manual_minutes,
                in_cycle_manual_minutes=design_item.get(
                    "manual_dentro_ciclo_min", 0.0
                ),
                breakeven_rate=financial.get("breakeven_rate", 0.0),
                min_rate=financial.get("min_rate", financial["allocation_rate"]),
                desired_rate=financial.get(
                    "desired_rate", financial["allocation_rate"]
                ),
                separate_operator_resource=financial.get(
                    "separate_operator_resource", False
                ),
                use_general_markup=True,
                extra_margin_pct=eff_margin_pct,
                discount_pct=applied_discount_pct,
            )
        schedule_rows.append({
            "Piezas": qty,
            "Corridas": result["runs"],
            "Minutos taller": result["shop_minutes"],
            "Materiales ($)": mat_total,
            "Tu costo / pza ($)": result["breakeven_unit"],
            "Tu costo total ($)": result["breakeven_total"],
            "Precio base / pza ($)": result["gross_price_unit"]
            * vat_factor,
            "Descuento máximo (%)": max_discount_pct,
            "Descuento aplicado (%)": applied_discount_pct,
            "Precio final / pza ($)": result["price_unit"] * vat_factor,
            "Total final ($)": result["price_total"] * vat_factor,
        })

    columns = [
        "Piezas",
        "Corridas",
        "Minutos taller",
        "Materiales ($)",
        "Tu costo / pza ($)",
        "Tu costo total ($)",
        "Precio base / pza ($)",
        "Descuento máximo (%)",
        "Descuento aplicado (%)",
        "Precio final / pza ($)",
        "Total final ($)",
    ]
    return _to_table(schedule_rows, columns)


def _prorate_amount(total_amount: float, weights: Sequence[float]) -> List[float]:
    if not weights or total_amount <= 0:
        return [0.0 for _ in weights]
    decimal_total = Decimal(f"{total_amount:.2f}")
    decimal_weights = [Decimal(f"{max(0.0, w):.4f}") for w in weights]
    cents = prorate_cents(decimal_total, decimal_weights)
    return [c / 100.0 for c in cents]


def calculate_multi_design_quote(
    design_items: Sequence[Dict[str, Any]],
    material_catalog: Any,
    extras_total: float,
    financial: Dict[str, Any],
    margin_tiers: Any = None,
    *,
    default_heads: int = 2,
    default_simultaneous: bool = True,
    manual_margins: Optional[Dict[str, float]] = None,
    order_manual_out_minutes: float = 0.0,
    apply_extra_margin: bool = False,
    extra_margin_pct: int = 0,
    apply_discount: bool = False,
    discount_pct: int = 0,
) -> Tuple[List[Dict[str, Any]], Any, float]:
    eff_margin_pct = max(0, int(extra_margin_pct)) if apply_extra_margin else 0
    eff_discount_pct = (
        min(99, max(0, int(discount_pct))) if apply_discount else 0
    )
    preliminary: List[Dict[str, Any]] = []
    material_detail_rows: List[Dict[str, Any]] = []

    total_qty = sum(max(1, int(item.get("cantidad", 1))) for item in design_items) or 1
    order_manual_total = _non_negative_float(order_manual_out_minutes)

    for item in design_items:
        qty = max(1, int(item.get("cantidad", 1)))
        details, mat_total = calculate_design_materials(
            material_catalog,
            item.get("materiales", []),
            qty,
        )
        material_detail_rows.extend(_to_records(details))

        run_minutes, run_source = resolve_embroidery_run_minutes(item)
        heads = int(item.get("cabezales_usados") or default_heads or 1)
        simultaneous = bool(
            item.get("cabezales_simultaneos", default_simultaneous)
        )
        manual_share = order_manual_total * (qty / total_qty)
        digitization_cost = _non_negative_float(
            item.get("digitalizacion_importe"), 0.0
        )
        base_calc = calculate_design_line(
            qty,
            heads,
            run_minutes,
            item.get("preparacion_minutos", 0.0),
            item.get("minutos_adicionales", 0.0),
            financial["allocation_rate"],
            mat_total,
            digitization_cost,
            0.0,
            simultaneous_heads=simultaneous,
            piece_manual_minutes=item.get("manual_fuera_pieza_min", 0.0),
            order_manual_share_minutes=manual_share,
            in_cycle_manual_minutes=item.get("manual_dentro_ciclo_min", 0.0),
            breakeven_rate=financial.get("breakeven_rate", 0.0),
            min_rate=financial.get("min_rate", financial["allocation_rate"]),
            desired_rate=financial.get("desired_rate", financial["allocation_rate"]),
            separate_operator_resource=financial.get("separate_operator_resource", False),
            use_general_markup=True,
            extra_margin_pct=0,
            discount_pct=0,
        )
        preliminary.append({
            **item,
            **base_calc,
            "bordado_minutos_efectivos": run_minutes,
            "fuente_tiempo_bordado": run_source,
            "cabezales_usados": heads,
            "cabezales_simultaneos": simultaneous,
            "materiales_total": mat_total,
            "digitalizacion_importe": digitization_cost,
            "costo_antes_otros_directos": base_calc["cost_total"],
        })

    weights = [row["costo_antes_otros_directos"] for row in preliminary]
    if sum(weights) <= 0:
        weights = [float(row["cantidad"]) for row in preliminary]
    shares = _prorate_amount(_non_negative_float(extras_total), weights)

    line_discount_limits = [
        calculate_max_discount_pct(
            row["min_base_total"] + share,
            row["cost_total"] + share,
        )
        for row, share in zip(preliminary, shares)
    ]
    max_discount_pct = min(line_discount_limits, default=0)
    applied_discount_pct = min(eff_discount_pct, max_discount_pct)

    calculated: List[Dict[str, Any]] = []
    for row, share, line_max_discount_pct in zip(
        preliminary, shares, line_discount_limits
    ):
        qty = max(1, int(row["cantidad"]))
        final = calculate_design_line(
            qty,
            row["cabezales_usados"],
            row["bordado_minutos_efectivos"],
            row.get("preparacion_minutos", 0.0),
            row.get("minutos_adicionales", 0.0),
            financial["allocation_rate"],
            row["materiales_total"],
            _non_negative_float(row.get("digitalizacion_importe"), 0.0) + share,
            0.0,
            simultaneous_heads=row["cabezales_simultaneos"],
            piece_manual_minutes=row.get("manual_fuera_pieza_min", 0.0),
            order_manual_share_minutes=row.get("order_manual_share_minutes", 0.0),
            in_cycle_manual_minutes=row.get("manual_dentro_ciclo_min", 0.0),
            breakeven_rate=financial.get("breakeven_rate", 0.0),
            min_rate=financial.get("min_rate", financial["allocation_rate"]),
            desired_rate=financial.get("desired_rate", financial["allocation_rate"]),
            separate_operator_resource=financial.get("separate_operator_resource", False),
            use_general_markup=True,
            extra_margin_pct=eff_margin_pct,
            discount_pct=applied_discount_pct,
        )
        updated = dict(row)
        updated.update(final)
        updated["otros_directos_asignados"] = (
            _non_negative_float(row.get("digitalizacion_importe"), 0.0) + share
        )
        updated["margen_pct"] = float(eff_margin_pct)
        updated["descuento_pct"] = float(applied_discount_pct)
        updated["max_discount_pct"] = line_max_discount_pct
        calculated.append(updated)

    combined_details = _to_table(material_detail_rows, MATERIAL_DETAIL_COLUMNS)
    materials_total = float(sum(item["materiales_total"] for item in calculated))
    return calculated, combined_details, materials_total


def validate_margin_tiers(margin_tiers: Any) -> List[str]:
    issues: List[str] = []
    rows = _to_records(margin_tiers)
    if not rows:
        return issues

    has_incomplete = False
    has_invalid_bounds = False
    has_invalid_margin = False
    valid_ranges: List[Tuple[float, float]] = []

    for row in rows:
        desde = _finite_float(row.get("Desde piezas"))
        hasta = _finite_float(row.get("Hasta piezas"))
        margen = _finite_float(row.get("Margen (%)"))
        if desde is None or hasta is None or margen is None:
            has_incomplete = True
        if desde is not None and hasta is not None:
            if desde <= 0 or desde > hasta:
                has_invalid_bounds = True
            else:
                valid_ranges.append((desde, hasta))
        if margen is not None and (margen < 0.0 or margen >= 100.0):
            has_invalid_margin = True

    if has_incomplete:
        issues.append(
            "Revisa los tramos de margen: 'Desde piezas', 'Hasta piezas' y "
            "'Margen (%)' deben tener valores numéricos completos."
        )
    if has_invalid_bounds:
        issues.append(
            "Revisa los límites de los tramos de margen: deben ser mayores que "
            "cero y el valor inicial no puede superar el final."
        )
    if has_invalid_margin:
        issues.append(
            "Revisa el porcentaje de los tramos de margen: debe ser mayor o "
            "igual a 0% y menor que 100%."
        )

    ordered = sorted(valid_ranges, key=lambda pair: (pair[0], pair[1]))
    for (prev_start, prev_end), (curr_start, curr_end) in zip(ordered, ordered[1:]):
        if curr_start <= prev_end:
            issues.append(
                f"Hay tramos de margen traslapados ({prev_start:g}-{prev_end:g} "
                f"y {curr_start:g}-{curr_end:g}); el límite inferior debe ser "
                "mayor al límite superior del tramo anterior."
            )
            break

    return issues


def find_missing_materials(
    material_catalog: Any,
    design_items: Sequence[Dict[str, Any]],
) -> List[Tuple[str, str]]:
    catalog_names = {
        str(row.get("Material", "")).strip()
        for row in _to_records(material_catalog)
        if str(row.get("Material", "")).strip()
    }
    missing: List[Tuple[str, str]] = []
    for index, item in enumerate(design_items or [], start=1):
        label = (
            str(item.get("nombre") or "").strip()
            or str(item.get("codigo") or "").strip()
            or f"Diseño {index}"
        )
        for mat in item.get("materiales", []):
            name = str(mat.get("Material", "")).strip()
            if not name:
                continue
            consumption = _non_negative_float(mat.get("Consumo por pieza"), 0.0)
            if consumption > 0 and name not in catalog_names:
                missing.append((label, name))
    return missing


def collect_data_certainty_notices(
    monthly_costs: Any = None,
    material_catalog: Any = None,
    idle_pct_status: str = "Confirmado",
    personal_tax_note_enabled: bool = False,
) -> Dict[str, List[str]]:
    warnings: List[str] = []
    notes: List[str] = []

    pending_costs = []
    estimated_costs = []
    expiring_notes = []
    for row in _to_records(monthly_costs):
        if not bool(row.get("Activo", True)):
            continue
        concept = str(row.get("Concepto", "")).strip()
        if not concept:
            continue
        status = str(row.get("Estado") or "Confirmado")
        note = str(row.get("Nota / Vigencia") or "").strip()
        if status == "Pendiente":
            pending_costs.append(concept)
        elif status == "Estimado":
            estimated_costs.append(concept)
        if note and status != "Pendiente":
            expiring_notes.append(f"{concept} ({note})")

    pending_materials = []
    estimated_materials = []
    for row in _to_records(material_catalog):
        if not bool(row.get("Activo", True)):
            continue
        name = str(row.get("Material", "")).strip()
        if not name:
            continue
        status = str(row.get("Estado") or "Confirmado")
        if status == "Pendiente":
            pending_materials.append(name)
        elif status == "Estimado":
            estimated_materials.append(name)

    if pending_costs:
        warnings.append(
            "Costos mensuales pendientes por confirmar (hoy en $0.00 o sin respaldo): "
            + ", ".join(pending_costs)
            + ". La tarifa actual aún no recupera ese desgaste."
        )
    if pending_materials:
        warnings.append(
            "Materiales activos marcados como pendientes por confirmar: "
            + ", ".join(pending_materials)
            + "."
        )
    if idle_pct_status == "Estimado":
        estimated_costs.append("Tiempo improductivo (%)")
    if estimated_costs or estimated_materials:
        combined = estimated_costs + estimated_materials
        notes.append(
            "Supuestos provisionales/estimados en uso: "
            + ", ".join(combined)
            + "."
        )
    if expiring_notes:
        notes.append(
            "Conceptos sujetos a vigencia o revisión: "
            + ", ".join(expiring_notes)
            + "."
        )
    if personal_tax_note_enabled:
        notes.append(
            "Las metas mensuales están calculadas antes de impuestos personales (ISR/RESICO)."
        )

    return {"warnings": warnings, "notes": notes}


def validate_quote(
    machine_heads_note: bool,
    heads: int,
    material_detail: Any,
    combined_productive_minutes: float,
    margin_tiers: Any = None,
    material_catalog: Any = None,
    design_items: Optional[Sequence[Dict[str, Any]]] = None,
    monthly_costs: Any = None,
    idle_pct_status: str = "Confirmado",
    calculated_items: Optional[Sequence[Dict[str, Any]]] = None,
) -> List[str]:
    issues: List[str] = []
    if not machine_heads_note and heads > 1:
        issues.append(
            "Confirmar cómo trabajan los cabezales: al desactivar simultaneidad "
            "las corridas se calculan con 1 cabezal efectivo."
        )

    detail_rows = _to_records(material_detail)
    if any(
        bool(row.get("Activo", False))
        and _non_negative_float(row.get("Contenido presentación"), 0.0) <= 0
        for row in detail_rows
    ):
        issues.append(
            "Hay materiales activos con contenido de presentación igual a "
            "cero; su costo unitario no puede calcularse."
        )

    if material_catalog is not None and design_items is not None:
        missing_materials = find_missing_materials(material_catalog, design_items)
        if missing_materials:
            details = ", ".join(
                f"{mat} ({design})" for design, mat in missing_materials
            )
            issues.append(
                "Hay materiales con consumo asignado que no existen en el "
                f"catálogo de materiales: {details}."
            )

    if _non_negative_float(combined_productive_minutes) <= 0:
        issues.append("La capacidad productiva mensual debe ser mayor que cero.")

    if monthly_costs is not None:
        certainty = collect_data_certainty_notices(
            monthly_costs=monthly_costs,
            material_catalog=material_catalog,
            idle_pct_status=idle_pct_status,
        )
        issues.extend(certainty["warnings"])

    if calculated_items:
        below_breakeven = [
            str(item.get("nombre") or item.get("codigo") or "Diseño").strip()
            for item in calculated_items
            if _non_negative_float(item.get("price_total"))
            + 1e-6
            < _non_negative_float(item.get("breakeven_total"))
        ]
        if below_breakeven:
            issues.append(
                "Con el descuento aplicado, el precio neto queda por debajo de "
                "tu costo real de equilibrio en: "
                + ", ".join(below_breakeven)
                + "."
            )

    if margin_tiers is not None:
        issues.extend(validate_margin_tiers(margin_tiers))
    return issues


def format_time_tier_range(desde: int, hasta: int) -> str:
    start = max(1, int(desde))
    end = max(start, int(hasta))
    if start == end:
        return f"{start}"
    if end >= 1_000_000:
        return f"{start}+"
    return f"{start}–{end}"


def validate_time_rate_tiers(time_rate_tiers: Any) -> List[str]:
    issues: List[str] = []
    rows = _to_records(time_rate_tiers)
    if not rows:
        issues.append(
            "Debes configurar al menos un tramo en la tabla de tarifas por tiempo."
        )
        return issues

    has_incomplete = False
    has_invalid_bounds = False
    has_invalid_goal = False
    has_invalid_mode = False
    has_invalid_manual_rate = False
    valid_ranges: List[Tuple[int, int]] = []

    for row in rows:
        desde_f = _finite_float(row.get("Desde piezas"))
        hasta_f = _finite_float(row.get("Hasta piezas"))
        goal_f = _finite_float(row.get("Meta mensual ($)"))
        mode = str(row.get("Modo tarifa") or "calculada").strip().casefold()
        manual_f = _finite_float(row.get("Tarifa manual ($/min)", 0.0))

        if desde_f is None or hasta_f is None or goal_f is None or manual_f is None:
            has_incomplete = True
            continue

        desde = int(round(desde_f))
        hasta = int(round(hasta_f))
        if desde < 1 or desde > hasta:
            has_invalid_bounds = True
        else:
            valid_ranges.append((desde, hasta))

        if goal_f < 0.0:
            has_invalid_goal = True
        if mode not in ("calculada", "manual"):
            has_invalid_mode = True
        elif mode == "manual" and manual_f <= 0.0:
            has_invalid_manual_rate = True
        elif manual_f < 0.0:
            has_invalid_manual_rate = True

    if has_incomplete:
        issues.append(
            "Revisa los tramos por tiempo: 'Desde piezas', 'Hasta piezas', "
            "'Meta mensual ($)' y 'Tarifa manual ($/min)' deben ser numéricos."
        )
    if has_invalid_bounds:
        issues.append(
            "Revisa los límites de los tramos por tiempo: deben iniciar en 1 o más "
            "y 'Desde piezas' no puede superar 'Hasta piezas'."
        )
    if has_invalid_goal:
        issues.append(
            "La meta mensual de cada tramo por tiempo debe ser mayor o igual a $0.00."
        )
    if has_invalid_mode:
        issues.append(
            "El modo de tarifa de cada tramo debe ser 'calculada' o 'manual'."
        )
    if has_invalid_manual_rate:
        issues.append(
            "Cuando un tramo usa modo 'manual', su 'Tarifa manual ($/min)' debe ser mayor que $0.00."
        )

    if valid_ranges:
        ordered = sorted(valid_ranges, key=lambda pair: (pair[0], pair[1]))
        if ordered[0][0] != 1:
            issues.append(
                f"El primer tramo por tiempo debe iniciar en 1 pieza (actualmente inicia en {ordered[0][0]})."
            )
        for (prev_start, prev_end), (curr_start, curr_end) in zip(
            ordered, ordered[1:]
        ):
            if curr_start <= prev_end:
                issues.append(
                    f"Hay tramos por tiempo traslapados ({prev_start}-{prev_end} y "
                    f"{curr_start}-{curr_end})."
                )
                break
            if curr_start > prev_end + 1:
                issues.append(
                    f"Hay un hueco sin cubrir entre {prev_end} y {curr_start} piezas "
                    "en la tabla de tramos por tiempo."
                )
                break

    return issues


def resolve_time_tier_rate(
    time_rate_tiers: Any,
    quantity: int,
    financial: Dict[str, Any],
) -> Dict[str, Any]:
    qty = max(1, int(quantity))
    rows = _to_records(time_rate_tiers)
    productive_minutes = _non_negative_float(
        financial.get("productive_minutes", 0.0)
    )
    separate_op = bool(financial.get("separate_operator_resource", False))
    denom = productive_minutes * 2.0 if separate_op else productive_minutes
    base_recovery = _non_negative_float(
        financial.get("monthly_pool", 0.0)
    ) + _non_negative_float(
        financial.get(
            "monthly_labor_pool",
            financial.get("operator_monthly_pay", 0.0),
        )
    )

    parsed_tiers: List[Dict[str, Any]] = []
    for row in rows:
        desde_f = _finite_float(row.get("Desde piezas"))
        hasta_f = _finite_float(row.get("Hasta piezas"))
        goal_f = _finite_float(row.get("Meta mensual ($)"))
        if desde_f is None or hasta_f is None or goal_f is None:
            continue
        desde = max(1, int(round(desde_f)))
        hasta = max(desde, int(round(hasta_f)))
        mode = str(row.get("Modo tarifa") or "calculada").strip().casefold()
        if mode not in ("calculada", "manual"):
            mode = "calculada"
        manual_rate = _non_negative_float(row.get("Tarifa manual ($/min)"), 0.0)
        goal = max(0.0, goal_f)
        calc_rate = (base_recovery + goal) / denom if denom > 0 else 0.0
        eff_rate = (
            manual_rate if (mode == "manual" and manual_rate > 0.0) else calc_rate
        )
        parsed_tiers.append({
            "desde_piezas": desde,
            "hasta_piezas": hasta,
            "tier_label": format_time_tier_range(desde, hasta),
            "monthly_goal": goal,
            "mode": mode,
            "manual_rate": manual_rate,
            "calculated_rate": calc_rate,
            "effective_rate": eff_rate,
        })

    if not parsed_tiers:
        fallback_rate = _non_negative_float(
            financial.get("desired_rate", financial.get("allocation_rate", 0.0))
        )
        fallback_goal = _non_negative_float(
            financial.get("monthly_goal_desired", financial.get("monthly_goal", 0.0))
        )
        return {
            "desde_piezas": 1,
            "hasta_piezas": 1_000_000_000,
            "tier_label": "1+",
            "monthly_goal": fallback_goal,
            "mode": "calculada",
            "manual_rate": 0.0,
            "calculated_rate": fallback_rate,
            "effective_rate": fallback_rate,
        }

    parsed_tiers.sort(key=lambda t: (t["desde_piezas"], t["hasta_piezas"]))
    for tier in parsed_tiers:
        if tier["desde_piezas"] <= qty <= tier["hasta_piezas"]:
            return tier
    if qty < parsed_tiers[0]["desde_piezas"]:
        return parsed_tiers[0]
    return parsed_tiers[-1]


def build_time_rate_tiers_preview(
    time_rate_tiers: Any,
    financial: Dict[str, Any],
) -> Any:
    rows = _to_records(time_rate_tiers)
    base_recovery = _non_negative_float(
        financial.get("monthly_pool", 0.0)
    ) + _non_negative_float(
        financial.get(
            "monthly_labor_pool",
            financial.get("operator_monthly_pay", 0.0),
        )
    )
    productive_minutes = _non_negative_float(
        financial.get("productive_minutes", 0.0)
    )
    separate_op = bool(financial.get("separate_operator_resource", False))
    denom = productive_minutes * 2.0 if separate_op else productive_minutes

    preview_rows: List[Dict[str, Any]] = []
    for row in rows:
        desde_f = _finite_float(row.get("Desde piezas"))
        hasta_f = _finite_float(row.get("Hasta piezas"))
        goal_f = _finite_float(row.get("Meta mensual ($)"))
        if desde_f is None or hasta_f is None or goal_f is None:
            continue
        desde = max(1, int(round(desde_f)))
        hasta = max(desde, int(round(hasta_f)))
        goal = max(0.0, goal_f)
        mode = str(row.get("Modo tarifa") or "calculada").strip().casefold()
        manual_rate = _non_negative_float(row.get("Tarifa manual ($/min)"), 0.0)
        total_recovery = base_recovery + goal
        calc_rate = total_recovery / denom if denom > 0 else 0.0
        eff_rate = (
            manual_rate if (mode == "manual" and manual_rate > 0.0) else calc_rate
        )
        preview_rows.append({
            "Tramo (piezas iguales)": format_time_tier_range(desde, hasta),
            "Meta libre mensual ($)": goal,
            "Recuperación mensual ($)": total_recovery,
            "Tarifa calculada ($/min)": calc_rate,
            "Modo": "Manual" if mode == "manual" else "Calculada",
            "Tarifa efectiva ($/min)": eff_rate,
        })

    columns = [
        "Tramo (piezas iguales)",
        "Meta libre mensual ($)",
        "Recuperación mensual ($)",
        "Tarifa calculada ($/min)",
        "Modo",
        "Tarifa efectiva ($/min)",
    ]
    return _to_table(preview_rows, columns)


def calculate_quick_multi_design_quote(
    design_items: Sequence[Dict[str, Any]],
    extras_total: float,
    financial: Dict[str, Any],
    time_rate_tiers: Any,
    *,
    apply_extra_margin: bool = False,
    extra_margin_pct: int = 0,
    apply_discount: bool = False,
    discount_pct: int = 0,
) -> Tuple[List[Dict[str, Any]], float]:
    eff_margin_pct = max(0, int(extra_margin_pct)) if apply_extra_margin else 0
    eff_discount_pct = (
        min(99, max(0, int(discount_pct))) if apply_discount else 0
    )
    min_rate = _non_negative_float(financial.get("min_rate", 0.0))

    preliminary: List[Dict[str, Any]] = []
    for item in design_items:
        qty = max(1, int(item.get("cantidad", 1)))
        run_minutes, run_source = resolve_embroidery_run_minutes(item)
        tier_info = resolve_time_tier_rate(time_rate_tiers, qty, financial)
        eff_rate = tier_info["effective_rate"]
        time_base_total = qty * run_minutes * eff_rate
        min_floor_total = qty * run_minutes * min_rate
        preliminary.append({
            **item,
            "cantidad": qty,
            "bordado_minutos_efectivos": run_minutes,
            "fuente_tiempo_bordado": run_source,
            "tarifa_minuto_aplicada": eff_rate,
            "tramo_tiempo_aplicado": tier_info["tier_label"],
            "meta_tramo_aplicada": tier_info["monthly_goal"],
            "modo_tarifa_aplicada": tier_info["mode"],
            "time_base_total": time_base_total,
            "min_floor_total": min_floor_total,
        })

    weights = [row["time_base_total"] for row in preliminary]
    if sum(weights) <= 0:
        weights = [float(row["cantidad"]) for row in preliminary]
    shares = _prorate_amount(_non_negative_float(extras_total), weights)

    line_discount_limits = [
        calculate_max_discount_pct(
            row["min_floor_total"] + share,
            row["time_base_total"] + share,
        )
        for row, share in zip(preliminary, shares)
    ]
    max_discount_pct = min(line_discount_limits, default=0)
    applied_discount_pct = min(eff_discount_pct, max_discount_pct)

    calculated: List[Dict[str, Any]] = []
    for row, share, line_max_disc in zip(
        preliminary, shares, line_discount_limits
    ):
        qty = row["cantidad"]
        run_minutes = row["bordado_minutos_efectivos"]
        base_total = row["time_base_total"] + share
        min_base_total = row["min_floor_total"] + share
        adj = apply_general_adjustments(
            base_total, qty, eff_margin_pct, applied_discount_pct
        )
        min_adj = apply_general_adjustments(
            min_base_total, qty, eff_margin_pct, applied_discount_pct
        )
        total_design_minutes = qty * run_minutes
        updated = dict(row)
        updated.update({
            "effective_heads": 1,
            "runs": qty,
            "machine_minutes": total_design_minutes,
            "setup_out_minutes": 0.0,
            "piece_manual_out_minutes": 0.0,
            "order_manual_share_minutes": 0.0,
            "in_cycle_manual_minutes": 0.0,
            "shop_minutes": total_design_minutes,
            "operator_minutes": 0.0,
            "combined_order_minutes": total_design_minutes,
            "allocation_cost": row["time_base_total"],
            "materiales_total": 0.0,
            "otros_directos_asignados": share,
            "cost_total": base_total,
            "cost_unit": base_total / qty,
            "gross_price_total": adj["gross_total"],
            "gross_price_unit": adj["gross_unit"],
            "discount_amount": adj["discount_amount"],
            "price_total": adj["net_total"],
            "price_unit": adj["net_unit"],
            "breakeven_total": None,
            "breakeven_unit": None,
            "min_base_total": min_base_total,
            "min_price_total": min_adj["net_total"],
            "min_price_unit": min_adj["net_unit"],
            "desired_base_total": base_total,
            "desired_price_total": adj["net_total"],
            "desired_price_unit": adj["net_unit"],
            "margen_pct": float(eff_margin_pct),
            "descuento_pct": float(applied_discount_pct),
            "max_discount_pct": line_max_disc,
        })
        calculated.append(updated)

    return calculated, 0.0


def evaluate_locked_quote_real_cost(
    locked_commercial: Dict[str, Any],
    detailed_items: Sequence[Dict[str, Any]],
    financial: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    breakeven_total = float(
        sum(
            _non_negative_float(item.get("breakeven_total"), 0.0)
            for item in detailed_items
        )
    )
    min_reference_total = float(
        sum(
            _non_negative_float(item.get("min_base_total"), 0.0)
            for item in detailed_items
        )
    )
    materials_total = float(
        sum(
            _non_negative_float(item.get("materiales_total"), 0.0)
            for item in detailed_items
        )
    )
    total_qty = max(
        1,
        sum(max(1, int(item.get("cantidad", 1))) for item in detailed_items),
    )
    locked_subtotal_sin_iva = _non_negative_float(
        locked_commercial.get(
            "subtotal_sin_iva", locked_commercial.get("precio_total", 0.0)
        )
    )
    real_profit_total = locked_subtotal_sin_iva - breakeven_total
    below_breakeven = (locked_subtotal_sin_iva + 1e-6) < breakeven_total
    below_min_goal = (not below_breakeven) and (
        (locked_subtotal_sin_iva + 1e-6) < min_reference_total
    )

    alerts: List[str] = []
    if below_breakeven:
        alerts.append(
            "ALERTA DE RENTABILIDAD: El precio respetado al cliente "
            f"(${locked_subtotal_sin_iva:,.2f} sin IVA) queda por debajo de tu "
            f"costo real de producción (${breakeven_total:,.2f})."
        )
    elif below_min_goal:
        alerts.append(
            "AVISO DE RENTABILIDAD: El precio respetado al cliente "
            f"(${locked_subtotal_sin_iva:,.2f} sin IVA) cubre tu costo real "
            f"(${breakeven_total:,.2f}), pero queda debajo de la referencia de "
            f"tu Meta Mínima (${min_reference_total:,.2f})."
        )

    return {
        "costo_equilibrio_total": breakeven_total,
        "costo_equilibrio_unitario": breakeven_total / total_qty,
        "referencia_minima_total": min_reference_total,
        "materiales_total": materials_total,
        "utilidad_real_total": real_profit_total,
        "utilidad_real_unitaria": real_profit_total / total_qty,
        "debajo_equilibrio": below_breakeven,
        "debajo_meta_minima": below_min_goal,
        "alertas_rentabilidad": alerts,
    }

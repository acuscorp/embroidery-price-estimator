import unittest

try:
    import pandas as pd
except ImportError:
    pd = None

from repositories.configuration_repository import DEFAULT_CONFIGURATION
from services.quote_calculations import (
    apply_general_adjustments,
    calculate_max_discount_pct,
    calculate_design_line,
    calculate_financials,
    calculate_multi_design_quote,
    calculate_volume_schedule,
    collect_data_certainty_notices,
    find_applicable_margin,
    hms_to_minutes,
    resolve_embroidery_run_minutes,
    sync_design_technical_materials,
    validate_margin_tiers,
    validate_quote,
    calculate_quick_multi_design_quote,
    evaluate_locked_quote_real_cost,
    resolve_time_tier_rate,
    validate_time_rate_tiers,
)


def _table(rows):
    return pd.DataFrame(rows) if pd is not None else list(rows)


def _records(table):
    if pd is not None and isinstance(table, pd.DataFrame):
        return table.to_dict(orient="records")
    return list(table)


class DesignPricingTests(unittest.TestCase):
    def test_each_design_uses_its_own_quantity_margin(self):
        tiers = _table([
            {"Desde piezas": 1, "Hasta piezas": 29, "Margen (%)": 50.0},
            {"Desde piezas": 30, "Hasta piezas": 999999, "Margen (%)": 30.0},
        ])
        small_quantity = 20
        large_quantity = 1000
        small_margin = find_applicable_margin(tiers, small_quantity)
        large_margin = find_applicable_margin(tiers, large_quantity)
        self.assertEqual(small_margin, 50.0)
        self.assertEqual(large_margin, 30.0)

        small_design = calculate_design_line(
            small_quantity, 2, 5.0, 5.0, 0.0, 1.0, 2.0, 0.0, small_margin
        )
        large_design = calculate_design_line(
            large_quantity, 2, 5.0, 5.0, 0.0, 1.0, 100.0, 0.0, large_margin
        )
        self.assertAlmostEqual(
            small_design["price_total"],
            small_design["cost_total"] / 0.5,
        )
        self.assertAlmostEqual(
            large_design["price_total"],
            large_design["cost_total"] / 0.7,
        )
        self.assertNotEqual(
            small_design["price_unit"], large_design["price_unit"]
        )

    def test_workshop_rates_and_wilcom_xv_leslie_volume_schedule(self):
        financial = calculate_financials(
            DEFAULT_CONFIGURATION["monthly_costs"],
            47000.0,
            idle_pct=10.0,
            work_hours=8.0,
            work_days=26,
            operator_monthly_pay=0.0,
            monthly_goal_min=35000.0,
            monthly_goal_desired=47000.0,
            separate_operator_resource=False,
        )
        self.assertAlmostEqual(financial["productive_minutes"], 11232.0)
        self.assertAlmostEqual(financial["breakeven_rate"], 7740.0 / 11232.0, places=6)
        self.assertAlmostEqual(financial["min_rate"], 42740.0 / 11232.0, places=6)
        self.assertAlmostEqual(financial["desired_rate"], 54740.0 / 11232.0, places=6)

        catalog = _table(DEFAULT_CONFIGURATION["materials"])
        materials = sync_design_technical_materials(
            catalog,
            [],
            top_thread_m=36.96,
            bobbin_thread_m=11.09,
            thread_waste_pct=0.0,
            use_backing_cut=True,
            backing_cut_width_cm=20.0,
            backing_cut_height_cm=21.0,
            backing_layers=1,
            backing_waste_pct=0.0,
        )
        design_item = {
            "id": "xv-leslie",
            "nombre": "Mis XV Leslie",
            "cantidad": 10,
            "cabezales_usados": 2,
            "cabezales_simultaneos": True,
            "wilcom_horas": 0,
            "wilcom_minutos": 11,
            "wilcom_segundos": 55,
            "preparacion_minutos": 15.0,
            "manual_fuera_pieza_min": 0.0,
            "manual_dentro_ciclo_min": 5.0,
            "materiales": materials,
        }
        zero_tiers = _table(DEFAULT_CONFIGURATION["margin_tiers"])
        schedule = _records(
            calculate_volume_schedule(
                design_item,
                catalog,
                financial,
                zero_tiers,
                [1, 2, 10],
            )
        )
        by_qty = {row["Piezas"]: row for row in schedule}

        # 1 pieza: 1 corrida (11m55s) + 15m fuera de ciclo = 26.9167 min
        self.assertEqual(by_qty[1]["Corridas"], 1)
        self.assertAlmostEqual(by_qty[1]["Tu costo / pza ($)"], 19.24, places=2)
        self.assertAlmostEqual(
            by_qty[1]["Precio base / pza ($)"], 131.87, places=2
        )
        self.assertEqual(by_qty[1]["Descuento máximo (%)"], 21)
        self.assertAlmostEqual(
            by_qty[1]["Precio final / pza ($)"], 131.87, places=2
        )

        # 2 piezas simultáneas: misma corrida, costo por pieza cae a la mitad + material
        self.assertEqual(by_qty[2]["Corridas"], 1)
        self.assertAlmostEqual(by_qty[2]["Tu costo / pza ($)"], 9.96, places=2)
        self.assertAlmostEqual(
            by_qty[2]["Precio base / pza ($)"], 66.28, places=2
        )
        self.assertEqual(by_qty[2]["Descuento máximo (%)"], 21)

        # 10 piezas: 5 corridas + 15m fuera de ciclo = 74.5833 min (dentro de ciclo no duplica)
        self.assertEqual(by_qty[10]["Corridas"], 5)
        self.assertAlmostEqual(by_qty[10]["Tu costo / pza ($)"], 5.83, places=2)
        self.assertAlmostEqual(
            by_qty[10]["Precio base / pza ($)"], 37.04, places=2
        )
        self.assertEqual(by_qty[10]["Descuento máximo (%)"], 21)

        # Con IVA 16% activado
        vat_schedule = _records(
            calculate_volume_schedule(
                design_item,
                catalog,
                financial,
                zero_tiers,
                [10],
                apply_vat=True,
                vat_rate_pct=16.0,
            )
        )
        self.assertAlmostEqual(
            vat_schedule[0]["Total final ($)"],
            by_qty[10]["Total final ($)"] * 1.16,
            places=2,
        )

        # Margen adicional general entero (+10%) y descuento general entero (-20%) aplicados parejo a toda la tabla
        adj_schedule = _records(
            calculate_volume_schedule(
                design_item,
                catalog,
                financial,
                None,
                [1, 10, 50],
                apply_extra_margin=True,
                extra_margin_pct=10,
                apply_discount=True,
                discount_pct=20,
            )
        )
        adj_by_qty = {row["Piezas"]: row for row in adj_schedule}
        self.assertAlmostEqual(
            adj_by_qty[1]["Total final ($)"],
            by_qty[1]["Total final ($)"] * 1.10 * 0.80,
            places=2,
        )
        self.assertAlmostEqual(
            adj_by_qty[10]["Total final ($)"],
            by_qty[10]["Total final ($)"] * 1.10 * 0.80,
            places=2,
        )

        capped_schedule = _records(
            calculate_volume_schedule(
                design_item,
                catalog,
                financial,
                None,
                [10],
                apply_discount=True,
                discount_pct=99,
            )
        )
        self.assertEqual(capped_schedule[0]["Descuento aplicado (%)"], 21)
        self.assertAlmostEqual(
            capped_schedule[0]["Precio final / pza ($)"],
            by_qty[10]["Precio base / pza ($)"] * 0.79,
            places=2,
        )

    def test_maximum_discount_respects_minimum_price_floor(self):
        self.assertEqual(calculate_max_discount_pct(80.0, 100.0), 20)
        self.assertEqual(calculate_max_discount_pct(100.0, 100.0), 0)
        self.assertEqual(calculate_max_discount_pct(110.0, 100.0), 0)
        self.assertEqual(calculate_max_discount_pct(0.0, 100.0), 99)

    def test_quote_discount_is_capped_at_minimum_goal(self):
        adj = apply_general_adjustments(100.0, quantity=2, extra_margin_pct=10, discount_pct=10)
        self.assertAlmostEqual(adj["gross_total"], 110.0)
        self.assertAlmostEqual(adj["discount_amount"], 11.0)
        self.assertAlmostEqual(adj["net_total"], 99.0)
        self.assertAlmostEqual(adj["net_unit"], 49.5)

        financial = calculate_financials(
            DEFAULT_CONFIGURATION["monthly_costs"],
            47000.0,
            idle_pct=10.0,
            work_hours=8.0,
            work_days=26,
            operator_monthly_pay=0.0,
            monthly_goal_min=35000.0,
            monthly_goal_desired=47000.0,
        )
        calculated, detail, _ = calculate_multi_design_quote(
            [{"id": "d1", "nombre": "Vestido", "cantidad": 5, "wilcom_minutos": 10, "materiales": []}],
            DEFAULT_CONFIGURATION["materials"],
            0.0,
            financial,
            apply_discount=True,
            discount_pct=95,
        )
        self.assertEqual(
            calculated[0]["descuento_pct"],
            calculated[0]["max_discount_pct"],
        )
        self.assertGreaterEqual(
            calculated[0]["price_total"],
            calculated[0]["min_price_total"],
        )
        schedule = _records(
            calculate_volume_schedule(
                calculated[0],
                DEFAULT_CONFIGURATION["materials"],
                financial,
                quantities=[5],
                fixed_direct_cost=calculated[0]["otros_directos_asignados"],
                apply_discount=True,
                discount_pct=95,
            )
        )
        self.assertEqual(
            schedule[0]["Descuento máximo (%)"],
            calculated[0]["max_discount_pct"],
        )
        self.assertAlmostEqual(
            schedule[0]["Total final ($)"],
            calculated[0]["price_total"],
            places=2,
        )
        issues = validate_quote(
            True,
            2,
            detail,
            financial["combined_productive_minutes"],
            calculated_items=calculated,
        )
        self.assertFalse(any("debajo de tu costo real" in i for i in issues))

    def test_multi_design_discount_uses_lowest_design_limit(self):
        financial = calculate_financials(
            DEFAULT_CONFIGURATION["monthly_costs"],
            47000.0,
            idle_pct=10.0,
            work_hours=8.0,
            work_days=26,
            operator_monthly_pay=0.0,
            monthly_goal_min=35000.0,
            monthly_goal_desired=47000.0,
        )
        designs = [
            {
                "id": "small",
                "nombre": "Logo pequeño",
                "cantidad": 1,
                "wilcom_minutos": 1,
                "preparacion_minutos": 3.0,
                "materiales": [],
            },
            {
                "id": "large",
                "nombre": "Logo grande",
                "cantidad": 20,
                "wilcom_minutos": 12,
                "preparacion_minutos": 15.0,
                "materiales": [],
            },
        ]
        calculated, _, _ = calculate_multi_design_quote(
            designs,
            DEFAULT_CONFIGURATION["materials"],
            120.0,
            financial,
            apply_discount=True,
            discount_pct=99,
        )

        quote_limit = min(
            item["max_discount_pct"] for item in calculated
        )
        self.assertTrue(calculated)
        for item in calculated:
            self.assertEqual(item["descuento_pct"], quote_limit)
            self.assertLessEqual(
                item["descuento_pct"], item["max_discount_pct"]
            )
            self.assertGreaterEqual(
                item["price_total"], item["min_price_total"]
            )

    def test_non_simultaneous_heads_and_real_runtime_override_wilcom(self):
        run_min, source = resolve_embroidery_run_minutes({
            "wilcom_horas": 0,
            "wilcom_minutos": 11,
            "wilcom_segundos": 55,
            "real_horas": 0,
            "real_minutos": 9,
            "real_segundos": 16,
        })
        self.assertEqual(source, "real")
        self.assertAlmostEqual(run_min, hms_to_minutes(0, 9, 16))

        non_sim = calculate_design_line(
            10, 2, run_min, 0.0, 15.0, 4.0, 0.0, 0.0, 0.0,
            simultaneous_heads=False,
        )
        self.assertEqual(non_sim["effective_heads"], 1)
        self.assertEqual(non_sim["runs"], 10)

    def test_find_applicable_margin_ignores_invalid_or_nan_margins(self):
        tiers = _table([
            {"Desde piezas": 1, "Hasta piezas": 10, "Margen (%)": float("nan")},
            {"Desde piezas": 11, "Hasta piezas": 20, "Margen (%)": 100.0},
            {"Desde piezas": 21, "Hasta piezas": 30, "Margen (%)": -5.0},
            {"Desde piezas": 31, "Hasta piezas": 50, "Margen (%)": 42.5},
        ])
        self.assertIsNone(find_applicable_margin(tiers, 5))
        self.assertIsNone(find_applicable_margin(tiers, 15))
        self.assertIsNone(find_applicable_margin(tiers, 25))
        self.assertEqual(find_applicable_margin(tiers, 40), 42.5)

    def test_validate_margin_tiers_and_pending_cost_warnings(self):
        overlapping = _table([
            {"Desde piezas": 1, "Hasta piezas": 30, "Margen (%)": 20.0},
            {"Desde piezas": 30, "Hasta piezas": 100, "Margen (%)": 10.0},
        ])
        overlap_issues = validate_margin_tiers(overlapping)
        self.assertTrue(any("traslapados" in issue for issue in overlap_issues))

        invalid_values = _table([
            {"Desde piezas": 1, "Hasta piezas": 20, "Margen (%)": None},
            {"Desde piezas": 25, "Hasta piezas": 20, "Margen (%)": 100.0},
        ])
        value_issues = validate_margin_tiers(invalid_values)
        self.assertTrue(any("numéricos completos" in issue for issue in value_issues))
        self.assertTrue(any("no puede superar el final" in issue for issue in value_issues))
        self.assertTrue(any("menor que 100%" in issue for issue in value_issues))

        notices = collect_data_certainty_notices(
            monthly_costs=DEFAULT_CONFIGURATION["monthly_costs"],
            idle_pct_status="Estimado",
            personal_tax_note_enabled=True,
        )
        self.assertTrue(
            any("Aceite, agujas y mantenimiento" in w for w in notices["warnings"])
        )
        self.assertTrue(
            any("Tiempo improductivo" in n for n in notices["notes"])
        )
        self.assertTrue(
            any("Financiamiento de la máquina" in n for n in notices["notes"])
        )
        self.assertTrue(
            any("impuestos personales" in n for n in notices["notes"])
        )

    def test_validate_quote_passes_with_confirmed_valid_inputs(self):
        tiers = _table([
            {"Desde piezas": 1, "Hasta piezas": 29, "Margen (%)": 0.0},
            {"Desde piezas": 30, "Hasta piezas": 99, "Margen (%)": 0.0},
        ])
        confirmed_costs = [
            {"Concepto": "Renta", "Activo": True, "Costo mensual ($)": 3000.0, "Estado": "Confirmado"}
        ]
        issues = validate_quote(
            machine_heads_note=True,
            heads=2,
            material_detail=_table([]),
            combined_productive_minutes=11232.0,
            margin_tiers=tiers,
            monthly_costs=confirmed_costs,
        )
        self.assertEqual(issues, [])

    def test_quick_quote_applies_independent_tier_per_design_and_leaves_breakeven_pending(self):
        financial = calculate_financials(
            DEFAULT_CONFIGURATION["monthly_costs"],
            47000.0,
            idle_pct=0.0,
            work_hours=8.0,
            work_days=26,
            operator_monthly_pay=0.0,
            monthly_goal_min=35000.0,
            monthly_goal_desired=47000.0,
        )
        # 26 * 8 * 60 = 12,480 min; las tarifas semilla manuales se conservan.
        self.assertAlmostEqual(financial["productive_minutes"], 12480.0)
        tiers = _table(DEFAULT_CONFIGURATION["time_rate_tiers"])
        self.assertEqual(validate_time_rate_tiers(tiers), [])

        r1 = resolve_time_tier_rate(tiers, 1, financial)
        r5 = resolve_time_tier_rate(tiers, 5, financial)
        r20 = resolve_time_tier_rate(tiers, 20, financial)
        r60 = resolve_time_tier_rate(tiers, 60, financial)
        self.assertEqual(
            [r1["effective_rate"], r5["effective_rate"], r20["effective_rate"], r60["effective_rate"]],
            [5.0, 4.5, 4.0, 3.5],
        )

        # Dos diseños distintos en una misma cotización: 5 pzas + 45 pzas = 50 total,
        # pero cada diseño debe usar SU propio tramo (2-11 y 12-49, NO 50+).
        designs = [
            {
                "id": "pecho",
                "nombre": "Logo pecho",
                "cantidad": 5,
                "wilcom_horas": 0,
                "wilcom_minutos": 6,
                "wilcom_segundos": 0,
            },
            {
                "id": "espalda",
                "nombre": "Espalda",
                "cantidad": 45,
                "wilcom_horas": 0,
                "wilcom_minutos": 10,
                "wilcom_segundos": 0,
            },
        ]
        items, mat_total = calculate_quick_multi_design_quote(
            designs, 0.0, financial, tiers
        )
        self.assertEqual(mat_total, 0.0)
        self.assertEqual(items[0]["tramo_tiempo_aplicado"], "2–11")
        self.assertEqual(items[1]["tramo_tiempo_aplicado"], "12–49")
        self.assertAlmostEqual(
            items[0]["price_unit"], 6.0 * 4.5, places=4
        )
        self.assertAlmostEqual(
            items[1]["price_unit"], 10.0 * 4.0, places=4
        )
        self.assertIsNone(items[0]["breakeven_total"])
        self.assertIsNone(items[1]["breakeven_total"])

    def test_validate_time_rate_tiers_detects_gaps_overlaps_and_invalid_manual_rate(self):
        gap_tiers = [
            {"Desde piezas": 1, "Hasta piezas": 5, "Meta mensual ($)": 60000.0, "Modo tarifa": "calculada", "Tarifa manual ($/min)": 0.0},
            {"Desde piezas": 8, "Hasta piezas": 50, "Meta mensual ($)": 45000.0, "Modo tarifa": "calculada", "Tarifa manual ($/min)": 0.0},
        ]
        self.assertTrue(
            any("hueco" in msg for msg in validate_time_rate_tiers(gap_tiers))
        )

        overlap_tiers = [
            {"Desde piezas": 1, "Hasta piezas": 10, "Meta mensual ($)": 60000.0, "Modo tarifa": "calculada", "Tarifa manual ($/min)": 0.0},
            {"Desde piezas": 10, "Hasta piezas": 50, "Meta mensual ($)": 45000.0, "Modo tarifa": "calculada", "Tarifa manual ($/min)": 0.0},
        ]
        self.assertTrue(
            any("traslapados" in msg for msg in validate_time_rate_tiers(overlap_tiers))
        )

        bad_manual = [
            {"Desde piezas": 1, "Hasta piezas": 50, "Meta mensual ($)": 60000.0, "Modo tarifa": "manual", "Tarifa manual ($/min)": 0.0},
        ]
        self.assertTrue(
            any("manual" in msg for msg in validate_time_rate_tiers(bad_manual))
        )

    def test_evaluate_locked_quote_real_cost_detects_profit_and_underpricing_alerts(self):
        locked = {"subtotal_sin_iva": 100.0, "precio_total": 116.0}
        profitable_items = [
            {"cantidad": 2, "breakeven_total": 25.0, "min_base_total": 80.0, "materiales_total": 3.0}
        ]
        res_ok = evaluate_locked_quote_real_cost(locked, profitable_items)
        self.assertAlmostEqual(res_ok["utilidad_real_total"], 75.0)
        self.assertFalse(res_ok["debajo_equilibrio"])
        self.assertFalse(res_ok["debajo_meta_minima"])
        self.assertEqual(res_ok["alertas_rentabilidad"], [])

        loss_items = [
            {"cantidad": 2, "breakeven_total": 130.0, "min_base_total": 180.0, "materiales_total": 40.0}
        ]
        res_loss = evaluate_locked_quote_real_cost(locked, loss_items)
        self.assertTrue(res_loss["debajo_equilibrio"])
        self.assertAlmostEqual(res_loss["utilidad_real_total"], -30.0)
        self.assertTrue(
            any("ALERTA DE RENTABILIDAD" in a for a in res_loss["alertas_rentabilidad"])
        )


if __name__ == "__main__":
    unittest.main()

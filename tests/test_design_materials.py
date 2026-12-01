import unittest

try:
    import pandas as pd
except ImportError:
    pd = None

from services.quote_calculations import (
    calculate_backing_consumption_cm2,
    calculate_design_materials,
    find_missing_materials,
    suggest_backing_cut_dimensions,
    sync_design_technical_materials,
    validate_quote,
)


def _table(rows):
    return pd.DataFrame(rows) if pd is not None else list(rows)


def _records(table):
    if pd is not None and isinstance(table, pd.DataFrame):
        return table.to_dict(orient="records")
    return list(table)


class DesignMaterialsTests(unittest.TestCase):
    def setUp(self):
        self.catalog = _table([
            {
                "Material": "Hilo superior",
                "Activo": True,
                "Precio presentación ($)": 50.0,
                "Contenido presentación": 100.0,
                "Unidad": "m",
            },
            {
                "Material": "Pellón",
                "Activo": True,
                "Precio presentación ($)": 20.0,
                "Contenido presentación": 10.0,
                "Unidad": "cm²",
            },
        ])

    def test_consumption_is_specific_to_each_design(self):
        first_details, first_total = calculate_design_materials(
            self.catalog,
            [
                {"Material": "Hilo superior", "Consumo por pieza": 2.0},
                {"Material": "Pellón", "Consumo por pieza": 0.0},
            ],
            3,
        )
        second_details, second_total = calculate_design_materials(
            self.catalog,
            [
                {"Material": "Hilo superior", "Consumo por pieza": 0.0},
                {"Material": "Pellón", "Consumo por pieza": 1.5},
            ],
            3,
        )

        self.assertAlmostEqual(first_total, 3.0)
        self.assertAlmostEqual(second_total, 9.0)
        first_rows = {r["Material"]: r for r in _records(first_details)}
        second_rows = {r["Material"]: r for r in _records(second_details)}
        self.assertAlmostEqual(first_rows["Hilo superior"]["Costo total ($)"], 3.0)
        self.assertAlmostEqual(second_rows["Pellón"]["Costo total ($)"], 9.0)

    def test_catalog_prices_override_legacy_global_consumption(self):
        legacy_rows = [
            {**row, "Consumo por pieza": 100.0}
            for row in _records(self.catalog)
        ]
        details, total = calculate_design_materials(
            _table(legacy_rows),
            [{"Material": "Hilo superior", "Consumo por pieza": 2.0}],
            3,
        )
        rows = _records(details)
        self.assertAlmostEqual(total, 3.0)
        self.assertEqual([r["Material"] for r in rows], ["Hilo superior"])

    def test_backing_cut_and_wilcom_sync_calculation(self):
        sug_w, sug_h = suggest_backing_cut_dimensions(13.09, 13.68, 3.5)
        self.assertAlmostEqual(sug_w, 20.09)
        self.assertAlmostEqual(sug_h, 20.68)

        area = calculate_backing_consumption_cm2(20.0, 20.0, layers=2, waste_pct=10.0)
        self.assertAlmostEqual(area, 880.0)

        synced = sync_design_technical_materials(
            self.catalog,
            [],
            top_thread_m=36.96,
            thread_waste_pct=5.0,
            use_backing_cut=True,
            backing_cut_width_cm=20.0,
            backing_cut_height_cm=21.0,
            backing_layers=1,
            backing_waste_pct=0.0,
        )
        by_name = {r["Material"]: r["Consumo por pieza"] for r in synced}
        self.assertAlmostEqual(by_name["Hilo superior"], 36.96 * 1.05, places=4)
        self.assertAlmostEqual(by_name["Pellón"], 420.0)

    def test_validate_quote_reports_missing_materials_with_positive_consumption(self):
        design_items = [
            {
                "nombre": "Logo pecho",
                "codigo": "0000-0001-0001",
                "materiales": [
                    {"Material": "Hilo superior", "Consumo por pieza": 1.0},
                    {"Material": "Hilo metálico", "Consumo por pieza": 2.5},
                    {"Material": "Material sin uso", "Consumo por pieza": 0.0},
                ],
            }
        ]
        missing = find_missing_materials(self.catalog, design_items)
        self.assertEqual(missing, [("Logo pecho", "Hilo metálico")])

        issues = validate_quote(
            machine_heads_note=True,
            heads=1,
            material_detail=_table([]),
            combined_productive_minutes=1000.0,
            margin_tiers=_table([]),
            material_catalog=self.catalog,
            design_items=design_items,
        )
        self.assertEqual(len(issues), 1)
        self.assertIn("Hilo metálico (Logo pecho)", issues[0])


if __name__ == "__main__":
    unittest.main()

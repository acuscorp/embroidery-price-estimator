from datetime import date
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import repositories.configuration_repository as configuration_repository
import repositories.design_repository as design_repository
import repositories.quote_repository as quote_repository


class ConfigurationRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = Path(self.temp_dir.name) / "test.db"
        self.db_patch = patch.object(quote_repository, "DB_PATH", database)
        self.design_db_patch = patch.object(design_repository, "DB_PATH", database)
        self.db_patch.start()
        self.design_db_patch.start()
        quote_repository.init_database()

    def tearDown(self):
        self.design_db_patch.stop()
        self.db_patch.stop()
        self.temp_dir.cleanup()

    def test_configuration_is_saved_and_loaded_from_database(self):
        configuration = {
            "monthly_costs": [
                {
                    "Concepto": "Renta",
                    "Activo": True,
                    "Costo mensual ($)": 3450.0,
                    "Estado": "Confirmado",
                    "Nota / Vigencia": "",
                }
            ],
            "materials": [
                {
                    "Material": "Hilo",
                    "Activo": True,
                    "Precio presentación ($)": 90.0,
                    "Contenido presentación": 5000.0,
                    "Unidad": "m",
                    "Merma (%)": 2.0,
                    "Estado": "Confirmado",
                    "Detalle presentación": "Cono",
                }
            ],
            "monthly_goal_min": 35000.0,
            "monthly_goal_desired": 47000.0,
            "active_goal_scenario": "minimo",
            "monthly_goal": 35000.0,
            "idle_pct": 12.5,
            "work_hours": 7.5,
            "work_days": 24,
            "operator_monthly_pay": 0.0,
            "heads": 4,
            "machine_heads_note": True,
            "margin_tiers": [
                {"Desde piezas": 1, "Hasta piezas": 50, "Margen (%)": 10.0}
            ],
            "volume_quantities": [1, 2, 6, 12],
            "vat_rate_pct": 16.0,
            "apply_vat_default": True,
        }

        self.assertIsNone(configuration_repository.get_configuration())
        configuration_repository.save_configuration(configuration)

        self.assertEqual(
            configuration_repository.get_configuration(),
            configuration,
        )

    def test_configuration_rejects_non_finite_numbers(self):
        with self.assertRaises(ValueError):
            configuration_repository.save_configuration(
                {"monthly_goal": float("nan")}
            )

        self.assertIsNone(configuration_repository.get_configuration())

    def test_defaults_seed_initial_workshop_values_and_pending_maintenance(self):
        configuration = configuration_repository.with_default_configuration(None)

        self.assertEqual(configuration["monthly_goal_min"], 40000.0)
        self.assertEqual(configuration["monthly_goal_desired"], 60000.0)
        self.assertEqual(configuration["monthly_goal"], 60000.0)
        self.assertEqual(configuration["operator_monthly_pay"], 0.0)
        self.assertFalse(configuration["separate_operator_resource"])
        self.assertNotIn("extras", configuration)

        active_sum = sum(
            row["Costo mensual ($)"]
            for row in configuration["monthly_costs"]
            if row["Activo"]
        )
        self.assertAlmostEqual(active_sum, 7740.0)
        pending = [
            row for row in configuration["monthly_costs"]
            if row["Estado"] == "Pendiente"
        ]
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["Costo mensual ($)"], 0.0)

        bobbin = next(
            row for row in configuration["materials"]
            if row["Material"] == "Hilo de bobina"
        )
        self.assertEqual(bobbin["Contenido presentación"], 28800.0)

    def test_saved_empty_lists_and_zero_values_are_preserved_not_reinjected(self):
        configuration = configuration_repository.with_default_configuration(
            {
                "monthly_costs": [],
                "materials": [],
                "margin_tiers": [],
                "extras": [{"Concepto": "Old global extra"}],
                "monthly_goal_min": 0.0,
                "monthly_goal_desired": 0.0,
                "active_goal_scenario": "deseado",
            }
        )
        self.assertEqual(configuration["monthly_costs"], [])
        self.assertEqual(configuration["materials"], [])
        self.assertEqual(configuration["margin_tiers"], [])
        self.assertNotIn("extras", configuration)
        self.assertEqual(configuration["monthly_goal"], 0.0)

    def test_legacy_explicit_monthly_goal_is_preserved(self):
        configuration = configuration_repository.with_default_configuration(
            {"monthly_goal": 17500.0}
        )
        self.assertEqual(configuration["monthly_goal"], 17500.0)
        self.assertEqual(configuration["monthly_goal_desired"], 17500.0)

    def test_custom_design_categories_stored_in_sqlite_work_without_code_changes(self):
        cfg = configuration_repository.with_default_configuration(None)
        cfg["design_categories"]["3000"] = "Uniformes Empresariales"
        configuration_repository.save_configuration(cfg)

        sub_id = design_repository.create_subcategory("Camisa Polo")
        design_id = design_repository.create_design(
            "3000", sub_id, "Logo Empresa", {"ancho_cm": 9.0, "alto_cm": 5.0}
        )
        design = design_repository.get_design(design_id)
        self.assertEqual(design["codigo"], f"3000-{sub_id:04d}-0001")

        quote_item = {
            "id": "line-1",
            "catalog_id": None,
            "category_id": "3000",
            "categoria_codigo": "3000",
            "subcategory_id": sub_id,
            "design_number": None,
            "codigo": f"3000-{sub_id:04d}-pendiente",
            "nombre": "Logo Gorra",
            "ancho_cm": 6.0,
            "alto_cm": 4.0,
        }
        q_id = quote_repository.save_quote(
            "",
            "Empresa SA",
            "",
            "",
            "Borrador",
            date(2026, 12, 1),
            {
                "precio_unitario": 50.0,
                "precio_total": 500.0,
                "design_items": [dict(quote_item)],
                "disenos": [dict(quote_item)],
            },
        )
        saved = json.loads(quote_repository.get_quote(q_id)["datos_json"])
        self.assertEqual(saved["design_items"][0]["codigo"], f"3000-{sub_id:04d}-0002")

    def test_default_idle_pct_is_zero_and_time_rate_tiers_persist_cleanly(self):
        defaults = configuration_repository.with_default_configuration(None)
        self.assertEqual(defaults["idle_pct"], 0.0)
        self.assertEqual(defaults["work_days"], 26)
        self.assertEqual(defaults["default_quote_mode"], "rapida")
        self.assertEqual(len(defaults["time_rate_tiers"]), 4)
        self.assertEqual(
            [row["Meta mensual ($)"] for row in defaults["time_rate_tiers"]],
            [60000.0, 52000.0, 47000.0, 40000.0],
        )
        self.assertEqual(
            [row["Modo tarifa"] for row in defaults["time_rate_tiers"]],
            ["manual"] * 4,
        )
        self.assertEqual(
            [row["Tarifa manual ($/min)"] for row in defaults["time_rate_tiers"]],
            [5.0, 4.5, 4.0, 3.5],
        )

        custom_cfg = copy.deepcopy(defaults) if "copy" in globals() else dict(defaults)
        custom_cfg["default_quote_mode"] = "detallada"
        custom_cfg["time_rate_tiers"] = [
            {
                "Desde piezas": 1,
                "Hasta piezas": 1000000000,
                "Meta mensual ($)": 50000.0,
                "Modo tarifa": "manual",
                "Tarifa manual ($/min)": 4.75,
            }
        ]
        configuration_repository.save_configuration(custom_cfg)
        loaded = configuration_repository.with_default_configuration(
            configuration_repository.get_configuration()
        )
        self.assertEqual(loaded["default_quote_mode"], "detallada")
        self.assertEqual(len(loaded["time_rate_tiers"]), 1)
        self.assertEqual(loaded["time_rate_tiers"][0]["Modo tarifa"], "manual")
        self.assertEqual(
            loaded["time_rate_tiers"][0]["Tarifa manual ($/min)"], 4.75
        )


if __name__ == "__main__":
    unittest.main()

from datetime import date
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import repositories.client_repository as client_repository
import repositories.design_image_repository as image_repository
import repositories.design_repository as design_repository
import repositories.quote_repository as quote_repository


APP_SCRIPT = str(Path(__file__).resolve().parents[1] / "cotizador_bordados.py")


class QuoteFlowEndToEndTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = Path(self.temp_dir.name) / "test_e2e.db"
        self.patches = [
            patch.object(quote_repository, "DB_PATH", database),
            patch.object(client_repository, "DB_PATH", database),
            patch.object(design_repository, "DB_PATH", database),
            patch.object(image_repository, "DB_PATH", database),
            patch.object(
                image_repository,
                "IMAGE_DIR",
                Path(self.temp_dir.name) / "images",
            ),
        ]
        for active_patch in self.patches:
            active_patch.start()
        quote_repository.init_database()

    def tearDown(self):
        for active_patch in reversed(self.patches):
            active_patch.stop()
        self.temp_dir.cleanup()

    def test_create_update_and_delete_quote_from_cotizador_ui(self):
        app = AppTest.from_file(APP_SCRIPT)
        app.run(timeout=15)
        self.assertFalse(app.exception)

        design_id = app.session_state["quote_design_items"][0]["id"]
        prefix = f"design_{design_id}_"

        # Usar subcategoría 'General' en 1 clic sobre base vacía
        app.button(key=prefix + "use_general_subcategory").click().run(timeout=15)
        self.assertFalse(app.exception)
        self.assertIsNotNone(app.session_state[prefix + "subcategory_id"])

        # Capturar datos del cliente y diseño
        app.text_input(key="quote_cliente_nombres").set_value("Eulalia")
        app.text_input(key="quote_cliente_apellidos").set_value("González")
        app.text_input(key=prefix + "name").set_value("XV Leslie")
        app.number_input(key=prefix + "width_mm").set_value(130.9)
        app.number_input(key=prefix + "height_mm").set_value(136.8)
        app.run(timeout=15)
        self.assertFalse(app.exception)

        # Guardar cotización nueva
        save_btn = app.button(key="save_quote")
        self.assertFalse(save_btn.disabled)
        save_btn.click().run(timeout=15)
        self.assertFalse(app.exception)

        saved_quotes = quote_repository.list_quotes()
        self.assertEqual(len(saved_quotes), 1)
        folio = saved_quotes[0]["folio"]
        self.assertEqual(app.session_state["quote_folio"], folio)
        self.assertEqual(len(client_repository.list_clients(include_archived=True)), 1)

        # Actualizar la misma cotización NO debe duplicar el cliente registrado
        app.checkbox(key=f"confirm_update_quote_{folio}").check().run(timeout=15)
        app.button(key="save_quote").click().run(timeout=15)
        self.assertFalse(app.exception)
        self.assertEqual(len(quote_repository.list_quotes()), 1)
        self.assertEqual(len(client_repository.list_clients(include_archived=True)), 1)

        # Eliminar la cotización directamente desde el Cotizador
        app.checkbox(key=f"confirm_delete_active_quote_{folio}").check().run(timeout=15)
        app.button(key="delete_active_quote_btn").click().run(timeout=15)
        self.assertFalse(app.exception)
        self.assertEqual(quote_repository.list_quotes(), [])
        self.assertEqual(app.session_state["quote_folio"], "")

    def test_history_handles_date_bounds_pdf_and_deletion_without_crash(self):
        # Crear dos cotizaciones en fechas distintas directamente en repositorio
        sub_id = next(
            item["id"] for item in design_repository.list_subcategories()
            if item["nombre"] == "General"
        )
        base_item = {
            "id": "d1",
            "catalog_id": None,
            "category_id": "1",
            "categoria_codigo": "1",
            "subcategory_id": sub_id,
            "design_number": 1,
            "codigo": f"1-{sub_id:04d}-0001",
            "nombre": "Logo pecho",
            "ancho_cm": 8.0,
            "alto_cm": 5.0,
            "cantidad": 10,
            "price_unit": 35.0,
            "price_total": 350.0,
            "gross_price_unit": 35.0,
            "gross_price_total": 350.0,
            "breakeven_unit": 6.0,
            "max_discount_pct": 15,
        }
        base_snapshot = {
            "cantidad": 10,
            "precio_unitario": 35.0,
            "precio_total": 350.0,
            "subtotal_sin_iva": 350.0,
            "subtotal_antes_descuento": 350.0,
            "materiales": 5.0,
            "otros_directos": 0.0,
            "costo_equilibrio_total": 60.0,
            "corridas": 5,
            "minutos_maquina": 25.0,
            "minutos_taller": 30.0,
            "minutos_recurso_combinados": 30.0,
            "fecha_entrega": "2026-12-10",
            "cliente": "Cliente Uno",
            "telefono": "",
            "correo": "",
            "design_items": [dict(base_item)],
            "disenos": [dict(base_item)],
        }
        q1_id = quote_repository.save_quote(
            "COT-20261201-0001",
            "Cliente Uno",
            "",
            "",
            "Borrador",
            date(2026, 12, 10),
            dict(base_snapshot),
        )
        q2_id = quote_repository.save_quote(
            "COT-20261205-0001",
            "Cliente Dos",
            "",
            "",
            "Enviada",
            date(2026, 12, 12),
            dict(base_snapshot),
        )
        # Ajustar fecha_cotizacion distinta para simular varios días
        with quote_repository.closing(
            quote_repository.sqlite3.connect(quote_repository.DB_PATH)
        ) as conn, conn:
            conn.execute(
                "UPDATE cotizaciones SET fecha_cotizacion = ? WHERE id = ?",
                ("2026-12-01T10:00:00", q1_id),
            )
            conn.execute(
                "UPDATE cotizaciones SET fecha_cotizacion = ? WHERE id = ?",
                ("2026-12-05T10:00:00", q2_id),
            )

        app = AppTest.from_file(APP_SCRIPT)
        app.run(timeout=15)
        app.sidebar.radio(key="app_page").set_value(
            "Historial de cotizaciones"
        ).run(timeout=15)
        self.assertFalse(app.exception)

        # Seleccionar y eliminar la cotización más reciente (reduce max_date)
        app.selectbox(key="history_quote_id").set_value(q2_id).run(timeout=15)
        app.checkbox(key=f"confirm_delete_quote_{q2_id}").check().run(timeout=15)
        app.button(key=f"delete_quote_btn_{q2_id}").click().run(timeout=15)
        self.assertFalse(app.exception)
        self.assertEqual(len(quote_repository.list_quotes()), 1)

        # Eliminar la última cotización restante deja el historial vacío sin excepción
        app.checkbox(key=f"confirm_delete_quote_{q1_id}").check().run(timeout=15)
        app.button(key=f"delete_quote_btn_{q1_id}").click().run(timeout=15)
        self.assertFalse(app.exception)
        self.assertEqual(quote_repository.list_quotes(), [])

    def test_quick_quote_saves_pending_and_completes_real_cost_preserving_client_price(self):
        app = AppTest.from_file(APP_SCRIPT)
        app.run(timeout=15)
        self.assertFalse(app.exception)

        # Por defecto inicia en modalidad Cotización Rápida ('rapida')
        self.assertEqual(app.session_state["quote_mode_selector"], "rapida")
        design_id = app.session_state["quote_design_items"][0]["id"]
        prefix = f"design_{design_id}_"

        app.button(key=prefix + "use_general_subcategory").click().run(timeout=15)
        app.text_input(key="quote_cliente_nombres").set_value("Carlos")
        app.text_input(key="quote_cliente_apellidos").set_value("Méndez")
        app.text_input(key=prefix + "name").set_value("Escudo Rápido")
        app.number_input(key=prefix + "width_mm").set_value(90.0)
        app.number_input(key=prefix + "height_mm").set_value(90.0)
        app.number_input(key=prefix + "quantity").set_value(10)

        # Si el tiempo de corrida es 0:00:00, el botón Guardar debe estar deshabilitado
        app.number_input(key=prefix + "wilcom_minutes").set_value(0).run(timeout=15)
        self.assertTrue(app.button(key="save_quote").disabled)

        # Capturar tiempo válido (10 min) y guardar Cotización Rápida
        app.number_input(key=prefix + "wilcom_minutes").set_value(10).run(timeout=15)
        self.assertFalse(app.button(key="save_quote").disabled)
        app.button(key="save_quote").click().run(timeout=15)
        self.assertFalse(app.exception)

        listed = quote_repository.list_quotes()
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0]["modalidad_cotizacion"], "rapida")
        self.assertEqual(listed[0]["estado_costo_real"], "pendiente")
        original_client_total = listed[0]["precio_total"]
        original_client_unit = listed[0]["precio_unitario"]
        folio = listed[0]["folio"]

        # Ahora activar "Completar datos de costo real" y capturar insumos reales
        app.checkbox(key="quote_complete_real_cost_toggle").check().run(timeout=15)
        self.assertFalse(app.exception)
        app.number_input(key=prefix + "setup_minutes").set_value(15.0)
        app.number_input(key=prefix + "top_thread_m").set_value(28.5)
        app.number_input(key=prefix + "bobbin_thread_m").set_value(9.5)
        app.checkbox(key=f"confirm_update_quote_{folio}").check().run(timeout=15)
        app.button(key="save_quote").click().run(timeout=15)
        self.assertFalse(app.exception)

        updated_list = quote_repository.list_quotes()
        self.assertEqual(len(updated_list), 1)
        self.assertEqual(updated_list[0]["modalidad_cotizacion"], "rapida")
        self.assertEqual(updated_list[0]["estado_costo_real"], "completo")
        # Variación de $0.00 en el precio ofrecido al cliente (SC-004)
        self.assertAlmostEqual(
            updated_list[0]["precio_total"], original_client_total, places=6
        )
        self.assertAlmostEqual(
            updated_list[0]["precio_unitario"], original_client_unit, places=6
        )

        # Iniciar una nueva cotización en modalidad Cotización Detallada
        app.button(key="start_new_quote").click().run(timeout=15)
        app.radio(key="quote_mode_selector").set_value("detallada").run(timeout=15)
        self.assertFalse(app.exception)
        d2_id = app.session_state["quote_design_items"][0]["id"]
        p2 = f"design_{d2_id}_"
        app.selectbox(key=p2 + "subcategory_id").set_value(
            design_repository.list_subcategories()[0]["id"]
        )
        app.text_input(key="quote_cliente_nombres").set_value("Ana")
        app.text_input(key=p2 + "name").set_value("Bordado Detallado")
        app.number_input(key=p2 + "width_mm").set_value(100.0)
        app.number_input(key=p2 + "height_mm").set_value(80.0).run(timeout=15)
        app.button(key="save_quote").click().run(timeout=15)
        self.assertFalse(app.exception)

        all_quotes = quote_repository.list_quotes()
        self.assertEqual(len(all_quotes), 2)
        detailed_saved = next(
            q for q in all_quotes if q["modalidad_cotizacion"] == "detallada"
        )
        self.assertEqual(detailed_saved["estado_costo_real"], "completo")


if __name__ == "__main__":
    unittest.main()

import unittest

from exports.pdf_export import build_quote_pdfs, build_simple_pdf


class PdfExportTests(unittest.TestCase):
    def test_client_pdf_lists_per_design_and_category_direct_charges(self):
        quote = {
            "folio": "Q-1", "cliente": "Cliente", "telefono": "", "correo": "",
            "direccion": "", "fecha_entrega": "2026-12-10", "cantidad": 1,
            "subtotal_antes_descuento": 30.0, "descuento_importe": 0.0,
            "subtotal_sin_iva": 65.0, "aplica_iva": False, "iva_pct": 16,
            "iva_importe": 0.0, "precio_unitario": 65.0, "precio_total": 65.0,
            "corridas": 1, "minutos_maquina": 1.0,
            "minutos_manuales_fuera_ciclo": 0.0, "minutos_taller": 1.0,
            "minutos_recurso_combinados": 1.0,
            "cargos_directos_categoria": [
                {"concepto": "Envío", "importe": 20.0}
            ],
            "disenos": [{
                "codigo": "1000-0001-0001", "nombre": "Logo", "ancho_cm": 2,
                "alto_cm": 3, "cantidad": 1, "gross_price_unit": 30,
                "gross_price_total": 30, "price_unit": 30, "price_total": 30,
                "digitalizacion_importe": 15,
            }],
        }
        client_pdf, _ = build_quote_pdfs(quote)
        self.assertIn("Digitalización / Ponchado".encode("cp1252"), client_pdf)
        self.assertIn(b"$15.00", client_pdf)
        self.assertIn("Envío: $20.00".encode("cp1252"), client_pdf)
        self.assertIn(b"TOTAL DE LA COTIZACION: $65.00", client_pdf)

    def test_long_design_lists_are_paginated(self):
        pdf = build_simple_pdf(
            [f"Renglon {index}" for index in range(81)],
            (b"image-bytes", 100, 100),
        )
        self.assertEqual(pdf.count(b"/Type /Page "), 3)
        self.assertIn(b"/Count 3", pdf)

    def test_client_pdf_includes_discount_breakdown_when_enabled(self):
        quote = {
            "folio": "COT-20261201-0001",
            "cliente": "Eulalia Gonzalez",
            "telefono": "3511234567",
            "correo": "",
            "direccion": "",
            "fecha_entrega": "2026-12-05",
            "escenario_objetivo": "deseado",
            "cantidad": 2,
            "aplica_margen_adicional": True,
            "margen_pct": 10.0,
            "aplica_descuento": True,
            "descuento_pct": 15.0,
            "descuento_maximo_pct": 20.0,
            "descuento_maximo_importe": 44.0,
            "subtotal_antes_descuento": 220.0,
            "descuento_importe": 33.0,
            "subtotal_sin_iva": 187.0,
            "aplica_iva": False,
            "iva_pct": 16.0,
            "iva_importe": 0.0,
            "precio_unitario": 93.5,
            "precio_total": 187.0,
            "materiales": 1.4,
            "otros_directos": 0.0,
            "costo_equilibrio_total": 20.0,
            "precio_minimo_sin_iva": 150.0,
            "precio_deseado_sin_iva": 187.0,
            "corridas": 1,
            "minutos_maquina": 11.92,
            "minutos_manuales_fuera_ciclo": 15.0,
            "minutos_taller": 26.92,
            "minutos_recurso_combinados": 26.92,
            "disenos": [
                {
                    "codigo": "2000-0001-0001",
                    "nombre": "XV Leslie",
                    "ancho_cm": 13.09,
                    "alto_cm": 13.68,
                    "cantidad": 2,
                    "gross_price_unit": 110.0,
                    "gross_price_total": 220.0,
                    "max_discount_pct": 20,
                    "price_unit": 93.5,
                    "price_total": 187.0,
                    "breakeven_unit": 10.0,
                    "min_price_unit": 75.0,
                    "desired_price_unit": 93.5,
                }
            ],
        }
        client_pdf, internal_pdf = build_quote_pdfs(quote)
        self.assertIn(b"Subtotal: $220.00", client_pdf)
        self.assertIn(b"Descuento \\(15%\\): -$33.00", client_pdf)
        self.assertIn(b"TOTAL DE LA COTIZACION: $187.00", client_pdf)
        self.assertIn(b"+10%", internal_pdf)
        self.assertIn(b"-15%", internal_pdf)
        self.assertIn(b"Descuento maximo \\(meta minima\\): 20%", internal_pdf)
        self.assertNotIn(b"Referencia Escenario Minimo", internal_pdf)
        self.assertNotIn(b"Referencia Escenario Deseado", internal_pdf)

    def test_pdf_preserves_saved_quote_date_wraps_long_lines_and_handles_no_logo(self):
        quote = {
            "folio": "COT-20261115-0007",
            "fecha": "2026-11-15T14:35:00",
            "cliente": "María José González",
            "telefono": "3510001111",
            "correo": "maria@example.com",
            "direccion": (
                "Av. Madero Sur 1234, Colonia Centro, Zamora de Hidalgo, "
                "Michoacán, referencia frente a la plaza principal"
            ),
            "fecha_entrega": "2026-11-20",
            "escenario_objetivo": "deseado",
            "cantidad": 5,
            "aplica_margen_adicional": False,
            "margen_pct": 0.0,
            "aplica_descuento": False,
            "descuento_pct": 0.0,
            "descuento_maximo_pct": 18.0,
            "descuento_maximo_importe": 45.0,
            "subtotal_antes_descuento": 250.0,
            "descuento_importe": 0.0,
            "subtotal_sin_iva": 250.0,
            "aplica_iva": True,
            "iva_pct": 16.0,
            "iva_importe": 40.0,
            "precio_unitario": 58.0,
            "precio_total": 290.0,
            "materiales": 5.0,
            "otros_directos": 0.0,
            "costo_equilibrio_total": 40.0,
            "corridas": 3,
            "minutos_maquina": 30.0,
            "minutos_manuales_fuera_ciclo": 10.0,
            "minutos_taller": 40.0,
            "minutos_recurso_combinados": 40.0,
            "avisos_validacion": [
                "Este es un aviso muy extenso que supera noventa y dos caracteres "
                "para comprobar que el generador envuelve el texto sin recortarlo."
            ],
            "disenos": [
                {
                    "codigo": "0000-0001-0001",
                    "nombre": "Escudo escolar",
                    "ancho_cm": 8.0,
                    "alto_cm": 9.0,
                    "cantidad": 5,
                    "gross_price_unit": 50.0,
                    "gross_price_total": 250.0,
                    "max_discount_pct": 18,
                    "price_unit": 50.0,
                    "price_total": 250.0,
                    "breakeven_unit": 8.0,
                }
            ],
        }
        client_pdf, internal_pdf = build_quote_pdfs(quote)
        self.assertTrue(client_pdf.startswith(b"%PDF-1.4"))
        self.assertIn(b"Fecha: 2026-11-15", client_pdf)
        self.assertIn(b"Fecha de cotizacion: 2026-11-15 14:35", internal_pdf)
        self.assertIn(b"IVA \\(16.00%\\): $40.00", client_pdf)
        self.assertIn(b"TOTAL DE LA COTIZACION: $290.00", client_pdf)

        no_logo_pdf = build_simple_pdf(["Cotizacion sin logotipo"], None)
        self.assertTrue(no_logo_pdf.startswith(b"%PDF-1.4"))
        self.assertNotIn(b"/Im1", no_logo_pdf)

    def test_quick_quote_client_pdf_hides_all_internal_costs_and_internal_pdf_shows_status(self):
        quick_pending_quote = {
            "folio": "COT-20261207-0001",
            "modalidad_cotizacion": "rapida",
            "estado_costo_real": "pendiente",
            "precio_comercial_bloqueado": False,
            "fecha": "2026-12-07T10:00:00",
            "cliente": "Cliente Rapido",
            "telefono": "",
            "correo": "",
            "direccion": "",
            "fecha_entrega": "2026-12-10",
            "escenario_objetivo": "deseado",
            "cantidad": 10,
            "aplica_margen_adicional": False,
            "margen_pct": 0.0,
            "aplica_descuento": False,
            "descuento_pct": 0.0,
            "descuento_maximo_pct": 18.0,
            "descuento_maximo_importe": 80.0,
            "subtotal_antes_descuento": 440.0,
            "descuento_importe": 0.0,
            "subtotal_sin_iva": 440.0,
            "aplica_iva": False,
            "iva_pct": 16.0,
            "iva_importe": 0.0,
            "precio_unitario": 44.0,
            "precio_total": 440.0,
            "materiales": 0.0,
            "otros_directos": 0.0,
            "costo_equilibrio_total": None,
            "corridas": 10,
            "minutos_maquina": 100.0,
            "minutos_manuales_fuera_ciclo": 0.0,
            "minutos_taller": 100.0,
            "minutos_recurso_combinados": 100.0,
            "disenos": [
                {
                    "codigo": "0000-0001-0001",
                    "nombre": "Logo Rapido",
                    "ancho_cm": 9.0,
                    "alto_cm": 6.0,
                    "cantidad": 10,
                    "bordado_minutos_efectivos": 10.0,
                    "tramo_tiempo_aplicado": "2-11",
                    "tarifa_minuto_aplicada": 4.4,
                    "gross_price_unit": 44.0,
                    "gross_price_total": 440.0,
                    "max_discount_pct": 18,
                    "price_unit": 44.0,
                    "price_total": 440.0,
                    "breakeven_unit": None,
                }
            ],
        }
        client_pdf, internal_pdf = build_quote_pdfs(quick_pending_quote)
        # Privacidad absoluta para el cliente (SC-003)
        for forbidden in (
            b"Costo real",
            b"Pendiente",
            b"equilibrio",
            b"Materiales directos",
            b"/min",
            b"Minutos maquina",
        ):
            self.assertNotIn(forbidden, client_pdf)
        self.assertIn(b"TOTAL DE LA COTIZACION: $440.00", client_pdf)
        # Control interno claro
        self.assertIn(b"Cotizacion Rapida \\(por tiempo\\)", internal_pdf)
        self.assertIn(b"Costo real: Pendiente", internal_pdf)

        # Ahora con costo real completado y precio respetado
        completed_locked_quote = dict(quick_pending_quote)
        completed_locked_quote.update({
            "estado_costo_real": "completo",
            "precio_comercial_bloqueado": True,
            "costo_equilibrio_total": 45.0,
            "materiales": 6.5,
            "utilidad_real_total": 395.0,
        })
        client_pdf_2, internal_pdf_2 = build_quote_pdfs(completed_locked_quote)
        self.assertIn(b"TOTAL DE LA COTIZACION: $440.00", client_pdf_2)
        self.assertNotIn(b"Costo real", client_pdf_2)
        self.assertIn(b"COMPARATIVA DE COSTO REAL VS PRECIO RESPETADO", internal_pdf_2)
        self.assertIn(b"Utilidad libre real frente al precio respetado: $395.00", internal_pdf_2)


if __name__ == "__main__":
    unittest.main()

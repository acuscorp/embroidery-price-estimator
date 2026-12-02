import unittest

from exports.pdf_export import build_quote_pdfs, build_simple_pdf


class PdfExportTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()

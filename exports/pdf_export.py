from datetime import datetime
from io import BytesIO
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None


LOGO_PATH = Path(__file__).with_name(
    "Logo bordado de Chilchota con torre y flores.png"
)


def load_logo_image():
    if Image is None:
        raise RuntimeError("Pillow (PIL) es requerido para procesar el logotipo en PDF.")
    if not LOGO_PATH.is_file():
        raise FileNotFoundError(f"No se encontró el logo para los PDF: {LOGO_PATH}")

    with Image.open(LOGO_PATH) as source:
        image = source.convert("RGB")
        image.thumbnail((480, 320), Image.Resampling.LANCZOS)
        output = BytesIO()
        image.save(output, format="JPEG", quality=82, optimize=True)
    return output.getvalue(), image.width, image.height


def build_simple_pdf(lines, logo_image):
    def pdf_escape(value):
        value = str(value).encode("latin-1", "replace").decode("latin-1")
        return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    image_data, image_width, image_height = logo_image
    display_width = 96
    display_height = display_width * image_height / image_width
    display_x = (612 - display_width) / 2
    display_y = 756
    pages = [lines[index:index + 40] for index in range(0, len(lines), 40)]
    if not pages:
        pages = [[]]
    page_ids = [5 + 2 * index for index in range(len(pages))]
    content_ids = [page_id + 1 for page_id in page_ids]
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        (
            f"<< /Type /Pages /Kids [{' '.join(f'{page_id} 0 R' for page_id in page_ids)}] "
            f"/Count {len(pages)} >>"
        ).encode(),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        (
            f"<< /Type /XObject /Subtype /Image /Width {image_width} "
            f"/Height {image_height} /ColorSpace /DeviceRGB /BitsPerComponent 8 "
            f"/Filter /DCTDecode /Length {len(image_data)} >>\nstream\n"
        ).encode() + image_data + b"\nendstream",
    ]
    for page_id, content_id, page_lines in zip(page_ids, content_ids, pages):
        commands = [
            f"q {display_width:.2f} 0 0 {display_height:.2f} "
            f"{display_x:.2f} {display_y:.2f} cm /Im1 Do Q",
            "BT",
            "/F1 10 Tf",
            "50 700 Td",
            "14 TL",
        ]
        for index, line in enumerate(page_lines):
            if index:
                commands.append("T*")
            commands.append(f"({pdf_escape(line)}) Tj")
        commands.append("ET")
        stream = "\n".join(commands).encode("latin-1", "replace")
        objects.extend([
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] "
                f"/Resources << /Font << /F1 3 0 R >> "
                f"/XObject << /Im1 4 0 R >> >> /Contents {content_id} 0 R >>"
            ).encode(),
            b"<< /Length " + str(len(stream)).encode()
            + b" >>\nstream\n" + stream + b"\nendstream",
        ])
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode())
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objects)+1}\n".encode())
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(
        f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\n"
        f"startxref\n{xref}\n%%EOF".encode()
    )
    return bytes(pdf)


def build_quote_pdfs(quote, margin_tiers=None):
    logo_image = load_logo_image()
    apply_vat = bool(quote.get("aplica_iva", False))
    vat_pct = float(quote.get("iva_pct", 16.0))
    vat_factor = 1.0 + (vat_pct / 100.0) if apply_vat else 1.0

    apply_margin = bool(quote.get("aplica_margen_adicional", False))
    margin_pct_int = int(round(float(quote.get("margen_pct", 0) or 0)))
    apply_discount = bool(quote.get("aplica_descuento", False))
    discount_pct_int = int(round(float(quote.get("descuento_pct", 0) or 0)))
    has_discount = apply_discount and discount_pct_int > 0

    footer_note = str(
        quote.get("leyenda_pie_pdf") or "Precios expresados en pesos mexicanos."
    ).strip()
    tax_legend = (
        f"Incluye IVA ({vat_pct:.2f}%)." if apply_vat else "No incluye IVA."
    )

    design_lines_internal = []
    design_lines_client = []
    for item in quote.get("disenos", []):
        description = (
            f"{item['codigo']} - {item['nombre'] or 'Diseno sin nombre'}"
        )
        dimensions = (
            f"Medidas: {item['ancho_cm']:g} x {item['alto_cm']:g} cm"
        )
        # Cuando hay descuento desglosado, la línea muestra el importe antes de descuento
        # y el resumen final desglosa el descuento otorgado.
        gross_unit = float(item.get("gross_price_unit", item["price_unit"]))
        gross_sub = float(item.get("gross_price_total", item["price_total"]))
        net_sub = float(item["price_total"]) * vat_factor

        line_unit_shown = gross_unit if has_discount else float(item["price_unit"]) * (vat_factor if not apply_vat else 1.0)
        line_sub_shown = gross_sub if has_discount else float(item["price_total"]) * (vat_factor if not apply_vat else 1.0)
        design_lines_client.extend([
            f"{description} | {item['cantidad']} piezas | {dimensions}",
            f"  Precio por pieza: ${line_unit_shown:,.2f} | Subtotal: ${line_sub_shown:,.2f}",
        ])

        eq_unit = item.get("breakeven_unit", item.get("cost_unit", 0.0))
        min_unit = item.get("min_price_unit", item["price_unit"]) * vat_factor
        des_unit = item.get("desired_price_unit", item["price_unit"]) * vat_factor
        design_lines_internal.extend([
            f"{description} | {item['cantidad']} pzas | {dimensions}",
            f"  Tu costo/pza: ${eq_unit:,.2f} | Min/pza: ${min_unit:,.2f} | "
            f"Deseado/pza: ${des_unit:,.2f} | Neto linea: ${net_sub:,.2f}",
        ])

    contact_parts = [
        p
        for p in (
            f"Tel: {quote['telefono']}" if quote.get("telefono") else "",
            f"Correo: {quote['correo']}" if quote.get("correo") else "",
        )
        if p
    ]
    contact_line = [" | ".join(contact_parts)] if contact_parts else []
    address_line = (
        [f"Direccion de entrega: {quote['direccion']}"]
        if quote.get("direccion")
        else []
    )

    gross_before_discount = float(
        quote.get(
            "subtotal_antes_descuento",
            quote.get("subtotal_sin_iva", quote["precio_total"]),
        )
    )
    discount_amount = float(quote.get("descuento_importe", 0.0))
    subtotal_sin_iva = float(
        quote.get("subtotal_sin_iva", quote["precio_total"])
    )
    iva_importe = float(quote.get("iva_importe", 0.0))
    eq_total = float(
        quote.get("costo_equilibrio_total", quote.get("costo_total", 0.0))
    )
    min_ref = float(quote.get("precio_minimo_sin_iva", subtotal_sin_iva)) * vat_factor
    des_ref = float(quote.get("precio_deseado_sin_iva", subtotal_sin_iva)) * vat_factor

    margin_label = f"+{margin_pct_int}%" if apply_margin and margin_pct_int > 0 else "Desactivado (0%)"
    discount_label = f"-{discount_pct_int}%" if has_discount else "Desactivado (0%)"

    internal_lines = [
        "COTIZACION INTERNA - BORDADOS",
        f"Folio: {quote['folio'] or 'Sin folio'}",
        f"Cliente: {quote['cliente'] or 'Sin especificar'}",
        *contact_line,
        *address_line,
        f"Fecha de cotizacion: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Fecha estimada de entrega: {quote['fecha_entrega']}",
        f"Escenario elegido: {quote.get('escenario_objetivo', 'deseado')}",
        f"Cantidad: {int(quote['cantidad'])} piezas",
        f"Margen adicional general: {margin_label} | Descuento general: {discount_label}",
        "",
        "DISENOS COTIZADOS",
        *design_lines_internal,
        "",
        "COSTOS Y ESCENARIOS",
        f"Tu costo real de equilibrio (meta $0): ${eq_total:,.2f}",
        f"Materiales directos: ${quote['materiales']:,.2f}",
        f"Otros costos directos: ${quote['otros_directos']:,.2f}",
        f"Referencia Escenario Minimo: ${min_ref:,.2f}",
        f"Referencia Escenario Deseado: ${des_ref:,.2f}",
        "",
        "RESULTADO DE VENTA",
        *(
            [
                f"Subtotal antes de descuento: ${gross_before_discount:,.2f}",
                f"Descuento ({discount_pct_int}%): -${discount_amount:,.2f}",
            ]
            if has_discount
            else []
        ),
        f"SUBTOTAL NETO SIN IVA: ${subtotal_sin_iva:,.2f}",
        *(
            [f"IVA ({vat_pct:.2f}%): ${iva_importe:,.2f}"]
            if apply_vat
            else []
        ),
        f"PRECIO PROMEDIO POR PIEZA: ${quote['precio_unitario']:,.2f}",
        f"TOTAL COTIZADO: ${quote['precio_total']:,.2f}",
        "",
        f"Corridas: {quote['corridas']} | Minutos maquina: {quote['minutos_maquina']:.2f}",
        f"Minutos manuales fuera de ciclo: "
        f"{quote.get('minutos_manuales_fuera_ciclo', 0.0):.2f} | "
        f"Minutos taller: {quote.get('minutos_taller', quote['minutos_recurso_combinados']):.2f}",
    ]
    for warn in quote.get("avisos_validacion", []):
        internal_lines.append(f"AVISO: {warn}")
    for note in quote.get("notas_supuestos", []):
        internal_lines.append(f"NOTA: {note}")
    internal_lines.extend([
        "",
        f"Documento de control interno. {footer_note} {tax_legend}",
    ])

    client_totals_lines = []
    if has_discount:
        client_totals_lines.extend([
            f"Subtotal: ${gross_before_discount:,.2f}",
            f"Descuento ({discount_pct_int}%): -${discount_amount:,.2f}",
        ])
        if apply_vat:
            client_totals_lines.extend([
                f"Subtotal con descuento: ${subtotal_sin_iva:,.2f}",
                f"IVA ({vat_pct:.2f}%): ${iva_importe:,.2f}",
            ])
    elif apply_vat:
        client_totals_lines.extend([
            f"Subtotal: ${subtotal_sin_iva:,.2f}",
            f"IVA ({vat_pct:.2f}%): ${iva_importe:,.2f}",
        ])

    client_lines = [
        "COTIZACION - BORDADOS",
        f"Folio: {quote['folio'] or 'Sin folio'}",
        f"Cliente: {quote['cliente'] or 'Sin especificar'}",
        *contact_line,
        *address_line,
        f"Fecha: {datetime.now().strftime('%Y-%m-%d')}",
        f"Fecha estimada de entrega: {quote['fecha_entrega']}",
        "",
        "DISENOS COTIZADOS",
        *design_lines_client,
        "",
        f"Cantidad total: {int(quote['cantidad'])} piezas",
        *client_totals_lines,
        f"Precio promedio por pieza: ${quote['precio_unitario']:,.2f}",
        f"TOTAL DE LA COTIZACION: ${quote['precio_total']:,.2f}",
        "",
        f"{footer_note} {tax_legend}",
    ]
    return (
        build_simple_pdf(client_lines, logo_image),
        build_simple_pdf(internal_lines, logo_image),
    )

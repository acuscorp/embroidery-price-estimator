from datetime import datetime
from io import BytesIO
from pathlib import Path
import textwrap

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None


LOGO_PATH = Path(__file__).with_name(
    "Logo bordado de Chilchota con torre y flores.png"
)

_BOLD_PREFIXES = (
    "COTIZACION - BORDADOS",
    "COTIZACION INTERNA - BORDADOS",
    "DISENOS COTIZADOS",
    "COSTOS Y LIMITE DE DESCUENTO",
    "COMPARATIVA DE COSTO REAL VS PRECIO RESPETADO",
    "RESULTADO DE VENTA",
    "SUBTOTAL NETO SIN IVA:",
    "TOTAL DE LA COTIZACION:",
    "TOTAL COTIZADO:",
)


def load_logo_image():
    if Image is None or not LOGO_PATH.is_file():
        return None

    with Image.open(LOGO_PATH) as source:
        image = source.convert("RGB")
        image.thumbnail((480, 320), Image.Resampling.LANCZOS)
        output = BytesIO()
        image.save(output, format="JPEG", quality=82, optimize=True)
    return output.getvalue(), image.width, image.height


def _wrap_pdf_lines(lines, max_width=92):
    wrapped = []
    for raw_line in lines:
        text = "" if raw_line is None else str(raw_line)
        if not text or len(text) <= max_width:
            wrapped.append(text)
            continue
        chunks = textwrap.wrap(
            text,
            width=max_width,
            subsequent_indent="  ",
            break_long_words=False,
            break_on_hyphens=False,
        )
        wrapped.extend(chunks or [text])
    return wrapped


def _resolve_quote_timestamps(quote):
    raw = str(quote.get("fecha") or quote.get("fecha_cotizacion") or "").strip()
    if raw:
        normalized = raw.replace("T", " ")
        date_part = normalized[:10]
        datetime_part = normalized[:16] if len(normalized) >= 16 else date_part
        return date_part, datetime_part
    now = datetime.now()
    return now.strftime("%Y-%m-%d"), now.strftime("%Y-%m-%d %H:%M")


def build_simple_pdf(lines, logo_image=None):
    def pdf_escape(value):
        value = str(value).encode("cp1252", "replace").decode("cp1252")
        return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    wrapped_lines = _wrap_pdf_lines(lines)
    pages = [
        wrapped_lines[index:index + 40]
        for index in range(0, len(wrapped_lines), 40)
    ]
    if not pages:
        pages = [[]]

    has_logo = (
        isinstance(logo_image, tuple)
        and len(logo_image) == 3
        and bool(logo_image[0])
    )
    first_page_obj_id = 6 if has_logo else 5
    page_ids = [first_page_obj_id + 2 * index for index in range(len(pages))]
    content_ids = [page_id + 1 for page_id in page_ids]

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        (
            f"<< /Type /Pages /Kids [{' '.join(f'{page_id} 0 R' for page_id in page_ids)}] "
            f"/Count {len(pages)} >>"
        ).encode(),
        (
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
            b"/Encoding /WinAnsiEncoding >>"
        ),
        (
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
            b"/Encoding /WinAnsiEncoding >>"
        ),
    ]

    display_width = 0.0
    display_height = 0.0
    display_x = 0.0
    display_y = 0.0
    if has_logo:
        image_data, image_width, image_height = logo_image
        display_width = 96.0
        display_height = display_width * image_height / max(1, image_width)
        if display_height > 80.0:
            scale = 80.0 / display_height
            display_height = 80.0
            display_width *= scale
        display_x = (612.0 - display_width) / 2.0
        display_y = min(756.0, 818.0 - display_height)
        objects.append(
            (
                f"<< /Type /XObject /Subtype /Image /Width {image_width} "
                f"/Height {image_height} /ColorSpace /DeviceRGB /BitsPerComponent 8 "
                f"/Filter /DCTDecode /Length {len(image_data)} >>\nstream\n"
            ).encode()
            + image_data
            + b"\nendstream"
        )

    xobject_res = " /XObject << /Im1 5 0 R >>" if has_logo else ""
    text_start_y = 700 if has_logo else 770

    for page_id, content_id, page_lines in zip(page_ids, content_ids, pages):
        commands = []
        if has_logo:
            commands.append(
                f"q {display_width:.2f} 0 0 {display_height:.2f} "
                f"{display_x:.2f} {display_y:.2f} cm /Im1 Do Q"
            )
        commands.extend([
            "BT",
            "/F1 10 Tf",
            f"50 {text_start_y} Td",
            "14 TL",
        ])
        current_font = "F1"
        for index, line in enumerate(page_lines):
            if index:
                commands.append("T*")
            target_font = (
                "F2"
                if any(str(line).startswith(prefix) for prefix in _BOLD_PREFIXES)
                else "F1"
            )
            if target_font != current_font:
                commands.append(f"/{target_font} 10 Tf")
                current_font = target_font
            commands.append(f"({pdf_escape(line)}) Tj")
        commands.append("ET")
        stream = "\n".join(commands).encode("cp1252", "replace")
        objects.extend([
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >>{xobject_res} >> "
                f"/Contents {content_id} 0 R >>"
            ).encode(),
            b"<< /Length "
            + str(len(stream)).encode()
            + b" >>\nstream\n"
            + stream
            + b"\nendstream",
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
    quote_date_str, quote_datetime_str = _resolve_quote_timestamps(quote)
    quote_mode = (
        str(quote.get("modalidad_cotizacion") or "detallada").strip().casefold()
    )
    is_quick_mode = quote_mode == "rapida"
    default_cost_status = "pendiente" if is_quick_mode else "completo"
    real_cost_status = (
        str(quote.get("estado_costo_real") or default_cost_status)
        .strip()
        .casefold()
    )
    is_cost_pending = real_cost_status == "pendiente"
    is_price_locked = bool(quote.get("precio_comercial_bloqueado", False))
    mode_label = (
        "Cotizacion Rapida (por tiempo)"
        if is_quick_mode
        else "Cotizacion Detallada"
    )
    cost_status_label = (
        "Costo real: Pendiente" if is_cost_pending else "Costo real: Completo"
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
        gross_unit = float(item.get("gross_price_unit", item["price_unit"]))
        gross_sub = float(item.get("gross_price_total", item["price_total"]))
        net_sub = float(item["price_total"]) * vat_factor

        line_unit_shown = gross_unit if has_discount else float(item["price_unit"])
        line_sub_shown = gross_sub if has_discount else float(item["price_total"])
        design_lines_client.extend([
            f"{description} | {item['cantidad']} piezas | {dimensions}",
            f"  Precio por pieza: ${line_unit_shown:,.2f} | Subtotal: ${line_sub_shown:,.2f}",
        ])

        max_discount_pct = int(item.get("max_discount_pct", 0))
        if is_cost_pending:
            tier_label = str(item.get("tramo_tiempo_aplicado") or "-")
            tier_rate = float(item.get("tarifa_minuto_aplicada") or 0.0)
            run_min = float(
                item.get(
                    "bordado_minutos_efectivos",
                    item.get("bordado_minutos", 0.0),
                )
                or 0.0
            )
            design_lines_internal.extend([
                f"{description} | {item['cantidad']} pzas | {dimensions}",
                f"  Tiempo corrida: {run_min:.2f} min | Tramo ({tier_label}): "
                f"${tier_rate:,.4f}/min | Precio base/pza: "
                f"${gross_unit * vat_factor:,.2f} | Neto linea: ${net_sub:,.2f}",
            ])
        else:
            eq_raw = item.get("breakeven_unit")
            if eq_raw is None:
                eq_raw = item.get("cost_unit", 0.0)
            eq_unit = float(eq_raw or 0.0)
            design_lines_internal.extend([
                f"{description} | {item['cantidad']} pzas | {dimensions}",
                f"  Tu costo/pza: ${eq_unit:,.2f} | Precio base/pza: "
                f"${gross_unit * vat_factor:,.2f} | Descuento maximo: "
                f"{max_discount_pct}% | Neto linea: ${net_sub:,.2f}",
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
    eq_raw_total = quote.get("costo_equilibrio_total")
    if eq_raw_total is None and not is_cost_pending:
        eq_raw_total = quote.get("costo_total", 0.0)
    eq_total = float(eq_raw_total or 0.0)
    real_profit_raw = quote.get("utilidad_real_total")
    real_profit_total = (
        float(real_profit_raw)
        if real_profit_raw is not None
        else (subtotal_sin_iva - eq_total)
    )
    direct_charge_lines = []
    for item in quote.get("disenos", []):
        amount = float(item.get("digitalizacion_importe", 0.0) or 0.0)
        if amount > 0:
            direct_charge_lines.append(
                f"Digitalización / Ponchado — {item.get('codigo', 'Diseño')}: ${amount:,.2f}"
            )
    for charge in quote.get("cargos_directos_categoria", []):
        amount = float(charge.get("importe", 0.0) or 0.0)
        if amount > 0:
            direct_charge_lines.append(
                f"{charge.get('concepto', 'Cargo directo')}: ${amount:,.2f}"
            )
    max_discount_pct = int(quote.get("descuento_maximo_pct", 0))
    max_discount_amount = float(quote.get("descuento_maximo_importe", 0.0))

    margin_label = (
        f"+{margin_pct_int}%"
        if apply_margin and margin_pct_int > 0
        else "Desactivado (0%)"
    )
    discount_label = (
        f"-{discount_pct_int}%" if has_discount else "Desactivado (0%)"
    )

    if is_cost_pending:
        cost_section_lines = [
            "COSTOS Y LIMITE DE DESCUENTO",
            "Costo real de produccion: Pendiente de capturar insumos y tiempos reales de taller.",
            f"Otros costos directos capturados: ${float(quote.get('otros_directos', 0.0)):,.2f}",
            f"Precio base por tiempo: ${gross_before_discount:,.2f}",
            f"Descuento maximo (meta minima): {max_discount_pct}% "
            f"(${max_discount_amount:,.2f} sin IVA)",
        ]
    elif is_price_locked:
        cost_section_lines = [
            "COMPARATIVA DE COSTO REAL VS PRECIO RESPETADO",
            "Condicion comercial: Precio ofrecido al cliente respetado (congelado).",
            f"Tu costo real de equilibrio (meta $0): ${eq_total:,.2f}",
            f"Materiales directos reales: ${float(quote.get('materiales', 0.0)):,.2f}",
            f"Otros costos directos reales: ${float(quote.get('otros_directos', 0.0)):,.2f}",
            f"Subtotal neto respetado al cliente (sin IVA): ${subtotal_sin_iva:,.2f}",
            f"Utilidad libre real frente al precio respetado: ${real_profit_total:,.2f}",
        ]
    else:
        cost_section_lines = [
            "COSTOS Y LIMITE DE DESCUENTO",
            f"Tu costo real de equilibrio (meta $0): ${eq_total:,.2f}",
            f"Materiales directos: ${float(quote.get('materiales', 0.0)):,.2f}",
            f"Otros costos directos: ${float(quote.get('otros_directos', 0.0)):,.2f}",
            f"Precio base: ${gross_before_discount:,.2f}",
            f"Descuento maximo (meta minima): {max_discount_pct}% "
            f"(${max_discount_amount:,.2f} sin IVA)",
        ]

    internal_lines = [
        "COTIZACION INTERNA - BORDADOS",
        f"Folio: {quote['folio'] or 'Sin folio'}",
        f"Modalidad: {mode_label} | {cost_status_label}",
        f"Cliente: {quote['cliente'] or 'Sin especificar'}",
        *contact_line,
        *address_line,
        f"Fecha de cotizacion: {quote_datetime_str}",
        f"Fecha estimada de entrega: {quote['fecha_entrega']}",
        f"Escenario elegido: {quote.get('escenario_objetivo', 'deseado')}",
        f"Cantidad: {int(quote['cantidad'])} piezas",
        f"Margen adicional general: {margin_label} | Descuento general: {discount_label}",
        "",
        "DISENOS COTIZADOS",
        *design_lines_internal,
        *( ["CARGOS DIRECTOS AL CLIENTE", *direct_charge_lines] if direct_charge_lines else [] ),
        "",
        *cost_section_lines,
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
        f"Fecha: {quote_date_str}",
        f"Fecha estimada de entrega: {quote['fecha_entrega']}",
        "",
        "DISENOS COTIZADOS",
        *design_lines_client,
        *( ["CARGOS DIRECTOS", *direct_charge_lines] if direct_charge_lines else [] ),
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

from pathlib import Path
from typing import Dict, List, Optional, TypedDict


DESIGN_CATEGORIES: Dict[str, str] = {
    "0000": "Boda",
    "1000": "Bautizo",
    "2000": "XV",
    "3000": "General",
}

LEGACY_DESIGN_CATEGORIES: Dict[str, str] = {
    "000": "0000",
    "100": "1000",
    "200": "2000",
}


class DesignCatalogRecord(TypedDict):
    id: int
    codigo: str
    categoria_codigo: str
    category_id: str
    subcategory_id: int
    subcategory_name: str
    design_number: int
    nombre: str
    activo: int


class DesignSubcategoryRecord(TypedDict):
    id: int
    nombre: str
    activo: int


class DesignCategoryRecord(TypedDict):
    id: int
    codigo: str
    nombre: str
    activo: int


class TimeRateTierRecord(TypedDict, total=False):
    desde_piezas: int
    hasta_piezas: int
    meta_mensual: float
    modo_tarifa: str
    tarifa_manual_min: float


class DesignImageRecord(TypedDict):
    id: int
    design_id: int
    filename: str
    mime_type: str
    caption: str
    created_at: str
    updated_at: str
    path: Path


class DesignQuoteLine(TypedDict, total=False):
    id: str
    catalog_id: Optional[int]
    codigo: str
    category_id: str
    subcategory_id: Optional[int]
    design_number: Optional[int]
    categoria_codigo: str
    categoria_nombre: str
    nombre: str
    ancho_cm: float
    alto_cm: float
    cantidad: int
    digitalizacion_importe: float
    cabezales_usados: int
    cabezales_simultaneos: bool
    bordado_minutos: float
    wilcom_horas: int
    wilcom_minutos: int
    wilcom_segundos: int
    real_horas: int
    real_minutos: int
    real_segundos: int
    preparacion_minutos: float
    minutos_adicionales: float
    manual_fuera_pieza_min: float
    manual_dentro_ciclo_min: float
    puntadas: int
    colores: int
    paradas: int
    cortes: int
    cambios_color: int
    formato_maquina: str
    archivo_origen: str
    hilo_superior_m: float
    hilo_bobina_m: float
    merma_hilo_pct: float
    pellon_usar_corte: bool
    pellon_modo_corte: str
    pellon_ancho_corte_cm: float
    pellon_alto_corte_cm: float
    pellon_capas: int
    pellon_merma_pct: float
    materiales: List[Dict[str, object]]


class DesignPriceResult(TypedDict, total=False):
    effective_heads: int
    runs: int
    machine_minutes: float
    setup_out_minutes: float
    piece_manual_out_minutes: float
    order_manual_share_minutes: float
    in_cycle_manual_minutes: float
    shop_minutes: float
    operator_minutes: float
    combined_order_minutes: float
    allocation_cost: float
    cost_total: float
    cost_unit: float
    price_total: float
    price_unit: float
    breakeven_total: float
    breakeven_unit: float
    min_base_total: float
    min_price_total: float
    min_price_unit: float
    desired_base_total: float
    desired_price_total: float
    desired_price_unit: float
    tarifa_minuto_aplicada: float
    tramo_tiempo_aplicado: str
    meta_tramo_aplicada: float


class QuotedDesignLine(DesignQuoteLine, DesignPriceResult):
    materiales_total: float
    costo_antes_otros_directos: float
    otros_directos_asignados: float
    margen_pct: float

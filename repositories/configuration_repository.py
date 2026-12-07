import copy
import json
import sqlite3
import unicodedata
from contextlib import closing
from datetime import datetime

from models.designs import DESIGN_CATEGORIES
import repositories.quote_repository as quote_repository


DATA_STATUS_OPTIONS = ["Confirmado", "Estimado", "Pendiente"]
TIME_RATE_MODES = ["calculada", "manual"]
QUOTE_MODES = ["rapida", "detallada"]

TIME_RATE_TIER_COLUMNS = [
    "Desde piezas",
    "Hasta piezas",
    "Meta mensual ($)",
    "Modo tarifa",
    "Tarifa manual ($/min)",
]

MONTHLY_COST_COLUMNS = [
    "Concepto",
    "Activo",
    "Costo mensual ($)",
    "Estado",
    "Nota / Vigencia",
]

MATERIAL_COLUMNS = [
    "Material",
    "Activo",
    "Precio presentación ($)",
    "Contenido presentación",
    "Unidad",
    "Merma (%)",
    "Estado",
    "Detalle presentación",
]

MARGIN_TIER_COLUMNS = [
    "Desde piezas",
    "Hasta piezas",
    "Margen (%)",
]

DIRECT_COST_TEMPLATE_COLUMNS = [
    "Concepto",
    "Importe sugerido ($)",
]


DEFAULT_CONFIGURATION = {
    "monthly_costs": [
        {
            "Concepto": "Renta",
            "Activo": True,
            "Costo mensual ($)": 3000.0,
            "Estado": "Confirmado",
            "Nota / Vigencia": "",
        },
        {
            "Concepto": "Internet",
            "Activo": True,
            "Costo mensual ($)": 390.0,
            "Estado": "Confirmado",
            "Nota / Vigencia": "",
        },
        {
            "Concepto": "Agua",
            "Activo": True,
            "Costo mensual ($)": 200.0,
            "Estado": "Confirmado",
            "Nota / Vigencia": "",
        },
        {
            "Concepto": "Luz",
            "Activo": True,
            "Costo mensual ($)": 500.0,
            "Estado": "Confirmado",
            "Nota / Vigencia": "",
        },
        {
            "Concepto": "Artículos de limpieza",
            "Activo": True,
            "Costo mensual ($)": 100.0,
            "Estado": "Confirmado",
            "Nota / Vigencia": "",
        },
        {
            "Concepto": "Financiamiento de la máquina",
            "Activo": True,
            "Costo mensual ($)": 3500.0,
            "Estado": "Confirmado",
            "Nota / Vigencia": "Mientras se paga",
        },
        {
            "Concepto": "Telcel",
            "Activo": True,
            "Costo mensual ($)": 50.0,
            "Estado": "Confirmado",
            "Nota / Vigencia": "",
        },
        {
            "Concepto": "Aceite, agujas y mantenimiento",
            "Activo": True,
            "Costo mensual ($)": 0.0,
            "Estado": "Pendiente",
            "Nota / Vigencia": "Pendiente de confirmar consumo y servicio",
        },
    ],
    "monthly_goal_min": 40000.0,
    "monthly_goal_desired": 60000.0,
    "active_goal_scenario": "deseado",
    "monthly_goal": 60000.0,
    "idle_pct": 0.0,
    "idle_pct_status": "Confirmado",
    "work_hours": 8.0,
    "work_days": 26,
    "operator_monthly_pay": 0.0,
    "separate_operator_resource": False,
    "default_quote_mode": "rapida",
    "time_rate_tiers": [
        {
            "Desde piezas": 1,
            "Hasta piezas": 1,
            "Meta mensual ($)": 60000.0,
            "Modo tarifa": "manual",
            "Tarifa manual ($/min)": 5.0,
        },
        {
            "Desde piezas": 2,
            "Hasta piezas": 11,
            "Meta mensual ($)": 52000.0,
            "Modo tarifa": "manual",
            "Tarifa manual ($/min)": 4.5,
        },
        {
            "Desde piezas": 12,
            "Hasta piezas": 49,
            "Meta mensual ($)": 47000.0,
            "Modo tarifa": "manual",
            "Tarifa manual ($/min)": 4.0,
        },
        {
            "Desde piezas": 50,
            "Hasta piezas": 1000000000,
            "Meta mensual ($)": 40000.0,
            "Modo tarifa": "manual",
            "Tarifa manual ($/min)": 3.5,
        },
    ],
    "materials": [
        {
            "Material": "Hilo superior",
            "Activo": True,
            "Precio presentación ($)": 45.0,
            "Contenido presentación": 5000.0,
            "Unidad": "m",
            "Merma (%)": 0.0,
            "Estado": "Confirmado",
            "Detalle presentación": "Cono de 5,000 m",
        },
        {
            "Material": "Hilo de bobina",
            "Activo": True,
            "Precio presentación ($)": 220.0,
            "Contenido presentación": 28800.0,
            "Unidad": "m",
            "Merma (%)": 0.0,
            "Estado": "Confirmado",
            "Detalle presentación": "144 bobinas × 200 m (28,800 m)",
        },
        {
            "Material": "Pellón",
            "Activo": True,
            "Precio presentación ($)": 900.0,
            "Contenido presentación": 1400000.0,
            "Unidad": "cm²",
            "Merma (%)": 0.0,
            "Estado": "Confirmado",
            "Detalle presentación": "Rollo 100 m × 1.4 m (1,400,000 cm²)",
        },
    ],
    "material_units": ["m", "cm²", "m²", "pieza", "ml", "g", "unidad"],
    "backing_margin_cm_per_side": 3.5,
    "thread_waste_pct_default": 0.0,
    "heads": 2,
    "machine_heads_note": True,
    "apply_extra_margin_default": False,
    "extra_margin_pct_default": 10,
    "apply_discount_default": False,
    "discount_pct_default": 10,
    "margin_tiers": [
        {"Desde piezas": 1, "Hasta piezas": 29, "Margen (%)": 0.0},
        {"Desde piezas": 30, "Hasta piezas": 99, "Margen (%)": 0.0},
        {"Desde piezas": 100, "Hasta piezas": 499, "Margen (%)": 0.0},
        {"Desde piezas": 500, "Hasta piezas": 999, "Margen (%)": 0.0},
        {"Desde piezas": 1000, "Hasta piezas": 1000000000, "Margen (%)": 0.0},
    ],
    "volume_quantities": [1, 2, 3, 4, 6, 10, 12, 24, 50, 100],
    "direct_cost_templates": [
        {"Concepto": "Empaque especial", "Importe sugerido ($)": 0.0},
        {"Concepto": "Envío", "Importe sugerido ($)": 0.0},
        {"Concepto": "Proceso externo", "Importe sugerido ($)": 0.0},
    ],
    "design_categories": copy.deepcopy(DESIGN_CATEGORIES),
    "vat_rate_pct": 16.0,
    "apply_vat_default": False,
    "personal_tax_note_enabled": True,
    "quote_footer_note": "Precios expresados en pesos mexicanos.",
}


def _normalize_monthly_cost_row(row):
    normalized = {
        "Concepto": str(row.get("Concepto", "")).strip(),
        "Activo": bool(row.get("Activo", True)),
        "Costo mensual ($)": float(row.get("Costo mensual ($)", 0.0) or 0.0),
        "Estado": str(row.get("Estado") or "Confirmado"),
        "Nota / Vigencia": str(row.get("Nota / Vigencia") or ""),
    }
    if normalized["Estado"] not in DATA_STATUS_OPTIONS:
        normalized["Estado"] = "Confirmado"
    return normalized


def _normalize_material_row(row):
    normalized = {
        "Material": str(row.get("Material", "")).strip(),
        "Activo": bool(row.get("Activo", True)),
        "Precio presentación ($)": float(
            row.get("Precio presentación ($)", 0.0) or 0.0
        ),
        "Contenido presentación": float(
            row.get("Contenido presentación", 0.0) or 0.0
        ),
        "Unidad": str(row.get("Unidad") or "unidad"),
        "Merma (%)": float(row.get("Merma (%)", 0.0) or 0.0),
        "Estado": str(row.get("Estado") or "Confirmado"),
        "Detalle presentación": str(row.get("Detalle presentación") or ""),
    }
    if normalized["Estado"] not in DATA_STATUS_OPTIONS:
        normalized["Estado"] = "Confirmado"
    return normalized


def _normalize_time_rate_tier_row(row):
    mode = str(row.get("Modo tarifa") or "calculada").strip().casefold()
    if mode not in TIME_RATE_MODES:
        mode = "calculada"
    desde_raw = row.get("Desde piezas", 1)
    hasta_raw = row.get("Hasta piezas", 1)
    goal_raw = row.get("Meta mensual ($)", 0.0)
    manual_raw = row.get("Tarifa manual ($/min)", 0.0)
    return {
        "Desde piezas": max(1, int(round(float(desde_raw if desde_raw is not None else 1)))),
        "Hasta piezas": max(1, int(round(float(hasta_raw if hasta_raw is not None else 1)))),
        "Meta mensual ($)": max(0.0, float(goal_raw if goal_raw is not None else 0.0)),
        "Modo tarifa": mode,
        "Tarifa manual ($/min)": max(
            0.0, float(manual_raw if manual_raw is not None else 0.0)
        ),
    }


def with_default_configuration(configuration):
    resolved = copy.deepcopy(DEFAULT_CONFIGURATION)
    if not configuration:
        return resolved

    had_explicit_scenario_goals = (
        "monthly_goal_min" in configuration
        or "monthly_goal_desired" in configuration
    )
    resolved.update(copy.deepcopy(configuration))
    resolved.pop("extras", None)

    if isinstance(configuration.get("monthly_costs"), list):
        resolved["monthly_costs"] = [
            _normalize_monthly_cost_row(row)
            for row in configuration["monthly_costs"]
            if isinstance(row, dict)
        ]
    else:
        resolved["monthly_costs"] = copy.deepcopy(
            DEFAULT_CONFIGURATION["monthly_costs"]
        )

    if isinstance(configuration.get("materials"), list):
        resolved["materials"] = [
            _normalize_material_row(row)
            for row in configuration["materials"]
            if isinstance(row, dict)
        ]
    else:
        resolved["materials"] = copy.deepcopy(
            DEFAULT_CONFIGURATION["materials"]
        )

    if not isinstance(configuration.get("margin_tiers"), list):
        resolved["margin_tiers"] = copy.deepcopy(
            DEFAULT_CONFIGURATION["margin_tiers"]
        )

    if isinstance(configuration.get("time_rate_tiers"), list):
        resolved["time_rate_tiers"] = [
            _normalize_time_rate_tier_row(row)
            for row in configuration["time_rate_tiers"]
            if isinstance(row, dict)
        ]
    else:
        resolved["time_rate_tiers"] = copy.deepcopy(
            DEFAULT_CONFIGURATION["time_rate_tiers"]
        )

    if not isinstance(configuration.get("direct_cost_templates"), list):
        resolved["direct_cost_templates"] = copy.deepcopy(
            DEFAULT_CONFIGURATION["direct_cost_templates"]
        )

    if isinstance(configuration.get("volume_quantities"), list):
        cleaned_quantities = sorted({
            int(q)
            for q in configuration["volume_quantities"]
            if isinstance(q, (int, float)) and not isinstance(q, bool) and int(q) >= 1
        })
        resolved["volume_quantities"] = (
            cleaned_quantities
            or copy.deepcopy(DEFAULT_CONFIGURATION["volume_quantities"])
        )
    else:
        resolved["volume_quantities"] = copy.deepcopy(
            DEFAULT_CONFIGURATION["volume_quantities"]
        )

    if isinstance(configuration.get("material_units"), list):
        units = [
            str(u).strip()
            for u in configuration["material_units"]
            if str(u).strip()
        ]
        resolved["material_units"] = (
            list(dict.fromkeys(units))
            or copy.deepcopy(DEFAULT_CONFIGURATION["material_units"])
        )
    else:
        resolved["material_units"] = copy.deepcopy(
            DEFAULT_CONFIGURATION["material_units"]
        )

    merged_categories = copy.deepcopy(DESIGN_CATEGORIES)
    if isinstance(configuration.get("design_categories"), dict):
        for code, label in configuration["design_categories"].items():
            code_str = str(code).strip()
            label_str = str(label).strip()
            if code_str and label_str:
                merged_categories[code_str] = label_str
    resolved["design_categories"] = merged_categories

    if (
        not had_explicit_scenario_goals
        and configuration.get("monthly_goal") is not None
    ):
        legacy_goal = float(configuration["monthly_goal"])
        resolved["monthly_goal_desired"] = legacy_goal
        resolved["monthly_goal"] = legacy_goal

    for name in (
        "monthly_goal_min",
        "monthly_goal_desired",
        "active_goal_scenario",
        "monthly_goal",
        "idle_pct",
        "idle_pct_status",
        "work_hours",
        "work_days",
        "operator_monthly_pay",
        "separate_operator_resource",
        "default_quote_mode",
        "backing_margin_cm_per_side",
        "thread_waste_pct_default",
        "heads",
        "machine_heads_note",
        "apply_extra_margin_default",
        "extra_margin_pct_default",
        "apply_discount_default",
        "discount_pct_default",
        "vat_rate_pct",
        "apply_vat_default",
        "personal_tax_note_enabled",
        "quote_footer_note",
    ):
        if resolved.get(name) is None:
            resolved[name] = copy.deepcopy(DEFAULT_CONFIGURATION[name])

    if resolved.get("default_quote_mode") not in QUOTE_MODES:
        resolved["default_quote_mode"] = DEFAULT_CONFIGURATION[
            "default_quote_mode"
        ]

    resolved["apply_extra_margin_default"] = bool(
        resolved["apply_extra_margin_default"]
    )
    resolved["extra_margin_pct_default"] = max(
        0, int(round(float(resolved["extra_margin_pct_default"] or 0)))
    )
    resolved["apply_discount_default"] = bool(
        resolved["apply_discount_default"]
    )
    resolved["discount_pct_default"] = min(
        99, max(0, int(round(float(resolved["discount_pct_default"] or 0))))
    )

    scenario = resolved["active_goal_scenario"]
    if scenario == "minimo":
        resolved["monthly_goal"] = float(resolved["monthly_goal_min"])
    elif scenario == "deseado":
        resolved["monthly_goal"] = float(resolved["monthly_goal_desired"])
    else:
        resolved["monthly_goal"] = float(resolved["monthly_goal"])

    return resolved


def get_configuration():
    with closing(sqlite3.connect(quote_repository.DB_PATH)) as connection, connection:
        row = connection.execute(
            "SELECT data_json FROM configuracion_app WHERE id = 1"
        ).fetchone()
    return json.loads(row[0]) if row else None


def get_design_categories(include_archived=False):
    with closing(sqlite3.connect(quote_repository.DB_PATH)) as connection, connection:
        table_exists = connection.execute(
            """
            SELECT 1 FROM sqlite_master
            WHERE type = 'table' AND name = 'diseno_categorias'
            """
        ).fetchone()
        if table_exists:
            query = "SELECT codigo, nombre FROM diseno_categorias"
            if not include_archived:
                query += " WHERE activo = 1"
            return dict(connection.execute(query).fetchall())
        configuration_table_exists = connection.execute(
            """
            SELECT 1 FROM sqlite_master
            WHERE type = 'table' AND name = 'configuracion_app'
            """
        ).fetchone()
        if not configuration_table_exists:
            return copy.deepcopy(DESIGN_CATEGORIES)
    stored = get_configuration()
    return with_default_configuration(stored)["design_categories"]


def save_configuration(configuration):
    serialized = json.dumps(
        configuration,
        ensure_ascii=False,
        allow_nan=False,
        default=_json_value,
    )
    now = datetime.now().isoformat(timespec="seconds")
    with closing(sqlite3.connect(quote_repository.DB_PATH)) as connection, connection:
        connection.execute(
            """
            INSERT INTO configuracion_app (id, data_json, updated_at)
            VALUES (1, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                data_json = excluded.data_json,
                updated_at = excluded.updated_at
            """,
            (serialized, now),
        )
        categories = configuration.get("design_categories")
        if isinstance(categories, dict):
            for code, label in categories.items():
                code_str = str(code).strip()
                label_str = str(label).strip()
                normalized = unicodedata.normalize(
                    "NFKD", label_str.casefold()
                )
                normalized = "".join(
                    character
                    for character in normalized
                    if not unicodedata.combining(character)
                )
                if code_str and normalized:
                    connection.execute(
                        """
                        INSERT INTO diseno_categorias
                            (codigo, nombre, nombre_normalizado, activo,
                             created_at, updated_at)
                        VALUES (?, ?, ?, 1, ?, ?)
                        ON CONFLICT(codigo) DO UPDATE SET
                            nombre = excluded.nombre,
                            nombre_normalizado = excluded.nombre_normalizado,
                            updated_at = excluded.updated_at
                        """,
                        (code_str, label_str, normalized, now, now),
                    )
        connection.commit()


def _json_value(value):
    if hasattr(value, "item"):
        return value.item()
    raise TypeError(f"El valor {type(value).__name__} no se puede guardar.")

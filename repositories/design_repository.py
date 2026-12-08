import json
import math
import sqlite3
import unicodedata
from contextlib import closing
from datetime import datetime
from typing import List

from models.designs import (
    DesignCategoryRecord,
    DesignCatalogRecord,
    DesignSubcategoryRecord,
)
from repositories.configuration_repository import get_design_categories
from repositories.quote_repository import DB_PATH


def _normalize_name(name):
    normalized = unicodedata.normalize("NFKD", name.casefold().strip())
    return "".join(
        character for character in normalized
        if not unicodedata.combining(character)
    )


def subcategory_code(subcategory_id):
    return f"{subcategory_id:04d}"


def design_code(category_id, subcategory_id, design_number):
    if str(category_id) not in get_design_categories(include_archived=True):
        raise ValueError("La categoría del diseño no es válida.")
    if subcategory_id < 1 or design_number < 1:
        raise ValueError("Los identificadores deben ser mayores que cero.")
    return (
        f"{category_id}-{subcategory_code(subcategory_id)}-"
        f"{design_number:04d}"
    )


def _category_record(row) -> DesignCategoryRecord:
    return {
        "id": int(row["id"]),
        "codigo": str(row["codigo"]),
        "nombre": str(row["nombre"]),
        "activo": int(row["activo"]),
    }


def list_categories(include_archived=False) -> List[DesignCategoryRecord]:
    query = """
        SELECT id, codigo, nombre, activo
        FROM diseno_categorias
    """
    if not include_archived:
        query += " WHERE activo = 1"
    query += " ORDER BY nombre COLLATE NOCASE"
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.row_factory = sqlite3.Row
        return [
            _category_record(row)
            for row in connection.execute(query).fetchall()
        ]


def create_category(name):
    name = name.strip()
    normalized = _normalize_name(name)
    if not normalized:
        raise ValueError("El nombre de la categoría no puede estar vacío.")
    now = datetime.now().isoformat(timespec="seconds")
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        existing = connection.execute(
            """
            SELECT activo FROM diseno_categorias
            WHERE nombre_normalizado = ?
            """,
            (normalized,),
        ).fetchone()
        if existing:
            if not existing[0]:
                raise ValueError(
                    "Esta categoría está archivada. Reactívala para volver "
                    "a utilizarla."
                )
            raise ValueError("Ya existe una categoría con ese nombre.")

        cursor = connection.execute(
            """
            INSERT INTO diseno_categorias
                (codigo, nombre, nombre_normalizado, activo,
                 created_at, updated_at)
            VALUES ('__pending__', ?, ?, 1, ?, ?)
            """,
            (name, normalized, now, now),
        )
        database_id = cursor.lastrowid
        connection.execute(
            "UPDATE diseno_categorias SET codigo = ? WHERE id = ?",
            (str(database_id), database_id),
        )
        connection.commit()
        return str(database_id)


def update_category(category_id, name):
    name = name.strip()
    normalized = _normalize_name(name)
    if not normalized:
        raise ValueError("El nombre de la categoría no puede estar vacío.")
    now = datetime.now().isoformat(timespec="seconds")
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        existing = connection.execute(
            "SELECT nombre_normalizado FROM diseno_categorias WHERE id = ?",
            (category_id,),
        ).fetchone()
        if not existing:
            raise ValueError("La categoría que intentas actualizar no existe.")
        if existing[0] == "general":
            raise ValueError("La categoría General es permanente y no se puede renombrar.")
        duplicate = connection.execute(
            """
            SELECT 1 FROM diseno_categorias
            WHERE nombre_normalizado = ? AND id != ?
            """,
            (normalized, category_id),
        ).fetchone()
        if duplicate:
            raise ValueError("Ya existe una categoría con ese nombre.")
        connection.execute(
            """
            UPDATE diseno_categorias
            SET nombre = ?, nombre_normalizado = ?, updated_at = ?
            WHERE id = ?
            """,
            (name, normalized, now, category_id),
        )
        connection.commit()


def set_category_active(category_id, active):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        if not active:
            active_count = connection.execute(
                "SELECT COUNT(*) FROM diseno_categorias WHERE activo = 1"
            ).fetchone()[0]
            category = connection.execute(
                "SELECT activo, nombre_normalizado FROM diseno_categorias WHERE id = ?",
                (category_id,),
            ).fetchone()
            if not category:
                raise ValueError("La categoría que intentas cambiar no existe.")
            if category[1] == "general":
                raise ValueError("La categoría General es permanente y no se puede archivar.")
            if category[0] and active_count <= 1:
                raise ValueError("Debe quedar al menos una categoría activa.")
        cursor = connection.execute(
            """
            UPDATE diseno_categorias
            SET activo = ?, updated_at = ?
            WHERE id = ?
            """,
            (int(active), datetime.now().isoformat(timespec="seconds"), category_id),
        )
        if cursor.rowcount == 0:
            raise ValueError("La categoría que intentas cambiar no existe.")
        connection.commit()


def delete_category(category_id):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        category = connection.execute(
            "SELECT activo, nombre_normalizado FROM diseno_categorias WHERE id = ?",
            (category_id,),
        ).fetchone()
        if not category:
            raise ValueError("La categoría que intentas eliminar no existe.")
        if category[1] == "general":
            raise ValueError("La categoría General es permanente y no se puede eliminar.")
        active_count = connection.execute(
            "SELECT COUNT(*) FROM diseno_categorias WHERE activo = 1"
        ).fetchone()[0]
        if category[0] and active_count <= 1:
            raise ValueError("Debe quedar al menos una categoría activa.")
        design_count = connection.execute(
            """
            SELECT COUNT(*) FROM disenos
            WHERE category_id = ? OR categoria_codigo = ?
            """,
            (category_id, category_id),
        ).fetchone()[0]
        if design_count:
            raise ValueError(
                "La categoría tiene diseños relacionados. Archívala para "
                "conservar sus identificadores."
            )
        cursor = connection.execute(
            "DELETE FROM diseno_categorias WHERE id = ?",
            (category_id,),
        )
        if cursor.rowcount == 0:
            raise ValueError("La categoría que intentas eliminar no existe.")
        connection.commit()


def list_subcategories(include_archived=False) -> List[DesignSubcategoryRecord]:
    query = """
        SELECT id, nombre, activo
        FROM diseno_subcategorias
    """
    if not include_archived:
        query += " WHERE activo = 1"
    query += " ORDER BY nombre COLLATE NOCASE"
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(query).fetchall()]


def get_subcategory(subcategory_id):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            """
            SELECT id, nombre, activo
            FROM diseno_subcategorias WHERE id = ?
            """,
            (subcategory_id,),
        ).fetchone()
    return dict(row) if row else None


def create_subcategory(name):
    name = name.strip()
    normalized = _normalize_name(name)
    if not normalized:
        raise ValueError("El nombre de la subcategoría no puede estar vacío.")
    now = datetime.now().isoformat(timespec="seconds")
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        existing = connection.execute(
            """
            SELECT id, nombre, activo
            FROM diseno_subcategorias
            WHERE nombre_normalizado = ?
            """,
            (normalized,),
        ).fetchone()
        if existing:
            if not existing[2]:
                raise ValueError(
                    "Esta subcategoría está archivada. Reactívala para volver "
                    "a utilizarla."
                )
            raise ValueError("Ya existe una subcategoría con ese nombre.")
        cursor = connection.execute(
            """
            INSERT INTO diseno_subcategorias
                (nombre, nombre_normalizado, activo, created_at, updated_at)
            VALUES (?, ?, 1, ?, ?)
            """,
            (name, normalized, now, now),
        )
        connection.commit()
        return cursor.lastrowid


def update_subcategory(subcategory_id, name):
    name = name.strip()
    normalized = _normalize_name(name)
    if not normalized:
        raise ValueError("El nombre de la subcategoría no puede estar vacío.")
    now = datetime.now().isoformat(timespec="seconds")
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        existing = connection.execute(
            "SELECT nombre_normalizado FROM diseno_subcategorias WHERE id = ?",
            (subcategory_id,),
        ).fetchone()
        if not existing:
            raise ValueError("La subcategoría que intentas actualizar no existe.")
        if existing[0] == "general":
            raise ValueError("La subcategoría General es permanente y no se puede renombrar.")
        cursor = connection.execute(
            """
            UPDATE diseno_subcategorias
            SET nombre = ?, nombre_normalizado = ?, updated_at = ?
            WHERE id = ?
            """,
            (name, normalized, now, subcategory_id),
        )
        if cursor.rowcount == 0:
            raise ValueError("La subcategoría que intentas actualizar no existe.")
        connection.commit()


def set_subcategory_active(subcategory_id, active):
    now = datetime.now().isoformat(timespec="seconds")
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        existing = connection.execute(
            "SELECT nombre_normalizado FROM diseno_subcategorias WHERE id = ?",
            (subcategory_id,),
        ).fetchone()
        if not existing:
            raise ValueError("La subcategoría que intentas cambiar no existe.")
        if not active and existing[0] == "general":
            raise ValueError("La subcategoría General es permanente y no se puede archivar.")
        cursor = connection.execute(
            """
            UPDATE diseno_subcategorias
            SET activo = ?, updated_at = ?
            WHERE id = ?
            """,
            (int(active), now, subcategory_id),
        )
        if cursor.rowcount == 0:
            raise ValueError("La subcategoría que intentas cambiar no existe.")
        connection.commit()


def delete_subcategory(subcategory_id):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        existing = connection.execute(
            "SELECT nombre_normalizado FROM diseno_subcategorias WHERE id = ?",
            (subcategory_id,),
        ).fetchone()
        if not existing:
            raise ValueError("La subcategoría que intentas eliminar no existe.")
        if existing[0] == "general":
            raise ValueError("La subcategoría General es permanente y no se puede eliminar.")
        design_count = connection.execute(
            "SELECT COUNT(*) FROM disenos WHERE subcategory_id = ?",
            (subcategory_id,),
        ).fetchone()[0]
        if design_count:
            raise ValueError(
                "La subcategoría tiene diseños relacionados. Archívala para "
                "conservar sus identificadores."
            )
        cursor = connection.execute(
            "DELETE FROM diseno_subcategorias WHERE id = ?",
            (subcategory_id,),
        )
        if cursor.rowcount == 0:
            raise ValueError("La subcategoría que intentas eliminar no existe.")
        connection.commit()


def list_designs(include_archived=False) -> List[DesignCatalogRecord]:
    query = """
        SELECT d.id, d.codigo, d.categoria_codigo, d.category_id,
               d.subcategory_id, s.nombre AS subcategory_name,
               d.design_number, d.configuracion_json, d.nombre, d.activo
        FROM disenos d
        JOIN diseno_subcategorias s ON s.id = d.subcategory_id
    """
    if not include_archived:
        query += " WHERE d.activo = 1 AND s.activo = 1"
    query += """
        ORDER BY d.category_id, d.subcategory_id, d.design_number
    """
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.row_factory = sqlite3.Row
        return [_design_record(row) for row in connection.execute(query).fetchall()]


def get_design(design_id: int):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            """
            SELECT d.id, d.codigo, d.categoria_codigo, d.category_id,
                   d.subcategory_id, s.nombre AS subcategory_name,
                   d.design_number, d.configuracion_json, d.nombre, d.activo
            FROM disenos d
            JOIN diseno_subcategorias s ON s.id = d.subcategory_id
            WHERE d.id = ?
            """,
            (design_id,),
        ).fetchone()
    return _design_record(row) if row else None


def _design_record(row):
    record = dict(row)
    record["configuracion"] = json.loads(
        record.pop("configuracion_json") or "{}"
    )
    return record


def _validate_configuration(configuration):
    configuration = dict(configuration or {})
    for field in ("ancho_cm", "alto_cm"):
        try:
            value = float(configuration.get(field, 0))
        except (TypeError, ValueError):
            raise ValueError(
                f"{field.replace('_', ' ').capitalize()} debe ser numérico."
            )
        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                "El ancho y el alto del diseño deben ser mayores que cero."
            )
        configuration[field] = value
    for field in (
        "bordado_minutos",
        "preparacion_minutos",
        "minutos_adicionales",
        "manual_fuera_pieza_min",
        "manual_dentro_ciclo_min",
        "hilo_superior_m",
        "hilo_bobina_m",
        "merma_hilo_pct",
        "pellon_ancho_corte_cm",
        "pellon_alto_corte_cm",
        "pellon_merma_pct",
    ):
        if field in configuration or field in (
            "bordado_minutos",
            "preparacion_minutos",
            "minutos_adicionales",
        ):
            value = float(configuration.get(field, 0.0) or 0.0)
            if not math.isfinite(value):
                raise ValueError("Los tiempos y consumos deben ser valores numéricos válidos.")
            configuration[field] = max(0.0, value)
    for int_field in (
        "puntadas",
        "colores",
        "paradas",
        "cortes",
        "cambios_color",
        "wilcom_horas",
        "wilcom_minutos",
        "wilcom_segundos",
        "real_horas",
        "real_minutos",
        "real_segundos",
        "pellon_capas",
    ):
        if int_field in configuration:
            default_int = 1 if int_field == "pellon_capas" else 0
            configuration[int_field] = max(
                default_int, int(configuration.get(int_field) or default_int)
            )
    for str_field in ("formato_maquina", "archivo_origen", "pellon_modo_corte"):
        if str_field in configuration:
            configuration[str_field] = str(configuration.get(str_field) or "").strip()
    if "pellon_usar_corte" in configuration:
        configuration["pellon_usar_corte"] = bool(configuration.get("pellon_usar_corte"))
    configuration["materiales"] = list(configuration.get("materiales", []))
    return configuration


def _next_design_number(connection, category_id, subcategory_id):
    row = connection.execute(
        """
        SELECT last_number FROM diseno_consecutivos
        WHERE category_id = ? AND subcategory_id = ?
        """,
        (category_id, subcategory_id),
    ).fetchone()
    next_number = row[0] + 1 if row else 1
    connection.execute(
        """
        INSERT INTO diseno_consecutivos
            (category_id, subcategory_id, last_number)
        VALUES (?, ?, ?)
        ON CONFLICT(category_id, subcategory_id)
        DO UPDATE SET last_number = excluded.last_number
        """,
        (category_id, subcategory_id, next_number),
    )
    return next_number


def _validate_design_fields(
    connection, category_id, subcategory_id, name, allow_archived_category=False
):
    name = name.strip()
    if not name:
        raise ValueError("El nombre del diseño no puede estar vacío.")
    all_categories = get_design_categories(include_archived=True)
    if str(category_id) not in all_categories:
        raise ValueError("La categoría del diseño no es válida.")
    if (
        not allow_archived_category
        and str(category_id) not in get_design_categories()
    ):
        raise ValueError("La categoría del diseño está archivada.")
    subcategory = connection.execute(
        """
        SELECT activo FROM diseno_subcategorias WHERE id = ?
        """,
        (subcategory_id,),
    ).fetchone()
    if not subcategory:
        raise ValueError("La subcategoría seleccionada no existe.")
    if not subcategory[0]:
        raise ValueError("La subcategoría seleccionada está archivada.")
    return name


def create_design(
    category_id, subcategory_id, name, configuration=None
) -> int:
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        name = _validate_design_fields(
            connection, category_id, subcategory_id, name
        )
        configuration = _validate_configuration(configuration)
        design_number = _next_design_number(
            connection, category_id, subcategory_id
        )
        code = design_code(category_id, subcategory_id, design_number)
        cursor = connection.execute(
            """
            INSERT INTO disenos
                (codigo, categoria_codigo, category_id, subcategory_id,
                 design_number, configuracion_json, nombre, activo, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (
                code, category_id, category_id, subcategory_id, design_number,
                json.dumps(configuration, ensure_ascii=False), name,
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        connection.commit()
        return cursor.lastrowid


def update_design(
    design_id, category_id, subcategory_id, name, configuration=None
):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        existing = connection.execute(
            """
            SELECT category_id, subcategory_id, design_number,
                   configuracion_json
            FROM disenos WHERE id = ?
            """,
            (design_id,),
        ).fetchone()
        if not existing:
            raise ValueError("El diseño que intentas actualizar ya no existe.")
        name = _validate_design_fields(
            connection,
            category_id,
            subcategory_id,
            name,
            allow_archived_category=existing[0] == category_id,
        )
        if existing[:2] == (category_id, subcategory_id):
            number = existing[2]
        else:
            number = _next_design_number(
                connection, category_id, subcategory_id
            )
        code = design_code(category_id, subcategory_id, number)
        if configuration is None:
            serialized_configuration = existing[3] or "{}"
        else:
            serialized_configuration = json.dumps(
                _validate_configuration(configuration), ensure_ascii=False
            )
        connection.execute(
            """
            UPDATE disenos
            SET codigo = ?, categoria_codigo = ?, category_id = ?,
                subcategory_id = ?, design_number = ?,
                configuracion_json = ?, nombre = ?
            WHERE id = ?
            """,
            (
                code, category_id, category_id, subcategory_id,
                number, serialized_configuration, name, design_id,
            ),
        )
        connection.commit()


def set_design_active(design_id: int, active: bool) -> None:
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.execute(
            "UPDATE disenos SET activo = ? WHERE id = ?",
            (int(active), design_id),
        )
        if cursor.rowcount == 0:
            raise ValueError("El diseño que intentas cambiar ya no existe.")
        connection.commit()


def delete_design_record(design_id: int) -> None:
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.execute(
            "DELETE FROM disenos WHERE id = ?", (design_id,)
        )
        if cursor.rowcount == 0:
            raise ValueError("El diseño que intentas eliminar ya no existe.")
        connection.commit()

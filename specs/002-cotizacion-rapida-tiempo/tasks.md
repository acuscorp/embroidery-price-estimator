---
description: "Task list for Cotización rápida por tiempo, tramos de meta mensual y completado diferido de costo real"
---

# Tasks: Cotización rápida por tiempo, tramos de meta mensual y completado diferido de costo real

**Input**: Design documents from `/specs/002-cotizacion-rapida-tiempo/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/quote-modes-contract.md`, `quickstart.md`

**Tests**: Se incluyen tareas explícitas de pruebas unitarias y de interfaz E2E conforme al Principio V de `.specify/memory/constitution.md` (*Incremental, Verified Evolution*).

**Organization**: Las tareas están agrupadas por historia de usuario (`US1` a `US4`) sobre una fase fundacional compartida de tipos, configuración y motor de cálculo puro.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Ejecutable en paralelo (archivos distintos, sin dependencia pendiente)
- **[Story]**: Historia de usuario asociada (`[US1]`, `[US2]`, `[US3]`, `[US4]`)
- Todas las tareas incluyen rutas exactas de archivo y referencias explícitas a `specs/002-cotizacion-rapida-tiempo/data-model.md` para cada `Entity.field` restringido

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Preparación y verificación de línea base del repositorio antes de modificar módulos.

- [X] T001 Verificar archivos de exclusión Git (`.gitignore`) y línea base de pruebas existentes en `tests/`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Tipos de datos, semillas/normalización de configuración y primitivas puras del motor de cálculo requeridas por todas las historias de usuario.

**⚠️ CRITICAL**: Ninguna historia de usuario puede iniciarse hasta completar esta fase.

- [X] T002 [P] Definir tipos `TimeRateTierRecord` y extender `DesignQuoteLine` / `DesignPriceResult` en `models/designs.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`TimeRateTier.desde_piezas`, `TimeRateTier.hasta_piezas`, `TimeRateTier.meta_mensual`, `TimeRateTier.modo_tarifa`, `TimeRateTier.tarifa_manual_min`, `QuickQuoteDesignLine.tarifa_minuto_aplicada`)
- [X] T003 Actualizar `DEFAULT_CONFIGURATION` y `with_default_configuration` en `repositories/configuration_repository.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`WorkshopConfiguration.idle_pct`, `WorkshopConfiguration.idle_pct_status`, `WorkshopConfiguration.default_quote_mode`, `WorkshopConfiguration.time_rate_tiers`, `TimeRateTier.desde_piezas`, `TimeRateTier.hasta_piezas`, `TimeRateTier.meta_mensual`, `TimeRateTier.modo_tarifa`, `TimeRateTier.tarifa_manual_min`)
- [X] T004 Implementar validación y resolución pura de tramos por tiempo (`validate_time_rate_tiers`, `resolve_time_tier_rate`) en `services/quote_calculations.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`TimeRateTier.desde_piezas`, `TimeRateTier.hasta_piezas`, `TimeRateTier.meta_mensual`, `TimeRateTier.modo_tarifa`, `TimeRateTier.tarifa_manual_min`)
- [X] T005 [P] Exponer metadatos derivados de `modalidad_cotizacion` y `estado_costo_real` con compatibilidad heredada v1/v2 en `list_quotes` de `repositories/quote_repository.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`QuoteSnapshot.snapshot_version`, `QuoteSnapshot.modalidad_cotizacion`, `QuoteSnapshot.estado_costo_real`)

**Checkpoint**: Base de modelos, semillas y resolución de tramos lista para implementar las historias de usuario.

---

## Phase 3: User Story 1 - Elaborar una Cotización Rápida por tiempo con trazabilidad mínima (Priority: P1) 🎯 MVP

**Goal**: Permitir seleccionar `Cotización Rápida (por tiempo)`, capturar únicamente cliente, clasificación, nombre, medidas, piezas iguales y tiempo de corrida, calcular el precio por diseño individual usando su tramo, guardar con `Costo real: Pendiente` y generar PDFs sin exponer costos al cliente (`FR-001`, `FR-005`, `FR-006`, `FR-007`, `FR-008`, `FR-009`, `FR-013`, `FR-014`).

**Independent Test**: Crear una Cotización Rápida con múltiples diseños de distinta cantidad, verificar que cada línea usa la tarifa de su propio tramo, que el PDF del cliente oculta costos/tarifas y que el registro queda con `Costo real: Pendiente`.

### Tests for User Story 1

- [X] T006 [P] [US1] Agregar pruebas unitarias de cálculo rápido por tramo individual y rechazo de tiempo cero en `tests/test_design_pricing.py`
- [X] T007 [P] [US1] Agregar pruebas unitarias de privacidad comercial en PDF del cliente y visualización de `Costo real: Pendiente` en PDF interno en `tests/test_pdf_export.py`

### Implementation for User Story 1

- [X] T008 [US1] Implementar `calculate_quick_multi_design_quote` en `services/quote_calculations.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`QuickQuoteDesignLine.cantidad`, `QuickQuoteDesignLine.bordado_minutos_efectivos`, `QuickQuoteDesignLine.tarifa_minuto_aplicada`)
- [X] T009 [P] [US1] Adaptar `render_designs` en `views/configuration/designs.py` para soportar captura compacta de trazabilidad y tiempo en modalidad rápida conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`QuickQuoteDesignLine.category_id`, `QuickQuoteDesignLine.subcategory_id`, `QuickQuoteDesignLine.nombre`, `QuickQuoteDesignLine.ancho_cm`, `QuickQuoteDesignLine.alto_cm`, `QuickQuoteDesignLine.cantidad`, `QuickQuoteDesignLine.bordado_minutos_efectivos`)
- [X] T010 [US1] Incorporar selector de modalidad, cálculo rápido, validaciones mínimas y armado de snapshot con `Costo real: Pendiente` en `views/pages/quote.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`QuoteSnapshot.snapshot_version`, `QuoteSnapshot.modalidad_cotizacion`, `QuoteSnapshot.estado_costo_real`, `QuoteSnapshot.time_rate_tiers`, `QuoteSnapshot.costo_equilibrio_total`, `QuoteSnapshot.utilidad_real_total`)
- [X] T011 [P] [US1] Actualizar `build_quote_pdfs` en `exports/pdf_export.py` para garantizar privacidad total en el PDF del cliente y mostrar modalidad y `Costo real: Pendiente` en el PDF interno conforme a `specs/002-cotizacion-rapida-tiempo/contracts/quote-modes-contract.md`
- [X] T012 [P] [US1] Mostrar columnas `Modalidad` y `Costo real` en `views/pages/history.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`QuoteSnapshot.modalidad_cotizacion`, `QuoteSnapshot.estado_costo_real`)

**Checkpoint**: User Story 1 funcional y verificable de forma independiente (MVP de Cotización Rápida).

---

## Phase 4: User Story 2 - Completar posteriormente el costo real respetando el precio ofrecido al cliente (Priority: P1)

**Goal**: Permitir abrir una Cotización Rápida guardada con `Costo real: Pendiente`, capturar todos sus datos técnicos de producción (cabezales, tiempos manuales, hilos, pellón y extras), calcular costo real de equilibrio y utilidad real manteniendo congelado (`$0.00` de variación) el precio al cliente y actualizar el estado a `Costo real: Completo` con alertas internas de rentabilidad (`FR-010`, `FR-011`, `FR-012`, `FR-014`).

**Independent Test**: Abrir una Cotización Rápida guardada, completar sus insumos y tiempos técnicos, guardar y verificar que `precio_total` al cliente no cambia (`$0.00`), que el estado pasa a `Costo real: Completo` y que se emite alerta interna si el costo real supera el precio respetado.

### Tests for User Story 2

- [X] T013 [P] [US2] Agregar pruebas unitarias de `evaluate_locked_quote_real_cost` y alertas de rentabilidad con precio congelado en `tests/test_design_pricing.py`

### Implementation for User Story 2

- [X] T014 [US2] Implementar `evaluate_locked_quote_real_cost` en `services/quote_calculations.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`QuoteSnapshot.precio_comercial_bloqueado`, `QuoteSnapshot.comercial_respetado`, `QuoteSnapshot.costo_equilibrio_total`, `QuoteSnapshot.utilidad_real_total`)
- [X] T015 [US2] Implementar flujo de interfaz para completar/actualizar costo real con bloqueo del precio comercial y transición a `Costo real: Completo` en `views/pages/quote.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`QuoteSnapshot.estado_costo_real`, `QuoteSnapshot.precio_comercial_bloqueado`, `QuoteSnapshot.comercial_respetado`, `QuoteSnapshot.costo_equilibrio_total`, `QuoteSnapshot.utilidad_real_total`)
- [X] T016 [US2] Mostrar comparativa entre precio respetado al cliente, costo real de equilibrio, utilidad real y alertas internas en `exports/pdf_export.py` cuando `precio_comercial_bloqueado` es verdadero

**Checkpoint**: User Stories 1 y 2 completas; ciclo rápido → completado diferido de costo real verificado.

---

## Phase 5: User Story 3 - Elegir Cotización Detallada desde el inicio (Priority: P2)

**Goal**: Conservar íntegro el flujo completo de `Cotización Detallada` desde el arranque de una cotización nueva y asegurar retrocompatibilidad automática con cotizaciones históricas v1/v2 como `Cotización Detallada` con `Costo real: Completo` (`FR-001`, `FR-008`, `FR-015`).

**Independent Test**: Crear una `Cotización Detallada` nueva y cargar un snapshot histórico v1/v2, verificando que ambos operan con todos los parámetros técnicos y registran `Costo real: Completo`.

### Implementation for User Story 3

- [X] T017 [US3] Asegurar preservación de datos comunes al alternar borrador entre `Cotización Rápida` y `Cotización Detallada` y retrocompatibilidad de snapshots v1/v2 en `views/pages/quote.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`QuoteSnapshot.snapshot_version`, `QuoteSnapshot.modalidad_cotizacion`, `QuoteSnapshot.estado_costo_real`)

**Checkpoint**: Convivencia fluida entre `Cotización Rápida` y `Cotización Detallada` con compatibilidad histórica total.

---

## Phase 6: User Story 4 - Configurar la tabla de tramos de meta mensual y tiempo improductivo base (Priority: P2)

**Goal**: Permitir editar y guardar en Configuración General la tabla de tramos por tiempo (`Desde piezas`, `Hasta piezas`, `Meta mensual ($)`, `Modo tarifa`, `Tarifa manual ($/min)`), la modalidad inicial preferida y el `%` de tiempo improductivo (`0%` semilla inicial), con validación contra huecos o traslapes (`FR-002`, `FR-003`, `FR-004`).

**Independent Test**: Editar metas/tramos y porcentaje de tiempo improductivo en Configuración General, guardar en SQLite y verificar que nuevas Cotizaciones Rápidas toman las tarifas actualizadas sin alterar snapshots anteriores.

### Tests for User Story 4

- [X] T018 [P] [US4] Agregar pruebas unitarias de semillas `idle_pct == 0.0`, persistencia de `time_rate_tiers` y validación de huecos/traslapes en `tests/test_configuration_repository.py` y `tests/test_design_pricing.py`

### Implementation for User Story 4

- [X] T019 [US4] Cargar, validar y persistir `time_rate_tiers` y `default_quote_mode` en `views/configuration/state.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`WorkshopConfiguration.default_quote_mode`, `WorkshopConfiguration.time_rate_tiers`)
- [X] T020 [US4] Agregar editor interactivo de tramos por tiempo con vista previa de tarifas `$/min` y selector de modalidad inicial en `views/configuration/financial.py` conforme a `specs/002-cotizacion-rapida-tiempo/data-model.md` (`TimeRateTier.desde_piezas`, `TimeRateTier.hasta_piezas`, `TimeRateTier.meta_mensual`, `TimeRateTier.modo_tarifa`, `TimeRateTier.tarifa_manual_min`, `WorkshopConfiguration.idle_pct`, `WorkshopConfiguration.idle_pct_status`, `WorkshopConfiguration.default_quote_mode`)

**Checkpoint**: Las 4 historias de usuario están completas y configurables desde SQLite sin valores fijos en código.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Validación E2E integral de interfaz (`AppTest`) y verificación completa de `quickstart.md`.

- [X] T021 Agregar pruebas E2E con `AppTest` para `Cotización Rápida`, completado diferido de costo real con variación `$0.00` en precio al cliente, `Cotización Detallada` y edición de tramos en `tests/test_quote_flow_e2e.py`
- [X] T022 Ejecutar suite completa de regresión y escenarios de `specs/002-cotizacion-rapida-tiempo/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: Sin dependencias.
- **Phase 2 (Foundational — T002 a T005)**: Depende de Phase 1; bloquea el inicio de las historias de usuario.
- **Phase 3 (US1 — P1)**: Depende de Phase 2; constituye el MVP comercial.
- **Phase 4 (US2 — P1)**: Depende de Phase 2 y del flujo base de guardado rápido de US1 (`T010`).
- **Phase 5 (US3 — P2)**: Depende de `T010` para validar alternancia limpia entre modalidades y snapshots heredados.
- **Phase 6 (US4 — P2)**: Depende de Phase 2 (`T003`, `T004`); puede desarrollarse en paralelo con US1–US3 al tocar `views/configuration/state.py` y `views/configuration/financial.py`.
- **Phase 7 (Polish)**: Depende de completar Phases 3 a 6.

### Parallel Opportunities

- En Phase 2: `T002` (`models/designs.py`) y `T005` (`repositories/quote_repository.py`) pueden ejecutarse en paralelo con `T003`/`T004`.
- En US1: `T006` y `T007` en paralelo; `T009` (`views/configuration/designs.py`), `T011` (`exports/pdf_export.py`) y `T012` (`views/pages/history.py`) en paralelo.
- US4 (`T018`–`T020`) opera sobre archivos de configuración general independientes de `views/pages/history.py` y `exports/pdf_export.py`.

---

## Parallel Example: User Story 1

```bash
# Pruebas unitarias de US1 en paralelo:
Task T006: "Agregar pruebas unitarias de cálculo rápido por tramo individual en tests/test_design_pricing.py"
Task T007: "Agregar pruebas unitarias de privacidad comercial en PDF en tests/test_pdf_export.py"

# Vistas y exportadores desacoplados en paralelo:
Task T009: "Adaptar render_designs en views/configuration/designs.py"
Task T011: "Actualizar build_quote_pdfs en exports/pdf_export.py"
Task T012: "Mostrar columnas Modalidad y Costo real en views/pages/history.py"
```

---

## Implementation Strategy

1. **Foundation First**: Completar `T001`–`T005` para asegurar semillas, tipos y motor de tramos puro.
2. **MVP (`US1`)**: Completar `T006`–`T012` para habilitar Cotización Rápida con PDF limpio y `Costo real: Pendiente`.
3. **Costo Real Diferido (`US2`) + Detallada (`US3`)**: Completar `T013`–`T017` garantizando variación `$0.00` en el precio al cliente al completar costos.
4. **Configuración Editable (`US4`) + Validación E2E (`Phase 7`)**: Completar `T018`–`T022` y verificar toda la suite.

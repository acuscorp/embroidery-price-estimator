# Implementation Plan: Cotización rápida por tiempo, tramos de meta mensual y completado diferido de costo real

**Branch**: `[002-cotizacion-rapida-tiempo]` | **Date**: 2026-12-07 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-cotizacion-rapida-tiempo/spec.md`

## Summary

Incorporar en el módulo Cotizador la elección explícita entre **Cotización Rápida (por tiempo)** —basada en una tabla configurable de tramos de meta mensual por cantidad de piezas iguales de cada diseño, con tiempo improductivo inicial en `0%` y guardado inmediato con `Costo real: Pendiente`— y **Cotización Detallada** —con todos los insumos, cabezales y tiempos para obtener `Costo real: Completo` desde el inicio—, permitiendo abrir posteriormente cualquier Cotización Rápida pendiente para completar sus datos técnicos de producción y calcular su costo y utilidad reales **respetando sin variación (`$0.00`) el precio ofrecido al cliente**, manteniendo ocultos todos los costos internos en el PDF del cliente.

## Technical Context

**Language/Version**: Python 3.14 (entorno `.venv` local compatible con Python 3.11+)

**Primary Dependencies**: Streamlit, pandas, Pillow (`PIL`), librería estándar (`sqlite3`, `decimal`, `json`, `unittest`)

**Storage**: SQLite (`cotizaciones.db`, tablas existentes `configuracion_app` y `cotizaciones` con evolución aditiva en `data_json` / `datos_json` versión 3 retrocompatible con v1/v2)

**Testing**: `unittest` + `streamlit.testing.v1.AppTest` (pruebas unitarias puras del motor de cálculo, PDF, repositorio de configuración y pruebas E2E de interfaz)

**Target Platform**: Aplicación web local / servidor Linux o Windows/WSL

**Project Type**: Aplicación modular Python/Streamlit con motor de cálculo desacoplado

**Performance Goals**: Cálculo y generación de PDF instantáneos (`< 200 ms` locales) y flujo de captura de Cotización Rápida completable en `< 1 minuto` (`SC-001`)

**Constraints**: Cero valores de negocio fijos en código (`FR-002`, `specs/cotizador/spec.md`); compatibilidad 100% no destructiva con cotizaciones históricas (`FR-015`); `0` exposición de costos internos en el PDF del cliente (`FR-013`); alcance limitado exclusivamente al Cotizador, Configuración e Historial de cotizaciones (sin implementar Pedidos ni Autenticación)

**Scale/Scope**: 1 a ~20 diseños por cotización; catálogo y archivo histórico local en `cotizaciones.db`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio constitucional | Evaluación pre-diseño | Evaluación post-diseño (Phase 1) |
|---|---|---|
| **I. Evidence-Based Specifications** | **PASS**: Reglas derivadas directamente de `cotizaciones de bordados v2` y acuerdos explícitos del usuario en sesión. | **PASS**: `research.md` y `data-model.md` no introducen reglas no aprobadas. |
| **II. Explicit Source Precedence** | **PASS**: `specs/cotizador/spec.md` y `specs/002-cotizacion-rapida-tiempo/spec.md` fueron sincronizadas sin conflicto con `specs/pedidos/spec.md`. | **PASS**: Los snapshots siguen cumpliendo los contratos que consume `specs/pedidos/spec.md`. |
| **III. Testable, Traceable Requirements** | **PASS**: 15 `FR` y 5 `SC` verificables y checklist `16/16` en verde. | **PASS**: Contratos en `contracts/quote-modes-contract.md` y escenarios en `quickstart.md` son directamente probables. |
| **IV. Preserve Business History & Protect Data** | **PASS**: Los snapshots v1/v2 anteriores se preservan intactos y el precio del cliente queda congelado al completar costo real. | **PASS**: `QuoteSnapshot` v3 es estrictamente aditivo y usa `Decimal` / centavos exactos en prorrateos. |
| **V. Incremental, Verified Evolution** | **PASS**: Sin dependencias externas nuevas ni migraciones destructivas de SQLite. | **PASS**: Cambios acotados a `models/`, `repositories/`, `services/`, `exports/`, `views/` y `tests/`. |

## Project Structure

### Documentation (this feature)

```text
specs/002-cotizacion-rapida-tiempo/
├── plan.md              # Este archivo (/speckit-plan)
├── research.md          # Decisiones técnicas Phase 0
├── data-model.md        # Entidades, campos restringidos y estados Phase 1
├── quickstart.md        # Guía de validación ejecutable Phase 1
├── contracts/
│   └── quote-modes-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md             # Generado en el siguiente paso (/speckit-tasks)
```

### Source Code (repository root)

```text
models/
└── designs.py                         # Tipos para TimeRateTier y campos de modalidad/costeo

repositories/
├── configuration_repository.py        # Semilla idle_pct=0%, time_rate_tiers, default_quote_mode y normalización
└── quote_repository.py                # Lectura derivada de modalidad y estado_costo_real en list_quotes()

services/
└── quote_calculations.py              # Validación/resolución de tramos por tiempo, cálculo rápido y evaluación con precio bloqueado

exports/
└── pdf_export.py                      # Privacidad comercial en PDF cliente + estado/comparativa de costo real en PDF interno

views/
├── configuration/
│   ├── designs.py                     # Modo compacto (trazabilidad + tiempo) para Cotización Rápida vs. completo
│   ├── financial.py                   # Editor de tabla de tramos por tiempo y vista previa de tarifas $/min
│   └── state.py                       # Carga y persistencia de time_rate_tiers y default_quote_mode
└── pages/
    ├── history.py                     # Visualización de Modalidad y Costo real (Pendiente/Completo)
    └── quote.py                       # Selector Rápida/Detallada, flujo de completado de costo real con precio bloqueado

tests/
├── test_configuration_repository.py   # Persistencia y semillas de time_rate_tiers e idle_pct=0%
├── test_design_pricing.py             # Pruebas unitarias de tramos por diseño individual y completado con precio bloqueado
├── test_pdf_export.py                 # Privacidad estricta en PDF cliente y estados Pendiente/Completo en PDF interno
└── test_quote_flow_e2e.py             # Pruebas AppTest E2E de Cotización Rápida, completado de costo real y Detallada
```

**Structure Decision**: Se mantiene la arquitectura modular existente de un solo proyecto en la raíz del repositorio (`models/`, `repositories/`, `services/`, `exports/`, `views/`, `tests/`), concentrando toda regla matemática y de validación en `services/quote_calculations.py` conforme a `C-12`.

## Complexity Tracking

Sin violaciones a la Constitución; no se requieren patrones ni capas adicionales.

# 10. Requisitos de calidad

**Estado del apartado:** Actualizado y alineado con **M02** (`CL02.02.01_DRIVERS_ARQUITECTONICOS.md` y `CL02.03.01_ESCENARIOS_DE_CALIDAD.md`; 2026-12-20). Consolida el árbol de calidad, los **14 escenarios propios (`SC-01` a `SC-14`)** que cubren las 13 áreas del sistema y los umbrales reales confirmados con el dueño del negocio.

## 10.1 Árbol consolidado de atributos de calidad

| Atributo de calidad | Preocupación principal del negocio | Escenarios / referencia | Estado |
|---|---|---|---|
| **Integridad y consistencia** | Atomicidad en Pedidos (`NFR-03`), disponibilidad real en Almacén separada de maquila, fidelidad de saldos/utilidad real, unicidad de folios concurrentes, snapshots inmutables y no eliminación de clientes/cuentas con historial. | `SC-04`, `SC-05`, `SC-07`, `SC-09`, `SC-13`, `SC-14` | `Confirmado` (reglas y concurrencia `2–5` usuarios) |
| **Seguridad, autorización y confidencialidad** | Permisos efectivos validados en servicio (`6` roles + permisos granulares), bloqueo estricto de entrega sin 100 % pagado, cero fuga de costos internos en PDF cliente, `.emb` restringido frente a `.dst`, privacidad del expediente laboral. | `SC-01`, `SC-02`, `SC-03`, `SC-08` | `Confirmado` como reglas de negocio |
| **Auditabilidad y trazabilidad** | Bitácora transversal inmutable para operaciones críticas (sin auditar consultas de lectura) y trazabilidad de origen en pedidos, pagos, ajustes y excepciones. | `SC-06` | `Confirmado` (catálogo cerrado de eventos pendiente en `AM-REP-03`) |
| **Compatibilidad y configurabilidad** | Lectura compatible de snapshots históricos tras cambios de contrato; configuración editable en BD sin reinyectar semillas borradas. | `SC-10`, `SC-11` | `Confirmado` |
| **Rendimiento y concurrencia operativa** | Agilidad en mostrador y operación simultánea de las áreas del taller. | `SC-07`, `CL02.03.01 §7.3` | `Confirmado`: `< 3 s` en búsquedas de historial; `2 a 5` usuarios simultáneos |
| **Disponibilidad y conservación de archivos** | Conservación y validación de archivos binarios vinculados (`.emb`/`.dst`/`.pes`/`.exp`, `.png`/`.jpg` máx. `5 MB`, `3` por línea). | `SC-12` | `Confirmado` en reglas; RPO/RTO y acceso móvil `Pendientes` |
| **Modificabilidad y baja fricción** | Evolución incremental por un único desarrollador con pausas operativas y sin sobrecargar el uso diario del taller. | `CL02.02.01 §7.1`, `CL02.03.01 §3.4` | `Confirmado` como contexto; criterio observable `Pendiente` |

## 10.2 Escenarios de calidad verificables (`SC-01` a `SC-14`)

El detalle completo de las **6 partes** (fuente, estímulo, entorno, artefacto, respuesta, medida) y el método de comprobación se mantienen en [CL02.03.01_ESCENARIOS_DE_CALIDAD.md](../curriculum/Classes/M02/Aplicacion/CL02.03.01_ESCENARIOS_DE_CALIDAD.md#L110-L265).

| ID | Atributo | Área principal | Resumen del estímulo → respuesta | Medida observable (estado) |
|---|---|---|---|---|
| **SC-01** | Confidencialidad | Cotizaciones | Generar PDF para cliente (`Rápida`/`Detallada`) → excluir costos internos | **0** referencias a costos/tarifas/metas (`Confirmado`) |
| **SC-02** | Confidencialidad | Diseño y Ponchado | Producción solicita `.emb` editable → denegar y solo habilitar `.dst` | **100 %** intentos denegados (`Confirmado`) |
| **SC-03** | Seguridad / Autorización | Ventas / Pedidos | Entregar Pedido con pago confirmado `< 100 %` → bloquear en servicio | **100 %** bloqueos; **0** entregas (`Confirmado`) |
| **SC-04** | Integridad histórica | Compras / Costos | Compras actualiza costo base → históricas permanecen intactas | **$0.00** variación en emitidas (`Confirmado`) |
| **SC-05** | Integridad | Almacén | Asignar stock e ingresar maquila → excluir de libre y de valor propio | **100 %** excluido; **0** maquila valorizada (`Confirmado`) |
| **SC-06** | Auditabilidad | Historial / Reportes | Operaciones críticas + lecturas → auditar solo operaciones críticas | **100 %** críticas; **0** lecturas (`Confirmado`) |
| **SC-07** | Integridad / Concurrencia | Cotizaciones / Pedidos | Guardados simultáneos (`2–5` usuarios) → asignar folios únicos | **0** folios duplicados (`Confirmado`) |
| **SC-08** | Privacidad | Personal / RRHH | Rol distinto de `Administrador` consulta expediente → denegar | **0** accesos concedidos (`Confirmado`) |
| **SC-09** | Fidelidad financiera | Ventas / Contabilidad | Transferencia `Pendiente de confirmar` → no contar en saldo/utilidad | **$0.00** sumados antes de confirmar (`Confirmado`) |
| **SC-10** | Compatibilidad | Cotizaciones | Abrir cotización histórica tras actualización → conservar campos e importes | **100 %** legibles; **$0.00** alteración (`Confirmado`) |
| **SC-11** | Configurabilidad | Configuración | Dejar tabla opcional vacía / `$0.00` y reiniciar → no reinyectar semillas | **0** semillas reinyectadas (`Confirmado`) |
| **SC-12** | Integridad de archivos | Cotizaciones / Diseño | Subir imagen `> 5 MB`, 4.ª imagen o formato inválido → rechazar | **100 %** inválidos rechazados (`Confirmado`) |
| **SC-13** | Integridad histórica | Clientes | Editar contacto o intentar borrar cliente con historial → archivar sin tocar snapshots | **0** borrados con historial; **0** cambios en snapshots (`Confirmado`) |
| **SC-14** | Integridad operativa | Producción | Asignar Pedido a bordadora `Fuera de servicio` → advertir o bloquear | **100 %** intentos detectados (`Confirmado`) |

## 10.3 Métricas y definiciones aún pendientes

- Tiempo máximo aceptable para generación de PDF y volumen estimado de catálogo/archivos binarios por año.
- Alcance exacto de uso desde celular y conectividad en piso de producción (`CL02.02.01 §7.1`).
- Catálogo cerrado de eventos críticos para bitácora (`AM-REP-03`).
- Criterio observable de modificabilidad/aislamiento por módulo (`CL02.03.01 §3.4`) y objetivos RPO/RTO de respaldo.

## Trazabilidad de fuentes

- [CL02.02.01_DRIVERS_ARQUITECTONICOS.md](../curriculum/Classes/M02/Aplicacion/CL02.02.01_DRIVERS_ARQUITECTONICOS.md) (§7, 14 drivers candidatos)
- [CL02.03.01_ESCENARIOS_DE_CALIDAD.md](../curriculum/Classes/M02/Aplicacion/CL02.03.01_ESCENARIOS_DE_CALIDAD.md) (§7, `SC-01` a `SC-14`)
- Fichas validadas `CL02.01.01_*.md` (13 áreas)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../curriculum/Classes/M01/Aplicacion/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md)

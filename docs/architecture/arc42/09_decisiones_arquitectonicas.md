# 9. Decisiones arquitectónicas

**Estado del apartado:** Actualizado con los **5 ADRs estructurales aprobados en `CL02.05.02`** (2026-12-20). Separa **9.2 decisiones normativas de dominio** y **9.3 decisiones estructurales de M02 (`ADR-01` a `ADR-05`)**, dejando aparte los detalles de tecnología concreta.

## 9.1 Formato adoptado para registros de decisión (ADR)

Siguiendo la ficha oficial de `CL01.05.01`, todo ADR formal del proyecto utilizará cuatro campos obligatorios (con el estado como metadato):
1. **Título**
2. **Contexto**
3. **Decisión** (incluyendo justificación documentada)
4. **Consecuencias** (efectos y *trade-offs* explícitos, sin inventar garantías no respaldadas)

---

## 9.2 Decisiones de frontera y reglas normativas vigentes con impacto estructural (`Confirmadas` / `Acordadas`)

> **Nota metodológica (`CL01.05.01 §4`):** las siguientes decisiones fijan límites del sistema y responsabilidades funcionales que restringen implementaciones futuras, pero **todavía no eligen componentes técnicos, protocolos ni esquemas de base de datos globales**.

### ADR-DOM-01 — Representación directa de trabajos mediante `Pedido` sin entidad técnica obligatoria `Orden`
- **Estado:** Vigente (`specs/pedidos/spec.md`, reconciliado en `ARC42_TRACEABILITY.md §5`)
- **Contexto:** En las primeras sesiones conceptuales se usó `Orden` como agrupador comercial de varios `Pedidos`. Al especificar el flujo operativo surgió el riesgo de duplicar estados agregados, saldos y pantallas sin necesidad inmediata.
- **Decisión:** El trabajo derivado de una cotización aceptada se crea manualmente como uno o varios registros `Pedido` (cada uno con un único diseño, cantidad y *snapshot*), asociados directamente a la cotización de origen, sin exigir una entidad técnica intermedia `Orden`.
- **Consecuencias:** Simplifica el ciclo de estados (`Pendiente`, `En producción`, `Listo para entregar`, `Entregado`, `Cancelado`) y asocia pagos y entregas directamente al `Pedido`; como contrapartida, consultar el avance global de una cotización multi-diseño requiere agregar por consulta los pedidos derivados de esa cotización.

### ADR-DOM-02 — Movimientos financieros y de entrega aditivos por `Pedido` sin distribución automática
- **Estado:** Vigente (`specs/pedidos/spec.md` P-01–P-05, `specs/001-finanzas-ventas/spec.md`)
- **Contexto:** Un cliente puede realizar anticipos, pagos parciales, recibir devoluciones o entregas parciales, e incluso cancelar un pedido antes de producir.
- **Decisión:** Todo pago, devolución, entrega o ajuste de entrega se registra como movimiento individual inmutable ligado a un único `Pedido`, sin sobrescribir movimientos previos ni repartir automáticamente un cobro entre varios pedidos. En pedidos `Cancelado` se rechazan pagos nuevos y solo se permiten devoluciones de cobros existentes.
- **Consecuencias:** Garantiza trazabilidad financiera exacta y facilita auditoría y corte de caja; exige que en mostrador se indique explícitamente a qué pedido se aplica cada cobro cuando un cliente paga varios trabajos juntos.

### ADR-DOM-03 — Delegación externa de cálculo fiscal periódico y nómina legal al contador
- **Estado:** Acordado (`EVALUACION_CAPACIDADES_ADMIN.md` §1, §2)
- **Contexto:** El negocio necesita conocer su rentabilidad real, cuentas por pagar, asistencia y vincular CFDIs, pero el equipo de desarrollo es unipersonal con tiempo variable (`CL01.04.01`).
- **Decisión:** El sistema registrará internamente ingresos, gastos reales, cuentas por pagar, folios/UUID de CFDI e incidencias ligeras de personal (asistencia/turnos/ausencias), pero **dejará fuera de su alcance** el cálculo fiscal periódico de impuestos y el cálculo/timbrado legal de nómina (ISR, IMSS, CFDI de nómina), entregando exportaciones estructuradas al contador externo.
- **Consecuencias:** Reduce drásticamente el riesgo legal, la deuda de mantenimiento ante reformas fiscales y la complejidad del sistema; requiere mantener formatos de exportación claros y registrar manualmente la referencia UUID cuando aplique.

### ADR-DOM-04 — Control humano en pedidos/compras y actualización automática de costos con alerta (`R-07`)
- **Estado:** Actualizado en M02 (`CL02.01.01_COMPRAS.md` `RF-COMP-07`, `CL02.04.01` `R-07`, 2026-12-20)
- **Contexto:** Los ERPs grandes disparan compras o producción automáticamente, generando errores costosos; en cambio, actualizar el costo de insumos manualmente en el Cotizador expone a cotizar con precios desactualizados.
- **Decisión:** El sistema mantiene acción humana obligatoria para crear pedidos y compras a proveedores. Cuando Compras confirma un nuevo precio de insumo, el costo base en el Cotizador se **actualiza automáticamente** (sin alterar cotizaciones emitidas), pero genera **alerta de variación inusual y guarda el precio anterior en bitácora** para revertir fácil (`R-07`).
- **Consecuencias:** Protege márgenes evitando desfases manuales y mitiga errores de captura; pendiente definir el `%` de variación que dispara alerta.

---

## 9.3 Decisiones estructurales aprobadas en M02 (`CL02.05.02`, 2026-12-20)

Los detalles completos de comparación y *trade-offs* se conservan en [CL02.05.02_COMPARACION_Y_REGISTRO_DECISION.md](../curriculum/Classes/M02/Aplicacion/CL02.05.02_COMPARACION_Y_REGISTRO_DECISION.md#L69-L120).

### ADR-01 — Despliegue como monolito modular web centralizado (`B`)
- **Estado:** Aprobado (2026-12-20)
- **Contexto:** `2–5` usuarios simultáneos (`SC-07`), 1 desarrollador (`R-03`), uso desde PC y celular desde el inicio (`R-01`) e integridad transaccional (`NFR-03`).
- **Decisión:** Adoptar un monolito modular web centralizado en lugar de solo local (`A`) o servicios separados (`C`).
- **Consecuencias:** Habilita acceso en taller y remoto con un solo bloque desplegable; exige hosting, seguridad web y respaldos automatizados (`R-04`).

### ADR-02 — Coordinación interna híbrida (`C3`)
- **Estado:** Aprobado (2026-12-20)
- **Contexto:** Coordinar las 6 áreas internas respetando `R-05` (sin mensajería externa automática hoy), dejando puerta abierta al futuro aviso automático `PedidoListo` al cliente.
- **Decisión:** Usar estado vivo para flujos normales y bandeja persistida únicamente para alertas críticas (`faltantes`, `stock mínimo`, `R-07`).
- **Consecuencias:** Evita duplicar datos en consultas normales y prepara futuras notificaciones externas; requiere definir la lista exacta de alertas críticas.

### ADR-03 — Archivos binarios separados de la BD (`A2`)
- **Estado:** Aprobado (2026-12-20)
- **Contexto:** Resguardo diferenciado de `.emb` vs. `.dst` (`SC-02`) e imágenes de hasta `5 MB` (`SC-12`).
- **Decisión:** Guardar metadatos en BD y archivos binarios en almacenamiento separado por nivel de acceso.
- **Consecuencias:** Mantiene la BD ligera (`< 3 s`) y facilita permisos; exige respaldos coordinados BD + archivos (`R-04`).

### ADR-04 — Bitácora central inmutable de eventos críticos (`B2`)
- **Estado:** Aprobado (2026-12-20)
- **Contexto:** Auditoría transversal selectiva (`SC-06`, `R-REP-02`), Vista 360° y exportación al contador (`RF-REP-05`) sin duplicar propiedad (`R-REP-01`).
- **Decisión:** Mantener un registro central *append-only* de eventos críticos alimentado en la misma transacción de cada servicio, con vistas de lectura transversales.
- **Consecuencias:** Consultas globales y exportaciones simples y rápidas; requiere cerrar el catálogo de eventos auditables (`AM-REP-03`).

### ADR-05 — Catálogo formal de permisos por acción (`D2`)
- **Estado:** Aprobado (2026-12-20)
- **Contexto:** `6` roles base, multifunción por usuario (`N-USR-02`), delegación por área (`CT-USR-02`) y validación en servicio (`RC-USR-01`).
- **Decisión:** Implementar un catálogo de permisos por acción donde los 6 roles son paquetes iniciales y cada responsable solo delega permisos de su propia área.
- **Consecuencias:** Evita lógica frágil de roles fijos y soporta multifunción nativa; exige cerrar la matriz `AM-USR-02` antes de implementar.

---

## 9.4 Decisiones tecnológicas derivadas aún pendientes

1. Motor de persistencia para despliegue web centralizado (`SQLite` vs. `PostgreSQL`) y estrategia de concurrencia (`R-02`).
2. Estrategia y automatización de respaldos coordinados BD + archivos (`R-04`, RPO/RTO).
3. Esquema de versionado de snapshots históricos y migraciones (`SC-10`, `CT-COT-10`).
4. Plataforma de hosting y frontend adaptable para PC y celular (`Streamlit` vs. API + frontend separado).

## Trazabilidad de fuentes

- [CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md](../diagnostico/CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md)
- [CL01.05.01_DECISIONES_ARQUITECTONICAS.md](../diagnostico/CL01.05.01_DECISIONES_ARQUITECTONICAS.md)
- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md) (§5)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)

# 4. Estrategia de solución

**Estado del apartado:** Actualizado con las **5 decisiones arquitectónicas estructurales de M02** (`CL02.05.01` y `CL02.05.02`, 2026-12-20). Las elecciones de tecnología concreta (motor de BD, hosting, framework web) quedan para la etapa de diseño técnico posterior.

## 4.1 Estrategia arquitectónica seleccionada en M02 (`Confirmado`)

Para equilibrar control, eficiencia y rentabilidad con un solo desarrollador y `2–5` usuarios simultáneos en PC y celular, se adoptan cinco decisiones estructurales (detalladas como ADRs en [09. Decisiones arquitectónicas](09_decisiones_arquitectonicas.md)):

1. **Despliegue — Monolito modular web centralizado (`ADR-01`):** un único bloque desplegable accesible desde PC y celular dentro y fuera del taller, organizado internamente por módulos de dominio con límites claros.
2. **Coordinación interna — Híbrida (`ADR-02`):** lectura de estado vivo del registro de origen para operaciones normales + bandeja persistida únicamente para alertas críticas (`faltantes`, `stock mínimo`, `R-07`), dejando preparada la puerta para avisos futuros al cliente (`PedidoListo`).
3. **Archivos binarios — Metadatos en BD + almacenamiento separado (`ADR-03`):** los ponchados (`.emb` vs. `.dst`) e imágenes (`5 MB`, `3` por línea) residen fuera de la BD relacional separados por nivel de acceso, con respaldo coordinado.
4. **Auditoría y reportes — Bitácora central inmutable + vistas de lectura (`ADR-04`):** un registro *append-only* de eventos críticos alimentado en la misma transacción de cada servicio, más consultas transversales sin duplicar propiedad de datos.
5. **Autorización — Catálogo formal de permisos por acción (`ADR-05`):** los `6` roles base son paquetes iniciales de permisos; la capa de servicio valida siempre el permiso efectivo, permitiendo multifunción y delegación controlada por área.

*Nota:* siguen pendientes para diseño técnico la elección de hosting, motor de BD (`SQLite` vs. `PostgreSQL`), interfaz web adaptable (`Streamlit` vs. API + frontend), RPO/RTO y esquema de migraciones.

## 4.2 Directrices de enfoque ya acordadas a nivel de dominio y negocio

Aunque las decisiones técnicas están pendientes, los diagnósticos y especificaciones ya fijan principios estructurales de dominio que cualquier estrategia de solución futura deberá respetar (`Confirmado` / `Acordado`):

1. **Propiedad clara y fuente única de verdad por responsabilidad (`CL01.02.01 §7.2`):**
   - Cada registro pertenece a un único ámbito propietario (por ejemplo, `Pedidos` gobierna su estado y cantidades; `Almacén` gobierna existencias físicas; `Clientes` gobierna datos de identificación/contacto).
   - Las vistas consolidadas (`Vista 360° del cliente`, `Tablero ejecutivo`, `Historial y reportes`) consultan las fuentes propietarias sin duplicar registros ni asumir su escritura.
2. **Inmutabilidad histórica mediante snapshots y movimientos aditivos (`specs/cotizador`, `specs/pedidos`, `001-finanzas-ventas`):**
   - Las cotizaciones y pedidos conservan *snapshots* de precios, parámetros y diseños vigentes al momento de emitirse/aprobarse, aislando acuerdos pasados de aumentos futuros de costos.
   - Los pagos, devoluciones, entregas, ajustes de entrega y ajustes de inventario se registran como movimientos separados trazables sin sobrescribir ni borrar registros previos.
3. **Automatización de cálculos y avisos internos, manteniendo control humano en decisiones comerciales y de gasto (`EVALUACION_CAPACIDADES_*`):**
   - El sistema automatiza cálculos repetitivos (costos, saldos, diferencias de conteo, alertas de stock mínimo y variaciones de precio de compra), pero exige intervención humana explícita para crear pedidos desde cotizaciones aceptadas, ordenar compras, liberar excepciones de anticipo, actualizar tarifas del Cotizador y aprobar incidencias.
4. **Simplicidad operativa acorde a un taller y equipo de desarrollo compacto (`CL01.04.01`, `EVALUACION_CAPACIDADES_*`):**
   - Se descartan flujos corporativos pesados (MRP/APS algorítmico, trazabilidad de lote por movimiento, ECOs multinivel y motores fiscales/nómina internos), delegando obligaciones tributarias al contador externo mediante exportaciones limpias.

## 4.3 Criterios metodológicos para futuras decisiones de estrategia (`CL01.03.01` y `CL01.05.01`)

Cuando se aborde el diseño de la solución en `M02`, cada elección estratégica deberá justificarse evaluando:
- Qué **categoría de decisión** determina (asignación de responsabilidades, modelo de coordinación, modelo de datos, gestión de recursos, mapeo a procesos/despliegue, tiempo de vinculación o selección de tecnología).
- Cómo se propaga su impacto entre elementos (**cambio local**, **no local** o **arquitectónico**).
- Cómo equilibra los objetivos de **Control, Eficiencia y Rentabilidad** frente al contexto real de desarrollo y mantenimiento individual con apoyo de IA.

## Puntos de extensión reservados (sin sobre-ingeniería en v1)

Para permitir la evolución futura registrada en `01_introduccion_y_objetivos.md` (§1.4) sin complicar la primera versión:

1. **Motor de precios intercambiable (multi-giro):** mantener limpia la frontera/interfaz (`CalcularPrecioRenglon`) entre el cálculo específico de bordados y el resto del sistema (`Pedidos`, `Pagos`, `Almacén`, `Reportes`).
2. **Módulo opcional de POS (mostrador):** si se habilita a futuro, se conecta como un flujo/módulo hermano que comparte `Almacén`, `Pagos` y `Bitácora` sin alterar el ciclo de `Cotización → Pedido` ni los anticipos `30/50/100 %`.
3. **Datos limpios para analítica e IA:** conservar *snapshots*, movimientos aditivos, tiempos reales y bitácora *append-only* (`ADR-04`, `arc42/08` §§8.2–8.4) permite alimentar a futuro modelos estadísticos o de IA vía vistas/exportaciones sin reestructurar la BD operativa (`ADR-06`).

## Trazabilidad de fuentes

- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/M01/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) (§7.2)
- [CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md](../diagnostico/M01/CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md) (§2, §4, §7)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/M01/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§4)
- [CL01.05.01_DECISIONES_ARQUITECTONICAS.md](../diagnostico/M01/CL01.05.01_DECISIONES_ARQUITECTONICAS.md) (§3, §4)
- [CL02.05.01_ALTERNATIVAS_ARQUITECTONICAS.md](../curriculum/Classes/M02/Aplicacion/CL02.05.01_ALTERNATIVAS_ARQUITECTONICAS.md) y [CL02.05.02_COMPARACION_Y_REGISTRO_DECISION.md](../curriculum/Classes/M02/Aplicacion/CL02.05.02_COMPARACION_Y_REGISTRO_DECISION.md)
- [specs/cotizador/spec.md](../../../specs/cotizador/spec.md), [specs/pedidos/spec.md](../../../specs/pedidos/spec.md), [specs/001-finanzas-ventas/spec.md](../../../specs/001-finanzas-ventas/spec.md)

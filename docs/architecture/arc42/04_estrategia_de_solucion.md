# 4. Estrategia de solución

**Estado del apartado:** En desarrollo (marco metodológico establecido en `CL01.03.01` y `CL01.05.01`; la selección de estilo arquitectónico, tecnologías objetivo y descomposición técnica corresponde al módulo `M02` y clases posteriores).

## 4.1 Límite actual de este apartado

De acuerdo con la ruta curricular vigente:
- **No se ha elegido todavía** un estilo arquitectónico objetivo (por ejemplo, monolito modular, cliente-servidor web, servicios separados, etc.) ni una plataforma tecnológica definitiva.
- Convertir el stack actual observado (Python + Streamlit + SQLite) o las áreas del negocio en una estrategia técnica aprobada violaría la frontera de `CL01.03.01` y `CL01.05.01`.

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

## Trazabilidad de fuentes

- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/M01/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) (§7.2)
- [CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md](../diagnostico/M01/CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md) (§2, §4, §7)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/M01/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§4)
- [CL01.05.01_DECISIONES_ARQUITECTONICAS.md](../diagnostico/M01/CL01.05.01_DECISIONES_ARQUITECTONICAS.md) (§3, §4)
- [specs/cotizador/spec.md](../../../specs/cotizador/spec.md), [specs/pedidos/spec.md](../../../specs/pedidos/spec.md), [specs/001-finanzas-ventas/spec.md](../../../specs/001-finanzas-ventas/spec.md)

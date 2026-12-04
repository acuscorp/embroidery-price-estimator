# 11. Riesgos y deuda técnica

**Estado del apartado:** Disponible parcialmente (consolida riesgos de contexto, incertidumbres de dominio y observaciones sobre el código actual registradas en los diagnósticos).

## 11.1 Riesgos arquitectónicos y de proyecto identificados

| ID | Riesgo / incertidumbre | Origen | Impacto potencial | Mitigación o acción pendiente |
|---|---|---|---|---|
| **R-01** | **Dependencia de un único desarrollador con disponibilidad variable y sin calendario formal** | `CL01.04.01 §4.2` (`Confirmado`) | Si la arquitectura objetivo introduce demasiadas piezas técnicas o burocracia funcional, el proyecto puede estancarse o volverse difícil de mantener. | Mantener alcance pragmático (como ya se hizo al descartar fiscal/nómina/APS/lotes), documentar decisiones en arc42 y avanzar incrementalmente por especificaciones SDD. |
| **R-02** | **Desfase entre inventario registrado en sistema e inventario físico real del taller** | `CL01.02.01 §6.1.14`, `EVALUACION_CAPACIDADES_NEGOCIO §1` | Como los consumibles (hilo, pellón) se descuentan inicialmente por estimación y no pesando cada prenda, las alertas de stock mínimo pueden volverse inexactas con el tiempo. | Mitigación funcional ya acordada: habilitar **conteos físicos/cíclicos ligeros y ajustes con motivo obligatorio**. Pendiente definir su periodicidad operativa. |
| **R-03** | **Falta de definición de topología multiusuario, concurrencia real y respaldos** | `CL01.01.01 §3`, `CL01.04.01 §4.3` | SQLite local y el estado de sesión en Streamlit funcionan para uso individual, pero un uso concurrente por varias áreas (Ventas, Producción, Almacén, Finanzas) sin evaluar despliegue ni bloqueo puede generar bloqueos o pérdida de datos ante fallo de disco. | Levantar requisitos de despliegue, concurrencia, respaldos y recuperación antes de escalar a operación multi-área. |
| **R-04** | **Erosión silenciosa de rentabilidad por desajuste entre costos cotizados y costos reales** | `CL01.04.01 §2.1`, `EVALUACION_CAPACIDADES_*` | Subidas de insumos, fletes foráneos, prendas dañadas en bordadora o gastos fijos mayores a los estimados pueden reducir el margen real sin notarlo al cotizar. | Mitigación acordada a nivel de alcance: avisos de variación de costo en Compras, prorrateo de fletes, registro de merma por pedido y comparativo de gastos/utilidad real vs. cotizada. |
| **R-05** | **Fuga o pérdida de archivos maestros editables de ponchado (`.emb`)** | `EVALUACION_CAPACIDADES_NEGOCIO §3` | Sin separación de permisos ni política de respaldo documental, los editables pueden extraviarse, sobrescribirse o descargarse sin control. | Separar almacenamiento y permisos entre `.emb` (restringido) y `.dst` (operativo), e incluir los archivos en la estrategia futura de respaldos. |
| **R-06** | **Evolución futura de acceso directo para clientes sin alcance definido** | `CL01.04.01 §3.2` | Exponer partes de una aplicación pensada inicialmente para red/uso interno sin fronteras claras de autenticación y autorización abriría riesgos de seguridad y privacidad. | No exponer vistas internas; tratar el acceso externo de clientes como capacidad futura separada cuando se especifique su alcance. |

## 11.2 Deuda técnica y documental observada en el estado actual

1. **Concentración de responsabilidades en vistas del Cotizador actual (`Confirmado` en `CL01.01.01 §3`):**
   - La pantalla principal de cotización (`views/pages/quote.py` y auxiliares) concentra captura, validaciones de estado de sesión, orquestación de cálculo y llamadas a persistencia, lo cual dificultará reutilizar reglas si más áreas o interfaces interactúan con el dominio.
2. **Modelos preliminares sin flujo funcional completo (`Confirmado` en `CL01.01.01 §3`):**
   - En `models/` existen contratos iniciales (`Order`, `Payment`, `User`) anteriores o parciales respecto a las especificaciones vigentes (`specs/pedidos/spec.md`, donde `Orden` ya no es entidad obligatoria). Antes de implementar nuevas fases convendrá alinear esos contratos con las specs vigentes (previa autorización explícita para tocar código).
3. **Reglas operativas finas aún abiertas (`Pendiente`):**
   - Matriz cerrada de roles, permisos por área y límites para otorgar permisos adicionales (`CL01.04.01 §3.5`).
   - Momento exacto de descontar consumibles en Almacén (al asignar, iniciar o terminar pedido) y manejo de sobrantes (`CL01.02.01 §6.1.14`).
   - Canal concreto de aviso interno cuando Producción marca un pedido `Listo para entregar` o cuando salta una alerta de stock mínimo (`001-finanzas-ventas`, `EVALUACION_CAPACIDADES_NEGOCIO`).
   - Porcentaje mínimo de anticipo, criterio de prorrateo de fletes, turnos semilla de operadores y formato exacto de exportación para el contador externo.

## Trazabilidad de fuentes

- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§3)
- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) (§6.1.14, §6.2.10)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§3.5, §4.2, §6, §7)
- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)

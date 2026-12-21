# 12. Glosario

**Estado del apartado:** Disponible (reúne términos del negocio de bordados y vocabulario arquitectónico empleado en el proyecto).

## 12.1 Términos del dominio (negocio de bordados)

| Término | Definición vigente en el proyecto |
|---|---|
| **Archivo editable maestro (`.emb` u homólogo)** | Archivo fuente de diseño de bordado que conserva objetos, densidades y propiedades editables. Activo restringido al área de Diseño y Ponchado / Dirección. |
| **Archivo de máquina (`.dst`, `.pes` u homólogo)** | Archivo compilado de coordenadas de puntadas que lee directamente la máquina bordadora en Producción. |
| **Artículo comercial** | Prenda o producto comercializable sobre el cual se realiza el bordado o venta (gorra, playera polo, camisa, filipina, chamarra, parche). |
| **Asignación (Almacén)** | Compromiso de una cantidad de artículos o materiales para un `Pedido` específico; reduce el inventario disponible (distinto de *Reserva*). |
| **Bastidor (*hoop*)** | Aro o marco que tensa y sujeta la prenda junto con el pellón en la máquina bordadora; su medida condiciona el área máxima bordable. |
| **Bordado de prueba (*muestra física / sew-out*)** | Ejecución previa de un diseño en retazo o prenda para validar calidad y obtener aprobación opcional del cliente antes de bordar todo el lote. |
| **Cotización** | Propuesta comercial emitida a un cliente con uno o varios conceptos, cantidades, precios e IVA, resguardando el *snapshot* de costos vigente al crearse. |
| **Diseño derivado (variante)** | Adaptación de un diseño base (por ejemplo, ajuste de tamaño o densidad para gorra frente a camisa) que mantiene referencia al diseño original sin sobrescribirlo. |
| **Diseño y Ponchado** | Área organizacional única responsable tanto de administrar el catálogo de diseños como de digitalizar, probar y corregir archivos de ponchado. |
| **Hoja técnica ("receta de máquina")** | Ficha operativa de un diseño que indica secuencia de colores/códigos de hilo por aguja, pellón sugerido, bastidor y ubicación exacta en la prenda. |
| **Landed Cost (costo puesto en taller)** | Costo unitario real de adquisición de un artículo o insumo tras sumar y prorratear gastos asociados de flete o paquetería. |
| **Material consumible** | Insumo que se consume durante el proceso de bordado (conos de hilo superior, hilo de bobina, pellón recortable/desgarrable/soluble, agujas). |
| **Merma productiva (*Scrap*)** | Prenda dañada o material desperdiciado durante la ejecución en máquina, registrado contra el pedido para control de rentabilidad y reposición. |
| **Orden** | *Término conceptual histórico* usado en diagnósticos iniciales para agrupar pedidos de una cotización. Según `specs/pedidos/spec.md`, **no** es una entidad técnica obligatoria; el trabajo se gestiona directamente mediante `Pedidos`. |
| **Pedido** | Unidad individual de trabajo aprobada derivada manualmente de una cotización aceptada; contiene un único diseño, cantidad, *snapshot* y ciclo de estados (`Pendiente`, `En producción`, `Listo para entregar`, `Entregado`, `Cancelado`). |
| **Pellón (*backing / stabilizer*)** | Material de soporte colocado detrás (o encima) de la tela para dar estabilidad a las puntadas y evitar fruncidos. |
| **Ponchado (digitalización)** | Proceso técnico especializado de traducir una imagen o logotipo a instrucciones de puntadas, densidades, compensaciones y cortes de hilo para la bordadora. |
| **Reserva (Almacén)** | Apartado temporal de artículos para un cliente con vigencia configurable y liberación en caso de vencimiento o cancelación (distinto de *Asignación*). |
| **Snapshot** | Copia inmutable de los costos, precios y parámetros vigentes guardada dentro de una cotización o pedido para que cambios futuros de tarifas no alteren registros históricos. |
| **Three-Way Match (verificación triple)** | Comprobación previa al pago a un proveedor que cruza tres datos: lo solicitado en `Compras`, lo físicamente recibido en `Almacén` y lo cobrado en la factura. |
| **Ventas** | Departamento físico / actor organizacional del negocio que atiende clientes, cotiza, recibe cobros y coordina entregas; **no** es una entidad de datos ni un módulo de software. |

---

## 12.2 Términos arquitectónicos y metodológicos del curso

| Término | Definición aplicada |
|---|---|
| **ADR (*Architecture Decision Record*)** | Registro breve de una decisión arquitectónica compuesto por *Título, Contexto, Decisión* y *Consecuencias* (`CL01.05.01`). |
| **Brecha documental** | Capacidad identificada en sistemas de referencia o en la operación que no aparece explícitamente en la documentación del proyecto (no prueba por sí sola ausencia en código). |
| **Cambio local / no local / arquitectónico** | Alcance de propagación de una modificación: confinada a un elemento (*local*), extendida a varios manteniendo el enfoque (*no local*) o que altera estructuras e interacciones fundamentales (*arquitectónico*, `CL01.05.01`). |
| **Preocupación (*Concern*)** | Interés, necesidad o temor relevante de un *stakeholder* respecto al sistema (aún no equivale a un requisito de calidad medible, `CL01.04.01`). |
| **Regla funcional vs. Decisión arquitectónica** | Una regla funcional define qué debe hacer el negocio (ej. asociar pagos por pedido); una decisión arquitectónica determina estructuras, coordinación, datos, recursos, mapeo, tiempo de vinculación o tecnologías (`CL01.05.01`). |
| **Stakeholder (Participante)** | Persona, área u organización interna o externa con interés en el sistema o afectada por él (`CL01.04.01`). |
| **Tiempo de vinculación (*Binding time*)** | Momento y mecanismo mediante el cual se fija una variación en el sistema (en compilación, al iniciar el proceso mediante configuración o en ejecución, `CL01.05.01`). |
| **Modelo de dominio / diseño / código** | Tres objetos distintos (`CL03.01.01`): *dominio* (reglas del negocio sin tecnología), *diseño* (estructura propuesta de software) y *código* (lo que realmente existe en una versión del repo). |
| **Vista arquitectónica** | Selección enfocada de un modelo para responder una pregunta concreta de una audiencia determinada; nunca se interpreta como todo el sistema (`CL03.01.01`). |
| **Designación y refinamiento** | Correspondencia sin obligación 1 a 1 entre conceptos de dominio, elementos de diseño y estructuras de código (`CL03.01.01`). |
| **Invariante / precondición / postcondición** | Reglas encapsuladas que protegen la integridad de un concepto: *invariante* (siempre cierta), *precondición* (antes de operar) y *postcondición* (después de operar) (`CL03.02.01`). |

## Trazabilidad de fuentes

- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/M01/CL01.01.01_CONCEPTO_Y_PROPOSITO.md)
- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/M01/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md)
- [CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md](../diagnostico/M01/CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/M01/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md)
- [CL01.05.01_DECISIONES_ARQUITECTONICAS.md](../diagnostico/M01/CL01.05.01_DECISIONES_ARQUITECTONICAS.md)
- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md), [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)

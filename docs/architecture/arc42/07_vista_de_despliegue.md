# 7. Vista de despliegue

**Estado del apartado:** Sin evidencia para el sistema objetivo (se registra únicamente lo observado en el sistema actual local y los asuntos que deberán resolverse en clases posteriores de la ruta curricular).

## 7.1 Situación actual observada (`Confirmado` por inspección estática del repositorio)

En el estado actual del repositorio (`Cotizador de bordados`), el software está preparado para ejecutarse en un único nodo local:

```mermaid
flowchart LR
    subgraph Host["Equipo local (proceso único)"]
        ST["Servidor Streamlit (cotizador_bordados.py)"]
        DB[("SQLite local (cotizaciones.db)")]
        FS[("Sistema de archivos local (imágenes y exportaciones PDF/CSV)")]
        ST <--> DB
        ST <--> FS
    end
    BR["Navegador web (localhost)"] <--> ST
```

**Límite de la evidencia (`CL01.01.01 §3`, `CL01.04.01 §4.3`):**
- La inspección estática del código no demuestra cómo se ejecuta hoy en producción en el taller, cuántas personas acceden simultáneamente, dónde residen los respaldos ni cómo se recuperaría ante fallos.
- El equipo personal del desarrollador registrado en `CL01.04.01` (Ryzen 9 9900X, RTX 5070, 64 GB RAM, Windows 11 Pro + WSL 2) constituye el **entorno de desarrollo**, no un nodo de despliegue productivo aprobado.

## 7.2 Situación objetivo (`Sin evidencia / Pendiente`)

Para el sistema integral objetivo —donde participarán usuarios internos de Ventas, Diseño y Ponchado, Producción, Almacén, Compras, Administración/Finanzas y Dirección— **aún no se han tomado decisiones de despliegue**. Permanecen expresamente **Pendientes**:

1. **Topología de ejecución:** si operará en servidor local dentro del taller (red LAN), en nube privada/VPS o en esquema híbrido.
2. **Dispositivos cliente:** uso desde computadoras de escritorio/mostrador, tabletas en piso de bordadoras y posible consulta desde celular por Dirección o Ventas.
3. **Almacenamiento y respaldo de archivos pesados/críticos:** dónde se alojarán y respaldarán la base de datos y el repositorio de archivos editables (`.emb`) y de máquina (`.dst`) junto con evidencias fotográficas de muestras.
4. **Conectividad y tolerancia a cortes de internet:** si el taller requiere seguir operando localmente en caso de caída del proveedor de internet.
5. **Evolución futura de acceso externo:** implicaciones de red y seguridad en caso de habilitar en el futuro acceso directo para clientes (`CL01.04.01 §3.2`).

> **Regla de control:** no se inferirán contenedores, proveedores cloud, motores de base de datos cliente-servidor ni topologías de red hasta cubrir las clases curriculares correspondientes.

## Trazabilidad de fuentes

- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md) (§2 fila 7)
- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/M01/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§3)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/M01/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§4.3)

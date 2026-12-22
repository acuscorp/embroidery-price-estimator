# 7. Vista de despliegue

**Estado del apartado:** Actualizado con `ADR-01`, `ADR-03` (aprobados) y `ADR-06`, `ADR-07`, `ADR-08` (**`Propuesto / Por reconfirmar al cerrar diseño M04–M06`**, 2026-12-22). Separa **7.1 la situación actual local** y **7.2 la topología objetivo propuesta**.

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

## 7.2 Situación objetivo propuesta (`ADR-01`, `ADR-03` aprobados; `ADR-06`–`ADR-08` por reconfirmar tras M04–M06)

Para el sistema integral objetivo (`2–5` usuarios simultáneos en PC y celular, `1` desarrollador principal), se aprobó un **monolito modular web centralizado en nube ligera (VPS o PaaS)** con HTTPS y respaldos diarios automáticos:

```mermaid
flowchart LR
    PC["PC (mostrador / taller / admin)"] -->|HTTPS| WEB
    MOV["Celular (consulta y operación en piso)"] -->|HTTPS| WEB

    subgraph Cloud["Servidor / nube ligera (VPS o PaaS)"]
        WEB["Frontend web adaptable (responsive)"] -->|API / Auth| API["Backend Python (ej. FastAPI)<br/>Servicios, permisos ADR-05, bitácora ADR-04"]
        API <--> PG[("PostgreSQL (ADR-06)<br/>Datos vivos, snapshots, eventos")]
        API <--> FS[("Almacenamiento separado (ADR-03)<br/>.emb restringido | .dst operativo | imágenes")]
        BK["Respaldo diario automático (ADR-08)<br/>RPO 24 h / RTO mismo día"] --- PG
        BK --- FS
    end
```

### Decisiones operativas clave de despliegue
1. **Acceso unificado PC + celular (`ADR-01`, `ADR-07`):** una sola aplicación desplegada accesible por HTTPS desde el taller y remotamente.
2. **Persistencia (`ADR-06`):** **PostgreSQL** como base de datos objetivo (migrando e importando datos desde `cotizaciones.db` SQLite).
3. **Archivos binarios (`ADR-03`):** metadatos en PostgreSQL y archivos físicos separados por nivel de acceso (`.emb` restringido vs. `.dst` operativo vs. imágenes `.png`/`.jpg` máx. `5 MB`, `3` por línea).
4. **Respaldos y recuperación (`ADR-08`, `R-04`):** copia diaria automática coordinada de PostgreSQL y almacenamiento de archivos (**RPO = 24 h**, **RTO = mismo día**). Queda **pendiente ejecutar un ensayo real de restauración** antes de operar en producción.
5. **Proveedor concreto:** queda pendiente elegir el proveedor específico de VPS/PaaS y el framework exacto del frontend web.

## Trazabilidad de fuentes

- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md) (§2 fila 7)
- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/M01/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§3)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/M01/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§4.3)

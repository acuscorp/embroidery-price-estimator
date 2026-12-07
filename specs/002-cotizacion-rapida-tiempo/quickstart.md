# Quickstart & Validation Guide: Cotización rápida por tiempo y completado de costo real

## Prerrequisitos
- Entorno virtual Python del repositorio (`.venv/bin/python`) con dependencias de `requirements.txt` (`streamlit`, `pandas`, `Pillow`).

## 1. Ejecutar suite automatizada (unitaria + E2E de interfaz)
```bash
.venv/bin/python -m unittest discover -s tests -v
```
Resultado esperado: todas las pruebas existentes y las nuevas pruebas de tramos por tiempo, aislamiento por diseño individual, privacidad de PDF para cliente y completado diferido de costo real pasan (`OK`) sin errores ni advertencias de base de datos.

## 2. Validar flujo interactivo en la aplicación
```bash
.venv/bin/streamlit run cotizador_bordados.py
```

### Escenario A — Cotización Rápida (por tiempo) en menos de 1 minuto
1. En **Cotizador**, seleccionar modalidad **Cotización Rápida (por tiempo)**.
2. Capturar cliente, seleccionar o crear subcategoría (ej. `General`), nombre del diseño, medidas (`130 × 125 mm`), `10` piezas y tiempo de corrida (`0:10:00`).
3. Verificar que aplica la tarifa manual inicial de `$4.50/min` del tramo `2–11` piezas y marca **`Costo real: Pendiente`**.
4. Guardar cotización y descargar **PDF para cliente**: comprobar que solo muestra precios de venta y medidas, sin costos ni tarifas por minuto.

### Escenario B — Completar Costo Real respetando el precio al cliente
1. Con la Cotización Rápida abierta (o cargándola desde **Historial de cotizaciones**, donde aparece como `Rápida` / `Pendiente`), activar **Completar datos de costo real (respetando precio al cliente)**.
2. Capturar cabezales, minutos de preparación, metros de hilo superior/bobina y corte de pellón.
3. Confirmar actualización: comprobar que el **`TOTAL COTIZADO` del cliente no cambia (`$0.00` de variación)**, que ahora se muestran internamente `Tu Costo Real (Equilibrio)` y `Utilidad libre real`, y que en Historial y PDF interno cambia a **`Costo real: Completo`**.

### Escenario C — Cotización Detallada directa
1. Hacer clic en **Nueva cotización**, elegir **Cotización Detallada**, capturar parámetros completos y guardar: comprobar que queda desde el inicio con **`Costo real: Completo`**.

# Simulación de la gestión dinámica de liquidez intradiaria del Banco Ciudad

Trabajo práctico final de Simulación (UTN-FRBA, 2.º cuatrimestre 2026).

**Integrantes:** Emilio Nicolas Caccia Campaner · Gabriel Nicolas López · Lautaro Matias Romero Galvan · Luca Vallazza

El trabajo simula, con la metodología Evento a Evento, una cuenta de liquidación en pesos que recibe ingresos
interbancarios y debe pagar obligaciones con vencimiento. Se comparan 30 políticas de liquidez inicial, reserva,
fondeo, prioridad de pagos y revisión, y se elige la de menor costo total entre las que mantienen bajos los pagos
fuera de plazo.

## Datos

Los 5.919 movimientos (60 jornadas) y las 600 muestras de demora de acreditación provienen de registros de
operaciones del Banco Ciudad, anonimizados antes de su uso. Las tasas, límites, plazos y políticas evaluadas son
supuestos del trabajo, no condiciones reales del banco.

## Estructura

| Carpeta | Contenido |
|---|---|
| `Datos/` | `movimientos.csv`, `demoras_fondeo.csv`, `resumen_jornadas.csv` y los archivos procesados (`procesados_liquidez/`) |
| `Codigo/` | Notebooks `01` a `03` (procesamiento, ajuste de FDP y modelo) y el script `04` que genera los gráficos de la presentación |
| `Resultados_Liquidez/` | Salidas del notebook 03: piloto, confirmación, comparaciones pareadas, sensibilidad, estrés y trazas |
| `Documentos/` | Análisis previo, paper final y análisis de sensibilidad |
| `Presentacion/` | Presentación, guion oral y gráficos (`graficos/`) |

## Cómo reproducir

1. Ejecutar en orden, en Google Colab o localmente:
   - `Codigo/01_Extraccion_y_Procesamiento.ipynb`
   - `Codigo/02_Ajuste_y_Validacion_FDP.ipynb`
   - `Codigo/03_Modelo_de_Simulacion.ipynb`

   En Colab, los notebooks montan el Drive y usan la carpeta `Colab Notebooks/TP-Final`. Localmente, toman la raíz
   del repositorio o la variable de entorno `TP_LIQUIDEZ_ROOT`.
2. Generar los gráficos de la presentación (requiere `numpy`, `pandas`, `scipy` y `matplotlib`):

   ```bash
   python Codigo/04_Graficos_Presentacion.py
   ```

   Los gráficos usan Calibri si está instalada; si no, Carlito (misma métrica) o la fuente por defecto. Con
   `TP_FUENTES=<carpeta>` se pueden registrar fuentes `.ttf` adicionales.

La semilla base es `20261207`. La jornada ilustrativa de la presentación usa `SEED+2` (sección 7 del notebook 03).

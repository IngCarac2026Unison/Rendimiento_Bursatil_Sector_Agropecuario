# Diccionario de datos: precio internacional de granos mensual

**Archivo:** `data/processed/precio_internacional_granos_mensual.csv`  
**Fuentes:** Banco Mundial, [Commodity Price Data (The Pink Sheet)](https://www.worldbank.org/en/research/commodity-markets), precios mensuales nominales en dólares; tipo de cambio USD/MXN de Yahoo Finance (ticker `MXN=X`)  
**Periodo:** enero de 2013 al último mes publicado por el Banco Mundial (octubre de 2026 en la descarga actual)  
**Unidad de observación:** un mes y un producto.

| Columna | Tipo | Descripción |
|---|---|---|
| `fecha` | fecha | Primer día del mes. |
| `producto` | texto | `maiz`, `trigo` o `arroz`. |
| `usd_t` | decimal | Precio promedio mensual en dólares por tonelada métrica. |
| `usd_mxn` | decimal | Promedio de los cierres diarios del mes del tipo de cambio (pesos por dólar). |
| `mxn_kg` | decimal | Precio en pesos por kilogramo: `usd_t * usd_mxn / 1000`. |

## Series de origen

| `producto` | Serie del Pink Sheet | Descripción |
|---|---|---|
| `maiz` | Maize | Maíz amarillo US No. 2, FOB Golfo de México. |
| `trigo` | Wheat, US HRW | Trigo duro rojo de invierno de EE. UU., FOB Golfo de México. |
| `arroz` | Rice, Thai 5% | Arroz tailandés con 5 % de grano quebrado. |

## Notas

- Precios nominales (sin deflactar) y de exportación en puerto de EE. UU. o Tailandia: no incluyen flete a México, aranceles ni diferencial de calidad. El maíz es amarillo, mientras que el maíz de consumo humano en México es principalmente blanco.
- El Pink Sheet marca las fechas como `2013M01`; el procesamiento las convierte al primer día del mes. Solo se conservan los meses con precio y tipo de cambio.
- El tipo de cambio es de mercado (referencia de Yahoo Finance), no el FIX del Banco de México.
- El archivo original se guarda en `data/raw/PinkSheet/` y el tipo de cambio diario en `data/raw/TipoCambioYahoo/`, ambos con su archivo `.txt` de metadatos.

El procesamiento y la validación comprueban que no se repita `fecha`–`producto`, que los meses sean continuos desde enero de 2013, que no haya faltantes, que los tres productos estén presentes cada mes, que los valores estén en rangos plausibles y que `mxn_kg` sea consistente con `usd_t` y `usd_mxn`.

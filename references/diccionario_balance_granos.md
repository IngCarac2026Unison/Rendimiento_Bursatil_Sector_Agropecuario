# Diccionario de datos: balance anual de granos

**Archivo:** `data/processed/balance_granos_anual.csv`  
**Fuente:** USDA Foreign Agricultural Service, *Production, Supply and Distribution* (PSD), [descargas](https://apps.fas.usda.gov/psdonline/app/index.html#/app/downloads). Archivo `psd_grains_pulses_csv.zip`.  
**Periodo:** años de mercado 1990 a 2025. Se excluye 2026, que es proyección.  
**Unidad de observación:** un país, un cultivo y un año de mercado (`Market_Year`).  
**Filas:** 576 (16 pares país-cultivo × 36 años).

## Pares país-cultivo

| `pais` (fuente) | `pais_es` | `cultivo` (fuente) | `cultivo_es` |
|---|---|---|---|
| Mexico | México | Corn | Maíz |
| United States | Estados Unidos | Corn | Maíz |
| Brazil | Brasil | Corn | Maíz |
| Argentina | Argentina | Corn | Maíz |
| China | China | Corn | Maíz |
| China | China | Wheat | Trigo |
| China | China | Rice, Milled | Arroz molido |
| India | India | Wheat | Trigo |
| India | India | Rice, Milled | Arroz molido |
| Japan | Japón | Rice, Milled | Arroz molido |
| Thailand | Tailandia | Rice, Milled | Arroz molido |
| Vietnam | Vietnam | Rice, Milled | Arroz molido |
| Philippines | Filipinas | Rice, Milled | Arroz molido |
| Haiti | Haití | Rice, Milled | Arroz molido |
| Egypt | Egipto | Wheat | Trigo |
| Saudi Arabia | Arabia Saudita | Wheat | Trigo |

## Columnas

| Columna | Tipo | Unidad | Descripción |
|---|---|---|---|
| `pais` | texto | | Nombre del país en la fuente (inglés). |
| `pais_es` | texto | | Nombre del país en español. |
| `cultivo` | texto | | Nombre del cultivo en la fuente (inglés). |
| `cultivo_es` | texto | | Nombre del cultivo en español. |
| `anio` | entero | año | Año de mercado (`Market_Year`). Los balances de un año de mercado cubren la campaña de ese año, que puede no coincidir con el año calendario. |
| `produccion_kt` | decimal | miles de toneladas métricas | Producción (`Production`). |
| `consumo_kt` | decimal | miles de toneladas métricas | Consumo doméstico total (`Domestic Consumption`). Es el denominador de `autosuficiencia_pct`. |
| `consumo_forraje_kt` | decimal | miles de toneladas métricas | Consumo doméstico para forraje (`Feed Dom. Consumption`). Vacío en arroz. |
| `consumo_humano_industrial_kt` | decimal | miles de toneladas métricas | Consumo humano e industrial (`FSI Consumption`, *food, seed and industrial*). Vacío en arroz. |
| `importaciones_kt` | decimal | miles de toneladas métricas | Importaciones (`Imports`). |
| `exportaciones_kt` | decimal | miles de toneladas métricas | Exportaciones (`Exports`). |
| `inventario_final_kt` | decimal | miles de toneladas métricas | Inventario final (`Ending Stocks`). |
| `superficie_kha` | decimal | miles de hectáreas | Superficie cosechada (`Area Harvested`). |
| `rendimiento_t_ha` | decimal | toneladas métricas por hectárea | Rendimiento (`Yield`). |
| `autosuficiencia_pct` | decimal | % | Producción entre consumo (ver fórmulas). |
| `dependencia_importaciones_pct` | decimal | % | Importaciones sobre la oferta neta disponible (ver fórmulas). |
| `exportaciones_sobre_produccion_pct` | decimal | % | Exportaciones sobre producción (ver fórmulas). |

## Fórmulas de los indicadores

- **Autosuficiencia:** `autosuficiencia_pct = produccion_kt / consumo_kt × 100`. Un valor menor a 100 indica que el país produce menos de lo que consume. Los exportadores netos superan 100.
- **Dependencia de importaciones:** `dependencia_importaciones_pct = importaciones_kt / (produccion_kt + importaciones_kt − exportaciones_kt) × 100`. Es NaN si el denominador es menor o igual a cero.
- **Exportaciones sobre producción:** `exportaciones_sobre_produccion_pct = exportaciones_kt / produccion_kt × 100`. Es NaN si la producción es cero.

Los tres porcentajes se redondean a 2 decimales. Las cantidades se conservan con la precisión de la fuente.

## Notas

- La fuente publica una fila por país, cultivo, año, atributo y unidad. No hay valores repetidos en la clave (`pais`, `cultivo`, `anio`).
- En arroz, la fuente no reporta consumo forrajero ni consumo humano e industrial (FSI). Esas dos columnas quedan vacías para los seis pares de arroz (252 de 576 filas).
- Las cifras de cada año son estimaciones del USDA y se revisan con el tiempo. Los años recientes pueden cambiar en descargas posteriores.
- Las cantidades se reportan en miles de toneladas métricas (1000 MT), que equivalen a kilotoneladas.

Validación (`rendimiento_bachoco/quality/psd.py`): sin duplicados en (`pais`, `cultivo`, `anio`); los 16 pares presentes; cantidades y superficie mayores o iguales a cero; `autosuficiencia_pct` entre 0 y 1000; años 1990 a 2025. Si falta algún año de un par, se emite una advertencia.

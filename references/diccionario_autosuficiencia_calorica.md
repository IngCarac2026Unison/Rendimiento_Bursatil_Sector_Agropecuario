# Diccionario de datos: autosuficiencia calórica

**Archivos:**
- `data/processed/autosuficiencia_calorica_anual.csv`: un país y un año.
- `data/processed/calorias_por_alimento_mexico.csv`: un alimento de México y un año.
- `data/interim/FAOSTAT/fbs_filtrado.parquet`: registros de la fuente para los países y elementos usados, sin agregar.

**Fuente:** FAO, FAOSTAT, *Food Balance Sheets* (Normalized, todos los datos), [descargas](https://www.fao.org/faostat/en/#data/FBS). Archivo `FoodBalanceSheets_E_All_Data_(Normalized).zip`.
**Periodo:** años 2010 a 2023. Es el periodo que publica el archivo.
**Unidades:** kilocalorías por persona y día (kcal/persona/día); miles de toneladas (kt) para producción, comercio y suministro.

## Países

13 países. Japón no aparece en el archivo de FAOSTAT, por lo que no tiene filas.

| `pais` (fuente) | `pais_es` |
|---|---|
| Mexico | México |
| United States of America | Estados Unidos |
| Brazil | Brasil |
| Argentina | Argentina |
| China, mainland | China |
| India | India |
| Thailand | Tailandia |
| Viet Nam | Vietnam |
| Philippines | Filipinas |
| Haiti | Haití |
| Egypt | Egipto |
| Saudi Arabia | Arabia Saudita |
| Lebanon | Líbano |

## `autosuficiencia_calorica_anual.csv`

Filas: 182 (13 países × 14 años).

| Columna | Tipo | Unidad | Descripción |
|---|---|---|---|
| `pais` | texto | | Nombre del país en la fuente (inglés). |
| `pais_es` | texto | | Nombre del país en español. |
| `anio` | entero | año | Año del balance. |
| `kcal_totales` | decimal | kcal/persona/día | Suma de las kcal de todos los ítems individuales del balance. |
| `kcal_grand_total_fuente` | decimal | kcal/persona/día | Valor del agregado *Grand Total* de la fuente. Control de `kcal_totales`. |
| `autosuficiencia_calorica_pct` | decimal | % | Autosuficiencia calórica con cociente acotado a [0, 1] por ítem. Método principal. |
| `autosuficiencia_calorica_sin_acotar_pct` | decimal | % | Misma fórmula sin acotar el cociente. Puede superar 100 en exportadores netos. |
| `kcal_maiz` | decimal | kcal/persona/día | Kcal de *Maize and products* (maíz y derivados). |
| `pct_kcal_maiz` | decimal | % | `kcal_maiz` entre `kcal_totales`. |

## `calorias_por_alimento_mexico.csv`

Filas: 756 (54 alimentos × 14 años). Incluye los ítems individuales de México con al menos 2 kcal/persona/día en promedio de 2010 a 2023. Los nombres en español se asignan a mano en `ITEMS_MEXICO_ES` (`rendimiento_bachoco/sources/fbs.py`).

| Columna | Tipo | Unidad | Descripción |
|---|---|---|---|
| `anio` | entero | año | Año del balance. |
| `item` | texto | | Nombre del ítem en la fuente (inglés). |
| `item_es` | texto | | Nombre del ítem en español. |
| `kcal` | decimal | kcal/persona/día | Suministro de energía del ítem (*Food supply*). |
| `produccion_kt` | decimal | kt | Producción nacional (`Production`). Vacía en la fuente se toma como 0 (ver notas). |
| `suministro_kt` | decimal | kt | Suministro interno (`Domestic supply quantity`). |
| `importacion_kt` | decimal | kt | Importaciones (`Import quantity`). |
| `cobertura_pct` | decimal | % | `produccion_kt` entre `suministro_kt`, sin acotar. Vacía si el suministro es cero o negativo. |

## Fórmulas

Para cada país y año, sea *i* cada ítem individual con `suministro_kt` > 0, `k_i` sus kcal/persona/día y `p_i` su producción.

- **Cociente de autosuficiencia por ítem:** `r_i = p_i / s_i`, donde `s_i` es el suministro interno.
- **Autosuficiencia acotada (principal):** `autosuficiencia_calorica_pct = Σ k_i · min(max(r_i, 0), 1) / Σ k_i × 100`.
- **Sin acotar:** `autosuficiencia_calorica_sin_acotar_pct = Σ k_i · r_i / Σ k_i × 100`.

En ambas, la suma recorre solo los ítems con `s_i` > 0. Esos ítems forman el numerador y el denominador.

## Decisiones de cálculo

- **Ítems individuales y agregados.** Los códigos de la fuente menores a 2900 son ítems individuales. La suma de estos reproduce el *Grand Total* con una diferencia máxima de 0.004 % en todos los países y años. Los códigos 2901 y mayores son agregados y se excluyen del cálculo. Son: Grand Total (2901), Vegetal Products (2903), Cereals - Excluding Beer (2905), Starchy Roots (2907), Sugar Crops (2908), Sugar & Sweeteners (2909), Pulses (2911), Treenuts (2912), Oilcrops (2913), Vegetable Oils (2914), Vegetables (2918), Fruits - Excluding Wine (2919), Stimulants (2922), Spices (2923), Alcoholic Beverages (2924), Miscellaneous (2928), Animal Products (2941), Meat (2943), Offals (2945), Animal fats (2946), Milk - Excluding Butter (2948), Eggs (2949), Fish, Seafood (2960) y Aquatic Products, Other (2961).
- **Suministro interno ≤ 0.** Los ítems con `s_i` ≤ 0 se excluyen del numerador y del denominador. Representan en promedio menos de 0.1 % de las kcal de cada país-año (máximo cerca de 1 %).
- **Acotar el cociente.** Un país que exporta más de lo que consume de un producto tiene `r_i` > 1. Sin acotar, ese excedente compensaría la falta de otro producto. Con el cociente acotado a [0, 1], cada ítem aporta como máximo sus kcal, y la autosuficiencia no supera 100 %. La versión sin acotar se conserva para ver el efecto del excedente.
- **Producción vacía.** La fuente deja vacía la producción de algunos ítems. Se toma como 0 cuando el suministro es positivo. Esta es una suposición: la fuente no distingue entre producción nula y no reportada. El peso de las kcal afectadas varía por país. En promedio sobre 2010–2023 es de 0.03 % en México y menor a 2 % en la mayoría de los países. Es alto en Arabia Saudita (cerca de 27 %), Haití (cerca de 19 %), Líbano (cerca de 11 %) y Filipinas (cerca de 9 %). En esos países la autosuficiencia puede estar subestimada si la producción omitida era positiva.
- **Alimento para animales.** El filtrado no incluye el elemento de alimento para animales (*feed*). La autosuficiencia de carnes, lácteos y huevo se calcula con la producción del propio producto y no descuenta el forraje importado.

## Comparación con el método oficial de Japón

Japón publica una tasa de autosuficiencia alimentaria en kcal, que pondera la producción nacional por la energía de cada alimento. Es el mismo principio que aquí: la energía es el peso común de productos distintos. La diferencia principal es que el método japonés considera los productos pecuarios según la parte de su alimento para animales que es de origen nacional; este cálculo no hace ese ajuste. Por eso los resultados son comparables en concepto, no en cifras. Este diccionario no usa cifras del método japonés.

## Validación (`rendimiento_bachoco/quality/fbs.py`)

- 13 países presentes en el archivo y sin duplicados en (`pais`, `anio`).
- `kcal_totales` dentro de ±3 % de `kcal_grand_total_fuente`.
- `autosuficiencia_calorica_pct` y `pct_kcal_maiz` entre 0 y 100.
- Años 2010 a 2023. Si falta algún año de un país, se emite una advertencia.

## Notas

- Los balances de la FAO son estimaciones. Las cifras de años recientes pueden cambiar en descargas posteriores.
- La autosuficiencia mide producción frente a suministro interno, no frente a consumo final. Las kcal son las del suministro, no las ingeridas.
- Los ítems de México se listan con su nombre de la fuente. Los nombres en español son traducciones directas; no son la clasificación oficial mexicana.

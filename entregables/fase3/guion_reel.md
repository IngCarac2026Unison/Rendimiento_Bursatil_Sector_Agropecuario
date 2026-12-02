# Guion de reel: el maíz, de la parcela al plato

Reel de Instagram, vertical 9:16, **45 a 50 segundos**. Basado en la historia 3, "Maíz: lo que sembramos, lo que comemos y lo que perdemos" ([artículo](historia3.html), [guion de la presentación](guion_historia3.md)). Las cifras se toman tal como aparecen en el artículo y en las figuras del repositorio.

## Figuras que se usan

| # | Figura | Qué muestra | Por qué esta |
|---|---|---|---|
| A | [`historia2_mazorca_comparada.png`](../../reports/figures/historia2_mazorca_comparada.png) | Dos mazorcas: el país producía 92.5 % del maíz que consumía en 1990 y 48.8 % en 2025 | Es la imagen de apertura del artículo y se entiende sin leer |
| B | [`historia3_tortilla_cadena_barras.png`](../../reports/figures/historia3_tortilla_cadena_barras.png) | Dos barras apiladas al 100 %, una por año: el kilo de tortilla partido en productor, margen mayorista y tortillería y resto, en 2018 ($15.00) y en 2025 ($24.46), con pesos y porcentaje en cada tramo | Lleva la historia del grano al precio que paga el consumidor. Sustituye a la versión de pastel (`historia1_tortilla_cadena_comparadas.png`) porque las longitudes se comparan mejor que los ángulos |
| B′ (opción) | [`historia3_tortilla_cadena_columnas.png`](../../reports/figures/historia3_tortilla_cadena_columnas.png) | La misma información que B en dos columnas verticales al 100 %, con el productor abajo | Alternativa a B. Su formato vertical aprovecha mejor la pantalla 9:16 y necesita menos recorrido de cámara. Usar B o B′, no las dos |
| C | [`historia3_circulo.png`](../../reports/figures/historia3_circulo.png) | Los cinco pasos del ciclo, cada uno con su cifra | Resume la historia 3 en una sola imagen |
| C′ (opción) | [`historia3_circulo_reel.png`](../../reports/figures/historia3_circulo_reel.png) | Los mismos cinco pasos que C, con títulos en lenguaje llano y sin texto al centro: **El maíz se paga más barato** ($5.18 por kilo en 2025, 20 % menos que en 2022) · **Ingreso baja** (en riego, por cada $100 de costo regresaban $111 en 2023 y $80 en 2025) · **La parcela casi no crece** (se siembra 1.5 % más que en 1990; 3.7 t por hectárea, contra 11.7 t en EE. UU.) · **Suben importaciones** (de 16.7 millones de toneladas en 2018 a 26.2 millones en 2025) · **El extranjero lidera el precio** (de 2022 a 2025, el precio internacional bajó 39 % y el del productor 20 %). Conserva las cifras de C; la última caja deja de citar Chicago y compara las dos caídas de precio | Alternativa a C pensada para el reel: se lee de un vistazo y el centro vacío no afirma que el ciclo se repita, cosa que los datos no muestran (solo hay una bajada, 2022–2025). Usar C o C′, no las dos |

A, B, C y C′ son horizontales. En el formato vertical se puede hacer un recorrido de cámara: en A, de la mazorca de 1990 a la de 2025; en B, de la barra de 2018 a la de 2025, siguiendo la línea punteada del corte del productor; en C (o C′), de un paso al siguiente siguiendo las flechas. B′ es vertical: cabe casi completa en pantalla, y basta un acercamiento a las dos columnas verdes de abajo.

## Recursos

| Recurso | Qué muestra | Uso |
|---|---|---|
| [`historia2_mazorca_animada.gif`](../../reports/figures/historia2_mazorca_animada.gif) | Una sola mazorca animada, con un cuadro por año de 1990 a 2025 (36 cuadros, 0.5 s cada uno, 18 s en total). Los granos dorados son el porcentaje del consumo cubierto con producción nacional, y en cada cuadro aparecen el año y el porcentaje | Alternativa animada a la figura A para el bloque de 4–12 s. Se genera con `python -m rendimiento_bachoco.historia2` |

## Guion por tiempos

| Tiempo | Voz en off | En pantalla |
|---|---|---|
| 0–4 s | Uno de cada dos granos de maíz que se consumen en México viene de fuera. | Texto grande: **1 de cada 2 granos** |
| 4–12 s | En 1990, el país producía 92.5 % del maíz que consumía. En 2025, 48.8 %. | **Figura A.** Recorrido de la mazorca de 1990 a la de 2025 |
| 12–17 s | 77 % del aumento del consumo desde 1990 fue forraje: maíz para aves, cerdos y ganado. | Figura A de fondo. Texto: **77 % del aumento: forraje** · **El maíz aporta 31 % de las calorías que comemos** |
| 17–25 s | Del precio de un kilo de tortilla, al productor le tocaba 26 % en 2018. En 2025, 21 %. | **Figura B** (o **B′**). Acercamiento al tramo verde (productor) de cada año: se acorta de 26 % a 21 % |
| 25–31 s | Entre 2023 y 2025, el precio al productor bajó 17 %. La tortilla subió 5 %. | Figura B (o B′) de fondo. Texto: **Productor −17 %** · **Tortilla +5 %** (2023–2025, pesos corrientes) |
| 31–44 s | Las cifras se encadenan: el maíz se paga más barato; el ingreso baja: en riego, por cada 100 pesos de costo regresaban 111 en 2023 y 80 en 2025; la parcela casi no crece; suben las importaciones; y el precio internacional va adelante: el del productor lo sigue. | **Figura C** (o **C′**). La cámara sigue las flechas, una caja por frase. En C′, al llegar a la última caja se ve la comparación: internacional −39 %, productor −20 % |
| 44–47 s | Son asociaciones entre los datos, no causas probadas. | Figura C completa, con el centro "Un ciclo que se repite" (o C′ completa, con el centro vacío) |
| 47–50 s | Del campo a la tortilla, y de regreso al campo. | Cierre: título del proyecto y fuentes (ver abajo) |

## Voz en off corrida (para lectura)

> Uno de cada dos granos de maíz que se consumen en México viene de fuera.
>
> En 1990, el país producía 92.5 % del maíz que consumía. En 2025, 48.8 %.
>
> 77 % del aumento del consumo desde 1990 fue forraje: maíz para aves, cerdos y ganado.
>
> Del precio de un kilo de tortilla, al productor le tocaba 26 % en 2018. En 2025, 21 %.
>
> Entre 2023 y 2025, el precio al productor bajó 17 %. La tortilla subió 5 %.
>
> Las cifras se encadenan: el maíz se paga más barato; el ingreso baja: en riego, por cada 100 pesos de costo regresaban 111 en 2023 y 80 en 2025; la parcela casi no crece; suben las importaciones; y el precio internacional va adelante: el del productor lo sigue.
>
> Son asociaciones entre los datos, no causas probadas.
>
> Del campo a la tortilla, y de regreso al campo.

Unas 150 palabras escritas; con las cifras leídas en voz alta, de 50 a 55 segundos a ritmo de narración normal. Para quedar en 45 a 50 segundos, el bloque de 12–17 s puede ir solo como texto en pantalla, sin voz.

## Notas en pantalla (letra chica)

- Autosuficiencia = producción / consumo. USDA PSD, 1990–2025.
- Precios de productor y tortilla en pesos corrientes. SNIIM y PROFECO, 2018–2025.
- Precio internacional: maíz amarillo de EE. UU., puerto del Golfo de México (Banco Mundial), en pesos.
- En la figura B (o B′), cada barra o columna es el 100 % del precio del kilo de ese año; el kilo pasó de $15.00 (2018) a $24.46 (2025).
- Costo de FIRA de 2026 (unos 52 000 pesos por hectárea de riego), usado como referencia para todos los años.
- Ingreso por hectárea = precio al productor × rendimiento de riego (DGSIAP). Es ingreso bruto: no descuenta apoyos ni pérdidas.
- Superficie y rendimiento frente a 1990 y frente a EE. UU.: USDA PSD.
- Calorías: FAOSTAT, 2023.

## Fuentes para el cierre o la descripción

USDA FAS (PSD) · FAOSTAT · SIAP (DGSIAP) · SNIIM · PROFECO · FIRA · INEGI. Equipo IngCarac2026Unison, Maestría en Ciencia de Datos, Universidad de Sonora.

## Criterios del guion

- Solo cifras que ya están en el artículo de la historia 3 y en las figuras del repositorio.
- Describe lo que muestran los datos. No da recomendaciones, no juzga a ningún actor y no atribuye causas a decisiones de gobierno, tratados ni empresas.
- Se omiten temas que el artículo trata pero que piden contexto político para entenderse (el panel del T-MEC, las protestas de productores, la resolución sobre Gruma y la comparación con otros países).

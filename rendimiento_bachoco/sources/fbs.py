from datetime import UTC, datetime
from pathlib import Path
import zipfile

from loguru import logger
import pandas as pd
import requests

FBS_URL = "https://bulks-faostat.fao.org/production/FoodBalanceSheets_E_All_Data_(Normalized).zip"
FBS_PAGE_URL = "https://www.fao.org/faostat/en/#data/FBS"
FBS_ZIP_NAME = "FoodBalanceSheets_E_All_Data_(Normalized).zip"


def download_fbs(output_dir: Path) -> None:
    logger.info("\tDescargando hojas de balance de alimentos de FAOSTAT...")

    output_path = output_dir / FBS_ZIP_NAME
    if output_path.exists():
        logger.info(f"Requerimiento FAOSTAT FBS previamente satisfecho: {output_path}")
        return

    response = requests.get(FBS_URL, timeout=600)
    response.raise_for_status()
    if not response.content.startswith(b"PK"):
        raise ValueError("FAOSTAT no devolvió un archivo zip válido.")

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)
    metadata = (
        "Fuente: FAO, FAOSTAT, Food Balance Sheets (Normalized, todos los datos)\n"
        f"Página: {FBS_PAGE_URL}\n"
        f"URL de descarga: {FBS_URL}\n"
        f"Fecha de descarga (UTC): {datetime.now(UTC).isoformat()}\n"
        "Unidad: toneladas (cantidades), kcal/persona/día (energía), "
        "kg/persona/año (suministro de alimentos)\n"
        "Frecuencia: Anual, desde 2010\n"
        "Contenido: Todos los países y todos los elementos del balance. Formato largo: "
        "una fila por país, artículo, elemento y año.\n"
        "Valores faltantes: Algunas combinaciones país-artículo-elemento no tienen fila.\n"
        f"Archivo de datos: {output_path.name}\n"
    )
    output_path.with_suffix(".txt").write_text(metadata, encoding="utf-8")

    logger.success(f"\tHojas de balance FAOSTAT guardadas en: {output_path}")


# Area (nombre en la fuente) -> nombre en español. Japón no aparece en el archivo de FAOSTAT.
PAISES_ES = {
    "Mexico": "México",
    "United States of America": "Estados Unidos",
    "Brazil": "Brasil",
    "Argentina": "Argentina",
    "China, mainland": "China",
    "India": "India",
    "Thailand": "Tailandia",
    "Viet Nam": "Vietnam",
    "Philippines": "Filipinas",
    "Haiti": "Haití",
    "Egypt": "Egipto",
    "Saudi Arabia": "Arabia Saudita",
    "Lebanon": "Líbano",
}

# Element de la fuente -> columna de salida.
ELEMENTOS = {
    "Food supply (kcal/capita/day)": "kcal",
    "Production": "produccion_kt",
    "Import quantity": "importacion_kt",
    "Export quantity": "exportacion_kt",
    "Domestic supply quantity": "suministro_kt",
    "Food supply quantity (kg/capita/yr)": "suministro_kg_hab_anio",
}

# Los códigos menores a 2900 son ítems individuales. Desde 2901 la fuente publica agregados
# (Grand Total, Vegetal Products, Animal Products, Cereals - Excluding Beer, etc.).
CODIGO_PRIMER_AGREGADO = 2900
CODIGO_GRAND_TOTAL = 2901
CODIGO_MAIZ = 2514

# Ítems individuales de México con al menos 2 kcal/persona/día en promedio (2010-2023).
ITEMS_MEXICO_ES = {
    2514: "Maíz y derivados",
    2542: "Azúcar (equivalente crudo)",
    2511: "Trigo y derivados",
    2848: "Leche (excepto mantequilla)",
    2571: "Aceite de soya",
    2734: "Carne de ave",
    2733: "Carne de cerdo",
    2577: "Aceite de palma",
    2543: "Otros edulcorantes",
    2656: "Cerveza",
    2546: "Frijol",
    2744: "Huevo",
    2731: "Carne de bovino",
    2625: "Otras frutas",
    2807: "Arroz y derivados",
    2737: "Grasas animales",
    2574: "Aceite de colza y mostaza",
    2605: "Otras hortalizas",
    2611: "Naranja y mandarina",
    2531: "Papa y derivados",
    2615: "Plátano",
    2552: "Cacahuate",
    2736: "Vísceras comestibles",
    2549: "Otras leguminosas",
    2520: "Otros cereales",
    2578: "Aceite de coco",
    2763: "Pescado pelágico",
    2551: "Nueces y derivados",
    2612: "Limón y lima",
    2575: "Aceite de algodón",
    2617: "Manzana",
    2601: "Tomate",
    2602: "Cebolla",
    2740: "Mantequilla y ghee",
    2658: "Bebidas alcohólicas (otras)",
    2645: "Otras especias",
    2573: "Aceite de girasol",
    2761: "Pescado de agua dulce",
    2582: "Aceite de germen de maíz",
    2618: "Piña",
    2586: "Otros aceites de oleaginosas",
    2732: "Carne de ovino y caprino",
    2641: "Pimienta de Jamaica",
    2516: "Avena",
    2620: "Uva",
    2580: "Aceite de oliva",
    2765: "Crustáceos",
    2534: "Otras raíces y tubérculos",
    2541: "Azúcar no centrifugada",
    2579: "Aceite de ajonjolí",
    2561: "Ajonjolí",
    2735: "Otras carnes",
    2762: "Pescado demersal",
    2745: "Miel",
}

_COLUMNAS_USADAS = ["Area", "Area Code", "Item Code", "Item", "Element", "Year", "Unit", "Value"]
_FILAS_POR_TROZO = 500_000


def _filtrar_trozos(archivo, codificacion: str) -> pd.DataFrame:
    trozos = pd.read_csv(
        archivo,
        usecols=_COLUMNAS_USADAS,
        encoding=codificacion,
        chunksize=_FILAS_POR_TROZO,
    )
    return pd.concat(
        [
            trozo.loc[trozo["Area"].isin(PAISES_ES) & trozo["Element"].isin(ELEMENTOS)]
            for trozo in trozos
        ],
        ignore_index=True,
    )


def _leer_filtrado(zip_path: Path) -> pd.DataFrame:
    """Lee el CSV dentro del zip en streaming, sin descomprimirlo a disco."""
    with zipfile.ZipFile(zip_path) as zf:
        nombre_csv = next(n for n in zf.namelist() if n.endswith("(Normalized).csv"))
        try:
            with zf.open(nombre_csv) as archivo:
                return _filtrar_trozos(archivo, "utf-8")
        except UnicodeDecodeError:
            with zf.open(nombre_csv) as archivo:
                return _filtrar_trozos(archivo, "latin-1")


def _redondear(df: pd.DataFrame, columnas: list[str], decimales: int = 2) -> pd.DataFrame:
    return df.assign(**{c: df[c].round(decimales) for c in columnas})


def _autosuficiencia(individuales: pd.DataFrame) -> pd.DataFrame:
    """Autosuficiencia calórica por país y año.

    Cada ítem pesa por sus kcal. El cociente producción / suministro interno se
    acota a [0, 1] por ítem (versión principal) o se deja sin acotar. Los ítems con
    suministro interno ≤ 0 se excluyen del numerador y del denominador.
    """
    con_suministro = individuales["suministro_kt"] > 0
    cociente = (individuales["produccion_kt"] / individuales["suministro_kt"]).where(
        con_suministro
    )
    kcal_con_suministro = individuales["kcal"].where(con_suministro)
    pesos = individuales.assign(
        denominador=kcal_con_suministro,
        numerador_acotado=kcal_con_suministro * cociente.clip(0, 1),
        numerador_sin_acotar=kcal_con_suministro * cociente,
    )
    sumas = pesos.groupby(["pais", "anio"])[
        ["kcal", "denominador", "numerador_acotado", "numerador_sin_acotar"]
    ].sum(min_count=1)
    return sumas.assign(
        kcal_totales=sumas["kcal"],
        autosuficiencia_calorica_pct=(
            sumas["numerador_acotado"] / sumas["denominador"].where(sumas["denominador"] > 0) * 100
        ),
        autosuficiencia_calorica_sin_acotar_pct=(
            sumas["numerador_sin_acotar"]
            / sumas["denominador"].where(sumas["denominador"] > 0)
            * 100
        ),
    ).reset_index()[
        [
            "pais",
            "anio",
            "kcal_totales",
            "autosuficiencia_calorica_pct",
            "autosuficiencia_calorica_sin_acotar_pct",
        ]
    ]


def process_fbs(
    raw_dir: Path,
    interim_path: Path,
    output_path: Path,
    mexico_output_path: Path,
) -> None:
    logger.info("Procesando hojas de balance de alimentos de FAOSTAT...")

    filtrado = _leer_filtrado(raw_dir / FBS_ZIP_NAME)
    faltantes = sorted(set(PAISES_ES) - set(filtrado["Area"]))
    if faltantes:
        logger.warning(f"\tPaíses sin datos en la fuente: {faltantes}")
    interim_path.parent.mkdir(parents=True, exist_ok=True)
    filtrado.to_parquet(interim_path, index=False)

    ancho = (
        filtrado.pivot(
            index=["Area", "Item Code", "Item", "Year"],
            columns="Element",
            values="Value",
        )
        .reindex(columns=list(ELEMENTOS))
        .rename(columns=ELEMENTOS)
        .reset_index()
        .rename(columns={"Area": "pais", "Year": "anio"})
    )
    # La fuente omite la producción cuando es cero.
    ancho["produccion_kt"] = ancho["produccion_kt"].fillna(0)

    individuales = ancho.loc[ancho["Item Code"] < CODIGO_PRIMER_AGREGADO]
    resumen = _autosuficiencia(individuales)

    grand_total = (
        ancho.loc[ancho["Item Code"] == CODIGO_GRAND_TOTAL]
        .groupby(["pais", "anio"])["kcal"]
        .sum(min_count=1)
        .rename("kcal_grand_total_fuente")
        .reset_index()
    )
    maiz = (
        ancho.loc[ancho["Item Code"] == CODIGO_MAIZ]
        .groupby(["pais", "anio"])["kcal"]
        .sum(min_count=1)
        .rename("kcal_maiz")
        .reset_index()
    )

    anual = resumen.merge(grand_total, on=["pais", "anio"], how="left").merge(
        maiz, on=["pais", "anio"], how="left"
    )
    anual = anual.assign(
        pais_es=anual["pais"].map(PAISES_ES),
        pct_kcal_maiz=anual["kcal_maiz"] / anual["kcal_totales"] * 100,
    )
    anual = _redondear(
        anual,
        [
            "kcal_totales",
            "kcal_grand_total_fuente",
            "autosuficiencia_calorica_pct",
            "autosuficiencia_calorica_sin_acotar_pct",
            "kcal_maiz",
            "pct_kcal_maiz",
        ],
    )
    anual = (
        anual[
            [
                "pais",
                "pais_es",
                "anio",
                "kcal_totales",
                "kcal_grand_total_fuente",
                "autosuficiencia_calorica_pct",
                "autosuficiencia_calorica_sin_acotar_pct",
                "kcal_maiz",
                "pct_kcal_maiz",
            ]
        ]
        .sort_values(["pais", "anio"])
        .reset_index(drop=True)
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    anual.to_csv(output_path, index=False)
    logger.success(f"Autosuficiencia calórica anual guardada en: {output_path}")

    mexico = individuales.loc[
        (individuales["pais"] == "Mexico") & individuales["Item Code"].isin(ITEMS_MEXICO_ES)
    ].assign(item_es=lambda d: d["Item Code"].map(ITEMS_MEXICO_ES))
    alimentos = mexico.assign(
        cobertura_pct=(mexico["produccion_kt"] / mexico["suministro_kt"]).where(
            mexico["suministro_kt"] > 0
        )
        * 100
    )
    alimentos = _redondear(
        alimentos,
        ["produccion_kt", "suministro_kt", "importacion_kt", "cobertura_pct"],
        decimales=3,
    )
    alimentos = (
        alimentos.rename(columns={"Item": "item"})[
            [
                "anio",
                "item",
                "item_es",
                "kcal",
                "produccion_kt",
                "suministro_kt",
                "importacion_kt",
                "cobertura_pct",
            ]
        ]
        .sort_values(["anio", "item"])
        .reset_index(drop=True)
    )
    alimentos.to_csv(mexico_output_path, index=False)
    logger.success(f"Calorías por alimento en México guardadas en: {mexico_output_path}")

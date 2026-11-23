from datetime import UTC, datetime
from pathlib import Path
import zipfile

from loguru import logger
import pandas as pd
import requests

PSD_URL = "https://apps.fas.usda.gov/psdonline/downloads/psd_grains_pulses_csv.zip"
PSD_PAGE_URL = "https://apps.fas.usda.gov/psdonline/app/index.html#/app/downloads"
PSD_ZIP_NAME = "psd_grains_pulses_csv.zip"
PSD_START_YEAR = 1990
PSD_END_YEAR = 2025

# (Country_Name, Commodity_Description) tal como aparecen en la fuente.
PARES = [
    ("Mexico", "Corn"),
    ("United States", "Corn"),
    ("Brazil", "Corn"),
    ("Argentina", "Corn"),
    ("China", "Corn"),
    ("China", "Rice, Milled"),
    ("China", "Wheat"),
    ("India", "Rice, Milled"),
    ("India", "Wheat"),
    ("Japan", "Rice, Milled"),
    ("Thailand", "Rice, Milled"),
    ("Vietnam", "Rice, Milled"),
    ("Philippines", "Rice, Milled"),
    ("Haiti", "Rice, Milled"),
    ("Egypt", "Wheat"),
    ("Saudi Arabia", "Wheat"),
]

PAISES_ES = {
    "Mexico": "México",
    "United States": "Estados Unidos",
    "Brazil": "Brasil",
    "Argentina": "Argentina",
    "China": "China",
    "India": "India",
    "Japan": "Japón",
    "Thailand": "Tailandia",
    "Vietnam": "Vietnam",
    "Philippines": "Filipinas",
    "Haiti": "Haití",
    "Egypt": "Egipto",
    "Saudi Arabia": "Arabia Saudita",
}

CULTIVOS_ES = {
    "Corn": "Maíz",
    "Wheat": "Trigo",
    "Rice, Milled": "Arroz molido",
}

# Attribute_Description de la fuente -> columna de salida.
ATRIBUTOS = {
    "Production": "produccion_kt",
    "Domestic Consumption": "consumo_kt",
    "Feed Dom. Consumption": "consumo_forraje_kt",
    "FSI Consumption": "consumo_humano_industrial_kt",
    "Imports": "importaciones_kt",
    "Exports": "exportaciones_kt",
    "Ending Stocks": "inventario_final_kt",
    "Area Harvested": "superficie_kha",
    "Yield": "rendimiento_t_ha",
}

_CLAVE = ["Country_Name", "Commodity_Description", "Market_Year", "Attribute_Description"]
_COLUMNAS_USADAS = [*_CLAVE, "Value"]


def download_psd(output_dir: Path) -> None:
    logger.info("\tDescargando balances de granos de USDA FAS PSD...")

    output_path = output_dir / PSD_ZIP_NAME
    if output_path.exists():
        logger.info(f"Requerimiento USDA PSD previamente satisfecho: {output_path}")
        return

    response = requests.get(PSD_URL, timeout=120)
    response.raise_for_status()
    if not response.content.startswith(b"PK"):
        raise ValueError("USDA FAS no devolvió un archivo zip válido.")

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)
    metadata = (
        "Fuente: USDA Foreign Agricultural Service, Production, Supply and Distribution (PSD)\n"
        f"Página: {PSD_PAGE_URL}\n"
        f"URL de descarga: {PSD_URL}\n"
        f"Fecha de descarga (UTC): {datetime.now(UTC).isoformat()}\n"
        "Unidad: 1000 MT (cantidades), 1000 HA (superficie), MT/HA (rendimiento)\n"
        "Frecuencia: Anual por año de mercado (Market_Year)\n"
        "Contenido: Granos y leguminosas, todos los países, sin filtrar. Formato largo: "
        "una fila por país, cultivo, año de mercado, atributo y unidad.\n"
        "Valores faltantes: Atributos no reportados por algunos países "
        "(p. ej. consumo forrajero o FSI en arroz) no tienen fila.\n"
        "Proyecciones: Años de mercado 2026 en adelante son proyecciones.\n"
        f"Archivo de datos: {output_path.name}\n"
    )
    output_path.with_suffix(".txt").write_text(metadata, encoding="utf-8")

    logger.success(f"\tBalances de granos USDA PSD guardados en: {output_path}")


def _cociente_pct(numerador: pd.Series, denominador: pd.Series) -> pd.Series:
    """Porcentaje; NaN donde el denominador es ≤ 0."""
    return (numerador / denominador.where(denominador > 0) * 100).round(2)


def process_psd(raw_dir: Path, output_path: Path) -> None:
    logger.info("Procesando balances de granos de USDA PSD...")

    with zipfile.ZipFile(raw_dir / PSD_ZIP_NAME) as zf:
        nombre_csv = next(n for n in zf.namelist() if n.lower().endswith(".csv"))
        with zf.open(nombre_csv) as archivo:
            crudo = pd.read_csv(
                archivo,
                usecols=_COLUMNAS_USADAS,
            )

    en_pares = crudo.set_index(["Country_Name", "Commodity_Description"]).index.isin(PARES)
    filas = crudo.loc[
        en_pares
        & crudo["Attribute_Description"].isin(ATRIBUTOS)
        & crudo["Market_Year"].between(PSD_START_YEAR, PSD_END_YEAR)
    ]
    if filas.duplicated(_CLAVE).any():
        raise ValueError("La fuente tiene valores repetidos para (país, cultivo, año, atributo)")

    ancho = (
        filas.pivot(
            index=["Country_Name", "Commodity_Description", "Market_Year"],
            columns="Attribute_Description",
            values="Value",
        )
        .reindex(columns=list(ATRIBUTOS))
        .rename(columns=ATRIBUTOS)
        .rename_axis(index=["pais", "cultivo", "anio"])
        .reset_index()
    )

    produccion = ancho["produccion_kt"]
    importaciones = ancho["importaciones_kt"]
    exportaciones = ancho["exportaciones_kt"]
    tidy = ancho.assign(
        pais_es=ancho["pais"].map(PAISES_ES),
        cultivo_es=ancho["cultivo"].map(CULTIVOS_ES),
        autosuficiencia_pct=_cociente_pct(produccion, ancho["consumo_kt"]),
        dependencia_importaciones_pct=_cociente_pct(
            importaciones, produccion + importaciones - exportaciones
        ),
        exportaciones_sobre_produccion_pct=_cociente_pct(exportaciones, produccion),
    )[
        [
            "pais",
            "pais_es",
            "cultivo",
            "cultivo_es",
            "anio",
            "produccion_kt",
            "consumo_kt",
            "consumo_forraje_kt",
            "consumo_humano_industrial_kt",
            "importaciones_kt",
            "exportaciones_kt",
            "inventario_final_kt",
            "superficie_kha",
            "rendimiento_t_ha",
            "autosuficiencia_pct",
            "dependencia_importaciones_pct",
            "exportaciones_sobre_produccion_pct",
        ]
    ]
    tidy = tidy.sort_values(["pais", "cultivo", "anio"]).reset_index(drop=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tidy.to_csv(output_path, index=False)

    logger.success(f"Balance de granos anual guardado en: {output_path}")

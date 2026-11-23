from datetime import UTC, datetime
from pathlib import Path

from loguru import logger
import pandas as pd
import requests

from rendimiento_bachoco.sources.yahoo import download_finance_data

PINKSHEET_URL = (
    "https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/"
    "related/CMO-Historical-Data-Monthly.xlsx"
)
PINKSHEET_PAGE_URL = "https://www.worldbank.org/en/research/commodity-markets"
PINKSHEET_START = "2013-01-01"
TICKER_TIPO_CAMBIO = "MXN=X"

# Columna de la hoja "Monthly Prices" -> producto.
PRODUCTOS = {
    "Maize": "maiz",
    "Wheat, US HRW": "trigo",
    "Rice, Thai 5%": "arroz",
}


def download_pinksheet(output_path: Path) -> None:
    logger.info("\tDescargando precios de granos del Banco Mundial (Pink Sheet)...")

    if output_path.exists():
        logger.info(f"Requerimiento Pink Sheet previamente satisfecho: {output_path}")
        return

    response = requests.get(PINKSHEET_URL, timeout=120)
    response.raise_for_status()
    if not response.content.startswith(b"PK"):
        raise ValueError("El Banco Mundial no devolvió un archivo xlsx válido.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)
    metadata = (
        "Fuente: Banco Mundial, Commodity Price Data (The Pink Sheet)\n"
        f"Página: {PINKSHEET_PAGE_URL}\n"
        f"URL de descarga: {PINKSHEET_URL}\n"
        f"Fecha de descarga (UTC): {datetime.now(UTC).isoformat()}\n"
        "Unidad: Dólares nominales por tonelada métrica (USD/mt)\n"
        "Frecuencia: Mensual (hoja 'Monthly Prices', fechas tipo 2013M01)\n"
        "Contenido: Todas las series de la hoja, sin filtrar, desde 1960.\n"
        "Series usadas: Maize (US No. 2 yellow, FOB Golfo de México), Wheat US HRW, "
        "Rice Thai 5%\n"
        f"Archivo de datos: {output_path.name}\n"
    )
    output_path.with_suffix(".txt").write_text(metadata, encoding="utf-8")

    logger.success(f"\tPink Sheet guardado en: {output_path}")


def download_tipo_cambio(output_dir: Path) -> None:
    """USD/MXN diario con la misma fuente Yahoo del resto del proyecto."""
    download_finance_data(output_dir, tickers=[TICKER_TIPO_CAMBIO])


def _tipo_cambio_mensual(tc_dir: Path) -> pd.Series:
    diario = pd.read_parquet(tc_dir / f"{TICKER_TIPO_CAMBIO.replace('.', '_')}.parquet")["Close"]
    diario.index = diario.index.tz_localize(None).normalize()
    mensual = diario.resample("MS").mean()
    mensual.index.name = "fecha"
    return mensual.rename("usd_mxn")


def process_pinksheet(raw_path: Path, tc_dir: Path, output_path: Path) -> None:
    logger.info("Procesando precios internacionales de granos...")

    # Encabezados: nombre en la fila 5 y unidad en la fila 6 (índices 4 y 5).
    hoja = pd.read_excel(raw_path, sheet_name="Monthly Prices", header=None, engine="openpyxl")
    nombres = hoja.iloc[4].astype(str).str.strip()
    datos = hoja.iloc[6:].reset_index(drop=True)
    fechas = pd.to_datetime(datos[0].astype(str), format="%YM%m")

    partes = []
    for serie, producto in PRODUCTOS.items():
        columna = nombres.index[nombres == serie]
        if len(columna) != 1:
            raise ValueError(f"No se encontró una única columna '{serie}' en el Pink Sheet.")
        valores = pd.to_numeric(datos[columna[0]], errors="coerce")
        partes.append(pd.DataFrame({"fecha": fechas, "producto": producto, "usd_t": valores}))
    largo = pd.concat(partes, ignore_index=True)
    largo = largo[largo["fecha"] >= PINKSHEET_START]

    tidy = largo.merge(_tipo_cambio_mensual(tc_dir).reset_index(), on="fecha", how="inner")
    tidy["mxn_kg"] = tidy["usd_t"] * tidy["usd_mxn"] / 1000
    tidy = tidy.sort_values(["producto", "fecha"]).reset_index(drop=True)[
        ["fecha", "producto", "usd_t", "usd_mxn", "mxn_kg"]
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tidy.to_csv(output_path, index=False)

    logger.success(f"Precio internacional de granos guardado en: {output_path}")

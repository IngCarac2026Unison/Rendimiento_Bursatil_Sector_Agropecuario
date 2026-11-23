"""Historia de datos 1: regenera las figuras de "El que siembra el maíz"."""

from loguru import logger
import matplotlib.pyplot as plt
import pandas as pd
import typer

from rendimiento_bachoco.config import FIGURES_DIR, PROCESSED_DATA_DIR
from rendimiento_bachoco.plots import (
    grafica_abanico,
    grafica_parcela,
    grafica_tortillas_cadena_comparadas,
    guardar_figura,
)

app = typer.Typer()

ANIO_INICIAL, ANIO_FINAL = 2018, 2025


def cargar_cadena() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DATA_DIR / "cadena_maiz_anual.csv").set_index("anio")


def cargar_productor_internacional() -> pd.DataFrame:
    ruta = PROCESSED_DATA_DIR / "cadena_productor_internacional_anual.csv"
    return pd.read_csv(ruta).set_index("anio")


@app.command()
def main() -> None:
    cadena = cargar_cadena()
    precios = {
        a: tuple(float(cadena.loc[a, c]) for c in ("productor", "mayorista", "tortilla"))
        for a in (ANIO_INICIAL, ANIO_FINAL)
    }
    fig = grafica_tortillas_cadena_comparadas(precios)
    guardar_figura(fig, "historia1_tortilla_cadena_comparadas", svg=True)
    plt.close(fig)

    datos = cargar_productor_internacional().loc[ANIO_INICIAL:ANIO_FINAL]
    anios = [int(a) for a in datos.index]

    fig = grafica_parcela(
        anios, datos["ingreso_ha_riego"].tolist(), float(datos["costo_ha_fira"].iloc[0])
    )
    guardar_figura(fig, "historia1_parcela")
    plt.close(fig)

    serie = {c: datos[c].tolist() for c in ("internacional", "productor", "mayorista", "tortilla")}
    fig = grafica_abanico(serie, anios)
    guardar_figura(fig, "historia1_abanico")
    plt.close(fig)

    logger.success(f"Figuras en {FIGURES_DIR}")


if __name__ == "__main__":
    app()

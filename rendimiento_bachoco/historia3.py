"""Historia de datos 3: regenera las figuras nuevas de "Maíz: lo que sembramos, lo que comemos y lo que perdemos"."""

from loguru import logger
import matplotlib.pyplot as plt
import pandas as pd
import typer

from rendimiento_bachoco.config import FIGURES_DIR, PROCESSED_DATA_DIR
from rendimiento_bachoco.plots import (
    grafica_circulo_maiz,
    grafica_quien_compra,
    grafica_tres_cifras,
    guardar_figura,
)

app = typer.Typer()

# Censo Agropecuario 2022 (INEGI); ver references/contexto_maiz_mexico.md
UNIDADES_MAIZ_MILLONES = 2.4
DESTINOS_VENTA = {
    "Bodega, almacén o centro de acopio": 39.0,
    "Intermediario": 29.0,
    "Consumidor directo": 11.8,
    "Empresa con contrato": 9.1,
    "Segalmex": 5.8,
}


def cargar(nombre: str) -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DATA_DIR / nombre)


@app.command()
def main() -> None:
    calorias = cargar("autosuficiencia_calorica_anual.csv")
    maiz_kcal = calorias.loc[
        (calorias["pais_es"] == "México") & (calorias["anio"] == 2023), "pct_kcal_maiz"
    ].iloc[0]

    importancia = cargar("maiz_importancia_anual.csv").set_index("anio")
    superficie_pct = importancia.loc[2025, "pct_superficie_maiz"]
    importaciones_18 = importancia.loc[2018, "importaciones_mt"]
    importaciones_25 = importancia.loc[2025, "importaciones_mt"]

    fig = grafica_tres_cifras(float(maiz_kcal), float(superficie_pct), UNIDADES_MAIZ_MILLONES)
    guardar_figura(fig, "historia3_tres_cifras")
    plt.close(fig)

    productor = cargar("cadena_productor_internacional_anual.csv").set_index("anio")
    cadena = cargar("cadena_maiz_anual.csv").set_index("anio")
    balance = cargar("balance_granos_anual.csv")
    maiz = balance[(balance["cultivo_es"] == "Maíz") & (balance["pais_es"] == "México")]
    maiz = maiz.set_index("anio")
    eu = balance[(balance["cultivo_es"] == "Maíz") & (balance["pais_es"] == "Estados Unidos")]
    rend_eu = eu.set_index("anio").loc[2025, "rendimiento_t_ha"]
    sup_cambio = (maiz.loc[2025, "superficie_kha"] / maiz.loc[1990, "superficie_kha"] - 1) * 100

    precio_cambio = (cadena.loc[2025, "productor"] / cadena.loc[2022, "productor"] - 1) * 100
    riego_2023 = (
        productor.loc[2023, "ingreso_ha_riego"] / productor.loc[2023, "costo_ha_fira"] * 100
    )
    riego_2025 = (
        productor.loc[2025, "ingreso_ha_riego"] / productor.loc[2025, "costo_ha_fira"] * 100
    )
    pasos = [
        (
            "Precio bajo en el campo",
            f"{cadena.loc[2025, 'productor']:.2f} $/kg en 2025,\n{abs(precio_cambio):.0f} % menos que en 2022",
        ),
        (
            "El ingreso no alcanza",
            f"En riego, el ingreso cubría {riego_2023:.0f} %\ndel costo en 2023 y {riego_2025:.0f} % en 2025",
        ),
        (
            "El campo casi no crece",
            f"Superficie: +{sup_cambio:.1f} % desde 1990\nRendimiento: {maiz.loc[2025, 'rendimiento_t_ha']:.1f} t/ha\n(EE. UU.: {rend_eu:.1f} t/ha)",
        ),
        (
            "Entra más maíz de fuera",
            f"Importaciones: {importaciones_18:.1f} Mt (2018)\na {importaciones_25:.1f} Mt (2025)",
        ),
        (
            "El precio lo marca afuera",
            "El precio de Chicago y la base\nfijan lo que paga el comprador",
        ),
    ]
    fig = grafica_circulo_maiz(pasos)
    guardar_figura(fig, "historia3_circulo")
    plt.close(fig)

    fig = grafica_quien_compra(list(DESTINOS_VENTA), list(DESTINOS_VENTA.values()))
    guardar_figura(fig, "historia3_quien_compra")
    plt.close(fig)

    logger.success(f"Figuras en {FIGURES_DIR}")


if __name__ == "__main__":
    app()

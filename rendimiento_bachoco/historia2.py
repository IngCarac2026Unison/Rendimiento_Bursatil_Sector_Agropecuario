"""Historia de datos 2: regenera las figuras de "¿De quién es nuestro maíz?"."""

from loguru import logger
import matplotlib.pyplot as plt
import pandas as pd
import typer

from rendimiento_bachoco.config import FIGURES_DIR, PROCESSED_DATA_DIR
from rendimiento_bachoco.plots import (
    _animar_mazorca,
    grafica_autosuficiencia_calorica,
    grafica_autosuficiencia_mexico,
    grafica_autosuficiencia_pares,
    grafica_consumo_maiz_mexico,
    grafica_mazorca_comparada,
    grafica_plato_mexico,
    guardar_figura,
)

app = typer.Typer()

ANIO_INICIAL, ANIO_FINAL = 1990, 2025
PAIS_MAIZ = "México · Maíz"


def cargar_balance() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DATA_DIR / "balance_granos_anual.csv")


@app.command()
def main() -> None:
    balance = cargar_balance()
    maiz = balance[balance["cultivo_es"] == "Maíz"]
    mx = maiz[maiz["pais_es"] == "México"].set_index("anio")
    aut = mx["autosuficiencia_pct"]

    fig = grafica_mazorca_comparada(
        {ANIO_INICIAL: float(aut[ANIO_INICIAL]), ANIO_FINAL: float(aut[ANIO_FINAL])}
    )
    guardar_figura(fig, "historia2_mazorca_comparada", svg=True)
    plt.close(fig)

    anim = _animar_mazorca(aut.loc[ANIO_INICIAL:ANIO_FINAL].to_dict(), duracion_s=18)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    anim.save(FIGURES_DIR / "historia2_mazorca_animada.gif", writer="pillow", dpi=100)
    plt.close()  # la figura de la animación es la figura actual

    anios = list(range(ANIO_INICIAL, ANIO_FINAL + 1))
    hitos = [
        (1994, "TLCAN\n1994", 122, "left"),
        (2008, "Fin de la cuota\nde arancel, 2008", 122, "left"),
        (2023, "Decreto sobre maíz\ntransgénico, 2023", 122, "right"),
        (2024, "Panel del T-MEC\n2024", 100, "right"),
    ]
    fig = grafica_autosuficiencia_mexico(
        anios, aut.loc[ANIO_INICIAL:ANIO_FINAL].tolist(), hitos, choque=(2020, 2023)
    )
    guardar_figura(fig, "historia2_autosuficiencia_mexico")
    plt.close(fig)

    resumen = pd.read_csv(PROCESSED_DATA_DIR / "autosuficiencia_resumen.csv")
    resumen = resumen.assign(par=resumen["pais_es"] + " · " + resumen["cultivo_es"])
    resumen = resumen.sort_values("autosuficiencia_2025_pct")
    fig = grafica_autosuficiencia_pares(
        resumen["par"].tolist(), resumen["autosuficiencia_2025_pct"].tolist(), PAIS_MAIZ
    )
    guardar_figura(fig, "historia2_autosuficiencia_pares")
    plt.close(fig)

    cambio = (
        mx.loc[
            ANIO_FINAL,
            [
                "consumo_kt",
                "consumo_forraje_kt",
                "consumo_humano_industrial_kt",
                "produccion_kt",
                "importaciones_kt",
            ],
        ]
        - mx.loc[
            ANIO_INICIAL,
            [
                "consumo_kt",
                "consumo_forraje_kt",
                "consumo_humano_industrial_kt",
                "produccion_kt",
                "importaciones_kt",
            ],
        ]
    )
    resto = cambio["consumo_kt"] - cambio["produccion_kt"] - cambio["importaciones_kt"]
    fig = grafica_consumo_maiz_mexico(
        forraje=cambio["consumo_forraje_kt"] / 1000,
        humano=cambio["consumo_humano_industrial_kt"] / 1000,
        prod=cambio["produccion_kt"] / 1000,
        impo=cambio["importaciones_kt"] / 1000,
        resto=resto / 1000,
        total=cambio["consumo_kt"] / 1000,
    )
    guardar_figura(fig, "historia2_consumo_maiz")
    plt.close(fig)

    cal = pd.read_csv(PROCESSED_DATA_DIR / "autosuficiencia_calorica_anual.csv")
    cal = cal[cal["anio"] == 2023].sort_values("autosuficiencia_calorica_pct")
    fig = grafica_autosuficiencia_calorica(
        cal["pais_es"].tolist(), cal["autosuficiencia_calorica_pct"].tolist(), "México"
    )
    guardar_figura(fig, "historia2_autosuficiencia_calorica")
    plt.close(fig)

    items = pd.read_csv(PROCESSED_DATA_DIR / "calorias_por_alimento_mexico.csv")
    items = items[
        (items["anio"] == 2023) & items["cobertura_pct"].notna() & (items["suministro_kt"] > 0)
    ]
    kimp = items["kcal"] * (1 - items["cobertura_pct"].clip(upper=100) / 100)
    es_maiz = items["item_es"].str.startswith("Maíz")
    fig = grafica_plato_mexico(
        maiz_nacional=float((items["kcal"] - kimp)[es_maiz].sum()),
        maiz_importado=float(kimp[es_maiz].sum()),
        resto_nacional=float((items["kcal"] - kimp)[~es_maiz].sum()),
        resto_importado=float(kimp[~es_maiz].sum()),
    )
    guardar_figura(fig, "historia2_plato_mexico")
    plt.close(fig)

    logger.success(f"Figuras en {FIGURES_DIR}")


if __name__ == "__main__":
    app()

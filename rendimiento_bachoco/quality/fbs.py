from pathlib import Path

from loguru import logger
import pandas as pd
from pandera.pandas import Check, Column, DataFrameSchema

from rendimiento_bachoco.sources.fbs import PAISES_ES

FBS_START_YEAR = 2010
FBS_END_YEAR = 2023
TOLERANCIA_GRAND_TOTAL = 0.03


def _paises_completos(df: pd.DataFrame) -> bool:
    return set(df["pais"]) == set(PAISES_ES)


def _kcal_dentro_de_tolerancia(df: pd.DataFrame) -> bool:
    con_control = df["kcal_grand_total_fuente"].notna()
    desviacion = (
        df.loc[con_control, "kcal_totales"] / df.loc[con_control, "kcal_grand_total_fuente"] - 1
    ).abs()
    return bool((desviacion <= TOLERANCIA_GRAND_TOTAL).all())


fbs_schema = DataFrameSchema(
    columns={
        "pais": Column(str, nullable=False),
        "pais_es": Column(str, nullable=False),
        "anio": Column(int, Check.in_range(FBS_START_YEAR, FBS_END_YEAR)),
        "kcal_totales": Column(float, Check.gt(0), nullable=False),
        "kcal_grand_total_fuente": Column(float, Check.gt(0), nullable=True),
        "autosuficiencia_calorica_pct": Column(
            float,
            Check.in_range(0, 100, error="La autosuficiencia acotada debe estar entre 0 y 100 %"),
            nullable=True,
        ),
        "autosuficiencia_calorica_sin_acotar_pct": Column(float, Check.ge(0), nullable=True),
        "kcal_maiz": Column(float, Check.ge(0), nullable=True),
        "pct_kcal_maiz": Column(
            float,
            Check.in_range(0, 100, error="El porcentaje de kcal de maíz debe estar entre 0 y 100"),
            nullable=True,
        ),
    },
    checks=[
        Check(
            lambda df: not df.duplicated(["pais", "anio"]).any(),
            error="Hay duplicados en (pais, anio)",
        ),
        Check(_paises_completos, error="No están presentes todos los países de PAISES_ES"),
        Check(
            _kcal_dentro_de_tolerancia,
            error="kcal_totales difiere más de 3 % de kcal_grand_total_fuente",
        ),
    ],
    strict=True,
)


def _advertir_anios_faltantes(df: pd.DataFrame) -> None:
    esperados = set(range(FBS_START_YEAR, FBS_END_YEAR + 1))
    for pais, grupo in df.groupby("pais"):
        faltan = sorted(esperados - set(grupo["anio"]))
        if faltan:
            logger.warning(f"\t{pais}: faltan años {faltan}")


def validate_fbs(path: Path) -> None:
    df = pd.read_csv(path)
    fbs_schema.validate(df)
    _advertir_anios_faltantes(df)

    logger.success(f"\tEsquema de autosuficiencia calórica validado: {path}")

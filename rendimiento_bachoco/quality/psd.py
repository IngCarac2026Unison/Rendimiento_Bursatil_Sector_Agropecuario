from pathlib import Path

from loguru import logger
import pandas as pd
from pandera.pandas import Check, Column, DataFrameSchema

from rendimiento_bachoco.sources.psd import PARES, PSD_END_YEAR, PSD_START_YEAR

_CANTIDADES = [
    "produccion_kt",
    "consumo_kt",
    "consumo_forraje_kt",
    "consumo_humano_industrial_kt",
    "importaciones_kt",
    "exportaciones_kt",
    "inventario_final_kt",
    "superficie_kha",
    "rendimiento_t_ha",
]
_PORCENTAJES_NO_NEGATIVOS = ["dependencia_importaciones_pct", "exportaciones_sobre_produccion_pct"]


def _pares_completos(df: pd.DataFrame) -> bool:
    presentes = set(df[["pais", "cultivo"]].itertuples(index=False, name=None))
    return presentes == set(PARES)


psd_schema = DataFrameSchema(
    columns={
        "pais": Column(str, nullable=False),
        "pais_es": Column(str, nullable=False),
        "cultivo": Column(str, nullable=False),
        "cultivo_es": Column(str, nullable=False),
        "anio": Column(int, Check.in_range(PSD_START_YEAR, PSD_END_YEAR)),
        **{c: Column(float, Check.ge(0), nullable=True) for c in _CANTIDADES},
        "autosuficiencia_pct": Column(
            float,
            Check.in_range(0, 1000, error="La autosuficiencia debe estar entre 0 y 1000 %"),
            nullable=True,
        ),
        **{c: Column(float, Check.ge(0), nullable=True) for c in _PORCENTAJES_NO_NEGATIVOS},
    },
    checks=[
        Check(
            lambda df: not df.duplicated(["pais", "cultivo", "anio"]).any(),
            error="Hay duplicados en (pais, cultivo, anio)",
        ),
        Check(_pares_completos, error="No están presentes los 16 pares país-cultivo"),
    ],
    strict=True,
)


def _advertir_anios_faltantes(df: pd.DataFrame) -> None:
    esperados = set(range(PSD_START_YEAR, PSD_END_YEAR + 1))
    for (pais, cultivo), grupo in df.groupby(["pais", "cultivo"]):
        faltan = sorted(esperados - set(grupo["anio"]))
        if faltan:
            logger.warning(f"\t{pais} / {cultivo}: faltan años {faltan}")


def validate_psd(path: Path) -> None:
    df = pd.read_csv(path)
    psd_schema.validate(df)
    _advertir_anios_faltantes(df)

    logger.success(f"\tEsquema de balances de granos validado: {path}")

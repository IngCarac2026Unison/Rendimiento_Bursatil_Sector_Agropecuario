from pathlib import Path

from loguru import logger
import pandas as pd
from pandera.pandas import Check, Column, DataFrameSchema


def _meses_continuos(df: pd.DataFrame) -> bool:
    for _, g in df.groupby("producto"):
        esperado = pd.date_range(g["fecha"].min(), g["fecha"].max(), freq="MS")
        if (
            len(g) != len(esperado)
            or not (g["fecha"].sort_values().values == esperado.values).all()
        ):
            return False
    return True


def _mxn_kg_consistente(df: pd.DataFrame) -> bool:
    return bool(((df["usd_t"] * df["usd_mxn"] / 1000 - df["mxn_kg"]).abs() < 1e-6).all())


def _periodo_esperado(df: pd.DataFrame) -> bool:
    return df["fecha"].min() == pd.Timestamp("2013-01-01")


pinksheet_schema = DataFrameSchema(
    columns={
        "fecha": Column(
            "datetime64[ns]",
            Check(lambda s: s.dt.is_month_start, error="La fecha debe ser el primer día del mes"),
        ),
        "producto": Column(str, Check.isin(["maiz", "trigo", "arroz"])),
        "usd_t": Column(float, Check.in_range(50, 2000), nullable=False),
        "usd_mxn": Column(float, Check.in_range(10, 30), nullable=False),
        "mxn_kg": Column(float, Check.gt(0), nullable=False),
    },
    checks=[
        Check(
            lambda df: not df.duplicated(["fecha", "producto"]).any(),
            error="Hay duplicados en (fecha, producto)",
        ),
        Check(_meses_continuos, error="Los meses no son continuos en algún producto"),
        Check(_mxn_kg_consistente, error="mxn_kg no coincide con usd_t * usd_mxn / 1000"),
        Check(_periodo_esperado, error="La serie no inicia en enero de 2013"),
        Check(
            lambda df: df.groupby("fecha")["producto"].nunique().eq(3).all(),
            error="Falta algún producto en alguno de los meses",
        ),
    ],
    strict=True,
)


def validate_pinksheet(path: Path) -> None:
    df = pd.read_csv(path, parse_dates=["fecha"])
    df["fecha"] = df["fecha"].astype("datetime64[ns]")
    pinksheet_schema.validate(df)

    logger.success(f"\tEsquema de precios internacionales validado: {path}")

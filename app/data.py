"""Carga de los resultados del pipeline. La app no recalcula nada: lee lo que el pipeline dejó."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
BACKTEST = ROOT / "reports" / "backtest"

MODEL_LABELS = {
    "ingenuo": "Ingenuo",
    "estacional": "Estacional histórico",
    "encuesta": "Encuesta BCRP",
    "sarima": "SARIMA",
    "ridge": "Ridge",
    "gbm": "Gradient boosting",
    "ensamble": "Ensamble SARIMA + Ridge",
}
MONTHS_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic"]


def month_label(period: str | pd.Period, long: bool = False) -> str:
    p = pd.Period(period, freq="M")
    names = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
             "octubre", "noviembre", "diciembre"] if long else MONTHS_ES
    return f"{names[p.month - 1]} {p.year}" if long else f"{names[p.month - 1]}-{str(p.year)[2:]}"


def pct(x: float, decimals: int = 2) -> str:
    return f"{x:,.{decimals}f} %".replace(",", "X").replace(".", ",").replace("X", ".")


def num(x: float, decimals: int = 2) -> str:
    return f"{x:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _periods(df: pd.DataFrame, *cols: str) -> pd.DataFrame:
    for c in cols:
        df[c] = pd.PeriodIndex(df[c], freq="M").to_timestamp(how="end").normalize()
    return df


@st.cache_data(max_entries=20)
def _read(path: str, modified: int) -> pd.DataFrame | dict:
    """`modified` forma parte de la clave de la caché: si el archivo cambia, se vuelve a leer."""
    if path.endswith(".json"):
        return json.loads(Path(path).read_text(encoding="utf-8"))
    return pd.read_csv(path)


def load(path: Path) -> pd.DataFrame | dict:
    """Lee con caché. La actualización mensual cambia los archivos sin reiniciar la app."""
    return _read(str(path), path.stat().st_mtime_ns)


def panel() -> pd.DataFrame:
    df = load(PROCESSED / "panel.csv")
    df["fecha"] = pd.PeriodIndex(df["periodo"], freq="M").to_timestamp(how="end").normalize()
    return df


def forecast() -> pd.DataFrame:
    return _periods(load(PROCESSED / "pronostico.csv"), "objetivo")


def summary() -> dict:
    return load(PROCESSED / "resumen.json")


def contributions() -> pd.DataFrame:
    return load(PROCESSED / "contribuciones.csv")


def backtest(name: str) -> pd.DataFrame:
    return load(BACKTEST / f"{name}.csv")


def quality() -> pd.DataFrame:
    return load(ROOT / "reports" / "calidad_datos.csv")

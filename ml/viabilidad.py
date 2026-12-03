"""Transformación común entre el entrenamiento y la aplicación."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

FEATURES = [
    "horas_sesion",
    "looks_totales",
    "fotos_solicitadas",
    "horas_estudio",
    "maquillajes_totales",
    "termina_en_playa",
    "dia_del_ano",
    "dia_semana",
]
LABELS = {"Requiere ajuste": 0, "Viable": 1}
MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "clasificador_viabilidad.joblib"


def features_from_quote(settings: dict, result: dict) -> pd.DataFrame:
    session_date = date.fromisoformat(settings["date"])
    row = {
        "horas_sesion": result["pack"]["horas"],
        "looks_totales": result["looks"],
        "fotos_solicitadas": result["photos"],
        "horas_estudio": result["studio"],
        "maquillajes_totales": result["makeups"],
        "termina_en_playa": int(settings["beach"]),
        "dia_del_ano": session_date.timetuple().tm_yday,
        "dia_semana": session_date.weekday(),
    }
    return pd.DataFrame([row], columns=FEATURES)

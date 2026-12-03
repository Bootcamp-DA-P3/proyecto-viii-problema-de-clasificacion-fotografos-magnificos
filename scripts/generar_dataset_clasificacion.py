"""Genera escenarios sintéticos y etiquetas desde las reglas del motor.

No usa clientes, reservas, pagos ni datos personales. La etiqueta refleja
si la configuración cabe en la planificación actual del simulador.
"""
from __future__ import annotations

import random
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "calculadora"))
from motor import CAT, quote  # noqa: E402

OUTPUT = ROOT / "data" / "dataset_clasificacion_sintetico.csv"
SEED = 932
ROWS = 10_000


def build_dataset(n: int = ROWS, seed: int = SEED) -> pd.DataFrame:
    rng = random.Random(seed)
    first_day = date(2027, 1, 1)
    records: list[dict] = []
    for i in range(n):
        pack_index = rng.randrange(len(CAT))
        pack = CAT[pack_index]
        session_date = first_day + timedelta(days=rng.randrange(365))
        # Essential solo admite martes, miércoles y jueves en la simulación.
        if pack_index == 0:
            while session_date.weekday() not in (1, 2, 3):
                session_date = first_day + timedelta(days=rng.randrange(365))

        settings = {
            "pack": pack_index,
            "portfolio": True,
            "licencia": True,
            "beach": rng.choice((True, False)),
            "deep": False,
            "driver": False,
            "date": session_date.isoformat(),
            "looks": rng.randrange(9),
            "fotos": rng.randrange(11),
            "estudio": rng.randrange(pack["horas"] - pack["estudio"] + 1),
            "makeup": rng.randrange(5),
        }
        quote_result = quote(settings)
        records.append({
            "id_escenario": f"V{i + 1:05d}",
            "paquete_base": pack["nombre"],
            "horas_sesion": quote_result["pack"]["horas"],
            "looks_totales": quote_result["looks"],
            "fotos_solicitadas": quote_result["photos"],
            "horas_estudio": quote_result["studio"],
            "maquillajes_totales": quote_result["makeups"],
            "termina_en_playa": int(settings["beach"]),
            "dia_del_ano": session_date.timetuple().tm_yday,
            "dia_semana": session_date.weekday(),
            "viabilidad": "Viable" if quote_result["valid"] else "Requiere ajuste",
        })
    return pd.DataFrame.from_records(records)


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    data = build_dataset()
    data.to_csv(OUTPUT, index=False, encoding="utf-8")
    print(f"Dataset creado: {OUTPUT.relative_to(ROOT)} · {len(data):,} escenarios")
    print(data["viabilidad"].value_counts().to_string())


if __name__ == "__main__":
    main()

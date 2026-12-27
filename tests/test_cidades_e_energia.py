"""Checks on the city list anyone can edit, and on the committed power-outage tables."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


def test_city_list_is_valid():
    c = pd.read_csv(ROOT / "config" / "cidades.csv")
    assert list(c.columns) == ["cidade", "nome", "uf", "latitude", "longitude", "adicionada_por"]
    assert c["cidade"].is_unique, "a city appears twice"
    assert c["cidade"].str.fullmatch(r"[A-Za-z ]+").all(), "first column: letters and spaces only, no accents"
    # inside Brazil's bounding box
    assert c["latitude"].between(-34, 5.5).all() and c["longitude"].between(-74, -34).all()
    assert c["uf"].str.fullmatch(r"[A-Z]{2}").all()


def test_outage_tables_add_up():
    daily = pd.read_csv(PROCESSED / "energia_diario.csv", parse_dates=["data"])
    assert (daily["clientes_horas_clima"] <= daily["clientes_horas"] + 1).all()
    assert (daily["clientes_horas_expurgadas"] <= daily["clientes_horas"] + 1).all()
    area = pd.read_csv(PROCESSED / "energia_por_area_ano.csv")
    by_year_area = area.groupby("ano")["clientes_horas"].sum()
    by_year_day = daily.groupby(daily["data"].dt.year)["clientes_horas"].sum()
    common = by_year_area.index.intersection(by_year_day.index)
    # small gaps come from cuts that start on days outside the weather file
    assert ((by_year_area[common] - by_year_day[common]).abs() / by_year_day[common] < 0.01).all()


def test_storm_days_dominate_each_full_year():
    s = json.loads((PROCESSED / "summary.json").read_text())["energia"]
    assert all(d["parcela_do_ano"] > 0.25 for d in s["tres_piores_dias"])

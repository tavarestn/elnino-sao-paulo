"""Checks on the definitions and on the main results, run against the committed data."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from elnino import analysis, data  # noqa: E402


@pytest.fixture(scope="module")
def oni():
    return data.oni()


@pytest.fixture(scope="module")
def table(oni):
    return analysis.seasonal_table(data.weather(), oni)


def test_phase_thresholds():
    assert data.phase(0.5) == "El Niño"
    assert data.phase(-0.5) == "La Niña"
    assert data.phase(0.49) == "Neutro"


def test_oni_djf_is_dated_by_january(oni):
    row = oni[(oni["season"] == "DJF") & (oni["year"] == 1998)].iloc[0]
    assert row["date"] == pd.Timestamp("1998-01-01")


def test_summer_spans_december_to_february():
    dates = pd.Series(pd.to_datetime(["2025-12-15", "2026-01-15", "2026-02-15"]))
    assert list(analysis.season_year(dates, "DJF")) == [2026, 2026, 2026]


def test_every_city_has_every_season(table):
    counts = table.groupby(["city", "season"]).size()
    assert len(counts) == 12
    assert counts.min() >= 75


def test_hot_days_are_about_ten_percent_in_the_base_period(table):
    base = table[table["year"].between(*analysis.BASE)]
    share = (base["hot_days"] / base["days"]).groupby(base["city"]).mean()
    assert share.between(0.09, 0.11).all()


def test_ols_recovers_known_coefficients():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(200, 2))
    y = 1 + 2 * x[:, 0] - 3 * x[:, 1] + rng.normal(scale=0.01, size=200)
    beta, _, p, r2 = analysis._ols(y, x)
    assert np.allclose(beta, [1, 2, -3], atol=0.01)
    assert r2 > 0.99 and (p[1:] < 1e-6).all()


def test_events_follow_noaa_rule(oni):
    events = analysis.el_nino_events(oni)
    assert events.iloc[0]["peak_oni"] == oni["oni"].max()
    assert {"1997-05", "2014-10"} <= set(events["start"])


def test_summer_heat_rises_in_every_city(table):
    e = analysis.effects(table)
    hot = e[(e["season"] == "DJF") & (e["indicator"] == "hot_days")]
    assert (hot["trend_per_decade"] > 0).all() and (hot["trend_p"] < 0.05).all()


def test_strong_el_nino_springs_are_mostly_wet(table):
    s = analysis.strong_vs_normal(table, "SON", "rain", exclude_year=2026)
    assert s["n_above_median"].sum() / s["n_strong"].sum() > 0.8


def test_summary_matches_tables():
    summary = json.loads((ROOT / "data" / "processed" / "summary.json").read_text())
    events = pd.read_csv(ROOT / "data" / "processed" / "eventos_el_nino.csv")
    assert summary["maiores_el_ninos"][0]["peak_oni"] == events["peak_oni"].iloc[0]


def test_outlook_ranges_are_honest(table):
    """About 80% of past summers should fall inside the 80% range; the model must not be overconfident."""
    from elnino import outlook
    h = outlook.hindcast(table, "DJF")
    assert h["share_inside_80"].between(0.65, 0.95).all()


def test_outlook_flags_extrapolation(table):
    from elnino import outlook
    p = outlook.predict(table, "DJF", 2027, [1.0, 3.5])
    assert not p[p["oni"] == 1.0]["extrapolated"].any()
    assert p[p["oni"] == 3.5]["extrapolated"].all()

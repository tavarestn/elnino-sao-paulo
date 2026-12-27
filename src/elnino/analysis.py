"""Seasonal climate indicators per city and their link to El Niño and to the long-term trend.

Definitions (all from ERA5 daily values for the grid point nearest each city):
- hot day: maximum temperature above that city's 90th percentile for the same season in 1961-1990
- warm night: minimum temperature above the same kind of 90th percentile, for minimums
- heavy-rain day: daily rain above that city's 99th percentile of all days in 1961-1990
- rainy day: at least 1 mm of rain
Using each city's own past as the yardstick makes cities with different climates comparable:
by construction a 1961-1990 season had about 10% hot days.
"""
import numpy as np
import pandas as pd
from scipy import stats

from . import data

SEASONS = {"DJF": [12, 1, 2], "SON": [9, 10, 11]}
SEASON_NAMES = {"DJF": "Verão (dez-fev)", "SON": "Primavera (set-nov)"}
BASE = (1961, 1990)
INDICATORS = {
    "rain": "Chuva total (mm)",
    "tmax": "Máxima média (°C)",
    "hot_days": "Dias de calor extremo",
    "warm_nights": "Noites abafadas",
    "heavy_rain_days": "Dias de chuva forte",
    "rainy_days": "Dias com chuva",
}
MIN_DAYS = 89  # a season counts only when (nearly) complete


def season_year(dates: pd.Series, season: str) -> pd.Series:
    """DJF belongs to the year of its January, as in NOAA's table."""
    if season == "DJF":
        return np.where(dates.dt.month == 12, dates.dt.year + 1, dates.dt.year)
    return dates.dt.year


def seasonal_table(weather: pd.DataFrame, oni: pd.DataFrame) -> pd.DataFrame:
    """One row per city, season and year with the indicators, the ONI value and the ENSO phase."""
    years = weather["date"].dt.year
    heavy_cut = weather[years.between(*BASE)].groupby("city")["rain"].quantile(0.99).rename("heavy_cut")
    rows = []
    for season, months in SEASONS.items():
        s = weather[weather["date"].dt.month.isin(months)].copy()
        s["year"] = season_year(s["date"], season)
        base = s[s["year"].between(*BASE)]
        cuts = pd.DataFrame({
            "hot_cut": base.groupby("city")["tmax"].quantile(0.9),
            "night_cut": base.groupby("city")["tmin"].quantile(0.9),
        }).join(heavy_cut)
        s = s.join(cuts, on="city")
        s["hot"] = s["tmax"] > s["hot_cut"]
        s["night"] = s["tmin"] > s["night_cut"]
        s["heavy"] = s["rain"] > s["heavy_cut"]
        s["wet"] = s["rain"] >= 1.0
        g = s.groupby(["city", "year"]).agg(
            days=("rain", "size"), rain=("rain", "sum"), tmax=("tmax", "mean"), tmin=("tmin", "mean"),
            hot_days=("hot", "sum"), warm_nights=("night", "sum"), heavy_rain_days=("heavy", "sum"),
            rainy_days=("wet", "sum"),
        ).reset_index()
        g.insert(1, "season", season)
        rows.append(g[g["days"] >= MIN_DAYS])
    table = pd.concat(rows, ignore_index=True)
    index = oni.set_index(["season", "year"])["oni"]
    table["oni"] = [index.get((s, y), np.nan) for s, y in zip(table["season"], table["year"])]
    table = table.dropna(subset=["oni"])
    table["phase"] = table["oni"].map(data.phase)
    return table


def _ols(y: np.ndarray, x: np.ndarray):
    """Ordinary least squares with an intercept: coefficients, standard errors, p-values, R²."""
    X = np.column_stack([np.ones(len(y)), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = len(y) - X.shape[1]
    sigma2 = resid @ resid / dof
    se = np.sqrt(np.diag(sigma2 * np.linalg.inv(X.T @ X)))
    p = 2 * stats.t.sf(np.abs(beta / se), dof)
    r2 = 1 - resid @ resid / ((y - y.mean()) @ (y - y.mean()))
    return beta, se, p, r2


def effects(table: pd.DataFrame) -> pd.DataFrame:
    """For each city, season and indicator: indicator = a + b·year + c·ONI.

    b (per decade) is the long-term trend with El Niño held fixed; c is the change per +1 °C of ONI
    with the trend held fixed. Both come with a 95% interval and a p-value.
    """
    t975 = stats.t.ppf(0.975, 70)
    out = []
    for (city, season), d in table.groupby(["city", "season"]):
        x = d[["year", "oni"]].to_numpy(float)
        for ind in INDICATORS:
            beta, se, p, r2 = _ols(d[ind].to_numpy(float), x)
            out.append({
                "city": city, "season": season, "indicator": ind, "n_years": len(d),
                "trend_per_decade": 10 * beta[1], "trend_low": 10 * (beta[1] - t975 * se[1]),
                "trend_high": 10 * (beta[1] + t975 * se[1]), "trend_p": p[1],
                "per_oni": beta[2], "per_oni_low": beta[2] - t975 * se[2],
                "per_oni_high": beta[2] + t975 * se[2], "per_oni_p": p[2], "r2": r2,
            })
    return pd.DataFrame(out)


def eras(table: pd.DataFrame, split: int = 1988) -> pd.DataFrame:
    """Average of each indicator by ENSO phase, in the first and second half of the record."""
    parts = []
    for season, t in table.groupby("season"):
        first, last = int(t["year"].min()), int(t["year"].max())
        parts.append(t.assign(era=np.where(t["year"] <= split, f"{first}-{split}", f"{split + 1}-{last}")))
    t = pd.concat(parts)
    return (t.groupby(["season", "city", "era", "phase"])[list(INDICATORS)]
            .mean().round(1).reset_index())


def ranks(table: pd.DataFrame, season: str, year: int) -> pd.DataFrame:
    """Where a given season stands in each city's record (1 = highest)."""
    t = table[table["season"] == season]
    out = []
    for city, d in t.groupby("city"):
        row = d[d["year"] == year]
        if row.empty:
            continue
        rec = {"city": city, "season": season, "year": year, "oni": row["oni"].iloc[0], "n_years": len(d)}
        for ind in INDICATORS:
            rec[ind] = row[ind].iloc[0]
            rec[f"{ind}_rank"] = int((d[ind] > row[ind].iloc[0]).sum() + 1)
        out.append(rec)
    return pd.DataFrame(out)


def el_nino_events(oni: pd.DataFrame) -> pd.DataFrame:
    """NOAA's rule: an El Niño is at least five overlapping seasons in a row with ONI >= +0.5 °C.
    Returns one row per event with its start, end and peak, strongest first. An event still
    running at the end of the record is kept and marked as ongoing."""
    o = oni.sort_values("date").reset_index(drop=True)
    warm = o["oni"] >= 0.5
    run_id = (warm != warm.shift()).cumsum()
    events = []
    for _, d in o[warm].groupby(run_id[warm]):
        if len(d) < 5 and d.index[-1] != o.index[-1]:
            continue
        peak = d.loc[d["oni"].idxmax()]
        events.append({"start": d["date"].iloc[0].strftime("%Y-%m"), "end": d["date"].iloc[-1].strftime("%Y-%m"),
                       "peak_oni": peak["oni"], "peak_season": f"{peak['season']} {peak['year']}",
                       "ongoing": bool(d.index[-1] == o.index[-1])})
    return pd.DataFrame(events).sort_values("peak_oni", ascending=False).reset_index(drop=True)


def strong_vs_normal(table: pd.DataFrame, season: str, indicator: str, threshold: float = 1.5,
                     exclude_year: int | None = None) -> pd.DataFrame:
    """In seasons with a strong El Niño (ONI >= threshold), how often was the indicator above that
    city's median for the same season, and how far above it on average."""
    t = table[table["season"] == season]
    if exclude_year is not None:
        t = t[t["year"] != exclude_year]
    out = []
    for city, d in t.groupby("city"):
        median = d[indicator].median()
        strong = d[d["oni"] >= threshold]
        out.append({"city": city, "season": season, "indicator": indicator, "median": median,
                    "strong_years": ", ".join(str(y) for y in strong["year"]),
                    "n_strong": len(strong), "n_above_median": int((strong[indicator] > median).sum()),
                    "strong_mean": strong[indicator].mean()})
    return pd.DataFrame(out)


def thresholds(weather: pd.DataFrame) -> pd.DataFrame:
    """The cut-offs behind 'extreme-heat day' and 'warm night' for each city and season, in °C.
    Published so that anyone (and the live forecast panel) can apply the same definitions to new days."""
    rows = []
    for season, months in SEASONS.items():
        s = weather[weather["date"].dt.month.isin(months)].copy()
        s["year"] = season_year(s["date"], season)
        base = s[s["year"].between(*BASE)]
        for city, d in base.groupby("city"):
            rows.append({"city": city, "season": season, "hot_day_above": round(d["tmax"].quantile(0.9), 1),
                         "warm_night_above": round(d["tmin"].quantile(0.9), 1)})
    return pd.DataFrame(rows)

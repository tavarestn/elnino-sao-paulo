"""What to expect: a statistical outlook for a coming season, and an honest test of how well it works.

The outlook uses the same regression as analysis.effects (indicator = a + b*year + c*ONI), evaluated at the
coming year and at a range of ONI values. It gives a central value and an 80% prediction interval: the
range where the season should fall 8 times in 10 if the past relationship holds.

Two cautions are built in:
- Hindcast: every past season is predicted from all the *other* seasons (leave-one-out), and the errors are
  compared with a naive guess (the average of the previous 30 years). If the model does not beat the naive
  guess, the page says so.
- Extrapolation: forecasts for this El Niño are stronger than any season on record. Outlooks with an ONI above
  the strongest observed value for that season are flagged, because the straight line may not hold there.
"""
import numpy as np
import pandas as pd
from scipy import stats

from .analysis import INDICATORS

Z80 = stats.norm.ppf(0.9)


def _design(d: pd.DataFrame) -> np.ndarray:
    return np.column_stack([np.ones(len(d)), d["year"].to_numpy(float), d["oni"].to_numpy(float)])


def predict(table: pd.DataFrame, season: str, year: int, oni_values) -> pd.DataFrame:
    """Central value and 80% prediction interval for each city, indicator and ONI scenario."""
    out = []
    t = table[table["season"] == season]
    for city, d in t.groupby("city"):
        X = _design(d)
        xtx_inv = np.linalg.inv(X.T @ X)
        max_oni = float(d["oni"].max())
        for ind in INDICATORS:
            y = d[ind].to_numpy(float)
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            resid = y - X @ beta
            sigma = np.sqrt(resid @ resid / (len(y) - 3))
            for oni in oni_values:
                x0 = np.array([1.0, year, oni])
                centre = float(x0 @ beta)
                half = Z80 * sigma * np.sqrt(1 + x0 @ xtx_inv @ x0)
                low = centre - half
                if ind != "tmax":
                    low = max(low, 0.0)  # counts and totals cannot go below zero
                out.append({"city": city, "season": season, "year": year, "oni": oni, "indicator": ind,
                            "expected": centre, "low80": low, "high80": centre + half,
                            "extrapolated": oni > max_oni, "max_oni_observed": max_oni})
    return pd.DataFrame(out)


def hindcast(table: pd.DataFrame, season: str, naive_window: int = 30) -> pd.DataFrame:
    """Leave-one-out skill: model error against a naive 'average of the last 30 years' guess."""
    out = []
    t = table[table["season"] == season]
    for city, d in t.groupby("city"):
        d = d.sort_values("year").reset_index(drop=True)
        X = _design(d)
        for ind in INDICATORS:
            y = d[ind].to_numpy(float)
            model_err, naive_err, inside = [], [], []
            for i in range(len(d)):
                past = d.index[(d["year"] < d.loc[i, "year"]) & (d["year"] >= d.loc[i, "year"] - naive_window)]
                if len(past) < 10:
                    continue
                keep = np.arange(len(d)) != i
                beta, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
                resid = y[keep] - X[keep] @ beta
                sigma = np.sqrt(resid @ resid / (keep.sum() - 3))
                pred = X[i] @ beta
                model_err.append(abs(y[i] - pred))
                naive_err.append(abs(y[i] - y[past].mean()))
                inside.append(abs(y[i] - pred) <= Z80 * sigma)
            out.append({"city": city, "season": season, "indicator": ind, "seasons_tested": len(model_err),
                        "model_mae": float(np.mean(model_err)), "naive_mae": float(np.mean(naive_err)),
                        "skill": 1 - float(np.mean(model_err)) / float(np.mean(naive_err)),
                        "share_inside_80": float(np.mean(inside))})
    return pd.DataFrame(out)


def analogs(table: pd.DataFrame, season: str, threshold: float = 1.5) -> pd.DataFrame:
    """Past seasons with a strong El Niño, with each indicator as observed and as the difference from what
    the long-term trend alone would have given that year (so old and recent seasons can be compared)."""
    out = []
    t = table[table["season"] == season]
    for city, d in t.groupby("city"):
        strong = d[d["oni"] >= threshold]
        for ind in INDICATORS:
            slope, intercept, *_ = stats.linregress(d["year"], d[ind])
            for _, r in strong.iterrows():
                out.append({"city": city, "season": season, "year": int(r["year"]), "oni": r["oni"],
                            "indicator": ind, "observed": r[ind],
                            "above_trend": r[ind] - (intercept + slope * r["year"])})
    return pd.DataFrame(out)


def model_params(table: pd.DataFrame, season: str) -> list[dict]:
    """Everything a web page needs to recompute the outlook for any ONI value: coefficients, residual
    spread and (X'X)^-1, per city and indicator."""
    out = []
    for city, d in table[table["season"] == season].groupby("city"):
        X = _design(d)
        xtx_inv = np.linalg.inv(X.T @ X)
        for ind in INDICATORS:
            y = d[ind].to_numpy(float)
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            resid = y - X @ beta
            out.append({"city": city, "season": season, "indicator": ind, "beta": beta.tolist(),
                        "sigma": float(np.sqrt(resid @ resid / (len(y) - 3))), "xtx_inv": xtx_inv.tolist(),
                        "max_oni": float(d["oni"].max()), "last_year": int(d["year"].max())})
    return out

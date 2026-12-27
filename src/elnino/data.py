"""Load NOAA's Oceanic Niño Index and the ERA5 daily series into tidy pandas tables."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
CITIES_FILE = ROOT / "config" / "cidades.csv"
SEASON_CENTRE = {"DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6,
                 "JJA": 7, "JAS": 8, "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12}


def oni() -> pd.DataFrame:
    """One row per three-month season, dated by its centre month. NOAA labels DJF with the January year."""
    df = pd.read_csv(RAW / "oni.ascii.txt", sep=r"\s+")
    df["month"] = df["SEAS"].map(SEASON_CENTRE)
    df["date"] = pd.to_datetime(dict(year=df["YR"], month=df["month"], day=1))
    return df.rename(columns={"SEAS": "season", "YR": "year", "ANOM": "oni"})[["date", "season", "year", "oni"]]


def phase(value: float) -> str:
    if value >= 0.5:
        return "El Niño"
    if value <= -0.5:
        return "La Niña"
    return "Neutro"


def weather() -> pd.DataFrame:
    frames = []
    for city in cities()["cidade"]:
        path = RAW / f"era5_{city.lower().replace(' ', '_')}.json"
        if not path.exists():
            continue  # a city just added to the list is downloaded by the next update run
        d = json.loads(path.read_text())
        df = pd.DataFrame(d["daily"]).rename(columns={
            "time": "date", "temperature_2m_max": "tmax", "temperature_2m_min": "tmin",
            "precipitation_sum": "rain"})
        df["date"] = pd.to_datetime(df["date"])
        df.insert(0, "city", d["city"])
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def cities() -> pd.DataFrame:
    """The list of cities in config/cidades.csv, in file order."""
    return pd.read_csv(CITIES_FILE)


def labels() -> dict:
    """City id to the name shown in charts, with accents."""
    c = cities()
    return dict(zip(c["cidade"], c["nome"]))

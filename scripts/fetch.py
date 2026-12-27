"""Download the raw inputs: NOAA's Oceanic Niño Index and daily ERA5 weather for six SP cities."""
import datetime as dt
import json
import os
import time
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
CITIES = {
    "Sao Paulo": (-23.50, -46.62),
    "Campinas": (-22.91, -47.06),
    "Ribeirao Preto": (-21.18, -47.81),
    "Presidente Prudente": (-22.12, -51.39),
    "Sao Jose dos Campos": (-23.18, -45.89),
    "Santos": (-23.96, -46.33),
}
START = "1950-01-01"
# ERA5 arrives about five days late; the weekly job asks for everything up to six days ago.
END = (os.environ.get("END_DATE") if os.environ.get("END_DATE", "auto") != "auto"
       else (dt.date.today() - dt.timedelta(days=6)).isoformat())
ONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"
ARCHIVE = ("https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}"
           "&start_date={start}&end_date={end}&daily=temperature_2m_max,temperature_2m_min,"
           "precipitation_sum&timezone=America%2FSao_Paulo")


def get(url, tries=4):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return r.read()
        except OSError:
            if attempt == tries - 1:
                raise
            time.sleep(30 * (attempt + 1))


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "oni.ascii.txt").write_bytes(get(ONI_URL))
    for name, (lat, lon) in CITIES.items():
        data = json.loads(get(ARCHIVE.format(lat=lat, lon=lon, start=START, end=END)))
        out = RAW / f"era5_{name.lower().replace(' ', '_')}.json"
        out.write_text(json.dumps({"city": name, "latitude": lat, "longitude": lon, "daily": data["daily"]}))
        print(name, len(data["daily"]["time"]))
        time.sleep(2)


if __name__ == "__main__":
    main()

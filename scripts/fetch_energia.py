"""Download ANEEL's outage records and keep only Enel SP (registered as ELETROPAULO), as one
de-duplicated table of interruptions: data/processed/energia_interrupcoes.parquet is NOT kept in git
(it is large); the daily and per-area summaries built from it are.

Until 2022 the cause field used " - " between its parts, later ";". ANEEL changed the layout in January 2026, so the two layouts are mapped to the same columns here.
"""
import json
import sys
import urllib.request
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "aneel"
OUT = ROOT / "data" / "interim"
YEARS = list(range(2018, 2027))  # 2017 has no Enel SP rows
PACKAGE = ("https://dadosabertos.aneel.gov.br/api/3/action/package_show?"
           "id=interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao")
OFFICIAL_PACKAGE = ("https://dadosabertos.aneel.gov.br/api/3/action/package_show?"
                    "id=indicadores-coletivos-de-continuidade-dec-e-fec")
OFFICIAL_FILE = "indicadores-continuidade-coletivos-2020-2029.parquet"
AGENT = "ELETROPAULO"

OLD = """
select distinct
  NumOrdemInterrupcao as interrupcao, IdeConjuntoUnidadeConsumidora as conjunto_id,
  trim(DscConjuntoUnidadeConsumidora) as conjunto, trim(DscAlimentadorSubestacao) as alimentador,
  DatInicioInterrupcao as inicio, DatFimInterrupcao as fim,
  NumUnidadeConsumidora as clientes_afetados, NumConsumidorConjunto as clientes_conjunto,
  DscTipoInterrupcao as tipo, IdeMotivoInterrupcao <> 0 as expurgada,
  upper(strip_accents(trim(split_part(replace(DscFatoGeradorInterrupcao, ' - ', ';'), ';', 3)))) as causa,
  upper(strip_accents(trim(split_part(replace(DscFatoGeradorInterrupcao, ' - ', ';'), ';', 4)))) as detalhe
from read_parquet({files}) where trim(SigAgente) = '{agent}'
"""
NEW = """
select distinct
  CodInterrupcao, CodConjUnidadeConsumidora, trim(DscConjuntoUnidadeConsumidora), trim(CodAlimentador),
  DatInicioInterrupcao, DatFimInterrupcao, QtdConsumidoresAfetados, QtdConsumidoresAtivos,
  DscFatoGeradorTipo, DscMotivoExpurgo <> 'Não houve Expurgo',
  upper(strip_accents(DscFatoGeradorCausa)), upper(strip_accents(DscFatoGeradorDetalhe))
from read_parquet({files}) where trim(SigAgente) = '{agent}'
"""


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(PACKAGE, timeout=120) as r:
        resources = json.load(r)["result"]["resources"]
    for res in resources:
        for year in YEARS:
            if res["format"] == "PARQUET" and res["name"].endswith(f"{year}.parquet"):
                path = RAW / f"interrupcoes-energia-eletrica-{year}.parquet"
                if path.exists() and year != max(YEARS):
                    continue  # past years do not change; the current one does
                print("downloading", path.name)
                urllib.request.urlretrieve(res["url"], path)
    # the official DEC indicator, to compare with the full count
    with urllib.request.urlopen(OFFICIAL_PACKAGE, timeout=120) as r:
        for res in json.load(r)["result"]["resources"]:
            if res["format"] == "PARQUET" and res["name"] == OFFICIAL_FILE.removesuffix(".parquet") + ".parquet":
                print("downloading", OFFICIAL_FILE)
                urllib.request.urlretrieve(res["url"], RAW / OFFICIAL_FILE)


WEATHER = ("https://archive-api.open-meteo.com/v1/archive?latitude=-23.55&longitude=-46.63"
           "&start_date=2018-01-01&end_date={end}&daily=precipitation_sum,wind_gusts_10m_max,"
           "temperature_2m_max&timezone=America%2FSao_Paulo")


def weather():
    """Daily rain, maximum gust and maximum temperature at central São Paulo, for the outage years."""
    import datetime as dt
    end = (dt.date.today() - dt.timedelta(days=6)).isoformat()
    with urllib.request.urlopen(WEATHER.format(end=end), timeout=180) as r:
        (ROOT / "data" / "raw" / "era5_sao_paulo_vento.json").write_bytes(r.read())


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    old = [str(RAW / f"interrupcoes-energia-eletrica-{y}.parquet") for y in YEARS if y < 2026]
    new = [str(RAW / f"interrupcoes-energia-eletrica-{y}.parquet") for y in YEARS if y >= 2026]
    sql = OLD.format(files=old, agent=AGENT) + " union all " + NEW.format(files=new, agent=AGENT)
    con = duckdb.connect()
    con.sql(f"copy ({sql}) to '{OUT / 'energia_interrupcoes.parquet'}' (format parquet)")
    print(con.sql(f"select year(inicio) ano, count(*) n from '{OUT / 'energia_interrupcoes.parquet'}' group by 1 order by 1"))


if __name__ == "__main__":
    if "--no-download" not in sys.argv:
        download()
        weather()
    build()

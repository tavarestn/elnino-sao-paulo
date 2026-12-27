"""Power cuts in Enel SP's area (ANEEL records) and the weather of the same day.

Main measure: customer-hours without power, the number of customers cut off times the hours until
power came back, summed over interruptions. Divided by the customers in an area, it gives the hours
an average customer of that area spent without power: the same idea as ANEEL's DEC indicator,
but counting every unplanned cut, including those ANEEL allows to be left out of the official
indicator ("expurgos", such as cuts on critical days or in emergencies).
"""
import json

import duckdb
import pandas as pd

from .data import ROOT

EVENTS = ROOT / "data" / "interim" / "energia_interrupcoes.parquet"
WEATHER = ROOT / "data" / "raw" / "era5_sao_paulo_vento.json"
WEATHER_CAUSES = ("VENTO", "ARVORE OU VEGETACAO", "DESCARGA ATMOSFERICA", "INUNDACAO", "ALAGAMENTO")
BASE = f"""
select *, clientes_afetados * date_diff('second', inicio, fim) / 3600.0 as clientes_horas,
       detalhe in {WEATHER_CAUSES} as clima
from '{EVENTS}'
where tipo = 'Não Programada' and fim > inicio
"""


def _con():
    con = duckdb.connect()
    con.sql(f"create view ev as {BASE}")
    return con


def last_complete_month() -> pd.Timestamp:
    """Records arrive by month; the last month in the file is taken as complete."""
    con = _con()
    last = con.sql("select max(inicio) from ev").fetchall()[0][0]
    return pd.Timestamp(last).to_period("M").to_timestamp(how="end").normalize()


def weather() -> pd.DataFrame:
    d = json.loads(WEATHER.read_text())["daily"]
    w = pd.DataFrame(d).rename(columns={"time": "data", "precipitation_sum": "chuva_mm",
                                         "wind_gusts_10m_max": "rajada_kmh", "temperature_2m_max": "tmax"})
    w["data"] = pd.to_datetime(w["data"])
    return w


def daily() -> pd.DataFrame:
    con = _con()
    d = con.sql("""
        select cast(inicio as date) as data, count(*) as interrupcoes,
               sum(clientes_horas) as clientes_horas,
               sum(clientes_horas) filter (where clima) as clientes_horas_clima,
               sum(clientes_horas) filter (where expurgada) as clientes_horas_expurgadas,
               max(clientes_afetados) as maior_interrupcao_clientes
        from ev group by 1 order by 1""").df()
    d["data"] = pd.to_datetime(d["data"])
    end = last_complete_month()
    w = weather()
    w = w[w["data"] <= end]
    out = w.merge(d, on="data", how="left").fillna(0)
    return out


def by_area() -> pd.DataFrame:
    """One row per area (conjunto elétrico) and year."""
    con = _con()
    return con.sql("""
        select conjunto_id, any_value(conjunto) as conjunto, year(inicio) as ano,
               max(clientes_conjunto) as clientes,
               sum(clientes_horas) as clientes_horas,
               sum(clientes_horas) / max(clientes_conjunto) as horas_por_cliente,
               sum(clientes_horas) filter (where clima) / sum(clientes_horas) as parcela_clima,
               coalesce(sum(clientes_horas) filter (where expurgada), 0) / sum(clientes_horas) as parcela_expurgada,
               median(date_diff('minute', inicio, fim)) filter (where clientes_afetados >= 100) as mediana_minutos_100_mais
        from ev group by conjunto_id, ano order by ano, horas_por_cliente desc""").df()


def worst_days(d: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    d = d.copy()
    d["ano"] = d["data"].dt.year
    totals = d.groupby("ano")["clientes_horas"].sum()
    top = d.nlargest(n, "clientes_horas").copy()
    top["parcela_do_ano"] = top["clientes_horas"] / top["ano"].map(totals)
    return top


def by_gust(d: pd.DataFrame) -> pd.DataFrame:
    bins = [0, 30, 40, 50, 60, 1000]
    labels = ["até 30", "30 a 40", "40 a 50", "50 a 60", "acima de 60"]
    g = d.assign(faixa=pd.cut(d["rajada_kmh"], bins, labels=labels, right=True))
    return (g.groupby("faixa", observed=False)["clientes_horas"]
            .agg(dias="size", mediana="median", media="mean").reset_index())


OFFICIAL = ROOT / "data" / "raw" / "aneel" / "indicadores-continuidade-coletivos-2020-2029.parquet"


def official_vs_full(area: pd.DataFrame) -> pd.DataFrame:
    """ANEEL's official DEC (hours without power per customer, after exclusions) next to the full count
    from the interruption records, per area and year. The official file has one value per month."""
    con = duckdb.connect()
    dec = con.sql(f"""
        select conjunto_id, ano, sum(valor) as dec_oficial, count(*) as meses from (
            select distinct IdeConjUndConsumidoras as conjunto_id, AnoIndice as ano,
                   NumPeriodoIndice as mes, VlrIndiceEnviado as valor
            from '{OFFICIAL}'
            where trim(SigAgente) = 'ELETROPAULO' and SigIndicador = 'DEC')
        group by 1, 2""").df()
    out = area.merge(dec, on=["conjunto_id", "ano"], how="inner")
    out["horas_fora_do_oficial"] = out["horas_por_cliente"] - out["dec_oficial"]
    return out[["conjunto_id", "conjunto", "ano", "meses", "clientes", "dec_oficial", "horas_por_cliente",
                "horas_fora_do_oficial"]]


def yearly(d: pd.DataFrame) -> pd.DataFrame:
    d = d.assign(ano=d["data"].dt.year)
    y = d.groupby("ano").agg(clientes_horas=("clientes_horas", "sum"), clima=("clientes_horas_clima", "sum"),
                             expurgadas=("clientes_horas_expurgadas", "sum"), interrupcoes=("interrupcoes", "sum"),
                             pior_dia=("clientes_horas", "max"), meses=("data", lambda s: s.dt.month.nunique()))
    y["sem_o_pior_dia"] = y["clientes_horas"] - y["pior_dia"]
    return y.reset_index()

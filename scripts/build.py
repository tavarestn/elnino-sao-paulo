"""Rebuild every processed table, the summary and the figures from data/raw."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from elnino import analysis, charts, data  # noqa: E402

OUT = ROOT / "data" / "processed"
FIG = ROOT / "docs" / "figures"


def main():
    oni = data.oni()
    weather = data.weather()
    table = analysis.seasonal_table(weather, oni)
    effects = analysis.effects(table)
    eras = analysis.eras(table)
    events = analysis.el_nino_events(oni)
    last_son = int(table.loc[table["season"] == "SON", "year"].max())
    spring = analysis.ranks(table, "SON", last_son)
    strong_spring = analysis.strong_vs_normal(table, "SON", "rain", exclude_year=last_son)
    strong_summer = analysis.strong_vs_normal(table, "DJF", "rain")

    OUT.mkdir(parents=True, exist_ok=True)
    oni.to_csv(OUT / "oni.csv", index=False)
    table.round(2).to_csv(OUT / "estacoes_por_cidade.csv", index=False)
    effects.round(4).to_csv(OUT / "efeitos_tendencia_el_nino.csv", index=False)
    eras.to_csv(OUT / "medias_por_fase_e_periodo.csv", index=False)
    events.to_csv(OUT / "eventos_el_nino.csv", index=False)
    spring.round(2).to_csv(OUT / f"primavera_{last_son}_ranking.csv", index=False)
    strong_spring.round(1).to_csv(OUT / "el_nino_forte_primavera.csv", index=False)
    strong_summer.round(1).to_csv(OUT / "el_nino_forte_verao.csv", index=False)

    djf_eras = eras[eras["season"] == "DJF"].groupby(["era", "phase"])["hot_days"].mean().unstack()
    summary = {
        "data_ate": weather["date"].max().strftime("%Y-%m-%d"),
        "oni_ultimo": {"estacao": f"{oni.iloc[-1]['season']} {int(oni.iloc[-1]['year'])}",
                       "valor": float(oni.iloc[-1]["oni"])},
        "maiores_el_ninos": events.head(5).to_dict(orient="records"),
        "primavera": {
            "ano": last_son,
            "cidades_recorde_dias_com_chuva": int((spring["rainy_days_rank"] == 1).sum()),
            "cidades_recorde_chuva_total": int((spring["rain_rank"] == 1).sum()),
            "por_cidade": spring[["city", "rain", "rain_rank", "rainy_days", "rainy_days_rank",
                                  "heavy_rain_days", "heavy_rain_days_rank"]].to_dict(orient="records"),
        },
        "el_nino_forte_primavera_acima_da_mediana": [int(strong_spring["n_above_median"].sum()),
                                                     int(strong_spring["n_strong"].sum())],
        "el_nino_forte_verao_acima_da_mediana": [int(strong_summer["n_above_median"].sum()),
                                                 int(strong_summer["n_strong"].sum())],
        "dias_calor_verao_por_fase_e_periodo": djf_eras.round(1).to_dict(),
    }
    previous = OUT / "summary.json"
    old_energy = json.loads(previous.read_text()).get("energia") if previous.exists() else None
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=float))

    charts.oni_history(oni, events, FIG / "01_el_nino_historico.png")
    charts.spring_rain(table, FIG / "02_primavera_chuva_el_nino.png")
    charts.spring_rainy_days(table, FIG / "03_primavera_dias_com_chuva.png")
    charts.heat_by_era(eras, FIG / "04_calor_verao_por_periodo.png")
    charts.trend_vs_elnino(effects, FIG / "05_aquecimento_vs_el_nino.png")
    energy = build_energy() or old_energy  # without the ANEEL download, keep the last published numbers
    if energy:
        summary["energia"] = energy
        (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str))
    print(json.dumps(summary, indent=1, ensure_ascii=False, default=float)[:2500])


def build_energy():
    """Enel SP outages: rebuilt only where scripts/fetch_energia.py has left the interim file."""
    from elnino import energia
    if not energia.EVENTS.exists():
        print("energia: interim file missing, keeping the committed tables")
        return None
    import pandas as pd
    d = energia.daily()
    area = energia.by_area()
    worst = energia.worst_days(d)
    gust = energia.by_gust(d)
    d.round(1).to_csv(OUT / "energia_diario.csv", index=False)
    area.round(3).to_csv(OUT / "energia_por_area_ano.csv", index=False)
    worst.round(3).to_csv(OUT / "energia_piores_dias.csv", index=False)
    gust.round(0).to_csv(OUT / "energia_por_rajada.csv", index=False)
    d["ano"] = d["data"].dt.year
    years = d.groupby("ano")[["clientes_horas", "clientes_horas_clima", "clientes_horas_expurgadas"]].sum()
    full = [y for y in years.index if y < d["data"].max().year or d["data"].max().month == 12]
    last_full = max(full)
    a = area[(area["ano"] == last_full) & (area["clientes"] >= 5000)].sort_values("horas_por_cliente")
    top3 = worst.head(3)
    charts.outages_daily(d, worst, FIG / "06_luz_temporais.png")
    charts.outages_by_area(area, last_full, FIG / "07_luz_por_area.png")
    charts.outages_by_gust(gust, FIG / "08_luz_vento.png")
    return {
        "dados_ate": d["data"].max().strftime("%Y-%m-%d"),
        "ultimo_ano_completo": int(last_full),
        "por_ano": {int(y): {"milhoes_clientes_horas": round(r.clientes_horas / 1e6, 1),
                             "parcela_clima": round(r.clientes_horas_clima / r.clientes_horas, 3),
                             "parcela_expurgada": round(r.clientes_horas_expurgadas / r.clientes_horas, 3)}
                    for y, r in years.iterrows()},
        "tres_piores_dias": [{"data": r.data.strftime("%Y-%m-%d"), "parcela_do_ano": round(r.parcela_do_ano, 3)}
                             for r in top3.itertuples()],
        "area_mais_atingida": {"area": a.iloc[-1]["conjunto"], "horas_por_cliente": round(a.iloc[-1]["horas_por_cliente"], 1)},
        "area_menos_atingida": {"area": a.iloc[0]["conjunto"], "horas_por_cliente": round(a.iloc[0]["horas_por_cliente"], 1)},
    }


if __name__ == "__main__":
    main()

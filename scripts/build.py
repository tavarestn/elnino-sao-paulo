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
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=float))

    charts.oni_history(oni, events, FIG / "01_el_nino_historico.png")
    charts.spring_rain(table, FIG / "02_primavera_chuva_el_nino.png")
    charts.spring_rainy_days(table, FIG / "03_primavera_dias_com_chuva.png")
    charts.heat_by_era(eras, FIG / "04_calor_verao_por_periodo.png")
    charts.trend_vs_elnino(effects, FIG / "05_aquecimento_vs_el_nino.png")
    print(json.dumps(summary, indent=1, ensure_ascii=False, default=float)[:2500])


if __name__ == "__main__":
    main()

"""The figures in docs/figures, drawn with matplotlib."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

WARM, COLD, GREY, INK, ACCENT = "#c2410c", "#1d4ed8", "#a3a3a3", "#1f2937", "#0d2619"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 14,
    "axes.titlelocation": "left", "figure.dpi": 150, "savefig.bbox": "tight",
})
from . import data as _data


def _labels(cities) -> dict:
    names = _data.labels()
    return {c: names.get(c, c) for c in cities}
SOURCE = "Fonte: NOAA CPC (ONI) e reanálise ERA5 via Open-Meteo. github.com/tavarestn/elnino-sao-paulo"


SOURCE_ENERGY = "Fonte: ANEEL, interrupções nas redes de distribuição; reanálise ERA5 via Open-Meteo. github.com/tavarestn/elnino-sao-paulo"


def _finish(fig, path: Path, subtitle: str | None = None, source: str = SOURCE):
    if subtitle:
        fig.text(0.0, -0.02, subtitle, fontsize=9, color="#525252", ha="left", va="top", wrap=True)
    fig.text(0.0, -0.08 if subtitle else -0.03, source, fontsize=8, color="#737373", ha="left", va="top")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def oni_history(oni: pd.DataFrame, events: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(11, 4.2))
    colors = np.where(oni["oni"] >= 0.5, WARM, np.where(oni["oni"] <= -0.5, COLD, GREY))
    ax.bar(oni["date"], oni["oni"], width=31, color=colors)
    for y in (0.5, -0.5):
        ax.axhline(y, color="#d4d4d4", lw=0.8, ls="--")
    for _, ev in events.head(5).iterrows():
        row = oni.loc[oni["oni"].eq(ev["peak_oni"]) & (oni["date"] >= ev["start"])].iloc[0]
        label = ev["peak_season"].split()[1] if not ev["ongoing"] else "2026"
        ax.annotate(f"{label}\n+{ev['peak_oni']:.2f}", (row["date"], ev["peak_oni"]), xytext=(0, 6),
                    textcoords="offset points", ha="center", fontsize=9, color=INK,
                    fontweight="bold" if ev["ongoing"] else "normal")
    ax.set_ylabel("Anomalia no Pacífico (°C)")
    ax.set_ylim(oni["oni"].min() - 0.3, oni["oni"].max() + 0.7)
    ax.set_title("O El Niño de 2026 é o mais forte desde 1950")
    _finish(fig, path, "Índice Oceânico Niño (ONI): temperatura da superfície do mar no Pacífico central, média de "
                       "3 meses, comparada ao normal. Laranja = El Niño (≥ +0,5 °C); azul = La Niña.")


def spring_rain(table: pd.DataFrame, path: Path, threshold: float = 1.5):
    t = table[table["season"] == "SON"]
    cities = [c for c in _data.cities()["cidade"] if c in set(t["city"])]
    label = _labels(cities)
    rows = int(np.ceil(len(cities) / 3))
    fig, axes = plt.subplots(rows, 3, figsize=(12, 3.3 * rows), sharex=True, squeeze=False)
    for ax in axes.flat[len(cities):]:
        ax.set_visible(False)
    for ax, city in zip(axes.flat, cities):
        d = t[t["city"] == city]
        median = d["rain"].median()
        strong = d["oni"] >= threshold
        ax.scatter(d.loc[~strong, "oni"], d.loc[~strong, "rain"], s=16, color=GREY, alpha=0.8)
        ax.scatter(d.loc[strong, "oni"], d.loc[strong, "rain"], s=26, color=WARM)
        last = d[d["year"] == d["year"].max()]
        ax.scatter(last["oni"], last["rain"], s=70, facecolor="none", edgecolor=INK, lw=1.5)
        ax.annotate(str(int(last["year"].iloc[0])), (last["oni"].iloc[0], last["rain"].iloc[0]),
                    xytext=(-8, 4), textcoords="offset points", ha="right", fontsize=9, fontweight="bold")
        ax.axhline(median, color="#d4d4d4", lw=0.8, ls="--")
        ax.axvline(threshold, color="#fde2d4", lw=6, zorder=0)
        ax.set_title(label[city], fontsize=11)
    for ax in axes[-1]:
        ax.set_xlabel("El Niño na primavera (ONI set-nov, °C)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Chuva set-nov (mm)")
    fig.suptitle("Com El Niño forte, a primavera paulista quase sempre chove acima do normal",
                 x=0.0, ha="left", fontweight="bold", fontsize=14)
    fig.tight_layout()
    _finish(fig, path, "Cada ponto é uma primavera desde 1950. Laranja = El Niño forte (ONI ≥ 1,5). "
                       "Linha tracejada = mediana da cidade.")


def heat_by_era(eras_df: pd.DataFrame, path: Path):
    d = eras_df[eras_df["season"] == "DJF"].groupby(["era", "phase"])["hot_days"].mean().unstack()
    d = d[["La Niña", "Neutro", "El Niño"]]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = np.arange(len(d.columns))
    w = 0.38
    palettes = [["#bfdbfe", "#e5e5e5", "#fed7aa"], [COLD, "#737373", WARM]]
    for i, (era, row) in enumerate(d.iterrows()):
        bars = ax.bar(x + (i - 0.5) * w, row.values, w, color=palettes[i])
        for b, v in zip(bars, row.values):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.0f}", ha="center", fontsize=10)
            ax.text(b.get_x() + b.get_width() / 2, 0.5, era.replace("-", "-\n"), ha="center", va="bottom",
                    fontsize=8, color=INK if i == 0 else "white")
    ax.set_xticks(x, d.columns)
    ax.set_ylabel("Dias de calor extremo por verão")
    ax.set_title("Hoje, um verão sem El Niño já é mais quente que um verão com El Niño antes de 1989")
    _finish(fig, path, f"Média das {eras_df['city'].nunique()} cidades. Dia de calor extremo = máxima acima da que só 10% dos dias de verão "
                       "passavam em 1961-1990, em cada cidade.")


def trend_vs_elnino(effects_df: pd.DataFrame, path: Path, oni_strong: float = 2.0):
    """Compare what 75 years of trend added with what a strong El Niño adds, per city."""
    items = [("DJF", "hot_days", "Dias de calor extremo no verão"),
             ("DJF", "warm_nights", "Noites abafadas no verão")]
    fig, axes = plt.subplots(1, 2, figsize=(12, 2.2 + 0.4 * len(set(effects_df["city"]))), sharey=True)
    cities = [c for c in _data.cities()["cidade"] if c in set(effects_df["city"])]
    label = _labels(cities)
    y = np.arange(len(cities))
    for ax, (season, ind, title) in zip(axes, items):
        e = effects_df[(effects_df["season"] == season) & (effects_df["indicator"] == ind)].set_index("city").loc[cities]
        trend = e["trend_per_decade"] * 7.5
        nino = e["per_oni"] * oni_strong
        ax.barh(y + 0.2, trend, 0.38, color=ACCENT, label="Aquecimento de 1951 a 2026")
        ax.barh(y - 0.2, nino, 0.38, color=WARM, label=f"Um El Niño forte (+{oni_strong:.0f} °C)")
        ax.set_yticks(y, [label[c] for c in cities])
        ax.set_title(title, fontsize=12)
        ax.set_xlabel("Dias a mais por verão")
        ax.axvline(0, color="#525252", lw=0.8)
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, loc="upper left", ncol=2,
               bbox_to_anchor=(0.0, 0.93), fontsize=10)
    fig.suptitle("O aquecimento de 75 anos pesa mais que um El Niño forte, de dia e de noite",
                 x=0.0, ha="left", fontweight="bold", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    _finish(fig, path, "Regressão de cada indicador no ano e no ONI de dez-fev, 1951-2026. O aquecimento é a tendência "
                       "por década vezes 7,5 décadas.")


def spring_rainy_days(table: pd.DataFrame, path: Path, city: str = "Sao Paulo"):
    d = table[(table["season"] == "SON") & (table["city"] == city)].sort_values("year")
    last = d["year"].max()
    colors = [INK if y == last else (WARM if o >= 1.5 else GREY) for y, o in zip(d["year"], d["oni"])]
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.bar(d["year"], d["rainy_days"], color=colors)
    top = d[d["year"] == last].iloc[0]
    ax.annotate(f"{last}: {int(top['rainy_days'])} dias", (last, top["rainy_days"]), xytext=(-6, 4),
                textcoords="offset points", ha="right", fontweight="bold")
    ax.set_ylim(0, d["rainy_days"].max() * 1.15)
    ax.set_ylabel("Dias com chuva (set-nov)")
    ax.set_title(f"Primavera de {last} em {_labels([city])[city]}: a de mais dias com chuva desde 1950")
    _finish(fig, path, "Dia com chuva = pelo menos 1 mm. Laranja = primaveras com El Niño forte (ONI ≥ 1,5).")


def outages_daily(d: pd.DataFrame, worst: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.bar(d["data"], d["clientes_horas"] / 1e6, width=1.0, color=GREY)
    for _, w in worst.head(3).iterrows():
        ax.bar(w["data"], w["clientes_horas"] / 1e6, width=3, color=WARM)
        ax.annotate(f"{w['data']:%d/%m/%Y}\n{w['parcela_do_ano']:.0%} do ano", (w["data"], w["clientes_horas"] / 1e6),
                    xytext=(6, -2), textcoords="offset points", fontsize=9, va="top")
    ax.set_ylabel("Milhões de clientes-hora sem luz")
    ax.set_title("Três temporais respondem por cerca de 40% das horas sem luz de cada ano")
    _finish(fig, path, "Área da Enel SP (24 municípios). Cada barra é um dia; clientes-hora = clientes sem luz × horas até a volta. "
                       "Só interrupções não programadas.", SOURCE_ENERGY)


def outages_by_area(area: pd.DataFrame, year: int, path: Path, n: int = 15):
    a = area[(area["ano"] == year) & (area["clientes"] >= 5000)].sort_values("horas_por_cliente")
    show = pd.concat([a.head(5), a.tail(n)])
    fig, ax = plt.subplots(figsize=(10, 7))
    y = np.arange(len(show))
    colors = [COLD] * 5 + [WARM] * n
    ax.barh(y, show["horas_por_cliente"], color=colors)
    for yi, (_, r) in zip(y, show.iterrows()):
        ax.text(r["horas_por_cliente"] + 0.8, yi, f"{r['horas_por_cliente']:.0f} h", va="center", fontsize=9)
    ax.set_yticks(y, [c.title() for c in show["conjunto"]])
    ax.axhline(4.5, color="#d4d4d4", lw=0.8, ls="--")
    ax.set_xlabel(f"Horas sem luz por cliente em {year}")
    ax.set_title(f"Quem mais ficou sem luz na área da Enel SP em {year}")
    _finish(fig, path, f"Laranja: as {n} áreas com mais horas sem luz por cliente; azul: as 5 com menos. "
                       "Área = conjunto elétrico da ANEEL, com 5 mil clientes ou mais.", SOURCE_ENERGY)


def outages_by_gust(g: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bars = ax.bar(g["faixa"].astype(str), g["mediana"] / 1e3, color=[GREY, GREY, "#f3b38f", WARM, "#7c2d12"])
    for b, (_, r) in zip(bars, g.iterrows()):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{r['mediana'] / 1e3:.0f} mil\n({r['dias']} dias)",
                ha="center", va="bottom", fontsize=9)
    ax.set_xlabel("Rajada máxima do dia (km/h, ERA5)")
    ax.set_ylabel("Mil clientes-hora sem luz (mediana)")
    ax.set_ylim(0, g["mediana"].max() / 1e3 * 1.3)
    ax.set_title("Rajadas fortes multiplicam as horas sem luz")
    _finish(fig, path, "Dias desde 2018, área da Enel SP. A ERA5 subestima rajadas: 11/10/2024 aparece com 42 km/h.",
            SOURCE_ENERGY)


def official_vs_real(s: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(10, 4.4))
    x = np.arange(len(s))
    w = 0.38
    b1 = ax.bar(x - w / 2, s["oficial"], w, color=GREY, label="Indicador oficial da ANEEL (DEC, com expurgos)")
    b2 = ax.bar(x + w / 2, s["real"], w, color=WARM, label="Todas as horas sem luz (registros de interrupção)")
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.3, f"{b.get_height():.1f}", ha="center", fontsize=9)
    labels = [f"{a}" + ("*" if m < 12 else "") for a, m in zip(s["ano"], s["meses"])]
    ax.set_xticks(x, labels)
    ax.set_ylabel("Horas sem luz por cliente no ano")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_title("O indicador oficial ficou parado enquanto as horas sem luz triplicaram")
    _finish(fig, path, "Enel SP, média ponderada pelos clientes de cada área. * ano incompleto (dados até o último mês publicado).",
            SOURCE_ENERGY)


def outages_by_year(y: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    worst = y["pior_dia"] / 1e6
    rest = (y["clientes_horas"] - y["pior_dia"]) / 1e6
    ax.bar(y["ano"], rest, color=GREY, label="Todos os outros dias")
    ax.bar(y["ano"], worst, bottom=rest, color=WARM, label="O pior dia do ano")
    for a, r, wv, m in zip(y["ano"], rest, worst, y["meses"]):
        ax.text(a, r + wv + 2, f"{r + wv:.0f}" + ("*" if m < 12 else ""), ha="center", fontsize=9)
    ax.set_ylabel("Milhões de clientes-hora sem luz")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_title("Desde 2023, a área da Enel SP passa o dobro ou o triplo de horas sem luz")
    _finish(fig, path, "Só interrupções não programadas. Mesmo sem o pior dia de cada ano, o total quase dobrou. * ano incompleto.",
            SOURCE_ENERGY)

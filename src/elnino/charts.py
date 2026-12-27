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
CITY_LABEL = {"Sao Paulo": "São Paulo", "Ribeirao Preto": "Ribeirão Preto",
              "Sao Jose dos Campos": "São José dos Campos", "Presidente Prudente": "Pres. Prudente",
              "Campinas": "Campinas", "Santos": "Santos"}
SOURCE = "Fonte: NOAA CPC (ONI) e reanálise ERA5 via Open-Meteo. github.com/tavarestn/elnino-sao-paulo"


def _finish(fig, path: Path, subtitle: str | None = None):
    if subtitle:
        fig.text(0.0, -0.02, subtitle, fontsize=9, color="#525252", ha="left", va="top", wrap=True)
    fig.text(0.0, -0.07 if subtitle else -0.03, SOURCE, fontsize=8, color="#737373", ha="left", va="top")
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
    cities = list(CITY_LABEL)
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.6), sharex=True)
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
        ax.set_title(CITY_LABEL[city], fontsize=11)
    for ax in axes[1]:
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
    _finish(fig, path, "Média das 6 cidades. Dia de calor extremo = máxima acima da que só 10% dos dias de verão "
                       "passavam em 1961-1990, em cada cidade.")


def trend_vs_elnino(effects_df: pd.DataFrame, path: Path, oni_strong: float = 2.0):
    """Compare what 75 years of trend added with what a strong El Niño adds, per city."""
    items = [("DJF", "hot_days", "Dias de calor extremo no verão"),
             ("DJF", "warm_nights", "Noites abafadas no verão")]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    cities = list(CITY_LABEL)
    y = np.arange(len(cities))
    for ax, (season, ind, title) in zip(axes, items):
        e = effects_df[(effects_df["season"] == season) & (effects_df["indicator"] == ind)].set_index("city").loc[cities]
        trend = e["trend_per_decade"] * 7.5
        nino = e["per_oni"] * oni_strong
        ax.barh(y + 0.2, trend, 0.38, color=ACCENT, label="Aquecimento de 1951 a 2026")
        ax.barh(y - 0.2, nino, 0.38, color=WARM, label=f"Um El Niño forte (+{oni_strong:.0f} °C)")
        ax.set_yticks(y, [CITY_LABEL[c] for c in cities])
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
    ax.set_title(f"Primavera de {last} em {CITY_LABEL[city]}: a de mais dias com chuva desde 1950")
    _finish(fig, path, "Dia com chuva = pelo menos 1 mm. Laranja = primaveras com El Niño forte (ONI ≥ 1,5).")

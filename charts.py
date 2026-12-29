"""Draw the three charts used in the README from data/health.db."""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
INK, MUTED, GRID, BLUE, ORANGE = "#191919", "#666666", "#e6e6e6", "#257de0", "#f47230"
SOURCE = "Source: DHS Program, Nigeria DHS surveys (api.dhsprogram.com). Children aged 12-23 months."
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11, "text.color": INK,
                     "axes.edgecolor": GRID, "xtick.color": MUTED, "ytick.color": MUTED})
connection = sqlite3.connect(ROOT / "data" / "health.db")


def pct(value):
    return f"{int(value + 0.5)}%"  # 86.5 becomes 87, not Python's 86


def values(indicator, area):
    return pd.read_sql("""SELECT s.year, f.value FROM fact_health f JOIN dim_survey s USING (survey_id)
                          WHERE f.indicator_id = ? AND f.area = ? AND f.survey_id LIKE '%DHS' ORDER BY s.year""",
                       connection, params=(indicator, area))


def canvas(title, subtitle, height, note=""):
    figure, axis = plt.subplots(figsize=(9, height), dpi=150)
    figure.subplots_adjust(left=0.13, right=0.86, top=1 - 1.05 / height, bottom=0.85 / height)
    figure.text(0.03, 1 - 0.38 / height, title, fontsize=15, fontweight="semibold")
    figure.text(0.03, 1 - 0.68 / height, subtitle, fontsize=11, color=MUTED)
    figure.text(0.03, 0.18 / height, (note + "\n" if note else "") + SOURCE, fontsize=8.5, color=MUTED)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(length=0)
    return figure, axis


def lines(filename, title, subtitle, series, note):
    figure, axis = canvas(title, subtitle, 5, note)
    for name, data, color, shift in series:
        axis.plot(data.year, data.value, color=color, linewidth=2, marker="o", markersize=8,
                  markeredgecolor="white", markeredgewidth=1.5, clip_on=False)
        last = data.iloc[-1]
        axis.annotate(f"{name} {pct(last.value)}", (last.year, last.value), xytext=(10, shift),
                      textcoords="offset points", va="center", annotation_clip=False)
        first = data.iloc[0]
        axis.annotate(pct(first.value), (first.year, first.value), xytext=(0, 9),
                      textcoords="offset points", ha="center", color=MUTED)
    axis.set(ylim=(0, 100), yticks=range(0, 101, 25), xticks=[2013, 2018, 2024, 2025])
    axis.set_yticklabels([f"{t}%" for t in range(0, 101, 25)])
    axis.set_xticks([2013, 2018, 2024, 2025], ["2013", "2018", "2024  ", "  2025"])
    axis.grid(axis="y", color=GRID, linewidth=0.8)
    axis.set_axisbelow(True)
    figure.savefig(ROOT / "charts" / filename)


top = pd.read_sql("""SELECT f.area, f.value FROM fact_health f JOIN dim_area a USING (area)
                     WHERE indicator_id = 'ZERO_DOSE' AND survey_id = 'NG2024DHS' AND level = 'State'
                     ORDER BY value DESC LIMIT 10""", connection)[::-1]
zero_ng = values("ZERO_DOSE", "Nigeria")
national = zero_ng[zero_ng.year == 2024].value.item()
figure, axis = canvas("In three states, more than 8 in 10 children missed their first DPT vaccine",
                      "Zero-dose children, ten worst states, 2024", 5.6)
axis.barh(top.area, top.value, height=0.58, color=BLUE)
for y, value in enumerate(top.value):
    axis.text(value + 1, y, pct(value), va="center")
axis.axvline(national, color=MUTED, linewidth=1.5, linestyle=(0, (6, 4)))
axis.text(national + 0.8, 9.62, f"Nigeria {pct(national)}", color=MUTED, fontsize=10)
axis.set(xlim=(0, 100), ylim=(-0.6, 10.1), xticks=[])
axis.spines["bottom"].set_visible(False)
axis.tick_params(axis="y", labelcolor=INK)
figure.savefig(ROOT / "charts" / "1_worst_states.png")

lines("2_kebbi_vs_nigeria.png", "Kebbi stays far behind the country on basic vaccination",
      "Zero-dose children (no first DPT vaccine)",
      [("Kebbi", values("ZERO_DOSE", "Kebbi"), BLUE, 0), ("Nigeria", zero_ng, ORANGE, 0)],
      "Kebbi 2025 is based on only 65 children, so treat the latest drop as uncertain.")
lines("3_why_zero_dose.png", "Polio drops hid how few Kebbi children got routine vaccines",
      "Children who had the first dose of each vaccine, Kebbi",
      [("Polio 1", values("CH_VACC_C_OP1", "Kebbi"), BLUE, 4), ("DPT 1", values("CH_VACC_C_DP1", "Kebbi"), ORANGE, -4)],
      "Any polio dose removes a child from \"no vaccines at all\", so that measure is not used here.")

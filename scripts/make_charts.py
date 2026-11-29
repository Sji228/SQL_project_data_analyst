"""Build the README charts from the query results in /results.

Run the queries in Project_SQL/, export each result to results/<query_name>.csv,
then: python scripts/make_charts.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "assets"
OUT.mkdir(exist_ok=True)

BLUE, BLUE_LIGHT = "#2a78d6", "#9ec5f4"
INK, INK_2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": GRID, "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "x", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True,
})


def titles(fig, title, subtitle):
    fig.text(0.02, 0.97, title, fontsize=15, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.905, subtitle, fontsize=10.5, color=INK_2, va="top")


def hbar(df, label, value, title, subtitle, fname, fmt, xlabel, highlight=None, height=5.6,
         fmt_axis=lambda v: f"{v:,.0f}"):
    df = df.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, height))
    colors = [BLUE if (highlight is None or s in highlight) else BLUE_LIGHT for s in df[label]]
    bars = ax.barh(df[label], df[value], color=colors, height=0.62)
    for b, v in zip(bars, df[value]):
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, "  " + fmt(v),
                va="center", fontsize=9.5, color=INK_2)
    ax.set_xlabel(xlabel)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: fmt_axis(v)))
    ax.tick_params(axis="y", length=0)
    ax.margins(x=0.12)
    titles(fig, title, subtitle)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    fig.savefig(OUT / fname, dpi=160)
    plt.close(fig)


money = lambda v: f"${v / 1000:,.0f}k"

# 1 - skills behind the top 10 paying remote jobs
q1 = pd.read_csv(RES / "1_top_paying_jobs_skills.csv")
cnt = q1.groupby("skills")["job_id"].nunique().sort_values(ascending=False).head(10).reset_index()
hbar(cnt, "skills", "job_id",
     "Skills behind the 10 best-paid remote Data Analyst jobs",
     r"Postings that list each skill (8 of the 10 list skills; salaries \$184k-\$256k)",
     "1_top_paying_jobs_skills.png", lambda v: f"{v:.0f} / 8", "Postings")

# 3 - most demanded skills in Poland
q3 = pd.read_csv(RES / "3_top_demanded_skills_poland.csv")
TOTAL_PL = 3179  # Data Analyst postings with job_country = 'Poland'
count_by_pct = dict(zip(q3["demand_pct"], q3["demand_count"]))
hbar(q3, "skills", "demand_pct",
     "Most in-demand skills for Data Analysts in Poland",
     f"Share of Polish Data Analyst postings mentioning each skill (out of {TOTAL_PL:,})",
     "3_top_demanded_skills_poland.png",
     lambda v: f"{v:.0f}%  ({count_by_pct[v]:,})", "Share of postings",
     highlight={"sql", "excel", "python"}, fmt_axis=lambda v: f"{v:.0f}%")

# 4 - highest paying skills
q4 = pd.read_csv(RES / "4_top_paying_skills.csv").head(15)
premium = dict(zip(q4["avg_salary"], q4["pay_premium_pct"]))
hbar(q4, "skills", "avg_salary",
     "Highest-paying skills for Data Analysts",
     "Avg yearly salary of postings with the skill vs. the average Data Analyst salary\n"
     "Global data, ~80% US postings: read it as a ranking, not as Polish pay",
     "4_top_paying_skills.png", lambda v: f"{money(v)}  (+{premium[v]:.0f}%)",
     "Average yearly salary (USD)", height=6.4, fmt_axis=money)

# 5 - optimal skills: demand in Poland vs. relative pay
q5 = pd.read_csv(RES / "5_optimal_skills.csv")
q4_all = pd.read_csv(RES / "4_top_paying_skills.csv")
# overall average Data Analyst salary, recovered from each skill's avg salary and its premium
AVG_ALL = (q4_all["avg_salary"] / (1 + q4_all["pay_premium_pct"] / 100)).median()
fig, ax = plt.subplots(figsize=(9, 6.2))
ax.grid(axis="both")
ax.axhline(AVG_ALL, color=INK_2, linewidth=1, linestyle=(0, (4, 3)), zorder=2)
ax.text(54, AVG_ALL, f"avg Data Analyst salary {money(AVG_ALL)} ", ha="right", va="bottom",
        fontsize=9, color=INK_2)
core = {"sql", "excel", "python", "tableau", "power bi"}
ax.scatter(q5["demand_pct"], q5["avg_salary"], s=70, zorder=3, edgecolor=SURFACE, linewidth=2,
           color=[BLUE if s in core else BLUE_LIGHT for s in q5["skills"]])
offsets = {"aws": (7, -4), "azure": (7, -4), "gcp": (7, -4), "r": (7, -4), "vba": (7, -13),
           "sap": (7, 2), "power bi": (7, -12), "powerpoint": (7, -4), "tableau": (7, 2),
           "python": (7, 2), "sql": (-8, 8), "excel": (7, -4)}
for _, r in q5.iterrows():
    ax.annotate(r["skills"], (r["demand_pct"], r["avg_salary"]),
                xytext=offsets.get(r["skills"], (7, 3)), textcoords="offset points",
                fontsize=10, color=INK, ha="right" if r["skills"] == "sql" else "left")
ax.set_xlim(0, 55)
ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: money(v)))
ax.set_xlabel("Demand: share of Polish Data Analyst postings asking for the skill")
ax.set_ylabel("Average yearly salary (global, mostly US)")
ax.spines["left"].set_visible(True)
titles(fig, "Optimal skills: in demand in Poland vs. how well they pay",
       "Skills in 5%+ of Polish postings. Right = more jobs here, higher = better relative pay")
fig.tight_layout(rect=(0, 0, 1, 0.88))
fig.savefig(OUT / "5_optimal_skills.png", dpi=160)
plt.close(fig)

print("Charts written to", OUT)

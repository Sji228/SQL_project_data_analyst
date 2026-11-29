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
hbar(q3, "skills", "demand_count",
     "Most in-demand skills for Data Analysts in Poland",
     f"Polish Data Analyst postings mentioning each skill (out of {TOTAL_PL:,})",
     "3_top_demanded_skills_poland.png",
     lambda v: f"{v:,.0f}  ({v / TOTAL_PL:.0%})", "Postings",
     highlight={"sql", "excel", "python"})

# 4 - highest paying skills
q4 = pd.read_csv(RES / "4_top_paying_skills.csv").head(15)
hbar(q4, "skills", "avg_salary",
     "Highest-paying skills for Data Analysts",
     "Average yearly salary of postings with the skill (global, skills in 10+ salaried postings)",
     "4_top_paying_skills.png", money, "Average yearly salary (USD)", height=6.2, fmt_axis=money)

# 5 - optimal skills: demand in Poland vs. salary
q5 = pd.read_csv(RES / "5_optimal_skills.csv").drop_duplicates("skills")
fig, ax = plt.subplots(figsize=(9, 6.2))
ax.grid(axis="both")
ax.scatter(q5["demand_count"], q5["avg_salary"], s=60, color=BLUE,
           edgecolor=SURFACE, linewidth=2, zorder=3)
label = set(q5["skills"])
offsets = {"r": (6, -12), "power bi": (6, -12), "gcp": (6, -12), "git": (-24, 4),
           "snowflake": (6, -12), "looker": (6, -10), "oracle": (-40, -3), "jira": (6, 2),
           "bigquery": (6, 2), "flow": (6, 2), "go": (-18, -3)}
for _, r in q5[q5["skills"].isin(label)].iterrows():
    ax.annotate(r["skills"], (r["demand_count"], r["avg_salary"]),
                xytext=offsets.get(r["skills"], (6, 4)), textcoords="offset points",
                fontsize=9.5, color=INK)
ax.set_xscale("log")
ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: money(v)))
ax.set_xlabel("Demand: Polish Data Analyst postings mentioning the skill (log scale)")
ax.set_ylabel("Average yearly salary (global, USD)")
ax.spines["left"].set_visible(True)
titles(fig, "Optimal skills: in demand in Poland vs. how well they pay",
       "Top 25 skills by Polish demand. Right = more jobs, higher = better pay")
fig.tight_layout(rect=(0, 0, 1, 0.88))
fig.savefig(OUT / "5_optimal_skills.png", dpi=160)
plt.close(fig)

print("Charts written to", OUT)

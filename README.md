# Data Analyst Job Market Analysis (SQL)

An SQL analysis of **~787,000 tech job postings from 2023** (about 197,000 of them Data Analyst roles) to answer one practical question:

> **If I want to become a Data Analyst in Poland, which skills should I learn first, and which ones pay the most?**

All of the analysis is written in **PostgreSQL**. The charts are built from the query results with a short Python script.

*The dataset comes from Luke Barousse's [SQL for Data Analytics](https://www.lukebarousse.com/sql) course. I re-focused the analysis on the Polish market and added the salary data checks in [query 6](Project_SQL/6_salary_data_checks.sql).*

---

## Key findings

| # | Question | Answer |
|---|----------|--------|
| 1 | What skills do the best-paid remote Data Analyst jobs ask for? | **SQL** (in all 8 that list skills), **Python** (7), **Tableau** (6) |
| 2 | What do the lowest-paid remote roles look like? | $25k–$47.5k a year, mostly generic "Data Analyst" titles and contract work |
| 3 | What is most in demand in **Poland**? | **SQL** is in 50% of postings, then **Excel** (37%) and **Python** (30%) |
| 4 | Which skills pay the most? | Big-data and ML tools: **Kafka**, **PyTorch**, **TensorFlow**, **Airflow**, **PySpark**: 20–38% above the average Data Analyst salary |
| 5 | What is the best skill to learn (in demand in Poland *and* well paid)? | **SQL + Excel** to get in, **Python** for the best demand/pay mix, then **Tableau / Power BI**, then cloud (**Azure / AWS / GCP**) |
| 6 | Can the salary data be trusted for Poland? | Only as a **ranking**: ~80% of salaries are from US postings, but the skill ranking holds outside the US (correlation 0.66) |

---

## Dataset

Four tables in a star schema:

```
skills_dim ──skill_id── skills_job_dim ──job_id── job_postings_fact ──company_id── company_dim
```

| Table | Rows | What it holds |
|-------|-----:|---------------|
| `job_postings_fact` | 787,686 | One row per posting: title, location, country, schedule, remote flag, salary |
| `company_dim` | 140,033 | Company names |
| `skills_dim` | 259 | Skill names and type (programming, cloud, analyst tools, ...) |
| `skills_job_dim` | 3,669,604 | Which skills each posting asks for |

Postings come from 160 countries and cover Dec 2022 to Dec 2023. Salaries are yearly averages in USD.

**The limitation that shaped the analysis:** only **43 of 3,179** Polish Data Analyst postings state a salary, and their median is **~$89k a year**: US level, far above what this role pays in Poland. Polish salaries in this dataset can't be trusted, so:

- **Demand** is measured on Polish postings (3,179 of them, plenty).
- **Pay** comes from all ~5,400 salaried Data Analyst postings, ~80% of which are from the US. The dollar amounts are therefore **US-level pay**; what carries over to Poland is **which skills pay more than others**. Query 6 checks that this ranking really holds outside the US.

---

## The analysis

### 1. Skills behind the top-paying remote jobs
[`1_top_paying_jobs_skills.sql`](Project_SQL/1_top_paying_jobs_skills.sql): a CTE picks the 10 best-paid remote (`'Anywhere'`) Data Analyst postings, then joins their required skills. Fully remote postings are the part of the global market you can apply to from Poland.

```sql
WITH top_paying_jobs AS (
    SELECT job_id, job_title, salary_year_avg, name AS company_name
    FROM job_postings_fact
    LEFT JOIN company_dim ON job_postings_fact.company_id = company_dim.company_id
    WHERE job_title_short = 'Data Analyst'
      AND job_location = 'Anywhere'
      AND salary_year_avg IS NOT NULL
    ORDER BY salary_year_avg DESC
    LIMIT 10
)
SELECT top_paying_jobs.*, skills
FROM top_paying_jobs
INNER JOIN skills_job_dim ON top_paying_jobs.job_id = skills_job_dim.job_id
INNER JOIN skills_dim     ON skills_job_dim.skill_id = skills_dim.skill_id
ORDER BY salary_year_avg DESC;
```

![Skills behind the top-paying jobs](assets/1_top_paying_jobs_skills.png)

**Takeaway:** the top roles ($184k–$256k, mostly Director or Principal level) are built on **SQL, Python and Tableau**, often together with cloud data tools (Snowflake, Databricks, AWS/Azure). Two of the 10 postings list no skills, so every listed skill is out of 8 postings that do.

---

### 2. The bottom end of the salary range
[`2_bottom_paying_jobs.sql`](Project_SQL/2_bottom_paying_jobs.sql): the same filter, sorted ascending.

| Job title | Schedule | Salary |
|-----------|----------|-------:|
| Research Scientist | Full-time | $25,000 |
| Data Analyst | Contractor | $35,000 |
| Financial Data Analyst | Full-time | $36,000 |
| Remote Data Analyst | Full-time | $39,000 |
| Data Quality Analyst (Fraud Prevention) | Full-time | $40,000 |
| Ecommerce Business Analyst/Data Analyst | Contractor | $41,000 |
| Data Analyst-Operations | Full-time | $42,500 |
| Data Analyst | Full-time | $46,500 |
| Financial Data Analyst | Full-time | $47,500 |
| Data Analyst | Full-time | $47,500 |

**Takeaway:** the gap between the top and bottom remote roles is about **10×**. Low-end roles have generic titles, include contract work, and several come through recruiting agencies. Seniority and specialisation drive pay much more than the job title "Data Analyst" itself.

---

### 3. Most in-demand skills in Poland
[`3_top_demanded_skills_poland.sql`](Project_SQL/3_top_demanded_skills_poland.sql): counts postings per skill and divides by all Polish Data Analyst postings (a scalar subquery) to get a share.

```sql
SELECT
    skills,
    COUNT(skills_job_dim.job_id) AS demand_count,
    ROUND(100.0 * COUNT(skills_job_dim.job_id) / (
        SELECT COUNT(*) FROM job_postings_fact
        WHERE job_title_short = 'Data Analyst' AND job_country = 'Poland'
    ), 1) AS demand_pct
FROM job_postings_fact
INNER JOIN skills_job_dim ON job_postings_fact.job_id = skills_job_dim.job_id
INNER JOIN skills_dim     ON skills_job_dim.skill_id = skills_dim.skill_id
WHERE job_title_short = 'Data Analyst'
  AND job_country = 'Poland'
GROUP BY skills
ORDER BY demand_count DESC
LIMIT 10;
```

![Most in-demand skills in Poland](assets/3_top_demanded_skills_poland.png)

**Takeaway:** **SQL is asked for in half of all Polish Data Analyst postings.** Excel is still a core tool (37%) and Python is close behind (30%). Tableau and Power BI are almost level (22% vs 20%). **SAP** ranks higher than it would globally. That fits Poland's large shared-services / business-services (SSC/GBS) sector.

> Filtering on `job_country` instead of `job_location = 'Poland'` matters a lot here. Most postings are tagged with a city (`'Warsaw, Poland'`, `'Kraków, Poland'`, ...), so the location filter only matched **215 of 3,179** Polish postings.

---

### 4. Highest-paying skills
[`4_top_paying_skills.sql`](Project_SQL/4_top_paying_skills.sql): the average salary per skill, keeping only skills that appear in at least 10 salaried postings, plus how far each one sits above the average Data Analyst salary ($93.9k).

```sql
WITH overall AS (
    SELECT AVG(salary_year_avg) AS avg_salary_all
    FROM job_postings_fact
    WHERE job_title_short = 'Data Analyst' AND salary_year_avg IS NOT NULL
)
SELECT
    skills,
    ROUND(AVG(salary_year_avg), 0) AS avg_salary,
    COUNT(skills_job_dim.job_id) AS salaried_postings,
    ROUND(100.0 * (AVG(salary_year_avg) - avg_salary_all) / avg_salary_all, 1) AS pay_premium_pct
FROM job_postings_fact
INNER JOIN skills_job_dim ON job_postings_fact.job_id = skills_job_dim.job_id
INNER JOIN skills_dim     ON skills_job_dim.skill_id = skills_dim.skill_id
CROSS JOIN overall
WHERE job_title_short = 'Data Analyst'
  AND salary_year_avg IS NOT NULL
GROUP BY skills, avg_salary_all
HAVING COUNT(skills_job_dim.job_id) >= 10
ORDER BY avg_salary DESC
LIMIT 25;
```

![Highest-paying skills](assets/4_top_paying_skills.png)

**Takeaway:** the best-paid skills sit where analytics meets **data engineering and ML**: streaming (Kafka), pipelines (Airflow, PySpark, Spark), ML frameworks (PyTorch, TensorFlow) and cloud (GCP), at **20–38% above** the average Data Analyst salary. The premium is the part to read for Poland; the dollar amounts are US-level. Without the `HAVING` filter the ranking falls apart: SVN tops it at $400k from a single posting.

---

### 5. Optimal skills: demand × pay
[`5_optimal_skills.sql`](Project_SQL/5_optimal_skills.sql): three CTEs (total Polish postings, demand per skill in Poland, average salary per skill) joined on `skill_id`. Only skills that appear in **at least 5% of Polish postings** stay in: a skill nobody here asks for isn't worth learning first, however well it pays. The rest are ranked by pay.

```sql
WITH total_poland AS (
    SELECT COUNT(*) AS total_postings
    FROM job_postings_fact
    WHERE job_title_short = 'Data Analyst' AND job_country = 'Poland'
), skills_demand AS (
    SELECT skills_dim.skill_id, skills_dim.skills,
           COUNT(skills_job_dim.job_id) AS demand_count
    FROM job_postings_fact
    INNER JOIN skills_job_dim ON job_postings_fact.job_id = skills_job_dim.job_id
    INNER JOIN skills_dim     ON skills_job_dim.skill_id = skills_dim.skill_id
    WHERE job_title_short = 'Data Analyst' AND job_country = 'Poland'
    GROUP BY skills_dim.skill_id, skills_dim.skills
), average_salary AS (
    SELECT skills_job_dim.skill_id,
           ROUND(AVG(salary_year_avg), 0) AS avg_salary,
           COUNT(skills_job_dim.job_id) AS salaried_postings
    FROM job_postings_fact
    INNER JOIN skills_job_dim ON job_postings_fact.job_id = skills_job_dim.job_id
    WHERE job_title_short = 'Data Analyst' AND salary_year_avg IS NOT NULL
    GROUP BY skills_job_dim.skill_id
    HAVING COUNT(skills_job_dim.job_id) >= 10
)
SELECT skills_demand.skill_id, skills_demand.skills, demand_count,
       ROUND(100.0 * demand_count / total_postings, 1) AS demand_pct,
       avg_salary, salaried_postings
FROM skills_demand
INNER JOIN average_salary ON skills_demand.skill_id = average_salary.skill_id
CROSS JOIN total_poland
WHERE 100.0 * demand_count / total_postings >= 5
ORDER BY avg_salary DESC;
```

![Optimal skills](assets/5_optimal_skills.png)

**Takeaway:**
- **SQL** is the must-have: in half of Polish postings and paid a little above average.
- **Excel** gets you in the door (37% of postings) but sits at the bottom of the pay range.
- **Python** gives the best balance: asked for in 30% of postings *and* paid ~8% above average.
- **Tableau or Power BI**: each is in ~20% of postings, so learning one of them is enough to start. Tableau pays slightly more in this (mostly US) data.
- **Cloud (Azure, AWS, GCP)** pays the most, but only 6–9% of Polish postings ask for it. It's the next step, not the first one.

---

### 6. Checking the salary data
[`6_salary_data_checks.sql`](Project_SQL/6_salary_data_checks.sql): two checks before trusting queries 4 and 5.

**6a. Where do the salaries come from?** Salaried postings and median salary per country, with each country's share of all salaried postings (a window function over the grouped counts).

| Country | Salaried postings | Share of all salaried | Median salary |
|---------|------------------:|----------------------:|--------------:|
| United States | 4,362 | 79.8% | $90,000 |
| Sudan | 122 | 2.2% | $90,000 |
| India | 94 | 1.7% | $100,500 |
| United Kingdom | 72 | 1.3% | $87,750 |
| ... | | | |
| Poland | 43 | 0.8% | $89,100 |

Medians close to or above the US level in India, Sudan or Poland don't look like local pay, so the absolute numbers outside the US can't be taken at face value.

**6b. Does the skill ranking hold outside the US?** Average salary per skill computed separately for US and non-US postings (`FILTER`), then their correlation (`CORR`) across the 62 skills with 10+ salaried postings in both groups: **0.66**. The levels differ, but skills that pay more in the US mostly pay more elsewhere too, so using the global ranking for Poland is reasonable.

---

## What I learned

- **Joins across a star schema**: fact ↔ bridge ↔ dimension tables (`INNER` vs `LEFT JOIN` and when each one drops rows)
- **CTEs** to break a question into readable steps and join several aggregations together
- **Aggregation**: `GROUP BY`, `COUNT`, `AVG`, `ROUND`, and using `HAVING` to drop small, noisy groups
- **Percentages and comparisons**: scalar subqueries and `CROSS JOIN` with a one-row CTE to turn counts into shares and averages into premiums
- **Window functions and statistics in SQL**: `SUM(...) OVER ()`, `PERCENTILE_CONT`, `FILTER`, `CORR`
- **Checking the data before trusting a result.** Three of my first answers were wrong or misleading because of data quirks: city-level locations, single-posting outliers, and "Polish" salaries at US level. Looking at the raw values fixed all three.
- **Database setup**: creating tables with primary and foreign keys, indexes, and bulk-loading CSVs with `COPY`

## Repository structure

```
├── Project_SQL/          # Analysis queries 1-5 and the data checks (6)
├── sql_load/             # Create the database and tables, load the CSVs
├── results/              # Each query's output as CSV
├── assets/               # Charts used in this README
└── scripts/make_charts.py
```

## Reproduce it

1. Install PostgreSQL and run the scripts in `sql_load/` in order (1 → 3). In `3_modify_tables.sql`, change the `COPY ... FROM` paths to wherever your CSV files are.
2. Run the queries in `Project_SQL/` and export each result to `results/<query_name>.csv` (query 6 has two parts: `6a_salary_by_country.csv` and `6b_salary_ranking_us_vs_non_us.csv`).
3. Rebuild the charts:
   ```bash
   pip install pandas matplotlib
   python scripts/make_charts.py
   ```

**Tools:** PostgreSQL · VS Code (SQLTools) · Git & GitHub · Python (pandas, matplotlib) for the charts

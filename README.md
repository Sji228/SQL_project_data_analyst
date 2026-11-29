# Data Analyst Job Market Analysis (SQL)

An SQL analysis of **~787,000 tech job postings from 2023** (about 197,000 of them Data Analyst roles) to answer one practical question:

> **If I want to become a Data Analyst in Poland, which skills should I learn first, and which ones pay the most?**

All of the analysis is written in **PostgreSQL**. The charts are built from the query results with a short Python script.

---

## Key findings

| # | Question | Answer |
|---|----------|--------|
| 1 | What skills do the best-paid remote Data Analyst jobs ask for? | **SQL** (in all 8 that list skills), **Python** (7), **Tableau** (6) |
| 2 | What do the lowest-paid remote roles look like? | $25k–$47.5k a year, mostly generic "Data Analyst" titles and contract work |
| 3 | What is most in demand in **Poland**? | **SQL** is in 50% of postings, then **Excel** (37%) and **Python** (30%) |
| 4 | Which skills pay the most? | Big-data and ML tools: **Kafka**, **PyTorch**, **TensorFlow**, **Airflow**, **PySpark**, around $113k–$130k |
| 5 | What is the best skill to learn (high demand *and* good pay)? | **SQL + Python** first, then **Tableau / Power BI**, then a cloud platform (**Azure / AWS / GCP**) |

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

**A limitation that shaped the analysis:** only **43 of 3,179** Polish Data Analyst postings state a salary. That's enough to count demand in Poland, but not to rank skills by Polish pay. So **demand** is measured on Polish postings and **salary** on all ~5,400 salaried Data Analyst postings worldwide.

---

## The analysis

### 1. Skills behind the top-paying remote jobs
[`1_top_paying_jobs_skills.sql`](Project_SQL/1_top_paying_jobs_skills.sql): a CTE picks the 10 best-paid remote (`'Anywhere'`) Data Analyst postings, then joins their required skills.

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
[`3_top_demanded_skills_poland.sql`](Project_SQL/3_top_demanded_skills_poland.sql)

```sql
SELECT skills, COUNT(skills_job_dim.job_id) AS demand_count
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

**Takeaway:** **SQL is asked for in half of all Polish Data Analyst postings.** Excel is still a core tool (37%) and Python is close behind (30%). **SAP** ranks higher than it would globally. That fits Poland's large shared-services / business-services (SSC/GBS) sector.

> Filtering on `job_country` instead of `job_location = 'Poland'` matters a lot here. Most postings are tagged with a city (`'Warsaw, Poland'`, `'Kraków, Poland'`, ...), so the location filter only matched **215 of 3,179** Polish postings.

---

### 4. Highest-paying skills
[`4_top_paying_skills.sql`](Project_SQL/4_top_paying_skills.sql): the average salary per skill, keeping only skills that appear in at least 10 salaried postings.

```sql
SELECT skills, ROUND(AVG(salary_year_avg), 0) AS avg_salary
FROM job_postings_fact
INNER JOIN skills_job_dim ON job_postings_fact.job_id = skills_job_dim.job_id
INNER JOIN skills_dim     ON skills_job_dim.skill_id = skills_dim.skill_id
WHERE job_title_short = 'Data Analyst'
  AND salary_year_avg IS NOT NULL
GROUP BY skills
HAVING COUNT(skills_job_dim.job_id) >= 10
ORDER BY avg_salary DESC
LIMIT 25;
```

![Highest-paying skills](assets/4_top_paying_skills.png)

**Takeaway:** the best-paid skills sit where analytics meets **data engineering and ML**: streaming (Kafka), pipelines (Airflow, PySpark, Spark), ML frameworks (PyTorch, TensorFlow) and cloud (GCP). Without the `HAVING` filter the ranking falls apart: SVN tops it at $400k from a single posting.

---

### 5. Optimal skills: demand × salary
[`5_optimal_skills.sql`](Project_SQL/5_optimal_skills.sql): two CTEs (demand in Poland, global average salary) joined on `skill_id`.

```sql
WITH skills_demand AS (
    SELECT skills_dim.skill_id, skills_dim.skills,
           COUNT(skills_job_dim.job_id) AS demand_count
    FROM job_postings_fact
    INNER JOIN skills_job_dim ON job_postings_fact.job_id = skills_job_dim.job_id
    INNER JOIN skills_dim     ON skills_job_dim.skill_id = skills_dim.skill_id
    WHERE job_title_short = 'Data Analyst' AND job_country = 'Poland'
    GROUP BY skills_dim.skill_id
), average_salary AS (
    SELECT skills_job_dim.skill_id, ROUND(AVG(salary_year_avg), 0) AS avg_salary
    FROM job_postings_fact
    INNER JOIN skills_job_dim ON job_postings_fact.job_id = skills_job_dim.job_id
    WHERE job_title_short = 'Data Analyst' AND salary_year_avg IS NOT NULL
    GROUP BY skills_job_dim.skill_id
)
SELECT skills_demand.skill_id, skills_demand.skills, demand_count, avg_salary
FROM skills_demand
INNER JOIN average_salary ON skills_demand.skill_id = average_salary.skill_id
ORDER BY demand_count DESC, avg_salary DESC
LIMIT 25;
```

![Optimal skills](assets/5_optimal_skills.png)

**Takeaway:**
- **Python** gives the best balance: high demand *and* above-average pay (~$101.5k).
- **SQL** is the must-have. It's the most demanded skill by far and pays close to the market average.
- **Excel** gets you in the door but sits at the bottom of the pay range (~$86k).
- **Cloud (Azure, AWS, GCP)** and modern data tools (**Snowflake, Spark, BigQuery, Looker**) are in less demand but pay $104k–$113k. They're the natural next step.

---

## What I learned

- **Joins across a star schema**: fact ↔ bridge ↔ dimension tables (`INNER` vs `LEFT JOIN` and when each one drops rows)
- **CTEs** to break a question into readable steps and join two aggregations together
- **Aggregation**: `GROUP BY`, `COUNT`, `AVG`, `ROUND`, and using `HAVING` to drop small, noisy groups
- **Checking the data before trusting a result.** Two of my first answers were wrong because of data quirks (city-level locations, single-posting outliers). Looking at the raw values fixed both.
- **Database setup**: creating tables with primary and foreign keys, indexes, and bulk-loading CSVs with `COPY`

## Repository structure

```
├── Project_SQL/          # The 5 analysis queries
├── sql_load/             # Create the database and tables, load the CSVs
├── results/              # Each query's output as CSV
├── assets/               # Charts used in this README
└── scripts/make_charts.py
```

## Reproduce it

1. Install PostgreSQL and run the scripts in `sql_load/` in order (1 → 3). In `3_modify_tables.sql`, change the `COPY ... FROM` paths to wherever your CSV files are.
2. Run the queries in `Project_SQL/` and export each result to `results/<query_name>.csv`.
3. Rebuild the charts:
   ```bash
   pip install pandas matplotlib
   python scripts/make_charts.py
   ```

**Tools:** PostgreSQL · VS Code (SQLTools) · Git & GitHub · Python (pandas, matplotlib) for the charts

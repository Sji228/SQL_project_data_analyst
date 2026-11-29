/*
Question 5: What are the optimal skills to learn (in demand in Poland AND well paid)?
- Demand: share of Polish Data Analyst postings that ask for the skill
- Pay: global average yearly salary for Data Analyst postings with that skill
  (Polish postings rarely state a salary, so the global average is used as a relative pay signal)
- Keep only skills that show up in at least 5% of Polish postings (a skill nobody here
  asks for is not worth learning first, however well it pays) and in 10+ salaried postings
- Then rank those skills by pay
Why: combines both views - skills that get you hired here and that pay well.
*/

WITH total_poland AS (
    SELECT COUNT(*) AS total_postings
    FROM job_postings_fact
    WHERE
        job_title_short = 'Data Analyst'
        AND job_country = 'Poland'
), skills_demand AS (
    SELECT
        skills_dim.skill_id,
        skills_dim.skills,
        COUNT(skills_job_dim.job_id) AS demand_count
    FROM job_postings_fact
    INNER JOIN skills_job_dim
        ON job_postings_fact.job_id = skills_job_dim.job_id
    INNER JOIN skills_dim
        ON skills_job_dim.skill_id = skills_dim.skill_id
    WHERE
        job_title_short = 'Data Analyst'
        AND job_country = 'Poland'
    GROUP BY
        skills_dim.skill_id,
        skills_dim.skills
), average_salary AS (
    SELECT
        skills_job_dim.skill_id,
        ROUND(AVG(salary_year_avg), 0) AS avg_salary,
        COUNT(skills_job_dim.job_id) AS salaried_postings
    FROM job_postings_fact
    INNER JOIN skills_job_dim
        ON job_postings_fact.job_id = skills_job_dim.job_id
    WHERE
        job_title_short = 'Data Analyst'
        AND salary_year_avg IS NOT NULL
    GROUP BY skills_job_dim.skill_id
    HAVING COUNT(skills_job_dim.job_id) >= 10
)

SELECT
    skills_demand.skill_id,
    skills_demand.skills,
    demand_count,
    ROUND(100.0 * demand_count / total_postings, 1) AS demand_pct,
    avg_salary,
    salaried_postings
FROM skills_demand
INNER JOIN average_salary
    ON skills_demand.skill_id = average_salary.skill_id
CROSS JOIN total_poland
WHERE 100.0 * demand_count / total_postings >= 5
ORDER BY avg_salary DESC;

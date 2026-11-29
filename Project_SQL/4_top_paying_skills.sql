/*
Question 4: Which skills are linked to the highest Data Analyst salaries?
- Average yearly salary of Data Analyst postings that mention each skill
- Only skills that appear in at least 10 salaried postings (one-off outliers like a
  single $400k posting would otherwise top the list)
- pay_premium_pct: how far above or below the average Data Analyst salary each skill sits
- Global data, ~80% of it from US postings: the dollar amounts are US-level pay,
  so the useful part for Poland is the ranking / premium, not the absolute numbers
  (see 6_salary_data_checks.sql for why that ranking is reasonable to use)
Why: shows which skills pay off the most.
*/

WITH overall AS (
    SELECT AVG(salary_year_avg) AS avg_salary_all
    FROM job_postings_fact
    WHERE
        job_title_short = 'Data Analyst'
        AND salary_year_avg IS NOT NULL
)

SELECT
    skills,
    ROUND(AVG(salary_year_avg), 0) AS avg_salary,
    COUNT(skills_job_dim.job_id) AS salaried_postings,
    ROUND(100.0 * (AVG(salary_year_avg) - avg_salary_all) / avg_salary_all, 1) AS pay_premium_pct
FROM job_postings_fact
INNER JOIN skills_job_dim
    ON job_postings_fact.job_id = skills_job_dim.job_id
INNER JOIN skills_dim
    ON skills_job_dim.skill_id = skills_dim.skill_id
CROSS JOIN overall
WHERE
    job_title_short = 'Data Analyst'
    AND salary_year_avg IS NOT NULL
GROUP BY
    skills,
    avg_salary_all
HAVING COUNT(skills_job_dim.job_id) >= 10
ORDER BY avg_salary DESC
LIMIT 25;

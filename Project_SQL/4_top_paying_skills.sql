/*
Question 4: Which skills are linked to the highest Data Analyst salaries?
- Average yearly salary of Data Analyst postings that mention each skill
- Only skills that appear in at least 10 salaried postings (one-off outliers like a
  single $400k posting would otherwise top the list)
- Global data: only a few dozen Polish postings state a salary, too few to rank skills on
Why: shows which skills pay off the most.
*/

SELECT
    skills,
    ROUND(AVG(salary_year_avg), 0) AS avg_salary
FROM job_postings_fact
INNER JOIN skills_job_dim
    ON job_postings_fact.job_id = skills_job_dim.job_id
INNER JOIN skills_dim
    ON skills_job_dim.skill_id = skills_dim.skill_id
WHERE
    job_title_short = 'Data Analyst'
    AND salary_year_avg IS NOT NULL
GROUP BY skills
HAVING COUNT(skills_job_dim.job_id) >= 10
ORDER BY avg_salary DESC
LIMIT 25;

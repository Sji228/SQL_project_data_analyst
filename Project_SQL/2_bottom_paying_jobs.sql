/*
Question 2: What do the lowest-paying remote Data Analyst jobs look like?
- The 10 lowest yearly salaries among remote ('Anywhere') Data Analyst postings
- Ignore postings without a stated yearly salary
Why: the other end of the range - what an entry point into the field can look like.
*/

SELECT
    job_id,
    job_title,
    job_location,
    job_schedule_type,
    salary_year_avg,
    job_posted_date,
    name AS company_name
FROM
    job_postings_fact
    LEFT JOIN company_dim
        ON job_postings_fact.company_id = company_dim.company_id
WHERE
    job_title_short = 'Data Analyst'
    AND job_location = 'Anywhere'
    AND salary_year_avg IS NOT NULL
ORDER BY
    salary_year_avg
LIMIT 10;

/*
Check 6: Can I trust the salary data, and how should I use it for Poland?
Questions 4 and 5 use global salaries, because only a few Polish postings state one.
Before relying on that, two checks:
*/


/*
6a. Where do the salaried Data Analyst postings come from, and do the Polish ones look right?
- Count salaried postings and the median salary per country
Result: ~80% of all salaried postings are from the US. The 43 Polish ones have a median
of ~$89k a year, about US level and far above typical Polish pay for this role,
so they can't be taken as Polish salaries. Dollar amounts in this project = US-level pay.
*/

SELECT
    job_country,
    COUNT(*) AS postings,
    COUNT(salary_year_avg) AS salaried_postings,
    ROUND(100.0 * COUNT(salary_year_avg) / SUM(COUNT(salary_year_avg)) OVER (), 1) AS pct_of_all_salaried,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary_year_avg) AS median_salary
FROM job_postings_fact
WHERE job_title_short = 'Data Analyst'
GROUP BY job_country
ORDER BY salaried_postings DESC
LIMIT 10;


/*
6b. Does the skill pay ranking hold outside the US?
- Average salary per skill, separately for US and non-US postings
- Correlation between the two, for skills with 10+ salaried postings in both groups
Result: correlation of ~0.66 across 62 skills. The absolute numbers differ, but skills
that pay more in the US mostly pay more elsewhere too, so the ranking is a usable signal.
*/

WITH skill_salaries AS (
    SELECT
        skills_dim.skills,
        AVG(salary_year_avg) FILTER (WHERE job_country = 'United States') AS us_avg,
        COUNT(*) FILTER (WHERE job_country = 'United States') AS us_postings,
        AVG(salary_year_avg) FILTER (WHERE job_country <> 'United States') AS non_us_avg,
        COUNT(*) FILTER (WHERE job_country <> 'United States') AS non_us_postings
    FROM job_postings_fact
    INNER JOIN skills_job_dim
        ON job_postings_fact.job_id = skills_job_dim.job_id
    INNER JOIN skills_dim
        ON skills_job_dim.skill_id = skills_dim.skill_id
    WHERE
        job_title_short = 'Data Analyst'
        AND salary_year_avg IS NOT NULL
    GROUP BY skills_dim.skills
)

SELECT
    ROUND(CORR(us_avg, non_us_avg)::NUMERIC, 2) AS us_vs_non_us_correlation,
    COUNT(*) AS skills_compared
FROM skill_salaries
WHERE
    us_postings >= 10
    AND non_us_postings >= 10;

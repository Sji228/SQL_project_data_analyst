/*
Question 3: What are the most in-demand skills for Data Analysts in Poland?
- Count how many Polish Data Analyst postings ask for each skill
- Show it as a share of all Polish Data Analyst postings, so the numbers are easy to compare
- Uses job_country (not job_location) so postings in Warsaw, Krakow, Wroclaw, etc. are included
Why: tells me what to learn first to be hireable on the Polish market.
*/

SELECT
    skills,
    COUNT(skills_job_dim.job_id) AS demand_count,
    ROUND(
        100.0 * COUNT(skills_job_dim.job_id) / (
            SELECT COUNT(*)
            FROM job_postings_fact
            WHERE
                job_title_short = 'Data Analyst'
                AND job_country = 'Poland'
        ),
        1
    ) AS demand_pct
FROM job_postings_fact
INNER JOIN skills_job_dim
    ON job_postings_fact.job_id = skills_job_dim.job_id
INNER JOIN skills_dim
    ON skills_job_dim.skill_id = skills_dim.skill_id
WHERE
    job_title_short = 'Data Analyst'
    AND job_country = 'Poland'
GROUP BY skills
ORDER BY demand_count DESC
LIMIT 10;

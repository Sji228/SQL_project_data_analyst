/*
Step 3: Load the CSV files into the tables.
Change the paths below to wherever your csv_files folder is.
The load order matters because of the foreign keys: dimension tables first, then the fact table, then the bridge table.
*/

COPY company_dim
FROM 'C:\Developer\SQL_project_data_analyst\csv_files\company_dim.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',', ENCODING 'UTF8');

COPY skills_dim
FROM 'C:\Developer\SQL_project_data_analyst\csv_files\skills_dim.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',', ENCODING 'UTF8');

COPY job_postings_fact
FROM 'C:\Developer\SQL_project_data_analyst\csv_files\job_postings_fact.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',', ENCODING 'UTF8');

COPY skills_job_dim
FROM 'C:\Developer\SQL_project_data_analyst\csv_files\skills_job_dim.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',', ENCODING 'UTF8');


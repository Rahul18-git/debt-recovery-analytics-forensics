-- CredResolve Collections Data Layer
-- 02_entity_resolution.sql
-- Agent ID to employee code mapping and borrower entity resolution.

DROP TABLE IF EXISTS dim_agents;
CREATE TABLE dim_agents AS
WITH agent_latest AS (
    SELECT 
        agent_id,
        employee_code,
        agent_name,
        vendor_id,
        team,
        status,
        joined_at,
        updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY employee_code 
            ORDER BY datetime(updated_at) DESC, datetime(joined_at) DESC
        ) AS rec_rank
    FROM stg_agents
)
SELECT 
    employee_code,
    agent_id AS canonical_agent_id,
    agent_name,
    vendor_id,
    team,
    status AS canonical_status,
    joined_at,
    updated_at AS last_updated_at
FROM agent_latest
WHERE rec_rank = 1;

DROP TABLE IF EXISTS bridge_agent_ids;
CREATE TABLE bridge_agent_ids AS
SELECT DISTINCT
    a.agent_id AS raw_agent_id,
    da.employee_code,
    da.canonical_agent_id
FROM stg_agents a
JOIN dim_agents da ON a.employee_code = da.employee_code;

DROP TABLE IF EXISTS dim_borrowers;
CREATE TABLE dim_borrowers AS
WITH borrower_latest AS (
    SELECT 
        borrower_id,
        name,
        phone,
        email,
        city,
        state,
        created_at,
        updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY borrower_id 
            ORDER BY datetime(updated_at) DESC, datetime(created_at) DESC
        ) AS rec_rank
    FROM stg_borrowers
)
SELECT 
    borrower_id,
    name,
    phone,
    email,
    city,
    state,
    created_at,
    updated_at
FROM borrower_latest
WHERE rec_rank = 1;

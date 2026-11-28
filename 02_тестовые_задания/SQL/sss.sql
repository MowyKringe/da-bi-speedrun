WITH CombinedEvents AS (
    SELECT user_id, login_dttm AS event_dttm, 'login' AS event_type FROM login
    UNION ALL
    SELECT user_id, logout_dttm, 'logout' FROM logout
),

RankedEvents AS (
    SELECT 
        user_id,
        event_dttm,
        event_type AS current_event_type,
        ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY event_dttm) as rn
    FROM CombinedEvents
),

Sessions AS (
    SELECT 
        user_id, 
        event_dttm AS current_event_dttm,
        event_type AS current_event_type,
        LEAD(event_dttm) OVER(PARTITION BY user_id ORDER BY rn) AS next_event_dttm,
        LEAD(event_type) OVER(PARTITION BY user_id ORDER BY rn) AS next_event_type
    FROM RankedEvents
)

SELECT 
    user_id,
    CASE 
        WHEN current_event_type = 'login' THEN current_event_dttm
        WHEN current_event_type = 'logout' AND next_event_type = 'logout' THEN NULL
    END AS login_dttm,
    CASE 
        WHEN next_event_type = 'logout' THEN next_event_dttm
        WHEN current_event_type = 'logout' AND (next_event_type = 'login' OR next_event_type IS NULL) THEN current_event_dttm
    END AS logout_dttm
FROM Sessions
WHERE 
    (current_event_type = 'login' AND (next_event_type = 'logout' OR next_event_type = 'login'))
OR 
    (current_event_type = 'logout' AND (next_event_type = 'login' OR next_event_type IS NULL OR next_event_type = 'logout'))
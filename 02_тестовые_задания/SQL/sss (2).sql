WITH Combined AS (
    SELECT user_id, login_dttm AS event_dttm, 'login' AS event_type
    FROM login
    UNION ALL
    SELECT user_id, logout_dttm, 'logout'
    FROM logout
),
RankedEvents AS (
    SELECT 
        user_id, 
        event_dttm,
        event_type,
        ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY event_dttm, CASE WHEN event_type = 'login' THEN 1 ELSE 2 END) AS rn,
        CASE WHEN event_type = 'login' THEN 1 ELSE 0 END as is_login
    FROM Combined
)
, Sessions AS (
    SELECT 
        user_id, 
        event_dttm AS login_dttm,
        LEAD(event_dttm) OVER(PARTITION BY user_id ORDER BY rn) AS next_event_dttm,
        LEAD(is_login) OVER(PARTITION BY user_id ORDER BY rn) AS next_is_login
    FROM RankedEvents
    WHERE event_type = 'login'
)
SELECT 
    user_id,
    login_dttm,
    CASE WHEN next_is_login = 0 THEN next_event_dttm END AS logout_dttm
FROM Sessions
WHERE next_is_login = 0 OR next_is_login IS NULL;
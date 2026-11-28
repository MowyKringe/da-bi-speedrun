**login**
user_id  
login_dttm

**logout**
user_id  
logout_dttm

Напишите запрос, выбирающий из двух таблиц сессию:  
user_id, login_dttm, logout_dttm 

p.s. Данных очень много


/* NOTES

без джоина, т.к. данных оч. много

если logout_dttm для login_dttm не существует, оставить null

данные могут теряться, logout без login не учитываем

дублей в исходных таблицах нет

*/

with unioned_cte as (
    select
         user_id
        ,login_dttm as dttm
        ,'in' as direction
    from login_tab
    union all
    select
         user_id
        ,logout_dttm
        ,'out'
    from logout_tab
)
,session_from_to as (
    select
         user_id
        ,case when direction = 'in' end as login_dttm
        ,case when lead(direction) over (partition by user_id order by dttm asc) = 'out' 
            then lead(dttm) over (partition by user_id order by dttm asc) end as logout_dttm
)
select * from session_from_to
where login_dttm is not null

CREATE KEYSPACE IF NOT EXISTS learning
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};

USE learning;

--Q1/Q2 : activités d'un étudiant par jour 
CREATE TABLE IF NOT EXISTS activities_by_student_day (
    student_id text,
    day date,
    event_time timestamp,
    event_id uuid,
    event_type text,
    module_id text,
    resource_id text,
    details text,
    PRIMARY KEY ((student_id, day), event_time, event_id)
) WITH CLUSTERING ORDER BY (event_time DESC, event_id ASC);

-- Q3: activités d'un module par jour
CREATE TABLE IF NOT EXISTS activities_by_module_day (
    module_id text,
    day date,
    event_time timestamp,
    event_id uuid,
    student_id text,
    event_type text,
    resource_id text,
    PRIMARY KEY ((module_id, day), event_time, event_id)
) WITH CLUSTERING ORDER BY (event_time DESC, event_id ASC);
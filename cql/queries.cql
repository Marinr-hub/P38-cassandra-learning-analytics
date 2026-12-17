-- Requêtes de démonstration (cqlsh -f cql/queries.cql, ou une par une)
USE learning;

-- 1. Aperçu des données
SELECT * FROM activities_by_student_day LIMIT 5;

-- 2. Activités d'un étudiant pour une journée (une seule partition).
--    Remplacer le couple (student_id, day) par une ligne vue en 1.
SELECT event_time, event_type, module_id, resource_id
FROM activities_by_student_day
WHERE student_id = 'S065' AND day = '2026-12-10';

-- 3. Les 3 dernières activités d'un étudiant pour cette journée
--    (ordre DESC garanti par le clustering)
SELECT event_time, event_type, module_id
FROM activities_by_student_day
WHERE student_id = 'S065' AND day = '2026-12-10'
LIMIT 3;

-- 4. Activité d'un module pour une journée (indicateurs par module)
SELECT event_time, student_id, event_type, resource_id
FROM activities_by_module_day
WHERE module_id = 'NOSQL' AND day = '2026-12-10'
LIMIT 20;

-- 5. Seulement les remises de travaux d'un module pour une journée
--    (filtre sur une colonne non clé : ALLOW FILTERING, acceptable car limité à une partition)
SELECT event_time, student_id, resource_id
FROM activities_by_module_day
WHERE module_id = 'NOSQL' AND day = '2026-12-10' AND event_type = 'submission'
ALLOW FILTERING;
from db import get_session

cluster, session = get_session()
session.default_timeout = 120

rows = session.execute(
    "SELECT student_id, event_type FROM activities_by_student_day")

total = 0
students = set()
types = {}
for r in rows:  # le driver gère la pagination automatiquement
    total += 1
    students.add(r.student_id)
    types[r.event_type] = types.get(r.event_type, 0) + 1

total_mod = sum(1 for _ in session.execute(
    "SELECT module_id FROM activities_by_module_day"))

print("Étudiants distincts          :", len(students))
print("Événements (table étudiant)  :", total)
print("Événements (table module)    :", total_mod)
print("Par type                     :", types)
cluster.shutdown()
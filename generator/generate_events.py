import sys, os, random, uuid
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import get_session, MODULES
from cassandra.concurrent import execute_concurrent_with_args

NB_STUDENTS = 100
NB_EVENTS = 10000
NB_DAYS = 28

EVENT_TYPES = ["login", "resource_view", "submission"]
WEIGHTS = [0.25, 0.65, 0.10]  # plus de consultations que de remises

students = [f"S{str(i).zfill(3)}" for i in range(1, NB_STUDENTS + 1)]


def random_event():
    now = datetime.now()
    ts = now - timedelta(
        days=random.randint(0, NB_DAYS - 1),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59),
    )
    etype = random.choices(EVENT_TYPES, WEIGHTS)[0]
    module = random.choice(MODULES)
    code = module.replace(" ", "_")  # identifiants de ressources sans espaces
    if etype == "login":
        resource = None
    elif etype == "resource_view":
        resource = f"{code}_RES_{random.randint(1, 10)}"
    else:
        resource = f"{code}_TP_{random.randint(1, 5)}"
    return {
        "student_id": random.choice(students),
        "ts": ts, "day": ts.date(),
        "event_id": uuid.uuid4(),
        "event_type": etype, "module_id": module,
        "resource_id": resource,
    }


def main():
    cluster, session = get_session()

    ins_student = session.prepare("""
        INSERT INTO activities_by_student_day
        (student_id, day, event_time, event_id, event_type, module_id, resource_id, details)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""")
    ins_module = session.prepare("""
        INSERT INTO activities_by_module_day
        (module_id, day, event_time, event_id, student_id, event_type, resource_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)""")

    events = [random_event() for _ in range(NB_EVENTS)]

    args_student = [(e["student_id"], e["day"], e["ts"], e["event_id"],
                     e["event_type"], e["module_id"], e["resource_id"], None)
                    for e in events]
    args_module = [(e["module_id"], e["day"], e["ts"], e["event_id"],
                    e["student_id"], e["event_type"], e["resource_id"])
                   for e in events]

    print("Insertion dans activities_by_student_day ...")
    execute_concurrent_with_args(session, ins_student, args_student, concurrency=50)
    print("Insertion dans activities_by_module_day ...")
    execute_concurrent_with_args(session, ins_module, args_module, concurrency=50)

    print(f"Termine : {NB_EVENTS} evenements pour {NB_STUDENTS} etudiants.")
    cluster.shutdown()


if __name__ == "__main__":
    main()

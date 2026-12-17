"""Exporte les tables Cassandra en fichiers CSV (données de démonstration)."""
import csv
import os

from db import get_session

TABLES = ["activities_by_student_day", "activities_by_module_day"]


def export(session, table):
    rows = session.execute(f"SELECT * FROM {table}")
    path = os.path.join("data", f"{table}.csv")
    n = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(rows.column_names)
        for r in rows:  # le driver gère la pagination automatiquement
            writer.writerow(r)
            n += 1
    print(f"{table} -> {path} ({n} lignes)")


def main():
    os.makedirs("data", exist_ok=True)
    cluster, session = get_session()
    session.default_timeout = 120
    for table in TABLES:
        export(session, table)
    cluster.shutdown()


if __name__ == "__main__":
    main()
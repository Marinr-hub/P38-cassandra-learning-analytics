import sys, os
from contextlib import asynccontextmanager
from collections import Counter
from datetime import date, timedelta, datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from cassandra.concurrent import execute_concurrent_with_args
from db import get_session, MODULES

# Fenêtre temporelle analysée (en jours, à partir d'aujourd'hui).
# 90 jours couvrent largement la période simulée par le générateur (28 jours).
NB_DAYS = 90
state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    cluster, session = get_session()
    state["session"] = session
    state["q_student"] = session.prepare(
        "SELECT * FROM activities_by_student_day WHERE student_id=? AND day=?")
    state["q_module"] = session.prepare(
        "SELECT * FROM activities_by_module_day WHERE module_id=? AND day=?")
    yield
    cluster.shutdown()


app = FastAPI(title="P38 - Learning Activities API", lifespan=lifespan)


def last_days(n=NB_DAYS):
    today = date.today()
    return [today - timedelta(days=i) for i in range(n)]


def fetch(prepared, key, days):
    """Une requete par partition (key, day), executees en parallele."""
    results = execute_concurrent_with_args(
        state["session"], prepared, [(key, d) for d in days], concurrency=20)
    rows = []
    for ok, res in results:
        if ok:
            rows.extend(list(res))
    return rows


def to_dict(r):
    return {
        "student_id": r.student_id,
        "day": str(r.day),
        "event_time": r.event_time.isoformat(),
        "event_type": r.event_type,
        "module_id": r.module_id,
        "resource_id": r.resource_id,
    }


@app.get("/")
def root():
    return {"status": "ok", "docs": "/docs"}


@app.get("/modules")
def list_modules():
    return MODULES


@app.get("/students/{student_id}/history")
def student_history(student_id: str, day: str | None = None):
    """Historique d'un etudiant : un jour precis (?day=YYYY-MM-DD) ou la fenetre NB_DAYS."""
    if day:
        try:
            days = [datetime.strptime(day, "%Y-%m-%d").date()]
        except ValueError:
            raise HTTPException(400, "Format de date invalide (YYYY-MM-DD)")
    else:
        days = last_days()
    rows = fetch(state["q_student"], student_id, days)
    events = sorted((to_dict(r) for r in rows),
                    key=lambda e: e["event_time"], reverse=True)
    return {"student_id": student_id, "count": len(events), "events": events}


@app.get("/students/{student_id}/stats")
def student_stats(student_id: str):
    rows = fetch(state["q_student"], student_id, last_days())
    if not rows:
        raise HTTPException(404, "Aucune activite pour cet etudiant")
    return {
        "student_id": student_id,
        "total_events": len(rows),
        "active_days": len({str(r.day) for r in rows}),
        "by_type": dict(Counter(r.event_type for r in rows)),
        "by_module": dict(Counter(r.module_id for r in rows)),
    }


@app.get("/modules/{module_id}/indicators")
def module_indicators(module_id: str):
    rows = fetch(state["q_module"], module_id, last_days())
    if not rows:
        raise HTTPException(404, "Aucune activite pour ce module")
    return {
        "module_id": module_id,
        "total_events": len(rows),
        "active_students": len({r.student_id for r in rows}),
        "logins": sum(r.event_type == "login" for r in rows),
        "resource_views": sum(r.event_type == "resource_view" for r in rows),
        "submissions": sum(r.event_type == "submission" for r in rows),
    }


@app.get("/events/daily")
def events_daily():
    counter = Counter()
    for m in MODULES:
        for r in fetch(state["q_module"], m, last_days()):
            counter[str(r.day)] += 1
    return [{"day": d, "events": counter[d]} for d in sorted(counter)]


@app.get("/stats/top-students")
def top_students(limit: int = 10):
    counter = Counter()
    for m in MODULES:
        for r in fetch(state["q_module"], m, last_days()):
            counter[r.student_id] += 1
    return [{"student_id": s, "events": n} for s, n in counter.most_common(limit)]

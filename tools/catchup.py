"""Does either guide need a catch-up run today? (added 2 January 2027)

  python3 tools/catchup.py [YYYY-MM-DD]

Prints one line per guide: "OK family: ..." or "CATCH-UP family: ...". Used by the daily catch-up task,
which starts the guide's own refresh once when a run is missing or left sources unopened.
"""
import csv, datetime as dt, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gate

RUN_DAYS = {"family": (0, 3), "adults": (6, 1, 4)}  # Monday is 0


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t")) if os.path.exists(path) else []


day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
for g, days in RUN_DAYS.items():
    last = max((h["date"] for h in rows(f"{HERE}/{g}/source_history.tsv")), default="never")
    led = rows(f"{HERE}/{g}/ledger.tsv")
    left = gate.unopened(led)
    if day.weekday() not in days:
        print(f"OK {g}: not a run day")
    elif last < day.isoformat():
        print(f"CATCH-UP {g}: no finished run today, last one was {last}")
    elif left:
        print(f"CATCH-UP {g}: today's run left {len(left)} of {len(led)} sources unopened")
    else:
        print(f"OK {g}: today's run opened all {len(led)} due sources")

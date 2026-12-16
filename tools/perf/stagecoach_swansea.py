"""Stagecoach Swansea weekly cards (added 16 December 2026, Ashley's decision).

stagecoach.co.uk/swansea says classes run on Fridays and Saturdays (Early Stages 4 to 6, 90 minutes;
Main Stages 6 to 18, 3 hours; Further Stages 15+), but on 16 December 2026 it printed no class times,
venue, fees or term dates. Ashley chose to show it on Fridays and Saturdays in Swansea school term time
(HOLS), flagged "Check with school". School holidays are taken as the whole weekend-to-weekend break,
so Saturday 19 December to Sunday 3 January and 6 to 14 February are left out.

Adds a `check` field: the card shows the amber "Check with school" flag and the detail panel shows
the `check` text. Usage: python3 tools/perf/stagecoach_swansea.py <page.html> (refuses to run twice).
"""
import json, sys, datetime as dt

ADDED = "2026-12-16"
START, END = "2026-12-16", "2027-02-10"
BREAKS = [("2026-12-19", "2027-01-03"), ("2027-02-06", "2027-02-14")]  # Christmas holidays, February half term
SRC = "https://www.stagecoach.co.uk/swansea"
CHECK = "Class times, venue and term dates are not published: check with the school before going"

def days():
    d, out = dt.date.fromisoformat(START), []
    while d.isoformat() <= END:
        s = d.isoformat()
        if d.weekday() in (4, 5) and not any(a <= s <= b for a, b in BREAKS):
            out.append(s)
        d += dt.timedelta(days=1)
    return out

BASE = dict(cat="clubs", scene="play", indoor="in", weekly=True, course=True, perf=True,
            area="swansea", areaLabel="Swansea", span="Fridays and Saturdays in term time",
            time="", venue="Swansea (the school's page does not name the venue)", cost="",
            check=CHECK, src=SRC, added=ADDED)
EV = [
  dict(BASE, id="pf-sc-swansea-early", t="Stagecoach Swansea: Early Stages (ages 4 to 6)",
       ages="4 to 6", ageTags=["u5", "5-11"],
       desc="Weekly 90-minute class of singing, dancing and acting for young children, run alongside the main school. Stagecoach Swansea says its classes run on Fridays and Saturdays but publishes no times, venue, fees or term dates, so the dates shown follow Swansea school terms. Email swansea@stagecoach.co.uk or use the contact form on the school's page before going, and ask about the two-week trial."),
  dict(BASE, id="pf-sc-swansea-main", t="Stagecoach Swansea: Main Stages (ages 6 to 18)",
       ages="6 to 18", ageTags=["5-11", "12+"],
       desc="Weekly three-hour class of singing, dancing and acting in three age groups, with Further Stages for 15 and over. Stagecoach Swansea says its classes run on Fridays and Saturdays but publishes no times, venue, fees or term dates, so the dates shown follow Swansea school terms. Email swansea@stagecoach.co.uk or use the contact form on the school's page before going, and ask about the two-week trial."),
]

FLAG_OLD = " if(e.via) f += '<span class=\"flag warn\">Check with school</span>';"
FLAG_NEW = " if(e.via||e.check) f += '<span class=\"flag warn\">Check with school</span>';"
TAG_OLD = "(e.via?'<span class=\"tag unknown\">Times from '+esc(e.via)+': check with the school</span>':'')+"
TAG_NEW = (TAG_OLD + "(e.check?'<span class=\"tag unknown\">'+esc(e.check)+'</span>':'')+")
EV_ANCHOR = '  var EVENTS = [\n'
SRC_OLD = '"note": "Fridays and Saturdays, ages 4 to 18, but the page lists no class times, venue or term dates (16 December 2026). Its show and summer workshop dates are from 2026."'
SRC_OLD2 = SRC_OLD.replace('": "', '":"')

def main(path):
    s = open(path, encoding="utf-8").read()
    if '"pf-sc-swansea-early"' in s:
        sys.exit("already patched")
    for old in (FLAG_OLD, TAG_OLD, EV_ANCHOR):
        if s.count(old) != 1:
            sys.exit("anchor not found once: " + old[:60])
    s = s.replace(FLAG_OLD, FLAG_NEW).replace(TAG_OLD, TAG_NEW)
    d = days()
    lines = "".join("    " + json.dumps(dict(e, days=d), ensure_ascii=False) + ",\n" for e in EV)
    s = s.replace(EV_ANCHOR, EV_ANCHOR + lines)
    for old in (SRC_OLD, SRC_OLD2):
        if s.count(old) == 1:
            s = s.replace(old, '"note":"Fridays and Saturdays, ages 4 to 18. No class times, venue, fees or term dates on the page (16 December 2026): the two cards follow Swansea school terms, flagged Check with school."')
            break
    open(path, "w", encoding="utf-8").write(s)
    print("added", len(EV), "cards on", len(d), "dates:", ", ".join(d))

if __name__ == "__main__":
    main(sys.argv[1])

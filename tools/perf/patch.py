"""Stage, dance and music classes for the family page (added 16 December 2026, Ashley's request).

Ashley asked whether Stagecoach and similar schools were in the guide. They were not: only two
Stagecoach shows had come in through theatre listings. His decisions (16 Dec 2026):
  - Scope: stage schools, youth theatres, dance schools, music and choirs.
  - Weekly term classes go in as weekly "Clubs" cards marked "Book a course" (or free trial),
    plus dated extras (holiday workshops, open days, shows) as ordinary events.
  - Where a school's own site gives no times, times may come from a listing site, flagged
    on the card "Check with school" (field `via`, the listing site's name).
  - Area: the usual one (Swansea plus about 45 minutes).

Usage: python3 tools/perf/patch.py <page.html>   (edits in place, refuses to run twice)
Every date below comes from the page in `src`, read on 16 December 2026. The weekly pattern rule
of the runbook applies: next 8 weeks (to 10 February 2027), no dates 24 December to 1 January.
"""
import json, sys, datetime as dt

ADDED = "2026-12-16"
END = "2027-02-10"
SKIP = ("2026-12-24", "2027-01-01")

def weekly(start, end, weekdays, stop=None):
    """Dates from start to min(end, stop) on the given weekdays (0=Mon .. 6=Sun), Christmas skipped."""
    last = min(end, stop) if stop else end
    d, out = dt.date.fromisoformat(start), []
    while d.isoformat() <= last:
        s = d.isoformat()
        if d.weekday() in weekdays and not (SKIP[0] <= s <= SKIP[1]):
            out.append(s)
        d += dt.timedelta(days=1)
    return out

TODAY = "2026-12-16"
PQA = "https://pqacademy.com/academies/neath"
MJ = "https://markjermin.co.uk/product/swansea/"
SCB = "https://www.stagecoach.co.uk/bridgend"
SCC = "https://www.stagecoach.co.uk/carmarthen"
BA = "https://app.classmanager.com/classes/brave-arts-theatre-company"
VNO1 = "Venue No.1, 995A Carmarthen Road, Fforestfach, Swansea SA5 4AE"
PQAV = "Cefn Saeson Comprehensive School, Afan Valley Road, Neath SA11 3TA"
VOLC = "Volcano Theatre, 27-29 High Street, Swansea SA1 1LG"

def rec(**k):
    base = {"cat": "clubs", "scene": "play", "indoor": "in", "weekly": True, "course": True, "perf": True}
    base.update(k)
    return base

# PQA Neath: autumn term ends the week of 14 December, spring term starts the week of 4 January.
PQA_DAYS = ["2026-12-19"] + weekly("2027-01-04", END, {5})
MJ_DAYS = weekly("2027-01-09", END, {5})                    # term 9 Jan to 20 Mar 2027
SCC_DAYS = weekly("2027-01-09", END, {5})                   # spring term from 9 Jan 2027
SCB_DAYS = weekly("2027-01-07", END, {3, 4, 5, 6})          # Thu 7, Fri 8, Sat 9, Sun 10 Jan onwards
BA_STOP = "2027-01-31"                                       # Brave Arts classes run to 31 Jan 2027
VOL_DAYS = weekly("2027-01-11", END, {0})                   # back Monday 11 January 2027

EV = [
  # ---- PQA Neath (own page) ----
  rec(id="pf-pqaneath-poppets", t="PQA Neath: Poppets (ages 4 to 6)", area="nearby", areaLabel="Neath",
      days=PQA_DAYS, span="Saturdays in term time", time="9.45am to 11.30am", venue=PQAV,
      cost="£47 a month; first session free", ages="4 to 6", ageTags=["u5", "5-11"],
      desc="Pauline Quirke Academy's Saturday performing arts classes for young children: comedy and drama, musical theatre, and film and TV. Your child can try one full session free before joining. Spring term runs from the week of 4 January to the week of 15 March 2027, with half term 15 to 22 February.",
      src=PQA),
  rec(id="pf-pqaneath-main", t="PQA Neath: Main Academy (ages 6 to 18)", area="nearby", areaLabel="Neath",
      days=PQA_DAYS, span="Saturdays in term time", time="9.45am to 1pm", venue=PQAV,
      cost="£94 a month (£70.50 for a sibling); first session free", ages="6 to 18", ageTags=["5-11", "12+"],
      desc="Pauline Quirke Academy's Saturday school: comedy and drama, musical theatre, and film and TV each week. One full session can be tried free. Spring term runs from the week of 4 January to the week of 15 March 2027, with half term 15 to 22 February. The summer 2027 show is Legally Blonde Jr.",
      src=PQA),
  # ---- Mark Jermin Stage School (own page) ----
  rec(id="pf-jermin-juniors", t="Mark Jermin Stage School: Juniors (ages 4 to 7)", area="swansea", areaLabel="Fforestfach",
      days=MJ_DAYS, span="Saturdays, 9 January to 20 March 2027", time="9.30am to 10.30am", venue=VNO1,
      cost="£90 a term", ages="4 to 7", ageTags=["u5", "5-11"],
      desc="Saturday stage school classes at the school's own building in Fforestfach. New students can book a three-class trial before paying for a term, and joining after the start reduces the fee for missed weeks. The term has one week off at half term; the page doesn't say which Saturday.",
      src=MJ),
  rec(id="pf-jermin-inters", t="Mark Jermin Stage School: Intermediates (ages 8 to 12)", area="swansea", areaLabel="Fforestfach",
      days=MJ_DAYS, span="Saturdays, 9 January to 20 March 2027", time="10am to 11.30am, or 1pm to 2.30pm", venue=VNO1,
      cost="£136 a term", ages="8 to 12", ageTags=["5-11", "12+"],
      desc="Saturday stage school classes, morning or afternoon group. New students can book a three-class trial before paying for a term. The term has one week off at half term; the page doesn't say which Saturday.",
      src=MJ),
  rec(id="pf-jermin-seniors", t="Mark Jermin Stage School: Seniors (ages 13 and over)", area="swansea", areaLabel="Fforestfach",
      days=MJ_DAYS, span="Saturdays, 9 January to 20 March 2027", time="12.30pm to 2pm", venue=VNO1,
      cost="£136 a term", ages="13 and over", ageTags=["12+"],
      desc="Saturday stage school classes for teenagers. New students can book a three-class trial before paying for a term. The term has one week off at half term; the page doesn't say which Saturday.",
      src=MJ),
  # ---- Stagecoach Carmarthen (own page, class table) ----
  rec(id="pf-sc-carm-early", t="Stagecoach Carmarthen: Early Stages (ages 4 to 6)", area="nearby", areaLabel="Carmarthen",
      days=SCC_DAYS, span="Saturdays, 9 January to 13 March 2027", time="9am to 10.30am, or 9am to 11am",
      venue="Carmarthen (the school's page does not name the building)",
      cost="£186 a term (9 to 10.30am class) or £248 (9 to 11am class); two-week trial £25 or £40", ages="4 to 6", ageTags=["u5", "5-11"],
      desc="Weekly singing, dancing and acting for young children, run alongside the main Stagecoach school. A two-week trial is available. The page lists times and prices but not the venue, so ask the school when you book.",
      src=SCC),
  rec(id="pf-sc-carm-main", t="Stagecoach Carmarthen: Main Stages (ages 6 to 18)", area="nearby", areaLabel="Carmarthen",
      days=SCC_DAYS, span="Saturdays, 9 January to 20 March 2027", time="9.30am to 12.30pm, or 1.30pm to 4.30pm",
      venue="Carmarthen (the school's page does not name the building)",
      cost="£372 a term (£186 for a sibling); two-week trial £50", ages="6 to 18", ageTags=["5-11", "12+"],
      desc="Three hours of singing, dancing and acting each week. Every Main Stages student takes part in a whole-school musical at the Lyric each year (Grease in March 2026). A two-week trial is available. The page doesn't name the venue, so ask the school when you book.",
      src=SCC),
  # ---- Stagecoach Bridgend and Cowbridge (own page, class table) ----
  rec(id="pf-sc-bridgend-early", t="Stagecoach Bridgend: Early Stages (ages 4 to 6)", area="nearby", areaLabel="Bridgend",
      days=SCB_DAYS, span="Thursdays to Sundays, spring term from 7 January 2027",
      time="Thu and Fri 5pm to 6.30pm; Sat and Sun 9.30am to 11am or 11.15am to 12.45pm",
      venue="Bridgend and Cowbridge (the page does not say which class meets where)",
      cost="£186 a term; two-week trial £25", ages="4 to 6", ageTags=["u5", "5-11"],
      desc="Weekly singing, dancing and acting for young children. Spring term runs 7 to 10 January until 18 to 21 March 2027, and the next two-week trial starts that first weekend. Ask the school which venue your child's class uses.",
      src=SCB),
  rec(id="pf-sc-bridgend-main", t="Stagecoach Bridgend: Main Stages (ages 6 to 18)", area="nearby", areaLabel="Bridgend",
      days=SCB_DAYS, span="Thursdays to Sundays, spring term from 7 January 2027",
      time="Thu and Fri 5pm to 8pm; Sat 10am to 1pm or 2.30pm to 5.30pm; Sun 10am to 1pm or 2.15pm to 5.15pm",
      venue="Bridgend and Cowbridge; the new Sunday 2.15pm school is at Heronsbridge School, Bridgend",
      cost="£372 a term (£186 for a sibling); two-week trial £50", ages="6 to 18", ageTags=["5-11", "12+"],
      desc="Three hours of singing, dancing and acting each week. A new Sunday afternoon school opens on 10 January 2027 at Heronsbridge School. On 16 December the Friday class had a waiting list and the Saturday and Sunday morning classes showed limited places. The next two-week trial starts on 7 to 10 January.",
      src=SCB),
  # Dated extras: Christmas workshops (one day, venue and times not on the page)
  dict(id="pf-sc-bridgend-xmas-early", t="Step Into Christmas workshop for little performers, Stagecoach Bridgend", cat="clubs", scene="play",
       area="nearby", areaLabel="Bridgend", indoor="in", xmas=True, perf=True, days=["2026-12-22"], time="",
       venue="Bridgend or Cowbridge (not on the page)", cost="£45 (£40 for a sibling)",
       ages="For little performers (the school's wording)", ageTags=[],
       desc="A festive workshop day of singing, dancing and acting with Christmas stories and routines. The page doesn't give the venue, the times or whether children who don't already go to Stagecoach can book, so ask the school first.",
       src=SCB),
  dict(id="pf-sc-bridgend-xmas-main", t="Step Into Christmas workshop for Main Stages, Stagecoach Bridgend", cat="clubs", scene="play",
       area="nearby", areaLabel="Bridgend", indoor="in", xmas=True, perf=True, days=["2026-12-22"], time="",
       venue="Bridgend or Cowbridge (not on the page)", cost="£50 (£45 for a sibling)",
       ages="For Main Stages performers (the school's wording)", ageTags=[],
       desc="A festive day of musical theatre with Christmas numbers and routines. The page doesn't give the venue, the times or whether children who don't already go to Stagecoach can book, so ask the school first.",
       src=SCB),
  # ---- Brave Arts Theatre Company (own booking page, runs to 31 Jan 2027) ----
  rec(id="pf-brave-minis-mumbles", t="Brave Arts Mini's drama (ages 4 to 6), Mumbles", area="swansea", areaLabel="Mumbles",
      days=weekly(TODAY, END, {2}, BA_STOP), span="Wednesdays to 27 January 2027", time="4.30pm to 5.15pm",
      venue="Ostreme Centre, Mumbles", cost="", ages="4 to 6", ageTags=["u5", "5-11"],
      desc="Weekly class for young children working towards Brave Arts Theatre Company's Alice in Wonderland pantomime. Register on the booking page. The page shows no prices and doesn't say whether the class meets in Christmas week, so check first.",
      src=BA),
  rec(id="pf-brave-minis-gendros", t="Brave Arts Mini's drama (ages 4 to 6), Gendros", area="swansea", areaLabel="Gendros",
      days=weekly(TODAY, END, {3}, BA_STOP), span="Thursdays to 28 January 2027", time="4.30pm to 5.15pm",
      venue="Gendros Community Centre, Swansea", cost="", ages="4 to 6", ageTags=["u5", "5-11"],
      desc="Weekly class for young children working towards Brave Arts Theatre Company's Alice in Wonderland pantomime. Register on the booking page. The page shows no prices.",
      src=BA),
  rec(id="pf-brave-minis-westcross", t="Brave Arts Mini's drama (ages 4 to 6), West Cross", area="swansea", areaLabel="West Cross",
      days=weekly(TODAY, END, {4}, BA_STOP), span="Fridays to 29 January 2027", time="4.30pm to 5.15pm",
      venue="Linden Church, West Cross", cost="", ages="4 to 6", ageTags=["u5", "5-11"],
      desc="Weekly class for young children working towards Brave Arts Theatre Company's Alice in Wonderland pantomime. Register on the booking page. The page shows no prices.",
      src=BA),
  rec(id="pf-brave-yt-gendros", t="Brave Arts Youth Theatre (ages 7 to 17), Gendros", area="swansea", areaLabel="Gendros",
      days=weekly(TODAY, END, {3, 6}, BA_STOP), span="Thursdays and Sundays to 31 January 2027",
      time="Thursdays 5.30pm to 7pm; Sundays 1pm to 5pm", venue="Gendros Community Centre, Swansea",
      cost="", ages="7 to 17", ageTags=["5-11", "12+"],
      desc="Youth theatre rehearsing Brave Arts Theatre Company's Alice in Wonderland pantomime. Register on the booking page. The page shows no prices and no performance dates yet.",
      src=BA),
  rec(id="pf-brave-yt-westcross", t="Brave Arts Youth Theatre (ages 7 to 17), West Cross", area="swansea", areaLabel="West Cross",
      days=weekly(TODAY, END, {4, 6}, BA_STOP), span="Fridays and Sundays to 31 January 2027",
      time="Fridays 5.30pm to 7pm; Sundays 1pm to 5pm",
      venue="Linden Church, West Cross (Sundays: the page lists Gendros Community Centre and Linden Church)",
      cost="", ages="7 to 17", ageTags=["5-11", "12+"],
      desc="Youth theatre rehearsing Brave Arts Theatre Company's Alice in Wonderland pantomime. Register on the booking page. The page shows no prices and no performance dates yet.",
      src=BA),
  # ---- Volcano Theatre (own pages), pay what you can, register in advance or on the night ----
  rec(id="pf-volcano-dance", t="Dance for Kids at Volcano (ages 4 to 7)", area="swansea", areaLabel="City centre",
      days=VOL_DAYS, span="Mondays from 11 January 2027", time="4pm to 5pm", venue=VOLC, course=False,
      cost="Pay what you can: suggested £3 a session, £15 a half season or £30 a season", ages="4 to 7", ageTags=["u5", "5-11"],
      desc="Weekly dance class for the 2027 season. Register in advance with Volcano's short online form, or in person at the first session. The page gives no end date.",
      src="https://volcanotheatre.wales/danceforkids/"),
  rec(id="pf-volcano-drama", t="Drama and Movement for Kids at Volcano (ages 8 to 11)", area="swansea", areaLabel="City centre",
      days=VOL_DAYS, span="Mondays from 11 January 2027", time="From 5pm (finish time not published)", venue=VOLC, course=False,
      cost="Pay what you can: suggested £3 a session or £30 a season", ages="8 to 11", ageTags=["5-11"],
      desc="Weekly drama and movement class for the 2027 season, straight after Dance for Kids. Book through Volcano's TicketSource page. The page gives no end date.",
      src="https://volcanotheatre.wales/drama_movement/"),
]

# Existing class records (Happity sweeps) that belong in the new row.
TAG = ["hq-003-staynsingwellbeing", "hq-004-staynsingnorton", "hn-008-minimaestrosmusicclass",
       "hn-023-tinytoesballtinytoesba", "hn-024-tinytoesballtinytoesba", "hn-025-tinytoesballtinytoesba",
       "hn-026-tinytoesballtinytoesba", "hn-027-tinytoesballtinytoesba", "hn-028-tinytoesballtinytoesba",
       "hn-029-tinytoesballtinytoesba", "hp-009-moomusicmixedmoo", "hp-014-moomusicmixedmoo", "hp-096-moomusicminimoo",
       "hp-018-childrensbalpreprimary", "hp-022-childrensbalparentandb", "hp-029-childrensbalpreschoolb",
       "hp-047-childrensbalparentandb", "hp-048-childrensbalpreschoolb", "hp-049-childrensbalpreprimary",
       "hp-019-musicalityacminimusica", "hp-044-babyballetbabyballet", "hp-045-babyballetbabyballet",
       "hp-046-babyballetbabyballet", "hp-103-babyballetbabyballet", "hp-104-babyballetbabyballet",
       "hp-068-famefactorytfamefactor", "hp-087-famefactorytfamefactor",
       "hp-084-musicalmadnebabyballet", "hp-086-musicalmadnebuddingbal"]

SRC_SWANSEA = [
  {"n": "Mark Jermin Stage School, Swansea classes", "u": MJ, "s": "live", "note": "Saturday classes at Venue No.1 by age group, with term dates and prices. What's on page: https://markjermin.co.uk/whats-on/ (Swansea Summer School 2027 dates not yet published)."},
  {"n": "Brave Arts Theatre Company classes", "u": BA, "s": "live", "note": "Mini's and youth theatre in Mumbles, Gendros and West Cross: day, time and date range. Pantomime performance dates not yet published."},
  {"n": "Volcano Theatre, Young Volcano", "u": "https://volcanotheatre.wales/category/young-volcano/", "s": "live", "note": "Dance for Kids and Drama and Movement restart Monday 11 January 2027. The Volcano Youth Company page shows only summer 2026."},
  {"n": "Stagecoach Swansea", "u": "https://www.stagecoach.co.uk/swansea", "s": "watch", "note": "Fridays and Saturdays, ages 4 to 18, but the page lists no class times, venue or term dates (16 December 2026). Its show and summer workshop dates are from 2026."},
  {"n": "PQA Swansea (Pauline Quirke Academy)", "u": "https://www.pqacademy.com/academies/swansea", "s": "watch", "note": "The academy's own page returns not found (16 December 2026). An old listing shows Saturdays at Grange Primary, West Cross; nothing confirms it still runs."},
  {"n": "Dani Dee School of Dance (Plasmarl, Upper Killay, Mumbles)", "u": "https://hoop.co.uk/dani-dee-school-of-dance", "s": "watch", "note": "No class timetable published online."},
  {"n": "Swansea Ballet School (Ffynone House School)", "u": "https://cademy.co.uk/swansea-ballet-school", "s": "watch", "note": "No class timetable published online."},
  {"n": "Mellin Theatre Arts (Swansea Grand Theatre)", "u": "https://dt.istd.org/find-a/teachers/63929", "s": "watch", "note": "Dance classes after school and on Saturdays at the Grand; no timetable online."},
  {"n": "Swansea Little Theatre youth theatre (Dylan Thomas Theatre)", "u": "https://www.dylanthomastheatre.org.uk", "s": "watch", "note": "Youth theatre for 7 to 18 year olds; no session times online."},
]
SRC_NEARBY = [
  {"n": "Stagecoach Bridgend and Cowbridge", "u": SCB, "s": "live", "note": "Spring 2027 class days, times, term dates and prices, plus holiday workshops. Most classes don't say which venue they use."},
  {"n": "Stagecoach Carmarthen", "u": SCC, "s": "live", "note": "Saturday classes with spring 2027 dates and prices; the venue isn't named."},
  {"n": "PQA Neath (Pauline Quirke Academy)", "u": PQA, "s": "live", "note": "Saturday classes at Cefn Saeson School, monthly fees and term dates."},
  {"n": "Academy Arts Studios (Llandarcy and Port Talbot)", "u": "https://academy-arts-by-ebony-jalisa.classforkids.io/", "s": "blocked", "note": "Dance, musical theatre and acting classes; the class list loads by script and showed nothing on 16 December 2026."},
  {"n": "Port Talbot Youth Theatre (National Youth Arts Trust)", "u": "https://nationalyouthartstrust.org.uk/events/list/", "s": "watch", "note": "Free weekly workshops for 11 to 19 year olds; the latest dates listed were summer 2026."},
  {"n": "Dyffryn Aman Youth Theatre (Mess Up The Mess)", "u": "https://www.herald.wales/?p=180413", "s": "watch", "note": "Free weekly bilingual drama for 11 to 25 year olds in Ammanford and Gwaun Cae Gurwen; no session times online."},
]

RAIL_OLD = '      {t:"With a baby",s:"Rhyme times, classes and bump yoga",all:true,'
RAIL_NEW = ('      {t:"Stage, dance and music classes",s:"Weekly drama, singing, dance and music. Most need booking",all:true,\n'
            '       f:function(e){return !!e.perf;}},\n' + RAIL_OLD)
FLAG_OLD = "if(e.caveat) f += '<span class=\"flag warn\">Check year</span>';"
FLAG_NEW = FLAG_OLD + " if(e.via) f += '<span class=\"flag warn\">Check with school</span>';"
TAG_OLD = "(e.course?'<span class=\"tag strong\">Book a course</span>':'')+"
TAG_NEW = TAG_OLD + "(e.via?'<span class=\"tag unknown\">Times from '+esc(e.via)+': check with the school</span>':'')+"
EV_ANCHOR = '  var EVENTS = [\n'
SRC_SW = '  var SOURCES = {\n    "swansea":[\n'

def main(path):
    s = open(path, encoding="utf-8").read()
    if '"pf-pqaneath-poppets"' in s or 'Stage, dance and music classes' in s:
        sys.exit("already patched")
    for old in (RAIL_OLD, FLAG_OLD, TAG_OLD, EV_ANCHOR, SRC_SW):
        if s.count(old) != 1:
            sys.exit("anchor not found once: " + old[:60])
    s = s.replace(RAIL_OLD, RAIL_NEW).replace(FLAG_OLD, FLAG_NEW).replace(TAG_OLD, TAG_NEW)
    lines = ""
    for e in EV:
        assert e["days"], e["id"]
        e["added"] = ADDED
        lines += "    " + json.dumps(e, ensure_ascii=False) + ",\n"
    s = s.replace(EV_ANCHOR, EV_ANCHOR + lines)
    for i in TAG:
        a = '{"id":"%s",' % i
        if s.count(a) != 1:
            sys.exit("record not found once: " + i)
        s = s.replace(a, a + '"perf":true,')
    s = s.replace(SRC_SW, SRC_SW + "".join("      " + json.dumps(x, ensure_ascii=False) + ",\n" for x in SRC_SWANSEA))
    nb = '    "nearby":[\n'
    if s.count(nb) != 1:
        sys.exit("nearby sources anchor not found once")
    s = s.replace(nb, nb + "".join("      " + json.dumps(x, ensure_ascii=False) + ",\n" for x in SRC_NEARBY))
    open(path, "w", encoding="utf-8").write(s)
    print("added", len(EV), "events, tagged", len(TAG), "existing records, added",
          len(SRC_SWANSEA) + len(SRC_NEARBY), "sources")

if __name__ == "__main__":
    main(sys.argv[1])

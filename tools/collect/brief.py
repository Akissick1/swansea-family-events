"""Hands a refresh run only what is new on each due source (added 2 January 2027).

  python3 tools/collect/brief.py family|adults        (run once, straight after "ledger.py plan")

The page reader (tools/collect/collect.py) opens every source before the refresh and saves the visible text on
the git branch "pages". This script compares each due source with the copy that was last marked full:
  - nothing new: the source is marked full in the ledger for you;
  - something new: the new lines, with the lines around them, go to /tmp/brief/<guide>/<id>.txt for you to read;
  - not readable by the page reader, or no fresh copy: listed for Firecrawl.
"""
import csv, datetime as dt, io, json, os, re, subprocess, sys

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(TOOLS)
REF = "refs/remotes/origin/pages"
MAX_AGE_HOURS = 30


def git(*a):
    r = subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else None


def seen_path(guide):
    return f"{TOOLS}/{guide}/pages_seen.json"


def load_seen(guide):
    return json.load(open(seen_path(guide), encoding="utf-8")) if os.path.exists(seen_path(guide)) else {}


def index(ref=REF):
    t = git("show", f"{ref}:index.tsv")
    out = {}
    for r in csv.DictReader(io.StringIO(t or ""), delimiter="\t"):
        for g in r["guides"].split(","):
            out[g] = r
    return out


def fresh(row):
    at = dt.datetime.strptime(row["read_at"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
    return (dt.datetime.now(dt.timezone.utc) - at).total_seconds() < MAX_AGE_HOURS * 3600


def note_read(guide, sid, status="full"):
    """Called by the ledger when a source is marked full or limited: remember the copy that was read."""
    sha = git("rev-parse", "--verify", "-q", REF)
    row = index().get(f"{guide}:{sid}") if sha else None
    if not row or row["state"] not in ("ok", "partial") or not fresh(row):
        return  # it was read another way, so the saved copy proves nothing
    s = load_seen(guide)
    old = s.get(sid, {})
    copies = [c for c in old.get("copies", []) if old.get("key") == row["key"] and c != sha.strip()][-(KEEP - 1):]
    s[sid] = {"key": row["key"], "copies": copies + [sha.strip()], "date": dt.date.today().isoformat(), "status": status}
    with open(seen_path(guide), "w", encoding="utf-8") as f:
        json.dump(s, f, indent=0, sort_keys=True)


KEEP = 6  # earlier copies compared against, so rotating banners and slow lists do not look new every time
DAY = r"(?:mon|tues?|wed(?:nes)?|thu(?:rs)?|fri|sat(?:ur)?|sun)(?:day)?"
MONTH = r"(?:jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)[a-z]*"
DATE = re.compile(rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s+{MONTH}\b|\b{MONTH}\s+\d{{1,2}}\b|\b\d{{1,2}}[/.]\d{{1,2}}[/.]\d{{2,4}}\b|\b{DAY}\b", re.I)


GENERIC = re.compile(r"^(read|find out|see|view|learn|show|more|book|buy|get|tickets?|info|details?|facebook|twitter|x|instagram|share|"
                     r"privacy|cookies?|terms|contact|home|back|next|previous|login|log in|sign|menu|skip|\d+)\b.{0,18}$", re.I)


def tidy(raw):
    """Put each link beside its own text instead of in a second list. Returns (text lines, {position: url}, other links)."""
    text = [l for l in raw if not l.startswith(("LINK ", "=== "))]
    urls = {}
    for l in raw:
        if l.startswith("LINK ") and " | " in l:
            t, u = l[5:].rsplit(" | ", 1)
            urls.setdefault(t, []).append(u)
    where = {}
    for i, l in enumerate(text):
        where.setdefault(l[:120], []).append(i)
    at, other = {}, []
    for t, us in urls.items():
        spots = where.get(t, [])
        if len(us) == 1 and spots:
            for i in spots:
                at[i] = us[0]
        elif len(us) == len(spots):
            at.update(zip(spots, us))
        else:
            other += [(t, u) for u in us]
    used = set(at.values())
    left = []
    for t, u in other:  # a card that is one big link: its text holds the title, date and venue lines
        if u in used:
            continue
        spot = next((i for i, l in enumerate(text) if i not in at and len(l) >= 8 and l[:110] in t), None)
        if spot is not None:
            at[spot] = u
        elif not GENERIC.match(t):
            left.append((t, u))
        used.add(u)
    return text, at, left


def facts(text):
    """What counts as known: every line, and every date together with the line before and after it, so a new
    date for an old title is still noticed."""
    out = set(text)
    for i, l in enumerate(text):
        if DATE.search(l):
            out.add((text[i - 1] if i else "", l))
            out.add((l, text[i + 1] if i + 1 < len(text) else ""))
    return out


def new_parts(now, before, around=3):
    """(number of new lines, lines to read). before is a list of earlier copies; empty means first read."""
    text, at, other = tidy(now)
    show = lambda i: text[i] + (f"  <{at[i]}>" if i in at else "")
    if not before:
        return len(text), [show(i) for i in range(len(text))] + [f"LINK {t}  <{u}>" for t, u in other]
    known, known_urls = set(), set()
    for b in before:
        bt, ba, bo = tidy(b)
        known |= facts(bt); known_urls |= set(ba.values()) | {u for _, u in bo}
    hit = []
    for i, l in enumerate(text):
        pair = DATE.search(l) and ((text[i - 1] if i else "", l) not in known
                                   and (l, text[i + 1] if i + 1 < len(text) else "") not in known)
        half = DATE.search(l) and i and (text[i - 1], l) not in known and not DATE.search(text[i - 1]) and i in range(len(text)) \
            and (i - 1 in at or i in at) and at.get(i - 1, at.get(i)) not in known_urls
        if l not in known or pair or half:
            hit.append(i)
    keep = sorted({j for i in hit for j in range(max(0, i - around), min(len(text), i + around + 1))})
    out, last, h = [], None, set(hit)
    for j in keep:
        if last is not None and j != last + 1:
            out.append("...")
        out.append(("+ " if j in h else "  ") + show(j))
        last = j
    return len(hit), out


NPT_DAY = re.compile(rf"^{DAY} (\d\d) ({MONTH}) (\d{{4}})$", re.I)


def npt_records(raw):
    """Neath Port Talbot lists every session separately (2,700 of them). Turn them into records."""
    text, at, _ = tidy(raw)
    out = {}
    for i, l in enumerate(text):
        m = NPT_DAY.match(l)
        if not m or not i:
            continue
        d = dt.datetime.strptime(f"{m[1]} {m[2][:3]} {m[3]}", "%d %b %Y").date()
        rest = text[i + 1:i + 3]
        time = rest[0] if rest and re.match(r"^\d\d:\d\d", rest[0]) else ""
        venue = (rest[1] if time and len(rest) > 1 else rest[0] if rest else "")
        out[(text[i - 1], venue, time, d)] = at.get(i - 1, "")
    return out


def npt_parts(now, before):
    """One line for each activity at each venue, with its dates: a few hundred lines instead of 14,000."""
    rec = npt_records(now)
    old = set()
    for b in before:
        old |= set(npt_records(b))
    groups = {}
    for (t, v, tm, d), u in rec.items():
        if (t, v, tm, d) not in old:
            groups.setdefault((t, v, tm), []).append((d, u))
    lines = []
    for (t, v, tm), ds in sorted(groups.items(), key=lambda g: min(g[1])):
        ds.sort()
        days = ", ".join(f"{d.day} {d:%b}{'' if d.year == ds[0][0].year else f' {d.year}'}" for d, _ in ds[:16])
        more = f" and {len(ds) - 16} more to {ds[-1][0].day} {ds[-1][0]:%b %Y}" if len(ds) > 16 else ""
        lines.append(f"{t} | {v} | {tm} | {ds[0][0].year}: {days}{more} | {ds[0][1]}")
    return sum(len(g) for g in groups.values()), [f"{len(rec)} sessions on the page. New ones, grouped: activity | venue | time | dates | link for the first date."] + lines


def main(guide):
    sys.path.insert(0, f"{TOOLS}/{guide}"); sys.path.insert(0, TOOLS)
    import ledger
    git("fetch", "-q", "origin", "+refs/heads/pages:" + REF)
    idx, seen = index(), load_seen(guide)
    if not idx:
        print("The page reader has no saved copies. Read every source with Firecrawl."); return
    rows = {r["key"]: r for r in idx.values()}.values()
    good = sum(r["state"] == "ok" for r in rows)
    if not any(fresh(r) for r in rows):
        print(f"PAGE READER DID NOT RUN. Last copies: {max(r['read_at'] for r in rows)}. Read every source with Firecrawl and say "
              "'ATTENTION: page reader did not run' in the final message.")
    elif good < len(rows) * 0.45:
        print(f"PAGE READER IS STRUGGLING: only {good} of {len(rows)} sources loaded. Say so in the final message.")
    out = f"/tmp/brief/{guide}"; os.makedirs(out, exist_ok=True)
    same, todo, other = [], [], []
    for r in ledger.read(ledger.LEDGER):
        if r["status"] != "todo":
            continue
        row = idx.get(f"{guide}:{r['id']}")
        if not row or row["url"] != r["url"].strip():
            other.append((r, "new source or address, not saved yet")); continue
        if not fresh(row):
            other.append((r, f"saved copy is old ({row['read_at']})")); continue
        if row["state"] not in ("ok", "partial"):
            other.append((r, f"page reader: {row['state']}, {row['note']}")); continue
        now = (git("show", f"{REF}:pages/{row['key']}.txt") or "").splitlines()
        was = seen.get(r["id"])
        before = []
        if was and was["key"] == row["key"]:
            for c in was.get("copies") or [was["copy"]]:
                old = git("show", f"{c}:pages/{was['key']}.txt")
                if old:
                    before.append(old.splitlines())
        n, part = (npt_parts if "npt.gov.uk/culture" in row["url"] else new_parts)(now, before)
        if before and not n and (row["state"] == "ok" or was.get("status") == "limited"):
            status = was.get("status", "full")
            ledger.mark(r["id"], status, row["total"], row["total"], f"page reader: nothing new since {was['date']}")
            same.append(r); continue
        path = f"{out}/{r['id']}.txt"
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"{r['name']}\n{r['url']}\nRead {row['read_at']}, {row['pages']} page(s), page's own total: {row['total'] or 'none shown'}. "
                    f"{'Lines marked + are new since ' + was['date'] if before else 'First read: everything is new'}.\n"
                    + (f"INCOMPLETE: {row['note']}. Mark partial unless you read the rest with Firecrawl.\n" if row["state"] == "partial" else "")
                    + "\n" + "\n".join(part) + "\n")
        todo.append((r, n, row, path))
    print(f"Page reader: {len(same)} due sources have nothing new and are marked full. {len(todo)} to read from files. {len(other)} need Firecrawl.")
    size = sum(os.path.getsize(p) for *_, p in todo)
    print(f"Text to read: about {size // 1000}k characters. Above 200k, share the files between helpers (RUN_RULES 3).")
    print("\nREAD THESE FILES (no credits needed), then mark each one:")
    for r, n, row, path in todo:
        print(f"  {r['id']}  {r['name']}  {n} new lines, {row['pages']} page(s), total {row['total'] or '-'}"
              f"{', INCOMPLETE' if row['state'] == 'partial' else ''}  {path}")
    print("\nREAD THESE WITH FIRECRAWL, then mark each one:")
    for r, why in other:
        print(f"  {r['id']}  {r['name']}  {r['url']}  ({why})")
    for i, n, u in back_online(guide, idx):
        print(f"\nBACK ONLINE: {n} ({i}) loads again at {u}. Check it is the right site, then un-park it in the source list.")


def back_online(guide, idx):
    """Parked sources (dead addresses) that loaded in the last page read."""
    if guide == "family":
        with open(f"{TOOLS}/family/sources.tsv", encoding="utf-8") as f:
            parked = {r["id"]: r["name"] for r in csv.DictReader(f, delimiter="\t") if r["schedule"] == "PARKED"}
    else:
        with open(f"{TOOLS}/adults/sources_split.json", encoding="utf-8") as f:
            parked = {re.sub(r"[^a-z0-9]+", "-", s["n"].lower()).strip("-"): s["n"] for s in json.load(f)
                      if s.get("parked") and not re.search(r"spam|closed|unrelated|different|wrong", s.get("note", ""), re.I)}
    return [(i, n, idx[f"{guide}:{i}"]["url"]) for i, n in parked.items()
            if idx.get(f"{guide}:{i}", {}).get("state") == "ok"]


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("family", "adults"):
        sys.exit(__doc__)
    main(sys.argv[1])

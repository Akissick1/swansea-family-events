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


def note_read(guide, sid):
    """Called by the ledger when a source is marked full."""
    sha = git("rev-parse", "--verify", "-q", REF)
    row = index().get(f"{guide}:{sid}") if sha else None
    if not row or row["state"] != "ok" or not fresh(row):
        return  # it was read another way, so the saved copy proves nothing
    s = load_seen(guide)
    s[sid] = {"key": row["key"], "copy": sha.strip(), "date": dt.date.today().isoformat()}
    with open(seen_path(guide), "w", encoding="utf-8") as f:
        json.dump(s, f, indent=0, sort_keys=True)


def new_parts(now, before, around=3):
    """Lines not in the earlier copy, each with its neighbours so dates and titles stay together."""
    old = set(before)
    hit = [i for i, l in enumerate(now) if l not in old and not l.startswith("=== ")]
    keep = sorted({j for i in hit for j in range(max(0, i - around), min(len(now), i + around + 1))})
    out, last = [], None
    for j in keep:
        if last is not None and j != last + 1:
            out.append("...")
        out.append(("+ " if now[j] not in old else "  ") + now[j])
        last = j
    return len(hit), out


def main(guide):
    sys.path.insert(0, f"{TOOLS}/{guide}"); sys.path.insert(0, TOOLS)
    import ledger
    git("fetch", "-q", "origin", "+refs/heads/pages:" + REF)
    idx, seen = index(), load_seen(guide)
    if not idx:
        print("The page reader has no saved copies. Read every source with Firecrawl."); return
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
        before = (git("show", f"{was['copy']}:pages/{was['key']}.txt") or "").splitlines() if was else []
        n, part = new_parts(now, before)
        if before and not n and row["state"] == "ok":
            ledger.mark(r["id"], "full", row["total"], row["total"], f"page reader: nothing new since {was['date']}")
            same.append(r); continue
        path = f"{out}/{r['id']}.txt"
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"{r['name']}\n{r['url']}\nRead {row['read_at']}, {row['pages']} page(s), page's own total: {row['total'] or 'none shown'}. "
                    f"{'Lines marked + are new since ' + was['date'] if before else 'First read: everything is new'}.\n"
                    + (f"INCOMPLETE: {row['note']}. Mark partial unless you read the rest with Firecrawl.\n" if row["state"] == "partial" else "")
                    + "\n" + "\n".join(part if before else now) + "\n")
        todo.append((r, n, row, path))
    print(f"Page reader: {len(same)} due sources have nothing new and are marked full. {len(todo)} to read from files. {len(other)} need Firecrawl.")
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
            parked = {re.sub(r"[^a-z0-9]+", "-", s["n"].lower()).strip("-"): s["n"] for s in json.load(f) if s.get("parked")}
    return [(i, n, idx[f"{guide}:{i}"]["url"]) for i, n in parked.items()
            if idx.get(f"{guide}:{i}", {}).get("state") == "ok"]


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("family", "adults"):
        sys.exit(__doc__)
    main(sys.argv[1])

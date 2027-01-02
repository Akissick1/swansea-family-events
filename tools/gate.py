"""Finish-line check shared by the family and Grown-Ups refreshes (added 2 January 2027).

Why: the 31 December family run left 20 of 56 sources unopened and blamed a "time budget" that does
not exist. The 1 January Grown-Ups run stopped after 3 minutes with 57 of 62 untouched.
Rule: a source may fail, but it may not be left unopened. No run has a time limit.
"""
import datetime as dt, os, re, sys

EXCUSE = re.compile(r"not opened|un-?opened|never opened|not tried|not visited|not attempted|not checked|"
                    r"skipped this run|time budget|time limit|out of time|no time|lack of time|ran out of time|"
                    r"left for (the )?next|next run|later run", re.I)
# a failed or blocked source must quote what actually went wrong
EVIDENCE = re.compile(r"\b[45]\d\d\b|time[d]?[ -]?out|certificate|dns|refused|error|captcha|cloudflare|security check|"
                      r"blank|empty|no content|cookie|log ?in|sign ?in|robots|not found|unreachable|redirect|script|"
                      r"blocked by|denied|insufficient credits", re.I)


def unopened(rows):
    return [r for r in rows if r.get("status") in ("", "todo", None)
            or (r.get("status") in ("failed", "blocked", "partial")
                and EXCUSE.search(" ".join([r.get("page_total") or "", r.get("read_count") or "", r.get("note") or ""])))]


def check_mark(sid, status, total, count, note):
    """Refuse a mark that is an excuse rather than a result."""
    if status in ("full", "limited"):
        return
    words = " ".join([total or "", count or "", note or ""])
    if EXCUSE.search(words):
        sys.exit(f"refused: {sid}. There is no time limit on this run. Open the page now, then mark what you found.")
    if status in ("failed", "blocked") and not EVIDENCE.search(words):
        sys.exit(f"refused: {sid}. Say what the page or tool returned, for example 'Firecrawl HTTP 404' or 'timed out twice'.")


def gate(rows, quiet=False):
    """Exit 3 while any due source is unopened. Returns normally once all have been tried."""
    left = unopened(rows)
    if left:
        print(f"NOT FINISHED: {len(left)} of {len(rows)} due sources have not been opened. "
              "Do not publish or finish yet. There is no time limit. Open these next:")
        for r in left[:12]:
            print(f"  {r['id']}  {r['name']}  {r['url']}")
        if len(left) > 12:
            print(f"  ... and {len(left) - 12} more. Run 'gate' again after these.")
        sys.exit(3)
    if not quiet:
        print(f"All {len(rows)} due sources have been opened. You can build, check and publish.")


# A run that waited for an answer must not wake up days later and publish old data (Ashley, 2 January 2027).
def stamp(guide_dir):
    """plan writes when the run started."""
    with open(os.path.join(guide_dir, "run_started.txt"), "w") as f:
        f.write(dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"))


def check_age(guide_dir):
    """Exit 4 when this run started more than 24 hours ago."""
    path = os.path.join(guide_dir, "run_started.txt")
    if not os.path.exists(path):
        sys.exit("no start time: run plan at the start of the run")
    age = dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(open(path).read().strip())
    if age > dt.timedelta(hours=24):
        print(f"TOO OLD: this run started {age.days} day(s) ago. Throw it away: publish nothing, push nothing, "
              "and finish with 'Old run discarded, nothing published.'")
        sys.exit(4)

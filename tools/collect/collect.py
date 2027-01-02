"""Page reader: opens every source for both guides in a real browser and saves what a visitor sees.

Added 2 January 2027 (Ashley). Runs on GitHub Actions before each refresh, so no source can be skipped
by a run that stops early, and nothing waits for an approval. There is no AI in it: it is a plain loop.

  python3 tools/collect/collect.py OUT_DIR [--only id,id] [--workers 6]

For each source it writes OUT_DIR/pages/<key>.txt (visible text and links, one item a line) and one line in
OUT_DIR/index.tsv. It clicks or follows "next" and "load more" the way a visitor would.
Rules: honours robots.txt, no hidden data feeds, no disguise, and it never tries to pass a security check:
a page that shows one is recorded as blocked.
"""
import asyncio, csv, datetime as dt, hashlib, json, os, re, sys, time
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from urllib.robotparser import RobotFileParser

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
AGENT = "SwanseaFamilyEventsBot"
MAX_PAGES = {"default": 12, "www.npt.gov.uk": 30, "www.chortle.co.uk": 30, "events.swansea-union.co.uk": 40}
ONE_PAGE = {"www.swanseascoop.com", "swanseabaynews.com"}  # archives: the newest page is the one that matters
MAX_LINE = 180  # listing facts only, never whole descriptions
COLS = ["key", "guides", "name", "url", "state", "http", "pages", "total", "lines", "hash", "read_at", "note"]
WALL = re.compile(r"verify(ing)? (that )?you are (a )?human|checking your browser|just a moment|attention required|"
                  r"access denied|unusual traffic|are you a robot|captcha|request blocked", re.I)
TOTAL = [re.compile(p, re.I) for p in (
    r"\b\d+\s*(?:-|–|to)\s*\d+\s+of\s+([\d,]+)\b", r"\b([\d,]+)\s+event\(s\) match",
    r"\b([\d,]+)\s+(?:events?|results?|classes|listings)\s+(?:found|match)", r"\bdiscover\s+([\d,]+)\b")]

# The next control a visitor would press. Returns a link, or marks a button for clicking.
NEXT_JS = r"""() => {
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const off = e => e.disabled || e.getAttribute('aria-disabled') === 'true' ||
    /\b(disabled|inactive|off)\b/i.test((e.className || '') + ' ' + ((e.parentElement || {}).className || ''));
  document.querySelectorAll('[data-sfe-next]').forEach(e => e.removeAttribute('data-sfe-next'));
  const next = /^(next( page)?|older events|next events|›|»|→|>|>>)$/i;
  const more = /^(load|show|view|see) more( events| results| listings)?$/i;
  const inPager = e => !!e.closest('nav,ul,ol,[class*=pag],[class*=Pag],[id*=pag],[class*=result],[class*=list]');
  const inSlider = e => !!e.closest('[class*=slick],[class*=swiper],[class*=carousel],[class*=Carousel],[class*=slider],[class*=datepicker],[class*=DatePicker],[class*=ui-date]');
  for (const e of document.querySelectorAll('a,button,[role=button],input[type=button],input[type=submit]')) {
    if (!vis(e) || off(e) || inSlider(e)) continue;
    const t = (e.innerText || e.value || '').replace(/\s+/g, ' ').trim();
    const l = (e.getAttribute('aria-label') || e.title || '').trim();
    const hit = e.rel === 'next' || more.test(t) || ((next.test(t) || next.test(l) || /^(go to )?next page/i.test(l)) && inPager(e));
    if (!hit) continue;
    const h = e.tagName === 'A' ? e.getAttribute('href') : null;
    if (h && !/^(#|javascript:)/i.test(h) && new URL(e.href).host === location.host && e.href.split('#')[0] !== location.href.split('#')[0])
      return {href: e.href};
    e.setAttribute('data-sfe-next', '1');
    return {click: true};
  }
  return null;
}"""
TEXT_JS = r"""() => {
  const out = [], seen = new Set();
  const line = s => { s = s.replace(/\s+/g, ' ').trim(); if (s.length > 1) out.push(s); };  // repeats kept: two events can share a date line
  const add = s => { if (!seen.has(s)) { seen.add(s); out.push(s); } };
  const skip = 'header,footer,nav,[role=navigation],[role=banner],[role=contentinfo],[id*=cookie],[class*=cookie],script,style,noscript';
  let root = document.querySelector('main,[role=main],#main,#content');
  if (!root || (root.innerText || '').trim().length < 300) root = document.body;
  const keep = e => !e.closest(skip);
  (root.innerText || '').split('\n').forEach(line);
  for (const a of root.querySelectorAll('a[href]')) {
    if (!keep(a)) continue;
    const t = (a.innerText || a.title || a.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim();
    if (t && /^https?:/.test(a.href)) add('LINK ' + t.slice(0, 120) + ' | ' + a.href.split('#')[0]);
  }
  return out;
}"""


def key(url):
    u = urlsplit(url)
    base = re.sub(r"[^a-z0-9]+", "-", (u.netloc.replace("www.", "") + u.path + "-" + u.query).lower()).strip("-")
    return base[:60] + "-" + hashlib.sha1(url.encode()).hexdigest()[:6]


def sources():
    out = {}
    def put(guide, sid, name, url):
        k = key(url)
        s = out.setdefault(k, {"key": k, "name": name, "url": url, "guides": []})
        s["guides"].append(f"{guide}:{sid}")
    with open(f"{TOOLS}/family/sources.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            put("family", r["id"], r["name"], r["url"].strip())
    for s in json.load(open(f"{TOOLS}/adults/sources_split.json", encoding="utf-8")):
        put("adults", re.sub(r"[^a-z0-9]+", "-", s["n"].lower()).strip("-"), s["n"], s["u"].strip())
    return list(out.values())


def start_url(url):
    """Ask Neath Port Talbot for its own 100-a-page view, which its page offers visitors."""
    u = urlsplit(url)
    if u.netloc == "www.npt.gov.uk" and "whats-on-in-npt" in u.path and "event-details" not in u.path:
        return urlunsplit(u._replace(query="page=1&size=100"))
    return url


def numbered_next(url, n):
    """For the sites whose own pager uses ?page=N in the address."""
    u = urlsplit(url)
    if u.netloc == "www.npt.gov.uk" and "size=100" in u.query:
        q = dict(parse_qsl(u.query)); q["page"] = str(n)
        return urlunsplit(u._replace(query=urlencode(q)))
    return None


def find_total(lines):
    head = "\n".join(l for l in lines if not l.startswith("LINK "))
    for p in TOTAL:
        m = p.search(head)
        if m:
            return int(m.group(1).replace(",", ""))
    return None


class Robots:
    def __init__(self, req):
        self.req, self.cache = req, {}

    async def ok(self, url):
        host = "{0.scheme}://{0.netloc}".format(urlsplit(url))
        if host not in self.cache:
            rp = RobotFileParser()
            try:
                r = await self.req.get(host + "/robots.txt", timeout=15000)
                body = await r.text() if r.ok else ""
                rp.parse(body.splitlines() if "<html" not in body[:500].lower() else [])
            except Exception:
                rp.parse([])
            self.cache[host] = rp
        return self.cache[host].can_fetch(AGENT, url)


COOKIES = re.compile(r"^(reject( all)?( cookies)?|decline( all)?|refuse( all)?|(use )?(only )?(strictly )?necessary( cookies)?( only)?|deny|continue without accepting)$", re.I)


async def decline_cookies(page):
    """Say no to the cookie banner, which otherwise covers the page controls."""
    try:
        b = page.get_by_role("button", name=COOKIES).first
        if await b.is_visible(timeout=800):
            await b.click(timeout=3000)
            await page.wait_for_timeout(600)
    except Exception:
        pass


async def settle(page):
    try:
        await page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    await page.wait_for_timeout(1200)


async def read_one(browser, robots, s):
    row = {c: "" for c in COLS}
    row.update(key=s["key"], guides=",".join(s["guides"]), name=s["name"], url=s["url"], pages=0,
               read_at=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"))
    lines, seen, chunks = [], set(), []
    url = start_url(s["url"])
    if not await robots.ok(url):
        return dict(row, state="blocked", note="the site's robots.txt asks automated readers to stay out"), []
    ctx = await browser.new_context(locale="en-GB", timezone_id="Europe/London", viewport={"width": 1366, "height": 900})
    page = await ctx.new_page()
    try:
        resp = None
        for attempt in (1, 2):
            try:
                resp = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                if resp is None or resp.status < 500:
                    break
            except Exception as e:
                if attempt == 2:
                    return dict(row, state="failed", note="error: " + str(e).splitlines()[0][:140]), []
            await asyncio.sleep(4)
        row["http"] = resp.status if resp else ""
        await settle(page)
        await decline_cookies(page)
        cap = MAX_PAGES.get(urlsplit(url).netloc, MAX_PAGES["default"])
        ended = "last page"
        n = 0
        while n < cap:
            n += 1
            got = await page.evaluate(TEXT_JS)
            body = " ".join(got[:40])
            if n == 1:
                if WALL.search(body) and len(got) < 40:
                    return dict(row, state="blocked", note="the site shows a security check"), []
                if resp and resp.status >= 400:
                    return dict(row, state="blocked" if resp.status in (401, 403, 429) else "failed",
                                note=f"HTTP {resp.status}"), []
            got = [l if l.startswith("LINK ") else l[:MAX_LINE] for l in got]
            if n > 1 and not set(got) - seen:  # pressing next changed nothing
                n -= 1
                break
            if chunks and len(set(chunks[-1]) - set(got)) <= 2:  # "load more" grew the same page
                chunks[-1] = got
            else:
                chunks.append(got)
            seen.update(got)
            lines = []
            for i, c in enumerate(chunks):
                lines += ([f"=== page {i + 1} ==="] if i else []) + c
            if urlsplit(url).netloc in ONE_PAGE:
                ended = "last page"
                break
            nxt = await page.evaluate(NEXT_JS)
            num = numbered_next(url, n + 1)
            if num and (find_total(lines) or 0) <= n * 100:
                break
            if not nxt and not num:
                break
            if n == cap:
                ended = f"stopped at {cap} pages"
                break
            await asyncio.sleep(1.5)  # be gentle with small sites
            try:
                target = num or nxt.get("href")
                if target:
                    if not await robots.ok(target):
                        ended = "robots.txt closes the next page"
                        break
                    r = await page.goto(target, wait_until="domcontentloaded", timeout=45000)
                    if r and r.status >= 400:
                        ended = f"page {n + 1} gave HTTP {r.status}"
                        break
                else:
                    await page.locator("[data-sfe-next]").first.click(timeout=8000)
                await settle(page)
            except Exception as e:
                ended = f"page {n + 1} error: " + str(e).splitlines()[0][:100]
                break
        total = find_total(lines)
        real = [l for l in lines if not l.startswith("===")]
        state = "ok"
        if len(real) < 8:
            state, ended = "thin", "almost no text on the page"
        elif ended != "last page":
            state = "partial"
        row.update(state=state, pages=n, total=total or "", lines=len(real), note=ended,
                   hash=hashlib.sha1("\n".join(sorted(real)).encode()).hexdigest()[:12])
        return row, lines
    except Exception as e:
        return dict(row, state="failed", note="error: " + str(e).splitlines()[0][:140]), lines
    finally:
        await ctx.close()


async def main(out, only, workers):
    from playwright.async_api import async_playwright
    todo = [s for s in sources() if not only or only & {g.split(":", 1)[1] for g in s["guides"]}]
    os.makedirs(f"{out}/pages", exist_ok=True)
    rows, t0 = [], time.time()
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        req = await p.request.new_context()
        robots = Robots(req)
        hosts, sem = {}, asyncio.Semaphore(workers)

        async def job(s):
            async with hosts.setdefault(urlsplit(s["url"]).netloc, asyncio.Semaphore(1)), sem:
                try:
                    row, lines = await asyncio.wait_for(read_one(browser, robots, s), timeout=600)
                except Exception as e:
                    row = {c: "" for c in COLS}
                    row.update(key=s["key"], guides=",".join(s["guides"]), name=s["name"], url=s["url"],
                               state="failed", note=f"error: {type(e).__name__} after 10 minutes")
                    lines = []
                path = f"{out}/pages/{s['key']}.txt"
                if lines and row["state"] in ("ok", "partial", "thin"):
                    with open(path, "w", encoding="utf-8") as f:
                        f.write("\n".join(lines) + "\n")
                rows.append(row)
                print(f"{row['state']:8} {row['pages'] or 0:>3}p {str(row['total']):>5} {row['name'][:45]:45} {row['note']}", flush=True)
        await asyncio.gather(*(job(s) for s in todo))
        await req.dispose()
        await browser.close()
    assert len(rows) == len(todo), "a source has no result line"
    rows.sort(key=lambda r: r["key"])
    with open(f"{out}/index.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows)
    n = {}
    for r in rows:
        n[r["state"]] = n.get(r["state"], 0) + 1
    print(f"Opened {len(rows)} of {len(todo)} sources in {time.time() - t0:.0f}s: {n}")


if __name__ == "__main__":
    a = sys.argv[1:]
    only = set(a[a.index("--only") + 1].split(",")) if "--only" in a else None
    workers = int(a[a.index("--workers") + 1]) if "--workers" in a else 6
    asyncio.run(main(a[0], only, workers))

# Rules for every refresh run (family and Grown-Ups)

Set by Ashley on 2 January 2027 after runs stopped early. Where these differ from older wording in a task or runbook, these win.

1. **No time limit.** No run has a time budget. Never stop, shorten or skip for time.
2. **Open every due source.** First pass: open page one of every source on the ledger list. Second pass: extra pages and event pages.
3. **Firecrawl when in doubt.** If WebFetch asks for approval or refuses, do not wait and do not retry it. Read the page with `firecrawl_scrape` (formats ["markdown"], onlyMainContent true, waitFor 4000, about 1 credit). Limit: 150 credits a run, 250 for the family run that is first in the month. One credit for each due source comes before any second page.
4. **Mark each source as you finish it.** Say what you found. `failed` and `blocked` need the real error (for example "Firecrawl HTTP 404"). The ledger refuses excuses.
5. **Gate before publishing.** Run `python3 tools/<family or adults>/ledger.py gate`. While it says NOT FINISHED, go back and open what it lists.
6. **Never wait for a person.** If a tool asks for approval, use another route.
7. **Read only what a visitor sees.** No hidden data feeds, no getting round security checks.

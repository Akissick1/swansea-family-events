# Rules for every refresh run (family and Grown-Ups)

Set by Ashley on 2 January 2027 after runs stopped early. Where these differ from older wording in a task or runbook, these win.

1. **No time limit.** No run has a time budget. Never stop, shorten or skip for time.
2. **Open every due source.** First pass: open page one of every source on the ledger list. Second pass: extra pages and event pages.
3. **Never use WebFetch.** It asks for approval even when the task is set to approve automatically, and nobody is there to answer: a run on 21 December is still waiting for an answer. This overrides every mention of WebFetch in a task or runbook. Find pages with WebSearch and read them with `firecrawl_scrape` (formats ["markdown"], onlyMainContent true, waitFor 4000, about 1 credit). Limit: 150 credits a run, 250 for the family run that is first in the month. One credit for each due source comes before any second page.
4. **Mark each source as you finish it.** Say what you found. `failed` and `blocked` need the real error (for example "Firecrawl HTTP 404"). The ledger refuses excuses.
5. **Gate before publishing.** Run `python3 tools/<family or adults>/ledger.py gate`. While it says NOT FINISHED, go back and open what it lists.
6. **Never wait for a person (Ashley, 2 January 2027: a missed approval must never stop the guides).** Use only tools that run without asking: WebSearch, Firecrawl, the shell, the files in this repo, the Artifact tool, the repo tools and the Netlify reader. If a tool is refused or asks for approval, do not call it again in this run: carry on without it, finish and publish the rest, and name it in the final message.
7. **Read only what a visitor sees.** No hidden data feeds, no getting round security checks.

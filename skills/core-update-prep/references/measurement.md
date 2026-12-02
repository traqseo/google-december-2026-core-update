# Measuring a core update

## Before the start notice: baseline
Save everything into the run folder under `baseline/`, as raw JSON, with the dates in the file name.
1. **Search Console** (`scripts/gsc_pull.py`, a Search Console MCP, or UI exports; web):
   - `gsc-3m-query-page.json`: the last 3 months, query + page, `row_limit` 25000.
   - `gsc-week-query-page.json`: the last full Mon–Sun week before the start notice, query + page.
   - `gsc-3m-long5.json`, `-long7.json`, `-long10.json`: the 5+/7+/10+ word regexes, query + page, with bots excluded.
   - `gsc-week-device-country.json`: the same week by device and country (no query), as totals for the comparison.
   - Search Console data lags 2–3 days; never treat the last 2 days as complete.
2. **Rank tracker** snapshot, on mobile **and** desktop:
   - Export both devices separately; many trackers default to one.
   - If the top 10 long questions from the run aren't tracked, propose adding them on both devices plus the brand terms. Ask before POSTing.
3. **Dashboard state:** copy the incident text and the time checked into `baseline/dashboard.md`.
4. **Annotations:** list key dates in the run README: the announcement (24 Nov), the rollout start and end, and every content change we ship, with its URL.

## During the rollout
- Don't react to daily swings. Rollouts take up to two weeks, and third-party tools were unreliable mid-rollout in November (Glenn Gabe).
- Keep publishing on schedule. Each new post gets the long-question pass first.
- Log the start and end times from the dashboard.
- Paid research for the next clusters is fine (Standard queues, within the spend rules).

## After: completion + one full week
1. Confirm completion on the dashboard. Wait until a full Mon–Sun week of data has passed after it.
2. Pull the same files as the baseline into `after/` for that week (and the 3 months ending on it).
3. Run `scripts/compare.py baseline/gsc-week-query-page.json after/gsc-week-query-page.json` (add `--clusters clusters.json` to roll up by cluster).
   - It reports clicks, impressions and position for all queries and for 5+/7+/10+ word queries, plus winners and losers by page and by cluster.
   - **A rise in 7+ and 10+ word impressions is the clearest sign the update touched long questions.**
4. Check Web, Images and Video separately (Google's instruction).
5. Compare the two page exports for decaying pages (a content-decay skill if you have one) and triage: refresh, consolidate or prune.
6. **Personalization trace:** compare rank-tracker positions with Search Console average positions on branded and repeat-visit queries. A widening gap is personalization.
7. **Large, sustained drops:** run Google's self-assessment questions (helpful content page) and a technical SEO audit **before** rewriting. Small drops: no drastic action.
8. Raptive's refresh window is 60 days before and after a change; judge content upgrades on that window, not the update week.

## Seasonality warning
Weeks in late November and December contain Black Friday, Cyber Monday and holidays. Seasonal businesses have their own peaks in the same window. Compare against the same weeks last year when the property has that data, and state the caveat in every report.

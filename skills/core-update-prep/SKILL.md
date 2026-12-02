---
name: core-update-prep
description: Prepare a site for a Google core update and measure it afterwards, starting with the December 2026 core update (longer and more complex questions, personalized results). Covers the whole flow - check the update's live status, record a Search Console and rank-tracker baseline, mine long and question-style queries from Search Console, expand them with People Also Ask, autocomplete and DataForSEO under a spend limit, cluster them into one page per need, map them to existing content, brief a writer to upgrade or write pages, review with approval, then compare before and after. Use when the user mentions a core update, the December 2026 update, a Google algorithm update, preparing for an update, long-tail or long questions, question keywords, query fan-out, complex queries, personalization in Google Search, refreshing posts for an update, or checking what an update did to rankings.
license: MIT
metadata:
  author: TraqSEO
  homepage: https://traqseo.com
  version: "1.0.0"
---

# Core update prep

One reusable flow for every Google core update. Each update's facts live in a dated file (`references/updates/<month>-<year>.md`, first: `december-2026.md`). Each site gets a profile (`references/sites/`, copy one of the examples).

Built by [TraqSEO](https://traqseo.com) from research done on 1 December 2026, a week after Google preannounced the December 2026 core update. The sub-question method is adapted from RomeoSEO's MIT-licensed query-fan-out-coverage (`references/credits.md`).

## Ground rules
- **Approval:** never publish, deploy, send or schedule anything without the user's explicit yes for that exact change. Client sites also need the client's approval.
- **Credentials:** come from environment variables (`GSC_ACCESS_TOKEN`, `DATAFORSEO_LOGIN`, `DATAFORSEO_PASSWORD`). Never print, log or commit them.
- **Paid DataForSEO calls:** a run may spend up to **$1 without asking** (`D4S_AUTO_LIMIT`), must ask above that, and **never passes $3** (`D4S_HARD_LIMIT`). Always `--dry-run` first, and reuse saved research before paying. `scripts/d4s.py` enforces this and logs every call to `<run>/spend.jsonl`.
- **One strong page per underlying need.** Never one per phrasing, city or segment: that is the doorway and scaled-content risk, which Google's spam policies apply to AI Overviews and AI Mode too.
- **Sources:** keep Google's official statements, journalists' reports and speculation apart, every time. Facts come from sources opened in the session; legal or safety rules only from the official source.
- **Rank checks:** run them on mobile **and** desktop, with brand terms, at the right location.
- **Dates:** change modified dates only for substantive edits.

## Read first
| File | When |
|---|---|
| `references/updates/december-2026.md` | Always: the update's facts and "last checked" date |
| `references/sites/<site>.md` | Always: property, paths, writer rules, approver, topic regexes |
| `references/long-question-discovery.md` | Steps 1–3: regex patterns, sources, DataForSEO endpoints and prices, evidence labels |
| `references/clustering-and-decisions.md` | Step 4: page boundaries, coverage statuses, decision table, guards |
| `references/content-playbook.md` | Steps 5–6: writing for long questions, the 13-step refresh checklist |
| `references/writer-brief.md` | Step 5: the brief and the task template |
| `references/measurement.md` | Steps 1 and 7: baseline files, during the rollout, the after-comparison |
| `references/personalization.md` | Planning and reporting: what personalization means and what each site type can do |

**New site:** copy `references/sites/example-blog.md` (a Markdown blog) or `example-shop.md` (a shop with an article blog), fill in every field, and confirm the Search Console property name.

## Entry points
`/core-update-prep <site> [check | baseline | research | plan | write | review | measure]`
- **No step given:** run check → baseline → research → plan, then stop and present the plan.
- **write** and **review:** only for items the user approved from a plan.
- **measure:** after the update completes plus one full week.

**Run folder:** `<research dir>/<YYYY-MM-DD>-core-update-<update>/`, with `baseline/`, `after/`, `items/` and a `README.md` from `templates/run-readme.md`. Log every step, file, cost and decision as you go.

Scripts live in this skill's `scripts/` folder (`$S` below). Run them with `python3 -I`; they need the standard library only.

## 0. Check
1. Fetch the update's Search Status Dashboard incident (URL in the facts file) and the dashboard history page, and compare them with the facts file.
   - If the state changed (started, finished, new wording, a new update announced), show the difference, then update the file and its "Last checked" date.
   - A new update gets a new facts file in the same format.
2. Load the site profile and refresh its moving parts (the list of posts and their dates).
3. Tell the user in 3–4 lines: the update's state, what this run will do, and the expected spend ($0 unless step 3 runs).

## 1. Baseline (before the start notice; skip if this update's baseline already exists)
Save to `baseline/` with the file names in `references/measurement.md`:
```sh
python3 -I $S/gsc_pull.py --site <property> --start <3 months back> --end <2 days ago> \
  --include '^(\S+\s+){4,}\S+$' --exclude '^\d+:' '<brand regex>' --out baseline/gsc-3m-long5.json
python3 -I $S/gsc_pull.py --site <property> --start <Mon> --end <Sun> --out baseline/gsc-week-query-page.json
```
Add the 7+ and 10+ word pulls and a device/country week (`--dims device country`).
- **No API token:** export the same views from the Search Console UI as CSV. The scripts read CSV exports too, capped at 1,000 rows.
- Also snapshot your rank tracker on both devices and save the dashboard text.

## 2. Research: your own demand (free)
```sh
python3 -I $S/classify_gsc.py baseline/gsc-3m-long5.json --profile <profile.md> --out .
```
1. Read `summary.md`: length buckets, query types, the pages collecting long queries, and "shown but not clicked".
2. When a real theme appears in the `other` topic, add it to the profile's topic regexes.
3. **Optional:** a Bing Webmaster Tools AI Performance export (grounding queries) saved as `bing-grounding.csv`.
4. **Community wording** (forums, Reddit, product Q&A, support tickets, site search) saved as `forum-questions.csv` with a `question` column.
5. Earlier research CSVs become `--extra` inputs in step 4.

## 3. Research: expansion (paid, gated, optional)
Only for the top clusters that need more evidence, usually the longest real questions in the top 3–5 clusters.
1. Write `autocomplete-prefixes.txt`, `serp-questions.txt` (10–30 questions) and/or `labs-seeds.txt`.
2. Check the balance, do a dry run, then run:
```sh
python3 -I $S/d4s.py balance
python3 -I $S/expand.py --run . --location <code> --serp serp-questions.txt --aio --autocomplete autocomplete-prefixes.txt --dry-run
python3 -I $S/expand.py --run . --location <code> --serp serp-questions.txt --aio --autocomplete autocomplete-prefixes.txt
```
3. Above the no-ask limit the script stops and says so. Show the user the estimate, wait for a yes, then re-run with `--approved`. At the hard limit it refuses; cut the batch.
4. For the 10–20 longest real questions, look at the AI Mode answer (DataForSEO `ai_mode` endpoint or manually). Note which sub-questions it covers and whom it cites.

## 4. Plan: cluster, map, decide
```sh
python3 -I $S/cluster.py --run . --profile <profile.md> [--drop <words that don't change the need>] [--extra forum-questions.csv bing-grounding.csv]
python3 -I $S/coverage.py --run . --md-dir <posts dir> | --html-dir <drafts dir> [--pages saved-pages.json] --base-url <site>
```
1. Read `clusters.md` and `coverage.md`. **Confirm by reading the sections** for every row you act on: the "?" statuses are word-overlap guesses.
2. Apply `references/clustering-and-decisions.md` to each cluster: add a section, refresh, merge, new page (only past the gate), leave it, or off-site. Check for cannibalization where two of your URLs compete, and apply the "answered but no clicks" rule.
3. Write `cluster-report.md` from `templates/cluster-report.md`: a coverage map per cluster, the build list with priority labels, the off-site and leave-it lists, and a re-test plan.
4. **Stop and present the plan:** the build list (top items first), the effort each takes, what needs client approval, and the personalization actions. The user picks the items to write.

## 5. Write (approved items only)
For each approved item, make `items/<slug>/TASK.md` from `references/writer-brief.md`. It holds:
- the site's writer rules, then the long-question brief;
- the cluster CSV and the coverage rows;
- the allowed sources and the pages to link to.

Pick the mode: pre-publish pass, upgrade, or new page. Give the task to the writer (a person, or a model with file access) one item at a time. The writer works on copies in the item folder, never on live files.

## 6. Review and publish
1. Verify every changed claim in `CHANGES.md` against its source, and resolve or remove every `[VERIFY]`.
2. Check the passages: each section answers its question in its opening sentences and stands on its own.
3. Check the site's own rules: tests, lengths, naming, byline.
4. Edit out AI-sounding filler.
5. Change modified dates only for substantive changes to live pages.
6. Show the user the diff or a preview and the exact list of changes. Publish only after a yes, and back up the live version first.
7. Log the change date, URL and what changed in the run README. Those are the annotations for step 7.

## 7. Measure (completion notice + one full week)
Follow `references/measurement.md`:
1. Pull the same files into `after/`.
2. Run `python3 -I $S/compare.py baseline/gsc-week-query-page.json after/gsc-week-query-page.json --clusters clusters.json --out after/compare.md`.
3. Check the gap between your rank tracker and Search Console.
4. Report what moved, with the seasonality caveat.
5. For large, sustained drops, run Google's self-assessment and a technical audit before any rewrite.

## Report back to the user
Use plain language and keep it short: what was found (with numbers), what you recommend and why, what it costs, and what needs their yes. Mark what Google said officially apart from speculation whenever the update itself comes up.

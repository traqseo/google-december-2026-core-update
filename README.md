# Google December 2026 Core Update: prep checklist and free Claude Code SEO skill

> **Status, last checked 2 December 2026:** announced on 24 November 2026, **not rolling out yet**. Google says it will post the start date on its [Search Status Dashboard](https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X) the day the rollout begins.

The Google December 2026 core update is a broad ranking update that Google announced in advance on 24 November 2026. It focuses on how Google's systems "understand and rank relevant content (including for longer and more complex questions)". It also improves "personalized results for people who have personalization turned on". It applies to every country and language. To prepare:
1. Record a Search Console baseline before the rollout starts.
2. Find the long, multi-part questions your pages already show up for.
3. Make sure one strong page answers each of those needs.
4. Wait a full week after the rollout ends before you judge the result.

This repository gives you that whole process as a free, open-source **Claude Code SEO skill**, `core-update-prep`. It also works in Codex, Cursor and other agents that read `SKILL.md` files. Overview page: [traqseo.github.io/google-december-2026-core-update](https://traqseo.github.io/google-december-2026-core-update/).

```sh
npx skills add traqseo/google-december-2026-core-update
```

## What is the Google December 2026 core update?

It is the fourth Google core update of 2026, and the first Google has announced before release. Google's full statement on the dashboard (24 Nov 2026, 07:03 PST):

> "Preannounced the December 2026 core update, which focuses on multiple improvements to how our systems understand and rank relevant content (including for longer and more complex questions), as well as improving personalized results for people who have personalization turned on. This core update applies to all locations and languages where Google Search is available, and our guidance about general core updates applies. This update is scheduled to be released in December 2026."

It is also the first 2026 core update with a stated focus. The March, May and November updates came with a rollout window only.

## When will the December 2026 core update roll out?

Google has not given a date. A Google spokesperson told [Search Engine Roundtable](https://www.seroundtable.com/google-december-2026-core-update-42615.html): "We don't have a date yet -- we will announce it as usual the day it starts rolling out."

| Claim | Who says so |
|---|---|
| It is scheduled for December 2026 and applies everywhere | **Google**, [Search Status Dashboard](https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X) |
| It was "not imminent" when asked in late November | **Google spokesperson**, via [SER](https://www.seroundtable.com/google-december-2026-core-update-42615.html) |
| Advance notice is given under the UK CMA's fair ranking requirements | **Google**, [Search Central: stay informed](https://developers.google.com/search/docs/ranking/stay-informed) (general policy) |
| It will start no earlier than about 15 December | **Speculation** (Lily Ray, counting a UK notice period) |
| It could be a big one; changes made now won't influence it | **Speculation** (Glenn Gabe) |

The other 2026 core updates took 12 to 14 days to roll out. If December's starts in mid-December, it should finish around the end of the month. The first fair before-and-after read would then come in the **second week of January 2027**.

## Why "longer and more complex questions" matters

People now type, and speak, full questions with conditions attached. For example: "which SEO plan should a small bakery pick if it has no blog". Google's AI Overviews and AI Mode answer such questions by running several related searches ("query fan-out") and drawing on the pages that answer each part. The average AI Mode question is three times as long as a classic search ([Google](https://blog.google/products-and-platforms/products/search/ai-mode-us-insights/)).

What that means for a site:
- **One strong page per need beats many thin pages.** Google's [AI search guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) says you don't need a page for every way of phrasing a question. Pages built only to catch those variations can break the scaled content abuse policy.
- **Each section answers one sub-question in its opening lines.** In a [study of 15.7 million AI Mode citations](https://www.relevantaudience.com/geo/ai-mode-citations-passage-study/), the cited passage had a median length of 117 words, and 80% of cited passages put the answer in the first sentence.
- **First-hand material wins.** Your own data, real examples, prices and judgements count. In SISTRIX's analysis of the November 2026 update, pages whose content could be summarised in a few sentences lost visibility, and pages with their own data or function gained.

## What does "personalized results" mean?

It most likely refers to Google's **Search Services Personalization** setting, which carried over each signed-in user's earlier Web & App Activity choice, so many people probably have it on ([Google Help](https://support.google.com/websearch/answer/17025248)). Google hasn't said which parts of personalization this update changes. Personalization mostly reorders results for people who already know a site. The one lever Google gives site owners is **Favorites** (formerly Preferred Sources): a link like `https://www.google.com/preferences/favorites?q=example.com` that readers can use to add your site. Rank trackers show unpersonalized results, so treat Search Console as your source of truth from here on.

## How to prepare for the December 2026 core update

1. **Record a baseline now.** Export three months of Search Console data, plus the last full week, by query and page. Snapshot your rank tracker on mobile and desktop.
2. **Find your long questions.** In Search Console, filter queries with the regex patterns below. Note which page Google shows for each one.
3. **Group them by need.** Different wordings of one question are one sub-question, so groups replace keyword lists.
4. **Check what your pages already answer.** Each question ends up answered, partly answered, buried, on the wrong page, or missing.
5. **Upgrade before you create.** Add a section to the page that already ranks. Make a new page only when the question needs a different format and its top results differ.
6. **Fix unpublished posts first.** They have no ranking history to lose.
7. **Don't panic-edit during the rollout.** Google weighs months of data, and swings during a rollout are noisy.

The skill runs these steps for you, then stops with a plan for you to approve.

### Search Console regex for long questions

Paste these into Performance › Search results › Query › Custom (regex). They use RE2 syntax.

| Find | Pattern |
|---|---|
| Queries of 5+ words | `^(\S+\s+){4,}\S+$` |
| Queries of 7+ words | `^(\S+\s+){6,}\S+$` |
| Queries of 10+ words (AI Mode style) | `^(\S+\s+){9,}\S+$` |
| Questions | `(?i)^(who\|what\|why\|how\|when\|where\|which\|can\|does\|do\|is\|are\|should)\b` |
| Long questions | `(?i)^(who\|what\|why\|how\|when\|where\|which\|can\|does\|do\|is\|are\|should)\b(\s+\S+){5,}$` |
| Comparisons and decisions | `(?i)\b(vs\|versus\|or\|better\|best\|worth\|compare\|alternatives?\|instead of)\b` |
| Bot noise to exclude ("Doesn't match") | `^\d+:` |

## What should I check in my data after the core update?

Wait until the dashboard says the rollout is complete, then let one more full week pass. Compare that week with the week **before the rollout started**, as [Google recommends](https://developers.google.com/search/docs/appearance/core-updates), and check Web, Images and Video separately. The clearest sign the update touched long questions is a change in impressions for 7+ and 10+ word queries. The skill's `compare.py` reports exactly that, by page and by topic.

## How to recover from a Google core update

Google's advice: don't make drastic changes for small drops; ask its self-assessment questions about content quality honestly; improve what deserves improving. Recovery can take months, often until the next core update ([Search Central](https://developers.google.com/search/docs/appearance/core-updates)). Deleting content is "a last resort". The skill's measurement step sends large, sustained drops to a quality review and a technical audit before any rewrite.

## Google core updates in 2026

From Google's [Search Status Dashboard history](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history):

| Update | Started | Rollout |
|---|---|---|
| March 2026 core update | 27 Mar | 12 days 4 hours |
| May 2026 core update | 21 May | 11 days 21 hours |
| November 2026 core update | 10 Nov | 13 days 20 hours (done 24 Nov) |
| **December 2026 core update** | **Announced 24 Nov** | **Not started at last check** |

Spam updates in 2026 ran on 24 Mar, 24 Jun, 18 Aug and 24 Sep. There was no helpful content update.

## The skill: core-update-prep

A Claude Code skill (an agent skill) that runs the full core update workflow on your own site:

| Step | What it does | Cost |
|---|---|---|
| Check | Reads Google's Search Status Dashboard and updates the dated facts file | Free |
| Baseline | Saves Search Console and rank-tracker snapshots before the rollout | Free |
| Research | Pulls and classifies long, question-style and comparison queries from Search Console | Free |
| Expand | Adds People Also Ask, autocomplete, AI Overview and keyword data from DataForSEO, behind a spend limit | Usually cents per topic |
| Plan | Groups questions into one page per need, maps them to your existing posts, and decides: add a section, upgrade, new page, leave it, or handle off-site | Free |
| Write | Builds a writer brief per approved page: answer first, one sub-question per section, first-hand material, sources for every claim | Free |
| Measure | Compares the week after the update with the week before, including long-question impressions | Free |

It never publishes anything by itself. It stops at the plan and waits for you.

**Install**

```sh
npx skills add traqseo/google-december-2026-core-update
```

Or copy `skills/core-update-prep/` into `~/.claude/skills/` (Claude Code) or your agent's skills folder. Then ask your agent to "prepare example.com for the December core update", or run `/core-update-prep example.com`.

**Requirements**
- Python 3.9 or newer (the scripts use the standard library only).
- **Search Console:** an OAuth token in `GSC_ACCESS_TOKEN` with the `webmasters.readonly` scope, or plain CSV exports from Search Console.
- **Optional, DataForSEO:** `DATAFORSEO_LOGIN` and `DATAFORSEO_PASSWORD`. A run spends up to $1 without asking, asks above that, and stops at $3; both limits can be changed.

**What's inside**

```
skills/core-update-prep/
  SKILL.md                    the workflow the agent follows
  references/updates/         dated facts per core update (december-2026.md)
  references/*.md             long-question research, clustering rules, content playbook, measurement, personalization
  references/sites/           example site profiles to copy
  scripts/                    gsc_pull, classify_gsc, expand, cluster, coverage, compare (Python, no dependencies)
  templates/                  run README and plan report
```

## FAQ

**Is this an official Google tool?**
No. It's an independent open-source skill by [TraqSEO](https://traqseo.com). Facts about the update link to Google's own pages, and each claim is labelled as coming from Google or as speculation.

**Do I need Claude Code?**
No. Any agent that reads `SKILL.md` files can run it. The Python scripts and the regex table also work on their own.

**Will it work for the next Google core update?**
Yes. The workflow doesn't depend on a particular update. Each update gets its own dated facts file, and a run checks Google's dashboard first.

**Does it cost anything?**
The skill is free (MIT). Search Console is free. DataForSEO is optional and pay-per-use; a typical topic costs a few cents.

## Sources

- Google Search Status Dashboard: [December 2026 core update](https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X), [ranking update history](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history)
- Google Search Central: [core updates](https://developers.google.com/search/docs/appearance/core-updates), [staying informed about ranking updates](https://developers.google.com/search/docs/ranking/stay-informed), [optimizing for generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide), [creating helpful content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
- [Search Engine Roundtable](https://www.seroundtable.com/google-december-2026-core-update-42615.html) and [Search Engine Journal](https://www.searchenginejournal.com/google-december-2026-core-update/598760/) on the preannouncement
- [Google: AI Mode usage insights](https://blog.google/products-and-platforms/products/search/ai-mode-us-insights/); [SISTRIX on the November 2026 core update](https://sistrix.de/news/google-november-core-update-2026)

## Credits and license

Built and maintained by [TraqSEO](https://traqseo.com), a worldwide SEO, AI search and GEO service. The sub-question coverage method is adapted from [RomeoSEO's query-fan-out-coverage](https://romeoseo.com/skills/query-fan-out-coverage) (MIT); see `skills/core-update-prep/references/credits.md`.

MIT licensed. See [LICENSE](LICENSE). Found an error or a newer Google statement? Open an issue.

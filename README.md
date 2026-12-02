# TraqSEO skills

Agent skills for SEO and AI search work, from [TraqSEO](https://traqseo.com). They work with Claude Code and other agents that read `SKILL.md` files.

## core-update-prep

Prepares a site for a Google core update, then measures what it did. It starts with the **December 2026 core update**, which Google preannounced on 24 November 2026. Google said the update targets "longer and more complex questions" and personalized results.

**What it does**

| Step | What happens | Cost |
|---|---|---|
| Check | Reads Google's Search Status Dashboard and updates the dated facts file | Free |
| Baseline | Saves Search Console and rank-tracker snapshots before the rollout starts | Free |
| Research | Pulls 5+, 7+ and 10+ word and question-style queries from Search Console and classifies them | Free |
| Expand | Adds People Also Ask, autocomplete, AI Overview and Labs questions from DataForSEO, behind a spend gate | Usually cents per cluster |
| Plan | Groups questions into one page per need, maps them to your existing posts, and decides: add a section, upgrade, new page, leave it, or off-site | Free |
| Write | Builds a writer brief per approved item: answer first, one sub-question per section, first-hand material, no keyword-variant lists | Free |
| Measure | Compares the week after the rollout with the week before, including how many long questions you rank for | Free |

The skill never publishes anything by itself. It stops at the plan and waits for a person to choose what gets written.

**Install**

```sh
npx skills add traqseo/seo-skills@core-update-prep
```

Or copy `skills/core-update-prep/` into `~/.claude/skills/`.

**Requirements**
- Python 3.9+ (the scripts use the standard library only).
- Search Console: an OAuth access token in `GSC_ACCESS_TOKEN` (`gcloud auth application-default print-access-token` with the `webmasters.readonly` scope), or CSV exports from the Search Console UI.
- Optional: a DataForSEO account (`DATAFORSEO_LOGIN`, `DATAFORSEO_PASSWORD`). A run spends up to $1 without asking, asks above that, and stops at $3 (`D4S_AUTO_LIMIT`, `D4S_HARD_LIMIT`).

**Keeping it current**

`references/updates/december-2026.md` says what Google said and when, separated from journalists' reports and speculation. It also carries a "last checked" date. Each run re-checks the dashboard first. When Google announces the next core update, it gets its own file in the same format.

## Credits

The sub-question coverage method is adapted from [RomeoSEO's query-fan-out-coverage](https://romeoseo.com/skills/query-fan-out-coverage) (MIT). Details are in `skills/core-update-prep/references/credits.md`.

## License

MIT. See [LICENSE](LICENSE).

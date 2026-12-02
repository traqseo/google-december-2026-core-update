# Finding the long, complex questions

## Why long questions behave differently
- **Query fan-out:** AI Overviews and AI Mode "may use a 'query fan-out' technique — issuing multiple related searches across subtopics and data sources". AI Mode is for "further exploration, reasoning, or complex comparisons". https://developers.google.com/search/docs/appearance/ai-features
- **Google's figures** (19 May 2026), https://blog.google/products-and-platforms/products/search/ai-mode-us-insights/
  - The average AI Mode query is 3x as long as a classic one.
  - Planning queries are growing 80% faster than AI Mode overall, brainstorming 30%, "which" questions 40%.
  - Follow-up questions grew 40% a month.
- **Semrush:** 7.22 words against 4.0 (different sample).
- **How people ask:** they open with what, how, I, is, can; ask "which" decision questions; and add personal context ("I have…", "for my…", "without…").
- **Which pages win:** only about 38% of AI Overview citations come from the head query's top 10 (Ahrefs, Mar 2026). Pages win by answering the sub-questions, not by ranking first for the short form.
- **Passage ranking** is confirmed. MUM is not used for general ranking.

## Evidence labels (use on every question in a run)
Adapted from RomeoSEO query-fan-out-coverage (MIT), see `credits.md`.
- `seen`: shown by an engine (a People Also Ask box, a displayed AI search step, autocomplete).
- `tool`: from a data source (Search Console, Bing grounding queries, DataForSEO Labs).
- `inferred`: a person's or model's guess at a sub-question.

Google and OpenAI confirm fan-out happens but never publish the searches. **Never write "this query fans out into N searches".** Count how often a sub-question recurs across sources instead.

## Source 1: Search Console (free, best)
AI Mode and AI Overview impressions sit inside the normal Web report and can't be split out. The Generative AI report (June 2026) shows pages but **no queries**. Short AI Mode follow-ups ("yes, pricing") appear as separate queries. Query groups only appear for high-volume properties.

**Pull it** with `scripts/gsc_pull.py` (Search Console API, needs `GSC_ACCESS_TOKEN`), any Search Console MCP server you use, or a UI export (Performance › Export › CSV, 1,000-row cap):
- `dimensions: ["query","page"]`, `filters: [{dimension: "query", operator: "includingRegex", expression: <pattern>}]`, `row_limit` up to 25000.
- Several filters in one call are ANDed, so include and exclude in one call: `includingRegex` + `excludingRegex`.
- Save the raw output to the run folder before anything else, because the scripts read files.

The patterns are RE2: `\s \S \b {n,} (?i)` work; lookaheads and backreferences do not.

| Purpose | Operator | Pattern |
|---|---|---|
| 5+ words | includingRegex | `^(\S+\s+){4,}\S+$` |
| 7+ words | includingRegex | `^(\S+\s+){6,}\S+$` |
| 10+ words (AI Mode style) | includingRegex | `^(\S+\s+){9,}\S+$` |
| Starts with a question word | includingRegex | `(?i)^(who|what|why|how|when|where|which|can|could|does|do|did|is|are|should|would|will)\b` |
| Long question (6+ words) | includingRegex | `(?i)^(who|what|why|how|when|where|which|can|does|do|is|are|should)\b(\s+\S+){5,}$` |
| Decision / comparison | includingRegex | `(?i)\b(vs|versus|or|better|best|worth|compare|alternative|alternatives|instead of)\b` |
| Constraints | includingRegex | `(?i)\b(without|but|for (a|my|small|beginners)|under \$?\d+|near me|in \d{4}|if|when)\b` |
| Planning | includingRegex | `(?i)\b(plan|planning|ideas for|where should i|where to|step by step|checklist|template)\b` |
| First-person context | includingRegex | `(?i)\b(i|i'm|im|my|me|we|our)\b` |
| AI Mode follow-up fragments | includingRegex | `(?i)^(yes|yeah|ok|okay|go on|tell me more|what about|how about)\b` |
| Drop tracker bots | excludingRegex | `^\d+:` |
| Drop brand | excludingRegex | from the site profile |

The site profiles add site-specific patterns.

**Method:**
1. Pull 3 months of 5+ word queries by query and page.
2. Run `scripts/classify_gsc.py`.
3. For each strong theme, filter by page plus the long regex to see every long question that one URL already earns.

**Limits:** the UI caps exports at 1,000 rows, and Search Console withholds rare queries for privacy, so it always **undercounts** the long tail. Say so in reports.

## Source 2: Bing Webmaster Tools AI Performance (free)
- Grounding queries are the phrases Bing's AI used to find and cite each page (preview Feb 2026).
- Since June 2026 they come with intent labels, a beta Topics Portfolio and citation share. https://blogs.bing.com/search/June-2026/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare
- No API is set up. Ask the user for a CSV export and save it to the run folder as `bing-grounding.csv`.
- These are the AI's search phrases, not what users typed. They show sub-questions we already win; read them as a pattern.

## Source 3: people's own words (free)
- Use a writer or research model with web search for Reddit, forums, YouTube comments and product Q&A. Save the results as a CSV with a `question` column.
- Have it mark each row as **opened page** or **search excerpt**, then spot-check rows on the live page.
- A recent-discussion search (last 30 days) adds the newest wording.
- The richest sources are the client's own: customer emails, chat logs, site search terms, sales calls. Ask for them.

## Source 4: DataForSEO (paid, gated)
Go through `scripts/d4s.py` / `scripts/expand.py` only. Spending rules are in SKILL.md (≤ $1 runs without asking, ask above that, hard stop at $3). Prices below are published prices as of Dec 2026.

| Use | Endpoint | Cost |
|---|---|---|
| Autocomplete (question prefixes, `cursor_pointer` for mid-phrase) | `serp/google/autocomplete/live/advanced` | Live ~$0.002/task (observed Nov 2026) |
| People Also Ask + AI Overview + related | `serp/google/organic/live/advanced`, `people_also_ask_click_depth` 1–4, `load_async_ai_overview: true` | Base SERP + $0.00015/PAA click + $0.002 AIO (observed ~$0.002 per page, Nov 2026) |
| AI Mode answer | `serp/google/ai_mode/live/advanced` | Live $0.004, Priority $0.0024, Standard $0.0012 |
| Keyword expansion | Labs `keyword_suggestions`, `related_keywords`, `keyword_ideas` | $0.012/task + $0.00012/item |
| Intent | Labs `search_intent` | $0.012/task + $0.00012/keyword |
| Local volumes (state or city location codes) | `keywords_data/google_ads/search_volume/live` | about $0.27 for 3,000 phrases (observed Nov 2026) |
| AI demand | AI keyword search volume | $0.0001/keyword |
| Real AI prompts | LLM Mentions | $0.10/request + $0.001/row, **$50 minimum top-up: skip** |

- Labs filters: `["keyword","regex","^(how|what|when|where|why|can|do|does|is|are|will|should|which|who) "]` keeps questions only.
- Google Ads gives close variants the same number, so never add variants together.
- Research for one cluster is usually **well under $1** plus base SERP fees.
- Check your earlier research folders before paying; saved keyword lists are often enough.

## Source 5: manual (free)
In a private window set to the right country:
- Expand People Also Ask (each click loads more), and note "People also search for" and "Things to know".
- Run the 10–20 longest real questions in AI Mode and note which sub-questions the answer covers and whom it cites.

## Prioritising (volume is usually "0")
Over 95% of conversational long-tail keywords show no volume in tools (Ahrefs citing Seer). Score each **cluster**, not each phrase:
1. Summed Search Console impressions.
2. Position mostly 5–30 (worth working on).
3. Business intent: can the page lead to a product or service?
4. The number of distinct questions in the cluster.
5. Whether People Also Ask, an AI Overview or forum threads rank (signs the question is answered on the results page itself).
6. Growth over the last 3 months.

High impressions with low CTR usually means an AI Overview answers the question on the results page.

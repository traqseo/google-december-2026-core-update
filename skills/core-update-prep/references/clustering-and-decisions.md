# Clustering questions and deciding what to build

The principle: **one strong page per underlying need.** An engine that asks ten follow-up questions needs ten good answers it can find, not ten new pages (RomeoSEO, MIT, see `credits.md`). Google's May 2026 AI guide says sites need not "capture every variation of how someone might seek content like yours". Creating pages for fan-out queries "primarily to manipulate rankings or generative AI responses" can breach the scaled content abuse policy, which covers AI Overviews and AI Mode. https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

## 1. Group into clusters (`scripts/cluster.py`)
- **First pass (offline):** the site profile's topic regexes, in order, first match wins. Anything unmatched goes to `other`; read `other` by eye and add topics to the profile when a real theme shows up.
- **Inside a topic:** variants of one question (word order, "do/does", plural, a missing location word) are **one sub-question**. Keep the variant with the most impressions as the heading wording.
- **Confirm page boundaries** with saved SERPs when they exist (from `expand.py` or earlier research). Two sub-questions belong on the same page when their top 10 share 4 or more URLs. With 2–3 shared, decide by reader job. With 0–1 shared, it may be a different page. This 4-of-10 rule is a common tool default, not a Google standard.

## 2. Map coverage (`scripts/coverage.py`)
For each sub-question:
| Status | Meaning |
|---|---|
| answered | A section on the right page answers it in a passage that stands alone. Record URL + heading |
| partial | It is mentioned, but there's no direct answer or the key fact is missing (number, rule, price, limit) |
| buried | The answer sits only in a tab, image, PDF, widget, or under an unrelated heading |
| wrong page | Answered on a page with a different intent |
| duplicated | Two or more of our URLs answer it. Check for cannibalization before editing |
| missing | Nothing answers it |
| feed/profile | Price, stock, hours or location questions for a shop or local business: check Merchant Center and the Business Profile first |

`coverage.py` gives a first guess from heading and body word overlap. **A person confirms every "answered" and "partial"** by reading the section.

## 3. Check how the mapped page ranks
Use Search Console query+page data. For each sub-question, record whether the mapped URL is top 10, 11–30 or not found; whether another of our URLs ranks instead; which page types own the top 10 (vendor, listicle, forum, video, official); and whether an AI Overview shows and whom it cites.
- **Third-party-shaped** ("[brand] reviews", "best X", "is X legit"): engines answer these from other sites. Send them to off-site work (reviews, listings, PR), not a page.
- **Retrieved but not cited** (our page is in the AI's search results but not its sources): this is a passage problem. Rewrite the section; it is not a coverage gap.
- **Authority problem:** if the pages above us have far stronger links, rewriting alone may not help (Ahrefs). Say so.
- **Answered, ranking 5–10, almost no clicks** (common for how-to and rules questions): coverage isn't the problem. Check the results page for an AI Overview or featured snippet that takes the answer. The fix is a stronger passage: lead with the direct answer, add the non-commodity part the summary can't give (a table, your own steps, photos or numbers), and improve the title and meta so the click offers more than the summary. Don't add a page.
- **`coverage.py` reads only blog content.** Tool pages, product pages and collections need `--pages` (save their text yourself), or check them by eye.

## 4. Decide, per cluster
Default to **adding a section** to the page that already ranks.

| Decision | When |
|---|---|
| **Add a section / refresh** | The page still matches intent and gets impressions for sub-questions it doesn't answer, or the question shares 4+ top-10 URLs with it. Refreshes should be substantial (data: under 10% word change gave +2%, over 100% gave +44%; Raptive Jun 2026) |
| **Merge** (301 the weaker into the stronger) | Two or more of our URLs get impressions for the same queries, or several thin posts each cover one sub-question of the same need |
| **New page** | Only if **all** hold: 0–1 shared top-10 URLs with every existing page; it needs a different format or intent (comparison, calculator, rules reference, setup guide); there is demand (impressions, PAA, forum threads); and we can add something specific the current results lack |
| **Leave it** | A commodity definition we can't improve on (answer it in one sentence on the hub, link a good source), not our business, or already well answered |
| **Off-site** | Third-party-shaped questions |
| **Prune** (noindex or remove) | Last resort only: no traffic, links or business value, and no merge target |

**Priority labels:**
- `Fix now`: wrong or missing answers on money pages (price, availability, "does it do X", legal rules people act on).
- `Fix next`: comparisons, constraints, reader-type questions.
- `Worth doing`: supporting how-to and definitions.
- `Leave`.

## Guards (stop and flag)
- No page per synonym, phrasing, city or segment unless each has its own facts, offer or proof. No near-identical templates with nouns swapped. That is the doorway and scaled-content risk.
- Every new page must pass: "would we publish this if AI engines didn't exist?"
- At most 3 new pages per cluster per cycle.
- If the build list grows past what the business can write and keep current, stop and cut it.
- If a sub-question needs claims the business can't support (prices, outcomes, legal advice), ask before planning content around it.
- If the main page isn't indexed or ranks nowhere for its main query, fix that first (a technical SEO audit).

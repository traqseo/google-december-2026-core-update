# Writer brief for long-question content

The writer can be a person or a model with file access, such as Claude, Codex or another agent. The agent running this skill plans, reviews, verifies and publishes after approval. Work one item at a time. After each item, check the outputs listed in its TASK.md.

## The long-question brief (paste into every TASK.md, after the site's own writer rules)

```text
LONG-QUESTION BRIEF
Inputs: the page (file or body HTML), the Search Console long-query rows for its URL
(5+ words, last 3 months, in the cluster CSV), People Also Ask and AI Mode notes for the
main question, community questions for this cluster.

1. Group the queries by underlying need. Phrasing variants of one need are ONE sub-question.
   For each, note the constraints people add: who it's for, budget, location, "without",
   "vs", year, situation ("I have...", "my...").
2. Open with a direct answer to the whole multi-part question in 2-4 sentences.
3. For every sub-question the page does not answer, add an H2/H3 phrased the way people ask
   it. Answer it in the first 1-2 sentences; keep the core answer 75-150 words of normal
   prose; then give detail. One sub-question per section. No one-line "chunks".
4. Options being compared -> a table. A process -> numbered steps. Use real numbers
   (timeframes, thresholds, limits, prices where the site allows them) with a source URL each.
5. Add at least one thing an AI summary could not produce: the site's own data, a named
   customer result, a photo of the real product, a price it charges, a reasoned judgement.
   Mark each with [VERIFY]. Never invent experience, customers, tests, quotes or numbers.
6. Add "If you are X, do Y" guidance for the main reader types.
7. Do not add keyword-variant question lists, do not pad to a word count, do not create a
   separate page for a phrasing variant or a city.
8. FAQ: keep 3-5 genuine leftover questions from the query rows or PAA, each answered in
   full. FAQ rich results ended 7 May 2026; the FAQ is for readers only.
9. Update facts, years, prices and links. Every factual claim needs a source you opened in
   this session; quote short and exact.
10. Write CHANGES.md: every changed or added claim with its source URL, the sub-questions now
    answered (and the query rows behind each), what you removed and why, and every [VERIFY].
11. Suggest 3-5 internal links, using the natural question as the anchor text, to pages
    that exist (list given below).
```

## TASK.md template

```markdown
# <Upgrade | New page | Pre-publish pass>: <working title>

First read and follow:
1. <the site's writer rules, from the site profile>
2. The LONG-QUESTION BRIEF below.

Item folder: <ITEM_FOLDER>/ (write all outputs here; edit nothing outside it)

**Page:** <URL or file path> (<live | scheduled for YYYY-MM-DD | new>)
**Cluster:** <name>. Sub-questions to answer (status from the coverage map):
- <sub-question>: <missing|partial|buried>; evidence: <tool|seen|inferred>, <impressions>, pos <x>
- ...
**Query rows:** <RUN>/clusters/<cluster>.csv
**Community / PAA questions:** <paths or "none">
**Must keep:** <sections, claims or product names the owner wants kept>
**Sources allowed for facts:** <from the site profile>
**Existing pages to link to:** <list of URLs>
**Do not:** <e.g. no prices; no new page; don't touch the dates>

Outputs:
- <the edited body file: a Markdown post copy, or body HTML>
- CHANGES.md (see brief step 10)

<LONG-QUESTION BRIEF pasted here>
```

## Three modes
| Mode | When | The writer produces |
|---|---|---|
| **Pre-publish pass** | A scheduled post that isn't live yet | An edited copy of the post. No modified date, since it has never been live |
| **Upgrade** | A live page with unanswered sub-questions | A full new body and CHANGES.md. Back up the live version before anything is applied |
| **New page** | A cluster that passed the new-page gate | A full draft and notes. Agree the topic and URL with the user first |

# Content playbook for long, complex questions

Labels: **[G]** Google's own guidance, **[S]** a study with a dataset (correlation, not proof), **[O]** practitioner opinion.
## What Google says
- **[G] The AI search guide** (15 May 2026), https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
  - AEO/GEO "is still SEO".
  - The core advice is **non-commodity**, first-hand content: don't "just recycle what others on the internet have already said, or could easily be produced by a generative AI model".
  - Headings and sections are written for people.
- **[G] Myths the same guide lists:** llms.txt or special markup, chunking content into tiny pieces, an ideal page length, rewriting for AI, chasing inauthentic mentions, over-focusing on structured data, capturing every variation of a query.
- **[G] Helpful content warning signs:** changing dates without substantial change; writing to a word count; summarising others without adding value. https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- **[G] Core updates:** no drastic action for small drops; deleting is a last resort; recovery can take months.
- **[G] FAQ rich results** stopped showing on 7 May 2026, and the documentation was removed on 15 Jun 2026. HowTo results have been gone since Sep 2023. Structured data is not needed for AI features but still helps other rich results. An FAQ list on a page is now **for readers only**.
- **[G] Spam policies** (scaled content abuse, site reputation abuse) explicitly cover AI Overviews and AI Mode since 15 May 2026.
- **Quality rater guidelines:** the last confirmed update is Sep 2025 (minor). Blog claims of 2026 changes, such as a "12-month stale content rule", are **unconfirmed**.

## What the studies associate with being cited
- **[S] Pillarbase** (15.7M AI Mode citations): the median cited passage is **117 words**; **80% put the answer in the first sentence**; pages with 21+ cited passages had a median rank of 1.
- **[S] TJ Digital** (193K AI answers, Oct 2026): a date within 12 months +88% odds; a year in the title >2x; a table +69%; first-hand experience +45%; prices stated +28%. Author bylines −28% (unexplained), so keep bios for readers and don't treat them as a lever.
- **[S] Surfer** (secondhand): pages that also rank for at least one fan-out sub-query were 161% more likely to be cited.
- **[S] SISTRIX, November 2026 update (Germany):** content that can be summarised in a few sentences lost; pages with their own data or function won.
- **[S] Raptive refreshes** (103K, Jun 2026): refreshed +28% against +9% for matched controls. By word change: ≤10% +2%, 11–100% +11%, >100% +44%. New images +14%, title changes +11%.

## How to write a page for a long question
**Do**
1. **Open with a verdict:** 2–4 sentences that answer the whole multi-part question.
2. **One sub-question per H2/H3**, phrased the way people ask it (from Search Console, People Also Ask and forums). Answer in the first 1–2 sentences, keep the core answer **75–150 words of normal prose**, then give detail.
3. **Format by job:** a table when options are compared, numbered steps for a process, real numbers (prices, times, limits, thresholds) with a source for each.
4. **"If you are X, do Y"** sections for the main reader types and situations: budget, skill level, location, "without…".
5. **At least one non-commodity element** an AI summary couldn't produce: our own data, a client result we may name, a photo of the real product or process, a price we charge or paid, a reasoned judgement with the reason. Never invent experience, tests, clients or numbers.
6. **Fresh facts:** current year, prices and rules, each with its source. For legal or safety rules, link the official source and say which season or year the rule applies to.
7. **Internal links** with natural question-style anchors between the pages in a cluster.

**Don't**
- Break prose into dozens of one-line chunks, or stack question headings over one-sentence answers.
- Add lists of keyword-variant questions (including in `faq:`).
- Pad to a word count. Coverage is not length: a clear 40–150 word answer covers a sub-question.
- Make a separate page for a phrasing variant or a city.
- Change dates when the words haven't substantially changed.

## Refresh, merge, prune or new
The decision table is in `clustering-and-decisions.md` §4. Summary: refresh when intent matches and unanswered sub-questions show impressions; merge when our own URLs compete; make a new page only past the gate; prune last.

## 13-step refresh checklist
1. Pull 3–16 months of Search Console data for the URL: queries with impressions at low CTR or position 8–30, especially long questions. Group them into sub-questions.
2. Check cannibalization. If other URLs of ours get the same queries, decide merge or canonical **before** editing.
3. Re-check intent: the current results page, AI Overview and AI Mode answer for the main question. Note which sources are cited and which sub-questions the AI covers.
4. Rewrite the opening into a direct answer or verdict for the whole question.
5. Add or upgrade one H2/H3 per uncovered sub-question: answer first, 75–150 word core answer, then detail.
6. Add at least one non-commodity element.
7. Add a comparison table or numbered steps where options or a process are involved.
8. Update facts, prices, years, screenshots and links. Fact-check every claim, including title, meta description, alt text and `faq:`.
9. Refresh images and the title if they're dated.
10. Remove outdated, redundant or padded sections.
11. Set the visible updated date (`updated:`) only if the change is substantive, and add a one-line "What changed" note.
12. Update internal links to and from related posts; 301 any merged URLs.
13. Request indexing, log the change date in the run README, and compare 60 days before and after.

## Live posts vs unpublished posts
- **Unpublished or scheduled posts** have no ranking history, so upgrade them freely before they go live. This is the cheapest work.
- **Live posts that perform:** don't touch them without evidence. Upgrade only when Search Console shows long questions the page earns impressions for but doesn't answer, and then make the change substantial.
- **During a rollout:** keep publishing on schedule. Don't make big reactive edits to pages that are moving.

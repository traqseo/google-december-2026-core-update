# Personalization in Google Search (as of Dec 2026)

## What "personalization turned on" means
- **Search Services Personalization**, a 2026 setting split from Web & App Activity, alongside Search Services History. It covers Search, Maps, Shopping, Flights, Hotels, Translate and News, including AI Mode responses and location relevance. It copied each user's earlier choice, so most signed-in users probably have it on. That is inference; Google gives no figures. https://support.google.com/websearch/answer/17025248
- **Signed-out users:** a separate "Search customization" toggle. https://support.google.com/websearch/answer/12412910
- **Results footer:** shows "Results are personalized" or "not personalized", with a **"Try without"** link to the unpersonalized results. Use it in manual checks.
- **Personal Intelligence** (Gmail and Photos in AI Mode) is opt-in:
  - US paid users from 22 Jan 2026, all US users from March 2026.
  - Paid users worldwide from April 2026, except the EEA, Switzerland and the UK.
  - The December announcement does not mention it, so don't assume it is the target.

## How much it changes rankings
- Google's help pages say personalization is used only when "likely to be more helpful". It "sometimes... changes the order of the search results" and can move whole blocks, such as videos above web pages for someone who watches videos. Many results look the same with it off. https://support.google.com/websearch/answer/12410098
- Even with personalization off, location, language and device still apply.
- The 2018 line that there is "very little search personalization" has not been repeated. Treat it as out of date.

## Evidence
- **iPullRank controlled test** (21 May 2026), 1,922 AI Mode answers on an account with Personal Intelligence on: https://ipullrank.com/google-personal
  - Brands seeded into Gmail went from 23.9% to 66.8% of answers.
  - Gmail mattered more than Photos.
  - Made-up brands were mentioned but never cited. Citations still came from websites.
  - Consumer products moved the most; "SEO agencies" barely moved (+0.7 points).
  - Google Shopping supplied 14.4% of AI Mode citations in product categories.
  - Limits: small sample, two weeks, not repeated.
- **Google:** Personal Intelligence is "particularly helpful for shopping, because AI Mode considers the types of items you buy and where you shop". https://blog.google/products-and-platforms/products/search/personal-intelligence-ai-mode-search/

## The one lever Google gives site owners: Favorites (formerly Preferred Sources)
- Users who add a site see it more often, with a badge, in Top Stories and as supporting links in AI Overviews and AI Mode.
- Only whole domains or subdomains qualify, not subfolders. Any site publishing fresh content is eligible.
- Two ways to ask for it: an "Add to favorites" button, or the deeplink `https://www.google.com/preferences/favorites?q=<domain>` in emails, newsletters and social posts. https://developers.google.com/search/docs/appearance/favorites
- Google says people are about **2x as likely to click a source they picked**. It does **not** claim a ranking effect.

## What to do by site type
| Site type | Do | Expect |
|---|---|---|
| B2B, SaaS or agency blog, worldwide | Favorites deeplink in customer emails and the blog footer; a steady publishing schedule; a newsletter; the same brand name and entity everywhere | A small Personal Intelligence effect: agency searches barely moved, and Europe doesn't have the feature |
| US local or shopping business | A clean Merchant Center feed; order and shipping emails that clearly name the store and products (Gmail signal); a well-kept Business Profile; reviews; repeat visits through email | A larger effect: shopping and location are where personalization works hardest |

## Measuring under personalization
- **Rank trackers** (any tracker, DataForSEO) record an unpersonalized result for a fixed location. Keep them as the baseline, on mobile **and** desktop at the right location (state or city for a local business).
- **Search Console** clicks and impressions are what real users saw, so use them as the real measure. Average position is weighted by impressions, and an AI Overview counts as position 1.
- **Manual checks:** signed out, or with "Try without".
- **Watch the gap** between tracker and Search Console positions on branded and repeat-visit queries. That gap is where personalization shows.
- **Clicks are a weaker signal now:** SE Ranking reports median position-1 CTR fell from 15.9% to 9.0% across 33,553 sites. https://anicca.co.uk/blog/weekly-update-search-marketing-01-12-2026/

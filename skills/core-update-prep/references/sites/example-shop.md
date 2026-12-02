# Site profile: Example outdoor shop (shop.example.com)

Copy this file to `references/sites/<your-site>.md` and replace every value. This example is a local retailer in one US state with a Shopify-style article blog.

| Field | Value |
|---|---|
| Search Console property | `sc-domain:shop.example.com` |
| Business | A dealer (not the maker) of outdoor gear, one store, local pickup and in-state delivery |
| Research location | The state's DataForSEO location code (Labs works at country level: US 2840) |
| Content | Article drafts in `content/<date>-<handle>/shopify-body.html` with `PUBLISH-NOTES.md` (holding a `\| Handle \|` row); URL `https://shop.example.com/blogs/news/<handle>` |
| Run folder | `research/<date>-core-update-<update>/` |
| Approver | The owner approves business claims and anything going live |
| Publishing | Back up the live article body, then update it through the shop's admin or API after approval |

## Hard rules for this site
- Product facts only from the shop's product pages or the maker's site. No prices in articles unless the owner says so.
- Legal and safety rules only from the official regulator's site, quoted, with the season or year they apply to.
- Keep the owner's own taglines and naming, and work search terms in around them.
- No new city pages. Local buying questions go to existing location or delivery pages and the Google Business Profile.
- For personalization: order and shipping emails that name the store, a clean Merchant Center feed and reviews matter more for a shop than for a blog.

## Search Console patterns specific to this site
| Purpose | Operator | Pattern |
|---|---|---|
| Brand | excludingRegex | `(?i)acme\s?outdoors` |
| State rule questions | includingRegex | `(?i)^(can|how|when|what|is|do|does|are)\b.*\b(texas|tx)\b` |

## Topic regexes for cluster.py (first match wins)
```json
[
  ["rules", "legal|illegal|law|rule|regulation|allowed|limit|license|permit|can you"],
  ["season-dates", "season|opening|when does|when is|end of"],
  ["buying", "(for sale|near me|price|cost|best|review).*|.*(for sale|near me|price|cost)"],
  ["setup-use", "how to|set ?up|install|anchor|mount|height|size"],
  ["weather-conditions", "rain|wind|cold|heat|weather|temperature"]
]
```

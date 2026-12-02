# Site profile: Example SaaS blog (example.com)

Copy this file to `references/sites/<your-site>.md` and replace every value.

| Field | Value |
|---|---|
| Search Console property | `sc-domain:example.com` |
| Audience | Worldwide, English; country splits to watch: `usa`, `gbr`, `can` |
| Content | Markdown posts with front matter in `content/posts/{slug}.md`; URL `https://example.com/blog/{slug}` |
| Run folder | `research/<date>-core-update-<update>/` |
| Rank tracker | <tool>, both devices, brand terms included |
| Publishing | Posts go live with the deploy that contains them. Deploy only after the user says yes |
| Approver | <name or role> |

## Writer rules (put these in every TASK.md)
- Title ≤ 60 characters; meta description 70–160 characters.
- A modified date only for substantive changes to live posts.
- Every post links to at least two related posts, and at least two posts link to it.
- An FAQ of 3–5 real leftover questions, answered in full, for readers.
- Voice: <plain, direct, …>. Words to avoid: <list>.

## Search Console patterns specific to this site
| Purpose | Operator | Pattern |
|---|---|---|
| Brand | excludingRegex | `(?i)example\s?app` |
| Product how-to questions | includingRegex | `(?i)^(how|can|does|is)\b.*\b(export|import|integrat|api|pricing)\b` |

## Topic regexes for cluster.py (first match wins)
```json
[
  ["pricing", "cost|price|pricing|how much|cheap|free|plan|per month"],
  ["comparison", "\\bvs\\b|versus|alternative|compare|better than"],
  ["setup-how-to", "how to|set ?up|install|connect|integrat|import|export"],
  ["troubleshooting", "not working|error|fix|why (is|does|won't)"],
  ["concepts", "what is|what are|meaning|definition|explained"]
]
```

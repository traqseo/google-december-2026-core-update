# <Site>: <update> core update run, <YYYY-MM-DD>

**Update state at start:** <announced / rolling out since … / complete on …> (dashboard checked <date time>)
**Steps run:** check · baseline · research · plan · write · review · measure
**DataForSEO spend:** $<x> (balance $<before> → $<after>); details in `spend.jsonl`

## Files
| File | What | Source / settings |
|---|---|---|
| baseline/gsc-3m-long5.json | 5+ word queries, query+page | Search Console, <dates>, bots and brand excluded |
| long_queries.csv, summary.md | Classified long queries | classify_gsc.py |
| questions.csv | Expanded questions | expand.py: <what>, location <code> |
| clusters.md / clusters.json / clusters/ | Topics and sub-questions | cluster.py, drop <words> |
| coverage.md / coverage.csv | First-guess coverage map | coverage.py against <content source> |
| cluster-report.md | Decisions and build list | by hand, from templates/cluster-report.md |
| items/<slug>/ | Writer tasks and outputs | writer-brief.md |

## Decisions
- <date>: <decision> (why; who approved)

## Changes shipped (annotations for measurement)
| Date | URL | Change | Approved by |
|---|---|---|---|

## Caveats
- Search Console withholds rare queries; named rows undercount the long tail.
- <seasonality, data gaps, unverified items>

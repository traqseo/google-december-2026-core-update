#!/usr/bin/env python3
"""Compare two saved Search Console snapshots (query + page), e.g. the week before a core update starts
and the first full week after it completes. Offline.

  compare.py BEFORE.json AFTER.json [--clusters RUN/clusters.json] [--brand REGEX] [--out RUN/after/compare.md]

Reports totals for all queries and for 5+, 7+ and 10+ word queries (the long-question signal), then the
pages and clusters that gained or lost the most impressions. Bot queries (^\\d+:) are always dropped.
"""
import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BOT_RE, load_rows, words  # noqa: E402


def agg(rows):
    i = sum(r['impressions'] for r in rows)
    c = sum(r['clicks'] for r in rows)
    p = sum(r['position'] * r['impressions'] for r in rows) / i if i else 0
    return {'queries': len({r['query'] for r in rows}), 'impressions': int(i), 'clicks': int(c), 'position': round(p, 1)}


def pct(a, b):
    return f'{(b - a) / a:+.0%}' if a else ('new' if b else '0')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('before')
    ap.add_argument('after')
    ap.add_argument('--clusters')
    ap.add_argument('--brand')
    ap.add_argument('--out')
    args = ap.parse_args()

    brand = re.compile(args.brand) if args.brand else None

    def clean(path):
        return [r for r in load_rows(path) if not BOT_RE.search(r['query']) and not (brand and brand.search(r['query']))]

    before, after = clean(args.before), clean(args.after)
    md = ['# Before / after', '', f'Before: {os.path.basename(args.before)}  ', f'After: {os.path.basename(args.after)}', '',
          'Compare equal-length windows (Google: the full week after completion vs the week before the start). '
          'Seasonal weeks (Black Friday, holidays, hunting season) skew this; say so.', '',
          '| Segment | Queries | Impr. before | Impr. after | Change | Clicks before | Clicks after | Pos before | Pos after |',
          '|---|---|---|---|---|---|---|---|---|']
    for name, cond in (('All', lambda r: True), ('5+ words', lambda r: words(r['query']) >= 5),
                       ('7+ words', lambda r: words(r['query']) >= 7), ('10+ words', lambda r: words(r['query']) >= 10)):
        a, b = agg([r for r in before if cond(r)]), agg([r for r in after if cond(r)])
        md.append(f'| {name} | {a["queries"]} → {b["queries"]} | {a["impressions"]} | {b["impressions"]} | '
                  f'{pct(a["impressions"], b["impressions"])} | {a["clicks"]} | {b["clicks"]} | {a["position"]} | {b["position"]} |')

    def by_page(rows):
        d = collections.defaultdict(list)
        for r in rows:
            d[r['page'] or '(property)'].append(r)
        return {k: agg(v) for k, v in d.items()}

    pb, pa = by_page(before), by_page(after)
    deltas = sorted(((pa.get(p, {}).get('impressions', 0) - pb.get(p, {}).get('impressions', 0), p) for p in set(pb) | set(pa)))
    md += ['', '## Pages: biggest losses and gains (impressions)', '', '| Page | Before | After | Change | Pos before | Pos after |',
           '|---|---|---|---|---|---|']
    for d, p in deltas[:10] + deltas[-10:][::-1]:
        b0, a0 = pb.get(p, {}), pa.get(p, {})
        md.append(f'| {p} | {b0.get("impressions", 0)} | {a0.get("impressions", 0)} | {d:+d} | {b0.get("position", "")} | {a0.get("position", "")} |')

    if args.clusters:
        clusters = json.load(open(args.clusters))
        q2t = {}
        for topic, c in clusters.items():
            for s in c['subquestions']:
                for v in s['variants']:
                    q2t[v] = topic
        md += ['', '## Clusters from the run', '', '| Cluster | Impr. before | Impr. after | Change | Pos before | Pos after |',
               '|---|---|---|---|---|---|']
        for topic in clusters:
            a = agg([r for r in before if q2t.get(' '.join(r['query'].lower().split())) == topic])
            b = agg([r for r in after if q2t.get(' '.join(r['query'].lower().split())) == topic])
            md.append(f'| {topic} | {a["impressions"]} | {b["impressions"]} | {pct(a["impressions"], b["impressions"])} | '
                      f'{a["position"]} | {b["position"]} |')

    text = '\n'.join(md) + '\n'
    if args.out:
        open(args.out, 'w').write(text)
        print('wrote', args.out)
    else:
        print(text)


if __name__ == '__main__':
    main()

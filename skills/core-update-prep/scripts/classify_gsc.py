#!/usr/bin/env python3
"""Classify saved Search Console rows into a long-query table and summary (offline, free).

Input: one or more files from gsc_pull.py (JSON), a Search Console API response (JSON), or a
Search Console UI export (Queries.csv, or a CSV with query/page/clicks/impressions/position columns).
Output (in --out, default: the folder of the first input):
  long_queries.csv   one row per query+page with word count, flags, position band, topic
  summary.md         word-length buckets, flag shares, pages that collect long queries, top themes

  classify_gsc.py RUN/baseline/gsc-3m-long5.json --profile references/sites/example-shop.md \
      --brand '(?i)acme\\s?outdoors' --min-words 5
"""
import argparse
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BOT_RE, FLAGS, load_rows, profile_topics, tokens, topic_of, words  # noqa: E402


def band(pos):
    if pos <= 4:
        return '1-4'
    if pos <= 10:
        return '5-10'
    if pos <= 30:
        return '11-30'
    return '31+'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('inputs', nargs='+')
    ap.add_argument('--profile', help='site profile .md with a Topic regexes JSON block')
    ap.add_argument('--brand', help='regex for brand queries to drop')
    ap.add_argument('--min-words', type=int, default=1, help='keep queries with at least this many words')
    ap.add_argument('--out')
    args = ap.parse_args()

    topics = profile_topics(args.profile) if args.profile else []
    brand = re.compile(args.brand) if args.brand else None
    out_dir = args.out or os.path.dirname(os.path.abspath(args.inputs[0]))
    os.makedirs(out_dir, exist_ok=True)

    seen, rows, dropped = set(), [], collections.Counter()
    for path in args.inputs:
        for r in load_rows(path):
            q = r['query']
            key = (q, r['page'])
            if key in seen:
                continue
            seen.add(key)
            if BOT_RE.search(q):
                dropped['bot'] += 1
                continue
            if brand and brand.search(q):
                dropped['brand'] += 1
                continue
            if q.startswith('-site:') or len(q) > 200:
                dropped['operator/junk'] += 1
                continue
            if words(q) < args.min_words:
                dropped['short'] += 1
                continue
            r['words'] = words(q)
            r['flags'] = [name for name, rx in FLAGS.items() if rx.search(q)]
            r['band'] = band(r['position'])
            r['topic'] = topic_of(q, topics) if topics else ''
            rows.append(r)

    rows.sort(key=lambda r: -r['impressions'])
    with open(os.path.join(out_dir, 'long_queries.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['query', 'page', 'impressions', 'clicks', 'position', 'band', 'words', 'flags', 'topic'])
        for r in rows:
            w.writerow([r['query'], r['page'], int(r['impressions']), int(r['clicks']), round(r['position'], 1),
                        r['band'], r['words'], ' '.join(r['flags']), r['topic']])

    tot_i = sum(r['impressions'] for r in rows) or 1
    md = [f'# Long-query summary', '', f'Inputs: {", ".join(os.path.basename(p) for p in args.inputs)}',
          f'Kept {len(rows)} query+page rows; dropped ' + (', '.join(f'{v} {k}' for k, v in dropped.items()) or 'none') + '.',
          'Search Console withholds rare queries, so these named rows undercount the real long tail.', '',
          '## By length', '', '| Words | Rows | Impressions | Clicks | Share of impressions |', '|---|---|---|---|---|']
    buckets = collections.OrderedDict((k, [0, 0, 0]) for k in ('1-4', '5-6', '7-9', '10+'))
    for r in rows:
        n = r['words']
        k = '1-4' if n <= 4 else '5-6' if n <= 6 else '7-9' if n <= 9 else '10+'
        b = buckets[k]
        b[0] += 1; b[1] += r['impressions']; b[2] += r['clicks']
    for k, (n, i, c) in buckets.items():
        md.append(f'| {k} | {n} | {int(i)} | {int(c)} | {i / tot_i:.0%} |')

    md += ['', '## Query types (a row can have several)', '', '| Type | Rows | Impressions |', '|---|---|---|']
    for name in FLAGS:
        sel = [r for r in rows if name in r['flags']]
        md.append(f'| {name} | {len(sel)} | {int(sum(r["impressions"] for r in sel))} |')

    md += ['', '## Position bands', '', '| Band | Rows | Impressions | Clicks |', '|---|---|---|---|']
    for b in ('1-4', '5-10', '11-30', '31+'):
        sel = [r for r in rows if r['band'] == b]
        md.append(f'| {b} | {len(sel)} | {int(sum(r["impressions"] for r in sel))} | {int(sum(r["clicks"] for r in sel))} |')

    pages = collections.defaultdict(lambda: [0, 0, 0, 0.0])
    for r in rows:
        p = pages[r['page'] or '(property)']
        p[0] += 1; p[1] += r['impressions']; p[2] += r['clicks']; p[3] += r['position'] * r['impressions']
    md += ['', '## Pages collecting these queries', '', '| Page | Queries | Impressions | Clicks | Avg position |', '|---|---|---|---|---|']
    for page, (n, i, c, wp) in sorted(pages.items(), key=lambda kv: -kv[1][1])[:20]:
        md.append(f'| {page} | {n} | {int(i)} | {int(c)} | {wp / i if i else 0:.1f} |')

    if topics:
        tops = collections.defaultdict(lambda: [0, 0, 0, 0.0, set()])
        for r in rows:
            t = tops[r['topic']]
            t[0] += 1; t[1] += r['impressions']; t[2] += r['clicks']; t[3] += r['position'] * r['impressions']; t[4].add(r['page'])
        md += ['', '## Topics (from the site profile)', '', '| Topic | Queries | Impressions | Clicks | Avg position | Pages |',
               '|---|---|---|---|---|---|']
        for name, (n, i, c, wp, pg) in sorted(tops.items(), key=lambda kv: -kv[1][1]):
            md.append(f'| {name} | {n} | {int(i)} | {int(c)} | {wp / i if i else 0:.1f} | {len(pg)} |')

    common_toks = collections.Counter()
    for r in rows:
        if r['words'] >= 5:
            common_toks.update(set(tokens(r['query'])))
    md += ['', '## Most frequent words in 5+ word queries (theme hints for `other`)', '',
           ', '.join(f'{t} ({n})' for t, n in common_toks.most_common(30))]

    opp = [r for r in rows if r['band'] in ('5-10', '11-30') and r['clicks'] <= max(1, r['impressions'] * 0.01)]
    md += ['', '## Shown but not clicked (positions 5-30, CTR at most 1%): top 25', '',
           '| Query | Page | Impr. | Clicks | Pos |', '|---|---|---|---|---|']
    for r in opp[:25]:
        md.append(f'| {r["query"]} | {r["page"].split("/", 3)[-1] if r["page"] else ""} | {int(r["impressions"])} | '
                  f'{int(r["clicks"])} | {r["position"]:.1f} |')

    with open(os.path.join(out_dir, 'summary.md'), 'w') as fh:
        fh.write('\n'.join(md) + '\n')
    print(f'{len(rows)} rows -> {out_dir}/long_queries.csv and summary.md (dropped: {dict(dropped)})')


if __name__ == '__main__':
    main()

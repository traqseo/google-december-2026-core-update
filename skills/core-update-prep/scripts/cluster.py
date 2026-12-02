#!/usr/bin/env python3
"""Group long queries and expanded questions into topics and sub-questions (offline, free).

Reads from the run folder:
  long_queries.csv   from classify_gsc.py (Search Console; evidence "tool")
  questions.csv      from expand.py (autocomplete / PAA "seen", Labs "tool"), if present
  --extra FILE.csv   any CSV with a "question" column (forum questions from a writer or model, Bing grounding
                     queries, client emails); optional "label" column, default "tool"
  serp-top10.json    from expand.py, if present: used for the 4-of-10 page-boundary check
Writes: clusters.json, clusters.md, clusters/<topic>.csv

Variants of one question (word order, do/does, plurals) collapse into one sub-question. --drop removes
words that don't change the need (e.g. a state name on a single-state site) before matching.

  cluster.py --run RUN --profile references/sites/example-shop.md --drop texas tx
"""
import argparse
import collections
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import profile_topics, topic_of, variant_key  # noqa: E402


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline='') as fh:
        return list(csv.DictReader(fh))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--run', required=True)
    ap.add_argument('--profile', required=True)
    ap.add_argument('--extra', nargs='*', default=[])
    ap.add_argument('--drop', nargs='*', default=[], help='tokens to ignore when matching variants')
    args = ap.parse_args()

    topics = profile_topics(args.profile)
    drop = set(args.drop)
    subs = {}  # (topic, key) -> data

    def add(text, source, label, impressions=0.0, clicks=0.0, position=None, page='', volume=None):
        text = ' '.join(str(text).lower().split())
        if not text:
            return
        topic = topic_of(text, topics)
        key = variant_key(text, drop) or text
        s = subs.setdefault((topic, key), {'topic': topic, 'key': key, 'variants': collections.Counter(),
                                           'impressions': 0.0, 'clicks': 0.0, 'wpos': 0.0, 'pages': collections.Counter(),
                                           'sources': collections.Counter(), 'labels': set(), 'volume': 0})
        s['variants'][text] += impressions or 1
        s['impressions'] += impressions
        s['clicks'] += clicks
        if position is not None and impressions:
            s['wpos'] += position * impressions
        if page:
            s['pages'][page] += impressions
        s['sources'][source] += 1
        s['labels'].add(label)
        if volume:
            s['volume'] = max(s['volume'], int(float(volume)))

    for r in read_csv(os.path.join(args.run, 'long_queries.csv')):
        add(r['query'], 'gsc', 'tool', float(r['impressions']), float(r['clicks']), float(r['position']), r['page'])
    for r in read_csv(os.path.join(args.run, 'questions.csv')):
        if r.get('source') == 'ai_overview':
            continue
        add(r['question'], r.get('source', 'expand'), r.get('label', 'tool'), volume=r.get('volume') or None)
    for path in args.extra:
        for r in read_csv(path):
            q = r.get('question') or r.get('query') or r.get('keyword')
            if q:
                add(q, os.path.basename(path), r.get('label') or 'tool',
                    volume=r.get('volume') or r.get('tx') or r.get('us') or None)

    top10 = {}
    tpath = os.path.join(args.run, 'serp-top10.json')
    if os.path.exists(tpath):
        top10 = {' '.join(k.lower().split()): set(v or []) for k, v in json.load(open(tpath)).items()}

    clusters = collections.defaultdict(list)
    for s in subs.values():
        s['label'] = s['variants'].most_common(1)[0][0]
        s['position'] = round(s['wpos'] / s['impressions'], 1) if s['impressions'] else None
        clusters[s['topic']].append(s)

    out, md_rows = {}, []
    os.makedirs(os.path.join(args.run, 'clusters'), exist_ok=True)
    for topic, items in clusters.items():
        items.sort(key=lambda s: (-s['impressions'], -s['volume'], -sum(s['sources'].values())))
        imp = sum(s['impressions'] for s in items)
        clk = sum(s['clicks'] for s in items)
        wpos = sum(s['wpos'] for s in items)
        pages = collections.Counter()
        for s in items:
            pages.update(s['pages'])
        imp_5_30 = sum(s['impressions'] for s in items if s['position'] and 5 <= s['position'] <= 30)
        serp_seen = any(src in ('paa', 'ai_overview', 'autocomplete') for s in items for src in s['sources'])
        # Rough priority score. A human still judges business intent before anything is built.
        score = round(math.log10(1 + imp_5_30) * 10 + min(len(items), 30) + (5 if serp_seen else 0)
                      + math.log10(1 + sum(s['volume'] for s in items)) * 3, 1)
        # page-boundary hints: sub-questions in this topic whose top 10 barely overlaps the topic's lead question
        split_hints = []
        lead = next((s for s in items if s['label'] in top10), None)
        if lead:
            for s in items:
                if s is not lead and s['label'] in top10:
                    shared = len(top10[lead['label']] & top10[s['label']])
                    if shared <= 1:
                        split_hints.append({'question': s['label'], 'shared_with_lead': shared})
        out[topic] = {
            'impressions': int(imp), 'clicks': int(clk), 'position': round(wpos / imp, 1) if imp else None,
            'impressions_pos_5_30': int(imp_5_30), 'subquestions_count': len(items), 'score': score,
            'pages': dict(pages.most_common(10)), 'lead_question': lead['label'] if lead else items[0]['label'],
            'split_hints': split_hints,
            'subquestions': [{'question': s['label'], 'variants': list(s['variants']), 'impressions': int(s['impressions']),
                              'clicks': int(s['clicks']), 'position': s['position'], 'volume': s['volume'],
                              'pages': dict(s['pages'].most_common(3)), 'sources': dict(s['sources']),
                              'evidence': sorted(s['labels'])} for s in items],
        }
        with open(os.path.join(args.run, 'clusters', f'{topic}.csv'), 'w', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['sub_question', 'impressions', 'clicks', 'position', 'volume', 'evidence', 'sources', 'top_page', 'variants'])
            for s in items:
                w.writerow([s['label'], int(s['impressions']), int(s['clicks']), s['position'] or '', s['volume'] or '',
                            ' '.join(sorted(s['labels'])), ' '.join(f'{k}:{v}' for k, v in s['sources'].items()),
                            s['pages'].most_common(1)[0][0] if s['pages'] else '', ' | '.join(list(s['variants'])[:8])])
        md_rows.append((score, topic, out[topic]))

    json.dump(out, open(os.path.join(args.run, 'clusters.json'), 'w'), indent=1)
    md_rows.sort(key=lambda x: -x[0])
    md = ['# Clusters', '', 'Score = log impressions at positions 5-30, number of sub-questions, results-page signals and tool '
          'volume. It ranks the work; it does not judge business intent. Read every cluster before deciding.', '',
          '| Score | Topic | Sub-questions | Impr. | Clicks | Avg pos | Top page | Lead question |', '|---|---|---|---|---|---|---|---|']
    for score, topic, c in md_rows:
        top_page = next(iter(c['pages']), '')
        md.append(f'| {score} | {topic} | {c["subquestions_count"]} | {c["impressions"]} | {c["clicks"]} | '
                  f'{c["position"] or ""} | {top_page.split("/", 3)[-1] if top_page else ""} | {c["lead_question"]} |')
    for score, topic, c in md_rows:
        md += ['', f'## {topic}', '']
        for s in c['subquestions'][:15]:
            md.append(f'- {s["question"]} — {s["impressions"]} impr, pos {s["position"] or "-"}, vol {s["volume"] or "-"}, '
                      f'{"/".join(s["evidence"])} ({len(s["variants"])} variants)')
        if len(c['subquestions']) > 15:
            md.append(f'- … {len(c["subquestions"]) - 15} more in clusters/{topic}.csv')
        if c['split_hints']:
            md.append('- Page-boundary check: ' + '; '.join(f'"{h["question"]}" shares {h["shared_with_lead"]} of 10 results '
                                                            f'with the lead question' for h in c['split_hints']))
    with open(os.path.join(args.run, 'clusters.md'), 'w') as fh:
        fh.write('\n'.join(md) + '\n')
    print(f'{len(subs)} sub-questions in {len(out)} topics -> {args.run}/clusters.md, clusters.json, clusters/*.csv')


if __name__ == '__main__':
    main()

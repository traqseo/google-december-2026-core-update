#!/usr/bin/env python3
"""Paid question expansion through DataForSEO, behind the spend gate in d4s.py.

Three sources, each optional:
  --autocomplete FILE   one prefix per line ("can you bait deer", "how to track ai overviews")
  --serp FILE           one question per line: live Google results with People Also Ask
                        expanded (--paa-depth, default 2) and optionally the AI Overview (--aio)
  --labs FILE           one seed per line: Labs keyword_suggestions filtered to questions

Always run with --dry-run first. It prints the estimate and the gate verdict and makes no paid call.
Outputs: <run>/raw/expand-<time>-<source>.json and rows appended to <run>/questions.csv
(question, source, label, seed, volume, extra). Labels: autocomplete and PAA are "seen", Labs is "tool".
Needs DataForSEO credentials (see d4s.py).

Example:
  expand.py --run RUN --location 21176 --serp RUN/serp-questions.txt --aio --dry-run
  expand.py --run RUN --location 21176 --serp RUN/serp-questions.txt --aio            # if <= $1
  expand.py --run RUN --location 21176 --serp RUN/serp-questions.txt --aio --approved # user said yes
"""
import argparse
import concurrent.futures as cf
import csv
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d4s  # noqa: E402

# Unit prices used for estimates (published Dec 2026 / observed on 2026-11-15 runs). The log records real costs.
PRICE_AUTOCOMPLETE = 0.002          # per live autocomplete task (150 tasks = $0.30 observed)
PRICE_SERP = 0.002                  # live advanced organic, depth 10, per task (28 tasks = $0.06 observed)
PRICE_PAA_CLICK = 0.00015           # per People Also Ask expansion click
PAA_CLICKS_PER_LEVEL = 4            # rough: about four questions expand per level
PRICE_AIO = 0.002                   # load_async_ai_overview
PRICE_LABS_TASK = 0.012
PRICE_LABS_ITEM = 0.00012
QUESTION_RE = r'^(how|what|when|where|why|which|who|can|could|do|does|did|is|are|should|will|would) '


def lines(path):
    with open(path) as fh:
        return [ln.strip() for ln in fh if ln.strip() and not ln.startswith('#')]


def estimate(args, auto, serp, labs):
    est = len(auto) * PRICE_AUTOCOMPLETE
    per_serp = PRICE_SERP + PRICE_PAA_CLICK * PAA_CLICKS_PER_LEVEL * args.paa_depth + (PRICE_AIO if args.aio else 0)
    est += len(serp) * per_serp
    est += len(labs) * (PRICE_LABS_TASK + PRICE_LABS_ITEM * args.labs_limit)
    return round(est, 4)


def run_autocomplete(args, prefix):
    body = d4s.call('serp/google/autocomplete/live/advanced',
                    [{'keyword': prefix, 'location_code': args.location, 'language_code': args.language}],
                    run_dir=args.run, label='autocomplete')
    task = body['tasks'][0]
    items = ((task.get('result') or [{}])[0] or {}).get('items') or []
    return prefix, task, [i.get('suggestion') for i in items if i.get('suggestion')]


def run_serp(args, question):
    payload = {'keyword': question, 'location_code': args.location, 'language_code': args.language,
               'device': args.device, 'depth': 10, 'people_also_ask_click_depth': args.paa_depth}
    if args.aio:
        payload['load_async_ai_overview'] = True
    body = d4s.call('serp/google/organic/live/advanced', [payload], run_dir=args.run, label='serp')
    task = body['tasks'][0]
    return question, task, (task.get('result') or [None])[0]


def run_labs(args, seed):
    body = d4s.call('dataforseo_labs/google/keyword_suggestions/live', [{
        'keyword': seed, 'location_code': args.labs_location, 'language_code': args.language,
        'limit': args.labs_limit, 'include_serp_info': False,
        'filters': [['keyword', 'regex', QUESTION_RE], 'and', ['keyword_info.search_volume', '>=', args.labs_min_volume]],
        'order_by': ['keyword_info.search_volume,desc']}], run_dir=args.run, label='labs')
    task = body['tasks'][0]
    return seed, task, ((task.get('result') or [{}])[0] or {}).get('items') or []


def real_url(item):
    """Google now wraps result links in google.com/goto redirects; fall back to the breadcrumb's address."""
    url = item.get('url') or ''
    if '/goto?' in url or (item.get('domain') or '').endswith('google.com'):
        crumb = (item.get('breadcrumb') or '').replace(' › ', '/').replace('...', '').replace('…', '').strip().rstrip('/')
        return crumb or item.get('website_name') or url
    return url


def serp_rows(question, result):
    """People Also Ask, related searches and AI Overview references from one organic result."""
    rows, top10 = [], []
    for item in (result or {}).get('items') or []:
        kind = item.get('type')
        if kind == 'organic' and len(top10) < 10:
            top10.append(real_url(item))
        elif kind == 'people_also_ask':
            for el in item.get('items') or []:
                if el.get('title'):
                    rows.append((el['title'], 'paa', 'seen', question, '', ''))
        elif kind in ('related_searches', 'people_also_search'):
            for el in item.get('items') or []:
                text = el if isinstance(el, str) else (el.get('title') or '')
                if text:
                    rows.append((text, kind, 'seen', question, '', ''))
        elif kind == 'ai_overview':
            refs = [real_url(r) for r in item.get('references') or [] if r.get('url') or r.get('domain')]
            rows.append((question, 'ai_overview', 'seen', question, '', 'cites: ' + ' '.join(refs[:10])))
    return rows, top10


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--run', required=True, help='run folder')
    ap.add_argument('--location', type=int, default=2840, help='DataForSEO location code (Texas 21176, US 2840)')
    ap.add_argument('--language', default='en')
    ap.add_argument('--device', default='desktop', choices=['desktop', 'mobile'])
    ap.add_argument('--autocomplete')
    ap.add_argument('--serp')
    ap.add_argument('--paa-depth', type=int, default=2, choices=[0, 1, 2, 3, 4])
    ap.add_argument('--aio', action='store_true', help='also load the AI Overview (+$0.002 per search)')
    ap.add_argument('--labs')
    ap.add_argument('--labs-location', type=int, default=2840, help='Labs works at country level (US 2840)')
    ap.add_argument('--labs-limit', type=int, default=200)
    ap.add_argument('--labs-min-volume', type=int, default=10)
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--approved', action='store_true', help='the user approved spending above $1 for this run')
    args = ap.parse_args()

    os.makedirs(os.path.join(args.run, 'raw'), exist_ok=True)
    auto = lines(args.autocomplete) if args.autocomplete else []
    serp = lines(args.serp) if args.serp else []
    labs = lines(args.labs) if args.labs else []
    if not (auto or serp or labs):
        sys.exit('Nothing to do: give --autocomplete, --serp and/or --labs files.')

    est = estimate(args, auto, serp, labs)
    print(f'Planned: {len(auto)} autocomplete, {len(serp)} result pages (PAA depth {args.paa_depth}'
          f'{", AI Overview" if args.aio else ""}), {len(labs)} Labs seeds (limit {args.labs_limit}).')
    try:
        print(d4s.gate(est, args.run, approved=args.approved))
    except d4s.SpendError as exc:
        print(exc)
        sys.exit(2)
    if args.dry_run:
        print('Dry run: no paid call made.')
        return

    stamp = time.strftime('%Y%m%d-%H%M%S')
    out_rows = []
    with cf.ThreadPoolExecutor(6) as ex:
        if auto:
            raw = {}
            for prefix, task, sugg in ex.map(lambda p: run_autocomplete(args, p), auto):
                raw[prefix] = task.get('result')
                out_rows += [(s, 'autocomplete', 'seen', prefix, '', '') for s in sugg]
            json.dump(raw, open(os.path.join(args.run, 'raw', f'expand-{stamp}-autocomplete.json'), 'w'))
        if serp:
            raw, overlap = {}, {}
            for question, task, result in ex.map(lambda q: run_serp(args, q), serp):
                raw[question] = result
                rows, top10 = serp_rows(question, result)
                out_rows += rows
                overlap[question] = top10
            json.dump(raw, open(os.path.join(args.run, 'raw', f'expand-{stamp}-serp.json'), 'w'))
            # top-10 URLs per question, read by cluster.py for the 4-of-10 page-boundary check
            path = os.path.join(args.run, 'serp-top10.json')
            merged = json.load(open(path)) if os.path.exists(path) else {}
            merged.update(overlap)
            json.dump(merged, open(path, 'w'), indent=1)
        if labs:
            raw = {}
            for seed, task, items in ex.map(lambda s: run_labs(args, s), labs):
                raw[seed] = items
                for it in items:
                    vol = (it.get('keyword_info') or {}).get('search_volume')
                    out_rows.append((it.get('keyword'), 'labs', 'tool', seed, vol if vol is not None else '', ''))
            json.dump(raw, open(os.path.join(args.run, 'raw', f'expand-{stamp}-labs.json'), 'w'))

    qpath = os.path.join(args.run, 'questions.csv')
    new_file = not os.path.exists(qpath)
    with open(qpath, 'a', newline='') as fh:
        w = csv.writer(fh)
        if new_file:
            w.writerow(['question', 'source', 'label', 'seed', 'volume', 'extra'])
        for row in out_rows:
            w.writerow([re.sub(r'\s+', ' ', str(row[0])).strip().lower(), *row[1:]])
    print(f'Wrote {len(out_rows)} rows to {qpath}. Run spend now ${d4s.spent(args.run):.4f}; '
          f'balance ${d4s.balance():.2f}.')


if __name__ == '__main__':
    main()

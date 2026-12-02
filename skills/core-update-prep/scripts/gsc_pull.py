#!/usr/bin/env python3
"""Pull Search Console rows from the Search Console API straight into a JSON file (standard library only).

Auth: an OAuth access token with the webmasters.readonly scope in GSC_ACCESS_TOKEN. The quickest way:
  gcloud auth application-default login --scopes=https://www.googleapis.com/auth/webmasters.readonly,https://www.googleapis.com/auth/cloud-platform
  export GSC_ACCESS_TOKEN=$(gcloud auth application-default print-access-token)
Tokens last about an hour. The token is never printed or written to disk.

No API access? Export from the Search Console UI (Performance > Export > CSV) and give the CSV to
classify_gsc.py directly. The UI caps exports at 1,000 rows; the API pages to 25,000 per request.

  gsc_pull.py --site sc-domain:example.com --start 2026-09-01 --end 2026-11-29 \
      --dims query page --include '^(\\S+\\s+){4,}\\S+$' --exclude '^\\d+:' --out RUN/baseline/gsc-3m-long5.json

Output shape: {"result": {"dimensions": [...], "rows": [{query, page, clicks, impressions, ctr, position}]}}
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = 'https://searchconsole.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query'


def query(site, body, token):
    url = API.format(site=urllib.parse.quote(site, safe=''))
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST',
                                 headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json',
                                          'User-Agent': 'core-update-prep/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors='replace')[:400]
        sys.exit(f'Search Console API error {exc.code}: {detail}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--site', required=True, help='property exactly as Search Console lists it')
    ap.add_argument('--start', required=True)
    ap.add_argument('--end', required=True)
    ap.add_argument('--dims', nargs='*', default=['query', 'page'])
    ap.add_argument('--include', help='includingRegex on query (RE2)')
    ap.add_argument('--exclude', nargs='*', default=[], help='excludingRegex on query, one or more')
    ap.add_argument('--page-contains', help='only rows whose page contains this text')
    ap.add_argument('--country', help='ISO alpha-3, e.g. usa')
    ap.add_argument('--device', choices=['DESKTOP', 'MOBILE', 'TABLET'])
    ap.add_argument('--type', default='web')
    ap.add_argument('--max-rows', type=int, default=100000)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    token = os.environ.get('GSC_ACCESS_TOKEN')
    if not token:
        sys.exit('Set GSC_ACCESS_TOKEN (see --help), or export a CSV from the Search Console UI instead.')

    filters = []
    if args.include:
        filters.append({'dimension': 'query', 'operator': 'includingRegex', 'expression': args.include})
    for ex in args.exclude:
        filters.append({'dimension': 'query', 'operator': 'excludingRegex', 'expression': ex})
    if args.page_contains:
        filters.append({'dimension': 'page', 'operator': 'contains', 'expression': args.page_contains})
    if args.country:
        filters.append({'dimension': 'country', 'operator': 'equals', 'expression': args.country})
    if args.device:
        filters.append({'dimension': 'device', 'operator': 'equals', 'expression': args.device})

    rows, start = [], 0
    while len(rows) < args.max_rows:
        limit = min(25000, args.max_rows - len(rows))
        body = {'startDate': args.start, 'endDate': args.end, 'type': args.type, 'rowLimit': limit, 'startRow': start}
        if args.dims:
            body['dimensions'] = args.dims
        if filters:
            body['dimensionFilterGroups'] = [{'groupType': 'and', 'filters': filters}]
        batch = query(args.site, body, token).get('rows') or []
        for r in batch:
            row = dict(zip(args.dims, r.get('keys', [])))
            row.update({k: r.get(k, 0) for k in ('clicks', 'impressions', 'ctr', 'position')})
            rows.append(row)
        if len(batch) < limit:
            break
        start += len(batch)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    meta = {k: v for k, v in vars(args).items() if k != 'out'}
    json.dump({'result': {'dimensions': args.dims, 'rows': rows}, 'request': meta}, open(args.out, 'w'))
    print(f'{len(rows)} rows -> {args.out}')


if __name__ == '__main__':
    main()

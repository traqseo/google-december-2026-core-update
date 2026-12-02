#!/usr/bin/env python3
"""First-guess coverage map: which existing page and section answers each sub-question (offline).

Content sources (use one or more):
  --md-dir DIR         Markdown posts with front matter (e.g. a static-site or Laravel blog); URL = --base-url/blog/<slug>
  --html-dir DIR       one folder per article holding shopify-body.html (+ PUBLISH-NOTES.md with a "| Handle |" row);
                       URL = --base-url/blogs/news/<handle> (Shopify-style article drafts)
  --pages FILE.json    {"url": "plain text or html", ...} you saved yourself (e.g. fetched live pages)

Reads RUN/clusters.json; writes RUN/coverage.csv and RUN/coverage.md.
Statuses end in "?" on purpose: they come from word overlap and a person confirms each one by reading the section.

  coverage.py --run RUN --md-dir ./content/posts --base-url https://example.com
"""
import argparse
import csv
import glob
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import tokens  # noqa: E402


def strip_html(text):
    return html.unescape(re.sub(r'<[^>]+>', ' ', text))


def sections_from_markdown(body):
    parts, heading, buf = [], '(intro)', []
    for line in body.splitlines():
        m = re.match(r'^(#{2,3})\s+(.*)', line)
        if m:
            parts.append((heading, '\n'.join(buf)))
            heading, buf = m.group(2).strip(), []
        else:
            buf.append(line)
    parts.append((heading, '\n'.join(buf)))
    return parts


def sections_from_html(body):
    pieces = re.split(r'<h[23][^>]*>(.*?)</h[23]>', body, flags=re.S | re.I)
    parts = [('(intro)', strip_html(pieces[0]))]
    for i in range(1, len(pieces), 2):
        parts.append((strip_html(pieces[i]).strip(), strip_html(pieces[i + 1] if i + 1 < len(pieces) else '')))
    return parts


def load_docs(args):
    docs = []
    if args.md_dir:
        for path in sorted(glob.glob(os.path.join(args.md_dir, '*.md'))):
            text = open(path).read()
            fm, body = '', text
            m = re.match(r'^---\n(.*?)\n---\n(.*)$', text, re.S)
            if m:
                fm, body = m.group(1), m.group(2)
            slug = os.path.basename(path)[:-3]
            title = (re.search(r'^title:\s*"?(.*?)"?\s*$', fm, re.M) or [None, slug])[1]
            published = (re.search(r'^published:\s*(\S+)', fm, re.M) or [None, ''])[1]
            secs = [('(title) ' + title, '')] + sections_from_markdown(body)
            for q in re.findall(r'^\s*-\s*q:\s*"?(.*?)"?\s*$', fm, re.M):
                secs.append(('(faq) ' + q, ''))
            docs.append({'url': f'{args.base_url.rstrip("/")}/blog/{slug}', 'published': published, 'sections': secs})
    if args.html_dir:
        for body_path in sorted(glob.glob(os.path.join(args.html_dir, '*', 'shopify-body.html'))):
            folder = os.path.dirname(body_path)
            handle = os.path.basename(folder)
            notes = os.path.join(folder, 'PUBLISH-NOTES.md')
            if os.path.exists(notes):
                m = re.search(r'\|\s*Handle\s*\|\s*`?([a-z0-9-]+)`?\s*\|', open(notes).read())
                if m:
                    handle = m.group(1)
            docs.append({'url': f'{args.base_url.rstrip("/")}/blogs/news/{handle}', 'published': '',
                         'sections': sections_from_html(open(body_path).read())})
    if args.pages:
        for url, text in json.load(open(args.pages)).items():
            secs = sections_from_html(text) if '<h' in text else [('(page)', text)]
            docs.append({'url': url, 'published': '', 'sections': secs})
    return docs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--run', required=True)
    ap.add_argument('--md-dir')
    ap.add_argument('--html-dir')
    ap.add_argument('--pages')
    ap.add_argument('--base-url', default='')
    ap.add_argument('--drop', nargs='*', default=[], help='tokens to ignore (same as cluster.py)')
    args = ap.parse_args()

    clusters = json.load(open(os.path.join(args.run, 'clusters.json')))
    docs = load_docs(args)
    if not docs:
        sys.exit('No content found: give --md-dir, --html-dir and/or --pages.')
    drop = set(args.drop)
    index = []
    for d in docs:
        for heading, body in d['sections']:
            index.append((d['url'], d['published'], heading, set(tokens(heading)) - drop, set(tokens(body)) - drop))

    rows = []
    for topic, c in clusters.items():
        rank_page = next(iter(c['pages']), '')
        for s in c['subquestions']:
            q = set(tokens(s['question'])) - drop
            if not q:
                continue
            best = max(index, key=lambda e: (len(q & e[3]) / len(q) * 2 + len(q & (e[3] | e[4])) / len(q)))
            h = len(q & best[3]) / len(q)
            b = len(q & (best[3] | best[4])) / len(q)
            if h >= 0.6 and b >= 0.8:
                status = 'answered?'
            elif b >= 0.6 or h >= 0.5:
                status = 'partial?'
            else:
                status = 'missing?'
            own_page = (s['pages'] and next(iter(s['pages']))) or rank_page
            note = ''
            if status != 'missing?' and own_page and not own_page.rstrip('/').endswith(best[0].split('/')[-1]):
                note = 'answer is on a different page than the one Google shows'
            rows.append({'topic': topic, 'sub_question': s['question'], 'impressions': s['impressions'],
                         'position': s['position'] or '', 'status': status, 'best_url': best[0],
                         'best_heading': best[2], 'heading_match': round(h, 2), 'text_match': round(b, 2),
                         'google_shows': own_page, 'note': note})

    with open(os.path.join(args.run, 'coverage.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ['topic'])
        w.writeheader()
        w.writerows(rows)
    md = ['# Coverage map (first guess)', '',
          'Statuses come from word overlap between each sub-question and our headings and text. Confirm every row by '
          'reading the section; change "?" to a final status (answered, partial, buried, wrong page, duplicated, missing).', '']
    for topic in clusters:
        sel = [r for r in rows if r['topic'] == topic]
        if not sel:
            continue
        counts = {k: sum(1 for r in sel if r['status'] == k) for k in ('answered?', 'partial?', 'missing?')}
        md += [f'## {topic}: ' + ', '.join(f'{v} {k}' for k, v in counts.items()), '',
               '| Sub-question | Impr. | Pos | Status | Best match | Section | Note |', '|---|---|---|---|---|---|---|']
        for r in sel[:25]:
            md.append(f'| {r["sub_question"]} | {r["impressions"]} | {r["position"]} | {r["status"]} | '
                      f'{r["best_url"].split("/")[-1]} | {r["best_heading"][:60]} | {r["note"]} |')
        md.append('')
    with open(os.path.join(args.run, 'coverage.md'), 'w') as fh:
        fh.write('\n'.join(md) + '\n')
    print(f'{len(rows)} sub-questions checked against {len(docs)} pages -> {args.run}/coverage.md, coverage.csv')


if __name__ == '__main__':
    main()

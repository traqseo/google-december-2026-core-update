"""Shared helpers for the core-update-prep scripts (no network, standard library only)."""
import json
import os
import re

BOT_RE = re.compile(r'^\d+:')  # rank-tracker probes like "12045: google keyword ranking tracker"
QUESTION_RE = re.compile(r'^(who|what|why|how|when|where|which|can|could|does|do|did|is|are|should|would|will)\b', re.I)
FLAGS = {
    'question': QUESTION_RE,
    'comparison': re.compile(r'\b(vs|versus|or|better|best|worth|compare|alternatives?|instead of)\b', re.I),
    'constraint': re.compile(r'\b(without|but|for (a|my|small|beginners)|under \$?\d+|near me|in \d{4}|if|when)\b', re.I),
    'planning': re.compile(r'\b(plan|planning|ideas for|where should i|where to|step by step|checklist|template)\b', re.I),
    'first_person': re.compile(r"\b(i|i'm|im|my|me|we|our)\b", re.I),
    'followup': re.compile(r'^(yes|yeah|ok|okay|go on|tell me more|what about|how about)\b', re.I),
}
STOP = set('''a an the of to in on for and or with at by from is are be can could do does did will would should
how what when where why which who you your i my me we our it its this that these those there their they
much many get got have has having into about vs versus than as if near'''.split())


def _num(value):
    value = str(value or '0').strip().replace(',', '')
    return float(value[:-1]) / 100 if value.endswith('%') else float(value or 0)


def load_csv_rows(path):
    """A Search Console UI export (Queries.csv) or any CSV with query/page/clicks/impressions/position columns."""
    import csv
    out = []
    with open(path, newline='', encoding='utf-8-sig') as fh:
        for r in csv.DictReader(fh):
            low = {k.strip().lower(): v for k, v in r.items() if k}
            query = low.get('query') or low.get('top queries') or low.get('queries') or ''
            out.append({'query': query.strip(), 'page': low.get('page') or low.get('top pages') or '',
                        'clicks': _num(low.get('clicks')), 'impressions': _num(low.get('impressions')),
                        'position': _num(low.get('position'))})
    return out


def load_rows(path):
    """Rows from gsc_pull.py output, a raw Search Console API response, a bare list, {'rows': [...]}, or a CSV export."""
    if path.lower().endswith('.csv'):
        return load_csv_rows(path)
    with open(path) as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        data = data.get('result', data)
        dims = data.get('dimensions')
        rows = data.get('rows', [])
    else:
        dims, rows = None, data
    out = []
    for r in rows:
        if 'keys' in r and dims:  # raw API shape
            r = dict(zip(dims, r['keys']), **{k: r[k] for k in ('clicks', 'impressions', 'ctr', 'position') if k in r})
        out.append({'query': (r.get('query') or '').strip(), 'page': r.get('page', ''),
                    'clicks': float(r.get('clicks') or 0), 'impressions': float(r.get('impressions') or 0),
                    'position': float(r.get('position') or 0)})
    return out


def words(text):
    return len(text.split())


def tokens(text):
    """Content tokens with light stemming, for matching variants and headings."""
    toks = re.findall(r"[a-z0-9$]+", text.lower())
    out = []
    for t in toks:
        if t in STOP or len(t) < 2:
            continue
        for suf in ('ing', 'es', 's'):
            if len(t) > 4 and t.endswith(suf):
                t = t[: -len(suf)]
                break
        out.append(t)
    return out


def variant_key(text, drop=()):
    """Same key for phrasing variants of one question (word order, do/does, plurals, dropped words)."""
    return ' '.join(sorted(set(t for t in tokens(text) if t not in drop)))


def profile_topics(profile_path):
    """Read the topic regex list from the first ```json block after 'Topic regexes' in a site profile."""
    with open(profile_path) as fh:
        text = fh.read()
    idx = text.find('Topic regexes')
    block = re.search(r'```json\s*(\[.*?\])\s*```', text[idx:] if idx >= 0 else text, re.S)
    if not block:
        raise SystemExit(f'No topic regex JSON block found in {profile_path}')
    return [(name, re.compile(rx, re.I)) for name, rx in json.loads(block.group(1))]


def topic_of(text, topics):
    for name, rx in topics:
        if rx.search(text):
            return name
    return 'other'


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)
    return path

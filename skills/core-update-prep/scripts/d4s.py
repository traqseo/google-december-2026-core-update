#!/usr/bin/env python3
"""DataForSEO client with a per-run spend gate and a cost log.

Credentials: DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD from the environment, or from a .env-style
file named in D4S_ENV. Values are never printed.

Spend rules: a run may spend up to D4S_AUTO_LIMIT (default $1) without asking, needs explicit
approval (approved=True / --approved) up to D4S_HARD_LIMIT (default $3), and never goes past it.
Every paid call is appended to <run>/spend.jsonl with the cost DataForSEO reports.

CLI:
  d4s.py balance            free; prints the account balance
  d4s.py spent <run_dir>    prints what this run has spent so far
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = 'https://api.dataforseo.com/v3/'
ENV_FILE = os.environ.get('D4S_ENV', '')
AUTO_LIMIT = float(os.environ.get('D4S_AUTO_LIMIT', '1.00'))
HARD_LIMIT = float(os.environ.get('D4S_HARD_LIMIT', '3.00'))


class SpendError(RuntimeError):
    """Raised before a call that would break the spend rules."""


def _creds():
    login, password = os.environ.get('DATAFORSEO_LOGIN'), os.environ.get('DATAFORSEO_PASSWORD')
    if login and password:
        return login, password
    found = {}
    if not ENV_FILE or not os.path.exists(ENV_FILE):
        sys.exit('Set DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD, or D4S_ENV=/path/to/.env holding them.')
    with open(ENV_FILE) as fh:
        for line in fh:
            if line.startswith('DATAFORSEO_') and '=' in line:
                key, value = line.strip().split('=', 1)
                found[key] = value.strip().strip('"\'')
    try:
        return found['DATAFORSEO_LOGIN'], found['DATAFORSEO_PASSWORD']
    except KeyError:
        sys.exit(f'DataForSEO credentials not found in the environment or {ENV_FILE}')


def call(path, payload=None, run_dir=None, label=''):
    """POST (payload given) or GET a v3 endpoint. Logs the reported cost to run_dir/spend.jsonl."""
    login, password = _creds()
    token = base64.b64encode(f'{login}:{password}'.encode()).decode()
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(API + path.lstrip('/'), data=data, method='POST' if data else 'GET',
                                 headers={'Authorization': 'Basic ' + token, 'Content-Type': 'application/json'})
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                body = json.load(resp)
            break
        except (urllib.error.URLError, TimeoutError) as exc:  # network hiccup: retry
            last = exc
            time.sleep(2 * (attempt + 1))
    else:
        raise RuntimeError(f'DataForSEO {path} failed: {last}')
    cost = float(body.get('cost') or 0)
    if run_dir and cost:
        with open(os.path.join(run_dir, 'spend.jsonl'), 'a') as fh:
            fh.write(json.dumps({'t': time.strftime('%Y-%m-%dT%H:%M:%S'), 'path': path, 'label': label,
                                 'cost': cost, 'status': body.get('status_message')}) + '\n')
    return body


def balance():
    return call('appendix/user_data')['tasks'][0]['result'][0]['money']['balance']


def spent(run_dir):
    path = os.path.join(run_dir, 'spend.jsonl')
    if not os.path.exists(path):
        return 0.0
    with open(path) as fh:
        return round(sum(json.loads(line).get('cost', 0) for line in fh if line.strip()), 4)


def gate(estimate, run_dir, approved=False):
    """Check a planned spend against the run's rules. Returns a message; raises SpendError if blocked."""
    already = spent(run_dir)
    total = round(already + estimate, 4)
    if total > HARD_LIMIT:
        raise SpendError(f'Blocked: this run has spent ${already:.2f}; ${estimate:.2f} more would pass the '
                         f'${HARD_LIMIT:.2f} hard limit. Cut the batch or start a new, separately agreed run.')
    if total > AUTO_LIMIT and not approved:
        raise SpendError(f'Needs approval: estimate ${estimate:.3f} (run total would be ${total:.3f}, over the '
                         f'${AUTO_LIMIT:.2f} no-ask limit). Ask the user, then re-run with --approved.')
    return f'OK: estimate ${estimate:.3f}, run total would be ${total:.3f} (spent so far ${already:.2f}).'


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'balance':
        print(f'balance ${balance():.2f}')
    elif len(sys.argv) >= 3 and sys.argv[1] == 'spent':
        print(f'spent ${spent(sys.argv[2]):.4f}')
    else:
        print(__doc__)

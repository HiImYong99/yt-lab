#!/usr/bin/env python3
"""Football notices follow to the basketball career, baseball career and
football manager (sack-race) feeds.

Every football notice dated on or after the ledger cutoff needs a decision per
sibling app in ledger.json:
  "mirrored"          the sibling feed has an adapted copy under the same id
  "skip: <reason>"    football only (league, 2부, a rule or mode the sibling lacks)
The yt-lab pre-push hook runs `check` and refuses a push that leaves a football
notice undecided or a mirrored copy broken.

  follow.py status
  follow.py copy <id> [--apps basketball-career,baseball-career] [--force]
  follow.py skip <id> "<reason>" [--apps ...]
  follow.py check
"""
import copy as _copy
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
# The pre-push hook sets this to the commit being pushed: every read then comes
# from that commit, not from the working tree.
REF = os.environ.get('SIBLING_FOLLOW_REF')
TOOL = '_tools/sibling-follow'


def read(rel):
    if REF:
        return subprocess.run(['git', '-C', ROOT, 'show', f'{REF}:{rel}'],
                              capture_output=True, text=True, check=True).stdout
    return open(os.path.join(ROOT, rel)).read()


def exists(rel):
    if REF:
        return subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', f'{REF}:{rel}'],
                              capture_output=True).returncode == 0
    return os.path.exists(os.path.join(ROOT, rel))


CONFIG = json.loads(read(f'{TOOL}/apps.json'))
LEDGER_PATH = os.path.join(ROOT, TOOL, 'ledger.json')
SOURCE = CONFIG['source']
SIBLINGS = [a for a in CONFIG['apps'] if a != SOURCE]
TEXT_KEYS = ('title', 'body', 'summary', 'content')
VERSION = re.compile(r'\b\d+\.\d+\.\d+\b')


def feed_path(app):
    return os.path.join(ROOT, f'{app}-notices.json')


def load_feed(app):
    return json.loads(read(f'{app}-notices.json'))


def save_json(path, data):
    if REF:
        sys.exit('read-only while SIBLING_FOLLOW_REF is set')
    with open(path, 'w') as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def load_ledger():
    return json.loads(read(f'{TOOL}/ledger.json'))


def repo(app):
    path = os.path.expanduser(CONFIG['apps'][app]['repo'])
    return path if os.path.isdir(os.path.join(path, '.git')) else None


def repo_has_word(app, word):
    """True/False when the app's origin/main lib mentions the word, None when unknown."""
    path = repo(app)
    if path is None:
        return None
    r = subprocess.run(['git', '-C', path, 'grep', '-q', '-w', '-F', word, 'origin/main', '--', 'lib'],
                       capture_output=True)
    return r.returncode == 0


def allowed_routes(app):
    path = repo(app)
    if path is None:
        return None
    r = subprocess.run(['git', '-C', path, 'show', 'origin/main:lib/model/notices.dart'],
                       capture_output=True, text=True)
    m = re.search(r"const\s*\[([^\]]*)\]\s*\.contains\(map\['route'\]\)", r.stdout)
    return re.findall(r"'([A-Za-z]+)'", m.group(1)) if m else None


def art_refs(row):
    popup = row.get('popup') or {}
    art = popup.get('art')
    refs = art if isinstance(art, list) else ([art] if isinstance(art, str) else [])
    if isinstance(row.get('banner'), str):
        refs = refs + [row['banner']]
    return refs


def art_problem(app, ref):
    if ref.startswith('avatar:') or ref.startswith('card:'):
        known = repo_has_word(app, ref.split(':', 1)[1])
        return None if known is not False else f'{ref} is not in {app} (bundled art)'
    if ref.startswith('/'):
        if '/football-career/' in ref:
            return f'{ref} is football art'
        return None if exists(ref.lstrip('/')) else f'{ref} not found in yt-lab'
    return None


def texts(row):
    """(locale, text) pairs from the row and its translations."""
    out = [('ko', row.get(k)) for k in TEXT_KEYS]
    for loc, t in (row.get('translations') or {}).items():
        out += [(loc, t.get(k)) for k in TEXT_KEYS]
    poll = row.get('poll') or {}
    out += list((poll.get('question') or {}).items())
    return [(loc, s) for loc, s in out if isinstance(s, str)]


def football_words(row):
    hits = set()
    for loc, s in texts(row):
        if loc == 'ko':
            hits |= {w for w in CONFIG['footballWords']['ko'] if w in s}
        elif loc == 'en':
            hits |= {w for w in CONFIG['footballWords']['en']
                     if re.search(r'\b' + re.escape(w) + r'\b', s, re.I)}
    return sorted(hits)


def row_problems(app, row, source_row):
    problems = []
    for ref in art_refs(row):
        p = art_problem(app, ref)
        if p:
            problems.append(p)
    route = (row.get('cta') or {}).get('route')
    routes = allowed_routes(app)
    if route and routes is not None and route not in routes:
        problems.append(f'cta route "{route}" is not handled by {app} ({", ".join(routes)})')
    words = [] if CONFIG['apps'][app].get('footballWordsOk') else football_words(row)
    if words:
        problems.append('football words left: ' + ', '.join(words))
    if source_row is not None:
        football_versions = set(VERSION.findall(json.dumps(source_row, ensure_ascii=False)))
        left = sorted(football_versions & set(VERSION.findall(json.dumps(row, ensure_ascii=False))))
        if left:
            problems.append('football version numbers left: ' + ', '.join(left) + f' (use the {app} version)')
    return problems


def undecided(ledger, football):
    cutoff = ledger['cutoff']
    out = []
    for row in football:
        if row.get('date', '') < cutoff:
            continue
        d = ledger['decisions'].get(row['id'], {})
        missing = [a for a in SIBLINGS if a not in d]
        if missing:
            out.append((row, missing))
    return out


def cmd_status(_args):
    ledger = load_ledger()
    rows = undecided(ledger, load_feed(SOURCE))
    if not rows:
        print('every football notice since', ledger['cutoff'], 'has a sibling decision')
    for row, missing in rows:
        print(f"{row['id']}  {row.get('title')}  — undecided for {', '.join(missing)}")


def parse_apps(args):
    if '--apps' in args:
        i = args.index('--apps')
        apps = args[i + 1].split(',')
        del args[i:i + 2]
        bad = [a for a in apps if a not in SIBLINGS]
        if bad:
            sys.exit(f'unknown app: {", ".join(bad)}')
        return apps
    return list(SIBLINGS)


def cmd_copy(args):
    force = '--force' in args
    args = [a for a in args if a != '--force']
    apps = parse_apps(args)
    if len(args) != 1:
        sys.exit(__doc__)
    nid = args[0]
    source = {r['id']: r for r in load_feed(SOURCE)}.get(nid)
    if source is None:
        sys.exit(f'{nid} is not in {SOURCE}-notices.json')
    ledger = load_ledger()
    for app in apps:
        feed = load_feed(app)
        if any(r['id'] == nid for r in feed):
            if not force:
                print(f'{app}: {nid} already there (use --force to overwrite)')
                continue
            feed = [r for r in feed if r['id'] != nid]
        row = _copy.deepcopy(source)
        dropped = []
        popup = row.get('popup') or {}
        art = popup.get('art')
        if art is not None:
            refs = art if isinstance(art, list) else [art]
            kept = []
            for ref in refs:
                swapped = ref.replace('/football-career/', f'/{app}/') if ref.startswith('/') else ref
                if art_problem(app, swapped) is None:
                    kept.append(swapped)
                else:
                    dropped.append(ref)
            if kept:
                popup['art'] = kept if isinstance(art, list) else kept[0]
            else:
                popup.pop('art')
        if isinstance(row.get('banner'), str):
            ref = row['banner']
            swapped = ref.replace('/football-career/', f'/{app}/') if ref.startswith('/') else ref
            if art_problem(app, swapped) is None:
                row['banner'] = swapped
            else:
                dropped.append(ref)
                row.pop('banner')
        at = next((i for i, r in enumerate(feed) if r.get('date', '') <= row.get('date', '')), len(feed))
        feed.insert(at, row)
        save_json(feed_path(app), feed)
        ledger['decisions'].setdefault(nid, {})[app] = 'mirrored'
        print(f'{app}: copied {nid}')
        for ref in dropped:
            print(f'  art dropped: {ref} — put the {app} image under notice-art/<event>/{app}/ and reference it')
        for p in row_problems(app, row, source):
            print('  adapt:', p)
        if row.get('poll'):
            print(f'  poll: pay voters on {app} too (gift.py --apps {app})')
        if re.search(r'선물함|보내 ?드렸|드렸습니다|드려요', json.dumps(row, ensure_ascii=False)):
            print(f'  gift: the text promises a gift — send it on {app} with gift.py, or cut the line')
    save_json(LEDGER_PATH, ledger)


def cmd_skip(args):
    apps = parse_apps(args)
    if len(args) != 2 or not args[1].strip():
        sys.exit(__doc__)
    nid, reason = args
    if nid not in {r['id'] for r in load_feed(SOURCE)}:
        sys.exit(f'{nid} is not in {SOURCE}-notices.json')
    ledger = load_ledger()
    for app in apps:
        ledger['decisions'].setdefault(nid, {})[app] = 'skip: ' + reason.strip()
    save_json(LEDGER_PATH, ledger)
    print(f'{nid}: skip for {", ".join(apps)}')


def cmd_check(_args):
    ledger = load_ledger()
    football = load_feed(SOURCE)
    by_id = {r['id']: r for r in football}
    errors = []
    for row, missing in undecided(ledger, football):
        errors.append(f"{row['id']}: no decision for {', '.join(missing)} — "
                      f"run follow.py copy {row['id']} (then adapt) or follow.py skip {row['id']} \"<reason>\"")
    for app in SIBLINGS:
        feed = load_feed(app)
        ids = [r['id'] for r in feed]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            errors.append(f'{app}: duplicate ids {", ".join(dup)}')
        rows = {r['id']: r for r in feed}
        for nid, d in ledger['decisions'].items():
            state = d.get(app, '')
            if state == 'mirrored':
                if nid not in rows:
                    errors.append(f'{app}: ledger says {nid} mirrored but the feed lacks it')
                    continue
                for p in row_problems(app, rows[nid], by_id.get(nid)):
                    errors.append(f'{app} {nid}: {p}')
            elif state and not state.startswith('skip: '):
                errors.append(f'{nid} {app}: decision must be "mirrored" or "skip: <reason>"')
    if errors:
        print('sibling-follow check failed:')
        for e in errors:
            print(' -', e)
        print('rules: ~/.claude/projects/-Users-yong-Desktop-soccer-career/memory/sibling-follow-football-ops.md')
        sys.exit(1)
    print('sibling-follow check ok')


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    {'status': cmd_status, 'copy': cmd_copy, 'skip': cmd_skip, 'check': cmd_check}.get(
        cmd, lambda _a: sys.exit(__doc__))(args)


if __name__ == '__main__':
    main()

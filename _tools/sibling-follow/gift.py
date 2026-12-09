#!/usr/bin/env python3
"""Send one gift-box gift to every account of the football career, basketball
career, baseball career and football manager (sack-race) apps in one go
(each app has its own D1).

  gift.py <slug> --messages m.json [--tickets N] [--gold N] [--funds N]
          [--items '[...]'] [--message "short line"]
          [--apps football-career,basketball-career,baseball-career] [--execute]

Gift id is event:<slug>, text id gift:<slug>. m.json is either one locale map
for every app ({"ko": "...", "en": "..."}) or one map per app
({"basketball-career": {"ko": ...}, ...}) when the wording names the sport.

Without --execute it prints the SQL and each app's recipient count. With it,
per app: D1 Time Travel bookmark + SQL + result + undo line under
~/.config/ytlab/backups/<repo>/<date>-<slug>/, then the insert, then a count.
INSERT OR IGNORE, so a rerun never pays twice.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = json.load(open(os.path.join(HERE, 'apps.json')))


def q(s):
    return "'" + s.replace("'", "''") + "'"


def wrangler(app, *args):
    cwd = os.path.join(os.path.expanduser(CONFIG['apps'][app]['repo']), 'server')
    r = subprocess.run(['npx', '--no-install', 'wrangler', *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f'{app}: wrangler {" ".join(args[:3])} failed\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}')
    return r.stdout


def query(app, sql):
    out = wrangler(app, 'd1', 'execute', CONFIG['apps'][app]['db'], '--remote', '--json', '--command', sql)
    return json.loads(out[out.index('['):])[0]['results']


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument('slug')
    p.add_argument('--messages', required=True)
    p.add_argument('--message')
    p.add_argument('--tickets', type=int, default=0)
    p.add_argument('--gold', type=int, default=0)
    p.add_argument('--funds', type=int, default=0)
    p.add_argument('--items', default='[]')
    p.add_argument('--apps', default=','.join(CONFIG['apps']))
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()

    apps = a.apps.split(',')
    unknown = [x for x in apps if x not in CONFIG['apps']]
    if unknown:
        sys.exit('unknown app: ' + ', '.join(unknown))
    if not (a.tickets or a.gold or a.funds or json.loads(a.items)):
        sys.exit('nothing to give')
    messages = json.load(open(a.messages))
    per_app = set(messages) <= set(CONFIG['apps'])
    if per_app and not set(apps) <= set(messages):
        sys.exit('messages file lacks: ' + ', '.join(sorted(set(apps) - set(messages))))

    gift_id, text_id = f'event:{a.slug}', f'gift:{a.slug}'
    for app in apps:
        locales = messages[app] if per_app else messages
        if 'ko' not in locales or 'en' not in locales:
            sys.exit(f'{app}: messages need at least ko and en')
        short = a.message or locales['ko']
        sql = (
            f"INSERT OR IGNORE INTO gift_texts (id, message, messages) VALUES "
            f"({q(text_id)}, {q(short)}, {q(json.dumps(locales, ensure_ascii=False))});\n"
            f"INSERT OR IGNORE INTO owner_gifts (uid, gift_id, gold, tickets, funds, items, text_id, created_at)\n"
            f"SELECT uid, {q(gift_id)}, {a.gold}, {a.tickets}, {a.funds}, {q(a.items)}, {q(text_id)}, "
            f"CAST((julianday('now') - 2440587.5) * 86400000 AS INTEGER)\n"
            f"FROM users WHERE banned = 0;\n"
        )
        n = query(app, 'SELECT COUNT(*) AS n FROM users WHERE banned = 0')[0]['n']
        print(f'== {app} ({CONFIG["apps"][app]["name"]}): {n} accounts')
        if not a.execute:
            print(sql)
            continue

        repo_name = os.path.basename(os.path.expanduser(CONFIG['apps'][app]['repo']))
        day = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
        backup = os.path.expanduser(f'~/.config/ytlab/backups/{repo_name}/{day}-{a.slug}')
        os.makedirs(backup, mode=0o700, exist_ok=True)

        def write(name, text):
            path = os.path.join(backup, name)
            with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as f:
                f.write(text)
            return path

        write('bookmark.txt', wrangler(app, 'd1', 'time-travel', 'info', CONFIG['apps'][app]['db']))
        sql_path = write('gift.sql', sql)
        result = wrangler(app, 'd1', 'execute', CONFIG['apps'][app]['db'], '--remote', '--json', '--file', sql_path)
        write('result.json', result)
        sent = query(app, f'SELECT COUNT(*) AS n FROM owner_gifts WHERE gift_id = {q(gift_id)}')[0]['n']
        write('README.md',
              f'{day} gift {gift_id} (tickets {a.tickets}, gold {a.gold}, funds {a.funds}, items {a.items}) '
              f'to non-banned users incl. Toss; rows now {sent} of {n} accounts.\n'
              f'Undo unclaimed: DELETE FROM owner_gifts WHERE gift_id={q(gift_id)} AND claimed_at IS NULL;\n')
        print(f'   sent: {sent} rows for {gift_id}; backup {backup}')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Builds ytlab.site/baseball-career/odds/ (Korean) and <lang>/odds/ from odds.json.

odds.json is written by the app, out of its own strings and figures and the
Worker's table (tool/site_odds_test.dart in baseball-career):
    SITE=<yt-lab>/baseball-career flutter test tool/site_odds_test.dart
    python3 baseball-career/_build/odds.py
After a change to the figures, bump SINCE.
"""
import json
from datetime import date
from html import escape
from pathlib import Path

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parent
ORIGIN = 'https://ytlab.site'
SINCE = '2026-12-30'
LANGS = {
    'ko': ('ko', '한국어'), 'en': ('en', 'English'), 'ja': ('ja', '日本語'), 'zh': ('zh-Hans', '简体中文'),
    'zh-hant': ('zh-Hant', '繁體中文'), 'es': ('es', 'Español'), 'pt': ('pt-BR', 'Português'), 'fr': ('fr', 'Français'),
    'de': ('de', 'Deutsch'), 'it': ('it', 'Italiano'), 'id': ('id', 'Indonesia'), 'tr': ('tr', 'Türkçe'), 'ar': ('ar', 'العربية'),
}
# The page's own few words; everything else is the app's.
WORDS = {
    'ko': ('확률 정보', '시작 방식', '투타', '개인정보처리방침'),
    'en': ('Odds', 'Start', 'Bats / throws', 'Privacy policy'),
    'ja': ('確率情報', 'スタート', '投打', 'プライバシーポリシー'),
    'zh': ('概率公示', '开局方式', '投打', '隐私政策'),
    'zh-hant': ('機率公開', '開局方式', '投打', '隱私權政策'),
    'es': ('Probabilidades', 'Inicio', 'Batea / lanza', 'Política de privacidad'),
    'pt': ('Probabilidades', 'Início', 'Rebate / arremessa', 'Política de privacidade'),
    'fr': ('Probabilités', 'Départ', 'Frappe / lance', 'Politique de confidentialité'),
    'de': ('Wahrscheinlichkeiten', 'Start', 'Schlägt / wirft', 'Datenschutzerklärung'),
    'it': ('Probabilità', 'Inizio', 'Batte / lancia', 'Informativa sulla privacy'),
    'id': ('Peluang', 'Awal', 'Pukul / lempar', 'Kebijakan privasi'),
    'tr': ('Olasılıklar', 'Başlangıç', 'Vuruş / atış', 'Gizlilik politikası'),
    'ar': ('الاحتمالات', 'البداية', 'الضرب / الرمي', 'سياسة الخصوصية'),
}
MONTHS = {
    'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre',
    'pt': 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro',
    'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre',
    'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember',
    'it': 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre',
    'id': 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember',
    'tr': 'Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık',
    'ar': 'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر',
    'en': 'January February March April May June July August September October November December',
}
CSS = '''
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; background: #0A1020; color: #EAF0FA; line-height: 1.6; -webkit-text-size-adjust: 100%;
         font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans", sans-serif; }
  :lang(ko) { word-break: keep-all; }
  .wrap { width: min(680px, 100% - 32px); margin: 0 auto; }
  header { display: flex; align-items: center; gap: 12px; padding: 20px 0; }
  header a { display: flex; align-items: center; gap: 12px; color: #EAF0FA; font-weight: 800; text-decoration: none; }
  header img { width: 40px; height: 40px; border-radius: 10px; }
  h1 { font-size: 28px; line-height: 1.25; margin: 12px 0 4px; }
  h2 { font-size: 21px; line-height: 1.3; margin: 44px 0 10px; }
  h3 { font-size: 17px; margin: 30px 0 8px; color: #FFC530; }
  p, li { color: #C3CDDF; margin: 0 0 10px; }
  .meta { color: #9EABC2; font-size: 14px; }
  ul { padding-inline-start: 20px; margin: 14px 0 0; }
  .box { background: #18223A; border: 1px solid #27345A; border-radius: 14px; overflow-x: auto; margin: 0 0 14px; }
  table { width: 100%; border-collapse: collapse; font-size: 15px; font-variant-numeric: tabular-nums; }
  th, td { padding: 10px 12px; text-align: end; border-top: 1px solid #27345A; }
  thead th { border-top: 0; color: #9EABC2; font-size: 13px; font-weight: 700; vertical-align: bottom; }
  th:first-child { text-align: start; }
  tbody th { font-weight: 600; }
  td { white-space: nowrap; }
  [dir=rtl] td { direction: ltr; text-align: left; }
  .wide table { font-size: 14px; }
  .wide th, .wide td { padding: 9px 8px; }
  .wide th:first-child { padding-inline-start: 12px; }
  .wide td:last-child, .wide thead th:last-child { padding-inline-end: 12px; }
  @media (max-width: 480px) {
    .wide table { font-size: 13px; }
    .wide thead th { font-size: 12px; }
    .wide th, .wide td { padding: 9px 5px; }
    .wide th { hyphens: auto; -webkit-hyphens: auto; hyphenate-limit-chars: 8 4 4; }
    .span td { white-space: normal; }
  }
  footer { margin: 56px 0 40px; padding-top: 18px; border-top: 1px solid #27345A; color: #9EABC2; font-size: 14px; }
  footer nav { display: flex; flex-wrap: wrap; gap: 8px 16px; margin-bottom: 14px; }
  footer a { color: #C3CDDF; text-decoration: none; padding: 4px 0; }
  footer a[aria-current] { color: #FFC530; }
'''


def path(code):
    return '/baseball-career/' + ('' if code == 'ko' else code + '/') + 'odds/'


def number(value, code):
    whole, dot, part = str(value).partition('.')
    return whole + ((',' if code in ('es', 'pt', 'fr', 'de', 'it', 'id', 'tr') else '.') + part if dot and part != '0' else '')


def day(code):
    d = date.fromisoformat(SINCE)
    if code == 'ko': return f'{d.year}년 {d.month}월 {d.day}일'
    if code in ('ja', 'zh', 'zh-hant'): return f'{d.year}年{d.month}月{d.day}日'
    month = MONTHS[code].split()[d.month - 1]
    if code == 'en': return f'{month} {d.day}, {d.year}'
    if code == 'de': return f'{d.day}. {month} {d.year}'
    return f'{d.day} de {month} de {d.year}' if code in ('es', 'pt') else f'{d.day} {month} {d.year}'


def render(code, data):
    lang, _ = LANGS[code]
    title, start, hands, privacy = WORDS[code]
    enh, roll = data['enh'], data['reroll']
    rtl = code == 'ar'
    pct = lambda n: number(n, code) + ('٪' if rtl else '\u202f%' if code == 'fr' else '%')
    # The outlook's keep their decimal ("8.0"), as they stand under one another; the app writes '<0.01' for less than that.
    tenth = lambda n: (n.replace('.', number(0.5, code)[1]) if isinstance(n, str) else f'{n:.{2 if n < 1 else 1}f}'.replace('.', number(0.5, code)[1]))
    share = lambda n: tenth(n) + pct(0)[1:]
    span = lambda lo, hi: share(lo) if lo == hi else tenth(lo) + '–' + share(hi)
    arrow, plus = (' ← ', '\u200e+') if rtl else (' → ', '+')

    def table(heads, rows, wide=''):
        cells = lambda r: f'<tr><th scope="row">{escape(r[0])}</th>' + ''.join(f'<td>{escape(c)}</td>' for c in r[1:]) + '</tr>'
        return (f'<div class="box{wide}"><table><thead><tr>' + ''.join(f'<th scope="col">{escape(h)}</th>' for h in heads)
                + '</tr></thead><tbody>' + ''.join(map(cells, rows)) + '</tbody></table></div>\n')

    types, look, hand = roll['types'], roll['outlook'], roll['hands']
    body = [
        f'<h2>{escape(enh["league"])}</h2>\n<h3>{escape(enh["chance"])}</h3>\n',
        table((enh['grade'], enh['chance'], 'OVR'), [(s['from'] + arrow + s['to'], pct(s['pct']), plus + number(s['ovr'], code)) for s in enh['steps']]),
        f'<h3>{escape(enh["fail"])}</h3>\n',
        table((enh['grade'], '%'), [(d['what'], pct(d['pct'])) for d in enh['drops']]),
        f'<p>{escape(enh["floor"])}</p>\n<ul>' + ''.join(f'<li>{escape(r)}</li>' for r in enh['rules']) + '</ul>\n',
        f'<h2>{escape(roll["title"])}</h2>\n<p>{escape(roll["what"])}</p>\n<p>{escape(roll["same"])}</p>\n<h3>OVR</h3>\n',
        table((start, *(f'{b:.1f}'.replace('.', number(0.5, code)[1]) + pct(0)[1:] for b in roll['bands'])), [(s['what'], *s['ovr']) for s in roll['starts']], ' wide'),
        f'<h3>{escape(types["title"])}</h3>\n',
        table((types['title'], '%'), [(t['what'], pct(t['pct'])) for t in types['rows']]),
        f'<p>{escape(types["lateStarts"])}: {escape(types["late"])} {pct(100)}</p>\n<h3>{escape(look["title"])}</h3>\n',
        *(table((p['what'], *look['grades']), [(s['what'], *map(share, s['pct'])) for s in p['styles']], ' wide') for p in look['positions']),
        # These starts' odds differ: each position's span over its styles.
        *(table((name, *look['grades']), [(p['what'], *(span(*x) for x in p['pct'])) for p in look[key]], ' wide span')
          for name, key in ((types['lateStarts'], 'late'), (look['bigName'], 'big'))),
        f'<h3>{escape(hands)}</h3>\n',
        *(table((hands, *(p['what'] for p in part)), [(h, *(share(p['pct'][i]) for p in part)) for i, h in enumerate(hand['heads'])], ' wide')
          for part in (hand['rows'][:3] + hand['rows'][6:], hand['rows'][3:6])),
    ]
    url = ORIGIN + path(code)
    desc = f'{data["game"]} · {enh["league"]}: ' + ', '.join(s['from'] + arrow + s['to'] + ' ' + pct(s['pct']) for s in enh['steps'])
    alternates = ''.join(f'<link rel="alternate" hreflang="{LANGS[c][0]}" href="{ORIGIN}{path(c)}">\n' for c in LANGS)
    nav = ''.join(f'<a href="{path(c)}" lang="{LANGS[c][0]}" hreflang="{LANGS[c][0]}"' + (' aria-current="page"' if c == code else '') + f'>{LANGS[c][1]}</a>' for c in LANGS)
    page = f'''<!doctype html>
<html lang="{lang}"{' dir="rtl"' if rtl else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} - {escape(data["game"])}</title>
<meta name="description" content="{escape(desc, quote=True)}">
<link rel="canonical" href="{url}">
{alternates}<link rel="alternate" hreflang="x-default" href="{ORIGIN}{path("en")}">
<link rel="icon" href="/baseball-career/icon.png">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title, quote=True)} - {escape(data["game"], quote=True)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ORIGIN}/baseball-career/og.jpg?v=20261214">
<meta name="theme-color" content="#0A1020">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<header><a href="/baseball-career/"><img src="/baseball-career/icon.png" alt="" width="40" height="40">{escape(data["game"])}</a></header>
<main>
<h1>{escape(title)}</h1>
<p class="meta">{escape(day(code))}</p>
{''.join(body)}</main>
<footer>
<nav>{nav}</nav>
<a href="/baseball-career-privacy/{'' if code == 'ko' else 'en/'}">{escape(privacy)}</a> · <a href="mailto:contact@ytlab.site">contact@ytlab.site</a> · © YT Lab
</footer>
</div>
</body>
</html>
'''
    if '{0}' in page: raise ValueError(f'Unresolved placeholder: {code}')
    return page


if __name__ == '__main__':
    odds = json.loads((BUILD / 'odds.json').read_text(encoding='utf-8'))
    for code in LANGS:
        out = ROOT.parent / path(code).lstrip('/') / 'index.html'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(code, odds[code]), encoding='utf-8')
        print(out.relative_to(ROOT.parent))

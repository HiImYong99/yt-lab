#!/usr/bin/env python3
"""Build plain HTML using only the standard library. Run from any directory."""
from copy import deepcopy
from html import escape, unescape
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET
from datetime import date

BUILD = Path(__file__).resolve().parent
SITE = BUILD.parent
ROOT = SITE.parent
ORIGIN = 'https://ytlab.site'
# code: HTML lang, hreflang, OG locale, endonym (lib/l10n/strings.dart)
LANGUAGES = {
    'ko': ('ko', 'ko', 'ko_KR', '한국어'),
    'en': ('en', 'en', 'en_US', 'English'),
    'ja': ('ja', 'ja', 'ja_JP', '日本語'),
    'zh': ('zh-Hans', 'zh-Hans', 'zh_CN', '简体中文'),
    'zh-hant': ('zh-Hant', 'zh-Hant', 'zh_TW', '繁體中文'),
    'es': ('es', 'es', 'es_ES', 'Español'),
    'pt': ('pt-BR', 'pt', 'pt_BR', 'Português'),
    'fr': ('fr', 'fr', 'fr_FR', 'Français'),
    'de': ('de', 'de', 'de_DE', 'Deutsch'),
    'it': ('it', 'it', 'it_IT', 'Italiano'),
    'id': ('id', 'id', 'id_ID', 'Indonesia'),
    'tr': ('tr', 'tr', 'tr_TR', 'Türkçe'),
    'ar': ('ar', 'ar', 'ar_AR', 'العربية'),
}
TOKEN = re.compile(r'{{\s*([\w.]+)\s*}}')
SM = 'http://www.sitemaps.org/schemas/sitemap/0.9'
XHTML = 'http://www.w3.org/1999/xhtml'
TOPICS = ('goalkeeper', 'awards', 'positions', 'offline', 'web')
# The odds of the Weekly League's enhancement and of a reroll ticket: words and
# figures come from odds.json, written by the app (tool/site_odds_test.dart in soccer-career).
ODDS = 'odds'
PAGES = (False, True, *TOPICS, ODDS)
ODDS_SINCE = '2026-12-28'
RELEASED = '2026-09-21'
TOPICS_PUBLISHED = '2026-11-02'
# Bump when the main page's copy changes; feeds JSON-LD and the sitemap.
LANDING_UPDATED = '2026-12-22'
# Bump when the guide or topic pages change by more than their numbers.
PAGES_UPDATED = '2026-12-16'
ORG_PROFILES = ['https://www.instagram.com/soccer.career.global/']
APP_PROFILES = ['https://namu.wiki/w/%EC%B6%95%EA%B5%AC%EC%84%A0%EC%88%98%20%ED%82%A4%EC%9A%B0%EA%B8%B0']
PRETENDARD = 'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css'


def available_languages():
    return [code for code in LANGUAGES if (BUILD / 'i18n' / f'{code}.json').is_file()]


def page_path(code, guide=False):
    return f'/soccer-career/{code}/' + ((guide if isinstance(guide, str) else 'guide') + '/' if guide else '')


def alternates(codes, guide=False):
    links = {LANGUAGES[c][1]: ORIGIN + page_path(c, guide) for c in codes}
    if 'zh-hant' in codes:
        for locale in ('zh-TW', 'zh-HK'):
            links[locale] = ORIGIN + page_path('zh-hant', guide)
    # An absent English translation must never leave a dangling x-default.
    if 'en' in codes:
        links['x-default'] = ORIGIN + page_path('en', guide)
    return links


def script_json(value):
    return json.dumps(value, ensure_ascii=False, indent=2).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def store_links(code, guide=False):
    app = 'https://apps.apple.com/' + ({'ko': 'kr/', 'zh-hant': 'tw/'}.get(code, '')) + 'app/id6807107830'
    hl = {'zh': 'zh-CN', 'zh-hant': 'zh-TW', 'pt': 'pt-BR'}.get(code, code)
    campaign = 'guide' if guide else 'soccer-career'
    play = ('https://play.google.com/store/apps/details?id=site.ytlab.soccer_career'
            f'&hl={hl}&referrer=utm_source%3Dytlab.site%26utm_medium%3Dweb%26utm_campaign%3D{campaign}-{code}')
    return app, play


def badge_dimensions(path):
    if path.suffix == '.svg':
        box = ET.parse(path).getroot().attrib['viewBox']
        _, _, width, height = map(float, re.split(r'[\s,]+', box.strip()))
    else:
        data = path.read_bytes()
        if data[:8] != b'\x89PNG\r\n\x1a\n':
            raise ValueError(f'Not a PNG: {path}')
        width, height = struct.unpack('>II', data[16:24])
    return width, height


def badge(code, kind, assets, strings):
    file = f'img/badges/{"appstore" if kind == "app" else "gp"}-{code}.{ "svg" if kind == "app" else "png"}'
    width, height = badge_dimensions(SITE / file)
    # Integer HTML dimensions reserve space; CSS uses the exact intrinsic ratio.
    return (f'<img src="{assets}{file}" alt="{escape(strings[f"store.{kind}_alt"], quote=True)}" '
            f'width="{round(width * 52 / height)}" height="52">')


def switcher(code, codes, guide, label):
    links = []
    for other in codes:
        current = ' aria-current="true"' if code == other else ''
        links.append(f'<a href="{page_path(other, guide)}" lang="{LANGUAGES[other][0]}" '
                     f'dir="auto" data-lang="{other}"{current}>{LANGUAGES[other][3]}</a>')
    return (f'<nav class="wrap languages" id="languages" aria-label="{escape(label, quote=True)}">' + '\n'.join(links) + '</nav>\n'
            '<script>document.querySelectorAll(".languages [data-lang]").forEach(function (a) {\n'
            '  a.addEventListener("click", function () { try { localStorage.setItem("sc-lang", a.dataset.lang); } catch (e) {} });\n'
            '});</script>')


# The free kick on the main page is the game's own event e1 with its base odds
# (soccer-career content/scenes/00_core.yaml): weight, trust, goals, assists, scene.
KICK = (((4.6, 8, 1, 0, 'goal'), (1.8, 1, 0, 0, 'ready'), (3.6, -7, 0, 0, 'miss')),
        ((3.0, 7, 0, 1, 'goal'), (5.4, 2, 0, 0, 'ready'), (1.6, -5, 0, 0, 'miss')))
# Where each demo card plays out, and which age of the player steps in.
CARD_SCENES = {'awakening': ('pitch', 3), 'livingLegend': ('final', 6), 'timeless': ('medical', 5)}
LIFE_SIZES = {1: (100, 192), 2: (136, 202), 3: (159, 218), 4: (107, 228), 5: (123, 237), 6: (132, 304), 7: (149, 257)}
ELEVEN = (16, 5, 6, 3, 9, 7, 11, 10, 4, 1, 13)
PRIZES = ('leagueTitle', 'cupTitle', 'nationalTitle', 'topScorer', 'goldenGlove', 'youngPlayer', 'teamOfSeason', 'prize_world')
KIDS = {'guide': 'life3', 'goalkeeper': 'p16', 'awards': 'life6', 'positions': 'life5', 'offline': 'life2', 'web': 'life1'}


def app_terms(code):
    """Words taken from the game itself (tool/site_shots_test.dart in soccer-career)."""
    return json.loads((BUILD / 'app_terms.json').read_text())[code]


def card_summary(card):
    return re.sub(r'\s*·\s*', '، ' if re.search('[\u0600-\u06ff]', card['summary']) else ', ', card['summary'])


def hand_html(data, assets):
    cards = []
    for ident in data['firstHand']:
        card = data['cards'][ident]
        scene, life = CARD_SCENES[card['family']]
        w, h = LIFE_SIZES[life]
        cards.append(
            f'        <li><button class="gc" type="button" aria-pressed="false" data-id="{ident}">'
            f'<span class="sc" style="background-image:url({assets}img/home/{scene}.webp)">'
            f'<img class="pl" src="{assets}img/home/life{life}.webp" alt="" width="{w}" height="{h}" loading="lazy">'
            f'<span class="tile"><img src="{assets}img/cards/{card["family"]}.webp" alt="" width="52" height="52" loading="lazy"></span></span>'
            f'<span class="tx"><b>{escape(card["name"])}</b><span>{escape(card_summary(card))}</span></span></button></li>')
    return '\n'.join(cards)


def home_data(data, strings, terms):
    """What home.js needs to play the free kick and the card pick."""
    cards = {}
    for ident in data['firstHand']:
        card = data['cards'][ident]
        seasons = card['seasons']
        cards[ident] = {
            'name': card['name'], 'summary': card_summary(card), 'ovr': card['ovr'],
            'lines': [[line['label'], line['from'], line['to']] for line in card['lines']],
            'held': '' if card['lines'] else (strings['demo.held_seasons'].replace('{0}', str(seasons)) if seasons
                                              else strings['demo.held_condition'])}
    return {
        'kick': {'choices': [{'label': terms[f'ev.e1.c{c}.label'], 'outcomes': [
                    {'w': w, 'trust': trust, 'goals': goals, 'assists': assists, 'scene': scene,
                     'title': terms[f'ev.e1.c{c}.o{o}.title'], 'text': terms[f'ev.e1.c{c}.o{o}.blurb']}
                    for o, (w, trust, goals, assists, scene) in enumerate(KICK[c])]} for c in (0, 1)],
                 'my': strings['home.kick.my'], 'again': strings['home.kick.again'], 'go': strings['home.kick.go'],
                 'trust': terms['s.outcomecard.1'], 'goals': terms['s.race.goals'], 'assists': terms['s.race.assists']},
        'cards': cards, 'take': strings['home.cards.take'], 'retry': strings['home.cards.again']}


def ui_image(code, kind, assets, alt):
    width, height = webp_size(SITE / f'img/ui/{code}/{kind}.webp')
    return (f'<img src="{assets}img/ui/{code}/{kind}.webp" alt="{escape(alt, quote=True)}" '
            f'width="{width}" height="{height}" loading="lazy">')


def webp_size(path):
    data = path.read_bytes()
    if data[12:16] == b'VP8 ':
        return tuple(v & 0x3fff for v in struct.unpack('<HH', data[26:30]))
    if data[12:16] == b'VP8L':
        bits = int.from_bytes(data[21:25], 'little')
        return (bits & 0x3fff) + 1, (bits >> 14 & 0x3fff) + 1
    if data[12:16] == b'VP8X':
        return int.from_bytes(data[24:27], 'little') + 1, int.from_bytes(data[27:30], 'little') + 1
    raise ValueError(f'Not a WebP: {path}')


def faq_items(strings, code):
    """Question and answer pairs, on the page and in its FAQPage data."""
    pairs = [(strings['home.about.q'], strings['page.p.026'])]
    pairs += [(strings[f'page.dt.{n:03}'], strings[f'page.dd.{n + 7:03}']) for n in range(62, 69)]
    pairs = [(q, localize_paths(a, code)) for q, a in pairs]
    return pairs + [(escape(q['name']), escape(q['acceptedAnswer']['text'])) for q in extra_intro_faqs(strings)]


def store_row(code, assets, strings, guide=False):
    app, play = store_links(code, guide)
    return (f'<a href="{escape(app, quote=True)}" data-store="ios">{badge(code, "app", assets, strings)}</a>'
            f'<a href="{escape(play, quote=True)}" data-store="android">{badge(code, "play", assets, strings)}</a>'
            f'<a class="discord" href="https://discord.gg/xaZrNwmdMQ" rel="noopener"><img src="{assets}img/discord.svg" alt="" '
            f'width="22" height="22">{escape(strings["shared.discord.087"])}</a>')


DOCK_SCRIPT = '''<script>
  // Phones get one bottom button for their own store. No redirect: the page
  // stays what a search engine indexed. The main page shows it once its own
  // badges have scrolled away.
  (function () {
    var ua = navigator.userAgent || '';
    var c = document.documentElement.classList;
    if (/iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && 'ontouchend' in document)) c.add('is-ios');
    else if (/Android/i.test(ua)) c.add('is-android');
    var row = document.getElementById('get');
    if (row && window.IntersectionObserver) new IntersectionObserver(function (e) {
      c.toggle('past', !e[0].isIntersecting && e[0].boundingClientRect.top < 0);
    }).observe(row);
    else c.add('past');
  })();
</script>'''


PEAKS = (('winger', 26, 'p4'), ('striker', 27, 'p1'), ('midfielder', 28, 'p7'), ('defender', 29, 'p3'), ('keeper', 31, 'p16'))
POSITION_ORDER = ('striker', 'winger', 'midfielder', 'defender', 'keeper')
# A scene above each guide chapter, by section id.
GUIDE_SCENES = {'start': 'academy', 'growth': 'training', 'cards': 'final', 'minutes': 'pitch', 'transfer': 'office',
                'awards': 'hall', 'national': 'national', 'retire': 'tunnel'}


def peak_chart(text, assets):
    rows = ''.join(
        f'<li><img src="{assets}img/home/{who}.webp" alt="" width="32" height="46" loading="lazy">'
        f'<span>{escape(text["positions.pos." + key])}</span><i><u style="width:{(age - 20) * 8.6:.0f}%"></u></i>'
        f'<b>{escape(text["positions.peak"].replace("{0}", str(age)))}</b></li>' for key, age, who in PEAKS)
    return f'<ul class="peaks" aria-label="{escape(text["positions.th.peak"], quote=True)}">{rows}</ul>'


def play_href(code, assets):
    return f'{assets}play/?lang={"zh_Hant" if code == "zh-hant" else code}&amp;go=1'


def play_link(code, assets, label):
    """Opens the browser trial over the page (play.js); without JavaScript, in its own."""
    return f'<a class="play-btn" data-play="over" href="{play_href(code, assets)}">{label}</a>'


def play_stage(code, assets, label):
    """The browser trial on its own page: a poster that becomes the game."""
    return (f'<div class="screen"><a class="poster" data-play="here" href="{play_href(code, assets)}">'
            f'<img src="{assets}img/home/life1.webp" alt="" width="125" height="240"><span class="play-btn">{label}</span></a></div>')


def footer(code, codes, strings, assets, current, lines):
    app, play = store_links(code, current == 'guide')
    return f'''{topics_nav(code, strings, current)}
<footer>
  <div class="wrap">
''' + '\n'.join(f'    <p>{line}</p>' for line in lines) + f'''
  </div>
  {switcher(code, codes, True if current == 'guide' else current or False, strings['switcher.label'])}
</footer>

<div class="dock dock-ios"><a href="{escape(app, quote=True)}">{badge(code, 'app', assets, strings)}</a></div>
<div class="dock dock-android"><a href="{escape(play, quote=True)}">{badge(code, 'play', assets, strings)}</a></div>
''' + DOCK_SCRIPT


def localize_paths(value, code):
    """Rich translations may contain links; localize these as well as templates."""
    return (value.replace('/soccer-career/guide/', page_path(code, True))
            .replace('/soccer-career/#', page_path(code) + '#')
            .replace('href="/soccer-career/"', f'href="{page_path(code)}"')
            .replace('href="/football-career-privacy/"',
                     'href="/football-career-privacy/' + ('' if code == 'ko' else 'en/') + '"'))


def extra_intro_faqs(strings):
    return [q for node in strings['schema.page']['@graph'] if node.get('@type') == 'FAQPage'
            for q in node['mainEntity']]


def plain(value):
    return unescape(re.sub(r'<[^>]*>', '', value))


def store_shots(code):
    return json.loads((SITE / 'data/shots.json').read_text())[code]


def json_ld(strings, code, guide, image):
    schema = deepcopy(strings['schema.guide' if guide else 'schema.page'])
    app, play = store_links(code, guide)
    if not guide:
        names = ['Football Career Sim: Be a Pro', 'Football Career Sim', '축구선수 키우기',
                 '绿茵人生', '绿茵人生：足球员养成模拟', '綠茵人生', '綠茵人生：足球員養成模擬', '축키']
        for other in available_languages():
            localized = json.loads((BUILD / 'i18n' / f'{other}.json').read_text())
            for node in localized['schema.page']['@graph']:
                if 'MobileApplication' in node.get('@type', []):
                    names.append(node['name'])
        for node in schema['@graph']:
            if 'MobileApplication' in node.get('@type', []):
                node['alternateName'] = list(dict.fromkeys(node.get('alternateName', []) + names))
                node['alternateName'] = [name for name in node['alternateName'] if name != node['name']]
                node['installUrl'] = [app, play]
                node['sameAs'] = [app, play] + [url for url in node.get('sameAs', [])
                                              if not url.startswith(('https://apps.apple.com/', 'https://play.google.com/'))]
                node['sameAs'] += APP_PROFILES
                node['gamePlatform'] = list(dict.fromkeys(node.get('gamePlatform', []) + ['Web browser']))
                node['datePublished'] = RELEASED
                node['dateModified'] = LANDING_UPDATED
                node['screenshot'] = [f'{ORIGIN}/soccer-career/img/shots/{code}/{s["file"]}.webp' for s in store_shots(code)]
            elif node.get('@type') == 'Organization':
                node['sameAs'] = list(dict.fromkeys(node.get('sameAs', []) + ORG_PROFILES))
        faqs = [{'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}}
                for q, a in faq_items(strings, code)]
        schema['@graph'] = [node for node in schema['@graph'] if node.get('@type') != 'FAQPage']
        schema['@graph'].append({'@type': 'FAQPage', 'mainEntity': faqs})
    def visit(value):
        if isinstance(value, dict):
            result = {key: visit(item) for key, item in value.items()}
            if 'inLanguage' in result:
                result['inLanguage'] = LANGUAGES[code][0]
            return result
        if isinstance(value, list):
            return [visit(item) for item in value]
        if isinstance(value, str):
            if value == ORIGIN + '/soccer-career/guide/': return ORIGIN + page_path(code, True)
            if value == ORIGIN + '/soccer-career/': return ORIGIN + page_path(code)
            if value == ORIGIN + '/soccer-career/#app': return ORIGIN + page_path(code) + '#app'
            if value.startswith(ORIGIN + '/soccer-career/img/og-'): return image
            if value.startswith('https://apps.apple.com/'): return app
            if value.startswith('https://play.google.com/'): return play
        return value
    return script_json(visit(schema))


MONTHS = {
    'en': 'January February March April May June July August September October November December',
    'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre',
    'pt': 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro',
    'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre',
    'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember',
    'it': 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre',
    'id': 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember',
    'tr': 'Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık',
    'ar': 'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر',
}


def format_number(value, code):
    group = '\u202f' if code == 'fr' else '.' if code in ('es', 'pt', 'de', 'it', 'id', 'tr') else ','
    decimal = ',' if code in ('es', 'pt', 'fr', 'de', 'it', 'id', 'tr') else '.'
    whole, dot, fraction = f'{value:,}'.partition('.')
    return whole.replace(',', group) + (decimal + fraction if dot else '')


def format_date(value, code):
    d = date.fromisoformat(value)
    if code == 'ko': return f'{d.year}년 {d.month}월 {d.day}일'
    if code in ('ja', 'zh', 'zh-hant'): return f'{d.year}年{d.month}月{d.day}日'
    month = MONTHS[code].split()[d.month - 1]
    if code == 'en': return f'{month} {d.day}, {d.year}'
    if code in ('es', 'pt'): return f'{d.day} de {month} de {d.year}'
    if code == 'de': return f'{d.day}. {month} {d.year}'
    return f'{d.day} {month} {d.year}'


def fill_stats(value, stats, code):
    def replace(match):
        key = match[1]
        item = stats
        for part in key.split('.'):
            item = item[part]
        return format_date(item, code) if key == 'asOf' else format_number(item, code)
    result = re.sub(r'\{stat:([^{}]+)\}', replace, value)
    if '{stat:' in result: raise ValueError(f'Invalid stat placeholder: {value}')
    return result


def odds_words(code):
    odds = json.loads((BUILD / 'odds.json').read_text())[code]
    return {**odds, 'title': f'{odds["title"]} / {odds["reroll"]["title"]}', 'league': f'{odds["league"]} · {odds["reroll"]["title"]}'}


def reroll_odds(reroll, table, row, pct, code):
    ovr, types, outlook = reroll['ovr'], reroll['types'], reroll['outlook']
    span = lambda lo, hi: format_number(lo, code) + '–' + pct(hi) if lo != hi else pct(lo)
    body = f'<h2>{escape(reroll["title"])}</h2><p>{escape(reroll["what"])}</p><p>{escape(reroll["same"])}</p>'
    body += '<h3>OVR</h3>' + table((*ovr['modes'], '%'), [row(b['pro'], b['youth'], pct(b['pct'])) for b in ovr['bands']])
    body += f'<h3>{escape(types["title"])}</h3>' + table((types['title'], '%'), [row(t['what'], pct(t['pct'])) for t in types['rows']])
    body += f'<p>{escape(reroll["late"])}: {escape(types["late"])} {pct(100)}</p>'
    body += f'<h3>{escape(outlook["title"])}</h3>' + ''.join(
        table((p['what'], *outlook['grades']), [row(s['what'], *map(pct, s['pct'])) for s in p['styles']]) for p in outlook['positions'])
    # A late start has one growth type, so its outlook odds differ a little: each position's span over its styles.
    return body + table((reroll['late'], *outlook['grades']), [row(p['what'], *(span(lo, hi) for lo, hi in p['late'])) for p in outlook['positions']])


def render_odds(code, codes, strings):
    odds = odds_words(code)
    text = {k: localize_paths(v, code) for k, v in strings.items() if isinstance(v, str)}
    game, url = text['topics.home'], ORIGIN + page_path(code, ODDS)
    pct = lambda n: format_number(n, code) + ('٪' if code == 'ar' else '%')
    row = lambda *cells: '<tr><th scope="row">' + escape(cells[0]) + '</th>' + ''.join(f'<td>{escape(c)}</td>' for c in cells[1:]) + '</tr>'
    table = lambda heads, rows: f'<div class="table-scroll"><table class="table{" four" if len(heads) == 4 else ""}"><thead><tr>' + ''.join(f'<th scope="col">{escape(h)}</th>' for h in heads) + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'
    arrow = ' ← ' if code == 'ar' else ' → '
    floor, *rules = odds['rules']
    sections = ''.join('<section><div class="wrap prose">' + body + '</div></section>' for body in (
        f'<h2>{escape(odds["chance"])}</h2>' + table((odds['grade'], odds['chance'], 'OVR'), [row(s['from'] + arrow + s['to'], pct(s['pct']), ('\u200e+' if code == 'ar' else '+') + format_number(s['ovr'], code)) for s in odds['steps']]),
        f'<h2>{escape(odds["fail"])}</h2>' + table((odds['grade'], '%'), [row(d['what'], pct(d['pct'])) for d in odds['drops']]) + f'<p>{escape(floor)}</p>',
        '<ul>' + ''.join(f'<li>{escape(r)}</li>' for r in rules) + '</ul>',
        reroll_odds(odds['reroll'], table, row, pct, code)))
    desc = f'{game} · {odds["league"]}: ' + ', '.join(s['from'] + arrow + s['to'] + ' ' + pct(s['pct']) for s in odds['steps'])
    graph = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': name, 'item': link} for i, (name, link) in enumerate([('YT Lab', ORIGIN + '/'), (game, ORIGIN + page_path(code)), (odds['title'], url)], 1)]},
        {'@type': 'WebPage', '@id': url, 'url': url, 'name': odds['title'], 'inLanguage': LANGUAGES[code][0], 'dateModified': ODDS_SINCE, 'publisher': {'@id': ORIGIN + '/#org'}}]}
    kid_w, kid_h = LIFE_SIZES[4]
    values = {**text, **dict(lang=LANGUAGES[code][0], dir='rtl' if code == 'ar' else 'ltr', endonym=LANGUAGES[code][3], close=escape(app_terms(code)['account.close'], quote=True), head_face=head_face(code, '../../'), store_row=store_row(code, '../../', strings), kid='life4', kid_w=str(kid_w), kid_h=str(kid_h), footer=footer(code, codes, strings, '../../', ODDS, [text['page.p.051'], text['guide.p.150']]), assets='../../', intro_path=page_path(code), guide_path=page_path(code, True), canonical=url, og_locale=LANGUAGES[code][2], og_image=ORIGIN + '/soccer-career/img/og-podium.jpg', og_width='1280', og_height='720', title=escape(f'{odds["title"]} - {game}'), desc=escape(desc, quote=True), h1=escape(odds['title']), lede=escape(f'{game} · {odds["league"]}'), byline=escape(format_date(ODDS_SINCE, code)), home=escape(game), sections=sections, cta=escape(text['topics.cta']), json_ld=script_json(graph), hreflang='\n'.join(f'<link rel="alternate" hreflang="{lang}" href="{link}">' for lang, link in alternates(codes, ODDS).items()), play='', band_class='')}
    page = (BUILD / 'topic.html').read_text()
    faq = '<section><div class="wrap prose"><h2>{{faq_heading}}</h2>{{faq}}</div></section>\n'
    if faq not in page: raise ValueError('topic.html changed its FAQ section')
    result = TOKEN.sub(lambda m: values[m[1]], page.replace(faq, ''))
    if '{{' in result or '{0}' in result: raise ValueError(f'Unresolved odds placeholder: {code}')
    return result


def topics_nav(code, strings, current):
    # Every page but the main one links back to it first ("소개").
    links = [] if current is None else [f'<li><a href="../">{escape(strings["page.a.085"])}</a></li>']
    for slug in ('guide',) + TOPICS:
        if slug == current: continue
        # All pages are one level below the language directory except the main page.
        prefix = '' if current is None else '../'
        links.append(f'<li><a href="{prefix}{slug}/">{escape(strings["topics.nav." + slug])}</a></li>')
    if current != ODDS:
        links.append(f'<li><a href="{"" if current is None else "../"}{ODDS}/">{escape(odds_words(code)["title"])}</a></li>')
    return '<nav class="topics-nav"><h2>' + escape(strings['topics.more']) + '</h2><ul>' + ''.join(links) + '</ul></nav>'


def render_topic(code, codes, strings, slug, stats):
    text = {k: fill_stats(localize_paths(v, code), stats, code) for k, v in strings.items() if isinstance(v, str)}
    sections = []
    for n in range(1, 100):
        base = f'{slug}.s{n}.'
        if base + 'h2' not in text: break
        body = [f'<h2>{text[base + "h2"]}</h2>']
        if slug == 'positions' and n == 1:
            heads = ''.join(f'<th scope="col">{escape(text["positions.th." + k])}</th>' for k in ('pos', 'peak', 'seasons', 'age', 'record'))
            rows = []
            for pos, peak, fields in [('striker', 27, ('goals',)), ('winger', 26, ('goals', 'assists')), ('midfielder', 28, ('assists',)), ('defender', 29, ('cs',)), ('keeper', 31, ('cs',))]:
                fmt = lambda key, v: escape(text[key].replace('{0}', format_number(v, code)))
                record = ' + '.join(fmt('positions.rec.' + f, stats[pos][f]) for f in fields)
                rows.append(f'<tr><th scope="row">{escape(text["positions.pos." + pos])}</th><td>{fmt("positions.peak", peak)}</td><td>{format_number(stats[pos]["seasons"], code)}</td><td>{fmt("positions.age", stats[pos]["age"])}</td><td>{record}</td></tr>')
            body.append('<div class="table-scroll"><table class="table"><thead><tr>' + heads + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')
        listed = {('goalkeeper', 4): 'tiles', ('awards', 2): 'doors', ('awards', 4): 'steps',
                  ('offline', 1): 'yes', ('offline', 2): 'no', ('web', 1): 'yes', ('web', 2): 'no'}.get((slug, n), '')
        if (slug, n) in (('goalkeeper', 1), ('positions', 7)): body.append(peak_chart(text, '../../'))
        if slug == 'positions' and 2 <= n <= 6:
            who = {key: pic for key, _, pic in PEAKS}[POSITION_ORDER[n - 2]]
            body.insert(0, f'<img class="who-img" src="../../img/home/{who}.webp" alt="" width="76" height="106" loading="lazy">')
        icons = iter(('nationalTitle', 'leagueTitle', 'topScorer') if listed == 'doors' else ())
        in_list = False
        for key, value in text.items():
            if not key.startswith(base): continue
            part = key[len(base):]
            if re.fullmatch(r'li\d+', part):
                if not in_list: body.append(f'<ul class="{listed}">' if listed else '<ul>'); in_list = True
                icon = next(icons, None)
                body.append('<li>' + (f'<img src="../../img/home/t_{icon}.webp" alt="" width="72" height="72" loading="lazy">' if icon else '') + value + '</li>')
            elif re.fullmatch(r'p\d+', part):
                if in_list: body.append('</ul>'); in_list = False
                body.append('<p>' + value + '</p>')
        if in_list: body.append('</ul>')
        shape = ' class="person"' if slug == 'positions' and 2 <= n <= 6 else ''
        sections.append(f'<section{shape}><div class="wrap prose">' + ''.join(body) + '</div></section>')
    faqs = []
    for n in range(1, 100):
        q, a = f'{slug}.faq{n}.q', f'{slug}.faq{n}.a'
        if q not in text: break
        faqs.append((text[q], text[a]))
    url = ORIGIN + page_path(code, slug)
    plain = lambda s: re.sub(r'<[^>]*>', '', s)
    graph = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': name, 'item': link} for i, (name, link) in enumerate([('YT Lab', ORIGIN + '/'), (text['topics.home'], ORIGIN + page_path(code)), (text[slug + '.h1'], url)], 1)]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in faqs]},
        {'@type': 'Article', 'headline': plain(text[slug + '.h1']), 'inLanguage': LANGUAGES[code][0], 'datePublished': TOPICS_PUBLISHED, 'dateModified': max(stats['asOf'], PAGES_UPDATED), 'image': ORIGIN + '/soccer-career/img/og-podium.jpg', 'mainEntityOfPage': url, 'author': {'@id': ORIGIN + '/#org'}, 'publisher': {'@id': ORIGIN + '/#org'}}]}
    if slug == 'web':
        # The page is the game: opened in place, free, nothing to install.
        graph['@graph'].append({'@type': ['VideoGame', 'WebApplication'], '@id': url + '#trial', 'name': plain(text['topics.home']),
                                'url': url, 'description': plain(text['web.desc']), 'inLanguage': LANGUAGES[code][0],
                                'applicationCategory': 'GameApplication', 'gamePlatform': ['Web browser'], 'operatingSystem': 'Any',
                                'playMode': 'https://schema.org/SinglePlayer', 'isAccessibleForFree': True,
                                'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'KRW' if code == 'ko' else 'USD'},
                                'image': ORIGIN + '/soccer-career/img/og-podium.jpg', 'publisher': {'@id': ORIGIN + '/#org'}})
    kid = KIDS[slug]
    kid_w, kid_h = LIFE_SIZES[int(kid[4:])] if kid.startswith('life') else (126, 176)
    values = dict(lang=LANGUAGES[code][0], dir='rtl' if code == 'ar' else 'ltr', endonym=LANGUAGES[code][3], close=escape(app_terms(code)['account.close'], quote=True), head_face=head_face(code, '../../'), store_row=store_row(code, '../../', strings), kid=kid, kid_w=str(kid_w), kid_h=str(kid_h), footer=footer(code, codes, strings, '../../', slug, [text['page.p.051'], text['guide.p.150']]), assets='../../', intro_path=page_path(code), guide_path=page_path(code, True), canonical=url, og_locale=LANGUAGES[code][2], og_image=ORIGIN + '/soccer-career/img/og-podium.jpg', og_width='1280', og_height='720', title=escape(text[slug + '.title']), desc=escape(text[slug + '.desc'], quote=True), h1=escape(text[slug + '.h1']), lede=text[slug + '.lede'], byline=text['topics.byline'], home=escape(text['topics.home']), sections=''.join(sections), faq_heading=escape(text['topics.faq']), faq=''.join('<h3>' + q + '</h3><p>' + a + '</p>' for q, a in faqs), cta=escape(text['topics.cta']), json_ld=script_json(graph), hreflang='\n'.join(f'<link rel="alternate" hreflang="{lang}" href="{link}">' for lang, link in alternates(codes, slug).items()), play=('<p class="play-cta">' + play_link(code, '../../', escape(text['web.play'])) + '<span>' + escape(text['web.play.note']) + '</span></p>' + play_stage(code, '../../', escape(text['web.play']))) if slug == 'web' else '', band_class=' playing' if slug == 'web' else '')
    for k, v in text.items():
        if k not in values:
            values[k] = v
    result = TOKEN.sub(lambda m: values[m[1]], (BUILD / 'topic.html').read_text())
    if '{{' in result or '{stat:' in result or '{0}' in result: raise ValueError(f'Unresolved topic placeholder: {code}/{slug}')
    return result


def font_head(code, assets):
    # Korean pulls ~20 jsDelivr subset files (540 KB); subset_font.py cuts that to one.
    if code == 'ko':
        url = f'{assets}img/fonts/ytlab-sans-ko.woff2'
        return (f'<link rel="preload" as="font" type="font/woff2" href="{url}" crossorigin>\n'
                '<style>@font-face{font-family:"YT Lab Sans KO";font-weight:45 920;'
                f'font-display:swap;src:url({url}) format("woff2")}}'
                'html:root{--sans:"YT Lab Sans KO",-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}</style>')
    return (f'<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>\n'
            f'<link rel="preload" as="style" href="{PRETENDARD}" onload="this.onload=null;this.rel=\'stylesheet\'">\n'
            f'<noscript><link rel="stylesheet" href="{PRETENDARD}"></noscript>')


def head_face(code, assets):
    url = f'{assets}img/fonts/head-{code}.woff2'
    return (f'<link rel="preload" as="font" type="font/woff2" href="{url}" crossorigin>\n'
            f'<style>@font-face{{font-family:"YT Lab Head";font-display:swap;src:url({url}) format("woff2")}}</style>')


def render_page(code, codes, strings, guide=False):
    assets = '../../' if guide else '../'
    og = 'og-guide.jpg' if guide and code == 'ko' else 'og-podium.jpg'
    image = ORIGIN + '/soccer-career/img/' + og
    current = 'guide' if guide else None
    values = {k: localize_paths(v, code) for k, v in strings.items() if isinstance(v, str)}
    lines = ([values['page.p.051'], values['guide.p.150']] if guide else
             [values['page.p.051'] + ' ' + values['page.p.029'],
              values['page.p.052'] + ' · <a href="/press/football-career/" lang="en">Press kit</a>', values['page.p.053']])
    values.update(lang=LANGUAGES[code][0], dir='rtl' if code == 'ar' else 'ltr', endonym=LANGUAGES[code][3], close=escape(app_terms(code)['account.close'], quote=True),
                  canonical=ORIGIN + page_path(code, guide), assets=assets,
                  intro_path=page_path(code), guide_path=page_path(code, True),
                  og_locale=LANGUAGES[code][2], og_image=image,
                  og_width='1200' if og == 'og-guide.jpg' else '1280',
                  og_height='630' if og == 'og-guide.jpg' else '720',
                  head_face=head_face(code, assets),
                  store_row=store_row(code, assets, strings, guide),
                  play_link=play_link(code, assets, escape(strings['web.play'])),
                  **{f'type.{key}': escape(app_terms(code)[f'growth.type.{key}.line'])
                     for key in ('early', 'steady', 'late', 'volatile', 'prodigy', 'evergreen')},
                  **{f'scene_{key}': f'<img class="plate" src="{assets}img/home/{name}.webp" alt="" width="780" height="360" loading="lazy">' for key, name in GUIDE_SCENES.items()},
                  json_ld=json_ld(strings, code, guide, image),
                  footer=footer(code, codes, strings, assets, current, lines),
                  hreflang='\n'.join(f'<link rel="alternate" hreflang="{lang}" href="{url}">'
                                     for lang, url in alternates(codes, guide).items()))
    if guide:
        w, h = LIFE_SIZES[int(KIDS['guide'][4:])]
        values.update(kid=KIDS['guide'], kid_w=str(w), kid_h=str(h))
    else:
        data = json.loads((SITE / 'data' / f'cards-{code}.json').read_text())
        terms = app_terms(code)
        who = strings['home.cards.who']
        for key, value in (('age', data['player']['age']), ('position', data['player']['position']),
                           ('grade', data['ui']['gc.' + data['firstRarity']])):
            who = who.replace('{' + key + '}', str(value))
        star = strings['home.star']
        values.update({'term.' + key: escape(terms[name]) for key, name in (
                          ('tag', 'ev.e1.tag'), ('title', 'ev.e1.title'), ('sit', 'ev.e1.sit'), ('c0', 'ev.e1.c0.label'),
                          ('c1', 'ev.e1.c1.label'), ('good', 'tone.good'), ('world', 'prize.world'))},
                      font_head=font_head(code, assets), cards_who=escape(who), cards_ovr=str(data['player']['ovr']),
                      hand=hand_html(data, assets), demo_select=escape(data['ui']['gc.select']),
                      offers_img=ui_image(code, 'offers', assets, strings['home.summer.alt']),
                      retired_img=ui_image(code, 'retired', assets, strings['home.club.alt'].replace('{name}', star)),
                      eleven=''.join(f'<figure class="f{n}' + (' me' if n == 1 else '') + f'"><img src="{assets}img/home/p{n}.webp" alt="" loading="lazy">'
                                     + (f'<figcaption>{escape(star)}</figcaption>' if n == 1 else '') + '</figure>' for n in ELEVEN),
                      prizes=''.join(f'<li><img src="{assets}img/home/t_{name}.webp" alt="" width="96" height="96" loading="lazy">'
                                     + escape(terms['prize.world' if name == 'prize_world' else 'honour.' + name]) + '</li>' for name in PRIZES),
                      faq=''.join(f'<div><dt>{q}</dt><dd>{a}</dd></div>' for q, a in faq_items(strings, code)),
                      home_data=script_json(home_data(data, strings, terms)))
    template = (BUILD / ('guide.html' if guide else 'page.html')).read_text()
    def substitute(match):
        value = values[match[1]]
        # A shared string can appear in both a heading and a meta attribute.
        prefix = template[:match.start()]
        if match[1] in strings and prefix.rfind('<') > prefix.rfind('>'):
            return escape(value, quote=True)
        return value
    result = TOKEN.sub(substitute, template)
    # The H1's second line is a block span; a space keeps the heading's text
    # from running together for crawlers ("…키우기카드").
    result = re.sub(r'(?<=\S)<span class="second">', ' <span class="second">', result)
    if '{{' in result or '}}' in result:
        raise ValueError(f'Unresolved placeholder in {code}, guide={guide}')
    return result


def router(codes, guide=False):
    links = '\n'.join(f'<li><a href="{page_path(code, guide)}" lang="{LANGUAGES[code][0]}" dir="auto">'
                      f'{LANGUAGES[code][3]}</a></li>' for code in codes)
    suffix = 'guide/' if guide else ''
    # Only available translations are valid targets, even for saved preferences.
    return '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, follow">
<title>YT Lab</title>
</head>
<body>
<ul>''' + links + '''</ul>
<script>
(function () {
  var available = ''' + json.dumps(codes) + ''';
  if (!available.length) return;
  var language;
  try { language = localStorage.getItem('sc-lang'); } catch (e) {}
  if (available.indexOf(language) < 0) {
    language = (navigator.languages || [navigator.language || '']).map(function (locale) {
      locale = locale.toLowerCase();
      if (/^zh-(tw|hk|mo|hant)(-|$)/.test(locale)) return 'zh-hant';
      return locale.split('-')[0];
    }).find(function (code) { return available.indexOf(code) >= 0; });
  }
  if (!language) language = available.indexOf('en') >= 0 ? 'en' : available[0];
  location.replace('/soccer-career/' + language + '/''' + suffix + "' + location.search + location.hash);" + '''
})();
</script>
</body>
</html>
'''


def lastmod(code, kind):
    if not kind: return LANDING_UPDATED
    if kind is True:
        strings = json.loads((BUILD / 'i18n' / f'{code}.json').read_text())
        return max(strings['schema.guide']['@graph'][0]['dateModified'], PAGES_UPDATED)
    if kind == ODDS: return ODDS_SINCE
    return max(json.loads((SITE / 'data' / 'stats.json').read_text())['asOf'], PAGES_UPDATED)


def sitemap(codes):
    ET.register_namespace('', SM)
    ET.register_namespace('xhtml', XHTML)
    path = ROOT / 'sitemap.xml'
    root = ET.parse(path).getroot()
    for entry in list(root):
        loc = entry.find(f'{{{SM}}}loc')
        if loc is not None and (loc.text or '').startswith(ORIGIN + '/soccer-career/'):
            root.remove(entry)
    for code in codes:
        for guide in PAGES:
            entry = ET.SubElement(root, f'{{{SM}}}url')
            ET.SubElement(entry, f'{{{SM}}}loc').text = ORIGIN + page_path(code, guide)
            ET.SubElement(entry, f'{{{SM}}}lastmod').text = lastmod(code, guide)
            for lang, url in alternates(codes, guide).items():
                ET.SubElement(entry, f'{{{XHTML}}}link', rel='alternate', hreflang=lang, href=url)
    ET.indent(root, space='  ')
    return ET.tostring(root, encoding='unicode', xml_declaration=True) + '\n'


def main():
    codes = available_languages()
    reference = json.loads((BUILD / 'i18n' / f'{codes[0]}.json').read_text()) if codes else {}
    outputs = {}
    stats = json.loads((SITE / 'data' / 'stats.json').read_text())
    for code in codes:
        strings = json.loads((BUILD / 'i18n' / f'{code}.json').read_text())
        if set(strings) != set(reference):
            raise ValueError(f'{code}: translation keys differ: {set(strings) ^ set(reference)}')
        for guide in (False, True):
            path = ROOT / page_path(code, guide).lstrip('/') / 'index.html'
            outputs[path] = render_page(code, codes, strings, guide)
        for slug in TOPICS:
            path = ROOT / page_path(code, slug).lstrip('/') / 'index.html'
            outputs[path] = render_topic(code, codes, strings, slug, stats)
        outputs[ROOT / page_path(code, ODDS).lstrip('/') / 'index.html'] = render_odds(code, codes, strings)
    outputs[SITE / 'index.html'] = router(codes)
    outputs[SITE / 'guide/index.html'] = router(codes, True)
    outputs[ROOT / 'sitemap.xml'] = sitemap(codes)
    # Render and validate every input before touching any published file.
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
    print(f'Built {len(codes) * len(PAGES)} language pages ({", ".join(codes) or "none"}), 2 routers and sitemap.xml')


if __name__ == '__main__':
    main()

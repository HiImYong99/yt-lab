# Soccer Career static pages

Run from the repository root (Python 3.9+, standard library only):

```sh
python3 soccer-career/_build/build.py
python3 soccer-career/_build/check.py
```

`page.html` and `guide.html` preserve the original page structure. Edit copy in
`i18n/<code>.json`, then rebuild. Keys are shared between locales; values can
include inline HTML. Preserve links, classes, placeholders such as `{0}`, and
all factual numbers. `schema.page` and `schema.guide` contain localized JSON-LD;
the builder supplies canonical URLs, store URLs, images and `inLanguage`.
Do not edit generated language pages or the two root routers directly.

To add a language, provide its complete translation JSON with the same keys,
`data/cards-<code>.json`, and both localized badges. All thirteen language codes,
endonyms and metadata mappings are already configured. The build never falls
back to Korean copy for a missing translation. It fails on incomplete inputs
before writing output. Missing translation files are omitted from routers,
hreflang, sitemap and switchers. With no English file, `x-default` is omitted
and the router's last fallback is the first available language; with no
translations, routers display an empty list without redirecting. Old files
are not deleted, including previously generated languages no longer enabled.

The main page (redesigned 2026-12-16) is one career from left to right. Its
new copy lives under `home.*`; older `page.*` keys are still used where the
words did not change. Words that exist in the game (the free-kick event, award
names, outcome labels, stat names) are not translated here: they come from
`app_terms.json`, exported from the app's own strings. The two app captures in
`img/ui/<code>/` (summer offers, retirement card) come from the same export
test. The three Growth Cards are the `firstHand` of `data/cards-<code>.json`.
`home.js` runs the free kick and the card pick from the `#home-data` JSON.
Pixel scenes and players are in `img/home/`. Other shared assets use paths
relative to each generated page. `export_shots.py` refreshes the store set that
JSON-LD lists as screenshots. Non-Korean privacy links use the existing English
privacy page.

`odds/` in each language is the enhancement odds table and what a reroll
ticket can give (starting OVR, growth type, growth outlook). Its words and figures are
`odds.json`, written by the app (`SITE=<this directory's parent> flutter test
tool/site_odds_test.dart` in soccer-career); after a change there, export, bump
`ODDS_SINCE`, rebuild and run `head_fonts.py`.

Never write 벤치에서 발롱까지 anywhere: it is another studio's game title
(owner, 2026-12-16). `check.py` fails on it.

`legacy/` is the untouched Korean source captured before routing was added.
`check.py` compares both Korean pages against it, excluding only the new
language switcher and non-visible script/style contents, and normalizing
whitespace. It also checks every local HTML/CSS resource reference, JSON-LD,
canonical/hreflang reciprocity, sitemap, badges and partial-language builds.
The thirteen-locale smoke checks use an in-memory copy fixture for infrastructure
validation; they do not write or claim completed translations.

Optional browser check (requires an existing Playwright installation and a
local HTTP server serving the repository root):

```sh
SITE_URL=http://127.0.0.1:8765 node soccer-career/_build/browser-check.cjs
```

Set `PLAYWRIGHT_MODULE` to the module's path if it is not on Node's module
search path, `PW_CHANNEL=chrome` to use the installed Chrome, and
`QA_SCREENSHOTS=<dir>` to save every page. It opens all languages at phone and
desktop widths, looks for overflow, and plays the free kick and the card pick.
The build and standard checker do not require Node or Playwright.

## Heading fonts

Headings use one display face per script (검은고딕, Dela Gothic One, Noto Sans
Black, Lalezar, Barlow Condensed), cut to the characters the pages use. After
changing a heading, build, run `_build/head_fonts.py` (needs `fonttools` and
`brotli`), then `check.py`.

## Korean font

The Korean main page loads one self-hosted Pretendard subset instead of about
twenty jsDelivr files. After changing Korean main-page copy or `cards-ko.json`,
run `_build/subset_font.py` (needs `fonttools` and `brotli`); `check.py` fails
when the page uses a Hangul syllable the font lacks. When main-page copy
changes on purpose, also bump `LANDING_UPDATED` in `build.py` and copy the
generated `ko/index.html` over `legacy/index.html`.

## Topic pages (programmatic SEO)

`topic.html` renders `/<code>/{goalkeeper,awards,positions,offline}/` from the
`topics.*` and `<slug>.*` keys. Numbers come from `data/stats.json`
(`{stat:keeper.seasons}` placeholders), a snapshot of finished careers in the
live ranking database. Refresh it now and then, rebuild, push, then ping
search engines:

```sh
python3 soccer-career/_build/stats.py ~/Desktop/soccer-career/server
python3 soccer-career/_build/build.py && python3 soccer-career/_build/check.py
python3 soccer-career/_build/indexnow.py   # IndexNow + Naver, after the push is live
```

## Browser trial (`/soccer-career/play/`)

A Flutter web build of the app with `WEB_TRIAL=true` (first five seasons,
no purchases/ads/server, store buttons at the end). `/<code>/web/` opens it in
place and every page's yellow button opens it over the page (`play.js`), with
`?lang=<code>&go=1`: that language, straight into creation. Rebuild it from a
worktree of its own at the tag the stores serve, then rebuild the pages:

```sh
PYTHON=<venv with fonttools and Pillow> soccer-career/_build/play.sh ~/worktrees/soccer-career/web-trial
python3 soccer-career/_build/build.py && python3 soccer-career/_build/check.py
```

`trial_slim.py` keeps the first download near 6 MB (15 MB without it): the
words of one language instead of twelve (`play/l10n/<code>.json`, written from
the app's own tables), fonts cut to the characters used, pictures as WebP, no
music. It edits the app checkout while it builds and puts the files back.
`play.html` is the loading screen.

## Traditional Chinese

`zh` is Simplified Chinese (`zh-Hans`); `zh-hant` serves Taiwan, Hong Kong and
Macau (`zh-Hant`, with `zh-TW` and `zh-HK` hreflang aliases). To update it after
editing Simplified Chinese copy or data:

```sh
python3 -m pip install opencc-python-reimplemented
python3 soccer-career/_build/hant.py
python3 soccer-career/_build/build.py && python3 soccer-career/_build/check.py
```

`hant.py` converts JSON values with OpenCC `s2twp`, then applies the ordered
terminology fixes in `FIXES`. It regenerates `i18n/zh-hant.json` and every
`data/*-zh.json` counterpart, and adds the three Traditional intro FAQs.
Do not hand-edit these generated inputs. Intro FAQ JSON-LD uses the same copy
as the visible FAQ; other locale names are supplied by the builder.

Optional screenshot refresh (requires Pillow):

```sh
python3 -m pip install Pillow
python3 soccer-career/_build/hant.py --screenshots
```

This queries Apple with `country=tw&lang=zh_tw`. Only a complete Traditional
screenshot set is saved to `img/shots/zh-hant/`; empty or English fallback
results use the existing `img/shots/zh/` set. The regular build is offline and
uses the available local set. Traditional store badges come from Apple's
`https://tools.applemediaservices.com/api/badges/download-on-the-app-store/black/zh-tw?size=250x83` and Google Play's
`zh-tw_badge_web_generic.png` official badge assets.

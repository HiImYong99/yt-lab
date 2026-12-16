#!/usr/bin/env python3
"""Make the browser trial light: one language's words instead of twelve.

play.sh calls this around `flutter build web`; nothing it does to the app
checkout stays there.

    trial_slim.py patch <app>     strings.dart reads its tables from l10n/<code>.json
    trial_slim.py restore <app>   put the app's files back
    trial_slim.py finish <app> <play dir>   words, fonts and pictures into the output

The words come from the app's own joined tables (L.tables), written out by a
throwaway test before the patch, so the trial can never say something the app
does not. Needs fonttools and Pillow for `finish`.
"""
import io, json, re, shutil, subprocess, sys
from pathlib import Path

TEST = 'test/zz_trial_text_test.dart'
TEXT = 'lib/l10n/web_text.dart'
# The last two hold an icon that only needs `const` for the icon font to be cut down.
PATCHED = ('lib/l10n/strings.dart', 'lib/main.dart', 'lib/ui/widgets/owner_adornment.dart', 'lib/ui/widgets/player_avatar.dart')

DUMP = '''import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:soccer_career/l10n/strings.dart';

void main() => test('write the joined tables', () {
  final out = Directory('build/trial_text')..createSync(recursive: true);
  final tables = L.tables;
  final hant = <String, String>{};
  L.use('zh_Hant');
  for (final key in tables['zh']!.keys) { hant[key] = L.t(key); }
  // Crests and staging clubs keep their Latin letters in every language.
  final latin = {for (final e in tables['en']!.entries) if (e.key.startsWith('club.') || e.key.startsWith('late.')) e.key: e.value};
  for (final e in {...tables, 'zh_Hant': hant}.entries) {
    File('${out.path}/${e.key}.json').writeAsStringSync(jsonEncode({'text': e.value, if (e.key != 'en') 'en': latin}));
  }
});
'''

LOADER = '''import 'dart:convert';
import 'package:http/http.dart' as http;

/// The browser trial's words, fetched for one language (yt-lab _build/trial_slim.py).
class WebText {
  static final tables = <String, Map<String, String>>{};

  static Future<void> load(String choice) async {
    final code = choice.startsWith('en') ? 'en' : choice;
    for (var tries = 0; ; tries++) {
      try {
        final r = await http.get(Uri.base.resolve('l10n/$code.json'));
        if (r.statusCode != 200) throw StateError('l10n $code ${r.statusCode}');
        final data = jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, dynamic>;
        tables[code] = Map<String, String>.from(data['text'] as Map);
        if (data['en'] case final Map latin) tables['en'] = Map<String, String>.from(latin);
        return;
      } catch (_) {
        if (tries >= 3) rethrow;
        await Future<void>.delayed(Duration(milliseconds: 400 << tries));
      }
    }
  }
}
'''


def once(text, old, new):
    if text.count(old) != 1:
        sys.exit(f'trial_slim: expected one match, found {text.count(old)}: {old[:80]}')
    return text.replace(old, new)


def patch(app):
    (app / TEST).write_text(DUMP)
    subprocess.run(['flutter', 'test', TEST], cwd=app, check=True, stdout=subprocess.DEVNULL)
    (app / TEST).unlink()
    for name in PATCHED:
        shutil.copy(app / name, app / (name + '.trial-orig'))
    (app / TEXT).write_text(LOADER)
    p = app / PATCHED[0]
    t = p.read_text()
    # Drop the joined maps; what only they used is then left out of the build.
    t, n = re.subn(r'static final _tables = <String, Map<String, String>>\{.*?\n  \};', 'static final _tables = WebText.tables;', t, flags=re.S)
    t, m = re.subn(r'static final _progress = \{for \(final code in supported\).*?\}\};', 'static const _progress = <String, Map<String, String>>{};', t, flags=re.S)
    if (n, m) != (1, 1):
        sys.exit(f'trial_slim: tables not found {n, m}')
    t = once(t, '_progress[_code]?[key] ?? _tables[_code]?[key];', "_tables[hant ? 'zh_Hant' : _code]?[key];")
    t, n = re.subn(r'    if \(hant\) \{\n      return zhHantStrings\[value\].*?\n    \}\n', '    if (hant) return value;\n', t, count=1, flags=re.S)
    if n != 1:
        sys.exit('trial_slim: hant branch not found')
    first = t.index("import '")
    p.write_text(t[:first] + "import 'web_text.dart';\n" + t[first:])
    p = app / PATCHED[1]
    t = p.read_text()
    t = once(t, "  if (kWebTrial) L.use(kTrialQuery['lang'] ?? '');\n", "  if (kWebTrial) L.use(kTrialQuery['lang'] ?? '');\n  await WebText.load(L.choice);\n")
    first = t.index("import '")
    p.write_text(t[:first] + "import 'l10n/web_text.dart';\n" + t[first:])

    for name in PATCHED[2:]:
        p = app / name
        p.write_text(re.sub(r'(?<!const )IconData\(0x', 'const IconData(0x', p.read_text()))


def restore(app):
    for name in PATCHED:
        saved = app / (name + '.trial-orig')
        if saved.exists():
            saved.replace(app / name)
    for name in (TEXT, TEST):
        (app / name).unlink(missing_ok=True)


def finish(app, play):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from PIL import Image
    words = play / 'l10n'
    shutil.rmtree(words, ignore_errors=True)
    shutil.copytree(app / 'build/trial_text', words)
    text = ''.join(f.read_text() for f in words.glob('*.json'))
    # The 2,350 everyday syllables too, for names people type.
    chars = set(text) | {bytes((a, b)).decode('euc-kr') for a in range(0xB0, 0xC9) for b in range(0xA1, 0xFF)}
    chars |= {chr(c) for c in range(0x20, 0x180)}
    manifest = play / 'assets/FontManifest.json'
    fonts = json.loads(manifest.read_text())
    for family in fonts:
        for entry in family['fonts']:
            path = play / 'assets' / entry['asset']
            if 'Pretendard' in path.name:
                font = TTFont(path)
                cutter = subset.Subsetter(subset.Options(layout_features=['*'], notdef_outline=True))
                cutter.populate(text=''.join(chars))
                cutter.subset(font)
                font.save(path)
    # Arabic falls back to the same Noto face from Google when a page needs it.
    fonts = [f for f in fonts if 'Arabic' not in f['family']]
    manifest.write_text(json.dumps(fonts))
    for path in (play / 'assets').rglob('NotoSansArabic*'):
        path.unlink()
    # The trial never starts the music.
    shutil.rmtree(play / 'assets/assets/sound/music', ignore_errors=True)
    saved = 0
    for path in (play / 'assets').rglob('*.png'):
        size = path.stat().st_size
        if size < 30_000:
            continue
        # Flutter reads the picture by its bytes, not its name.
        out = io.BytesIO()
        with Image.open(path) as im:
            im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').save(out, 'WEBP', quality=88, method=6)
        if out.tell() < size * .8:
            path.write_bytes(out.getvalue())
            saved += size - out.tell()
    print(f'pictures: {saved / 1e6:.1f} MB smaller')


if __name__ == '__main__':
    command, app, *rest = sys.argv[1:]
    app = Path(app).resolve()
    {'patch': lambda: patch(app), 'restore': lambda: restore(app), 'finish': lambda: finish(app, Path(rest[0]).resolve())}[command]()

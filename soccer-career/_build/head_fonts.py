#!/usr/bin/env python3
"""Rebuild img/fonts/head-<code>.woff2: each language's heading face, cut down to
the characters its generated pages set in it.

Run after build.py whenever heading copy changes, then run check.py (it fails on
a heading character the font lacks). Needs fonttools + brotli and network access.
All faces are OFL from google/fonts; the subsets are renamed because some carry a
Reserved Font Name. Sources and licence: img/fonts/LICENSE-head.txt.
"""
import sys, urllib.request
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

sys.dont_write_bytecode = True
import build
from check import heading_text

CACHE = Path.home() / '.cache/ytlab-head-fonts'
OFL = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FACES = {
    'ko': 'blackhansans/BlackHanSans-Regular.ttf',
    'ja': 'delagothicone/DelaGothicOne-Regular.ttf',
    'zh': 'notosanssc/NotoSansSC%5Bwght%5D.ttf',
    'zh-hant': 'notosanstc/NotoSansTC%5Bwght%5D.ttf',
    'ar': 'lalezar/Lalezar-Regular.ttf',
}
LATIN = 'barlowcondensed/BarlowCondensed-ExtraBold.ttf'


def source(code):
    path = FACES.get(code, LATIN)
    local = CACHE / path.replace('/', '_')
    if not local.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(OFL + path, local)
    font = TTFont(local)
    return instancer.instantiateVariableFont(font, {'wght': 900}) if 'fvar' in font else font


def main():
    for code in build.available_languages():
        text = heading_text(code) + ''.join(chr(c) for c in range(0x20, 0x7f))
        font = source(code)
        options = subset.Options(layout_features=['*'], flavor='woff2', notdef_outline=True)
        cutter = subset.Subsetter(options)
        cutter.populate(text=text)
        cutter.subset(font)
        names = font['name']
        names.names = [n for n in names.names if n.nameID in (0, 13, 14)]
        for ident, value in ((1, 'YT Lab Head'), (2, 'Regular'), (3, 'YT Lab Head ' + code), (4, 'YT Lab Head'), (6, 'YTLabHead')):
            names.setName(value, ident, 3, 1, 0x409)
        font.flavor = 'woff2'
        out = build.SITE / f'img/fonts/head-{code}.woff2'
        font.save(out)
        print(f'{code}: {len(set(text))} characters, {out.stat().st_size // 1024} KB')


if __name__ == '__main__':
    main()

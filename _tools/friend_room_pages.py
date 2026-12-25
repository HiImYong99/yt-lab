#!/usr/bin/env python3
"""The page a 친구 방 link of Football Career opens: friend/football/<lang>/?r=CODE.

Phones with the app open the room itself (.well-known); this is for everybody
else, and for the picture and words a messenger shows. One page a language,
because a messenger reads them without running anything. Regenerate:
python3 _tools/friend_room_pages.py
room.jpg is the app's own room card (tool/friend_room_shot_test.dart, PX=4).
"""
import html
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'friend' / 'football'
IOS, PLAY = 'https://apps.apple.com/app/id6807107830', 'https://play.google.com/store/apps/details?id=site.ytlab.soccer_career'

# lang: (game, title, sub, code, copy, copied, install, again, enter, App Store, Google Play)
T = {
    'ko': ('축구선수 키우기', '친구 방에 초대했어요', '들어오면 바로 승부차기 한 판', '방 코드', '코드 복사', '복사했어요',
           '축구선수 키우기를 설치하거나 최신 버전으로 업데이트하세요.', '이 링크를 다시 누르면 방으로 들어가요.', '열리지 않으면 주간리그 → 친구 → 코드 입력에 방 코드를 넣으세요.',
           'App Store에서 다운로드', 'Google Play에서 다운로드'),
    'en': ('Football Career Sim', 'You’re invited to a room', 'Join and take live penalties', 'Room code', 'Copy code', 'Copied',
           'Install Football Career Sim or update it to the latest version.', 'Open this link again to enter the room.', 'If nothing opens, go to Weekly League → Friends → Enter code.',
           'Download on the App Store', 'Get it on Google Play'),
    'ja': ('サッカー選手育成', 'ルームに招待されました', '入ったらすぐPK対決', 'ルームコード', 'コードをコピー', 'コピーしました',
           'サッカー選手育成をインストール、または最新版にアップデートしてください。', 'もう一度このリンクを開くとルームに入れます。', '開かないときは、週間リーグ → フレンド → コード入力でコードを入れてください。',
           'App Storeからダウンロード', 'Google Playで手に入れよう'),
    'zh': ('绿茵人生', '邀请你加入好友房间', '进来就能踢一场点球大战', '房间代码', '复制代码', '已复制',
           '安装《绿茵人生》或更新到最新版本。', '再次打开此链接即可进入房间。', '如果没有打开，请在 周联赛 → 好友 → 输入代码 中输入房间代码。',
           '在App Store下载', '在Google Play获取'),
    'es': ('Simulador Carrera Fútbol Pro', 'Te invitan a una sala', 'Entra y tira penaltis en directo', 'Código de la sala', 'Copiar código', 'Copiado',
           'Instala Simulador Carrera Fútbol Pro o actualízalo a la última versión.', 'Vuelve a abrir este enlace para entrar en la sala.', 'Si no se abre, ve a Liga semanal → Amigos → Usar código.',
           'Descárgalo en el App Store', 'Disponible en Google Play'),
    'pt': ('Simulador de Carreira Futebol', 'Você foi convidado para uma sala', 'Entre e dispute pênaltis ao vivo', 'Código da sala', 'Copiar código', 'Copiado',
           'Instale o Simulador de Carreira Futebol ou atualize para a versão mais recente.', 'Abra este link de novo para entrar na sala.', 'Se não abrir, vá em Liga semanal → Amigos → Usar código.',
           'Baixe na App Store', 'Disponível no Google Play'),
    'fr': ('Simulateur Carrière Football', 'On vous invite dans un salon', 'Entrez et tirez des penaltys en direct', 'Code du salon', 'Copier le code', 'Copié',
           'Installez Simulateur Carrière Football ou passez à la dernière version.', 'Rouvrez ce lien pour entrer dans le salon.', 'Si rien ne s’ouvre, allez dans Ligue hebdo → Amis → Saisir un code.',
           'Télécharger dans l’App Store', 'Disponible sur Google Play'),
    'de': ('Fußball Karriere Simulator', 'Du bist in einen Raum eingeladen', 'Komm rein zum Elfmeterschießen, live', 'Raumcode', 'Code kopieren', 'Kopiert',
           'Installiere Fußball Karriere Simulator oder aktualisiere auf die neueste Version.', 'Öffne diesen Link noch einmal, um den Raum zu betreten.', 'Falls sich nichts öffnet: Wochenliga → Freunde → Code eingeben.',
           'Im App Store laden', 'Jetzt bei Google Play'),
    'it': ('Simulatore Carriera Calcio', 'Hai un invito in una stanza', 'Entra e tira i rigori in diretta', 'Codice della stanza', 'Copia codice', 'Copiato',
           'Installa Simulatore Carriera Calcio o aggiornalo all’ultima versione.', 'Riapri questo link per entrare nella stanza.', 'Se non si apre, vai in Lega settimanale → Amici → Inserisci codice.',
           'Scarica su App Store', 'Disponibile su Google Play'),
    'id': ('Simulator Karier Sepak Bola', 'Kamu diundang ke sebuah ruang', 'Masuk dan adu penalti langsung', 'Kode ruang', 'Salin kode', 'Tersalin',
           'Instal Simulator Karier Sepak Bola atau perbarui ke versi terbaru.', 'Buka tautan ini lagi untuk masuk ke ruang.', 'Jika tidak terbuka, buka Liga Mingguan → Teman → Masukkan kode.',
           'Unduh di App Store', 'Dapatkan di Google Play'),
    'tr': ('Futbol Kariyer Simülatörü', 'Bir odaya davet edildin', 'Gir ve canlı penaltı at', 'Oda kodu', 'Kodu kopyala', 'Kopyalandı',
           'Futbol Kariyer Simülatörü’nü yükle veya son sürüme güncelle.', 'Odaya girmek için bu bağlantıyı yeniden aç.', 'Açılmazsa Haftalık Lig → Arkadaşlar → Kod gir yolunu izle.',
           'App Store’dan indirin', 'Google Play’den alın'),
    'ar': ('محاكي مسيرة لاعب كرة قدم', 'أنت مدعو إلى غرفة', 'ادخل وسدد ركلات الترجيح مباشرة', 'رمز الغرفة', 'نسخ الرمز', 'تم النسخ',
           'ثبّت محاكي مسيرة لاعب كرة قدم أو حدّثه إلى أحدث إصدار.', 'افتح هذا الرابط مرة أخرى لدخول الغرفة.', 'إذا لم يُفتح، فانتقل إلى الدوري الأسبوعي ← الأصدقاء ← أدخل الرمز.',
           'تنزيل من App Store', 'احصل عليه من Google Play'),
}

PAGE = '''<!doctype html>
<html lang="{lang}"{dir}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title} · {game}</title>
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{sub} · {game}">
<meta property="og:image" content="https://ytlab.site/friend/football/room.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>
:root {{ color-scheme: dark; --bg: #14141a; --tile: #2a2e39; --fg: #f6f7fa; --dim: #b4bac8; --gold: #ffc731; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.55 -apple-system, "Apple SD Gothic Neo", "Noto Sans KR", "Hiragino Sans", "PingFang SC", system-ui, sans-serif; padding: 16px 16px 40px; word-break: keep-all; overflow-wrap: anywhere; }}
main {{ max-width: 460px; margin: 0 auto; display: grid; gap: 12px; }}
.room {{ background: var(--tile); border-radius: 18px; overflow: hidden; text-align: center; }}
.room img {{ display: block; width: 100%; height: auto; aspect-ratio: 1200 / 630; }}
h1 {{ font-size: 23px; line-height: 1.3; margin: 16px 16px 4px; }}
.room p {{ margin: 0 16px 18px; color: var(--dim); font-size: 15px; }}
.code {{ background: var(--tile); border-radius: 18px; padding: 16px; display: flex; align-items: center; justify-content: space-between; gap: 12px; }}
.code[hidden] {{ display: none; }}
.code span {{ display: block; font-size: 14px; color: var(--dim); }}
.code b {{ font: 800 28px/1.2 ui-monospace, "SF Mono", Menlo, monospace; letter-spacing: .06em; }}
button {{ border: 0; border-radius: 12px; background: var(--gold); color: #1b1400; font: inherit; font-weight: 700; font-size: 15px; padding: 13px 16px; min-height: 48px; cursor: pointer; flex: none; }}
.stores {{ display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; align-items: center; margin: 8px 0; }}
.stores img {{ height: 46px; width: auto; display: block; }}
ol {{ margin: 0; padding: 0; padding-inline-start: 22px; color: var(--dim); font-size: 15px; display: grid; gap: 8px; }}
</style>
</head>
<body>
<main>
  <div class="room"><img src="/friend/football/room.jpg" alt="" width="1200" height="630"><h1>{title}</h1><p>{sub}</p></div>
  <div class="code" id="box" hidden><div><span>{code}</span><b id="code" dir="ltr"></b></div><button id="copy" type="button">{copy}</button></div>
  <div class="stores">
    <a href="{ios}"><img src="/soccer-career/img/badges/appstore-{lang}.svg" alt="{appstore}"></a>
    <a href="{play}"><img src="/soccer-career/img/badges/gp-{lang}.png" alt="{gplay}"></a>
  </div>
  <ol><li>{install}</li><li>{again}</li><li>{enter}</li></ol>
</main>
<script>
(function () {{
  var c = (new URLSearchParams(location.search).get('r') || '').toUpperCase();
  if (!/^[A-Z0-9]{{6}}$/.test(c)) return;
  document.getElementById('code').textContent = c;
  document.getElementById('box').hidden = false;
  var b = document.getElementById('copy');
  b.addEventListener('click', function () {{
    if (navigator.clipboard) navigator.clipboard.writeText(c).then(function () {{ b.textContent = '{copied}'; }}, function () {{}});
  }});
}})();
</script>
</body>
</html>
'''

KEYS = ('game', 'title', 'sub', 'code', 'copy', 'copied', 'install', 'again', 'enter', 'appstore', 'gplay')
for lang, words in T.items():
    assert len(words) == len(KEYS), lang
    page = OUT / lang / 'index.html'
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE.format(lang=lang, dir=' dir="rtl"' if lang == 'ar' else '', ios=IOS, play=PLAY,
                                **{k: html.escape(v) for k, v in zip(KEYS, words)}))
print(len(T), 'pages')

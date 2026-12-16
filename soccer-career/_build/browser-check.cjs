// Optional real-browser smoke check. Build/check.py themselves need only Python.
// Run against python3 -m http.server; PLAYWRIGHT_MODULE may point to an existing installation.
// PW_CHANNEL=chrome uses the installed Chrome; QA_SCREENSHOTS=<dir> saves full pages.
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const base = process.env.SITE_URL || 'http://127.0.0.1:8765';
const codes = fs.readdirSync(path.join(__dirname, 'i18n')).map(f => f.replace('.json', ''));
const topics = ['', 'guide/', 'goalkeeper/', 'awards/', 'positions/', 'offline/', 'web/'];
(async () => {
  const browser = await chromium.launch({headless: true, channel: process.env.PW_CHANNEL});
  const errors = [];
  try {
    const page = await (await browser.newContext({reducedMotion: 'reduce'})).newPage();
    page.on('pageerror', error => errors.push(`${page.url()}: ${error.message}`));
    page.on('response', response => {
      if (response.url().startsWith(base) && response.status() >= 400) errors.push(`${response.status()} ${response.url()}`);
    });
    for (const code of codes) for (const topic of topics) for (const width of [320, 390, 768, 1280, 1440]) {
      if (topic && width !== 390 && width !== 1280) continue;
      await page.setViewportSize({width, height: 900});
      await page.goto(`${base}/soccer-career/${code}/${topic}`, {waitUntil: 'load'});
      await page.evaluate(() => document.fonts.ready);
      const found = await page.evaluate(() => {
        const out = [];
        const root = document.documentElement;
        if (root.scrollWidth > innerWidth) out.push(`page scrolls sideways: ${root.scrollWidth}`);
        // Text wider than its own box, and boxes past the viewport.
        for (const n of document.querySelectorAll('h1,h2,h3,p,dt,dd,li,b,strong,small,figcaption,.btn,.opt,.ok,td,th')) {
          if (n.closest('.table-scroll,.languages,.topics-nav h2,[aria-hidden="true"]') || !n.textContent.trim()) continue;
          const r = n.getBoundingClientRect();
          if (n.scrollWidth > n.clientWidth + 2 && n.clientWidth && getComputedStyle(n).display !== 'inline') out.push(`overflow ${n.scrollWidth - n.clientWidth}px: ${n.textContent.trim().slice(0, 40)}`);
          if (!n.closest('.strip') && (r.right > innerWidth + 1 || r.left < -1)) out.push(`outside: ${n.textContent.trim().slice(0, 40)}`);
        }
        // The people in the first picture must stay clear of the words above them.
        const links = document.querySelector('.head .webplay');
        if (links) {
          const range = document.createRange();
          range.selectNodeContents(links);
          const words = range.getBoundingClientRect();
          const strip = document.querySelector('.strip');
          const end = (strip.scrollWidth - strip.clientWidth) * (root.dir === 'rtl' ? -1 : 1);
          for (let step = 0; step <= 20; step++) {
            strip.scrollLeft = end * step / 20;
            for (const img of document.querySelectorAll('.who img')) {
              const r = img.getBoundingClientRect();
              if (r.top < words.bottom && r.left < words.right && r.right > words.left) out.push(`player under the words: ${Math.round(words.bottom - r.top)}px`);
            }
            if (!end) break;
          }
          strip.scrollLeft = 0;
        }
        return [...new Set(out)];
      });
      for (const f of found) errors.push(`${code}/${topic} ${width}: ${f}`);
      if (process.env.QA_SCREENSHOTS && (width === 390 || width === 1440 || (topic && width === 1280))) {
        await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 700) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } scrollTo(0, 0); });
        await page.waitForTimeout(150);
        await page.screenshot({path: path.join(process.env.QA_SCREENSHOTS, `${code}-${topic.replace('/', '') || 'home'}-${width}.png`), fullPage: true});
      }
      // The trial opens in its language and closes back to the page.
      if ((topic === 'web/' || !topic) && (width === 390 || width === 1280)) {
        const link = page.locator('[data-play]:visible').first();
        assert.match(await link.getAttribute('href'), new RegExp(`play/\\?lang=${code === 'zh-hant' ? 'zh_Hant' : code}&go=1$`));
        await link.click();
        assert.equal(await page.locator('iframe').count(), 1, `${code}/${topic} ${width}: no game`);
        if (await page.locator('.shut').count()) {
          await page.locator('.shut').click();
          await page.waitForTimeout(150);
          assert.equal(await page.locator('iframe').count(), 0);
        }
      }
      if (topic) continue;
      // Free kick: an answer, its effect, and back again.
      for (const choice of [0, 1]) {
        await page.locator('.opt').nth(choice).click();
        assert.equal(await page.locator('#kick .res h3').count(), 1, `${code}: no outcome`);
        assert.equal(await page.locator('.scene.on').count(), 1);
        await page.locator('#kick .acts button').click();
        assert.equal(await page.locator('#kick .opt').count(), 2);
      }
      // Growth Cards: pick, take, start over; the hand must not move.
      for (const n of [0, 1, 2]) {
        const before = await page.locator('#hand').boundingBox();
        await page.locator('.gc').nth(n).click();
        assert.equal(await page.locator('.gc[aria-pressed="true"]').count(), 1);
        await page.locator('#deal .btn').click();
        assert.equal(await page.locator('#deal .gain').count(), 1);
        const after = await page.locator('#hand').boundingBox();
        assert.equal(Math.round(after.height), Math.round(before.height), `${code}/${width}: the cards changed size`);
        await page.locator('#deal .btn').click();
        assert.equal(await page.locator('#deal .btn').isDisabled(), true);
      }
    }
  } finally {
    await browser.close();
  }
  if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
  console.log(`PASS: ${codes.length} languages, ${topics.length} pages each`);
})();

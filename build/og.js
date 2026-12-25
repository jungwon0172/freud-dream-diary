// 공유 이미지(og/*.png)와 앱 아이콘(icons/*.png)을 만듭니다: node build/og.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..');
(async () => {
  const list = JSON.parse(fs.readFileSync(path.join(__dirname, 'content/og.json'), 'utf8'));
  const b = await chromium.launch({ proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined });
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  await p.setContent(`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&display=block"><style>*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:#e4d9bd;font-family:'Gowun Batang';color:#23211d;word-break:keep-all}.f{position:absolute;inset:26px;border:2px solid #a1802f;padding:56px 64px}.c{color:#694e10;font-size:27px;font-weight:700}h1{font-size:76px;line-height:1.25;margin:34px 0 22px;max-width:790px}p{font-size:32px;line-height:1.6;max-width:760px;color:#4a453c}.b{position:absolute;left:64px;bottom:44px;font-size:28px;font-weight:700;color:#6e2a33}.d{position:absolute;right:64px;bottom:46px;font-size:23px;color:#4a453c}svg.i{position:absolute;right:52px;top:110px;width:270px;height:270px;fill:none;stroke:#6e2a33;stroke-width:1.3;stroke-linecap:round;stroke-linejoin:round}</style><div class="f"><div class="c"></div><h1></h1><p></p><svg class="i" viewBox="0 0 64 64"><path/></svg><div class="b">프로이트 꿈해몽</div><div class="d">freud-dream-diary.vercel.app</div></div>`);
  for (const o of list) {
    await p.evaluate(async o => {
      document.querySelector('.c').textContent = '꿈해몽 · ' + o.c; document.querySelector('h1').textContent = o.t; document.querySelector('p').textContent = o.s;
      document.querySelector('path').setAttribute('d', o.i); await document.fonts.load('700 76px "Gowun Batang"', o.t + o.c); await document.fonts.load('400 32px "Gowun Batang"', o.s + 'abcdefghijklmnopqrstuvwxyz.-'); await document.fonts.ready;
    }, o);
    await p.screenshot({ path: path.join(root, 'og', o.f + '.png') });
  }
  console.log('글꼴', await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').length));
  for (const [n, s, k] of [['192', 192, .72], ['512', 512, .72], ['maskable', 512, .5]]) {
    await p.setViewportSize({ width: s, height: s });
    await p.setContent(`<body style="margin:0;background:#6e2a33;display:grid;place-items:center;height:100vh"><svg width="${s * k}" height="${s * k}" viewBox="0 0 24 24" fill="none"><path d="M3 15 Q7 6 12 15 T21 12" stroke="#e4d9bd" stroke-width="2.2" stroke-linecap="round"/></svg>`);
    await p.screenshot({ path: path.join(root, 'icons', n + '.png') });
  }
  await b.close();
})();

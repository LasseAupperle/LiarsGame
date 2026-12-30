// Pictures for the room picker, taken from the boards of rooms_now.py: node picker_shots.js <port that serves out/ with support.js> <out dir>
// room-<look>.jpg = the room without plates, cards on the table and your own figure; game-<look>.jpg = the whole game screen; phone-<look>.jpg = the phone game below its top bar.
const { chromium } = require('playwright');
const [port, out] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  await Promise.all(['jazz', 'speakeasy', 'train', 'herringbone'].map(async k => {
    const p = await b.newPage({ viewport: { width: 1360, height: 960 }, deviceScaleFactor: 2 });
    const open = async (f, s) => { await p.goto(`http://localhost:${port}/${f}-${k}.dc.html`); await p.waitForSelector(s); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(900); return p.locator(s).boundingBox(); };
    const shot = (name, x, y, width, height) => p.screenshot({ path: `${out}/${name}-${k}.jpg`, type: 'jpeg', quality: 88, clip: { x, y, width, height } });
    let r = await open('ph', '.ph'); await shot('phone', r.x, r.y + 56, 390, 788);
    r = await open('final', '.dk'); await shot('game', r.x, r.y, 1280, 800);
    await open('pic', '.stage_');
    await p.evaluate(() => {
      const st = document.querySelector('.stage_'), svg = st.querySelector('svg.scene') || st.querySelector('svg');
      for (const e of st.querySelectorAll('*')) if (!svg.contains(e) && !e.contains(svg)) e.style.visibility = 'hidden';
      const R = st.getBoundingClientRect(), all = [...svg.children];                              // your own figure: everything drawn last, in the middle, in front of the table
      for (const e of all.slice(-250)) { const q = e.getBoundingClientRect(), x = q.x - R.x, y = q.y - R.y; if (x > 400 && x + q.width < 585 && y > 480) e.remove(); }
      document.head.insertAdjacentHTML('beforeend', '<style>.stage_:after{display:none!important}</style>');
    });
    r = await p.locator('.stage_').boundingBox(); await shot('room', r.x, r.y, 980, 740);
    await p.close();
  }));
  await b.close();
})();

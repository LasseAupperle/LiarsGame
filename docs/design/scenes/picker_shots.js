// Pictures for the background picker: node picker_shots.js <dir with fin-<look>.html> <out dir>
// room-<look>.jpg = the room without plates, cards and your own figure; game-<look>.jpg = the whole game screen.
const { chromium } = require('playwright');
const [src, out] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 950 }, deviceScaleFactor: 2 });
  for (const f of ['jazz', 'speakeasy', 'train', 'herringbone']) {
    await p.goto('file://' + src + '/fin-' + f + '.html');
    await p.addStyleTag({ url: 'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600;1,700&display=swap' });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(500);
    await (await p.$('.dk')).screenshot({ path: `${out}/game-${f}.jpg`, type: 'jpeg', quality: 86 });
    await p.evaluate(() => {
      const st = document.querySelector('.stage'), svg = st.querySelector('svg.scene');
      for (const e of st.children) if (e !== svg) e.style.display = 'none';
      let n = [...svg.children].find(e => (e.getAttribute('clip-path') || '').includes('youclip'));
      while (n && n !== svg.lastElementChild) { const x = n.nextElementSibling; n.remove(); n = x; }
    });
    await (await p.$('.stage')).screenshot({ path: `${out}/room-${f}.jpg`, type: 'jpeg', quality: 88 });
  }
  await b.close();
})();

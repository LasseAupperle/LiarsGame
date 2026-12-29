// node phone_shots.js <port serving ph-<look>.dc.html and support.js> <out dir>
// phone-<look>.jpg: the phone game screen below the top bar, for the room picker.
const { chromium } = require('playwright');
const [port, out] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  await Promise.all(['jazz', 'speakeasy', 'train', 'herringbone'].map(async (k) => {
    const p = await b.newPage({ viewport: { width: 470, height: 960 }, deviceScaleFactor: 2 });
    await p.goto(`http://localhost:${port}/ph-${k}.dc.html`);
    await p.waitForSelector('.ph');
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(800);
    const r = await p.locator('.ph').boundingBox();
    await p.screenshot({ path: `${out}/phone-${k}.jpg`, type: 'jpeg', quality: 88, clip: { x: r.x, y: r.y + 56, width: 390, height: 788 } });
  }));
  await b.close();
})();

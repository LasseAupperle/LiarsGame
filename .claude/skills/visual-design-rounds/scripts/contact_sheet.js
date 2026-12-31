// Render one labelled contact sheet per class from an inventory file, so every member of a class
// can be inspected and compared side by side.
//
// Usage: node contact_sheet.js page.html inventory.json out_dir [--frames .dk] [--tag t1]
//
// inventory.json:
// { "frame": 1,                       // index of the element matching --frames (optional)
//   "classes": [
//     { "name": "people",
//       "expect": ["head ~same size", "neck", "two arms or hidden", ...],   // printed on the sheet
//       "items": [ { "name": "bassist", "box": [x, y, w, h] }, ... ] } ] }
// Boxes are in pixels relative to the frame. Output: <out_dir>/sheet-<class>-<tag>.png
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const args = process.argv.slice(2);
  const page = path.resolve(args[0]);
  const inv = JSON.parse(fs.readFileSync(args[1], 'utf8'));
  const out = path.resolve(args[2] || '.');
  const opt = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
  const frames = opt('frames', '.dk');
  const tag = opt('tag', Date.now().toString(36));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 3000, height: 2200 }, deviceScaleFactor: 3 });
  await p.goto('file://' + page);
  await p.waitForTimeout(700);
  const el = (await p.$$(frames))[inv.frame || 0];
  const bb = await el.boundingBox();
  const sheet = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 1 });
  for (const cls of inv.classes) {
    const tiles = [];
    for (const it of cls.items) {
      const [x, y, w, h] = it.box;
      const buf = await p.screenshot({ clip: { x: bb.x + x, y: bb.y + y, width: w, height: h } });
      tiles.push({ name: it.name, src: 'data:image/png;base64,' + buf.toString('base64'), ratio: w / h });
    }
    const html = `<!doctype html><html><body style="margin:0;background:#111;color:#eee;font:14px system-ui;padding:12px">
<div style="font-size:20px;font-weight:700;margin-bottom:4px">${cls.name}</div>
<div style="color:#bbb;margin-bottom:10px">Must have: ${(cls.expect || []).join(' · ')}</div>
<div style="display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end">
${tiles.map((t, i) => `<figure style="margin:0;background:#000;border:1px solid #444">
<img src="${t.src}" style="display:block;height:300px;width:${Math.round(300 * t.ratio)}px">
<figcaption style="padding:4px 6px">${i + 1}. ${t.name}</figcaption></figure>`).join('')}
</div></body></html>`;
    await sheet.setContent(html);
    await sheet.waitForTimeout(150);
    const name = path.join(out, `sheet-${cls.name.replace(/[^a-z0-9]+/gi, '-')}-${tag}.png`);
    await sheet.screenshot({ path: name, fullPage: true });
    console.log(name);
  }
  await b.close();
})();

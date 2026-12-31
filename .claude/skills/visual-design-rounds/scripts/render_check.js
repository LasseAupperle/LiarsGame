// Render an HTML file and screenshot it for self-review.
// Usage:
//   node render_check.js page.html out_dir [--frames .dk] [--crop x,y,w,h,frameIndex] [--scale 2] [--tag v3]
// Without --crop: one PNG per element matching --frames (default: whole page).
// With --crop: one zoomed PNG of that region inside the given frame (defects show at 2x).
// Every file name gets the --tag (or a timestamp) so image viewers that cache by path show the new render.
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const args = process.argv.slice(2);
  const file = path.resolve(args[0]);
  const out = path.resolve(args[1] || '.');
  const opt = (name, def) => { const i = args.indexOf('--' + name); return i >= 0 ? args[i + 1] : def; };
  const frames = opt('frames', null);
  const crop = opt('crop', null);
  const scale = +opt('scale', crop ? 2 : 1);
  const tag = opt('tag', Date.now().toString(36));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2800, height: 2000 }, deviceScaleFactor: scale });
  await p.goto('file://' + file);
  await p.waitForTimeout(600);
  if (crop) {
    const [x, y, w, h, idx] = crop.split(',').map(Number);
    const el = frames ? (await p.$$(frames))[idx || 0] : null;
    const bb = el ? await el.boundingBox() : { x: 0, y: 0 };
    const name = path.join(out, `crop-${x}-${y}-${tag}.png`);
    await p.screenshot({ path: name, clip: { x: bb.x + x, y: bb.y + y, width: w, height: h } });
    console.log(name);
  } else if (frames) {
    const els = await p.$$(frames);
    for (let i = 0; i < els.length; i++) {
      const name = path.join(out, `frame${i}-${tag}.png`);
      await els[i].screenshot({ path: name });
      console.log(name);
    }
  } else {
    const name = path.join(out, `page-${tag}.png`);
    await p.screenshot({ path: name, fullPage: true });
    console.log(name);
  }
  await b.close();
})();

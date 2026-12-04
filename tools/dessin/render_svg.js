// usage: node render_svg.js in.svg out.png width height
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [,, inp, out, w, h] = process.argv;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.setContent(`<html><body style="margin:0">${fs.readFileSync(inp, 'utf8')}</body></html>`);
  await p.screenshot({ path: out }); await b.close();
})();

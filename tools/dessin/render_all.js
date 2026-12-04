// usage: node render_all.js dossier_svg dossier_png
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [,, src, dst] = process.argv; fs.mkdirSync(dst, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const f of fs.readdirSync(src).filter(f => f.endsWith('.svg'))) {
    await p.setContent(`<html><body style="margin:0">${fs.readFileSync(path.join(src, f), 'utf8')}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(dst, f.replace('.svg', '.png')) });
  }
  await b.close();
})();

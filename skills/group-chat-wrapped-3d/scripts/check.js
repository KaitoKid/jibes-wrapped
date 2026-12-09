// Smoke-test a built wrapped page in headless Chromium: every scene's 3D set must build, every card must appear, no console errors.
// Usage: node check.js <path-or-url-to-index.html> [shots-dir] [--all] [--only id,id]
//   Every scene is checked at desktop and phone size. Screenshots: every 4th scene by default, every scene with --all.
//   --only id,id checks and screenshots just those scenes (quick loop while tuning one set).
//   Run build.py first if you want the phone panel in the desktop shots: it only appears once posts are injected.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const arg = process.argv[2]; if (!arg) { console.error('usage: node check.js <index.html|url> [shots-dir] [--all] [--only id,id]'); process.exit(2); }
  const url = /^https?:/.test(arg) ? arg : 'file://' + path.resolve(arg);
  const dir = path.resolve(process.argv[3] && !process.argv[3].startsWith('--') ? process.argv[3] : 'shots'); fs.mkdirSync(dir, { recursive: true });
  const oi = process.argv.indexOf('--only'), only = oi > 0 ? process.argv[oi + 1].split(',') : null;
  const all = process.argv.includes('--all') || !!only;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const report = { url, problems: [] };
  for (const [name, w, h] of [['desktop', 1280, 800], ['phone', 400, 780]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    const errs = []; p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 220)); }); p.on('pageerror', e => errs.push('PAGEERR ' + String(e).slice(0, 300)));
    await p.goto(url); await p.waitForTimeout(2500);
    const start = await p.$('#start .go'); if (start) await start.click();
    const scenes = await p.evaluate(() => [...document.querySelectorAll('.beat')].map(s => ({ id: s.dataset.id, cap: s.dataset.cap || '', more: s.dataset.more || '' })));
    report.scenes = scenes.length;
    for (const s of scenes) { const n = (s.cap.match(/HUSS!/g) || []).length; if (n !== 0 && n !== 3) report.problems.push(`${s.id}: hook line says HUSS ${n} time(s); it must be 0 or 3`); }
    for (let i = 0; i < scenes.length; i++) {
      if (only && !only.includes(scenes[i].id)) continue;
      await p.evaluate(k => { document.documentElement.style.scrollSnapType = 'none'; window.scrollTo(0, document.querySelectorAll('.beat')[k].offsetTop); }, i);
      // software rendering is slow, so wait on the page's own state rather than the clock
      const ok = await p.waitForFunction(k => { const h = document.querySelectorAll('.beat')[k].querySelector('.hud'); return h && h.classList.contains('on'); }, i, { timeout: 45000 }).then(() => true, () => false);
      if (!ok) report.problems.push(`${name}: scene ${scenes[i].id} never showed its card`);
      const m = await p.evaluate(k => { const h = document.querySelectorAll('.beat')[k].querySelector('.hud'), r = h.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), over: document.documentElement.scrollWidth > innerWidth }; }, i);
      if (m.over) report.problems.push(`${name}: scene ${scenes[i].id} scrolls sideways`);
      if (m.top < 40) report.problems.push(`${name}: card on ${scenes[i].id} is taller than the screen (top ${m.top}px); shorten it`);
      if (all || i % 4 === 0) { await p.waitForTimeout(1700); /* let the count-up numbers finish */ await p.screenshot({ path: path.join(dir, `${name}-${String(i).padStart(2, '0')}-${scenes[i].id}.png`) }); }
    }
    if (name === 'desktop') report.phone = await p.evaluate(() => { const ph = document.getElementById('phone'); return ph ? { shown: getComputedStyle(ph).display !== 'none', slides: document.querySelectorAll('.ps').length } : null; });
    const real = errs.filter(e => !/unload is not allowed|clips\/.*\.mp4|ERR_FILE_NOT_FOUND|instagram/i.test(e));
    real.forEach(e => report.problems.push(`${name} console: ${e}`));
    await p.close();
  }
  await b.close(); report.ok = report.problems.length === 0; report.shots = dir;
  console.log(JSON.stringify(report, null, 1)); process.exit(report.ok ? 0 : 1);
})();

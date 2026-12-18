/* Этап 24 (v24.0): HTML-сторона перекрёстной верификации HTML↔Excel по числовым СФ/КВ.
   Читает /tmp/cross24_scen.json, пишет /tmp/cross24_html.json. Запуск: node scripts/_cross24_html.js */
const fs = require('fs'), path = require('path');
const { JSDOM, VirtualConsole } = require('jsdom');
const html = fs.readFileSync(path.join(__dirname, '..', 'output', 'versions', 'Аудит_НИОКР_модель_v23.0.html'), 'utf-8');
const vc = new VirtualConsole(); const errs = [];
vc.on('jsdomError', e => errs.push(String((e && e.message) || e)));
const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc, url: 'http://localhost/' });
const w = dom.window, api = w.niokrAPI;
const QA = api.QEO22.q.filter(q => q.dir === 'A').map(q => q.code);
const QC = api.QEO22.q.filter(q => q.dir === 'C').map(q => q.code);
setTimeout(() => {
  const scen = JSON.parse(fs.readFileSync('/tmp/cross24_scen.json', 'utf-8'));
  const out = [];
  api.reset();
  const st = api.state();
  for (const s of scen) {
    // прямая правка состояния без per-set renderAll (jsdom-рендеры дороги); calc читает то же состояние
    for (let e = 0; e < 10; e++) { st.exp[e].q = {}; st.exp[e].sf = {}; st.exp[e].kv = {}; }
    for (const e of Object.keys(s.fill)) {
      const d = s.fill[e]; const ex = st.exp[+e - 1];
      (d.A || []).forEach((v, i) => { if (v != null) ex.q[QA[i]] = v; });
      (d.C || []).forEach((v, i) => { if (v != null) ex.q[QC[i]] = v; });
      (d.SF || []).forEach((v, i) => { ex.sf[i + 1] = api.normSF(v); });
      (d.KV || []).forEach((v, i) => { ex.kv[i + 1] = v; });
    }
    const R = api.calc();
    out.push({ id: s.id, IA: R.IA, IC: R.IC, rec0: R.rec0, rec: R.rec, sfDet: R.sfDet, kvGroup: R.kvGroup });
  }
  fs.writeFileSync('/tmp/cross24_html.json', JSON.stringify({ out, windowErrors: errs.length }, null, 1));
  console.log('HTML side done:', out.length, 'scenarios; windowErrors', errs.length);
  process.exit(0);
}, 400);

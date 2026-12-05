'use strict';
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const TOKRE = /[A-Za-zÆæ]+(?:['’][A-Za-zÆæ]+)*/g;
const NORMRE = /\b([Cc])ommon(?:-\s*|\s+)(wealths?|weals?)\b/g; // v1.3.0: Common-wealth / Common wealth counted as one word
const tokens = t => (t.replace(NORMRE, '$1ommon$2').match(TOKRE) || []).map(w => w.toLowerCase().replace(/’/g, "'"));
const fmt = (x, d = 2) => Number(x).toFixed(d);
const RAW = 'https://raw.githubusercontent.com/leina25/milton-ddd-areopagitica/main/';
let META = null; const CACHE = {}; let ALIGN = null;

async function getJSON(p) { const r = await fetch(p); if (!r.ok) throw new Error(p); return r.json(); }
async function text(id) { if (!CACHE[id]) { CACHE[id] = await getJSON(`data/texts/${id}.json`); CACHE[id].tok = tokens(CACHE[id].analysis); } return CACHE[id]; }
function cmeta(id) { return META.corpora.find(c => c.id === id); }

// virtual corpora used in the study
const VIRTUAL = { ED: { short: 'DDD 1644 whole (epistle + body)', parts: ['DDD1644_epistle', 'DDD1644_body'] }, TOL: { short: '1644 toleration pamphlets (3)', parts: ['WILLIAMS1644', 'ROBINSON1644', 'WALWYN1644'] } };
async function toks(id) { if (VIRTUAL[id]) { let a = []; for (const p of VIRTUAL[id].parts) a = a.concat((await text(p)).tok); return a; } return (await text(id)).tok; }
const label = id => VIRTUAL[id] ? VIRTUAL[id].short : cmeta(id).short;
const FREQ_IDS = () => ['DDD1643', 'DDD1644_body', 'DDD1644_epistle', 'ED', 'AREO1644', 'BUCER1644', 'TETRA1645', 'WILLIAMS1644', 'ROBINSON1644', 'WALWYN1644', 'TOL'];

function matcher(q, famId) {
  if (famId) { const f = META.families.find(x => x.id === famId); return new RegExp('^(?:' + f.re + ')$'); }
  q = (q || '').trim().toLowerCase(); if (!q) return null;
  try { return new RegExp('^(?:' + q + ')$'); } catch (e) { return new RegExp('^' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '$'); }
}
function LL(a, b, n1, n2) { const e1 = n1 * (a + b) / (n1 + n2), e2 = n2 * (a + b) / (n1 + n2); let s = 0; if (a) s += a * Math.log(a / e1); if (b) s += b * Math.log(b / e2); return 2 * s; }
const LR = (a, b, n1, n2) => Math.log2(((a || .5) / n1) / ((b || .5) / n2));
const stars = x => x >= 15.13 ? '****' : x >= 10.83 ? '***' : x >= 6.63 ? '**' : x >= 3.84 ? '*' : '';

// ---------------------------------------------------------------- routing
const VIEWS = ['home', 'read', 'compare', 'search', 'freq', 'tables', 'verify', 'repro', 'logs', 'cite'];
const inited = {};
function route() {
  const v = (location.hash || '#home').slice(1).split('/')[0];
  const view = VIEWS.includes(v) ? v : 'home';
  VIEWS.forEach(x => $('#v-' + x).classList.toggle('on', x === view));
  document.querySelectorAll('nav a').forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + view));
  if (!inited[view]) { inited[view] = true; INIT[view] && INIT[view](); }
  window.scrollTo(0, 0);
}
const INIT = {};

// ---------------------------------------------------------------- home
INIT.home = () => {
  const rows = META.corpora.map(c => `<tr><td>${esc(c.title)}</td><td>${esc(c.group)}</td><td class="num">${c.tokens.toLocaleString()}</td><td>${esc(c.source)}</td><td>${esc(c.license)}</td></tr>`).join('');
  $('#corpus-table').innerHTML = `<table><tr><th>Text</th><th>Role</th><th>Tokens</th><th>Source</th><th>Licence</th></tr>${rows}</table>`;
};

// ---------------------------------------------------------------- read
INIT.read = () => {
  const sel = $('#read-corpus');
  sel.innerHTML = META.corpora.map(c => `<option value="${c.id}">${esc(c.title)}</option>`).join('');
  const go = async () => {
    const id = sel.value, t = await text(id), c = cmeta(id), q = $('#read-find').value.trim().toLowerCase();
    $('#read-meta').textContent = `${c.source} · ${c.license} · ${c.tokens.toLocaleString()} tokens · ${t.units.length} ${t.unit}s`;
    const fileMap = { DDD1643: 'corpus/input/DDD1643.txt', DDD1644_epistle: 'corpus/input/DDD1644_epistle.txt', DDD1644_body: 'corpus/raw/DDD1644_body_BookI-II.txt', AREO1644: 'corpus/input/AREO1644.txt', BUCER1644: 'corpus/control/BUCER1644_To_the_Parlament.txt', TETRA1645: 'corpus/control/TETRA1645_To_the_Parlament.txt', WILLIAMS1644: 'corpus/topic_control/WILLIAMS1644_Bloudy_Tenent.txt', ROBINSON1644: 'corpus/topic_control/ROBINSON1644_Liberty_of_Conscience.txt', WALWYN1644: 'corpus/topic_control/WALWYN1644_Compassionate_Samaritane.txt' };
    $('#read-download').href = RAW + fileMap[id];
    const re = q ? matcher(q) : null;
    const hl = s => re ? esc(s).replace(/[A-Za-zÆæ]+(?:['’][A-Za-zÆæ]+)*/g, w => re.test(w.toLowerCase().replace(/’/g, "'")) ? `<mark>${w}</mark>` : w) : esc(s);
    let html = '', lastHead = '', lastP = null, buf = [];
    const flush = () => { if (buf.length) html += `<p>${buf.join(' ')}</p>`; buf = []; };
    for (const u of t.units) {
      const head = u.b ? `Book ${u.b} · ${u.c}` : '';
      if (head && head !== lastHead) { flush(); html += `<div class="h">${esc(head)}</div>`; lastHead = head; }
      if (u.p !== lastP) { flush(); lastP = u.p; }
      buf.push(`<span class="sn">${u.n}</span>${hl(u.t)}`);
    }
    flush(); $('#read-body').innerHTML = html;
  };
  sel.onchange = go; $('#read-find').onchange = go; go();
};

// ---------------------------------------------------------------- compare
function cls(x, A) { return x >= A.verbatim_min ? 'v' : x >= A.correspond_min ? 'c' : x >= A.new_max ? 'p' : 'n'; }
function diff(a, b) {
  const A = a.split(/\s+/), B = b.split(/\s+/), n = A.length, m = B.length;
  if (n * m > 250000) return [esc(a), esc(b)];
  const norm = w => w.toLowerCase().replace(/[^a-zæ']/g, '');
  const L = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = A[i] === B[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  let i = 0, j = 0; const oa = [], ob = [];
  while (i < n && j < m) {
    if (A[i] === B[j]) { oa.push(esc(A[i])); ob.push(esc(B[j])); i++; j++; }
    else if (L[i + 1][j] >= L[i][j + 1]) { oa.push(`<del>${esc(A[i])}</del>`); i++; }
    else { ob.push(`<ins>${esc(B[j])}</ins>`); j++; }
  }
  while (i < n) oa.push(`<del>${esc(A[i++])}</del>`); while (j < m) ob.push(`<ins>${esc(B[j++])}</ins>`);
  return [oa.join(' '), ob.join(' ')];
}
INIT.compare = async () => {
  $('#cmp-list').textContent = 'Loading…';
  const [t43, t44] = [await text('DDD1643'), await text('DDD1644_body')];
  ALIGN = await getJSON('data/alignment.json'); const A = ALIGN.thresholds;
  { // overview: where did Milton add new material?
    const groups = {};
    t44.units.forEach((u, i) => { const g = `Book ${u.b} · ${u.c}`; groups[g] = groups[g] || { n: 0, nw: 0, b: u.b }; groups[g].n++; if (ALIGN.a44[i][1] < A.new_max) groups[g].nw++; });
    const kept = ALIGN.a43.filter(x => x[1] >= A.correspond_min).length;
    const rows = Object.entries(groups).map(([g, v]) => `<tr><td>${esc(g)}</td><td class="num">${v.n}</td><td class="num">${v.nw}</td><td><span class="bar n" style="width:${Math.round(v.nw / v.n * 160)}px"></span> ${Math.round(v.nw / v.n * 100)}%</td></tr>`).join('');
    $('#cmp-overview').innerHTML = `<p class="meta">The 1644 edition keeps almost all of 1643 (${kept} of ${t43.units.length} first-edition sentences have a corresponding sentence) and adds new argument, concentrated in Book II. Official figures: dissertation table 3.5 (95.3% of 1643 sentences preserved; 44.9% of 1644 sentences new; Book I 27.9%, Book II 52.6%). Below: share of new sentences (cos &lt; ${A.new_max}) by chapter.</p><details><summary class="meta">Show by chapter</summary><table><tr><th>Book · chapter</th><th>Sentences</th><th>New</th><th>Share new</th></tr>${rows}</table></details>`;
  }
  let page = 0;
  const render = () => {
    const dir = $('#cmp-dir').value, k = $('#cmp-class').value, bk = $('#cmp-book').value, q = $('#cmp-q').value.trim().toLowerCase();
    $('#cmp-book-l').style.display = dir === '44' ? '' : 'none';
    const src = dir === '43' ? t43.units : t44.units, oth = dir === '43' ? t44.units : t43.units, al = dir === '43' ? ALIGN.a43 : ALIGN.a44;
    const re = q ? matcher(q) : null;
    let items = src.map((u, i) => ({ u, i, j: al[i][0], c: al[i][1] })).filter(x => (!k || cls(x.c, A) === k) && (dir === '43' || !bk || x.u.b === bk) && (!re || tokens(x.u.t).some(w => re.test(w))));
    $('#cmp-count').textContent = `${items.length} sentences (official counts: dissertation table 3.5)`;
    const per = 40, pages = Math.ceil(items.length / per); page = Math.min(page, Math.max(0, pages - 1));
    const lab43 = u => `1643 · s.${u.n}`, lab44 = u => `1644 Book ${u.b} · ${u.c} · s.${u.n}`;
    $('#cmp-list').innerHTML = items.slice(page * per, page * per + per).map(x => {
      const o = x.j === null || x.j === undefined ? null : oth[x.j], k2 = cls(x.c, A);
      const [l, r] = o && k2 !== 'n' ? diff(x.u.t, o.t) : [esc(x.u.t), o ? esc(o.t) : '—'];
      const ls = dir === '43' ? lab43(x.u) : lab44(x.u), rs = o ? (dir === '43' ? lab44(o) : lab43(o)) : '';
      return `<div class="pair ${k2}"><div class="hd"><span class="tag ${k2}">cos ${fmt(x.c, 3)}</span></div><div class="cols"><div><div class="lab">${esc(ls)}</div>${l}</div><div><div class="lab">best match: ${esc(rs)}</div>${k2 === 'n' ? '<span class="meta">(no corresponding sentence; most similar shown)</span> ' : ''}${r}</div></div></div>`;
    }).join('') || '<p class="meta">No sentences.</p>';
    $('#cmp-pager').innerHTML = pages > 1 ? Array.from({ length: pages }, (_, p) => `<button class="${p === page ? 'on' : ''}" data-p="${p}">${p + 1}</button>`).join('') : '';
    $('#cmp-pager').querySelectorAll('button').forEach(b => b.onclick = () => { page = +b.dataset.p; render(); window.scrollTo(0, 0); });
  };
  ['#cmp-dir', '#cmp-class', '#cmp-book', '#cmp-q'].forEach(s => $(s).onchange = () => { page = 0; render(); });
  render();
};

// ---------------------------------------------------------------- concordance
function famOptions(sel) { sel.innerHTML += META.families.filter(f => !f.id.startsWith('sf_')).map(f => `<option value="${f.id}">${esc(f.label)} (${esc(f.re)})</option>`).join(''); }
INIT.search = () => {
  famOptions($('#kw-fam'));
  $('#kw-corpora').innerHTML = META.corpora.map(c => `<label><input type="checkbox" value="${c.id}" ${c.group === 'Milton' ? 'checked' : ''}> ${esc(c.short)}</label>`).join('');
  const go = async () => {
    const re = matcher($('#kw-q').value, $('#kw-fam').value); if (!re) return;
    const ctx = +$('#kw-ctx').value, ids = [...document.querySelectorAll('#kw-corpora input:checked')].map(x => x.value);
    let rows = [], summ = [];
    for (const id of ids) {
      const t = await text(id); let n = 0;
      for (const u of t.units) {
        const ws = u.t.split(/\s+/);
        ws.forEach((w, i) => {
          let ww = w; if (/^common-?$/i.test(w.replace(/[^A-Za-z-]/g, '')) && /^weal/i.test(ws[i + 1] || '')) ww = 'Common' + ws[i + 1];
          if (/^weal/i.test(w) && i > 0 && /^common-?$/i.test(ws[i - 1].replace(/[^A-Za-z-]/g, ''))) return;
          const tk = (ww.replace(NORMRE, '$1ommon$2').match(TOKRE) || []).map(x => x.toLowerCase().replace(/’/g, "'"));
          if (tk.some(x => re.test(x))) {
            n++;
            if (rows.length < 1000) rows.push({ loc: `${cmeta(id).short} ${u.b ? u.b + ' ' + u.c + ' ' : ''}${t.unit === 'sentence' ? 's.' : '¶'}${u.n}`, l: ws.slice(Math.max(0, i - ctx), i).join(' '), k: w, r: ws.slice(i + 1, i + 1 + ctx).join(' ') });
          }
        });
      }
      const nt = t.tok.length, f = t.tok.filter(x => re.test(x)).length;
      summ.push(`<tr><td>${esc(cmeta(id).short)}</td><td class="num">${f}</td><td class="num">${fmt(f / nt * 1000)}</td><td class="num">${n}</td></tr>`);
    }
    $('#kw-summary').innerHTML = `<table><tr><th>Text</th><th>Count (analysis text)</th><th>per 1,000</th><th>Hits shown below</th></tr>${summ.join('')}</table>${rows.length >= 1000 ? '<p class="meta">First 1,000 lines shown.</p>' : ''}`;
    $('#kw-results').innerHTML = `<div class="kwic">${rows.map(r => `<div><span class="loc">${esc(r.loc)}</span><span class="l">&lrm;${esc(r.l)}&lrm;</span><span class="k">${esc(r.k)}</span><span class="r">${esc(r.r)}</span></div>`).join('')}</div>`;
  };
  $('#kw-go').onclick = go; $('#kw-q').onkeydown = e => { if (e.key === 'Enter') go(); };
};

// ---------------------------------------------------------------- frequency
INIT.freq = async () => {
  famOptions($('#fq-fam'));
  const opts = FREQ_IDS().map(id => `<option value="${id}">${esc(label(id))}</option>`).join('');
  $('#fq-a').innerHTML = opts; $('#fq-b').innerHTML = opts; $('#fq-a').value = 'AREO1644'; $('#fq-b').value = 'ED';
  const go = async () => {
    const re = matcher($('#fq-q').value, $('#fq-fam').value); if (!re) return;
    const rows = [];
    for (const id of FREQ_IDS()) { const t = await toks(id); const f = t.filter(x => re.test(x)).length; rows.push({ id, f, n: t.length }); }
    const ref = rows.find(r => r.id === 'ED');
    $('#fq-out').innerHTML = `<table><tr><th>Corpus</th><th>Tokens</th><th>Count</th><th>per 1,000</th><th>LL vs DDD 1644 whole</th></tr>${rows.map(r => { const ll = LL(r.f, ref.f, r.n, ref.n); return `<tr><td>${esc(label(r.id))}</td><td class="num">${r.n.toLocaleString()}</td><td class="num">${r.f}</td><td class="num">${fmt(r.f / r.n * 1000)}</td><td class="num">${r.id === 'ED' ? '—' : fmt(ll) + ' <span class="stars">' + stars(ll) + '</span>'}</td></tr>`; }).join('')}</table>`;
  };
  $('#fq-go').onclick = go; $('#fq-q').onkeydown = e => { if (e.key === 'Enter') go(); };
  $('#fq-cmp').onclick = async () => {
    const a = $('#fq-a').value, b = $('#fq-b').value, ta = await toks(a), tb = await toks(b);
    const rows = META.families.map(f => { const re = new RegExp('^(?:' + f.re + ')$'); const x = ta.filter(w => re.test(w)).length, y = tb.filter(w => re.test(w)).length, ll = LL(x, y, ta.length, tb.length); return { f, x, y, ll, lr: LR(x, y, ta.length, tb.length) }; }).sort((p, q) => q.ll - p.ll);
    $('#fq-cmp-out').innerHTML = `<table><tr><th>Lemma family</th><th>${esc(label(a))} count</th><th>per 1,000</th><th>${esc(label(b))} count</th><th>per 1,000</th><th>LL</th><th>LR</th></tr>${rows.map(r => `<tr><td>${esc(r.f.label)}</td><td class="num">${r.x}</td><td class="num">${fmt(r.x / ta.length * 1000)}</td><td class="num">${r.y}</td><td class="num">${fmt(r.y / tb.length * 1000)}</td><td class="num">${fmt(r.ll)} <span class="stars">${stars(r.ll)}</span></td><td class="num">${fmt(r.lr)}</td></tr>`).join('')}</table>`;
  };
};

// ---------------------------------------------------------------- tables / figures / logs
function parseCSV(s) {
  s = s.replace(/^\uFEFF/, ''); const rows = []; let row = [], f = '', q = false;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === '"') { if (s[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
    else if (c === '"') q = true; else if (c === ',') { row.push(f); f = ''; } else if (c === '\n') { row.push(f); rows.push(row); row = []; f = ''; } else if (c !== '\r') f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  return rows;
}
const isNum = s => /^-?[\d.,]+\**$|^n\.s\.$/.test(s.trim());
function tableHTML(rows, skipFirst) {
  const r = skipFirst ? rows.slice(1) : rows; if (!r.length) return '';
  return `<table>${r.map((row, i) => `<tr>${row.map(c => i === 0 ? `<th>${esc(c)}</th>` : `<td class="${isNum(c) ? 'num' : ''}">${esc(c)}</td>`).join('')}</tr>`).join('')}</table>`;
}
let OUTS = null;
INIT.tables = async () => {
  OUTS = OUTS || await getJSON('data/outputs.json');
  const ul = $('#tbl-list');
  ul.innerHTML = OUTS.tables.map((t, i) => `<li data-i="${i}">${esc(t.file.replace('.csv', ''))}<small>${esc(t.title)}</small></li>`).join('');
  const show = async i => {
    ul.querySelectorAll('li').forEach(li => li.classList.toggle('on', +li.dataset.i === i));
    const t = OUTS.tables[i], s = await (await fetch('data/tables/' + t.file)).text();
    $('#tbl-view').innerHTML = `<h2 style="margin-top:0">${esc(t.title)}</h2>${tableHTML(parseCSV(s), true)}<p class="meta"><a href="data/tables/${t.file}" download>Download CSV</a></p>`;
  };
  ul.querySelectorAll('li').forEach(li => li.onclick = () => show(+li.dataset.i));
  show(OUTS.tables.findIndex(t => t.file.startsWith('TH_3.2')));
  $('#fig-grid').innerHTML = OUTS.figures.map(f => `<figure><img src="data/figures/${f}" alt="${esc(f)}" loading="lazy"><figcaption>${esc(f)}</figcaption></figure>`).join('');
};
INIT.logs = async () => {
  OUTS = OUTS || await getJSON('data/outputs.json');
  const ul = $('#log-list');
  ul.innerHTML = OUTS.logs.map((f, i) => `<li data-i="${i}">${esc(f)}</li>`).join('');
  const show = async i => {
    ul.querySelectorAll('li').forEach(li => li.classList.toggle('on', +li.dataset.i === i));
    const f = OUTS.logs[i], s = await (await fetch('data/logs/' + f)).text();
    $('#log-view').innerHTML = f.endsWith('.tsv') ? tableHTML(s.trim().split('\n').map(l => l.split('\t')), false) + `<p class="meta"><a href="data/logs/${f}" download>Download</a></p>` : `<pre>${esc(s)}</pre>`;
  };
  ul.querySelectorAll('li').forEach(li => li.onclick = () => show(+li.dataset.i));
  show(OUTS.logs.findIndex(f => f.startsWith('DDD1644_image')));
};

// ---------------------------------------------------------------- verification
let VER = null, APPR = null;
const LSKEY = 'milton-approvals-v1';
function localAppr() { try { return JSON.parse(localStorage.getItem(LSKEY) || '{}'); } catch (e) { return {}; } }
function status(key) { const l = $('#ver-review').checked ? localAppr()[key] : null; return (l || APPR.records[key] || { status: 'pending' }); }
INIT.verify = async () => {
  VER = await getJSON('data/verification.json'); APPR = await getJSON('data/approvals.json');
  const notes = VER.collation.notes.map(n => `<li>${esc(n)}</li>`).join('');
  $('#ver-notes').innerHTML = `<p><b>Coverage and policy (from the log):</b></p><ul>${notes}</ul>`;
  const summary = () => {
    const out = ['collation', 'gaps', 'keying', 'errata'].map(k => { const rs = VER[k].records; const c = { approved: 0, revised: 0, pending: 0 }; rs.forEach(r => c[status(k + ':' + r._id).status]++); return `<tr><td>${esc(VER[k].file)}</td><td class="num">${rs.length}</td><td class="num">${c.approved}</td><td class="num">${c.revised}</td><td class="num">${c.pending}</td></tr>`; }).join('');
    $('#ver-summary').innerHTML = `<table><tr><th>Log</th><th>Records</th><th>Approved</th><th>Revised</th><th>Pending approval</th></tr>${out}</table>`;
  };
  const kcols = { collation: ['previous_corpus_reading', 'image_reading(corpus now)'], gaps: ['TCP gap (A50883)', 'reading in University of California copy'], keying: ['TCP_reading', 'corrected'], errata: ['original_reading', 'corrected_or_retained_reading'] };
  let cur = null;
  const list = () => {
    const lg = $('#ver-log').value, part = $('#ver-part').value, stf = $('#ver-status').value, [a, b] = kcols[lg];
    const rs = VER[lg].records.filter(r => (!part || r.part === part) && (!stf || status(lg + ':' + r._id).status === stf));
    $('#ver-list').innerHTML = rs.map(r => { const st = status(lg + ':' + r._id).status; return `<div class="vrow" data-id="${esc(r._id)}"><span>${esc(lg === 'keying' ? '' : r._id)}</span><span class="rd">${esc(r[a] || '')} → <b>${esc(r[b] || '')}</b><br><small class="meta">${esc([r.part, r.printed_page || r['location (printed page, line)'] || r.printed_location, r.type || r.basis || ''].filter(Boolean).join(' · ').slice(0, 90))}</small></span><span class="st ${st}">${st}</span></div>`; }).join('') || '<p class="meta" style="padding:10px">No records.</p>';
    $('#ver-list').querySelectorAll('.vrow').forEach(el => el.onclick = () => show(lg, el.dataset.id));
  };
  const show = (lg, id) => {
    cur = { lg, id }; const r = VER[lg].records.find(x => x._id === id), key = lg + ':' + id, st = status(key);
    $('#ver-list').querySelectorAll('.vrow').forEach(el => el.classList.toggle('on', el.dataset.id === id));
    const fields = VER[lg].columns.map(c => `<tr><th>${esc(c)}</th><td>${esc(r[c] || '')}</td></tr>`).join('');
    const pg = r['scan_page(djvu)'];
    const img = pg ? `<p class="meta">Page image: University of California copy, djvu page ${esc(pg)} (public domain, via Wikimedia Commons). <a href="${VER.page_link.replace('{p}', pg)}" target="_blank">Open page with transcription</a> · <a href="${VER.copy_1644}" target="_blank">HathiTrust copy</a></p><img class="pgimg" loading="lazy" src="${VER.page_image.replace('{p}', pg)}" alt="page ${esc(pg)}">` : (lg === 'gaps' || lg === 'keying' ? `<p class="meta">Source copy: <a href="${VER.copy_areo}" target="_blank">University of California copy (HathiTrust)</a>; EEBO (Thomason) images for keying checks.</p>` : '');
    const rev = $('#ver-review').checked ? `<div class="controls"><button class="btn" id="ap-ok">Approve</button><button class="btn" id="ap-rev" style="background:#9a6b12">Needs revision</button><input id="ap-note" placeholder="note (optional)" value="${esc(st.note || '')}"></div>` : '';
    $('#ver-view').innerHTML = `<h2 style="margin-top:0">${esc(lg === 'keying' ? r._id + ' → ' + r.corrected : id)} <span class="st ${st.status}">${st.status}${st.date ? ' · ' + esc(st.date) : ''}</span></h2>${rev}<table>${fields}</table>${img}`;
    if (rev) {
      const save = s2 => { const L = localAppr(); L[key] = { status: s2, date: new Date().toISOString().slice(0, 10), note: $('#ap-note').value }; localStorage.setItem(LSKEY, JSON.stringify(L)); summary(); list(); show(lg, id); };
      $('#ap-ok').onclick = () => save('approved'); $('#ap-rev').onclick = () => save('revised');
    }
  };
  $('#ver-review').onchange = () => { $('#ver-export').style.display = $('#ver-review').checked ? '' : 'none'; summary(); list(); if (cur) show(cur.lg, cur.id); };
  $('#ver-export').onclick = () => {
    const merged = { _about: APPR._about, records: Object.assign({}, APPR.records, localAppr()) };
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(merged, null, 1)], { type: 'application/json' })); a.download = 'approvals.json'; a.click();
  };
  ['#ver-log', '#ver-part', '#ver-status'].forEach(x => $(x).onchange = () => { $('#ver-part').disabled = $('#ver-log').value !== 'collation'; list(); });
  summary(); list();
};
INIT.repro = async () => {
  const s = await (await fetch('data/tables.sha256')).text();
  $('#repro-sums').innerHTML = `<table><tr><th>Table</th><th>SHA-256</th></tr>${s.trim().split('\n').map(l => { const [h, f] = l.split(/\s+/); return `<tr><td>${esc(f)}</td><td><code>${esc(h)}</code></td></tr>`; }).join('')}</table>`;
};

// ---------------------------------------------------------------- start
(async () => {
  META = await getJSON('data/corpora.json');
  window.addEventListener('hashchange', route); route();
})();

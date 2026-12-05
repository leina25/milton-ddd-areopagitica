# -*- coding: utf-8 -*-
"""
Build the static website (GitHub Pages) from the corpus and the analysis output.

    python scripts/build_site.py

Writes docs/data/ (JSON, CSV, SVG, logs). The page itself is docs/index.html + docs/assets/.
Run reproduce.py first so that output/ is current. Standard library only.
"""
import collections, csv, glob, json, math, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *a: os.path.join(ROOT, *a)
OUT = J('docs', 'data')
SEP = '=' * 70
CFG = json.load(open(J('config', 'settings.json'), encoding='utf-8'))
TOK = re.compile(CFG['token_regex'])
_NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
def _norm(t):
    for r_, b_ in _NORM: t = r_.sub(b_, t)
    return t


def rd(p): return open(p, encoding='utf-8').read()
def tokens(t): return [w.lower().replace('\u2019', "'") for w in TOK.findall(_norm(t))]
def body_after_sep(p):
    t = rd(p)
    head, _, body = t.partition(SEP)
    return head.strip().lstrip('#').strip(), body.strip()
def read_tsv(p):
    with open(p, encoding='utf-8') as f:
        rows = list(csv.reader(f, delimiter='\t'))
    return [dict(zip(rows[0], r)) for r in rows[1:]]
def paras(text):
    return [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
def short_source(head):
    m = re.search(r'EEBO-TCP A\d+(?: \(Wing [^;)]+)?', head)
    return (m.group(0) + (')' if '(' in m.group(0) else '')) if m else head.splitlines()[0][:120]


def dump(name, obj):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    for sub in ('texts', 'tables', 'figures', 'logs'):
        os.makedirs(os.path.join(OUT, sub))

    # ---------------------------------------------------------------- corpora
    S = lambda f: read_tsv(J('corpus', 'sentences', f))
    main_units = {
        'DDD1643': [{'n': int(r['No.']), 'p': int(r['Para']), 't': r['Sentence']} for r in S('DDD1643_sentences.tsv')],
        'DDD1644_epistle': [{'n': int(r['No.']), 'p': int(r['Para']), 't': r['Sentence']} for r in S('DDD1644_epistle_sentences.tsv')],
        'DDD1644_body': [{'n': int(r['No.']), 'b': r['Book'], 'c': r['Chapter'], 'p': int(r['Para']), 't': r['Sentence']} for r in S('DDD1644_body_sentences.tsv')],
        'AREO1644': [{'n': int(r['No.']), 'p': int(r['Para']), 't': r['Sentence']} for r in S('AREO1644_sentences.tsv')],
    }
    inp = lambda k: rd(J('corpus', 'input', k + '.txt'))
    corpora = [
        dict(id='DDD1643', title='The Doctrine and Discipline of Divorce (1643, 1st ed.)', short='DDD 1643', group='Milton',
             source='EEBO-TCP A70591 (Wing M2108); 2 printed errata applied', license='CC0 (TCP)', analysis=inp('DDD1643'), units=main_units['DDD1643'], unit='sentence'),
        dict(id='DDD1644_epistle', title="DDD 1644 (2nd ed.), epistle 'To the Parlament'", short='DDD 1644 epistle', group='Milton',
             source='1644 ed. (Wing M2109) collated with UC copy page images (HathiTrust uc1.31175035188625)', license='CC BY-SA 4.0', analysis=inp('DDD1644_epistle'), units=main_units['DDD1644_epistle'], unit='sentence'),
        dict(id='DDD1644_body', title='DDD 1644 (2nd ed.), Books I-II', short='DDD 1644 body', group='Milton',
             source='1644 ed. (Wing M2109) collated with UC copy page images (HathiTrust uc1.31175035188625)', license='CC BY-SA 4.0', analysis=inp('DDD1644_BookI') + '\n\n' + inp('DDD1644_BookII'), units=main_units['DDD1644_body'], unit='sentence'),
        dict(id='AREO1644', title='Areopagitica (1644)', short='Areopagitica', group='Milton',
             source='EEBO-TCP A50883 (Wing M2092); 15 gaps restored, 35 keying errors checked', license='CC0 (TCP)', analysis=inp('AREO1644'), units=main_units['AREO1644'], unit='sentence'),
    ]
    extra = [('control', 'BUCER1644_To_the_Parlament.txt', 'BUCER1644', "Epistle 'To the Parlament', The Judgement of Martin Bucer (1644)", 'Bucer epistle', 'Control: Milton epistles'),
             ('control', 'TETRA1645_To_the_Parlament.txt', 'TETRA1645', "Epistle 'To the Parlament', Tetrachordon (1645)", 'Tetrachordon epistle', 'Control: Milton epistles'),
             ('topic_control', 'WILLIAMS1644_Bloudy_Tenent.txt', 'WILLIAMS1644', 'Roger Williams, The Bloudy Tenent (1644)', 'Williams', 'Control: 1644 toleration pamphlets'),
             ('topic_control', 'ROBINSON1644_Liberty_of_Conscience.txt', 'ROBINSON1644', 'Henry Robinson, Liberty of Conscience (1644)', 'Robinson', 'Control: 1644 toleration pamphlets'),
             ('topic_control', 'WALWYN1644_Compassionate_Samaritane.txt', 'WALWYN1644', 'William Walwyn, The Compassionate Samaritane, 2nd ed. (1644)', 'Walwyn', 'Control: 1644 toleration pamphlets')]
    for sub, fn, cid, title, short, group in extra:
        head, body = body_after_sep(J('corpus', sub, fn))
        corpora.append(dict(id=cid, title=title, short=short, group=group, source=short_source(head),
                            license='CC0 (TCP)', analysis=body, units=[{'n': i + 1, 'p': i + 1, 't': t} for i, t in enumerate(paras(body))], unit='paragraph'))

    index = []
    for c in corpora:
        ntok = len(tokens(c['analysis']))
        dump(f"texts/{c['id']}.json", {'id': c['id'], 'unit': c['unit'], 'units': c['units'], 'analysis': c['analysis']})
        index.append({k: c[k] for k in ('id', 'title', 'short', 'group', 'source', 'license', 'unit')} | {'tokens': ntok, 'units': len(c['units'])})

    fams = []
    with open(J('config', 'families.tsv'), encoding='utf-8') as f:
        next(f)
        for line in f:
            if line.strip():
                k, lab, rx, *note = line.rstrip('\n').split('\t')
                fams.append({'id': k, 'label': lab, 're': rx, 'note': (note[0] if note else '')})
    stop = sorted(set(w.strip() for w in open(J('config', 'stopwords.txt'), encoding='utf-8') if w.strip() and not w.startswith('#')))
    dump('corpora.json', {'corpora': index, 'families': fams, 'stopwords': stop, 'settings': CFG})

    # ---------------------------------------------------------------- alignment 1643 <-> 1644 body (same method as milton_pipeline.py)
    s43, s44 = main_units['DDD1643'], main_units['DDD1644_body']
    d43 = [tokens(u['t']) for u in s43]; d44 = [tokens(u['t']) for u in s44]
    docs = d43 + d44; n = len(docs)
    df = collections.Counter(w for d in docs for w in set(d))
    idf = {w: math.log((1 + n) / (1 + k)) + 1 for w, k in df.items()}
    def vec(d):
        cc = collections.Counter(d); v = {w: k * idf[w] for w, k in cc.items()}
        nr = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / nr for w, x in v.items()}
    v43 = [vec(d) for d in d43]; v44 = [vec(d) for d in d44]
    inv = collections.defaultdict(list)
    for j, v in enumerate(v44):
        for w, x in v.items(): inv[w].append((j, x))
    a43 = []; best44 = [0.0] * len(v44); arg44 = [None] * len(v44)
    for i, v in enumerate(v43):
        sc = collections.defaultdict(float)
        for w, x in v.items():
            for j, y in inv[w]: sc[j] += x * y
        j = max(sc, key=sc.get) if sc else None
        a43.append([j, round(sc[j], 4) if j is not None else 0.0])
        for jj, s in sc.items():
            if s > best44[jj]: best44[jj] = s; arg44[jj] = i
    a44 = [[arg44[j], round(best44[j], 4)] for j in range(len(v44))]
    # Official counts are in output/tables/TH_3.5.csv; per-pair scores here are rounded to 4 decimals for display.
    dump('alignment.json', {'a43': a43, 'a44': a44, 'thresholds': CFG['alignment']})

    # ---------------------------------------------------------------- tables, figures, logs
    tables = []
    for p in sorted(glob.glob(J('output', 'tables', '*.csv'))):
        name = os.path.basename(p)
        with open(p, encoding='utf-8-sig') as f:
            title = next(csv.reader(f))[0]
        shutil.copy(p, os.path.join(OUT, 'tables', name))
        tables.append({'file': name, 'title': title})
    figs = []
    for p in sorted(glob.glob(J('output', 'figures', '*.svg'))):
        shutil.copy(p, os.path.join(OUT, 'figures', os.path.basename(p))); figs.append(os.path.basename(p))
    logs = []
    for p in sorted(glob.glob(J('corpus', 'logs', '*'))):
        shutil.copy(p, os.path.join(OUT, 'logs', os.path.basename(p))); logs.append(os.path.basename(p))
    dump('outputs.json', {'tables': tables, 'figures': figs, 'logs': logs})

    # ---------------------------------------------------------------- verification (AI-assisted collation, researcher approval)
    def tsv_records(fn, key):
        notes, recs = [], []
        with open(J('corpus', 'logs', fn), encoding='utf-8') as f:
            rows = list(csv.reader(f, delimiter='\t'))
        head = rows[0]
        for r in rows[1:]:
            if not r or not any(x.strip() for x in r):
                continue
            if r[0].startswith('#'):
                notes.append(r[0].lstrip('# ').strip()); continue
            d = dict(zip(head, r)); d['_id'] = d[key]; recs.append(d)
        return {'file': fn, 'columns': head, 'notes': notes, 'records': recs}
    ver = {
        'collation': tsv_records('DDD1644_image_collation_2026-11-28.tsv', 'record_id'),
        'gaps': tsv_records('AREO1644_gap_verification_2026-11-30.tsv', 'id'),
        'keying': tsv_records('AREO1644_keying_corrections.tsv', 'TCP_reading'),
        'errata': tsv_records('DDD1644_BookII_errata_log_v2.tsv', 'record_id'),
        'page_image': 'https://commons.wikimedia.org/w/thumb.php?f=The_Doctrine_and_Discipline_of_Divorce_-_Milton_(1644).djvu&page={p}&w=900',
        'page_link': 'https://en.wikisource.org/wiki/Page:The_Doctrine_and_Discipline_of_Divorce_-_Milton_(1644).djvu/{p}',
        'copy_1644': 'https://hdl.handle.net/2027/uc1.31175035188625',
        'copy_areo': 'https://catalog.hathitrust.org/Record/100158354',
    }
    dump('verification.json', ver)
    ap = J('verification', 'approvals.json')
    shutil.copy(ap, os.path.join(OUT, 'approvals.json'))
    # reproducibility: reference checksums
    shutil.copy(J('expected', 'tables.sha256'), os.path.join(OUT, 'tables.sha256'))
    print('verification records:', {k: len(v['records']) for k, v in ver.items() if isinstance(v, dict)})
    print('site data:', len(index), 'texts,', len(tables), 'tables,', len(figs), 'figures,', len(logs), 'logs')


if __name__ == '__main__':
    main()

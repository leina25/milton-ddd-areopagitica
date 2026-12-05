# -*- coding: utf-8 -*-
"""
공기어 비교: (1) truth — 아레오파기티카 대 1644년 관용론 3편, (2) judgement — 1644 증보판 대 아레오파기티카,
(3) conscience — 아레오파기티카 대 관용론. 앞뒤 5어 내용어(stopwords 제외, 표제어군으로 묶음), 최소 빈도 2.
각 공기어에 대해 두 코퍼스의 공기 빈도를 LL로 비교해 어느 쪽에 특징적인지 표시한다.
실행: python scripts/collocates_compare.py  → output/tables/COLL_1_truth.csv, COLL_2_judgement.csv, COLL_3_conscience.csv
"""
import os, re, csv, json, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda *a: os.path.join(ROOT, *a)
CFG = json.load(open(J('config', 'settings.json'), encoding='utf-8')); TOK = re.compile(CFG['token_regex']); SEP = '=' * 70
_NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
def _norm(t):
    for r_, b_ in _NORM: t = r_.sub(b_, t)
    return t
def tokens(t): return [w.lower().replace('\u2019', "'") for w in TOK.findall(_norm(t))]
def rd(p): return open(p, encoding='utf-8').read()
FAM = {}
for line in rd(J('config', 'families.tsv')).splitlines()[1:]:
    if line.strip(): k, l, rx, *_ = line.split('\t'); FAM[k] = re.compile(rx)
STOP = set(w.strip().lower() for w in rd(J('config', 'stopwords.txt')).split() if w.strip())
FK = [k for k in FAM if not k.startswith('sf_') and k not in ('public', 'private', 'media', 'cognitive', 'relational', 'law_ext')]
def norm(w):
    for k in FK:
        if FAM[k].fullmatch(w): return k
    return w
def tc(fn): return rd(J('corpus', 'topic_control', fn)).split(SEP, 1)[1]
T = {'ED': tokens(rd(J('corpus', 'input', 'DDD1644_epistle.txt'))) + tokens(rd(J('corpus', 'input', 'DDD1644_BookI.txt'))) + tokens(rd(J('corpus', 'input', 'DDD1644_BookII.txt'))),
     'AREO': tokens(rd(J('corpus', 'input', 'AREO1644.txt'))),
     'TOL': tokens(tc('WILLIAMS1644_Bloudy_Tenent.txt')) + tokens(tc('ROBINSON1644_Liberty_of_Conscience.txt')) + tokens(tc('WALWYN1644_Compassionate_Samaritane.txt'))}
def coll(toks, fam, win=5):
    r = FAM[fam]; c = {}; n = 0
    for i, w in enumerate(toks):
        if r.fullmatch(w):
            n += 1; seen = set()
            for j in range(max(0, i - win), min(len(toks), i + win + 1)):
                if j == i: continue
                u = toks[j]
                if u in STOP or len(u) < 3 or r.fullmatch(u): continue
                u = norm(u)
                if u in seen: continue
                seen.add(u); c[u] = c.get(u, 0) + 1
    return c, n
def LL(a, b, n1, n2):
    e1 = n1 * (a + b) / (n1 + n2); e2 = n2 * (a + b) / (n1 + n2); s = 0.0
    if a: s += a * math.log(a / e1)
    if b: s += b * math.log(b / e2)
    return 2 * s
def star(x): return '****' if x >= 15.13 else '***' if x >= 10.83 else '**' if x >= 6.63 else '*' if x >= 3.84 else ''
def compare(fam, A, B, name, title, top=15):
    ca, na = coll(T[A], fam); cb, nb = coll(T[B], fam)
    rows = []
    for w in sorted(set(ca) | set(cb)):  # 동률은 알파벳순(재현성)
        a, b = ca.get(w, 0), cb.get(w, 0)
        if a + b < 3: continue
        ll = LL(a, b, na, nb); side = A if a / na > b / nb else B
        rows.append((w, a, round(a / na * 100, 1), b, round(b / nb * 100, 1), ll, side))
    rows.sort(key=lambda r: -r[5])
    out = [[f'출현 수 {A} {na}, {B} {nb}'], ['공기어', f'{A} 공기 수', f'{A} 출현 100회당', f'{B} 공기 수', f'{B} 출현 100회당', 'LL', '특징적인 쪽']]
    out += [[r[0], r[1], r[2], r[3], r[4], f'{r[5]:.2f}{star(r[5])}', r[6]] for r in rows[:top]]
    topA = sorted(ca.items(), key=lambda x: -x[1])[:12]; topB = sorted(cb.items(), key=lambda x: -x[1])[:12]
    out += [[], [f'{A} 상위 공기어', ', '.join(f'{w}({c})' for w, c in topA)], [f'{B} 상위 공기어', ', '.join(f'{w}({c})' for w, c in topB)]]
    with open(J('output', 'tables', name + '.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        wr = csv.writer(fh); wr.writerow([title]); wr.writerows(out)
os.makedirs(J('output', 'tables'), exist_ok=True)
compare('truth', 'AREO', 'TOL', 'COLL_1_truth', 'truth의 공기어: 아레오파기티카 대 1644년 관용론 3편 (앞뒤 5어)')
compare('judgement', 'ED', 'AREO', 'COLL_2_judgement', 'judgement의 공기어: 1644 증보판 대 아레오파기티카 (앞뒤 5어)')
compare('conscience', 'AREO', 'TOL', 'COLL_3_conscience', 'conscience의 공기어: 아레오파기티카 대 1644년 관용론 3편 (앞뒤 5어)')
print('완료: COLL 3개')

# -*- coding: utf-8 -*-
"""
용례 문맥 비교(사람 코더 없이 '지속' 주장을 점검하는 공개 방법)
실행: python scripts/usage_context.py   (milton_pipeline.py를 먼저 실행)
방법: 각 개념어의 출현마다 앞뒤 5어 안의 내용어(config/stopwords.txt 제외, 표제어군으로 묶음)를 집합으로 모아
      두 코퍼스의 평균 문맥 벡터 사이 코사인 유사도를 구한다. 출현 위치의 코퍼스 표지를 무작위로 바꾸어(5,000회, seed 1644)
      '같은 용법에서 나온 두 집단'이라면 얻을 유사도 분포를 만들고, 관측값이 그 분포의 하위 몇 %인지(p)를 본다.
      p가 작으면 두 텍스트에서 문맥이 달라졌다는 뜻이고, p가 크면 문맥 차이가 검출되지 않았다는 뜻이다(같다는 증명은 아님).
      표본이 작은 어휘는 검정력이 낮으므로 출현 수를 함께 보고한다.
결과: output/tables/USAGE_1_context_permutation.csv
"""
import os, re, csv, json, math, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *a: os.path.join(ROOT, *a)
CFG = json.load(open(J('config', 'settings.json'), encoding='utf-8'))
TOK = re.compile(CFG['token_regex'])
_NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
def _norm(t):
    for r_, b_ in _NORM: t = r_.sub(b_, t)
    return t
def tokens(t): return [w.lower().replace('\u2019', "'") for w in TOK.findall(_norm(t))]
def rd(p): return open(p, encoding='utf-8').read()
FAM = {}
with open(J('config', 'families.tsv'), encoding='utf-8') as fh0:
    next(fh0)
    for line in fh0:
        if line.strip():
            k, l, rx, *_ = line.rstrip('\n').split('\t'); FAM[k] = re.compile(rx)
STOP = set(w.strip().lower() for w in rd(J('config', 'stopwords.txt')).split() if w.strip())
T = {'1643': tokens(rd(J('corpus', 'input', 'DDD1643.txt'))),
     'BODY': tokens(rd(J('corpus', 'input', 'DDD1644_BookI.txt'))) + tokens(rd(J('corpus', 'input', 'DDD1644_BookII.txt'))),
     'EP': tokens(rd(J('corpus', 'input', 'DDD1644_epistle.txt'))),
     'AREO': tokens(rd(J('corpus', 'input', 'AREO1644.txt')))}
T['ED'] = T['EP'] + T['BODY']
FKEYS = [k for k in FAM if not k.startswith('sf_') and k not in ('public', 'private', 'media', 'cognitive', 'relational', 'law_ext')]
def norm(w):
    for k in FKEYS:
        if FAM[k].fullmatch(w): return k
    return w
def contexts(toks, fam, win=5):
    r = FAM[fam]; out = []
    for i, w in enumerate(toks):
        if r.fullmatch(w):
            ctx = set()
            for j in range(max(0, i - win), min(len(toks), i + win + 1)):
                if j == i: continue
                u = toks[j]
                if u in STOP or len(u) < 3 or r.fullmatch(u): continue
                ctx.add(norm(u))
            out.append(ctx)
    return out
def centroid(cs, vocab):
    v = [0.0] * len(vocab)
    for c in cs:
        for w in c: v[vocab[w]] += 1
    n = len(cs) or 1; return [x / n for x in v]
def cos(a, b):
    na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b)); return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0
rng = random.Random(1644); R = 5000
rows = []
for fam in ['conscience', 'liberty', 'judgement', 'reason', 'truth', 'charity', 'free', 'authority']:
    for a, b in (('1643', 'BODY'), ('ED', 'AREO')):
        A = contexts(T[a], fam); B = contexts(T[b], fam)
        if len(A) < 5 or len(B) < 5:
            rows.append([fam, a + '↔' + b, len(A), len(B), '', '', '', '출현 5회 미만']); continue
        allc = A + B; vocab = {w: i for i, w in enumerate(sorted(set().union(*allc)))}
        obs = cos(centroid(A, vocab), centroid(B, vocab))
        null = []
        for _ in range(R):
            idx = list(range(len(allc))); rng.shuffle(idx)
            A2 = [allc[i] for i in idx[:len(A)]]; B2 = [allc[i] for i in idx[len(A):]]
            null.append(cos(centroid(A2, vocab), centroid(B2, vocab)))
        null.sort(); p = sum(1 for x in null if x <= obs) / R
        verdict = '문맥 차이 검출(p<.05)' if p < .05 else '문맥 차이 미검출'
        rows.append([fam, a + '↔' + b, len(A), len(B), f'{obs:.3f}', f'{sum(null) / R:.3f}', f'{p:.3f}', verdict])
os.makedirs(J('output', 'tables'), exist_ok=True)
with open(J('output', 'tables', 'USAGE_1_context_permutation.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh); w.writerow(['개념어 용례 문맥의 순열 검정 (앞뒤 5어 내용어, 5,000회)'])
    w.writerow(['개념어', '비교', '출현 수 A', '출현 수 B', '관측 코사인', '순열 평균', 'p(관측값 이하 비율)', '판정']); w.writerows(rows)
print('완료: USAGE_1')

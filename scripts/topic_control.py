# -*- coding: utf-8 -*-
"""
주제 대조군 분석: 『아레오파기티카』의 어휘 특징이 밀턴 고유의 것인지, 1644년 관용론·양심의 자유 팸플릿의 공통 언어인지 본다.
실행: python scripts/topic_control.py   (milton_pipeline.py를 먼저 실행해 corpus/input을 만든다)
대조 코퍼스(corpus/topic_control, 모두 EEBO-TCP, CC0):
  WIL  Roger Williams, The Bloudy Tenent (1644)        A66445  윌리엄스가 쓴 부분만
  ROB  [Henry Robinson], Liberty of Conscience (1644)  A91883
  WAL  [William Walwyn], The Compassionate Samaritane (2판, 1644 표제/1645.1) A97096
  TOL  세 편 합산
결과: output/tables/TOPIC_1_families.csv, TOPIC_2_verdicts.csv, TOPIC_3_profiles.csv
판정 규칙(TOPIC_2): 『아레오파기티카』(AREO)와 1644 증보판(ED)의 차이가 있는 어휘에 대해
  - AREO가 TOL보다도 유의하게 높고(LL>=3.84) 블록 부트스트랩 구간이 0을 포함하지 않으면 '밀턴(아레오) 고유'
  - AREO와 TOL의 차이가 유의하지 않고 TOL이 ED보다 유의하게 높으면 '관용론 공통'
  - 그 밖은 '판정 보류'
"""
import os, re, csv, json, math, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *a: os.path.join(ROOT, *a)
CFG = json.load(open(J('config', 'settings.json'), encoding='utf-8'))
TOK = re.compile(CFG['token_regex']); SEP = '=' * 70
_NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
def _norm(t):
    for r_, b_ in _NORM: t = r_.sub(b_, t)
    return t
def tokens(t): return [w.lower().replace('\u2019', "'") for w in TOK.findall(_norm(t))]
FAM = {}; LAB = {}
with open(J('config', 'families.tsv'), encoding='utf-8') as fh0:
    next(fh0)
    for line in fh0:
        if line.strip():
            k, l, rx, *_ = line.rstrip('\n').split('\t'); FAM[k] = re.compile(rx); LAB[k] = l
def rd(p): return open(p, encoding='utf-8').read()
def tc(fn): return rd(J('corpus', 'topic_control', fn)).split(SEP, 1)[1]
T = {'EP': tokens(rd(J('corpus', 'input', 'DDD1644_epistle.txt'))),
     'BODY': tokens(rd(J('corpus', 'input', 'DDD1644_BookI.txt'))) + tokens(rd(J('corpus', 'input', 'DDD1644_BookII.txt'))),
     'AREO': tokens(rd(J('corpus', 'input', 'AREO1644.txt'))),
     'WIL': tokens(tc('WILLIAMS1644_Bloudy_Tenent.txt')),
     'ROB': tokens(tc('ROBINSON1644_Liberty_of_Conscience.txt')),
     'WAL': tokens(tc('WALWYN1644_Compassionate_Samaritane.txt'))}
T['ED'] = T['EP'] + T['BODY']; T['TOL'] = T['WIL'] + T['ROB'] + T['WAL']
def f(toks, fam): r = FAM[fam]; return sum(1 for w in toks if r.fullmatch(w))
def LL(a, b, n1, n2):
    e1 = n1 * (a + b) / (n1 + n2); e2 = n2 * (a + b) / (n1 + n2); s = 0.0
    if a: s += a * math.log(a / e1)
    if b: s += b * math.log(b / e2)
    return 2 * s
def LR(a, b, n1, n2): return math.log2(((a or .5) / n1) / ((b or .5) / n2))
def star(ll): return '****' if ll >= 15.13 else '***' if ll >= 10.83 else '**' if ll >= 6.63 else '*' if ll >= 3.84 else ''
r2 = lambda x: f'{x:.2f}'
B = 500; R = 2000; rng = random.Random(1644)
def blocks(toks): return [toks[i:i + B] for i in range(0, len(toks), B)]
def ci(t1, t2, fam):
    r = FAM[fam]
    k1 = [(sum(1 for w in b if r.fullmatch(w)), len(b)) for b in blocks(t1)]; k2 = [(sum(1 for w in b if r.fullmatch(w)), len(b)) for b in blocks(t2)]
    vals = []
    for _ in range(R):
        s1 = [k1[rng.randrange(len(k1))] for _ in k1]; s2 = [k2[rng.randrange(len(k2))] for _ in k2]
        vals.append(LR(sum(x for x, _ in s1), sum(x for x, _ in s2), sum(y for _, y in s1), sum(y for _, y in s2)))
    vals.sort(); return vals[int(R * .025)], vals[int(R * .975) - 1]
OUT = J('output', 'tables'); os.makedirs(OUT, exist_ok=True)
def save(name, title, head, rows):
    with open(os.path.join(OUT, name + '.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh); w.writerow([title]); w.writerow(head); w.writerows(rows)
FAMS = ['truth', 'knowledge', 'learning', 'reading', 'book', 'licence', 'printing', 'errour', 'wisdom', 'conscience', 'liberty', 'free', 'reason', 'judgement', 'authority', 'law', 'charity', 'custom', 'nature', 'scripture', 'god', 'public', 'parlament', 'reform', 'ye_you']
CS = ['ED', 'AREO', 'WIL', 'ROB', 'WAL', 'TOL']
rows = [['토큰 수'] + [len(T[c]) for c in CS] + ['', '', '', '', '']]
res = {}
for fam in FAMS:
    v = {c: f(T[c], fam) for c in CS}; n = {c: len(T[c]) for c in CS}
    ll_at = LL(v['AREO'], v['TOL'], n['AREO'], n['TOL']); ll_te = LL(v['TOL'], v['ED'], n['TOL'], n['ED']); ll_ae = LL(v['AREO'], v['ED'], n['AREO'], n['ED'])
    lo, hi = ci(T['AREO'], T['TOL'], fam)
    lr = LR(v['AREO'], v['TOL'], n['AREO'], n['TOL'])
    res[fam] = dict(v=v, n=n, ll_at=ll_at, ll_te=ll_te, ll_ae=ll_ae, lr=lr, lo=lo, hi=hi)
    rows.append([LAB[fam]] + [f"{v[c] / n[c] * 1000:.2f} ({v[c]})" for c in CS] + [r2(ll_ae) + star(ll_ae) + (' 아레오↑' if v['AREO'] / n['AREO'] > v['ED'] / n['ED'] else ' 증보판↑'), r2(ll_at) + star(ll_at) + (' 아레오↑' if v['AREO'] / n['AREO'] > v['TOL'] / n['TOL'] else ' 관용론↑'), f'{lr:+.2f} [{lo:+.2f}, {hi:+.2f}]', r2(ll_te) + star(ll_te) + (' 관용론↑' if v['TOL'] / n['TOL'] > v['ED'] / n['ED'] else ' 증보판↑')])
save('TOPIC_1_families', '1644 증보판·아레오파기티카와 1644년 관용론 팸플릿 세 편 (/1,000어, 괄호 원빈도)',
     ['어휘(군)', '1644 증보판 전체', '아레오파기티카', 'Williams', 'Robinson', 'Walwyn', '관용론 3편 합', 'LL 아레오↔증보판', 'LL 아레오↔관용론', 'Log Ratio 아레오/관용론 [95% 블록 부트스트랩]', 'LL 관용론↔증보판'], rows)
rows = []
for fam in FAMS:
    x = res[fam]; ra = x['v']['AREO'] / x['n']['AREO']; re_ = x['v']['ED'] / x['n']['ED']; rt = x['v']['TOL'] / x['n']['TOL']
    if x['ll_ae'] < 3.84: verdict = '아레오와 증보판 차이 없음(비교 대상 아님)'
    elif ra > re_:
        if ra > rt and x['ll_at'] >= 3.84 and x['lo'] > 0: verdict = '밀턴(아레오) 고유: 관용론보다도 높음'
        elif x['ll_at'] < 3.84 and rt > re_ and x['ll_te'] >= 3.84: verdict = '관용론 공통: 관용론과 구분되지 않음'
        else: verdict = '판정 보류'
    else:
        if ra < rt and x['ll_at'] >= 3.84 and x['hi'] < 0: verdict = '아레오에서만 낮음: 관용론보다도 낮음'
        elif x['ll_at'] < 3.84 and rt < re_ and x['ll_te'] >= 3.84: verdict = '관용론 공통: 관용론도 증보판보다 낮음'
        else: verdict = '판정 보류'
    rows.append([LAB[fam], r2(re_ * 1000), r2(ra * 1000), r2(rt * 1000), verdict])
save('TOPIC_2_verdicts', '아레오파기티카의 어휘 변화는 밀턴 고유인가, 1644년 관용론의 공통 언어인가', ['어휘(군)', '증보판 /1,000', '아레오 /1,000', '관용론 /1,000', '판정'], rows)
P = ['truth', 'knowledge', 'reading', 'book', 'licence', 'learning', 'conscience', 'liberty', 'reason', 'law', 'charity', 'custom', 'errour', 'judgement', 'authority']
def vec(toks): n = len(toks); return [f(toks, fam) / n * 1000 for fam in P]
def cos(a, b):
    na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b)); return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0
V = {c: vec(T[c]) for c in CS}
rows = [[a + ' ↔ ' + b, r2(cos(V[a], V[b]))] for a, b in [('AREO', 'ED'), ('AREO', 'TOL'), ('AREO', 'WIL'), ('AREO', 'ROB'), ('AREO', 'WAL'), ('ED', 'TOL'), ('WIL', 'ROB'), ('WIL', 'WAL'), ('ROB', 'WAL')]]
save('TOPIC_3_profiles', '개념 어휘 프로파일 유사도(15개 어휘군 1,000어당 빈도 벡터의 코사인)', ['비교', '유사도'], rows)
print('완료: TOPIC 3개')

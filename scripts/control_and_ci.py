# -*- coding: utf-8 -*-
"""
보조 분석: (A) 의회 헌정 서한 대조군 비교, (B) 블록 부트스트랩 신뢰구간
실행: python scripts/control_and_ci.py   (milton_pipeline.py를 먼저 실행해 corpus/input을 만든다)
요구: Python 3.8 이상, 표준 라이브러리만 사용. 결과: output/tables/CTRL_*.csv, CI_*.csv

A. 대조군: 밀턴이 같은 시기 의회에 바친 다른 두 서한
   - BUCER1644: 『이혼에 관한 마르틴 부처의 판단』(1644.8) "To the Parlament"
   - TETRA1645: 『테트라코르돈』(1645.3) "To the PARLAMENT"
   1644년 2월 헌정 서한(EP)의 특징이 이 서한만의 것인지, 의회 헌정 서한이라는 장르의 공통성인지 본다.
   어휘 프로파일 유사도 = 표 1.1의 8개 어휘(군) 1,000어당 빈도 벡터의 코사인 유사도(정의를 명시함).
   기준선 = 1644 본문에서 서한과 같은 길이의 연속 구간을 무작위로 1,000번 뽑아 같은 값을 계산(seed 고정).
B. 신뢰구간: 각 코퍼스를 500어 블록으로 나누고 블록을 복원추출(2,000회, seed 고정)해
   Log Ratio(log2 상대빈도 비, 0.5 보정)의 95% 구간을 구한다. 구간이 ±1(두 배 차이)을 넘으면
   "차이를 확인하지 못했지만 두 배 이상의 차이도 배제하지 못한다"로 읽는다.
"""
import os, re, csv, json, math, random, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *a: os.path.join(ROOT, *a)
CFG = json.load(open(J('config', 'settings.json'), encoding='utf-8'))
TOK = re.compile(CFG['token_regex']); SEP = '=' * 70
_NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
def _norm(t):
    for r_, b_ in _NORM: t = r_.sub(b_, t)
    return t
def tokens(t): return [w.lower().replace('’', "'") for w in TOK.findall(_norm(t))]
FAM = {}
with open(J('config', 'families.tsv'), encoding='utf-8') as fh0:
    next(fh0)
    for line in fh0:
        if line.strip():
            k, l, rx, *_ = line.rstrip('\n').split('\t'); FAM[k] = re.compile(rx)
def rd(p): return open(p, encoding='utf-8').read()
def ctrl(fn): return rd(J('corpus', 'control', fn)).split(SEP, 1)[1]
T = {
 '1643': tokens(rd(J('corpus', 'input', 'DDD1643.txt'))),
 'BODY': tokens(rd(J('corpus', 'input', 'DDD1644_BookI.txt'))) + tokens(rd(J('corpus', 'input', 'DDD1644_BookII.txt'))),
 'EP': tokens(rd(J('corpus', 'input', 'DDD1644_epistle.txt'))),
 'BUC': tokens(ctrl('BUCER1644_To_the_Parlament.txt')),
 'TET': tokens(ctrl('TETRA1645_To_the_Parlament.txt')),
 'AREO': tokens(rd(J('corpus', 'input', 'AREO1644.txt'))),
}
T['ED'] = T['EP'] + T['BODY']
NAME = {'1643': '1643 초판', 'BODY': '1644 본문', 'EP': '1644 헌정 서한(2월)', 'BUC': '부처의 판단 서한(1644.8)', 'TET': '테트라코르돈 서한(1645.3)', 'AREO': '아레오파기티카', 'ED': '1644 증보판 전체'}
def f(c, fam, toks=None):
    toks = T[c] if toks is None else toks; r = FAM[fam]; return sum(1 for w in toks if r.fullmatch(w))
def LL(a, b, n1, n2):
    e1 = n1 * (a + b) / (n1 + n2); e2 = n2 * (a + b) / (n1 + n2); s = 0.0
    if a: s += a * math.log(a / e1)
    if b: s += b * math.log(b / e2)
    return 2 * s
def LR(a, b, n1, n2): return math.log2(((a or .5) / n1) / ((b or .5) / n2))
def star(ll): return '****' if ll >= 15.13 else '***' if ll >= 10.83 else '**' if ll >= 6.63 else '*' if ll >= 3.84 else ''
r2 = lambda x: f'{x:.2f}'
OUT = J('output', 'tables'); os.makedirs(OUT, exist_ok=True)
def save(name, title, head, rows):
    with open(os.path.join(OUT, name + '.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh); w.writerow([title]); w.writerow(head); w.writerows(rows)
# ---------------- A. 대조군
P8 = ['truth', 'reform', 'parlament', 'england', 'ye_you', 'public', 'charity', 'custom']
EXTRA = ['errour', 'liberty', 'free', 'book', 'licence', 'law', 'marriage', 'divorce', 'reason', 'conscience', 'judgement']
CS = ('BODY', 'EP', 'BUC', 'TET', 'AREO')
rows = [['토큰 수'] + [len(T[c]) for c in CS] + [''] * 6]
for fam in P8 + EXTRA:
    v = {c: f(c, fam) for c in CS}
    row = [fam] + [f'{v[c] / len(T[c]) * 1000:.2f} ({v[c]})' for c in CS]
    for ref in ('BODY', 'AREO'):
        for c in ('EP', 'BUC', 'TET'):
            ll = LL(v[c], v[ref], len(T[c]), len(T[ref])); row.append(r2(ll) + star(ll))
    rows.append(row)
save('CTRL_1_epistles', '의회 헌정 서한 세 편과 1644 본문·아레오파기티카 (/1,000어, 괄호 원빈도)',
     ['어휘(군)', '1644 본문', '1644 서한(2월)', '부처 서한(1644.8)', '테트라코르돈 서한(1645.3)', '아레오', 'LL 2월서한↔본문', 'LL 부처서한↔본문', 'LL 테트라서한↔본문', 'LL 2월서한↔아레오', 'LL 부처서한↔아레오', 'LL 테트라서한↔아레오'], rows)
rows = []
for fam in P8 + EXTRA:
    a, b, c = f('EP', fam), f('BUC', fam), f('TET', fam); na, nb, nc = len(T['EP']), len(T['BUC']), len(T['TET'])
    rows.append([fam] + [r2(x) + star(x) for x in (LL(a, b, na, nb), LL(a, c, na, nc), LL(a, b + c, na, nb + nc))])
save('CTRL_2_epistle_vs_epistles', '1644년 2월 서한과 다른 두 의회 서한의 LL', ['어휘(군)', '2월↔부처', '2월↔테트라', '2월↔두 서한 합'], rows)
def vec(toks): n = len(toks); return [f(None, fam, toks) / n * 1000 for fam in P8]
def cos(a, b):
    na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b)); return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0
VA = vec(T['AREO']); VB = vec(T['BODY'])
rnd = random.Random(20261128); L = len(T['EP']); base = []
for _ in range(1000):
    s = rnd.randrange(0, len(T['BODY']) - L); base.append(cos(vec(T['BODY'][s:s + L]), VA))
base.sort()
rows = [['1644 본문 무작위 구간(1,000개, 길이 %d어) ↔ 아레오: 평균' % L, r2(sum(base) / len(base)), ''], ['  95번째 백분위수', r2(base[949]), ''], ['  최댓값', r2(base[-1]), '']]
for c in ('EP', 'BUC', 'TET'):
    s = cos(vec(T[c]), VA); p = sum(1 for x in base if x >= s) / len(base)
    rows.append([NAME[c] + ' ↔ 아레오', r2(s), f'기준선 구간 중 이 값 이상인 비율 {p:.3f}'])
for c in ('EP', 'BUC', 'TET'):
    rows.append([NAME[c] + ' ↔ 1644 본문', r2(cos(vec(T[c]), VB)), ''])
rows.append(['1644 본문 ↔ 아레오', r2(cos(VB, VA)), ''])
save('CTRL_3_profile_similarity', '어휘 프로파일 유사도(표 1.1의 8개 어휘군, 1,000어당 빈도 벡터의 코사인)', ['비교', '유사도', '비고'], rows)
# ---------------- B. 블록 부트스트랩
B = 500; R = 2000; rng = random.Random(1644)
def blocks(toks): return [toks[i:i + B] for i in range(0, len(toks), B)]
def ci(c1, c2, fam):
    r = FAM[fam]
    k1 = [(sum(1 for w in b if r.fullmatch(w)), len(b)) for b in blocks(T[c1])]; k2 = [(sum(1 for w in b if r.fullmatch(w)), len(b)) for b in blocks(T[c2])]
    vals = []
    for _ in range(R):
        s1 = [k1[rng.randrange(len(k1))] for _ in k1]; s2 = [k2[rng.randrange(len(k2))] for _ in k2]
        vals.append(LR(sum(x for x, _ in s1), sum(x for x, _ in s2), sum(y for _, y in s1), sum(y for _, y in s2)))
    vals.sort(); a, b = f(c1, fam), f(c2, fam)
    lo, hi = vals[int(R * .025)], vals[int(R * .975) - 1]
    verdict = '차이 확인(구간이 0을 포함하지 않음)' if lo > 0 or hi < 0 else ('차이 미확인, 차이는 두 배 이내' if lo > -1 and hi < 1 else '차이 미확인, 두 배 이상 차이도 배제 못 함')
    return [fam, a, b, f'{LR(a, b, len(T[c1]), len(T[c2])):+.2f}', f'{lo:+.2f}', f'{hi:+.2f}', verdict]
H = ['개념', 'A 원빈도', 'B 원빈도', 'Log Ratio(A/B)', '95% 하한', '95% 상한', '판정']
save('CI_1_1644body_vs_1643', '블록 부트스트랩 95% 구간: 1644 본문(A) 대 1643 초판(B), 표 3.2의 17개 개념어', H,
     [ci('BODY', '1643', k) for k in ['liberty', 'free', 'bondage', 'truth', 'reason', 'conscience', 'judgement', 'charity', 'nature', 'authority', 'custom', 'god', 'marriage', 'divorce', 'gospel', 'law', 'sin']])
save('CI_2_areo_vs_ed', '블록 부트스트랩 95% 구간: 아레오파기티카(A) 대 1644 증보판 전체(B), 표 4.2·5.1', H,
     [ci('AREO', 'ED', k) for k in ['conscience', 'judgement', 'liberty', 'authority', 'reason', 'free', 'truth', 'knowledge', 'reading', 'charity', 'nature', 'law']])
save('CI_3_ep_vs_areo', '블록 부트스트랩 95% 구간: 1644 서한(A) 대 아레오파기티카(B), 표 1.1·3.7의 공명 어휘', H, [ci('EP', 'AREO', k) for k in P8])
save('CI_4_ep_vs_body', '블록 부트스트랩 95% 구간: 1644 서한(A) 대 1644 본문(B)', H, [ci('EP', 'BODY', k) for k in P8])
print('완료: CTRL 3개, CI 4개')

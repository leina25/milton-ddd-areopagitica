# -*- coding: utf-8 -*-
"""
밀턴 『이혼의 교리와 규율』(1643/1644)·『아레오파기티카』(1644) 코퍼스 분석 파이프라인 v2

실행:  python scripts/milton_pipeline.py
요구:  Python 3.8 이상 (표준 라이브러리만 사용). openpyxl이 있으면 results.xlsx도 함께 만든다.

단계
  1. 준비(prepare)  : corpus/raw 의 전사본에서 머리말·제목행을 걷어 내고 분석 투입본(corpus/input)을 만든다.
  2. 토큰화         : config/settings.json 의 토큰 규칙, config/families.tsv 의 표제어군으로 집계한다.
  3. 분석           : 2단계 모델 순서로 묶는다.
                      S1  사적 담론 내부의 개정 (1643 초판 → 1644 증보판 본문)
                      T   매개 (1644 헌정 서한)
                      S2  사적 담론에서 공적 담론으로 (1643 / 1644 증보판 전체 / 『아레오파기티카』)
                      S2x 『아레오파기티카』 내부 전개
  4. 출력           : output/tables/*.csv, output/figures/*.svg, output/results.xlsx, output/run_log.txt,
                      corpus/MANIFEST.tsv
모든 논문 수치는 이 스크립트의 출력만 인용한다(본문에 손으로 숫자를 옮겨 적지 않는다).
v2(2026-10-30, 11-28 보완): 논문 최종 표(표 1.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 4.1~4.4, 5.1, 5.3, 5.4)를 output/tables/TH_*.csv로
                 셀 문자열까지 그대로 출력한다. 표제어군 정의는 config/families.tsv(v2)를 따른다.
"""
import os, re, csv, json, math, hashlib, collections, datetime, platform, sys
from statistics import NormalDist

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *a: os.path.join(ROOT, *a)
SEP = '=' * 70
CFG = json.load(open(J('config', 'settings.json'), encoding='utf-8'))
TOK = re.compile(CFG['token_regex'])
_NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
def _norm(t):
    for r_, b_ in _NORM: t = r_.sub(b_, t)
    return t
PER = CFG['per']

# ---------------------------------------------------------------- 1. 준비
def read(p): return open(p, encoding='utf-8').read()

def prepare():
    raw = J('corpus', 'raw'); inp = J('corpus', 'input'); os.makedirs(inp, exist_ok=True)
    d43 = read(os.path.join(raw, 'DDD1643_first_edition_TCP-A70591.txt')).split(SEP, 1)[1]
    d43 = d43.replace("THE DOCTRINE AND DISCIPLINE OF DIVORCE; RESTOR'D TO THE GOOD OF BOTH SEXES.", "", 1)
    body = read(os.path.join(raw, 'DDD1644_body_BookI-II.txt')).split(SEP, 1)[1]
    i = body.index('[Book II — CHAP. I]')
    b1 = re.sub(r'\[Book[^\]]*\]', '', body[:i]); b2 = re.sub(r'\[Book[^\]]*\]', '', body[i:])
    ep = read(os.path.join(raw, 'DDD1644_dedicatory_epistle.txt')).split(SEP, 1)[1]
    ar = read(os.path.join(raw, 'AREO1644_TCP-A50883.txt')).split(SEP, 1)[1]
    ar = ar.replace("For the Liberty of unlicenc'd Printing.", "", 1).replace("The End.", "")
    out = {'DDD1643': d43, 'DDD1644_BookI': b1, 'DDD1644_BookII': b2, 'DDD1644_epistle': ep, 'AREO1644': ar}
    for k, v in out.items():
        open(os.path.join(inp, k + '.txt'), 'w', encoding='utf-8').write(re.sub(r'\n{3,}', '\n\n', v.strip()) + '\n')
    # 검증: Book II 투입본 = 원철자 전사본 v2 (토큰 단위 완전 일치)
    v2 = read(os.path.join(raw, 'DDD1644_BookII_original_spelling_v2.txt'))
    same = tokens(b2) == tokens(v2)
    return out, same

def tokens(text):
    return [w.lower().replace('’', "'") for w in TOK.findall(_norm(text))]

# ---------------------------------------------------------------- 2. 토큰화·표제어군
def load_families():
    fam = collections.OrderedDict(); lab = {}
    with open(J('config', 'families.tsv'), encoding='utf-8') as f:
        next(f)
        for line in f:
            if not line.strip(): continue
            k, l, rx, *_ = line.rstrip('\n').split('\t')
            fam[k] = re.compile(rx); lab[k] = l
    return fam, lab

STOP = set(w.strip() for w in open(J('config', 'stopwords.txt'), encoding='utf-8') if w.strip() and not w.startswith('#'))

class Corpus:
    def __init__(self, name, toks):
        self.name = name; self.t = toks; self.N = len(toks); self.C = collections.Counter(toks)
    def f(self, fam): return sum(n for w, n in self.C.items() if FAM[fam].fullmatch(w))
    def pk(self, fam): return self.f(fam) / self.N * PER
    def pos(self, fam): return [i for i, w in enumerate(self.t) if FAM[fam].fullmatch(w)]

def LL(a, b, n1, n2):
    e1 = n1 * (a + b) / (n1 + n2); e2 = n2 * (a + b) / (n1 + n2); s = 0.0
    if a: s += a * math.log(a / e1)
    if b: s += b * math.log(b / e2)
    return 2 * s

def LR(a, b, n1, n2): return math.log2(((a or .5) / n1) / ((b or .5) / n2))

def sig(ll):
    th = CFG['ll_thresholds']
    return '****' if ll >= th['****'] else '***' if ll >= th['***'] else '**' if ll >= th['**'] else '*' if ll >= th['*'] else 'n.s.'

def bonferroni(m):
    z = NormalDist().inv_cdf(1 - CFG['bonferroni_alpha'] / m / 2); return z * z

def r2(x): return round(x, 2)

def colloc(c, fam, span):
    r = FAM[fam]; out = collections.Counter(); n = 0
    for i, w in enumerate(c.t):
        if r.fullmatch(w):
            n += 1
            for j in range(max(0, i - span), min(c.N, i + span + 1)):
                if j != i: out[c.t[j]] += 1
    return out, n

def top_colloc(c, fam, minf, top=8):
    co, n = colloc(c, fam, CFG['collocation_window']); res = []
    for w, o in co.most_common():
        if o < minf: break
        if w in STOP or FAM[fam].fullmatch(w) or len(w) < 2: continue
        res.append((w, o, r2(math.log2(o * c.N / (n * c.C[w] * 2 * CFG['collocation_window'])))))
        if len(res) >= top: break
    return res, n

def segments(c, fam, k):
    out = [0] * k
    for i in c.pos(fam): out[min(k - 1, i * k // c.N)] += 1
    return out

def juilland(v):
    n = len(v); m = sum(v) / n
    if not m: return 0.0
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / n); return 1 - (sd / m) / math.sqrt(n - 1)

# ---------------------------------------------------------------- 문장 대응(TF-IDF)
def read_tsv(p):
    with open(p, encoding='utf-8') as f:
        rows = list(csv.reader(f, delimiter='\t'))
    h = rows[0]; return [dict(zip(h, r)) for r in rows[1:]]

def tfidf_alignment():
    s43 = read_tsv(J('corpus', 'sentences', 'DDD1643_sentences.tsv'))
    s44 = read_tsv(J('corpus', 'sentences', 'DDD1644_body_sentences.tsv'))
    d43 = [tokens(r['Sentence']) for r in s43]; d44 = [tokens(r['Sentence']) for r in s44]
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
    best43, arg43, best44 = [], [], [0.0] * len(v44)
    for v in v43:
        sc = collections.defaultdict(float)
        for w, x in v.items():
            for j, y in inv[w]: sc[j] += x * y
        b = max(sc.values()) if sc else 0.0; best43.append(b); arg43.append(max(sc, key=sc.get) if sc else None)
        for j, s in sc.items():
            if s > best44[j]: best44[j] = s
    A = CFG['alignment']; hi, lo = A['correspond_min'], A['new_max']
    pct = lambda xs, cond: round(100 * sum(1 for x in xs if cond(x)) / len(xs), 1)
    rows = [['1643 초판 문장 수', len(s43)], ['1644 본문 문장 수', len(s44)],
            ['  Book I', sum(1 for r in s44 if r['Book'] == 'I')], ['  Book II', sum(1 for r in s44 if r['Book'] == 'II')],
            [f'초판 문장의 증보판 대응률 (cos≥{hi}) %', pct(best43, lambda x: x >= hi)],
            [f'초판 문장 중간 ({lo}≤cos<{hi}) %', pct(best43, lambda x: lo <= x < hi)],
            [f'초판 문장 미대응 (cos<{lo}) %', pct(best43, lambda x: x < lo)]]
    for lab, sel in [('증보판 본문 전체', lambda b: True), ('Book I', lambda b: b == 'I'), ('Book II', lambda b: b == 'II')]:
        xs = [best44[j] for j, r in enumerate(s44) if sel(r['Book'])]
        rows += [[f'{lab} 신규율 (cos<{lo}) %', pct(xs, lambda x: x < lo)], [f'{lab} 중간 %', pct(xs, lambda x: lo <= x < hi)],
                 [f'{lab} 대응 (cos≥{hi}) %', pct(xs, lambda x: x >= hi)]]
        for t in A['sensitivity']:
            rows.append([f'{lab} 신규율 민감도 (cos<{t}) %', pct(xs, lambda x, t=t: x < t)])
    # 예시 문장 쌍(원고 표 3.6)
    ex = []
    for key in ["conscionable use of such liberty", "not consulting with charit", "sure undoubted knowledge of things"]:
        for i, r in enumerate(s43):
            if key in r['Sentence'].lower():
                j = arg43[i]; ex.append([key, r2(best43[i]), s44[j]['Book'], s44[j]['Sentence'][:200]]); break
    # 문장별 최고 유사도(감사용)
    detail = [['corpus', 'No.', 'Book', 'best_cos'] ] + [['1643', s43[i]['No.'], '', round(b, 4)] for i, b in enumerate(best43)] + \
             [['1644', s44[j]['No.'], s44[j]['Book'], round(b, 4)] for j, b in enumerate(best44)]
    # 신규 문장과 보존 문장의 토큰 비중·개념어 밀도 (표 3.5의 분모 차이를 설명하는 부록 표)
    gi = {'new': [j for j, b in enumerate(best44) if b < lo], 'keep': [j for j, b in enumerate(best44) if b >= hi]}
    toks = {g: [d44[j] for j in idx] for g, idx in gi.items()}
    nt = {g: sum(len(t) for t in v) for g, v in toks.items()}
    total44 = sum(len(t) for t in d44)
    s1d = [['문장 수', f'{len(gi["new"])}문장', f'{len(gi["keep"])}문장', f'중간 구간 {len(best44) - len(gi["new"]) - len(gi["keep"])}문장 제외'],
           ['토큰 수', f'{nt["new"]:,}어', f'{nt["keep"]:,}어', f'1644년 본문 전체 {total44:,}어'],
           ['평균 문장 길이', f'{nt["new"] / len(gi["new"]):.1f}어', f'{nt["keep"] / len(gi["keep"]):.1f}어', ''],
           ['본문 토큰 비중', f'{100 * nt["new"] / total44:.1f}%', f'{100 * nt["keep"] / total44:.1f}%', f'중간 구간 {100 * (total44 - nt["new"] - nt["keep"]) / total44:.1f}%; 문장 수 비중과 다름']]
    for fam in ['law', 'sin', 'reason', 'charity', 'conscience', 'judgement', 'liberty']:
        vals = []
        for g in ('new', 'keep'):
            c = sum(1 for t in toks[g] for w in t if FAM[fam].fullmatch(w))
            vals.append(f'{1000 * c / nt[g]:.2f} ({c})')
        s1d.append([f'{LAB[fam]} /1,000어', vals[0], vals[1], '괄호 안은 원빈도'])
    return rows, ex, detail, (best43, best44, [r['Book'] for r in s44]), s1d

# ---------------------------------------------------------------- 3. 분석
def run():
    t0 = datetime.datetime.now()
    raw_texts, bookII_ok = prepare()
    T = {k: tokens(v) for k, v in raw_texts.items()}
    C43 = Corpus('1643 초판', T['DDD1643'])
    CB1 = Corpus('1644 Book I', T['DDD1644_BookI']); CB2 = Corpus('1644 Book II', T['DDD1644_BookII'])
    C44 = Corpus('1644 본문', T['DDD1644_BookI'] + T['DDD1644_BookII'])
    CEP = Corpus('1644 서한', T['DDD1644_epistle'])
    CED = Corpus('1644 증보판 전체', T['DDD1644_epistle'] + T['DDD1644_BookI'] + T['DDD1644_BookII'])
    CAR = Corpus('아레오파기티카', T['AREO1644'])
    R = collections.OrderedDict()   # id -> (title, header, rows)

    R['S0_corpus'] = ('코퍼스 구성과 규모', ['코퍼스', '토큰 수', '비고'], [
        ['1643 초판', C43.N, 'EEBO-TCP A70591 (Wing M2108), 정오표 2건 반영'],
        ['1644 본문 Book I', CB1.N, ''], ['1644 본문 Book II', CB2.N, '원철자 전사본 v2와 토큰 단위 일치: ' + ('예' if bookII_ok else '아니오')],
        ['1644 본문 (I+II)', C44.N, f'초판 대비 {C44.N / C43.N:.2f}배'], ['1644 헌정 서한', CEP.N, ''],
        ['1644 증보판 전체(서한+본문)', CED.N, f'초판 대비 {CED.N / C43.N:.2f}배'],
        ['아레오파기티카', CAR.N, 'EEBO-TCP A50883 (Wing M2092), 결락 15곳 복원, 키잉 오류 35곳 점검(31곳 수정, 4곳 인쇄형 유지)']])

    # ---------- S1: 1643 초판 -> 1644 본문
    fams12 = ['liberty', 'truth', 'charity', 'reason', 'conscience', 'nature', 'authority', 'law', 'marriage', 'divorce', 'free', 'custom']
    cb = bonferroni(len(fams12)); rows = []
    for fm in fams12:
        a, b = C43.f(fm), C44.f(fm); ll = LL(a, b, C43.N, C44.N)
        rows.append([LAB[fm], a, r2(a / C43.N * PER), b, r2(b / C44.N * PER), r2(ll), sig(ll), 'O' if ll >= cb else 'n.s.', r2(LR(b, a, C44.N, C43.N))])
    R['S1-1_concepts_1643_vs_1644body'] = (f'핵심 개념어 빈도: 1643 초판 vs 1644 본문 (/{PER}어, Bonferroni 임계 LL≥{cb:.2f})',
        ['개념어', '1643 빈도', '1643 /1천', '1644 빈도', '1644 /1천', 'LL', '유의성', 'Bonferroni', 'Log Ratio(1644/1643)'], rows)
    rows = []
    for fm in ['law', 'reason', 'liberty', 'charity']:
        mf = CFG['collocation_min_freq'][fm]
        for c in (C43, C44):
            res, n = top_colloc(c, fm, mf, 6)
            rows.append([LAB[fm], c.name, n, ', '.join(f'{w}({o})' for w, o, mi in res), ', '.join(f'{w}:{mi}' for w, o, mi in res)])
    R['S1-2_collocates'] = (f"연어 (±{CFG['collocation_window']}어, 기능어 제외, 공기빈도순)", ['개념어', '코퍼스', '노드 빈도', '상위 연어(공기빈도)', 'MI'], rows)
    # S1-2b: 어형 단위 키워드(기능어 포함) — 초판 vs 증보판 본문
    KWMODE = CFG.get('keyword_mode', 'form_all')
    def form_keywords(cA, cB, labA, labB):
        """어형 단위 키워드. keyword_mode='form_all'이면 기능어·2자 미만 어형을 제외하지 않는다."""
        skip = (lambda w: len(w) < 2 or w in STOP) if KWMODE != 'form_all' else (lambda w: False)
        rows = []
        for w in set(cA.C) | set(cB.C):
            a, b = cA.C[w], cB.C[w]
            if a + b < CFG['keyword_min_total'] or skip(w): continue
            ll = LL(a, b, cA.N, cB.N)
            if ll < CFG['ll_thresholds']['****']: continue
            rows.append((w, ll, a, b))
        rows.sort(key=lambda r: (-r[1], r[0]))
        return [[i, w, f'{ll:.1f}', a, r2(a / cA.N * PER), b, r2(b / cB.N * PER), labA if a / cA.N > b / cB.N else labB]
                for i, (w, ll, a, b) in enumerate(rows, 1)]
    KWTH = CFG['ll_thresholds']['****']; KWMIN = CFG['keyword_min_total']
    R['S1-2b_keywords_1643_vs_1644body_form'] = (f'핵심어(어형 단위, 기능어·2자 미만 포함; keyword_mode={KWMODE}): 1643년 초판 vs 1644년 본문 (LL ≥ {KWTH}, 최소 총빈도 {KWMIN})',
        ['순위', '어형', 'LL', '1643 원빈도', '1643 /1,000어', '1644 본문 원빈도', '1644 본문 /1,000어', '우세'], form_keywords(C43, C44, '1643 초판', '1644 본문'))
    # S1-2c: law·reason 연어 상위 15(동률 포함) — 판본별·『아레오파기티카』
    def colloc_top(c, fam, minf, top=15):
        co, n = colloc(c, fam, CFG['collocation_window'])
        res = [(w, o) for w, o in co.most_common() if o >= minf and w not in STOP and not FAM[fam].fullmatch(w) and len(w) >= 2]
        if len(res) > top:
            cut = res[top - 1][1]; res = [r for r in res if r[1] >= cut]
        win = 2 * CFG['collocation_window']
        return res, n, ', '.join(f'{w}({o})' for w, o in res), ', '.join(f'{w}:{r2(math.log2(o * c.N / (n * c.C[w] * win)))}' for w, o in res)
    rows = []
    for fm in ['law', 'reason']:
        for c, minf in [(C43, CFG['collocation_min_freq'][fm]), (C44, CFG['collocation_min_freq'][fm]), (CAR, 2)]:
            res, n, txt, mis = colloc_top(c, fm, minf)
            rows.append([LAB[fm], c.name, n, f'{minf}회 이상', f'{len(res)}개', txt, mis])
    R['S1-2c_collocates_law_reason_top15'] = (f"law·reason 연어 상위 15(공기빈도 동률 포함; 문맥창 ±{CFG['collocation_window']}어, 기능어 제외) — 판본별·『아레오파기티카』(2회 이상)",
        ['개념어', '코퍼스', '노드 빈도', '공기빈도 하한', '수록 어형 수', '상위 연어(공기빈도)', 'MI'], rows)
    al, ex, detail, AL_RAW, s1d = tfidf_alignment()
    R['S1-3_alignment_tfidf'] = ('문장 대응 (TF-IDF 코사인)', ['항목', '값'], al)
    R['S1-3b_alignment_examples'] = ('대표 대응쌍', ['검색 구절(1643)', 'cos', '1644 위치', '1644 대응 문장(앞 200자)'], ex)
    R['S1-3c_alignment_per_sentence'] = ('문장별 최고 유사도(감사용)', detail[0], detail[1:])
    R['S1-3d_new_vs_preserved'] = (f'신규 문장(cos<{CFG["alignment"]["new_max"]})과 보존 문장(cos≥{CFG["alignment"]["correspond_min"]})의 토큰 비중과 개념어 밀도 (1644년 본문)',
        ['지표', f'신규 문장(cos<{CFG["alignment"]["new_max"]})', f'보존 문장(cos≥{CFG["alignment"]["correspond_min"]})', '비고'], s1d)
    rows = []
    for fm in ['law', 'sin', 'gospel', 'right', 'charity', 'conscience', 'reason', 'nature', 'divorce', 'god', 'marriage']:
        a, b = C43.f(fm), C44.f(fm)
        rows.append([LAB[fm], r2(a / C43.N * PER), r2(b / C44.N * PER), f'{(b / C44.N - a / C43.N) * PER:+.2f}', r2(LL(a, b, C43.N, C44.N)), sig(LL(a, b, C43.N, C44.N))])
    R['S1-4_legal_theological'] = ('법적·신학적 개념: 1643 초판 vs 1644 본문 (/1,000어)', ['개념', '1643', '1644 본문', '변화', 'LL', '유의성'], rows)
    rows = []
    for fm in ['hardness', 'sin', 'jews', 'dispence', 'fagius']:
        a, b = C43.f(fm), C44.f(fm); ll = LL(a, b, C43.N, C44.N)
        rows.append([LAB[fm], a, b, r2(ll), sig(ll), '증가' if b / C44.N > a / C43.N else '감소'])
    R['S1-5_added_argument_words'] = ('증보 논증 어휘: 1643 초판 vs 1644 본문', ['어휘', '1643 원빈도', '1644 본문 원빈도', 'LL', '유의성', '방향'], rows)

    # ---------- T: 헌정 서한
    rows = []
    for fm in ['truth', 'reform', 'parlament', 'england', 'ye_you', 'public', 'charity', 'custom']:
        v = [c.f(fm) for c in (C43, C44, CEP, CAR)]
        rows.append([LAB[fm]] + [f'{x / c.N * PER:.2f} ({x})' for x, c in zip(v, (C43, C44, CEP, CAR))] +
                    [r2(LL(v[2], v[1], CEP.N, C44.N)), r2(LL(v[2], v[3], CEP.N, CAR.N)), r2(LR(v[2], v[3], CEP.N, CAR.N))])
    R['T-1_epistle_profile'] = ('헌정 서한의 특징 어휘와 네 하위 코퍼스 (/1,000어, 괄호 원빈도)',
        ['어휘(군)', '1643 초판', '1644 본문', '1644 서한', '아레오', 'LL 서한↔본문', 'LL 서한↔아레오', 'Log Ratio 서한/아레오'], rows)
    rows = []
    for fm in ['divorce', 'law_ext', 'parlament', 'truth', 'custom', 'marriage', 'charity', 'book', 'reform', 'liberty', 'free', 'licence']:
        a, b = CEP.f(fm), C44.f(fm); ll = LL(a, b, CEP.N, C44.N)
        rows.append([LAB[fm], a, r2(a / CEP.N * PER), b, r2(b / C44.N * PER), r2(ll), sig(ll), '서한' if a / CEP.N > b / C44.N else '본문'])
    R['T-2_keyness_epistle_vs_body'] = ('키니스: 1644 서한 vs 1644 본문', ['어간군', '서한 빈도', '서한 /1천', '본문 빈도', '본문 /1천', 'LL', '유의성', '우세'], rows)
    rows = []
    for fm in ['truth', 'parlament', 'reform', 'liberty', 'free', 'custom', 'errour', 'wisdom', 'england', 'nation', 'book', 'licence']:
        a, b, c = CEP.f(fm), CAR.f(fm), C44.f(fm); l1 = LL(a, c, CEP.N, C44.N); l2 = LL(b, c, CAR.N, C44.N)
        rows.append([LAB[fm], a, r2(a / CEP.N * PER), b, r2(b / CAR.N * PER), r2(c / C44.N * PER), r2(l1), sig(l1), r2(l2), sig(l2)])
    R['T-3_epistle_areo_vs_body'] = ('서한·아레오의 어휘 공명 (1644 본문 기준선)', ['어간군', '서한 빈도', '서한 /1천', '아레오 빈도', '아레오 /1천', '본문 /1천', 'LL 서한vs본문', '유의성', 'LL 아레오vs본문', '유의성'], rows)
    co, n = colloc(CEP, 'custom', CFG['collocation_window']); ew = [w for w in co if FAM['errour'].fullmatch(w)]
    o = sum(co[w] for w in ew); fe = CEP.f('errour')
    s_truth = segments(CEP, 'truth', 10); s3 = [x + y + z for x, y, z in zip(s_truth, segments(CEP, 'parlament', 10), segments(CEP, 'reform', 10))]
    R['T-4_epistle_misc'] = ('서한 보조 지표', ['지표', '값'], [
        ['custom–errour 공기(±5) 횟수', o], ['custom–errour MI', r2(math.log2(o * CEP.N / (n * fe * 10))) if o else ''],
        ['truth 10구간 분포', str(s_truth)], ['truth Juilland D', r2(juilland(s_truth))],
        ['truth+Parlament+reform 10구간 분포', str(s3)], ['세 어휘 합산 Juilland D', r2(juilland(s3))],
        ['"Lords and Commons" 출현 수 (1643 / 1644 본문 / 서한 / 아레오)', ' / '.join(str(len(re.findall(r'lords\s+and\s+commons', x, re.I))) for x in [raw_texts['DDD1643'], raw_texts['DDD1644_BookI'] + '\n' + raw_texts['DDD1644_BookII'], raw_texts['DDD1644_epistle'], raw_texts['AREO1644']])],
        ['LL 1644 본문 vs 아레오 (truth)', r2(LL(C44.f('truth'), CAR.f('truth'), C44.N, CAR.N))]])

    # ---------- S2: 1643 / 1644 증보판 전체 / 아레오
    three = (C43, CED, CAR)
    def tri(fm): return [f'{c.f(fm) / c.N * PER:.2f} ({c.f(fm)})' for c in three]
    R['S2-1_concepts_three'] = ('세 코퍼스의 핵심 개념 (/1,000어, 괄호 원빈도; 1644는 서한+본문)', ['개념', '1643 초판', '1644 증보판', '아레오'],
        [[LAB[fm]] + tri(fm) for fm in ['law', 'marriage', 'divorce', 'god', 'licence', 'book', 'truth', 'reform', 'knowledge', 'reason', 'liberty', 'conscience']])
    LAWF = r"(law|laws|lawes|lawe)"
    ng = [('law of God', LAWF + r" of gods?"), ('law of Moses', LAWF + r" of moses"), ('law of nature', LAWF + r" of nature"),
          ('moral law', r"moral+ " + LAWF), ('law of divorce', LAWF + r" of divorce"), ('canon law', r"canon " + LAWF)]
    rows = [[nm] + [len(re.findall(r"\b" + rx + r"\b", ' '.join(c.t))) for c in three] for nm, rx in ng]
    rows.append(['합계'] + [sum(r[i] for r in rows) for i in (1, 2, 3)])
    rows.append(['/1,000어'] + [r2(rows[-1][i] / c.N * PER) for i, c in zip((1, 2, 3), three)])
    R['S2-2_law_ngrams'] = ('법 개념 연쇄 표현 (원빈도)', ['연쇄 표현', '1643 초판', '1644 증보판', '아레오'], rows)
    kw = []
    for w in set(CED.C) | set(CAR.C):
        a, b = CED.C[w], CAR.C[w]
        if a + b < CFG['keyword_min_total']: continue
        kw.append((w, LL(a, b, CED.N, CAR.N), 'ED' if a / CED.N > b / CAR.N else 'AR'))
    kw.sort(key=lambda x: -x[1]); k = CFG['keyword_top']
    R['S2-3_keywords_1644_vs_areo'] = ('핵심어(어형 단위): 1644 증보판 vs 아레오 (LL≥15.13)', ['구분', '상위 판별어 (LL)'], [
        ['1644 증보판 특징어', ', '.join(f'{w}({x:.1f})' for w, x, s in [y for y in kw if y[2] == 'ED'][:k])],
        ['아레오 특징어', ', '.join(f'{w}({x:.1f})' for w, x, s in [y for y in kw if y[2] == 'AR'][:k])]])
    # S2-3b: 어형 단위 키워드(기능어 포함) — 헌정 서한 vs 증보판 본문
    R['S2-3b_keywords_epistle_vs_body_form'] = (f'핵심어(어형 단위, 기능어·2자 미만 포함; keyword_mode={KWMODE}): 1644년 서한 vs 1644년 본문 (LL ≥ {KWTH}, 최소 총빈도 {KWMIN})',
        ['순위', '어형', 'LL', '서한 원빈도', '서한 /1,000어', '본문 원빈도', '본문 /1,000어', '우세'], form_keywords(CEP, C44, '서한', '본문'))
    rows = []
    for fm in ['conscience', 'liberty', 'free', 'reason', 'reform', 'truth']:
        a, b = CED.f(fm), CAR.f(fm); ll = LL(a, b, CED.N, CAR.N)
        rows.append([LAB[fm], r2(a / CED.N * PER), r2(b / CAR.N * PER), round(ll, 1), sig(ll), '1644' if a / CED.N > b / CAR.N else '아레오'])
    R['S2-4_shared_concepts'] = ('공유 개념: 1644 증보판 vs 아레오', ['개념', '1644 /1천', '아레오 /1천', 'LL', '유의성', '우세'], rows)
    NET = CFG['network_concepts']
    def concept_conn(c, hub):
        lab = [next((x for x in NET if FAM[x].fullmatch(w)), None) for w in c.t]; pairs = collections.Counter()
        for i, l in enumerate(lab):
            if not l: continue
            for j in range(i + 1, min(c.N, i + CFG['network_window'] + 1)):
                m = lab[j]
                if m and m != l: pairs[tuple(sorted((l, m)))] += 1
        return {(a if b == hub else b): n for (a, b), n in pairs.items() if hub in (a, b)}
    def net_row(hub, c):
        conn = concept_conn(c, hub)
        return [hub, c.name, len(conn), sum(conn.values()), ', '.join(f'{k}({v})' for k, v in sorted(conn.items(), key=lambda x: -x[1]))]
    rows = [net_row(hub, c) for c in three for hub in ['truth', 'reason']]
    R['S2-5_concept_network'] = (f"개념 공기 네트워크 (±{CFG['network_window']}어, {len(NET)}개 개념)", ['허브', '코퍼스', '연결 개념 수', '총 연결 강도', '연결 내역'], rows)
    # S2-5b: liberty·free 허브의 개념 공기(±10) — 1643 초판 / 1644 본문 / 『아레오파기티카』
    rows = [net_row(hub, c) for hub in ['liberty', 'free'] for c in (C43, C44, CAR)]
    R['S2-5b_concept_network_liberty_free'] = (f"개념 공기 네트워크: liberty·free 허브 (±{CFG['network_window']}어, {len(NET)}개 개념; 1644는 본문)", ['허브', '코퍼스', '연결 개념 수', '총 연결 강도', '연결 내역'], rows)
    rows = [[LAB[fm]] + tri(fm) for fm in ['private', 'wife', 'public', 'nation', 'england', 'state', 'parlament', 'people', 'commonwealth', 'city']]
    rat = [c.f('private') / c.f('public') for c in three]
    rows.append(['사적 대 공적 비율'] + [f'{x:.2f} : 1' if x >= 1 else f'1 : {1 / x:.1f}' for x in rat])
    R['S2-6_discourse_space'] = ('담론 공간 어휘 (/1,000어, 괄호 원빈도)', ['어휘군', '1643 초판', '1644 증보판', '아레오'], rows)
    rows = []
    for fm in ['law', 'reason', 'authority', 'truth', 'reading', 'knowledge', 'liberty', 'judgement', 'conscience', 'nature', 'charity']:
        a, b = CED.f(fm), CAR.f(fm); ll = LL(a, b, CED.N, CAR.N)
        rows.append([LAB[fm]] + [r2(c.f(fm) / c.N * PER) for c in three] + [c.f(fm) for c in three] + [r2(ll), sig(ll)])
    R['S2-7_concept_reconfiguration'] = ('개념의 재구성 (/1,000어)', ['개념', '1643', '1644 증보판', '아레오', '1643 원빈도', '1644 원빈도', '아레오 원빈도', 'LL 1644↔아레오', '유의성'], rows)
    rows = []
    for c in (CED, CAR):
        res, n = top_colloc(c, 'liberty', 2, 10)
        rows.append([c.name, n, ', '.join(f'{w}({o})' for w, o, mi in res), len(re.findall(r'christian libert', ' '.join(c.t)))])
    rows.append([C43.name, C43.f('liberty'), '', len(re.findall(r'christian libert', ' '.join(C43.t)))])
    R['S2-8_liberty_collocates'] = ('liberty 공기어 (±5어, 기능어 제외, 2회 이상)', ['코퍼스', 'liberty 빈도', '공기어(빈도)', 'Christian liberty 구'], rows)

    # ---------- S2x: 아레오 내부 전개
    K = CFG['segments']; rows = []
    for fm in ['licence', 'reading', 'truth']:
        v = segments(CAR, fm, K); rows.append([LAB[fm]] + v + [sum(v)])
    R['S2x-1_areo_segments'] = (f'아레오파기티카 {K}구간 분포 (원빈도)', ['어휘군'] + [str(i) for i in range(1, K + 1)] + ['합계'], rows)
    rows = []
    for c, fams in [(C44, ['marriage', 'reason', 'charity', 'conscience']), (CED, ['marriage', 'reason', 'charity', 'conscience']), (CAR, ['reading', 'judgement', 'liberty', 'truth'])]:
        for fm in fams:
            p = c.pos(fm); rows.append([c.name, LAB[fm], round(sum(p) / len(p) / c.N, 3), len(p)])
    R['S2x-2_mean_position'] = ('개념의 평균 출현 위치 (0=서두, 1=말미)', ['코퍼스', '개념', '평균 위치', '출현 수'], rows)

    # ---------- TH: 논문 표 (본문 표 번호 그대로, 셀 문자열까지 논문과 같게 만든다)
    P2 = lambda x: f'{x:.2f}'
    def pk(c, fm): return c.f(fm) / c.N * PER
    def st4(ll):
        th = CFG['ll_thresholds']
        return '****' if ll >= th['****'] else '***' if ll >= th['***'] else '**' if ll >= th['**'] else '*' if ll >= th['*'] else ''
    def llstar(ll): return P2(ll) + st4(ll)
    def fn(c, fm): return f'{pk(c, fm):.2f} ({c.f(fm)})'
    TH = collections.OrderedDict()
    # 표 1.1
    rows = []
    for lab, fm in [('truth', 'truth'), ('reform', 'reform'), ('Parlament', 'parlament'), ('England/English', 'england'), ('ye/you(2인칭)', 'ye_you'),
                    ('공적 공간 어휘군', 'public'), ('charity', 'charity'), ('custom', 'custom')]:
        rows.append([lab] + [fn(c, fm) for c in (C43, C44, CEP, CAR)] + [P2(LL(CEP.f(fm), C44.f(fm), CEP.N, C44.N)), P2(LL(CEP.f(fm), CAR.f(fm), CEP.N, CAR.N))])
    TH['1.1'] = ('표 1.1 헌정 서한의 특징 어휘와 세 코퍼스의 비교', ['어휘(군)', '1643 초판', '1644 본문', '1644 서한', '『아레오파기티카』', 'LL 서한↔본문', 'LL 서한↔『아레오파기티카』'], rows)
    # 표 3.2
    f17 = [('liberty', 'liberty'), ('free', 'free'), ('bondage', 'bondage'), ('truth', 'truth'), ('reason', 'reason'), ('conscience', 'conscience'), ('judgement', 'judgement'),
           ('charity', 'charity'), ('nature', 'nature'), ('authority', 'authority'), ('custom', 'custom'), ('God', 'god'), ('marriage', 'marriage'), ('divorce', 'divorce'),
           ('gospel', 'gospel'), ('law', 'law'), ('sin', 'sin')]
    cb17 = bonferroni(len(f17)); rows = []
    for lab, fm in f17:
        a, b = C43.f(fm), C44.f(fm); ll = LL(a, b, C43.N, C44.N); s = st4(ll) or 'n.s.'
        up = '증가' if b / C44.N > a / C43.N else '감소'
        trend = '변화 미검출' if s == 'n.s.' else ('보정 전만 유의' if ll < cb17 else f'{up}(보정 후 유의)')
        rows.append([lab, a, P2(pk(C43, fm)), b, P2(pk(C44, fm)), P2(ll), s, f'{LR(b, a, C44.N, C43.N):+.2f}', trend])
    TH['3.2'] = (f'표 3.2 1643년 초판과 1644년 증보판 본문의 핵심 개념어 빈도 비교 (Bonferroni {len(f17)}개 검정, LL ≥ {cb17:.2f})',
                 ['개념어', '1643 원빈도', '1643 /1,000어', '1644 본문 원빈도', '1644 본문 /1,000어', 'LL', '유의성', 'Log Ratio', '변화 양상'], rows)
    # 표 3.3
    LAWF = r"(law|laws|lawes|lawe)"
    ng = [('law of God', LAWF + r" of gods?"),
          ('law of Moses / Moses law / Mosaick law', r"(?:" + LAWF + r" of moses|moses " + LAWF + r"|mosaic(?:k|al|all)? " + LAWF + r")"),
          ('judicial law', r"judiciall? " + LAWF),
          ('law of nature / natures law', r"(?:" + LAWF + r" of nature|natures? " + LAWF + r")"),
          ('moral law', r"moral+ " + LAWF),
          ('law of divorce / divorsive law', r"(?:" + LAWF + r" of divorce|divorsive " + LAWF + r")"),
          ('canon law', r"canon " + LAWF)]
    trio = (C43, C44, CEP)
    rows = [[nm] + [len(re.findall(r"\b" + rx + r"\b", ' '.join(c.t))) for c in trio] for nm, rx in ng]
    tot = [sum(r[i] for r in rows) for i in (1, 2, 3)]
    rows.append(['합계'] + tot)
    rows.append(['1,000어당'] + [P2(t / c.N * PER) for t, c in zip(tot, trio)])
    TH['3.3'] = ('표 3.3 법 개념 연쇄 표현의 판본별 분포 (원빈도)', ['연쇄 표현', '1643년 초판', '1644년 본문', '1644년 서한'], rows)
    # 표 3.4
    def col34(c, fm):
        co, n = colloc(c, fm, CFG['collocation_window']); res = []
        for w, o in co.most_common():
            if o < 3: break
            if w in STOP or FAM[fm].fullmatch(w) or len(w) < 2: continue
            res.append(f'{w}({o})')
            if len(res) >= 10: break
        return ', '.join(res)
    TH['3.4'] = ('표 3.4 판본별 핵심 개념어의 상위 연어 (문맥창 ±5어, 공기빈도 3회 이상, 공기빈도순 상위 10개)', ['개념어', '1643년 초판', '1644년 증보판 본문'],
                 [[fm, col34(C43, fm), col34(C44, fm)] for fm in ['law', 'reason', 'liberty', 'conscience']])
    # 표 3.5
    b43, b44, books = AL_RAW; A = CFG['alignment']; hi, lo, vb = A['correspond_min'], A['new_max'], A['verbatim_min']
    n_hi = sum(1 for x in b43 if x >= hi); n_vb = sum(1 for x in b43 if x >= vb)
    def newrate(sel):
        xs = [x for x, bk in zip(b44, books) if sel(bk)]; n = sum(1 for x in xs if x < lo); return n, len(xs)
    nA, NA = newrate(lambda b: True); n1, N1 = newrate(lambda b: b == 'I'); n2, N2 = newrate(lambda b: b == 'II')
    pc = lambda a, b: f'{100 * a / b:.1f}%'
    TH['3.5'] = ('표 3.5 1643년 초판과 1644년 본문의 문장 단위 대응 분석 (TF-IDF 코사인 유사도)', ['항목', '수치', '해석'], [
        ['1643년 초판 문장 수', len(b43), '문장 분할 파일 전체'],
        ['1644년 본문 문장 수', len(b44), f'Book I {N1}문장 + Book II {N2}문장'],
        [f'초판 문장의 증보판 대응률 (cos ≥ {hi})', f'{pc(n_hi, len(b43))} ({n_hi})', '초판 자료의 거의 전부가 증보판에 보존'],
        [f'그중 자구 수준 보존 (cos ≥ {vb})', f'{n_vb}문장', '구두점·철자 변이만 존재'],
        [f'증보판 문장 중 신규 자료율 (cos < {lo})', f'{pc(nA, NA)} ({nA})', '증보판의 절반 가까이가 신규 논증'],
        ['Book I 신규율', f'{pc(n1, N1)} ({n1}/{N1})', '초판 골격 유지, 부분적 확장'],
        ['Book II 신규율', f'{pc(n2, N2)} ({n2}/{N2})', '신규 법리·주석 논증의 집중 구역']])
    # 표 3.6
    rows = []
    for lab, fm in [('ye / you / your', 'ye_you'), ('truth', 'truth'), ('custom', 'custom'), ('England / English', 'england'), ('reform', 'reform'), ('charity', 'charity'),
                    ('Parlament', 'parlament'), ('book', 'book'), ('house / houshold / family', 'house'), ('liberty', 'liberty'), ('conscience', 'conscience'),
                    ('judgement', 'judgement'), ('reason', 'reason'), ('sin', 'sin'), ('wife', 'wife'), ('marriage', 'marriage'), ('nature', 'nature'), ('divorce', 'divorce'), ('law', 'law')]:
        a, b = CEP.f(fm), C44.f(fm); ll = LL(a, b, CEP.N, C44.N); s = st4(ll) or 'n.s.'
        rows.append([lab, a, P2(pk(CEP, fm)), b, P2(pk(C44, fm)), P2(ll), s, '—' if s == 'n.s.' else ('서한' if a / CEP.N > b / C44.N else '본문')])
    TH['3.6'] = ('표 3.6 로그우도 키니스 분석: 1644년 서한 대 1644년 본문', ['표제어군', '서한 원빈도', '서한 /1,000어', '본문 원빈도', '본문 /1,000어', 'LL', '유의성', '우세'], rows)
    # 표 3.7
    rows = []
    for lab, fm in [('truth', 'truth'), ('reform', 'reform'), ('Parlament', 'parlament'), ('England / English', 'england'), ('ye / you / your', 'ye_you'), ('liberty', 'liberty'),
                    ('free', 'free'), ('people', 'people'), ('knowledge', 'knowledge'), ('learning', 'learning'), ('custom', 'custom'), ('charity', 'charity'), ('book', 'book'),
                    ('licence', 'licence'), ('공적 공간 어휘군 합계', 'public')]:
        e, a, b, d = CEP.f(fm), CAR.f(fm), C44.f(fm), CED.f(fm)
        l2 = LL(a, d, CAR.N, CED.N)
        rows.append([lab, P2(pk(CEP, fm)), P2(pk(CAR, fm)), P2(pk(C44, fm)), llstar(LL(e, b, CEP.N, C44.N)),
                     llstar(l2) + (' (증보판 우세)' if a / CAR.N < d / CED.N and st4(l2) else ''), llstar(LL(e, a, CEP.N, CAR.N))])
    TH['3.7'] = ('표 3.7 1644년 서한과 『아레오파기티카』의 공명 어휘 (기준선: 1644년 본문)', ['표제어군', '서한 /1,000어', '아레오 /1,000어', '본문 /1,000어', 'LL (서한 대 본문)', 'LL (아레오 대 1644 전체)', 'LL (서한 대 아레오)'], rows)
    # 표 4.1
    five = (C43, C44, CEP, CED, CAR)
    rows = [[lab] + [fn(c, fm) for c in five] for lab, fm in [
        ('사적 공간 어휘 합계', 'private'), ('wife / wives', 'wife'), ('husband(s)', 'husband'), ('house / houshold / home / family', 'house'),
        ('공적 공간 어휘 합계', 'public'), ('people', 'people'), ('nation(s)', 'nation'), ('state(s)', 'state'), ('England / English', 'england'),
        ('Parlament', 'parlament'), ('commonwealth', 'commonwealth'), ('city / cities', 'city')]]
    def ratio(c):
        x = c.f('private') / c.f('public'); return f'{x:.1f} : 1' if x >= 1 else f'1 : {1 / x:.1f}'
    rows.append(['사적 대 공적 비율'] + [ratio(c) for c in five])
    TH['4.1'] = ('표 4.1 담론 공간 어휘의 분포 (1,000어당, 괄호 안은 원빈도)', ['어휘군', '1643년 초판', '1644년 본문', '1644년 서한', '1644년 증보판 전체', '『아레오파기티카』'], rows)
    # 표 4.2
    rows = []
    for lab, fm in [('law', 'law'), ('nature', 'nature'), ('charity', 'charity'), ('reason', 'reason'), ('authority', 'authority'), ('conscience', 'conscience'),
                    ('judgement', 'judgement'), ('liberty', 'liberty'), ('free / freedom', 'free'), ('truth', 'truth'), ('reading', 'reading'), ('knowledge', 'knowledge'),
                    ('learning', 'learning'), ('book', 'book'), ('licence', 'licence')]:
        a, b = CED.f(fm), CAR.f(fm); ll = LL(a, b, CED.N, CAR.N); s = st4(ll)
        ax = '변화 미검출' if not s else ('증보판 축' if a / CED.N > b / CAR.N else '아레오 축') + (' (약)' if ll < CFG['ll_thresholds']['**'] else '')
        rows.append([lab, P2(pk(C43, fm)), P2(pk(CED, fm)), P2(pk(CAR, fm)), llstar(ll), ax])
    TH['4.2'] = ('표 4.2 증보판과 『아레오파기티카』의 개념 재구성 (1,000어당)', ['개념', '1643년 초판', '1644년 증보판 전체', '『아레오파기티카』', 'LL (1644 대 아레오)', '양상'], rows)
    # 표 4.3
    K = CFG['segments']; rows = []
    for fm in ['book', 'reading', 'licence', 'learning', 'knowledge', 'truth', 'reform', 'liberty', 'conscience']:
        v = segments(CAR, fm, K); rows.append([fm] + v + [sum(v)])
    TH['4.3'] = ('표 4.3 『아레오파기티카』 내부 구간별 어휘 분포 (원빈도)', ['구간'] + [str(i) for i in range(1, K + 1)] + ['합계'], rows)
    # 표 4.4
    NET = CFG['network_concepts']; NLAB = {'god': 'god', 'errour': 'error', 'parlament': 'parlament'}
    hubrows, sumrows = {'truth': ['truth'], 'reason': ['reason']}, {'truth': ['truth의 연결 개념 수(2회 이상) / 연결 강도'], 'reason': ['reason의 연결 개념 수(2회 이상) / 연결 강도']}
    for c in (C43, CED, CAR):
        lab = [next((x for x in NET if FAM[x].fullmatch(w)), None) for w in c.t]; pairs = collections.Counter()
        for i, l in enumerate(lab):
            if not l: continue
            for j in range(i + 1, min(c.N, i + CFG['network_window'] + 1)):
                m = lab[j]
                if m and m != l: pairs[tuple(sorted((l, m)))] += 1
        for hub in ['truth', 'reason']:
            conn = {(a if b == hub else b): n for (a, b), n in pairs.items() if hub in (a, b)}
            ordered = sorted(conn.items(), key=lambda x: -x[1])
            hubrows[hub].append(', '.join(f'{NLAB.get(k, k)}({v})' for k, v in ordered))
            sumrows[hub].append(f'{sum(1 for v in conn.values() if v >= 2)} / {sum(conn.values())}')
    TH['4.4'] = (f"표 4.4 truth와 reason의 개념 공기 (문맥창 ±{CFG['network_window']}어, 원빈도, {len(NET)}개 개념)", ['노드', '1643년 초판', '1644년 증보판 전체', '『아레오파기티카』'],
                 [hubrows['truth'], hubrows['reason'], sumrows['truth'], sumrows['reason']])
    # 표 5.1 (+ 의미장 주)
    rows = []
    for g, fms in [('후퇴 (심급 어휘)', ['nature', 'charity', 'reason', 'law']), ('빈도 변화 미검출 (원리 어휘)', ['conscience', 'judgement', 'liberty', 'authority']),
                   ('상승: 1644년 관용론과 공통', ['truth']), ('상승: 『아레오파기티카』 고유', ['knowledge', 'reading', 'free'])]:
        for i, fm in enumerate(fms):
            rows.append(['' if i else g, 'free / freedom (상승 경향†)' if fm == 'free' else fm, P2(pk(C43, fm)), P2(pk(CED, fm)), P2(pk(CAR, fm)), llstar(LL(CED.f(fm), CAR.f(fm), CED.N, CAR.N))])
    TH['5.1'] = ('표 5.1 자유 담론 핵심 개념의 세 가지 운동 (1,000어당)', ['운동 유형', '개념', '1643년 초판', '1644년 증보판', '『아레오파기티카』', 'LL (1644 대 아레오)'], rows)
    rows = []
    for fm in ['sf_cognition', 'sf_liberty', 'sf_authority', 'relational']:
        rows.append([LAB[fm], P2(pk(C43, fm)), P2(pk(CED, fm)), P2(pk(CAR, fm)), P2(LL(C43.f(fm), CED.f(fm), C43.N, CED.N)), P2(LL(CED.f(fm), CAR.f(fm), CED.N, CAR.N))])
    TH['5.1n'] = ('표 5.1 주: 의미장 단위 집계 (1,000어당)', ['의미장', '1643년 초판', '1644년 증보판', '『아레오파기티카』', 'LL 1643 대 1644', 'LL 1644 대 아레오'], rows)
    # 표 5.3 (+ 주의 LL)
    rows = []
    for lab, fm in [('사적 공간 어휘 (wife, husband, house 등)', 'private'), ('공적 공간 어휘 (commonwealth, nation, England, city, state, Parlament, people, publick)', 'public'),
                    ('2인칭 호명 (ye, you, your)', 'ye_you'), ('매체 어휘 (book, reading, printing, licence)', 'media'),
                    ('인식 어휘 (truth, know-, learn-, wisdom, trial, choice, opinion)', 'cognitive'), ('관계 어휘 (charity, solace, peace, conversation)', 'relational')]:
        rows.append([lab] + [P2(pk(c, fm)) for c in (C43, C44, CEP, CAR)])
    TH['5.3'] = ('표 5.3 자유 담론의 공간적 지표 (1,000어당)', ['지표', '1643년 초판', '1644년 본문', '1644년 서한', '『아레오파기티카』'], rows)
    TH['5.3n'] = ('표 5.3 주: 서한 대 『아레오파기티카』 LL', ['어휘군', 'LL'], [[LAB[fm], P2(LL(CEP.f(fm), CAR.f(fm), CEP.N, CAR.N))] for fm in ['public', 'ye_you', 'cognitive', 'media', 'relational']])
    # 표 5.4
    rows = []
    for lab, c, fms in [('『이혼의 교리와 규율』 1644년 본문', C44, ['marriage', 'reason', 'charity', 'conscience', 'judgement']),
                        ('『이혼의 교리와 규율』 1644년 전체 (서한 포함)', CED, ['parlament', 'truth', 'custom', 'marriage', 'charity', 'conscience']),
                        ('『아레오파기티카』', CAR, ['reading', 'book', 'judgement', 'reason', 'licence', 'free', 'liberty', 'conscience', 'truth', 'custom'])]:
        ps = [(fm, sum(c.pos(fm)) / len(c.pos(fm)) / c.N) for fm in fms]
        rows.append([lab, ' → '.join(f'{fm} ({p:.3f})' for fm, p in sorted(ps, key=lambda x: x[1]))])
    TH['5.4'] = ('표 5.4 핵심 개념의 텍스트 내 평균 출현 위치 (0 = 서두, 1 = 말미)', ['텍스트', '개념의 전개 순서 (평균 위치)'], rows)
    for k, v in TH.items(): R['TH_' + k] = v

    # ---------------------------------------------------------------- 4. 출력
    od = J('output'); td = os.path.join(od, 'tables'); fd = os.path.join(od, 'figures')
    os.makedirs(td, exist_ok=True); os.makedirs(fd, exist_ok=True)
    for k, (title, head, rows) in R.items():
        with open(os.path.join(td, k + '.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow([title]); w.writerow(head); w.writerows(rows)
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
        wb = openpyxl.Workbook(); wb.remove(wb.active)
        for k, (title, head, rows) in R.items():
            ws = wb.create_sheet(k[:31]); ws.append([title]); ws['A1'].font = Font(bold=True)
            ws.append(head)
            for c in ws[2]: c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='DDE4EC')
            for r in rows: ws.append(r)
            ws.column_dimensions['A'].width = 30
        ws = wb.create_sheet('families'); ws.append(['id', 'label', 'regex'])
        for k in FAM: ws.append([k, LAB[k], FAM[k].pattern])
        wb.save(os.path.join(od, 'results.xlsx')); xl = 'results.xlsx 작성'
    except ImportError:
        xl = 'openpyxl 없음: CSV만 작성'
    figures(R, fd)
    manifest()
    with open(os.path.join(od, 'run_log.txt'), 'w', encoding='utf-8') as f:
        f.write(f'실행 시각: {t0:%Y-%m-%d %H:%M:%S}\nPython: {sys.version.split()[0]} ({platform.system()})\n')
        f.write(f'Book II 투입본 = 원철자 전사본 v2: {bookII_ok}\n{xl}\n표 {len(R)}개, 그림 5개\n')
        f.write('코퍼스 SHA-256은 corpus/MANIFEST.tsv 참조\n')
    print(f'완료: 표 {len(R)}개 -> output/tables, 그림 -> output/figures, {xl}')
    return R

# ---------------------------------------------------------------- 그림(SVG, 표준 라이브러리)
FONT = "'Batang','바탕','Noto Serif KR','Times New Roman',serif"
def _t(x, y, s, size=26, anchor='middle', fill='#111', rot=None):
    s = str(s).replace('&', '&amp;').replace('<', '&lt;')
    tr = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-family="{FONT}"{tr}>{s}</text>'
def _save(p, W, H, body):
    open(p, 'w', encoding='utf-8').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#fff"/>{body}</svg>')

def figures(R, fd):
    C1, C2, CR, CB, CN = '#8c8c8c', '#2c3e50', '#c0392b', '#2a7fb8', '#b9c2cc'
    # F1 개념어 빈도 1643 vs 1644 본문
    rows = R['S1-1_concepts_1643_vs_1644body'][2]
    W, H, L, Rr, T, B = 2000, 860, 130, 1960, 110, 760; ymax = max(max(r[2], r[4]) for r in rows) * 1.1
    y = lambda v: B - v / ymax * (B - T); s = ''
    step = 2 if ymax > 6 else 1
    g = 0
    while g <= ymax:
        s += f'<line x1="{L}" x2="{Rr}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="#e6e6e6"/>' + _t(L - 14, y(g) + 9, g, anchor='end'); g += step
    gw = (Rr - L) / len(rows); bw = gw * .36
    order = sorted(rows, key=lambda r: -r[2])
    for i, r in enumerate(order):
        cx = L + gw * (i + .5)
        s += f'<rect x="{cx - bw:.1f}" y="{y(r[2]):.1f}" width="{bw - 2:.1f}" height="{B - y(r[2]):.1f}" fill="{C1}"/>'
        s += f'<rect x="{cx:.1f}" y="{y(r[4]):.1f}" width="{bw - 2:.1f}" height="{B - y(r[4]):.1f}" fill="{C2}"/>'
        if r[6] != 'n.s.': s += _t(cx + bw / 2, y(r[4]) - 12, r[6], 30, fill=CR)
        s += _t(cx, B + 40, r[0].split(' ')[0].split('/')[0], 27)
    s += f'<line x1="{L}" x2="{Rr}" y1="{B}" y2="{B}" stroke="#111" stroke-width="2"/><line x1="{L}" x2="{L}" y1="{T - 20}" y2="{B}" stroke="#111" stroke-width="2"/>'
    s += _t(W / 2, 50, '1643년 초판과 1644년 증보판 본문의 핵심 개념어 상대빈도 (별표는 LL 유의성, 보정 전)', 32)
    s += _t(45, (T + B) / 2, '1,000어당 상대빈도', 27, rot=-90)
    s += f'<rect x="1560" y="95" width="50" height="22" fill="{C1}"/>' + _t(1625, 114, '1643 초판', anchor='start')
    s += f'<rect x="1560" y="135" width="50" height="22" fill="{C2}"/>' + _t(1625, 154, '1644 증보판 본문', anchor='start')
    _save(os.path.join(fd, 'F1_concepts_1643_vs_1644body.svg'), W, H, s)
    # F2 문장 대응 구성
    al = dict((r[0], r[1]) for r in R['S1-3_alignment_tfidf'][2])
    def g3(lab):
        return [al[k] for k in al if k.startswith(lab) and ('대응 (cos' in k)][0], [al[k] for k in al if k.startswith(lab) and k.endswith('중간 %')][0], [al[k] for k in al if k.startswith(lab) and '신규율 (cos<0.35)' in k][0]
    W, H, L, Rr, T = 2000, 960, 330, 1920, 110; x = lambda v: L + v / 100 * (Rr - L); s = ''
    for i, lab in enumerate(['Book II', 'Book I']):
        yy = T + 20 + i * 290; h = 220; acc = 0
        for v, c in zip(g3(lab), ['#7f8c99', '#d9b44a', CR]):
            s += f'<rect x="{x(acc):.1f}" y="{yy}" width="{x(acc + v) - x(acc) - 2:.1f}" height="{h}" fill="{c}"/>'
            if v >= 4: s += _t((x(acc) + x(acc + v)) / 2, yy + h / 2 + 12, f'{v:.1f}%', 32, fill='#fff')
            acc += v
        s += _t(L - 16, yy + h / 2 + 10, lab, 28, anchor='end')
    ax = T + 620
    for gg in range(0, 101, 20):
        s += f'<line x1="{x(gg):.1f}" x2="{x(gg):.1f}" y1="{ax}" y2="{ax + 10}" stroke="#111"/>' + _t(x(gg), ax + 45, gg)
    s += f'<line x1="{L}" x2="{Rr}" y1="{ax}" y2="{ax}" stroke="#111" stroke-width="2"/>' + _t((L + Rr) / 2, ax + 95, '문장 비율 (%)', 28)
    s += _t(W / 2, 55, '1644년 증보판 본문의 구성: 초판 대응·중간·신규 문장의 비율 (TF-IDF 코사인)', 32)
    for i, (c, l) in enumerate([('#7f8c99', '초판 대응 (cos≥0.55)'), ('#d9b44a', '중간 (0.35≤cos<0.55)'), (CR, '신규 (cos<0.35)')]):
        s += f'<rect x="{L + i * 520}" y="{H - 55}" width="44" height="24" fill="{c}"/>' + _t(L + i * 520 + 58, H - 35, l, 26, anchor='start')
    _save(os.path.join(fd, 'F2_alignment_composition.svg'), W, H, s)
    # F3 키니스
    rows = R['T-2_keyness_epistle_vs_body'][2]
    d = sorted([(r[0].split(' ')[0], r[5] if r[7] == '서한' else -r[5], r[6]) for r in rows], key=lambda z: -z[1])
    W, H, L, Rr, T = 2000, 1150, 230, 1950, 100; lo = -40; hi = 20; x = lambda v: L + (v - lo) / (hi - lo) * (Rr - L); s = ''
    for gg in range(lo, hi + 1, 10):
        s += f'<line x1="{x(gg):.1f}" x2="{x(gg):.1f}" y1="{T}" y2="{T + len(d) * 78}" stroke="#e6e6e6"/>' + _t(x(gg), T + len(d) * 78 + 40, gg)
    for i, (nm, v, sg) in enumerate(d):
        yy = T + i * 78 + 12; c = (CR if v > 0 else C2) if sg != 'n.s.' else CN
        s += f'<rect x="{min(x(0), x(v)):.1f}" y="{yy}" width="{abs(x(v) - x(0)):.1f}" height="54" fill="{c}"/>' + _t(L - 14, yy + 38, nm, 28, anchor='end')
        lab = f'{v:.2f} {sg}'
        s += _t(x(v) + 12, yy + 38, lab, 24, anchor='start') if v > 0 else _t(x(v) - 12, yy + 38, lab, 24, anchor='end')
    s += f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="{T - 10}" y2="{T + len(d) * 78}" stroke="#111" stroke-width="2"/>'
    s += _t(W / 2, 50, '1644 서한 대 1644 본문의 어간군 키니스(keyness)', 32)
    s += _t((L + Rr) / 2, H - 40, 'Log-Likelihood (양수: 서한 초과 · 음수: 본문 초과; 회색은 유의차 없음)', 26)
    _save(os.path.join(fd, 'F3_keyness_epistle_vs_body.svg'), W, H, s)
    # F4 네 하위 코퍼스 막대
    t1 = {r[0].split(' ')[0]: r for r in R['T-2_keyness_epistle_vs_body'][2]}
    def four(fm):
        return [FAMV[fm][k] for k in ('1643', 'EP', '1644', 'AREO')]
    W, H = 3400, 1300; s = ''
    cols = [(C1, '1643 초판'), (CR, '1644 서한'), (C2, '1644 본문'), (CB, '아레오파기티카')]
    def panel(x0, x1, title, data, ymax, step):
        nonlocal s
        T, B = 110, 1140; y = lambda v: B - v / ymax * (B - T); gg = 0
        while gg <= ymax + 1e-9:
            s += f'<line x1="{x0}" x2="{x1}" y1="{y(gg):.1f}" y2="{y(gg):.1f}" stroke="#e6e6e6"/>' + _t(x0 - 12, y(gg) + 9, round(gg, 1), anchor='end'); gg += step
        gw = (x1 - x0) / len(data); bw = gw * .19
        for i, (nm, vals) in enumerate(data):
            cx = x0 + gw * (i + .5)
            for k, v in enumerate(vals):
                s += f'<rect x="{cx - 2 * bw + k * bw:.1f}" y="{y(v):.1f}" width="{bw - 3:.1f}" height="{B - y(v):.1f}" fill="{cols[k][0]}"/>'
            s += _t(cx, B + 42, nm, 28)
        s += f'<line x1="{x0}" x2="{x1}" y1="{B}" y2="{B}" stroke="#111" stroke-width="2"/><line x1="{x0}" x2="{x0}" y1="{T - 20}" y2="{B}" stroke="#111" stroke-width="2"/>'
        s += _t((x0 + x1) / 2, 60, title, 32) + _t(x0 - 85, (T + B) / 2, '1,000어당 상대빈도', 26, rot=-90)
    a = [(nm, four(fm)) for nm, fm in [('law', 'law_ext'), ('marriage', 'marriage'), ('divorce', 'divorce')]]
    b = [(fm, four(fm)) for fm in ['charity', 'truth', 'parlament', 'custom', 'reform', 'liberty']]
    panel(170, 1250, '(a) 법률·혼인 어간군', a, math.ceil(max(max(v) for _, v in a) / 2) * 2, 2)
    panel(1450, 3360, '(b) 수사·공적 담론 어간군', b, math.ceil(max(max(v) for _, v in b) * 2) / 2, .5)
    for i, (c, l) in enumerate(cols):
        s += f'<rect x="880" y="{110 + i * 44}" width="48" height="24" fill="{c}"/>' + _t(942, 131 + i * 44, l, 26, anchor='start')
    _save(os.path.join(fd, 'F4_four_subcorpora.svg'), W, H, s)
    # F5 아레오 10구간
    rows = R['S2x-1_areo_segments'][2]
    W, H, L, Rr, T, B = 2000, 900, 130, 1960, 110, 780; ymax = max(max(r[1:-1]) for r in rows) + 2
    y = lambda v: B - v / ymax * (B - T); x = lambda i: L + (Rr - L) * (i + .5) / 10; s = ''
    for gg in range(0, int(ymax) + 1, 5):
        s += f'<line x1="{L}" x2="{Rr}" y1="{y(gg):.1f}" y2="{y(gg):.1f}" stroke="#e6e6e6"/>' + _t(L - 14, y(gg) + 9, gg, anchor='end')
    for (r, c) in zip(rows, [C2, '#d9b44a', CR]):
        pts = ' '.join(f'{x(i):.1f},{y(v):.1f}' for i, v in enumerate(r[1:-1]))
        s += f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="5"/>'
        s += ''.join(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="8" fill="{c}"/>' for i, v in enumerate(r[1:-1]))
    for i in range(10): s += _t(x(i), B + 40, f'{i + 1}', 26)
    s += f'<line x1="{L}" x2="{Rr}" y1="{B}" y2="{B}" stroke="#111" stroke-width="2"/>'
    s += _t(W / 2, 50, '『아레오파기티카』 10구간 분포: licence 계열·reading 계열·truth', 32) + _t((L + Rr) / 2, B + 90, '구간 (텍스트 길이 10등분)', 26)
    for i, (c, l) in enumerate([(C2, 'licence 계열'), ('#d9b44a', 'reading 계열'), (CR, 'truth')]):
        s += f'<rect x="{1500}" y="{100 + i * 40}" width="44" height="20" fill="{c}"/>' + _t(1560, 118 + i * 40, l, 24, anchor='start')
    _save(os.path.join(fd, 'F5_areo_segments.svg'), W, H, s)

def manifest():
    rows = [['path', 'role', 'tokens', 'sha256']]
    for sub, role in [('raw', '원시 전사본'), ('input', '분석 투입본'), ('sentences', '문장 분할')]:
        d = J('corpus', sub)
        for fn in sorted(os.listdir(d)):
            p = os.path.join(d, fn); b = open(p, 'rb').read()
            ntok = len(tokens(b.decode('utf-8'))) if sub == 'input' else ''
            rows.append([f'corpus/{sub}/{fn}', role, ntok, hashlib.sha256(b).hexdigest()])
    with open(J('corpus', 'MANIFEST.tsv'), 'w', encoding='utf-8', newline='') as f:
        csv.writer(f, delimiter='\t').writerows(rows)

FAM, LAB = load_families()
FAMV = {}
if __name__ == '__main__':
    # F4용 사전 계산(코퍼스별 /1,000어)
    _raw, _ = prepare()
    _T = {k: tokens(v) for k, v in _raw.items()}
    _cs = {'1643': _T['DDD1643'], 'EP': _T['DDD1644_epistle'], '1644': _T['DDD1644_BookI'] + _T['DDD1644_BookII'], 'AREO': _T['AREO1644']}
    for fm in ['law_ext', 'marriage', 'divorce', 'charity', 'truth', 'parlament', 'custom', 'reform', 'liberty']:
        FAMV[fm] = {k: round(sum(1 for w in t if FAM[fm].fullmatch(w)) / len(t) * PER, 2) for k, t in _cs.items()}
    run()

# -*- coding: utf-8 -*-
"""
밀턴 4개 코퍼스(DDD1643 / DDD1644_epistle / DDD1644_body / AREO1644) 논증 궤적·행위자 분석
— 모든 수치는 이 스크립트 출력만 사용한다(본문에 손으로 숫자를 옮기지 않는다).

실행:  python3 docs/analysis/tables/arg_agency_analysis.py   (저장소 루트에서)
입력:  corpus/sentences/{DDD1643,DDD1644_epistle,DDD1644_body,AREO1644}_sentences.tsv, config/settings.json
출력:  이 폴더의 S0~S18 *.csv, charts/, run_log.txt

설계
  1) 토큰화: config/settings.json 의 token_regex + 소문자화 + ’→' + common-wealth 정규화 (논문 파이프라인과 동일 규칙)
  2) 5구간: 작품 내 문장 순서를 유지한 채 누적 토큰량 기준 등분(1/5씩). 문장 수 등분 민감도 분석 병행.
  3) 5대 개념축: 축별 정규식 어휘군(철자 변이 포함) → 1,000어당 출현율·5축 구성비
  4) 행위자: 4범주(신적/국가·입법/개인/관습·교회법·검열) + 1·2인칭 대명사, 구문 위치(주어/목적·보어/전치사구) 휴리스틱
  5) 당위: 의무·금지·허용·강제·불가능 5계열 + 수동태 당위(행위자 생략) + 논리 연결어
  6) 층위: 1643 / 1644 유지(cos>=0.55) / 1644 신규(cos<0.35) / AREO1644 — TF-IDF 코사인 정렬 재계산
  7) 통계: 구간 간 변동의 순서 무작위화 검정(1,000회), Q5-Q1 부트스트랩 95% 구간(1,000회), 축×구간 χ²/Cramér's V
"""
import csv, json, math, os, random, re, statistics, collections, itertools

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))  # repository root
SENT = os.path.join(ROOT, 'corpus', 'sentences')
CFG = json.load(open(os.path.join(ROOT, 'config', 'settings.json'), encoding='utf-8'))
TAB = HERE
CHART = os.path.join(HERE, 'charts')
os.makedirs(CHART, exist_ok=True)

TOK = re.compile(CFG['token_regex'])
NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
PER = 1000
random.seed(20260707)   # 재현용 고정 시드

WORKS = [
    ('DDD1643', 'DDD1643_sentences.tsv', '『이혼의 교리와 규율』 초판(1643)'),
    ('DDD1644_epistle', 'DDD1644_epistle_sentences.tsv', '『이혼의 교리와 규율』 증보판 헌정서한(1644)'),
    ('DDD1644_body', 'DDD1644_body_sentences.tsv', '『이혼의 교리와 규율』 증보판 본문(1644)'),
    ('AREO1644', 'AREO1644_sentences.tsv', '『아레오파기티카』(1644)'),
]
WORK_LABEL = {w[0]: w[2] for w in WORKS}

# 분석 제외 행: 표제행·종결표지 (원번호는 보존)
NONPROSE = {
    ('DDD1643', '1'), ('AREO1644', '1'),
}
NONPROSE_RE = re.compile(r'^the end\.?$', re.I)


def tokens(text):
    t = text.replace('’', "'").lower()
    for r, b in NORM:
        t = r.sub(b, t)
    return [w.lower().replace('’', "'") for w in TOK.findall(t)]


def load():
    rows = []
    for w, fn, label in WORKS:
        path = os.path.join(SENT, fn)
        with open(path, encoding='utf-8-sig', newline='') as f:
            rd = csv.DictReader(f, delimiter='\t')
            for r in rd:
                no = r['No.']
                text = r['Sentence']
                keep = not (NONPROSE_RE.match(text.strip()) or (w, no) in NONPROSE)
                tk = tokens(text)
                rows.append(dict(work=w, no=int(no), book=r.get('Book', '') or '',
                                 chapter=r.get('Chapter', '') or '', para=r.get('Para', '') or '',
                                 text=text, tokens=tk, n=len(tk) if keep else 0, keep=keep))
    return rows


# ---------------------------------------------------------------- 어휘군
def R(*pats):
    return [re.compile(p) for p in pats]


AXES = collections.OrderedDict([
    ('A1', ('내면·고독·사랑·양심', [
        (R(r'conscien.*', r'conscionabl.*'), 'conscience'),
        (R(r'souls?', r'soules?', r'soule'), 'soul'),
        (R(r'minds?', r'mindes?'), 'mind'),
        (R(r'hearts?', r'harts?'), 'heart'),
        (R(r'inward.*'), 'inward'),
        (R(r'privat.*', r'domestick?'), 'private'),
        (R(r'solitar.*', r'alone', r'lonely', r'lonelines.*'), 'solitude'),
        (R(r'lov(e|es|ed|ing)', r"lov'd", r'love'), 'love'),
        (R(r'charit(y|ie|ies|ably)'), 'charity'),
        (R(r'affection.*'), 'affection'),
    ])),
    ('A2', ('성경·신학·율법주해', [
        (R(r'gods?', r'godhead', r'godly', r'godlie'), 'God'),
        (R(r'christ', r'christs', r'jesus'), 'Christ'),
        (R(r'christian.*'), 'Christian'),
        (R(r'spirit.*'), 'spirit'),
        (R(r'scriptures?', r'gospels?', r'gospell', r'evangel.*', r'testament.*'), 'Scripture'),
        (R(r'church.*'), 'church'),
        (R(r'faith', r'faithe', r'faithfull?', r'graces?', r'grace'), 'faith/grace'),
        (R(r'sin|sins|sinne|sinnes|sinfull|sinles|sinner|sinning'), 'sin'),
        (R(r'divin.*', r'providen.*'), 'divine/providence'),
        (R(r'theolog.*', r'divinity', r'divinitie'), 'theology'),
        (R(r'moses', r'paul', r'apostle.*', r'prophet.*', r'hebrew.*', r'jew.*', r'jews',
           r'israel.*', r'adam', r'abraham', r'david', r'solomon', r'pharis.*', r'sadduc.*',
           r'levit.*', r'deuteronom.*', r'exod.*', r'genesis'), 'biblical'),
        (R(r'heres.*'), 'heresy'),
    ])),
    ('A3', ('자연법·이성·형평', [
        (R(r'reason.*'), 'reason'),
        (R(r'natur(e|es|al|all|ally)'), 'nature'),
        (R(r'equit.*', r'equall?', r'equally', r'equallity'), 'equity'),
        (R(r'just', r'justly', r'justice', r'justices', r'unjust.*', r'righteous.*'), 'justice'),
        (R(r'honest.*', r'honestie'), 'honesty'),
        (R(r'fit.*', r'fitnesse?', r'decent.*', r'decenc.*'), 'fitness/decency'),
    ])),
    ('A4', ('법·의회·공공성·관습', [
        (R(r'law', r'laws', r'lawes', r'lawe'), 'law'),
        (R(r'parl[ai]?aments?'), 'Parlament'),
        (R(r'canons?', r'canonicall'), 'canon law'),
        (R(r'statute.*', r'ordinance.*', r'decree.*', r'edict.*'), 'statute'),
        (R(r'custom.*'), 'custom'),
        (R(r'states?', r'govern.*', r'magistra.*', r'commonwealths?', r'republ.*'), 'state/government'),
        (R(r'publick.*', r'publicke', r'publickly', r'publicknesse?'), 'publick'),
        (R(r'peoples?', r'nations?', r'cit(y|ies|ty)', r'citizen.*', r'subjects?'), 'people/nation'),
        (R(r'assembly', r'assemblies', r'synod.*', r'councell?', r'councill?', r'senate'), 'assembly'),
        (R(r'england', r'english', r'brittish'), 'England'),
    ])),
    ('A5', ('자유·속박·진리·검열', [
        (R(r'libert(y|ie|ies)'), 'liberty'),
        (R(r'free', r"free'd", r'freely', r'freedome?', r'freedomes?'), 'free'),
        (R(r'bond.*', r'servitude', r'slave.*', r'slavery', r'thrald.*'), 'bondage'),
        (R(r'truths?', r'trueths?'), 'truth'),
        (R(r'errou?rs?', r'erroures?', r'falshood', r'false'), 'error'),
        (R(r'(un)?licen[cs].*', r"unlicen't", r'censur.*', r'censor.*'), 'licence/censure'),
        (R(r'print.*', r'presse', r'presses'), 'printing'),
        (R(r'opinion.*'), 'opinion'),
    ])),
])

# 지식·독서 어휘군(축 외부 별도 지표)
EXTRA_SETS = collections.OrderedDict([
    ('knowledge', R(r'know.*')),
    ('learning', R(r'learn.*')),
    ('reading', R(r'read', r'reads', r'reading', r'readings', r'reader', r'readers')),
    ('book', R(r'books?', r'bookes?', r'booke')),
])

AGENTS = collections.OrderedDict([
    ('DIV', ('신적 행위자(하나님·그리스도·모세)', [
        R(r'gods?', r'godhead'), R(r'christ', r'christs', r'jesus'), R(r'spirit'),
        R(r'moses'), R(r'apostle.*'), R(r'prophet.*'), R(r'scriptures?', r'gospel.*'),
        R(r'saviour', r'redeemer'),
    ])),
    ('STATE', ('국가·입법자(의회·왕·치안판사)', [
        R(r'parl[ai]?aments?'), R(r'states?'), R(r'govern.*'), R(r'magistra.*'),
        R(r'kings?'), R(r'princes?', r'princely'), R(r'assembly', r'assemblies'),
        R(r'synod.*'), R(r'councell?', r'councill?'), R(r'senate'),
        R(r'commonwealths?'),
    ])),
    ('PERSON', ('개인·남편·그리스도인', [
        R(r'man', r'men', r'mans'), R(r'husbands?'), R(r'wife', r'wives'),
        R(r'christian.*'), R(r'persons?'), R(r'people'), R(r'souls?'),
        R(r'reader.*'), R(r'authors?'), R(r'printers?', r'printer'),
    ])),
    ('NORM', ('관습·교회법·검열자', [
        R(r'custom.*'), R(r'canons?', r'canonicall'), R(r'church.*'),
        R(r'(un)?licen[cs]er.*', r'(un)?licen[cs]ing', r'(un)?licen[cs]e'),
        R(r'censur.*', r'censor.*'), R(r'prelat.*'), R(r'bishop.*'),
        R(r'clergie', r'clergy', r'clergyman'),
    ])),
])
PRONOUNS = collections.OrderedDict([
    ('FIRST', ('1인칭(I·we)', R(r'i', r'we', r'us', r'our', r'ours', r'me', r'my', r'mine'))),
    ('SECOND', ('2인칭(ye·you)', R(r'ye', r'yee', r'you', r'your', r'yours', r'thee', r'thou', r'thy', r'thine'))),
    ('THIRD', ('3인칭(he·they)', R(r'he', r'she', r'it', r'they', r'them', r'their', r'him', r'her', r'his'))),
])

PREPS = set('''by of from with to in against upon unto among amongst through without under
into at on touching concerning towards toward before after above below'''.split())

# 유한동사 후보(주어/목적어 위치 판정의 경계로 사용) — 어형 목록 + 굴절 어미
FINITE = set('''is are was were be been being am hath hast have has had do doth does did
can could will would shall should may might must ought need dare let'''.split())


def is_finite_tok(t):
    if t in FINITE:
        return True
    if len(t) > 4 and (t.endswith('eth') or t.endswith('')):
        pass
    return False


DEONTIC = collections.OrderedDict([
    ('M1', ('의무·당위(must·ought·should·shall)', R(r'\bmust\b', r'\bought\b', r'\bshould\b', r'\bshall\b', r'\boughtst\b'))),
    ('M2', ('금지(forbid·prohibit·restrain)', R(r'\bforbid.*', r'\bprohibit.*', r'\brestrain.*', r'\bhinder.*', r'\bdebarre.*', r'\bdeny\b', r'\bdeny\'d\b'))),
    ('M3', ('허용(permit·allow·suffer·let)', R(r'\bpermit.*', r'\ballow.*', r'\bsuffer\b', r'\bsuffer\'d\b', r'\blet\b', r'\bgrants?\b', r'\btolerat.*'))),
    ('M4', ('강제(force·compel·oblige·bind·require)', R(r'\bforc(e|es|ed|ing)\b', r'\bcompel.*', r'\bconstrain.*', r'\boblig.*', r'\bbind\b', r'\bbound\s+(?:to|by|up)\b', r'\brequir.*', r'\bcommand.*', r'\binjoyn.*', r'\bimpose.*'))),
    ('M5', ('불가능·금지된 가능(cannot·may not)', R(r'\bcannot\b', r'\bcan not\b', r'\bcould not\b', r'\bcould not\b', r'\bmay not\b', r'\bmust not\b', r'\bought not\b', r'\bnor can\b', r'\bneither can\b'))),
])
PASSIVE_DEONT = re.compile(
    r'\b(?:is|are|was|were|be|been|being|am|hath been|shall be|must be|may be|can be)\s+'
    r'(?:\w+ly\s+)?(forbidden|forbid|permitted|allow\'d|allowed|compell\'d|compelled|forc\'d|forced|'
    r'restrain\'d|restrained|bound|oblig\'d|obliged|required|deny\'d|denied|prohibited|'
    r'licenc\'d|licenced|licensed|ty\'d|tied|commanded|injoyn\'d|enjoin\'d)\b', re.I)

CONNECT = collections.OrderedDict([
    ('C1', ('조건·양보(if·unless·though)', R(r'\bif\b', r'\bunless\b', r'\bthough\b', r'\balthough\b', r'\balbeit\b', r'\bwhereas\b'))),
    ('C2', ('추론(therefore·hence·thus)', R(r'\btherefore\b', r'\bhence\b', r'\bthus\b', r'\bso that\b', r'\bwherefore\b', r'\bconsequently\b'))),
    ('C3', ('인과(because·since·for)', R(r'\bbecause\b', r'\bsince\b', r'\bfor that\b', r'\bfor if\b', r'\bfor though\b', r'\bfor when\b', r'\bseeing\b', r'\binsomuch\b', r'\binasmuch\b'))),
    ('C4', ('대조(but·yet·nevertheless)', R(r'\bbut\b', r'\byet\b', r'\bnevertheless\b', r'\bnotwithstanding\b', r'\bhowever\b'))),
])


def count_patterns(toks, pats):
    c = 0
    for t in toks:
        for p in pats:
            if p.fullmatch(t):
                c += 1
                break
    return c


def axis_counts(toks):
    out = collections.OrderedDict()
    for k, (label, groups) in AXES.items():
        out[k] = sum(count_patterns(toks, g) for g, _ in groups)
    return out


def axis_detail(toks):
    d = collections.OrderedDict()
    for k, (label, groups) in AXES.items():
        for g, name in groups:
            d.setdefault(k + ':' + name, 0)
            d[k + ':' + name] += count_patterns(toks, g)
    return d


def agent_tokens(toks, cat):
    if cat in AGENTS:
        raw = AGENTS[cat][1]
        groups = [p for sub in raw for p in (sub if isinstance(sub, list) else [sub])]
    else:
        groups = PRONOUNS[cat][1]
    idx = []
    for i, t in enumerate(toks):
        for p in groups:
            if p.fullmatch(t):
                idx.append(i)
                break
    return idx


VERB_STEMS = set("""command give call permit grant allow suffer force compel constrain oblige bind
require forbid prohibit restrain hinder deny debarre license licence censure suppresse suppress
make read begin follow hear say speake speak tell teach bid exhort counsell counsel warne warn
charge move draw lead judg judge condemne condemn punish pardon free set restore raise direct guide
take bring keep hold carrie carry lay put use turne turn returne return come go send shew show
work know seem live remain continue seek think consider approve dislike love hate feare fear hope
doubt believe perswade persuade resolve determine prove find receive accept reject refuse chuse choose
elect intend purpose meane mean enter joyne join divide separate dissolve abrogate enact ordaine ordain
expound interpret adde add write print publish put abolish establish confirme confirm teach
sacrifice offer pray worship serve honour honor obey disobey transgresse transgress sin
become beget beare bear give""".split())
IRREGULAR = {'was','were','is','are','be','been','being','am','hath','hast','have','has','had',
             'doe','do','doth','does','did','done','saith','said','say','says','gave','given','goes','went',
             'made','taken','took','kept','held','brought','wrought','spake','spoke','spoken','taught',
             'thought','found','felt','left','lost','sent','set','shewed','shown','shewn','written',
             'wrote','risen','rose','became','begot','begat','borne','born','strove','stood','fell',
             'known','knew','grew','grow','drew','drawn','led','laid','paid','said','saw','seen',
             'chose','chosen','forbad','forbade','forbidden','forbid','bore','bare','bound','bound',
             'cannot','can','could','will','would','shall','should','may','might','must','ought','let',
             'dare','needs','need'}
AUX = set('''is are was were be been being am hath hast have has had do doe doth does did
can could will would shall should may might must ought'''.split())
ADVERBS = {'not','never','ever','also','still','yet','then','now','so','thus','well','onely','only',
           'even','rather','first','last','once','alwayes','always','here','there','farre','far',
           'much','more','most','lesse','least','too','very','all','both','therfore','therefore',
           'indeed','indeede','verily','sure','surely','perhaps','perhapps','againe','again'}
DET = {'the','a','an','this','that','these','those','all','our','their','his','her','thy','your','my','its'}


def _is_verb(t):
    if t in IRREGULAR:
        return True
    for suf in ('s', 'es', 'ed', 'd', 'eth', 'ing', 'en'):
        if t.endswith(suf) and len(t) - len(suf) >= 3 and t[:-len(suf)] in VERB_STEMS:
            return True
    return t in VERB_STEMS


def _skip_back(toks, i):
    """i 앞에서 부사·조동사를 건너뛴 첫 어절 위치"""
    j = i - 1
    while j >= 0 and (toks[j] in ADVERBS or toks[j] in ('but', 'but', '&')):
        j -= 1
    return j


def agent_position(toks, idxs):
    """행위자 첫 언급의 구문 결합 유형(닫힌 동사 목록 기반 근사).
    'prep'  전치사구(전치사 + [한정사] + 행위자)
    'subj'  행위자 + [부사] + 동사형  (주어 결합)
    'obj'   동사형 + [부사] + 행위자  (목적어 결합)
    'other' 위 어느 틀에도 걸리지 않음
    """
    if not idxs:
        return None
    i = idxs[0]
    # 전치사구
    # 전치사구: 앞 3어절 안에 전치사가 있고 그 사이에 동사형이 없으면 전치사구로 본다
    for k in range(1, 4):
        j = i - k
        if j < 0:
            break
        if toks[j] in PREPS:
            return 'prep'
        if _is_verb(toks[j]):
            break
    # 주어 결합: 뒤 3어절 안에 동사형(조동사·계사 포함)
    for j in range(i + 1, min(len(toks), i + 4)):
        t = toks[j]
        if t in ADVERBS or t in DET:
            continue
        if _is_verb(t):
            return 'subj'
        break
    # 목적어 결합: 앞 3어절 안에 '어휘동사'(계사·조동사 제외)
    j = i - 1
    steps = 0
    while j >= 0 and steps < 4 and (toks[j] in ADVERBS or toks[j] in DET):
        j -= 1; steps += 1
    if j >= 0 and _is_verb(toks[j]) and toks[j] not in AUX:
        return 'obj'
    return 'other'


def find_multi(text, pats):
    n = 0
    for p in pats:
        n += len(p.findall(text))
    return n


def quantiles_by_tokens(rows, q=5):
    """누적 토큰량 기준 등분. 반환: [(qidx, [row...]), ...]"""
    tot = sum(r['n'] for r in rows)
    acc, out, cur, k = 0, [], [], 0
    for r in rows:
        cur.append(r)
        acc += r['n']
        if acc >= tot * (k + 1) / q and k < q - 1:
            out.append((k + 1, cur)); cur = []; k += 1
    out.append((k + 1, cur))
    return out


def quantiles_by_sentences(rows, q=5):
    n = len(rows)
    out = []
    for k in range(q):
        a = round(n * k / q); b = round(n * (k + 1) / q)
        out.append((k + 1, rows[a:b]))
    return out


# ---------------------------------------------------------------- 산출 유틸
def wcsv(name, header, rows, note=None):
    p = os.path.join(TAB, name)
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        if note:
            f.write('# ' + note + '\n')
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(r)
    return p


def fmt(x, n=2):
    return ('%.' + str(n) + 'f') % x


def rate(hits, ntok):
    return hits / ntok * PER if ntok else 0.0


def chi2_test(table):
    """table: 2차원 빈도. 반환 chi2, df, p, Cramér's V (행 합/열 합 0 제거)"""
    rows = [r for r in table if sum(r) > 0]
    if len(rows) < 2:
        return 0.0, 0, 1.0, 0.0
    cols = [j for j in range(len(table[0])) if sum(r[j] for r in rows) > 0]
    rows = [[r[j] for j in cols] for r in rows]
    if len(cols) < 2:
        return 0.0, 0, 1.0, 0.0
    R = [sum(r) for r in rows]; C = [sum(r[j] for r in rows) for j in range(len(cols))]
    N = sum(R)
    chi = 0.0
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            e = R[i] * C[j] / N
            if e > 0:
                chi += (v - e) ** 2 / e
    df = (len(rows) - 1) * (len(cols) - 1)
    try:
        from scipy.stats import chi2 as _c
        p = float(_c.sf(chi, df))
    except Exception:
        p = float('nan')
    v = math.sqrt(chi / (N * min(len(rows) - 1, len(cols) - 1))) if N else 0.0
    return chi, df, p, v


def boot_ci(vals_a, vals_b, reps=1000):
    """Q1 대 Q5 1,000어당 출현율 차이의 문장 단위 부트스트랩 95% 구간."""
    def r_of(sample):
        n = sum(x['n'] for x in sample)
        h = sum(x['h'] for x in sample)
        return rate(h, n)
    diffs = []
    for _ in range(reps):
        a = [random.choice(vals_a) for _ in vals_a]
        b = [random.choice(vals_b) for _ in vals_b]
        diffs.append(r_of(b) - r_of(a))
    diffs.sort()
    return diffs[int(0.025 * reps)], diffs[int(0.975 * reps)], statistics.mean(diffs)


def perm_test(rows, q=5, reps=1000):
    """문장 순서 무작위화 검정: 축별로 구간 간 (최대-최소) 출현율 폭이
    무작위 순서에서 기대되는 폭보다 큰지. 반환 {axis: (obs_range, p)}"""
    def ranges(seq):
        out = {}
        parts = quantiles_by_tokens(seq, q)
        for k in AXES:
            rr = []
            for _, grp in parts:
                rr.append(rate(sum(x['ax'][k] for x in grp), sum(x['n'] for x in grp)))
            out[k] = max(rr) - min(rr)
        return out
    obs = ranges(rows)
    cnt = collections.Counter()
    seq = list(rows)
    for _ in range(reps):
        random.shuffle(seq)
        rr = ranges(seq)
        for k in AXES:
            if rr[k] >= obs[k] - 1e-12:
                cnt[k] += 1
    return {k: (obs[k], (cnt[k] + 1) / (reps + 1)) for k in AXES}


# ---------------------------------------------------------------- 정렬(층위 구분)
def alignment(rows):
    """1643 문장 ↔ 1644 본문 문장 TF-IDF 코사인 정렬(논문 파이프라인과 동일 규칙)."""
    a = [r for r in rows if r['work'] == 'DDD1643' and r['n'] > 0]
    b = [r for r in rows if r['work'] == 'DDD1644_body' and r['n'] > 0]
    docs = [r['tokens'] for r in a] + [r['tokens'] for r in b]
    df = collections.Counter()
    tfs = []
    for d in docs:
        tf = collections.Counter(d)
        tfs.append(tf)
        for t in tf:
            df[t] += 1
    N = len(docs)
    idf = {t: math.log((1 + N) / (1 + c)) + 1 for t, c in df.items()}

    def vec(tf):
        v = {t: c * idf[t] for t, c in tf.items()}
        nrm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {t: x / nrm for t, x in v.items()}

    va = [vec(t) for t in tfs[:len(a)]]
    vb = [vec(t) for t in tfs[len(a):]]
    best = []
    for j, vbj in enumerate(vb):
        s = 0.0
        for i, vai in enumerate(va):
            if len(vai) > len(vbj):
                small, big = vbj, vai
            else:
                small, big = vai, vbj
            c = sum(x * big.get(t, 0.0) for t, x in small.items())
            if c > s:
                s = c
        best.append((b[j], s))
    return best


# ---------------------------------------------------------------- 본체
def main():
    log = []
    rows = load()
    bywork = collections.OrderedDict((w[0], [r for r in rows if r['work'] == w[0]]) for w in WORKS)

    # 지표 부착
    for r in rows:
        if not r['keep']:
            r['ax'] = {k: 0 for k in AXES}
            r['det'] = {}
            r['agent'] = {}
            r['deontic'] = {}
            r['connect'] = {}
            r['passive_deont'] = 0
            continue
        r['ax'] = axis_counts(r['tokens'])
        r['det'] = axis_detail(r['tokens'])
        r['agent'] = {c: agent_tokens(r['tokens'], c) for c in list(AGENTS) + list(PRONOUNS)}
        r['deontic'] = {k: find_multi(r['text'].lower(), pats) for k, (lab, pats) in DEONTIC.items()}
        r['connect'] = {k: find_multi(r['text'].lower(), pats) for k, (lab, pats) in CONNECT.items()}
        r['passive_deont'] = len(PASSIVE_DEONT.findall(r['text']))
        # 'for' 절두 인과어(쉼표·세미콜론·문장 첫머리)
        r['for_clause'] = len(re.findall(r'(?:^|[,;:]\s+)(?:for)\s', r['text']))

    # ---------- S0 코퍼스 개요
    s0 = []
    for w, fn, label in WORKS:
        rs = [r for r in bywork[w] if r['n'] > 0]
        s0.append([w, label, len(rs), sum(r['n'] for r in rs),
                   fmt(statistics.mean([r['n'] for r in rs]), 1)])
    wcsv('S0_corpus_overview.csv', ['id', '작품', '문장 수', '토큰 수', '평균 문장 길이(어)'], s0,
         note='분석 투입 문장(표제행·종결표지 제외). 토큰화·정규화는 config/settings.json 규칙.')
    log.append('S0 ' + str(s0))

    # ---------- S1 작품별 5구간 경계
    quint = collections.OrderedDict()
    s1 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        parts = quantiles_by_tokens(rs)
        quint[w] = parts
        for k, grp in parts:
            s1.append([w, 'Q%d' % k, grp[0]['no'], grp[-1]['no'], len(grp),
                       sum(x['n'] for x in grp)])
    wcsv('S1_quintile_boundaries.csv',
         ['작품', '구간', '첫 문장 No.', '끝 문장 No.', '문장 수', '토큰 수'], s1,
         note='누적 토큰량 등분(작품 내 문장 순서 유지). 구간 경계는 문장 단위로 끊었다.')
    log.append('S1 boundaries written')

    # ---------- S2 작품별 5축 총괄
    s2 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        n = sum(r['n'] for r in rs)
        tot_ax = sum(sum(r['ax'].values()) for r in rs)
        for k, (label, groups) in AXES.items():
            h = sum(r['ax'][k] for r in rs)
            s2.append([w, k, label, h, fmt(rate(h, n)), fmt(h / tot_ax * 100 if tot_ax else 0)])
        s2.append([w, '-', '5축 합계', tot_ax, fmt(rate(tot_ax, n)), '100.00'])
        for k, pats in EXTRA_SETS.items():
            h = sum(count_patterns(r['tokens'], pats) for r in rs)
            s2.append([w, 'X', '축 외부 지표: ' + k, h, fmt(rate(h, n)), ''])
    wcsv('S2_axis_overall.csv',
         ['작품', '축', '축 이름', '원빈도', '/1,000어', '5축 구성비(%)'], s2,
         note='5축 구성비는 해당 작품의 5축 총합을 100으로 둔 비율. 축 외부 지표는 구성비 계산에서 제외.')
    log.append('S2 written')

    # ---------- S3 5축 × 5구간 (작품별)
    s3 = []
    for w in bywork:
        for k, grp in quint[w]:
            n = sum(x['n'] for x in grp)
            tot = sum(sum(x['ax'].values()) for x in grp)
            for a in AXES:
                h = sum(x['ax'][a] for x in grp)
                s3.append([w, 'Q%d' % k, a, h, fmt(rate(h, n)), fmt(h / tot * 100 if tot else 0)])
    wcsv('S3_axis_by_quintile.csv',
         ['작품', '구간', '축', '원빈도', '/1,000어', '5축 구성비(%)'], s3)
    log.append('S3 written')

    # ---------- S4 Q1→Q5 변화 + 부트스트랩
    s4 = []
    for w in bywork:
        parts = dict(quint[w])
        for a in AXES:
            q1 = [x for x in parts[1]]
            q5 = [x for x in parts[5]]
            h1 = sum(x['ax'][a] for x in q1); n1 = sum(x['n'] for x in q1)
            h5 = sum(x['ax'][a] for x in q5); n5 = sum(x['n'] for x in q5)
            for x in q1:
                x['h'] = x['ax'][a]
            for x in q5:
                x['h'] = x['ax'][a]
            lo, hi, mu = boot_ci(q1, q5)
            peak = max(range(1, 6), key=lambda k: rate(sum(x['ax'][a] for x in parts[k]),
                                                       sum(x['n'] for x in parts[k])))
            verdict = '구간이 0 제외' if (lo > 0 or hi < 0) else '차이 미확인'
            s4.append([w, a, fmt(rate(h1, n1)), fmt(rate(h5, n5)), fmt(rate(h5, n5) - rate(h1, n1)),
                       fmt(lo), fmt(hi), 'Q%d' % peak, verdict])
    wcsv('S4_q1_to_q5_delta.csv',
         ['작품', '축', 'Q1 /1,000어', 'Q5 /1,000어', '차이(Q5-Q1)', '95% 하한', '95% 상한', '최고 구간', '판정'], s4,
         note='문장 단위 부트스트랩 1,000회, 시드 고정. 구간이 0을 포함하면 차이 미확인으로 처리.')
    log.append('S4 written')

    # ---------- S5 순서 무작위화 검정 · 축×구간 χ²
    s5 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        pr = perm_test(rs, reps=1000)
        parts = quint[w]
        for a in AXES:
            tab = [[sum(x['ax'][a] for x in grp), sum(x['n'] for x in grp) - sum(x['ax'][a] for x in grp)]
                   for _, grp in parts]
            chi, df, p, v = chi2_test(tab)
            obs, pp = pr[a]
            s5.append([w, a, fmt(obs), fmt(pp, 3), fmt(chi), df, ('%.3g' % p), fmt(v, 3)])
    wcsv('S5_arc_tests.csv',
         ['작품', '축', '관측 구간폭(/1,000어)', '순서 무작위화 p', 'χ²', 'df', 'χ² p', "Cramér's V"], s5,
         note='순서 무작위화 1,000회(문장 순서를 섞은 뒤 같은 5구간 등분 재계산). p가 작을수록 관측 궤적이 무작위 배열보다 구조적.')
    log.append('S5 written')

    # ---------- S6 행위자 범주별 언급률
    s6 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        n = sum(r['n'] for r in rs)
        for c in list(AGENTS) + list(PRONOUNS):
            h = sum(len(r['agent'][c]) for r in rs)
            sent_with = sum(1 for r in rs if r['agent'][c])
            s6.append([w, c,
                       (AGENTS[c][0] if c in AGENTS else PRONOUNS[c][0]),
                       h, fmt(rate(h, n)), sent_with, fmt(sent_with / len(rs) * 100)])
    wcsv('S6_agent_rates.csv',
         ['작품', '범주', '범주 이름', '원빈도', '/1,000어', '언급 문장 수', '문장 점유율(%)'], s6,
         note='범주별 어휘군은 부록 A 참조. 중복 분류 없음(한 어형은 한 범주).')
    log.append('S6 written')

    # ---------- S7 행위자 구문 위치
    s7 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        for c in list(AGENTS) + list(PRONOUNS):
            pos = collections.Counter()
            for r in rs:
                p = agent_position(r['tokens'], r['agent'][c])
                if p:
                    pos[p] += 1
            tot = sum(pos.values())
            s7.append([w, c, tot, pos['subj'], pos['obj'], pos['prep'], pos['other'],
                       fmt(pos['subj'] / tot * 100 if tot else 0),
                       fmt(pos['obj'] / tot * 100 if tot else 0),
                       fmt(pos['prep'] / tot * 100 if tot else 0)])
    wcsv('S7_agent_position.csv',
         ['작품', '범주', '판정 문장 수', '주어 결합', '목적어 결합', '전치사구', '판정 불가',
          '주어(%)', '목적어(%)', '전치사구(%)'], s7,
         note='문장 내 첫 언급만 판정. 규칙: 앞 3어절 내 전치사=전치사구, 뒤 3어절 내 동사형=주어 결합, 앞 3어절 내 동사형=목적어 결합, 그 밖=판정 불가. 동사형은 닫힌 목록(82개 어간+불규칙형)으로 판정.')
    log.append('S7 written')

    # ---------- S8 당위 표현
    s8 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        n = sum(r['n'] for r in rs)
        tot = 0
        for k, (lab, pats) in DEONTIC.items():
            h = sum(r['deontic'][k] for r in rs)
            tot += h
            s8.append([w, k, lab, h, fmt(rate(h, n))])
        s8.append([w, 'M0', '당위 표현 합계', tot, fmt(rate(tot, n))])
        pd = sum(r['passive_deont'] for r in rs)
        s8.append([w, 'MP', '수동태 당위(행위자 생략)', pd, fmt(rate(pd, n))])
        d_sents = [r for r in rs if sum(r['deontic'].values()) > 0]
        none_agent = sum(1 for r in d_sents
                         if not any(r['agent'][c] for c in AGENTS))
        s8.append([w, 'MN', '행위자 범주 없는 당위 문장', none_agent,
                   fmt(none_agent / len(d_sents) * 100 if d_sents else 0)])
        sec = sum(1 for r in d_sents if r['agent']['SECOND'])
        s8.append([w, 'MS', '2인칭 대상 당위 문장', sec,
                   fmt(sec / len(d_sents) * 100 if d_sents else 0)])
        s8.append([w, 'MP%', '당위 중 수동 비율(%)', '', fmt(pd / (tot or 1) * 100)])
    wcsv('S8_deontic.csv', ['작품', '계열', '계열 이름', '원빈도', '/1,000어'], s8)
    log.append('S8 written')

    # ---------- S9 당위 × 행위자 공기
    s9 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        for c in list(AGENTS) + list(PRONOUNS):
            n_d = sum(1 for r in rs if sum(r['deontic'].values()) > 0)
            both = sum(1 for r in rs if sum(r['deontic'].values()) > 0 and r['agent'][c])
            s9.append([w, c, n_d, both, fmt(both / n_d * 100 if n_d else 0)])
    wcsv('S9_deontic_x_agent.csv',
         ['작품', '범주', '당위 문장 수', '당위+범주 동시 문장', '당위 문장 중 점유(%)'], s9)
    log.append('S9 written')

    # ---------- S10 논리 연결어
    s10 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        n = sum(r['n'] for r in rs)
        tot = 0
        for k, (lab, pats) in CONNECT.items():
            h = sum(r['connect'][k] for r in rs)
            tot += h
            s10.append([w, k, lab, h, fmt(rate(h, n))])
        fc = sum(r['for_clause'] for r in rs)
        s10.append([w, 'C3b', "인과 'for' 절두", fc, fmt(rate(fc, n))])
        s10.append([w, 'C0', '연결어 합계(중복 포함)', tot + fc, fmt(rate(tot + fc, n))])
    wcsv('S10_connectives.csv', ['작품', '계열', '계열 이름', '원빈도', '/1,000어'], s10)
    log.append('S10 written')

    # ---------- S11 층위(1643 / 1644 유지 / 1644 신규 / AREO)
    ali = alignment(rows)
    layer_of = {}
    for r, s in ali:
        if s >= 0.55:
            layer_of[r['no']] = 'PRESERVED'
        elif s < 0.35:
            layer_of[r['no']] = 'NEW'
        else:
            layer_of[r['no']] = 'MIDDLE'
    n_p = sum(1 for v in layer_of.values() if v == 'PRESERVED')
    n_n = sum(1 for v in layer_of.values() if v == 'NEW')
    n_m = sum(1 for v in layer_of.values() if v == 'MIDDLE')
    tok_p = sum(r['n'] for r in rows if r['work'] == 'DDD1644_body' and layer_of.get(r['no']) == 'PRESERVED')
    tok_n = sum(r['n'] for r in rows if r['work'] == 'DDD1644_body' and layer_of.get(r['no']) == 'NEW')
    log.append('S11 alignment: preserved=%d new=%d middle=%d tokens p=%d n=%d' % (n_p, n_n, n_m, tok_p, tok_n))
    wcsv('S11_alignment_summary.csv', ['지표', '값'],
         [['보존 문장(cos>=0.55)', n_p], ['중간 구간(0.35~0.55)', n_m], ['신규 문장(cos<0.35)', n_n],
          ['보존 문장 토큰', tok_p], ['신규 문장 토큰', tok_n],
          ['1644 본문 전체 문장', n_p + n_n + n_m],
          ['1644 본문 전체 토큰', tok_p + tok_n + sum(r['n'] for r in rows if r['work'] == 'DDD1644_body' and layer_of.get(r['no']) == 'MIDDLE')]],
         note='논문 파이프라인(config/settings.json alignment)과 동일 규칙으로 재계산. 기존 표 S1-3d와 대조해 재현성 확인.')

    layers = collections.OrderedDict()
    layers['1643'] = [r for r in bywork['DDD1643'] if r['n'] > 0]
    layers['1644_preserved'] = [r for r in bywork['DDD1644_body'] if r['n'] > 0 and layer_of.get(r['no']) == 'PRESERVED']
    layers['1644_new'] = [r for r in bywork['DDD1644_body'] if r['n'] > 0 and layer_of.get(r['no']) == 'NEW']
    layers['AREO1644'] = [r for r in bywork['AREO1644'] if r['n'] > 0]

    s12 = []
    for lab, rs in layers.items():
        n = sum(r['n'] for r in rs)
        tot = sum(sum(r['ax'].values()) for r in rs)
        s12.append([lab, len(rs), n, '5축 합계', tot, fmt(rate(tot, n)), ''])
        for k in AXES:
            h = sum(r['ax'][k] for r in rs)
            s12.append([lab, '', '', k, h, fmt(rate(h, n)), fmt(h / tot * 100 if tot else 0)])
        for c in AGENTS:
            h = sum(len(r['agent'][c]) for r in rs)
            s12.append([lab, '', '', '행위자 ' + c, h, fmt(rate(h, n)), ''])
        for k in DEONTIC:
            h = sum(r['deontic'][k] for r in rs)
            s12.append([lab, '', '', '당위 ' + k, h, fmt(rate(h, n)), ''])
        pd = sum(r['passive_deont'] for r in rs)
        s12.append([lab, '', '', '수동태 당위', pd, fmt(rate(pd, n)), ''])
    wcsv('S12_layers.csv', ['층위', '문장 수', '토큰 수', '지표', '원빈도', '/1,000어', '5축 구성비(%)'], s12,
         note='층위: 1643 초판 / 1644 증보판 중 보존 문장 / 1644 신규 문장 / 아레오파기티카.')
    log.append('S12 written')

    # ---------- S13 Book I 대 Book II (1644 본문)
    s13 = []
    book_rows = {'I': [r for r in bywork['DDD1644_body'] if r['n'] > 0 and r['book'] == 'I'],
                 'II': [r for r in bywork['DDD1644_body'] if r['n'] > 0 and r['book'] == 'II']}
    for bk, rs in book_rows.items():
        n = sum(r['n'] for r in rs)
        tot = sum(sum(r['ax'].values()) for r in rs)
        s13.append(['Book ' + bk, len(rs), n, '5축 합계', tot, fmt(rate(tot, n)), ''])
        for k in AXES:
            h = sum(r['ax'][k] for r in rs)
            s13.append(['Book ' + bk, '', '', k, h, fmt(rate(h, n)), fmt(h / tot * 100 if tot else 0)])
        for c in AGENTS:
            h = sum(len(r['agent'][c]) for r in rs)
            s13.append(['Book ' + bk, '', '', '행위자 ' + c, h, fmt(rate(h, n)), ''])
        for k in DEONTIC:
            h = sum(r['deontic'][k] for r in rs)
            s13.append(['Book ' + bk, '', '', '당위 ' + k, h, fmt(rate(h, n)), ''])
    wcsv('S13_book1_vs_book2.csv', ['구분', '문장 수', '토큰 수', '지표', '원빈도', '/1,000어', '5축 구성비(%)'], s13)

    # ---------- S14 축 구성비 χ² (작품 간)
    tab = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        tab.append([sum(r['ax'][k] for r in rs) for k in AXES])
    chi, df, p, v = chi2_test(tab)
    s14 = [['5축 구성비 작품 간 동질성', fmt(chi), df, '%.3g' % p, fmt(v, 3)]]
    tab2 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        tab2.append([sum(len(r['agent'][c]) for r in rs) for c in AGENTS])
    chi2_, df2, p2, v2 = chi2_test(tab2)
    s14.append(['행위자 범주 구성 작품 간 동질성', fmt(chi2_), df2, '%.3g' % p2, fmt(v2, 3)])
    tab3 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        tab3.append([sum(r['deontic'][k] for r in rs) for k in DEONTIC])
    chi3, df3, p3, v3 = chi2_test(tab3)
    s14.append(['당위 계열 구성 작품 간 동질성', fmt(chi3), df3, '%.3g' % p3, fmt(v3, 3)])
    wcsv('S14_homogeneity.csv', ['검정', 'χ²', 'df', 'p', "Cramér's V"], s14,
         note='문장 단위 관측이 서로 독립이 아니므로 p값은 참고용(기술적 지표). 판정은 S5의 순서 무작위화와 S4 부트스트랩을 우선.')

    # ---------- S15 축 세부 어휘별 (부록용)
    s15 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        n = sum(r['n'] for r in rs)
        keys = sorted({k for r in rs for k in r['det']})
        for key in keys:
            h = sum(r['det'].get(key, 0) for r in rs)
            s15.append([w, key.split(':')[0], key.split(':', 1)[1], h, fmt(rate(h, n))])
    wcsv('S15_axis_lexeme_detail.csv', ['작품', '축', '어휘 항목', '원빈도', '/1,000어'], s15)

    # ---------- S16 순서 민감도(문장 수 등분)
    s16 = []
    for w in bywork:
        rs = [r for r in bywork[w] if r['n'] > 0]
        pt = dict(quantiles_by_tokens(rs))
        ps = dict(quantiles_by_sentences(rs))
        for a in AXES:
            ptok = max(range(1, 6), key=lambda k: rate(sum(x['ax'][a] for x in pt[k]), sum(x['n'] for x in pt[k])))
            psen = max(range(1, 6), key=lambda k: rate(sum(x['ax'][a] for x in ps[k]), sum(x['n'] for x in ps[k])))
            s16.append([w, a, 'Q%d' % ptok, 'Q%d' % psen, '일치' if ptok == psen else '불일치'])
    wcsv('S16_split_sensitivity.csv', ['작품', '축', '최고 구간(토큰 등분)', '최고 구간(문장 수 등분)', '판정'], s16,
         note='구간 분할 방식을 토큰 등분→문장 수 등분으로 바꿔도 최고 구간이 유지되는지 확인.')

    # ---------- S17 구간별 행위자·당위·연결어 밀도 (차트용)
    s17 = []
    for w in bywork:
        for k, grp in quint[w]:
            n = sum(x['n'] for x in grp)
            row = [w, 'Q%d' % k, n]
            for c in list(AGENTS) + list(PRONOUNS):
                row.append(fmt(rate(sum(len(x['agent'][c]) for x in grp), n)))
            for d in DEONTIC:
                row.append(fmt(rate(sum(x['deontic'][d] for x in grp), n)))
            row.append(fmt(rate(sum(sum(x['deontic'].values()) for x in grp), n)))
            row.append(fmt(rate(sum(x['connect']['C2'] for x in grp), n)))
            s17.append(row)
    wcsv('S17_quintile_agency.csv',
         ['작품', '구간', '토큰 수'] + ['행위자 ' + c for c in list(AGENTS) + list(PRONOUNS)]
         + ['당위 ' + d for d in DEONTIC] + ['당위 합계', '추론 연결어 C2'], s17,
         note='구간별 1,000어당 출현율. 차트 F5·F6의 원자료.')

    with open(os.path.join(HERE, 'run_log.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main()


def turning_points():
    """구간별 지배축과 축별 최대 계단 변화(전환점)를 표로 남긴다."""
    rows = [r for r in load() if r['keep']]
    for r in rows:
        r['ax'] = axis_counts(r['tokens'])
    bywork = collections.OrderedDict((w[0], [r for r in rows if r['work'] == w[0]]) for w in WORKS)
    out = []
    for w in bywork:
        parts = quantiles_by_tokens(bywork[w])
        prof = {}
        for k, grp in parts:
            n = sum(x['n'] for x in grp)
            prof[k] = {a: rate(sum(x['ax'][a] for x in grp), n) for a in AXES}
        dom = {k: max(AXES, key=lambda a: prof[k][a]) for k in prof}
        for k in range(1, 5):
            out.append([w, 'Q%d→Q%d' % (k, k + 1),
                        ' / '.join('%s %.2f' % (a, prof[k][a]) for a in AXES),
                        ' / '.join('%s %.2f' % (a, prof[k + 1][a]) for a in AXES),
                        dom[k], dom[k + 1],
                        '지배축 유지' if dom[k] == dom[k + 1] else '지배축 교체(%s→%s)' % (dom[k], dom[k + 1])])
        # 축별 최대 계단
        for a in AXES:
            steps = [(prof[k + 1][a] - prof[k][a], k) for k in range(1, 5)]
            d, k = max(steps, key=lambda t: abs(t[0]))
            out.append([w, '%s 최대 계단' % a, 'Q%d %.2f' % (k, prof[k][a]),
                        'Q%d %.2f' % (k + 1, prof[k + 1][a]), '', '', '%+.2f' % d])
    wcsv('S18_turning_points.csv',
         ['작품', '구간', '앞 구간 축별 /1,000어', '뒤 구간 축별 /1,000어', '앞 지배축', '뒤 지배축', '판정'], out,
         note='전환점 = 인접 구간 사이 축 밀도의 최대 계단. 지배축 = 5구간 각각에서 밀도가 가장 높은 축.')
    with open(os.path.join(HERE, 'run_log.txt'), 'a', encoding='utf-8') as f:
        f.write('S18 written\n')


if __name__ == '__main__':
    turning_points()

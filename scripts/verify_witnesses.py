# -*- coding: utf-8 -*-
"""
1644년 증보판 코퍼스 검증: 독립된 두 디지털 판본과 단어 단위로 대조한다.
  - Dartmouth College, The John Milton Reading Room (ed. Thomas H. Luxon; 1644년판 저본)
  - Wikisource, The Doctrine and Discipline of Divorce (1644)
실행: python scripts/verify_witnesses.py  (milton_pipeline.py를 먼저 실행해 corpus/input을 만든다)
결과: output/tables/W_1_summary.csv, W_2_differences.csv
다트머스 판은 패키지에 넣지 않고 실행 시 내려받는다(인터넷 연결 필요). 위키소스 판은 CC BY-SA로 corpus/witness에 포함.
대조 판본에만 있는 장 제목(CHAP. I 등), 표제, 'Errata', 'The End'는 코퍼스가 일부러 뺀 것이므로 '삽입'으로만 집계한다.
"""
import os, re, csv, json, difflib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *a: os.path.join(ROOT, *a)
CFG = json.load(open(J('config', 'settings.json'), encoding='utf-8'))
TOK = re.compile(CFG['token_regex']); SEP = '=' * 70
_NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
def _norm(t):
    for r_, b_ in _NORM: t = r_.sub(b_, t)
    return t
def tk(t): return [w.lower().replace('’', "'") for w in TOK.findall(_norm(t))]
def rd(p): return open(p, encoding='utf-8').read()
DART = {'DARTMOUTH_DDD1644_epistle.txt': 'parliament', 'DARTMOUTH_DDD1644_BookI.txt': 'book_1', 'DARTMOUTH_DDD1644_BookII.txt': 'book_2'}
def fetch_dartmouth(fn):
    """다트머스 판은 저작권(CC BY-ND, 텍스트 복제 제한) 때문에 패키지에 넣지 않는다. 실행할 때 내려받아 corpus/witness에 캐시한다."""
    import urllib.request, html as H
    url = 'https://milton.host.dartmouth.edu/reading_room/ddd/%s/text.shtml' % DART[fn]
    h = urllib.request.urlopen(url, timeout=60).read().decode('utf-8', 'replace')
    h = re.sub(r'<span class="msummary">.*?</span>\s*</p>', '</p>', h, flags=re.S)
    ps = [H.unescape(re.sub(r'<[^>]+>', '', p)) for p in re.findall(r'<p[^>]*>(.*?)</p>', h, flags=re.S)]
    t = '\n\n'.join(' '.join(p.split()) for p in ps if p.strip())
    os.makedirs(J('corpus', 'witness'), exist_ok=True)
    open(J('corpus', 'witness', fn), 'w', encoding='utf-8').write('# Dartmouth John Milton Reading Room, ' + url + ' (downloaded for verification only; not redistributed)\n' + SEP + '\n' + t)
def wit(fn):
    p = J('corpus', 'witness', fn)
    if not os.path.exists(p) and fn in DART:
        fetch_dartmouth(fn)
    return rd(p).split(SEP, 1)[1]
PARTS = [('헌정 서한', 'DDD1644_epistle.txt', 'DDD1644_epistle.txt'), ('Book I', 'DDD1644_BookI.txt', 'DDD1644_BookI.txt'), ('Book II', 'DDD1644_BookII.txt', 'DDD1644_BookII.txt')]
summ = [['부분', '대조 판본', '코퍼스 토큰', '대조 판본 토큰', '일치 토큰', '일치율(%)', '교체 구간', '삭제 구간(코퍼스에만)', '삽입 구간(대조 판본에만)']]
diffs = [['부분', '대조 판본', '유형', '코퍼스', '대조 판본', '앞 문맥(코퍼스)']]
for lab, inp, w in PARTS:
    a = tk(rd(J('corpus', 'input', inp)))
    for wname, pref in [('Dartmouth', 'DARTMOUTH_'), ('Wikisource', 'WIKISOURCE_')]:
        b = tk(wit(pref + w))
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False); op = sm.get_opcodes()
        same = sum(i2 - i1 for t, i1, i2, j1, j2 in op if t == 'equal')
        cnt = {t: sum(1 for o in op if o[0] == t) for t in ('replace', 'delete', 'insert')}
        summ.append([lab, wname, len(a), len(b), same, f'{100 * same / len(a):.2f}', cnt['replace'], cnt['delete'], cnt['insert']])
        for t, i1, i2, j1, j2 in op:
            if t == 'equal': continue
            diffs.append([lab, wname, t, ' '.join(a[i1:i2])[:80], ' '.join(b[j1:j2])[:80], ' '.join(a[max(0, i1 - 4):i1])])
os.makedirs(J('output', 'tables'), exist_ok=True)
for name, title, rows in [('W_1_summary', '1644 코퍼스와 두 디지털 판본의 단어 단위 대조', summ), ('W_2_differences', '대조 차이 목록', diffs)]:
    with open(J('output', 'tables', name + '.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh); w.writerow([title]); w.writerows(rows)
print('완료: W_1_summary, W_2_differences')

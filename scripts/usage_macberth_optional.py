# -*- coding: utf-8 -*-
"""
(선택) MacBERTh 문맥 임베딩으로 용례 차이 보기 — 저자 PC에서만 실행. 이 패키지의 결과표에는 포함하지 않았다(실행·검증 전).
필요: pip install torch transformers  (인터넷 연결 필요, 모델 emanjavacas/MacBERTh 약 440MB, MIT 라이선스)
방법: 개념어의 각 출현에 대해 MacBERTh 마지막 층 벡터를 구하고, 두 코퍼스 사이 평균 쌍거리(APD)를 각 코퍼스 내부 APD와 비교한다.
      코퍼스 표지를 섞는 순열 검정(2,000회)으로 p를 구한다. usage_context.py와 같은 질문을 다른 표현 방식으로 묻는다.
"""
import os, re, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda *a: os.path.join(ROOT, *a)
def main():
    import torch
    from transformers import AutoTokenizer, AutoModel
    tok = AutoTokenizer.from_pretrained('emanjavacas/MacBERTh'); mdl = AutoModel.from_pretrained('emanjavacas/MacBERTh').eval()
    CFG = json.load(open(J('config', 'settings.json'), encoding='utf-8')); TOK = re.compile(CFG['token_regex'])
_NORM = [(re.compile(a), b) for a, b in CFG.get('token_normalize', [])]
def _norm(t):
    for r_, b_ in _NORM: t = r_.sub(b_, t)
    return t
    FAM = {}
    for line in open(J('config', 'families.tsv'), encoding='utf-8').read().splitlines()[1:]:
        if line.strip(): k, l, rx, *_ = line.split('\t'); FAM[k] = re.compile(rx)
    def words(fn): return TOK.findall(_norm(open(J('corpus', 'input', fn), encoding='utf-8').read()))
    C = {'ED': words('DDD1644_epistle.txt') + words('DDD1644_BookI.txt') + words('DDD1644_BookII.txt'), 'AREO': words('AREO1644.txt')}
    def vecs(ws, fam):
        out = []
        for i, w in enumerate(ws):
            if FAM[fam].fullmatch(w.lower()):
                ctx = ws[max(0, i - 40):i + 41]; pos = min(i, 40)
                enc = tok(ctx, is_split_into_words=True, return_tensors='pt', truncation=True, max_length=256)
                with torch.no_grad(): h = mdl(**enc).last_hidden_state[0]
                ids = [k for k, wid in enumerate(enc.word_ids()) if wid == pos]
                if ids: out.append(h[ids].mean(0))
        return out
    def apd(A, B): return float(torch.stack([1 - torch.nn.functional.cosine_similarity(a, b, dim=0) for a in A for b in B]).mean())
    rng = random.Random(1644)
    for fam in ['conscience', 'liberty', 'judgement', 'reason', 'truth']:
        A, B = vecs(C['ED'], fam), vecs(C['AREO'], fam); obs = apd(A, B); allv = A + B; n = len(A); null = []
        for _ in range(2000):
            idx = list(range(len(allv))); rng.shuffle(idx); null.append(apd([allv[i] for i in idx[:n]], [allv[i] for i in idx[n:]]))
        print(fam, len(A), len(B), round(obs, 4), 'p =', sum(1 for x in null if x >= obs) / len(null))
if __name__ == '__main__': main()

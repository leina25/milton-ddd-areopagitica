# 밀턴 4개 코퍼스의 논증 궤적과 행위자·당위 구문 분석

> 대상: 『이혼의 교리와 규율』 초판(1643)·증보판 헌정서한(1644)·증보판 본문(1644)·『아레오파기티카』(1644)
> 분석 문장 1,482개 / 79,713어 · 산출 스크립트 `analysis_tables/arg_agency_analysis.py`(재현 가능) · 모든 수치는 스크립트 실측치

## 1. 요약 — 다섯 가지 발견

**첫째, 네 작품의 개념 구성은 서로 다르며, 그 차이는 우연이 아니다.** 5축 구성비에 대한 작품 간 χ² 검정은 χ²=439.19(df=12, p=1.87e-86, Cramér's V=0.187)로, 작품에 따라 개념축의 배합이 달라진다. 특히 ⑤ 자유·속박·진리·검열 축의 구성비는 1643년 7.9%에서 『아레오파기티카』 34.8%로 4.4배가 된다.

**둘째, 각 작품 안에서 논증축이 이동하는 지점이 수치로 특정된다.** 1643년 판은 ② 성경·신학 축이 다섯 구간 내내 지배축이지만, Q2→Q3에서 ④ 법·의회·관습 축이 4.98 → 16.89로(+11.91) 급증한다. 증보판 본문은 Q2→Q3에서 ④ 축이 8.45 → 20.98(+12.53)로 뛰고, 『아레오파기티카』는 Q1의 지배축이 ④(13.27)였다가 Q3에서 ⑤(15.80)로 넘어간 뒤 끝까지 ⑤가 지배한다.

**셋째, 자유의 주체는 1인칭 주어로, 대립항은 전치사구로 이동한다.** 1인칭(I·we)이 문장 주어로 결합하는 비율은 1643년 26.97% → 증보판 본문 32.86% → 『아레오파기티카』 38.55%로 단조 증가한다. 반대로 관습·교회법·검열자 범주는 전치사구 결합률이 38.46% → 49.15% → 60.87%로 증가하고 주어 결합률은 15.38% → 9.78%로 감소한다. 즉 논증의 화자는 행위자로 전진하고, 논박의 대상은 행위 능력을 잃은 대상으로 후퇴한다.

**넷째, 당위의 대상이 하나님·개인에서 의회·관습으로 옮겨간다.** 당위 표현이 있는 문장 중 신적 행위자가 함께 나오는 비율은 1643년 56.71%에서 『아레오파기티카』 14.69%로 떨어지고, 관습·교회법·검열자 범주는 9.96%에서 32.77%로, 국가·입법자 범주는 6.06%에서 17.51%로 오른다. 같은 작품에서 2인칭(ye·you)을 향한 당위 문장 비율은 3.03%에서 18.64%가 된다. 명령은 더 이상 하나님의 것도, 남편의 것도 아니라 'ye'의 것이다.

**다섯째, 1644년 증보의 신규 문장은 '법'과 '허용'의 문장이다.** 1643년과 겹치는 보존 문장 355개(21,257어)와 새로 쓰인 신규 문장 316개(13,476어)를 비교하면, ④ 법·의회 축은 11.95 → 18.03/1,000어로 51% 늘고, 허용 계열(M3)은 3.01 → 5.71로 90% 늘어난다. 반면 의무·당위(M1)는 8.14 → 7.12로 줄고 신적 행위자는 14.02 → 13.36으로 거의 변하지 않는다. 증보는 신학을 늘린 것이 아니라 **법적 허용의 논증을 덧댄 것**이다.

## 2. 분석 설계

### 2.1 코퍼스

| 작품 | 문장 수 | 토큰 수 | 평균 문장 길이(어) |
|---|---|---|---|
| DDD 1643 초판 | 362 | 22,016 | 60.8 |
| DDD 1644 헌정서한 | 68 | 3,493 | 51.4 |
| DDD 1644 본문(Book I·II) | 702 | 36,189 | 51.6 |
| Areopagitica 1644 | 350 | 18,015 | 51.5 |
| 합계 | 1,482 | 79,713 | 53.8 |

TSV 전체 1,486행 가운데 표제행 2개(DDD1643 No.1, AREO1644 No.1)와 종결 표지 2개(`The end.`)를 제외한 1,482문장을 분석했다. 원번호(`No.`)는 그대로 보존했으므로 본문 인용의 번호는 TSV와 1대1로 대응한다.

### 2.2 토큰화와 구간 분할

토큰화는 논문 파이프라인과 동일 규칙을 쓴다(`config/settings.json`): `[A-Za-zÆæ]+(['’][A-Za-zÆæ]+)*`, 소문자화, `’→'`, `Common-wealth` 정규화. 원철자 변이는 어휘군 정규식 안에서 흡수했다(`libertie/liberty`, `charitie/charity`, `lawes/laws`, `trueth/truth`, `custome/custom`).

구간은 작품 안의 문장 순서를 유지한 채 **누적 토큰량 등분**으로 5개(Q1~Q5)로 나눴다. 구간별 토큰량이 같아지므로 구간 간 밀도 비교의 분모가 균등해진다. 경계는 문장 단위에서 끊었다.

| 작품 | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| DDD 1643 | No.2–67 | 68–136 | 137–205 | 206–287 | 288–363 |
| DDD 1644 서한 | 1–10 | 11–22 | 23–40 | 41–53 | 54–68 |
| DDD 1644 본문 | 1–124 | 125–250 | 251–417 | 418–567 | 568–702 |
| Areopagitica | 2–70 | 71–147 | 148–219 | 220–288 | 289–351 |

분할 방식의 영향을 확인하려고 문장 수 등분으로 다시 나눠 최고 구간이 유지되는지도 검정했다(2.6).

### 2.3 5대 개념축

각 축은 철자 변이를 포함한 정규식 어휘군으로 정의하고, 한 어형은 한 축에만 배정했다(중복 계상 없음). 전체 정규식은 부록 A에 있다.

- **① 내면·고독·사랑·양심** — conscience, soul, mind, heart, inward, private/domestick, solitary/alone, love, charity, affection
- **② 성경·신학·율법주해** — God, Christ, Christian, spirit, Scripture/gospel, church, faith/grace, sin, divine/providence, theology, 성경 인명·율법서
- **③ 자연법·이성·형평** — reason, nature, equity/equal, justice/just/unjust, honesty, fitness/decency
- **④ 법·의회·공공성·관습** — law, Parlament, canon, statute/ordinance/decree, custom, state/government/magistrate, publick, people/nation/city, assembly/synod/council, England
- **⑤ 자유·속박·진리·검열** — liberty, free/freedom, bondage/servitude/slave, truth, error/falshood, licence/censure, printing/press, opinion

지식·독서 어휘(know-, learn-, read-, book)는 어느 축에도 넣지 않고 축 외부 지표로 따로 보고했다. 이들 어휘가 ⑤ 축을 압도해 축 자체의 궤적을 가리기 때문이다(참고: Areopagitica에서 book 5.66, know- 3.72/1,000어).

### 2.4 행위자 범주와 구문 위치

행위자는 네 범주로 나눴다. **DIV** 신적 행위자(God, Christ, spirit, Moses, apostle, prophet, Scripture), **STATE** 국가·입법자(Parlament, state, government, magistrate, king, prince, assembly, synod, council, senate, commonwealth), **PERSON** 개인·남편·그리스도인(man/men, husband, wife, Christian, person, people, soul, reader, author, printer), **NORM** 관습·교회법·검열자(custom, canon, church, licenser/licencing, censor, prelate, bishop, clergy). 1·2·3인칭 대명사는 따로 세었다.

구문 위치는 완전한 구문 분석이 아니라 **닫힌 동사 목록에 기반한 결합 틀 판정**이다. 문장 안 첫 언급에 대해 (가) 앞 3어절 안에 전치사가 있으면 `전치사구`, (나) 뒤 3어절 안에 동사형(계사·조동사 포함)이 있으면 `주어 결합`, (다) 앞 3어절 안에 어휘동사가 있으면 `목적어 결합`, (라) 어디에도 걸리지 않으면 `판정 불가`로 두었다. 동사형은 82개 어간 목록과 불규칙형(gave, took, made, saith…)으로 판정한다. 이 가운데 '주어 결합'은 행위자 바로 뒤에 동사형이 인접하는지를 보는 것이므로, 곧 **행위자 + 능동 서술어**의 결합을 세는 일이다. 한편 수동태의 행위자(`by God`, `by the magistrate`)는 전치사구로 분류되므로, 전치사구 결합률에는 '행위자로 행위하되 문법적 주어 자리를 내준' 경우가 함께 들어간다. 이 점은 전치사구 비율을 해석할 때 감안해야 한다.

**수동 검증**: 무작위 표본 40건(주어 12, 전치사구 14, 목적어 14)을 직접 읽어 판정의 정확도를 확인했다. 주어 결합 11/12(91.7%), 전치사구 11.5/14(82%), 목적어 결합 11/14(78.6%)였다. 오류 유형은 세 가지로 한정된다 — (1) 4어절 이상 떨어진 전치사의 영향, (2) 동사·명사 동형어(`take licence`, `this command`), (3) 도치(`saith the apostle`). 따라서 **주어 결합률과 전치사구 결합률만 해석의 근거로 삼고, 목적어 결합률은 참고치로만 제시**한다.

### 2.5 당위·허용·강제와 논리 연결어

당위 표현은 5계열로 나눴다. M1 의무·당위(must, ought, should, shall), M2 금지(forbid, prohibit, restrain, hinder, debar, deny), M3 허용(permit, allow, suffer, let, grant, tolerate), M4 강제(force, compel, constrain, oblige, bind to/by, require, command, enjoin, impose), M5 불가능·금지된 가능(cannot, can not, could not, may not, must not, ought not, nor/neither can). 수동태 당위(`is forbidden`, `are compell'd` 따위)와, 행위자 범주가 하나도 없는 당위 문장, 2인칭을 향한 당위 문장을 별도 지표로 셌다.

주의할 점이 있다. 17세기 영어의 `shall`은 미래·예정의 용법과 당위의 용법이 겹친다. 따라서 M1은 **당위의 상한 추정치**로 읽어야 하고, 작품 간 비교에서는 M1보다 M3·M4의 대비가 더 신뢰할 만하다. `let`은 명령형 권유(`let them goe`)와 허용이 겹치고, `suffer`는 '허용하다'와 '고통받다'가 겹친다. 이 두 어형이 만드는 잡음은 3.2절에서 따로 언급한다.

논리 연결어는 조건·양보(if, unless, though, although, albeit, whereas), 추론(therefore, hence, thus, so that, wherefore), 인과(because, since, for that/for if/for though, seeing, insomuch), 대조(but, yet, nevertheless, notwithstanding, however)로 나눴다. 인과의 `for`는 전치사와 구별이 어려워 **쉼표·세미콜론·문장 첫머리에 오는 절두 `for`만** 따로 셌다.

### 2.6 통계

- **순서 무작위화 검정**: 문장 순서를 1,000번 섞은 뒤 같은 방식으로 5구간을 나누어 축별 (최대−최소) 밀도 폭을 계산하고, 관측 폭이 무작위 배열의 폭보다 큰지 확인했다. 관측 궤적이 실제 배열에 구조적으로 존재하는지를 묻는 검정이다.
- **Q5−Q1 차이의 95% 구간**: 문장 단위 부트스트랩 1,000회(시드 20260707 고정). 구간이 0을 포함하면 '차이 미확인'으로 처리했다.
- **χ²·Cramér's V**: 축×구간, 축×작품, 행위자×작품, 당위계열×작품의 분포 차이. 문장이 서로 독립이 아니므로 p값은 참고용으로만 쓰고, 판정은 위 두 검정을 우선한다.
- **분할 민감도**: 토큰 등분과 문장 수 등분에서 축별 최고 구간이 일치하는 비율은 20개 조합 중 14개(70%)였다. 불일치는 대개 인접 구간 사이의 근소한 차이에서 생겼고, Q1→Q5 방향성은 두 방식에서 같은 경우가 대부분이었다. 따라서 **궤적의 방향과 전환점은 보고하되, 최고 구간의 순위는 단정하지 않는다.**

## 3. 논증 궤적

![그림 1. 작품별 5대 개념축 구성비](analysis_tables/charts/F1_axis_share.png)

### 3.1 작품별 총괄

| 작품 | ① 내면 | ② 신학 | ③ 이성 | ④ 법·공공 | ⑤ 자유 | 5축 합계 |
|---|---|---|---|---|---|---|
| DDD 1643 | 8.18 | 21.39 | 9.40 | 12.54 | 4.41 | 55.91 |
| DDD 1644 서한 | 9.16 | 15.17 | 4.58 | 15.17 | 8.87 | 52.96 |
| DDD 1644 본문 | 7.57 | 22.91 | 8.73 | 14.87 | 4.03 | 58.11 |
| Areopagitica | 2.83 | 8.10 | 3.28 | 9.44 | 12.60 | 36.25 |

(단위 /1,000어. 5축 합계는 5축 어휘가 전체 토큰에서 차지하는 밀도.)

『아레오파기티카』만 5축 합계가 36.25로 낮다. 다른 작품들이 성경 주석의 어휘 밀도가 높은 반면, 『아레오파기티카』는 논증의 상당 부분을 서지·출판·검열의 실무 어휘와 수사적 확장으로 채우기 때문이다. 이 낮은 값 자체가 장르 전환의 신호다. 같은 작품에서 ⑤ 축은 12.60으로 네 작품 중 최고이며, ② 축은 8.10으로 최저다.

![그림 2. 5대 개념축의 5구간 궤적](analysis_tables/charts/F2_quintile_arcs.png)

### 3.2 DDD 1643 — 신학이 지배하는 가운데 법이 밀고 들어온다

1643년 판은 **다섯 구간 모두 ② 성경·신학 축이 지배축**이다(14.65 → 24.43 → 23.93 → 24.29 → 19.98). 그러나 그 아래에서 두 축이 크게 움직인다.

- **① 내면·양심 축은 U자형**이다: 12.69 → 7.46 → 5.86 → 6.81 → 7.81. 도입부의 내면 어휘 밀도가 가장 높고, 중반에 꺼졌다가 결말에서 다시 올라온다. 이는 결말부가 `charity`의 어휘로 닫히기 때문이다. 작품 전체 `charity` 28회 가운데 11회(39%)가 Q5에 몰리고, Q2·Q3에는 각각 2회·3회로 줄어든다. 개막(Q1, 5회)과 결말(Q5, 11회)에 자비의 어휘가 몰리는 **'charity 수미상관'이 수치로 확인**되는 지점이다. Q1→Q5 차이는 −4.88(/1,000어, 95% 구간 −8.93~−0.49)로 0을 포함하지 않는다. 다만 이는 '감소'가 아니라 '개막의 과열'로 읽는 편이 정확하다. Q1의 12.69는 1643년 판 안에서 가장 높은 ① 축 값이다.
- **④ 법·의회·관습 축은 Q2→Q3에서 4.98 → 16.89(+11.91)** 로 뛰고 Q4에 21.56으로 정점을 찍는다. 이 계단은 순서 무작위화 검정에서 p=0.001(관측 폭 16.59)로, 무작위 배열에서는 좀처럼 나오지 않는 폭이다. 1643년 판의 논증은 전반부에서 성경 주석으로 혼인 계약의 성격을 정초한 뒤, 후반부에서 그 결론을 법과 관습의 문제로 옮긴다.
- **⑤ 자유 축은 끝까지 낮다**(4.81~5.74). 1643년 판에는 아직 '자유'라는 어휘가 논증의 축이 아니다. 자유는 이혼의 허용이라는 결론에 딸려 나오는 것이지, 논증의 출발점이 아니다.

전환점을 정리하면 1643년 판은 **"내면의 고통(①) → 성경의 명령(②) → 법과 관습의 재해석(④) → 자비로 닫기(①)"** 의 고리를 그린다. ① 축의 U자는 이 고리의 시작과 끝을 표시한다.

### 3.3 DDD 1644 헌정서한 — 지배축이 세 번 바뀌는 수사적 셔틀

68문장·3,493어의 짧은 서한에서 지배축은 **④ → ⑤ → ② → ④**로 세 번 교체된다. 이는 다른 어떤 작품에서도 나타나지 않는 현상이다.

- Q1은 ④ 축(19.69)이 지배하며 `Custome`을 논한다. 서한의 첫 문장은 "가장 많은 제자를 끌어들인 스승"을 관습으로 답한다.
- Q2에서 ⑤ 축이 14.06으로 정점을 찍고, Q5에서는 1.51로 떨어진다(Q1→Q5 −12.55, 95% 구간 −24.40~−2.53). 자유·진리 어휘는 서한 중반의 일시적 수사이며, 끝까지 유지되는 축이 아니다.
- Q5에서 ④ 축이 다시 15.13으로 올라와 38.46%의 구성비를 차지한다. 서한은 **의회에 헌정하며 끝난다**. 마지막 문장은 "이 글을 주로 영국 의회에 바친 것이 배은망덕해 보이지 않도록"이라고 말한다.

요컨대 서한은 논증의 장소를 **관습 → 자유 → 신학 → 의회**로 옮겨 다니는 예비 동작이며, 그 마지막 착지점이 의회라는 사실이 증보판의 공적 성격을 예고한다. 1644년에 같은 해에 나온 두 텍스트가 같은 방향을 가리키는 것을 서한이 미리 지시하는 셈이다.

### 3.4 DDD 1644 본문 — Book I의 내면에서 Book II의 입법으로

증보판 본문을 Book별로 나누면 이동이 더 선명하다.

| 지표(/1,000어) | Book I (219문장) | Book II (483문장) |
|---|---|---|
| ① 내면·양심 | 9.39 | 6.56 |
| ② 성경·신학 | 19.79 | 24.63 |
| ③ 이성·형평 | 7.68 | 9.31 |
| ④ 법·의회·관습 | 7.45 | 18.97 |
| ⑤ 자유·검열 | 3.65 | 4.25 |
| M3 허용 | 1.94 | 5.28 |
| 신적 행위자 | 11.26 | 14.76 |
| 개인·남편 행위자 | 12.65 | 10.86 |

Book II에서 ④ 축은 Book I의 2.5배(18.97), 허용 표현은 2.7배(5.28)가 된다. 반면 ① 축은 9.39에서 6.56으로 줄고 개인 행위자도 12.65에서 10.86으로 줄어든다. **내면의 문제였던 것이 입법의 문제로 번역되는 과정**이 Book I과 Book II의 차이에 그대로 남아 있다.

본문 전체의 구간 궤적은 1643년 판과 같은 모양이다. Q2→Q3에서 ④ 축이 8.45 → 20.98(+12.53, 무작위화 p=0.001)로 뛰고, ② 축은 Q3에 32.09로 정점을 찍는다. 그러나 1643년 판과 달리 결말(Q5)에서 ④ 축이 16.48로 유지되고 ① 축도 8.17로 회복된다. 1643년 판이 자비의 어휘로 닫혔다면, 증보판은 **법적 결론을 유지한 채** 자비의 어휘를 덧붙여 닫는다.

### 3.5 Areopagitica — 의회를 향한 호명에서 진리의 논증으로

『아레오파기티카』의 궤적은 앞의 세 텍스트와 방향이 다르다.

- **Q1의 지배축은 ④(13.27)**, 그 다음이 ⑤(10.23)이다. 도입부는 의회와 국가를 향한 호명과 공적 사안의 제기로 시작한다. 이 작품에서 ④ 축의 최고점이 Q1이라는 사실이 중요하다. 법·의회의 어휘는 논증이 진행되면서 줄어들고(13.27 → 7.58), 대신 ⑤ 축이 Q3에 15.80으로 치솟아 끝까지 지배한다(15.45). ⑤ 축의 구간 폭 8.57은 무작위화 검정 p=0.041로 유의하다.
- **② 신학 축은 Q2에 9.18로 한 번 올라갔다가**(진리의 분절·사도 계승 서사) 다시 내려간다. 이 작품에서 신학은 논증의 토대가 아니라 **서사적 삽입**이다. 1643년 판에서 ② 축이 Q2~Q4에 23 이상을 유지하던 것과 대조된다.
- **① 내면 축은 Q3에 1.66까지 떨어졌다가 결말 Q5에 4.77로 오른다.** 결말의 상승은 Lord Brook을 추도하며 자비와 평화의 어휘로 닫는 대목이다. 1643년 판과 같은 '자비로 닫기'의 수사가 여기서 재등장하지만, 그 자비는 이제 개인의 이혼 문제가 아니라 **관용의 정치적 요구**에 붙어 있다.

논증의 이동을 한 문장으로 줄이면 이렇다. 1643년 판은 "성경이 이혼을 허락하는가"를 물었고, 1644년 본문은 "법이 무엇을 허용할 수 있는가"를 물었으며, 『아레오파기티카』는 **"누가 무엇을 말할 자유를 가지는가"**를 묻는다. 지배축의 이동(②→④→⑤)은 이 세 질문의 순서와 정확히 겹친다.

![그림 3. 개념축 밀도의 구간 편차](analysis_tables/charts/F3_deviation_heatmap.png)

### 3.6 전환점

| 작품 | 최대 계단 | 구간 | 변화(/1,000어) |
|---|---|---|---|
| DDD 1643 | ④ 법·공공 | Q2→Q3 | +11.91 |
| DDD 1643 | ② 신학 | Q1→Q2 | +9.77 |
| DDD 1644 서한 | ④ 법·공공 | Q1→Q2 | −13.89 |
| DDD 1644 서한 | ① 내면 | Q2→Q3 | +10.86 |
| DDD 1644 본문 | ④ 법·공공 | Q2→Q3 | +12.53 |
| DDD 1644 본문 | ② 신학 | Q3→Q4 | −9.72 |
| Areopagitica | ⑤ 자유·진리 | Q2→Q3 | +8.57 |
| Areopagitica | ④ 법·공공 | Q1→Q2 | −4.37 |

세 작품 모두에서 **④ 축의 최대 계단이 전반부(Q2→Q3 또는 Q1→Q2)에 몰려 있다.** 논증은 도입부에서 법의 문제를 한 번 크게 끌어들인 뒤, 후반부에서 그것을 다른 축(자비·진리)으로 넘긴다. 이 리듬은 1643년 판, 증보판 본문, 『아레오파기티카』에서 반복되며, 서한만이 예외적으로 ④ 축을 결말에 다시 놓는다.

### 3.7 궤적의 통계적 근거

| 작품 | 유의한 축(순서 무작위화 p<0.05) | 최대 관측 폭 |
|---|---|---|
| DDD 1643 | ①(0.006), ②(0.027), ③(0.007), ④(0.001) | ④ 16.59 |
| DDD 1644 서한 | ④(0.038) | ④ 18.17 |
| DDD 1644 본문 | ①(0.002), ②(0.001), ④(0.001) | ② 14.34 |
| Areopagitica | ⑤(0.041) | ⑤ 8.57 |

1643년 판과 증보판 본문은 4개 축에서 순서 구조가 유의하다. 즉 이 두 텍스트의 축 이동은 문장 길이의 우연한 배열로 설명되지 않는다. 반면 『아레오파기티카』는 ⑤ 축 하나만 유의하고 나머지 축은 무작위 배열과 구별되지 않는다. 이는 **『아레오파기티카』의 논증이 단일 축의 전진으로 조직되어 있다**는 뜻으로 읽을 수 있다. 실제로 이 작품의 지배축은 Q3 이후 ⑤ 하나이며, ⑤ 축의 밀도는 15.80·14.32·15.45로 거의 평평하게 유지된다.

## 4. 행위자와 당위

![그림 4. 행위자 범주별 언급 밀도](analysis_tables/charts/F4_agent_density.png)

### 4.1 누가 문장에 등장하는가

| 범주(/1,000어) | DDD 1643 | DDD 1644 서한 | DDD 1644 본문 | Areopagitica |
|---|---|---|---|---|
| 신적 행위자 | 14.26 | 9.45 | 13.51 | 3.50 |
| 국가·입법자 | 0.91 | 4.58 | 1.35 | 3.55 |
| 개인·남편·그리스도인 | 12.35 | 10.31 | 11.50 | 9.55 |
| 관습·교회법·검열자 | 2.00 | 4.87 | 1.85 | 6.66 |
| 1인칭(I·we) | 12.63 | 22.62 | 14.15 | 21.09 |
| 2인칭(ye·you) | 1.18 | 7.44 | 1.30 | 5.11 |

두 개의 급변이 있다. 첫째, **신적 행위자는 13~14에서 3.50으로 4분의 1이 된다.** 둘째, **관습·교회법·검열자 범주는 2.00(1643)에서 6.66(Areo)으로 3.3배**가 된다. 1643년 판의 대립항이 사람(남편·아내)과 성경 해석이었다면, 『아레오파기티카』의 대립항은 **관습과 검열 장치 그 자체**다.

2인칭의 증가(1.18 → 5.11)도 주목할 만하다. 1643년 판은 독자에게 말을 걸지 않는다. 『아레오파기티카』는 의회를 'ye'로 직접 호명하며, 그 호명이 논증의 추진력이 된다.

### 4.2 행위자는 주어로 서는가, 대상화되는가

![그림 5. 행위자 범주의 구문 위치](analysis_tables/charts/F5_agent_position.png)

| 범주 | 주어 결합률(%) 1643 → 1644본문 → Areo | 전치사구 결합률(%) 1643 → 1644본문 → Areo |
|---|---|---|
| 신적 행위자 | 21.69 → 23.00 → 22.00 | 49.74 → 48.56 → 48.00 |
| 국가·입법자 | 5.00 → 9.09 → 0.00 | 75.00 → 50.00 → 53.70 |
| 개인·남편·그리스도인 | 19.64 → 18.37 → 17.69 | 45.83 → 45.94 → 36.92 |
| 관습·교회법·검열자 | 15.38 → 15.25 → 9.78 | 38.46 → 49.15 → 60.87 |
| 1인칭(I·we) | 26.97 → 32.86 → 38.55 | 31.58 → 27.21 → 24.02 |

이 표가 이 보고서의 핵심이다. 세 개의 방향이 동시에 움직인다.

1. **1인칭이 주어 자리로 전진한다**(26.97 → 38.55). 『아레오파기티카』에서 `I`와 `we`는 논증의 주장을 떠받치는 문법적 주체다. "Give me the liberty to know…"(No.309)에서 `me`는 목적어지만, 같은 작품의 다수 문장에서 `we`는 "우리는 알 수 있다", "우리는 키울 수 있다"의 주어로 선다.
2. **관습·검열 범주가 전치사구로 후퇴한다**(38.46 → 60.87, 주어 결합 15.38 → 9.78). 검열자는 문장 안에서 행위의 주체가 아니라 수단·출처·대상(`by this cours of licencing`, `of the licenser`, `without a licencer`)으로 등장한다. 논박의 대상이 행위 능력을 잃고 사물화되는 것이다.
3. **신적 행위자의 위치는 변하지 않는다**(주어 21.69 → 22.00, 전치사구 49.74 → 48.00). 하나님은 언제나 같은 문법적 자리에 있다. 변하는 것은 하나님이 아니라 **하나님 옆에 서는 다른 행위자들**이다.

국가·입법자 범주의 주어 결합률이 0에 가까운 것은 이상한 결과가 아니라 정확한 결과다. `Parlament`라는 명사는 이 텍스트들에서 거의 언제나 호명의 대상(`to the Parlament of England`, `Lords and Commons`)으로 쓰인다. 의회는 문장의 주어가 아니라 **문장이 향하는 주소**다. 그리고 그 주소는 2인칭 대명사가 대신 받는다(2인칭 주어 결합률: 서한 26.67%, Areo 26.19%, 전치사구 42.86%).

### 4.3 당위의 계열

![그림 6. 당위 표현 계열의 작품별 분포](analysis_tables/charts/F6_deontic.png)

| 계열(/1,000어) | DDD 1643 | DDD 1644 서한 | DDD 1644 본문 | Areopagitica |
|---|---|---|---|---|
| M1 의무·당위 | 8.54 | 5.15 | 7.96 | 8.77 |
| M2 금지 | 2.27 | 1.15 | 2.10 | 2.28 |
| M3 허용 | 3.22 | 4.87 | 4.09 | 1.39 |
| M4 강제 | 3.50 | 0.86 | 3.26 | 0.78 |
| M5 불가능·금지된 가능 | 3.82 | 0.57 | 3.95 | 2.78 |
| 합계 | 21.35 | 12.60 | 21.36 | 15.99 |

『아레오파기티카』에서 M4 강제는 0.78로 네 작품 중 최저, M3 허용도 1.39로 최저다. 대신 M1이 8.77로 최고다. 이 조합은 **"강제하지 말라"는 요구를 강제의 어휘로 말하지 않고, 의무의 어휘로 말하는** 수사 전략을 반영한다. 밀턴은 검열관에게 "허용하라"고 요구하지 않는다. 그는 의회에게 "당신은 그럴 수 없다"고 말한다(`Ye cannot make us now lesse capable`, No.304).

당위 문장의 비율이 구간에 따라 어떻게 변하는지도 의미가 있다. 1643년 판은 Q3에 26.27로 정점을 찍고, 증보판 본문은 Q3에 24.83, 『아레오파기티카』는 Q3에 22.45로 정점을 찍은 뒤 Q5에 14.60으로 내려간다. **세 작품 모두 중반부에서 당위가 가장 빽빽하다.** 논증의 중반은 "무엇을 해야 하는가"를 몰아세우는 구간이고, 결말은 그것을 다른 어휘(자비·진리·평화)로 감싸는 구간이다.

### 4.4 당위의 대상이 옮겨간다

| 당위 문장 중 비율(%) | DDD 1643 | DDD 1644 서한 | DDD 1644 본문 | Areopagitica |
|---|---|---|---|---|
| 신적 행위자 동반 | 56.71 | 40.74 | 49.53 | 14.69 |
| 개인·남편 동반 | 50.65 | 55.56 | 44.10 | 41.81 |
| 국가·입법자 동반 | 6.06 | 18.52 | 6.60 | 17.51 |
| 관습·검열자 동반 | 9.96 | 14.81 | 9.20 | 32.77 |
| 2인칭 대상 | 3.03 | 18.52 | 3.30 | 18.64 |
| 행위자 범주 없음 | 20.35 | 22.22 | 28.07 | 33.33 |

1643년 판의 당위 문장은 하나님과 개인(남편·아내)의 것이다. 『아레오파기티카』의 당위 문장은 관습·검열자와 의회의 것이고, 5분의 1이 'ye'를 향한다. 같은 작품에서 행위자 범주가 전혀 없는 당위 문장이 33.33%로 가장 높다는 점도 함께 읽어야 한다. **당위가 특정 인격에 귀속되지 않고 제도 일반의 문제로 떠 있는** 문장이 늘어난다.

![그림 8. 구간별 당위·인칭 궤적](analysis_tables/charts/F8_quintile_deontic.png)

### 4.5 논리 연결어

| 계열(/1,000어) | DDD 1643 | DDD 1644 서한 | DDD 1644 본문 | Areopagitica |
|---|---|---|---|---|
| 조건·양보 | 7.40 | 5.73 | 7.85 | 6.88 |
| 추론 | 2.77 | 1.72 | 2.46 | 2.44 |
| 인과(절두 for 포함) | 5.77 | 4.29 | 5.11 | 3.72 |
| 대조 | 12.81 | 14.03 | 13.54 | 13.27 |

연결어 밀도는 네 작품에서 놀랄 만큼 비슷하다. 조건·양보는 5.7~7.9, 추론은 1.7~2.8, 대조는 12.8~14.0의 좁은 구간에 있다. **논증의 문장 단위 문법은 장르가 바뀌어도 유지된다.** 달라지는 것은 연결어의 양이 아니라 연결되는 명제의 내용이다. 이 결과는 밀턴의 산문 문체가 장르 전환에도 불구하고 하나의 통사적 습관을 공유한다는 점을 보여주며, 코퍼스가 동질적이라는 사전 검증으로도 쓸 수 있다.

### 4.6 자유의 주체와 대립항의 이동 — 구문 통계로 본 3단계

| 단계 | 주체(주어 자리) | 대립항(전치사구·대상 자리) | 근거 수치 |
|---|---|---|---|
| 1643 (내면·가정) | 하나님·개인(man, husband) | 성경의 문자·관습 | 1인칭 주어 26.97%, 신적 행위자 14.26 |
| 1644 본문 (법·입법) | 하나님·개인 + 법적 예외 | 관습·교회법 | ④ 축 14.87, M3 허용 4.09, 1인칭 주어 32.86% |
| 1644 Areo (시민·언론) | 1인칭(we)·의회(ye) | 관습·검열자 | 1인칭 주어 38.55%, NORM 전치사구 60.87%, 2인칭 당위 18.64% |

## 5. 3층위 비교 — 1643 유지분, 1644 신규분, 아레오파기티카

1643년 판과 증보판 본문을 문장 단위로 정렬했다(TF-IDF 코사인, 보존 ≥0.55, 신규 <0.35, 논문 파이프라인과 동일 규칙). 보존 355문장(21,257어), 중간 31문장, 신규 316문장(13,476어)이다. 기존 파이프라인 표(S1-3d)는 신규 315·보존 355·중간 32로, 신규/중간 경계에서 한 문장만 다르다(임계 0.35 근처). 재현성은 확보된 것으로 본다.

![그림 7. 3층위 비교](analysis_tables/charts/F7_layers.png)

| 지표(/1,000어) | 1643 | 1644 유지 | 1644 신규 | Areopagitica |
|---|---|---|---|---|
| ① 내면·양심 | 8.18 | 8.00 | 6.98 | 2.83 |
| ② 신학 | 21.39 | 21.22 | 25.30 | 8.10 |
| ③ 이성·형평 | 9.40 | 8.99 | 8.39 | 3.28 |
| ④ 법·공공 | 12.54 | 11.95 | 18.03 | 9.44 |
| ⑤ 자유·검열 | 4.41 | 4.38 | 3.34 | 12.60 |
| M3 허용 | 3.22 | 3.01 | 5.71 | 1.39 |
| M4 강제 | 3.50 | 3.53 | 2.97 | 0.78 |
| M1 의무 | 8.54 | 8.14 | 7.12 | 8.77 |
| 신적 행위자 | 14.26 | 14.02 | 13.36 | 3.50 |
| 국가·입법자 | 0.91 | 0.89 | 1.93 | 3.55 |

이 표는 '증보'의 성격을 정확히 보여준다. **유지분은 1643년 판과 거의 같다**(①②④⑤ 모든 축에서 차이가 0.6 이내). 즉 밀턴은 초판의 문장을 거의 손대지 않고 그대로 두었다. 변화는 신규분에 집중된다.

신규분의 특징은 세 가지다. 첫째, **④ 축이 18.03으로 유지분(11.95)보다 51% 높다.** 새로 쓴 문장의 절반은 법과 관습의 문장이다. 둘째, **M3 허용이 5.71로 유지분(3.01)의 1.9배**다. 새 문장은 "무엇이 허용되는가"를 다룬다. 셋째, **M1 의무는 7.12로 유지분(8.14)보다 낮다.** 증보는 명령을 늘린 것이 아니라 허용의 근거를 늘렸다.

반대로 ⑤ 자유 축은 신규분에서 3.34로 유지분(4.38)보다 낮다. 1644년 증보판 본문 안에는 아직 '언론의 자유'라는 논증이 없다. 그 논증은 같은 해에 별도의 책으로 나온다. **증보판과 『아레오파기티카』는 같은 방향의 두 걸음이지만, 같은 책의 두 장은 아니다.** 이 사실은 1644년을 하나의 전환점으로 묶어 서술할 때 반드시 구분해야 할 지점이다.

## 6. 대표 문장 정독 — 논증의 전환점에서

각 인용은 TSV `No.`와 구간을 함께 적었다. 원철자는 보존했고, 한국어 요지는 인용의 논증 기능을 밝히는 데 초점을 두었다.

### 6.1 DDD 1643

**No.2 (Q1) — 논증의 출발점을 '인간의 고통'에 놓는다**
> "Many men, whether it be their fate, or fond opinion, easily perswade themselves, if GOD would but be pleas'd a while to withdraw his just punishments from us, and to restraine what power either the devill, or any earthly enemy hath to worke us woe, that then mans nature would find immediate rest and releasement from all evils."

요지: 고통의 원인을 신의 징벌이나 악마의 힘으로 돌리는 통념을 먼저 세운다. 이 문장은 `GOD`를 문장의 주어로, `mans nature`를 목적어로 배치한다. 1643년 판의 신학적 좌표계가 첫 문장에서 이미 완성되어 있다. Q1의 ① 축 12.69는 이 도입부의 밀도다.

**No.28 (Q1) — 계약과 법의 목적을 형평으로 심판한다**
> "For all sense and reason and equity reclaimes that any Law or Cov'nant how solemn or strait soever … should bind against a prime and principall scope of its own institution … without suffering charity to step in and doe a confest good work of parting those whom nothing holds together."

요지: 법과 계약의 구속력을 그 제정 목적에 비추어 상대화하고, `charity`를 그 목적의 집행자로 세운다. ③ 형평과 ① 자비가 한 문장에서 만나는 지점이며, 1643년 판이 후반부에 ④ 법의 논증으로 넘어갈 수 있는 통로를 미리 열어 둔다.

**No.36 (Q1) — 내면의 고통을 법적 청구로 번역한다**
> "Yet wisdom and charity waighing Gods own institution, would think that the pining of a sad spirit wedded to lonelines should deserve to be free'd, aswell as the impatience of a sensuall desire so providently reliev'd."

요지: `sad spirit`·`lonelines`·`free'd`가 한 문장에 놓인다. 고독을 견디는 영혼이 '해방될 만하다'는 이 표현은 감정 서술이 아니라 법적 청구의 문법(`should deserve to be free'd`)이다. ① 축이 ④ 축으로 번역되는 순간을 보여주는 문장으로 인용할 만하다.

**No.363 (Q5) — 자비로 닫는 결말**
> "…I will have mercy and not sacrifice; for on that saying all the Law and Profets depend, much more the Gospel whose end and excellence is mercy and peace … That God the Son hath put all other things under his own feet; but his Commandments he hath left all under the feet of charity."

요지: 호세아 6:6을 인용해 율법 전체를 자비 아래 둔다. `charity`가 마지막 문장의 최종 술어 자리에 온다. Q5의 ① 축 상승(7.81)이 이 결말에서 나온다. 1643년 판의 논증은 **성경으로 시작해 성경으로 닫되, 그 사이에 법의 문제를 통과한다.**

### 6.2 DDD 1644 헌정서한

**No.1 (Q1) — 관습을 최고의 스승으로 세운다**
> "If it were seriously askt … who of all Teachers and Maisters that have ever taught, hath drawn the most Disciples after him, both in Religion, and in manners, it might bee not untruly answer'd, Custome."

요지: 서한은 `Custome`을 문장의 마지막, 즉 정보의 초점 자리에 놓는다. ④ 축이 Q1의 지배축이 되는 이유가 이 한 문장에 있다. 관습은 앞으로 논박할 대상이지만, 먼저 그것의 권위를 최대로 인정해 두어야 논박이 성립한다.

**No.68 (Q5) — 개인 헌사에서 의회 헌정으로**
> "And perhaps also heer I might have ended nameles, but that the addresse of these lines chiefly to the Parlament of England might have seem'd ingratefull not to acknowledge by whose Religious care … I enjoy the peace and studious leisure to remain, The Honourer and Attendant of their Noble worth and vertues, John Milton."

요지: '이름 없이 끝낼 수도 있었다'는 가정법이 곧 의회에 대한 헌정으로 뒤집힌다. 1인칭(`I`)이 세 번 나오고 `Parlament of England`가 문장의 중심에 놓인다. 서한의 ④ 축이 Q5에서 15.13으로 회복되는 지점이며, 사적 논의가 공적 논의로 넘어가는 문턱을 서명 직전의 문장으로 표시한다.

### 6.3 DDD 1644 본문

**No.155 (Book I, Q2) — 허용과 명령을 구별한다**
> "How doe we know mariage or single life to be of choice, but by such like words as these, I speak this by permission, not of commandment, I have no command of the Lord, yet I give my judgement?"

요지: 바울의 표현(`by permission, not of commandment`)을 인용해 혼인과 독신이 '명령'이 아니라 '선택'에 속함을 논증한다. M3 허용 계열의 신학적 근거가 이 문장이다. Book I의 M3가 1.94로 낮고 Book II에서 5.28로 오르는 변화의 출발점에 이 문장이 있다.

**No.240 (Book II, Q2) — '마음의 완악함' 논변을 반박한다**
> "Neither wil it serve to say this was permitted for the hardnes of their hearts, in that sense as it is usually explain'd, for the Law were then but a corrupt and erroneous School-master, teaching us to dash against a vitall maxim of reliegion, by doing foul evill in hope of some uncertain good."

요지: 상대의 핵심 논변(완악함 때문에 허용되었다)을 먼저 정확히 진술한 뒤, 그 해석이 율법을 '부패한 교사'로 만든다고 반박한다. 조건·양보와 추론의 연결어가 밀집한 전형적 반박 문장이며, ④ 축 급증 구간(Q2→Q3, +12.53)의 직전에 놓인다.

**No.667 (Book II, Q5) — 영어로 의회를 직접 호명한다**
> "It must be your suffrages and Votes, O English men, that this exploded decree of God and Moses may scape, and come off fair without the censure of a shamefull abrogating…"

요지: 『이혼의 교리와 규율』 안에서 갑자기 `O English men`과 `your suffrages and Votes`가 나온다. 당위(`must be`)의 주체가 하나님도 남편도 아닌 **투표하는 시민**이다. 이 문장은 1643년 판에는 없는 것이며, 『아레오파기티카』의 호명 방식(No.302, 303)을 미리 예고한다. 증보판 본문의 2인칭 밀도가 1.30으로 낮은 가운데 이 문장이 Q5에 놓여 있다는 사실 자체가 의미심장하다.

### 6.4 Areopagitica

**No.105 (Q2) — 시험되지 않은 덕을 거부한다**
> "I cannot praise a fugitive and cloister'd vertue, unexercis'd & unbreath'd, that never sallies out and sees her adversary, but slinks out of the race, where that immortall garland is to be run for, notwithout dust and heat."

요지: `I cannot`으로 시작하는 이 문장은 M5(불가능·금지된 가능) 계열의 대표형이다. 밀턴은 금지의 부당함을 '할 수 없다'는 자기 능력의 언어로 말한다. 봉쇄된 덕이라는 이미지가 개인의 내면(①)과 공적 경쟁(⑤)을 연결한다.

**No.154 (Q3) — 이성은 선택이다**
> "…many there be that complain of divin Providence for suffering Adam to transgresse, foolish tongues! when God gave him reason, he gave him freedom to choose, for reason is but choosing; he had bin else a meer artificiall Adam…"

요지: `God gave him reason, he gave him freedom to choose` — 신적 행위자가 주어로, `reason`과 `freedom`이 목적어로 나란히 놓인다. ① 이성과 ⑤ 자유가 **하나의 통사 구조 안에서 등가로 선언**된다. 이 문장은 "자유의 근거를 이성에 두는" 논증의 핵심이며, ⑤ 축이 Q3에 15.80으로 치솟는 구간의 사상적 정점이다.

**No.259 (Q4) — 진리의 분절이라는 서사**
> "Truth indeed came once into the world with her divine Master, and was a perfect shape most glorious to look on: but when he ascended … then strait arose a wicked race of deceivers … took the virgin Truth, hewd her lovely form into a thousand peeces…"

요지: 진리를 인격으로 의인화하고, 그 분절을 적대자의 행위로 서술한다. ② 신학 축이 Q4에 8.26으로 남아 있는 이유가 이 서사다. 그러나 여기서 신학은 논증의 권위가 아니라 **파편을 다시 모아야 한다는 과제의 서사적 근거**로 쓰인다.

**No.300 (Q5) — 민족을 깨우는 호명**
> "Methinks I see in my mind a noble and puissant Nation rousing herself like a strong man after sleep, and shaking her invincible locks…"

요지: `I see in my mind` — 1인칭이 인식의 주어로, `Nation`이 스스로 일어나는 행위자로 선다. ⑤ 축이 Q5에 15.45로 유지되는 구간의 수사적 정점이다. 국가가 비로소 문장의 주어가 된다.

**No.303 (Q5) — 자유를 정부의 산물로 규정한다**
> "…there cannot be assign'd a truer then your own mild, and free, and human government; it is the liberty, Lords and Commons, which your own valorous and happy counsels have purchast us, liberty which is the nurse of all great wits…"

요지: `Lords and Commons`를 직접 부르며, 자유를 의회의 성취로 돌린다. 2인칭 소유격(`your own`)이 세 번 반복되고, 당위가 아닌 **감사의 문법**으로 의회를 묶는다. 같은 작품에서 NORM 범주가 전치사구로 후퇴하는 동안, STATE 범주는 이렇게 2인칭으로 전환된다.

**No.309 (Q5) — 요구의 최종 형태**
> "Give me the liberty to know, to utter, and to argue freely according to conscience, above all liberties."

요지: 명령형 `Give me`로 시작하는 유일한 문장. 세 개의 부정사(`to know, to utter, to argue`)가 자유의 내용을 인식·발화·논증으로 분해한다. ① 양심(`conscience`)과 ⑤ 자유가 마지막에 결합하며, 요구의 대상은 사람이 아니라 권리다. 이 문장을 이 보고서의 종착점으로 삼는 이유는, 앞의 모든 수치가 이 한 문장을 향해 수렴하기 때문이다.

## 7. 논문 활용 제언

### 7.1 어느 표를 어디에 쓸 것인가

- 3장(1643→1644 개정)에는 **5.절의 3층위 표**와 그림 7을 쓴다. 유지분과 신규분의 대비는 "증보가 무엇을 더했는가"라는 질문에 직접 답한다.
- 4장(사적 담론→공적 담론)에는 **4.1~4.4절의 행위자·당위 표**와 그림 4·5·6을 쓴다. 특히 S7(구문 위치)과 S9(당위×행위자)가 이 장의 경험적 핵심이다.
- 5장(아레오파기티카)에는 **3.5절의 궤적**과 그림 2·3을 쓴다. ⑤ 축의 Q3 급증과 Q4·Q5의 평탄한 유지는 이 작품의 논증이 하나의 축으로 조직되어 있음을 보여준다.
- 방법론 장에는 **2.4절의 수동 검증 결과**를 반드시 넣는다. 구문 위치 판정이 완전한 파싱이 아니라 닫힌 목록 기반 근사임을 밝히고 정확도를 제시하는 것이 심사에서 훨씬 안전하다.

### 7.2 예상 질문과 방어

**Q1. 5구간 분할이 자의적이지 않은가?** — 누적 토큰량 등분을 기본으로 하고, 문장 수 등분으로 재계산해 최고 구간 일치율 14/20을 보고한다. 궤적의 방향과 전환점은 두 방식에서 유지되며, 최고 구간의 순위는 단정하지 않는다.

**Q2. 어휘군 정의가 결론을 만든 것 아닌가?** — 축 정의를 부록 A에 정규식 전문으로 공개하고, 축 외부 지표(know-, learn-, read-, book)를 따로 보고해 ⑤ 축의 상승이 어휘 선택의 부작용이 아님을 보인다. 또한 1643년 판과 유지분의 값이 거의 동일하다는 사실(5절)은 어휘군이 두 판본을 다르게 취급하지 않는다는 증거다.

**Q3. 통계가 문장 독립성을 가정하지 않는가?** — χ² p값은 참고용으로만 쓰고, 판정은 문장 순서 무작위화와 문장 단위 부트스트랩으로 한다. 두 검정 모두 문장을 재표집 단위로 삼아 자기상관의 영향을 줄인다.

### 7.3 남은 과제

- 『아레오파기티카』의 ⑤ 축이 Q3 이후 평평하다는 결과는, 이 작품의 논증이 '전진'이 아니라 '정착'의 구조를 가진다는 해석을 낳는다. 이 해석은 별도 장에서 문장 단위 정독으로 검증할 필요가 있다.
- `shall`의 당위/미래 중의성, `let`·`suffer`의 중의성은 M1·M3 수치에 잡음으로 남아 있다. 무작위 표본 100건을 수작업으로 분류해 보정 계수를 제시하면 이 약점이 줄어든다.
- 서한의 지배축이 세 번 교체되는 현상은 68문장이라는 짧은 길이 때문에 구간당 700어에 불과하다. 서한은 표본이 작으므로 개별 수치보다 **방향**만 인용하는 것이 안전하다.

---

## 부록 A. 어휘군 정의

### A.1 5대 개념축 (정규식, 소문자 토큰 완전일치)

표 안에서 정규식의 대안 기호 `|`는 칸 구분과 충돌하므로 `¦`로 적었다. 예: `conscien.*`, `conscionabl.*`는 둘 중 하나를 뜻한다.

| 축 | 항목 | 정규식 |
|---|---|---|
| ① | conscience | `conscien.*`, `conscionabl.*` |
| ① | soul / mind / heart | `souls?`, `soules?`, `soule` / `minds?`, `mindes?` / `hearts?`, `harts?` |
| ① | inward / private | `inward.*` / `privat.*`, `domestick?` |
| ① | solitude | `solitar.*`, `alone`, `lonely`, `lonelines.*` |
| ① | love / charity / affection | `lov(e¦es¦ed¦ing)`, `lov'd` / `charit(y¦ie¦ies¦ably)` / `affection.*` |
| ② | God / Christ / Christian | `gods?`, `godhead`, `godly`, `godlie` / `christ`, `christs`, `jesus` / `christian.*` |
| ② | spirit / Scripture | `spirit.*` / `scriptures?`, `gospels?`, `gospell`, `evangel.*`, `testament.*` |
| ② | church / faith / sin | `church.*` / `faith`, `faithe`, `faithfull?`, `graces?`, `grace` / `sin¦sins¦sinne¦sinnes¦sinfull¦sinles¦sinner¦sinning` |
| ② | divine / theology / biblical | `divin.*`, `providen.*` / `theolog.*`, `divinity`, `divinitie` / `moses`, `paul`, `apostle.*`, `prophet.*`, `hebrew.*`, `jew.*`, `israel.*`, `adam`, `abraham`, `david`, `solomon`, `pharis.*`, `sadduc.*`, `levit.*`, `deuteronom.*`, `exod.*`, `genesis`, `heres.*` |
| ③ | reason / nature | `reason.*` / `natur(e¦es¦al¦all¦ally)` |
| ③ | equity / justice / honesty | `equit.*`, `equall?`, `equally`, `equallity` / `just`, `justly`, `justice`, `justices`, `unjust.*`, `righteous.*` / `honest.*`, `honestie` |
| ③ | fitness | `fit.*`, `fitnesse?`, `decent.*`, `decenc.*` |
| ④ | law / Parlament / canon | `law`, `laws`, `lawes`, `lawe` / `parl[ai]?aments?` / `canons?`, `canonicall` |
| ④ | statute / custom | `statute.*`, `ordinance.*`, `decree.*`, `edict.*` / `custom.*` |
| ④ | state / publick | `states?`, `govern.*`, `magistra.*`, `commonwealths?`, `republ.*` / `publick.*`, `publicke`, `publickly`, `publicknesse?` |
| ④ | people / assembly / England | `peoples?`, `nations?`, `cit(y¦ies¦ty)`, `citizen.*`, `subjects?` / `assembly`, `assemblies`, `synod.*`, `councell?`, `councill?`, `senate` / `england`, `english`, `brittish` |
| ⑤ | liberty / free / bondage | `libert(y¦ie¦ies)` / `free`, `free'd`, `freely`, `freedome?`, `freedomes?` / `bond.*`, `servitude`, `slave.*`, `slavery`, `thrald.*` |
| ⑤ | truth / error / licence | `truths?`, `trueths?` / `errou?rs?`, `erroures?`, `falshood`, `false` / `(un)?licen[cs].*`, `unlicen't`, `censur.*`, `censor.*` |
| ⑤ | printing / opinion | `print.*`, `presse`, `presses` / `opinion.*` |

### A.2 행위자 범주

| 범주 | 정규식 |
|---|---|
| DIV 신적 행위자 | `gods?`, `godhead` / `christ`, `christs`, `jesus` / `spirit` / `moses` / `apostle.*` / `prophet.*` / `scriptures?`, `gospel.*` / `saviour`, `redeemer` |
| STATE 국가·입법자 | `parl[ai]?aments?` / `states?` / `govern.*` / `magistra.*` / `kings?` / `princes?`, `princely` / `assembly`, `assemblies` / `synod.*` / `councell?`, `councill?` / `senate` / `commonwealths?` |
| PERSON 개인·남편·그리스도인 | `man`, `men`, `mans` / `husbands?` / `wife`, `wives` / `christian.*` / `persons?` / `people` / `souls?` / `reader.*` / `authors?` / `printers?`, `printer` |
| NORM 관습·교회법·검열자 | `custom.*` / `canons?`, `canonicall` / `church.*` / `(un)?licen[cs]er.*`, `(un)?licen[cs]ing`, `(un)?licen[cs]e` / `censur.*`, `censor.*` / `prelat.*` / `bishop.*` / `clergie`, `clergy`, `clergyman` |

주의: `common`(형용사)과 `lord`(하나님)는 동형 충돌이 심해 STATE 범주에서 제외했다. 이 때문에 STATE 계수는 의회·치안판사를 명시적으로 가리키는 어형만 포함한다.

### A.3 당위·연결어

| 계열 | 정규식 |
|---|---|
| M1 의무·당위 | `\bmust\b`, `\bought\b`, `\bshould\b`, `\bshall\b`, `\boughtst\b` |
| M2 금지 | `\bforbid.*`, `\bprohibit.*`, `\brestrain.*`, `\bhinder.*`, `\bdebarre.*`, `\bdeny\b`, `\bdeny'd\b` |
| M3 허용 | `\bpermit.*`, `\ballow.*`, `\bsuffer\b`, `\bsuffer'd\b`, `\blet\b`, `\bgrants?\b`, `\btolerat.*` |
| M4 강제 | `\bforc(e¦es¦ed¦ing)\b`, `\bcompel.*`, `\bconstrain.*`, `\boblig.*`, `\bbind\b`, `\bbound\s+(to¦by¦up)\b`, `\brequir.*`, `\bcommand.*`, `\binjoyn.*`, `\bimpose.*` |
| M5 불가능 | `\bcannot\b`, `\bcan not\b`, `\bcould not\b`, `\bmay not\b`, `\bmust not\b`, `\bought not\b`, `\bnor can\b`, `\bneither can\b` |
| 수동태 당위 | `(is¦are¦was¦were¦be¦been¦being¦am¦hath been¦shall be¦must be¦may be¦can be)` + 과거분사: forbidden, permitted, allow'd, compell'd, forc'd, restrain'd, bound, oblig'd, required, deny'd, prohibited, licenc'd, tied, commanded, injoin'd |
| C1 조건·양보 | `\bif\b`, `\bunless\b`, `\bthough\b`, `\balthough\b`, `\balbeit\b`, `\bwhereas\b` |
| C2 추론 | `\btherefore\b`, `\bhence\b`, `\bthus\b`, `\bso that\b`, `\bwherefore\b`, `\bconsequently\b` |
| C3 인과 | `\bbecause\b`, `\bsince\b`, `\bfor that\b`, `\bfor if\b`, `\bfor though\b`, `\bfor when\b`, `\bseeing\b`, `\binsomuch\b`, `\binasmuch\b` |
| C3b 절두 for | 쉼표·세미콜론·문장 첫머리의 `for` |
| C4 대조 | `\bbut\b`, `\byet\b`, `\bnevertheless\b`, `\bnotwithstanding\b`, `\bhowever\b` |

---

## 부록 B. 산출물 목록과 재현

- `analysis_tables/arg_agency_analysis.py` — 전체 분석 스크립트(표 S0~S18 생성, 난수 시드 고정)
- `analysis_tables/make_charts.py` — 그림 F1~F8 생성(200 dpi PNG)
- `tables/S0`~`S5` — 코퍼스 개요 · 구간 경계 · 축 총괄 · 구간별 축 밀도 · Q1→Q5 차이(부트스트랩) · 궤적 검정(무작위화·χ²)
- `tables/S6`~`S10` — 행위자 범주 밀도 · 구문 위치 · 당위 계열 · 당위×행위자 공기 · 논리 연결어
- `tables/S11`~`S13` — 1643↔1644 정렬 요약 · 3층위 비교 · Book I/II 비교
- `tables/S14`~`S18` — 작품 간 동질성 검정 · 축별 세부 어휘 · 분할 민감도 · 구간별 행위자·당위 · 전환점
- `charts/F1`~`F8` — 그림 1~8(본문 삽입본과 동일)

재현 절차:

```
cd documents/milton_methodology/analysis_tables
python3 arg_agency_analysis.py   # 표 전체 재생성(난수 시드 고정)
python3 make_charts.py           # 그림 전체 재생성
```

입력 TSV는 `work/milton-ddd-areopagitica/corpus/sentences/`의 네 파일이며, 토큰화 규칙과 정렬 임계값은 같은 저장소의 `config/settings.json`을 그대로 읽어 쓴다. 따라서 논문 파이프라인과 수치가 어긋날 경우 그 원인은 어휘군 정의(S2·S3 등 본 보고서 고유 지표)로 한정된다.

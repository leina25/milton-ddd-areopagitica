# DDD 1644 코퍼스 교차검증 보고 (2026-09-05)

검증 대상: `DDD1644_Book_I/II_*` 패키지(2026-07-27 제작) 및 프로젝트에 올라 있던 `DDD_1644_BookI.txt` / `DDD_1644_BookII.txt`.
독립 대조 자료: 1643 초판 EEBO-TCP A70591 코퍼스(어제 제작). 1644 EEBO-TCP(Wing M2109)는 Phase II 텍스트로 공개 저장소에 없고, Dartmouth·Wikisource·Internet Archive는 이 환경에서 직접 내려받기가 차단되어 전문 대조는 불가 → 아래는 **내부 정합성 + 1643 대조 + 인공물 검출** 기반.

## 1. 결론 요약
| 항목 | 판정 |
|---|---|
| Book I 패키지 (Full / OriginalSpelling / DOCX) | **양호**. 셋이 서로 일치, 인공물 없음 |
| Book II 패키지 | **양호하나 2건 보정 필요** (`al elective`, `l0th`) |
| 프로젝트의 기존 `DDD_1644_BookII.txt` | **사용 불가**. 웹 출처의 참고문헌(Bibliography) 잔재가 본문 끝에 섞여 있고, 정오표·오식 보정(freewill, fifth of Matthew, hal'd, hunder'd)이 반영되지 않은 구버전 |
| 프로젝트의 기존 `DDD_1644_BookI.txt` | 패키지와 단어 단위 100% 일치 (구두점 제거본) |

## 2. 파일 간 정합성 (단어 단위 diff)
- Book I: 프로젝트본 = Full transcription (13,443어, 차이 0). Full → OriginalSpelling 차이는 장 제목·장 요지(chapter arguments) 15개 블록 제거뿐.
- Book II: 프로젝트본 vs Full transcription 차이 7블록 — `free will→freewill`(2), `he` 삽입, `first→fifth`, `halhal'd→hal'd`, `hunderhunder'd→hunder'd`, 그리고 **프로젝트본 말미의 참고문헌 76어(Gouge… Skinner… 1038)**. 즉 프로젝트본은 보정 전 버전 + 비본문 잔재.
- DOCX: 두 권 모두 OriginalSpelling 본문 289/148 단락을 전부 verbatim 포함(앞부분은 서지·전처리 설명).
- 인코딩: UTF-8, BOM 없음, LF. 이중 공백·구두점 앞 공백·행말 하이픈 잔재·중복 단어(catchword) 0건. 비ASCII는 æ/Æ와 장 요지의 그리스어뿐(본문 코퍼스엔 미포함).

## 3. 1643 초판과의 대조
- 1643 문장 364개 중 348개(95.6%)가 1644 코퍼스에서 유사도 0.6 이상으로 발견, 308개는 0.9 이상. 미발견 16개는 모두 1644에서 밀턴이 고쳐 쓴 대목(예: "unmatchable and unmingling natures…", "But that consequence is deceavable…", dispensation 논증부)이며 코퍼스 누락이 아님 → **1644 본문 탈락 없음**.
- 공통 문장 317쌍의 어휘 이형은 wee/we, be/bee, only/onely, self/selfe, sin/sinne 등 양방향 식자 철자 변이뿐. then→than 류 현대화 흔적 없음 → **원철자 유지 확인**.
- 정오표 반영 확인: `glassy Sea`, `ordination nor induction`, `could yet find reasons`, `freewill`, `he acquitts`, `hal'd`, `hunder'd` 모두 코퍼스에 반영됨. (정오표 원문 자체의 외부 검증은 불가했음.)

## 4. 발견된 문제와 조치
| # | 위치 | 문제 | 조치 |
|---|---|---|---|
| 1 | Book II ch. XX | `al elective & unconstrain'd` — 1643 초판은 `all elective and unconstrain'd`, 1644 코퍼스 전체에서 `al`은 이 1회뿐 | `all elective`로 보정 (errata_log_v2 U001) |
| 2 | Book II ch. XXI | `the l0th of his Ethicks` — 소문자 L+숫자 0 (OCR/키잉 오류) | `10th`로 보정 (R004) |
| 3 | Book II ch. IV | `so may absurdities` — 문맥상 `so many`가 자연스러우나 원본 확인 전 보류. 기존 로그에 "Chapter III"로 기재된 것은 오기 | 유지, 장 표기 IV로 정정 (U002) |
| 4 | 프로젝트 `DDD_1644_BookII.txt` | 참고문헌 잔재 + 미보정 | 보정본으로 교체 |

## 5. 논문 기술 시 권고
- 1644 코퍼스는 "web-derived provisional" 상태(메타데이터 자기 표기)이며 EEBO-TCP 대조는 미완. 방법론에 저본을 Wikisource 1644 facsimile 전사(proofread) + 정오표 적용으로 정확히 기술할 것.
- 어절 수 보고: Book I 12,845 / Book II 23,263 (패키지 토큰 정의 기준). 1643(22,128, TCP 기준 letters+apostrophe)과 비교 표를 만들 때는 동일 토큰 정의로 재산출할 것.
- 문장 단위 분석을 했다면 구버전 프로젝트 파일(마침표 제거, "St / Paul" 분리)로 계산한 문장 수는 폐기하고 재산출.

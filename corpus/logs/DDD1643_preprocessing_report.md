# DDD 1643 초판 코퍼스 전처리·검증 보고 (2026-09-05)

## 1. 기존 파일의 문제 (DDD_1643_1st.txt / DDD_1643_sentence_split_v2.xlsx)
- 내용이 1643 초판이 아니라 **1644 재판의 헌사(To the Parlament of England, with the Assembly)와 표제지**였음. 표제지에 "Now the second time revis'd and much augmented, In Two Books", "Imprinted in the yeare 1644"가 그대로 포함.
- 본문(논증부) 전무 → 코퍼스로 사용 불가.
- 문장 분할: 메타데이터 행 포함, "Matth. 13. 52" 등 성구 약어가 마침표 기준으로 조각남, 번호 없는 잔여 행 존재.

## 2. 새 저본
- **EEBO-TCP A70591** (Wing M2108; ESTC R12932). Huntington Library / Thomason(BL) 소장본 전사. CC0.
- 표제지: *The Doctrine and Discipline of Divorce: Restor'd to the Good of Both Sexes, From the bondage of Canon Law, and other mistakes, to Christian freedom, guided by the Rule of Charity … Seasonable to be now thought on in the Reformation intended.* London, Printed by T. P. and M. S. in Goldsmiths Alley, 1643. [2], 48, [2] p. 익명.

## 3. 전처리 규칙
| 항목 | 처리 |
|---|---|
| 행말 하이픈(EOLhyphen, 453건) | 결합 (opi-nion → opinion) |
| 매크론 생략부호(19건) | n 복원 (cōmon → common, reasō → reason) |
| 판독불가 글자(8건) | 문맥으로 복원: enough, bridle, fifth, in, produc'd, could, slubbering, adjur'd |
| 파손 활자 | shoulàst → shouldst; 파손 구두점(▪) → 쉼표 1건 |
| 1643 정오표(Errata leaf) | 2건 적용 — p.19 l.28 ("whom thus to shut up and immure together, the one with a mischosen mate, the other in a mistak'n calling…"), p.24 l.22 ("uncertain good." 뒤 장문 삽입, "This only text not to be match't again…") |
| 페이지 번호·러닝헤드·표제지·"The end." | 본문 코퍼스에서 제외 (표제지는 헤더에 별도 기록) |
| 철자 | 1643 원철자 유지, 현대화 없음. "&" 유지 (1644 파일과 동일 기준) |

## 4. 결과
- 단락 39, 문장 364, 어절 22,128 (본문).
- 문장 분할 규칙: `. ? !` 뒤 대문자에서 분할하되, 성구 약어(St., Matth., Deut., Cor., chap., v. 등)·장절 숫자·3어절 미만 조각은 앞 문장에 병합. 종결부호 없는 행 0, 약어로 끝나는 행 0.

## 5. 판본 정합성 검증 (1644-only 지표 부재 확인)
| 지표 | 1643 새 코퍼스 | 비고 |
|---|---|---|
| "Parlament", "Assembly", "Custome"(헌사) | 0회 | 헌사는 1644 신설 |
| "Fagius" | 0회 | Paulus Fagius 논의는 1644 추가 |
| "Anteros" 우화 | 0회 | 1644 Book I ch. VI 추가 |
| CHAP./BOOK 구분 | 없음 | 1643은 단일 연속 논고 |
| 첫 문장 | "Many men, whether it be their fate, or fond opinion…" | 1644 Book I ch. I 첫 문장과 일치 |
| Grotius / Beza / Diotima | 4 / 3 / 1회 | 양 판본 공통 |

## 6. 논문 기술 시 유의점
- 1643 코퍼스 저본을 "EEBO-TCP A70591 (Wing M2108)"로 명시하고, 정오표 적용 여부(적용)를 방법론에 한 줄 기재할 것.
- 기존 1644 파일(DDD_1644_BookI/II.txt)은 문장 끝 마침표가 제거되어 있고 "St\n Paul"처럼 약어가 쪼개져 있음. 토큰 빈도 분석에는 영향이 없으나 문장 단위 임베딩 분석을 했다면 1644 쪽 문장 수가 과다 계상되었을 수 있음 → 같은 규칙으로 1644도 재분할 권장.
- 1643 문장 수(364)와 1644 문장 수를 비교 표에 쓸 경우 반드시 동일 분할 규칙 적용 후 산출할 것.

# Use of generative AI in this project

This project uses generative AI openly. This statement follows the Yonsei University *Guidelines for Researchers on the Use of Generative AI* (ver. 1.0, August 2025) and the National Research Foundation of Korea *Research Ethics Guide on Generative AI for University Researchers* (2026), and the AI disclosure policy of *Digital Scholarship in the Humanities*.

## Tools
- Anthropic Claude: Claude Code, used to write and run the Python programs, and Claude used through the Aside agent for collation support (2026-07 to 2026-12).
- No AI model is called when the analysis runs. Every number in `output/` is produced by the deterministic Python scripts in this repository, and `reproduce.py` checks them against published checksums.

## What AI did
| Stage | AI assistance | Human control |
|---|---|---|
| Corpus assembly (1644) | Claude Code helped assemble and segment working transcriptions from public web sources | Edition policy (original spelling, printed errata, treatment of compositorial errors) set by the author |
| Collation with page images | Assisted in reading 17th-century type from the page images and in listing differences between witnesses | Every change is logged reading by reading (`corpus/logs/`); a sample of the lexical differences was re-checked against the images |
| Code | Claude Code drafted and revised the Python analysis programs; all reported numbers were obtained by running them | Statistical design (measures, thresholds, corrections, controls) chosen by the author; scripts are open for inspection |
| Checking | Compared script output with the dissertation tables cell by cell | Discrepancies resolved by the author |
| Korean parallel text | The first-draft Korean rendering of the 1,486 sentences was drafted with AI assistance on 2026-12-15, in blocks of 12–24 sentences, under a glossary fixed for the project | The author set the task and the terminology and approved the published files; completeness of every file was checked by program (row counts, English identical to the corpus, no empty field, workbook equal to the TSV files) |
| Page-number citation map | The alignment and checking scripts were drafted with AI assistance | No page is guessed: each is taken from a page-level witness of the same edition, and every page was checked by program against the page text (1,462 of 1,486 sentences found, no mismatch), against the 1644 image-collation log (184 of 184) and against an independent mapping made from OCR (*Areopagitica* 352 of 352); the author fixed the witnesses and the method |

## What AI did not do
- It did not formulate the research questions, the two-stage model of the discourse of liberty, or the interpretation of results.
- It did not generate or alter data values.
- It is not an author of this work. The author is responsible for the accuracy, integrity and originality of the corpus, code and results.
- The Korean parallel text is not a published literary translation: it is a reading aid, it plays no part in any reported number, and the English corpus remains the text analysed.

## Why this matters
Historical corpus work has been limited by the cost of producing and checking accurate transcriptions. Here AI made it feasible for a single researcher to collate an entire 88-page edition with its page images and to log every decision, and to turn a dissertation's statistics into a pipeline anyone can rerun. Because every AI-assisted step leaves a human-checkable record, the method can be extended to the rest of Milton's prose and to other early modern authors without lowering the standard of verification.

---

# 생성형 AI 활용 공개 (요약)

- 사용 도구: Anthropic Claude Code(파이썬 프로그램 작성), Claude(Aside 에이전트, 원본 대조 판독 보조), 2026년 7~12월.
- 활용 범위: Claude Code로 코퍼스 전처리와 계량 분석 파이썬 프로그램을 만들고, 그 프로그램을 실행해 모든 수치를 얻음. 1644 증보판 작업용 전사본 조립, 원본 이미지 판독 보조와 판본 차이 목록 작성, 결과 표와 논문 표 대조.
- v1.3.5 부속 자료: 1,486문장 한영대조의 한국어는 2026-12-15에 12~24문장 단위로 AI 보조로 초벌 번역했고(용어는 프로젝트 공통 표기로 고정, 완전성은 프로그램으로 검증), 원간본 쪽수 매핑표의 정렬·검증 스크립트도 AI 보조로 작성했습니다. 원문 대조·번역 검수·쪽수 확정은 저자가 직접 수행·승인했으며, 한영대조는 논문의 어떤 수치에도 쓰이지 않는 읽기 보조 자료입니다.
- 활용하지 않은 범위: 연구 질문, 2단계 모델, 결과 해석, 데이터 값 생성. 분석 실행 중에는 AI를 호출하지 않으며 모든 수치는 공개 스크립트로 재현된다.
- 모든 판독 변경은 `corpus/logs/`에 한 건씩 기록했고, 최종 책임은 연구자에게 있다.
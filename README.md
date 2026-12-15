# Milton's Divorce Tracts and *Areopagitica*: Original-Spelling Corpus and Reproducible Analysis Pipeline

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24857903.svg)](https://doi.org/10.5281/zenodo.24857903)

This repository contains the original-spelling corpora, analysis code, and complete numerical output behind the doctoral dissertation

> Kim Suyung (김수영; ORCID [0009-0006-0032-5640](https://orcid.org/0009-0006-0032-5640)). *An Intertextual Study of John Milton's* The Doctrine and Discipline of Divorce *and* Areopagitica*: The Reconfiguration of the Discourse of Liberty and Its Public Turn.* Ph.D. dissertation, Department of English Language and Literature, Yonsei University (submitted for February 2027).

It is, to our knowledge, the first openly available, edition-separated original-spelling corpus of *The Doctrine and Discipline of Divorce* (1643 first edition; 1644 revised edition, Books I–II and the dedicatory epistle "To the Parlament"), aligned with *Areopagitica* (1644) and with control texts, together with a one-command pipeline that regenerates every table in the dissertation.

## Website

Browse the texts, track Milton's revision from 1643 to 1644 sentence by sentence, search the concordance, compute frequencies and keyness, inspect every AI-assisted reading next to its page image with its approval status, check reproducibility, and view every result table and editorial log at **https://leina25.github.io/milton-ddd-areopagitica/** (no installation needed). The site is built from this repository by `python scripts/build_site.py`.

## Changes in v1.3.5

Three groups of companion materials are added. No number in `corpus/`, `output/` or `expected/` changes: `python reproduce.py` still reports 57 of 57 tables identical.

| Path | Content |
|---|---|
| `corpus/citations/` | Page-number citation map for all 1,486 sentences of the four corpora, and a table verifying 114 citations (15 close-reading anchors and 99 quotations already used in the dissertation) |
| `corpus/bilingual_ko/` | Sentence-by-sentence Korean parallel text of the same 1,486 sentences: four TSV files and one Excel workbook with five sheets |
| `docs/analysis/` | Korean report (15 pages) on the argument trajectory and the agent and deontic structure of the four corpora, the nineteen data tables S0–S18 behind it, and the script that regenerates them |

The citation map ties every sentence to the printed page of its edition: 1,331 sentences fall inside one page, 155 that straddle a page break are given as a bounded range (`66-67`), and none is left unmapped; the opening words of 1,462 sentences (98.4%) were found verbatim on the page the map gives, with no mismatch. The parallel text keeps the sentence numbering of `corpus/sentences/`, so a quotation can be followed from the English sentence to its Korean rendering and to its page. The analysis report and its tables rest on the same corpus and read `config/settings.json`, so the nineteen tables are regenerated from the published text by one command (standard library only, no number typed by hand). Column definitions, sources, checksums and reproduction commands are in `corpus/citations/README.md`, `corpus/bilingual_ko/README.md` and `docs/analysis/README.md`.

## Changes in v1.3.4

The verdict column of `TOPIC_2_verdicts.csv` now follows the rule stated in the dissertation (table 5.6): verdicts are assigned from the *Areopagitica* vs. the three 1644 toleration pamphlets comparison (LL and 500-word block-bootstrap interval), with the same strings as table 5.6 (`아레오 고유`, `아레오에서만 낮음`, `두 저작 모두 관용론보다 낮음`, `관용론 공통`, `판정 보류`). `conscience` and `judgement` read `두 저작 모두 관용론보다 낮음`; the public-space lexis reads `판정 보류` (LL 4.86, interval −0.75~+0.05). No frequency, LL or interval changes. One appendix table is added: `S1-3d` gives the token share and concept densities of new (cos<0.35) and preserved (cos≥0.55) sentences of the 1644 body (new: 44.9% of sentences, 37.2% of tokens; law 12.27 vs. 7.90 per 1,000 words, sin 4.02 vs. 1.18, reason 1.93 vs. 2.59, charity 0.82 vs. 1.41). The reference file now lists 57 result tables (59 CSV files including the two witness tables).

## Changes in v1.3.3

Four appendix tables added. No number in the existing tables changed, and the corpus is untouched.

| Table | Content | Cited in the dissertation |
|---|---|---|
| `S1-2b` | Word-form keyness, DDD43 vs BODY, function words and one-letter forms kept (`keyword_mode: "form_all"` in `config/settings.json`) | 3.3.2, 6.2 (`wee` 33.9 … `himselfe` 15.3) |
| `S2-3b` | Word-form keyness, EP vs BODY, same mode | 3.3.5 and the note to table 3.6 (`yee` 34.0 … `my` 17.2) |
| `S1-2c` | Top 15 collocates of *law* and *reason* by edition and in AREO, ties at the fifteenth frequency included; AREO rows from two co-occurrences up | 3.3.3, 3.3.7 and the note to table 3.4 (`judiciall` 7, `giver` 6, `morall` 3); 2.3, 4.2.2 (`kills` 4, MI 6.23; `image` 2; `freedom` 2) |
| `S2-5b` | Concept co-occurrence network (±10) for the *liberty* and *free* hubs in DDD43, BODY and AREO | the note to table 4.7 (*liberty–free* 4) |

The reference file now lists 56 result tables (58 CSV files including the two witness tables). The note in `S0_corpus` now reads “35 keying places checked (31 corrected, 4 printed forms kept)”, matching section 1.4, and this page no longer reports 34 compositorial errors (30 were corrected; the log holds 34 rows).

## Changes in v1.3.2

Label only: TH_5.1 group label "빈도 변화 미검출 (원리 어휘)" (the word 지속 is reserved for the relation type in the dissertation). No numbers changed.

## Changes in v1.3.1

Table labels only (no numbers changed): in TH_3.2 the trend column now reads "변화 미검출" (not significant), "보정 전만 유의" (significant before Bonferroni correction only) or "증가/감소(보정 후 유의)"; in TH_4.2 "유지" became "변화 미검출"; in TH_5.1 the group label reads "지속: 빈도 변화 미검출 (원리 어휘)" and free is marked "(상승 경향†)", matching the dissertation.

## Changes in v1.3.0

Hyphenated or spaced spellings of *commonwealth* (Common-wealth, Common wealth, Common-weal) are now counted as one word (`token_normalize` in `config/settings.json`). Previously they were split and missed by the *commonwealth* and public-space lemma families. Token totals change slightly (1643: 22,018; 1644 body: 36,189; epistle: 3,493; Areopagitica unchanged) and per-1,000 values shift in the second decimal place; one significance mark changes (public-space vocabulary, Bucer epistle vs 1644 body: *** -> ****). All tables were regenerated and the reference checksums updated. The raw transcriptions are unchanged.

## Quick start

```
python reproduce.py
```

- Python 3.8 or later, standard library only (optional: `openpyxl` for `output/results.xlsx`).
- The script runs the five analysis steps and compares all 57 result tables with `expected/tables.sha256`.
- `PASS` means you obtained exactly the numbers reported in the dissertation. Verified on Windows 11 / Python 3.13.12 (2026-12-05) and in-browser Python 3.12 (Pyodide).
- `python reproduce.py --witness` additionally compares the 1644 text with the Dartmouth and Wikisource witnesses (downloads the Dartmouth pages; internet required).
- `python3 docs/analysis/tables/arg_agency_analysis.py` regenerates the nineteen analysis tables in `docs/analysis/tables/` from the published corpus (standard library only); the committed tables were re-generated this way on 2026-12-16 and came out identical.

## What is in the corpus

| Text | File (analysis input) | Tokens | Base text |
|---|---|---|---|
| *The Doctrine and Discipline of Divorce*, 1643 (1st ed.) | `corpus/input/DDD1643.txt` | 22,018 | EEBO-TCP A70591 (Wing M2108), 2 printed errata applied |
| DDD 1644 (2nd ed.), Book I | `corpus/input/DDD1644_BookI.txt` | 12,883 | Transcription collated word by word against the 1644 page images (UC copy, HathiTrust uc1.31175035188625) |
| DDD 1644 (2nd ed.), Book II | `corpus/input/DDD1644_BookII.txt` | 23,306 | same |
| DDD 1644, epistle "To the Parlament" | `corpus/input/DDD1644_epistle.txt` | 3,493 | same |
| *Areopagitica*, 1644 | `corpus/input/AREO1644.txt` | 18,015 | EEBO-TCP A50883 (Wing M2092); 15 gaps restored from the UC copy (HathiTrust 100158354); 35 keying errors checked against EEBO images |
| Control: epistles to Parliament in *The Judgement of Martin Bucer* (1644) and *Tetrachordon* (1645) | `corpus/control/` | | EEBO-TCP A69646, A89158 |
| Topic control: Williams, *The Bloudy Tenent*; Robinson, *Liberty of Conscience*; Walwyn, *The Compassionate Samaritane* (all 1644) | `corpus/topic_control/` | | EEBO-TCP A66445, A91883, A97096 |

Spelling is not modernised. Every editorial decision is logged in `corpus/logs/` (161 readings corrected against the page images, 30 compositorial errors corrected, TCP keying corrections, gap verification). File checksums are in `corpus/MANIFEST.tsv`. Full provenance and rights: [DATA_SOURCES.md](DATA_SOURCES.md).

## Methods implemented

- Normalised frequency (per 1,000 words), log-likelihood (Dunning 1993) with Bonferroni correction, Log Ratio effect size
- Keyness (epistle vs. body; *Areopagitica* vs. 1644 text)
- Collocation (±5 words, published stop-word list) and concept co-occurrence networks (±10 words, 21 concepts)
- Sentence alignment between editions by TF-IDF cosine similarity (correspondence ≥ 0.55, new < 0.35, verbatim ≥ 0.95)
- Block-bootstrap 95% confidence intervals (500-word blocks, 2,000 resamples, fixed seed)
- Context permutation tests for word usage, positional distribution across ten text segments
- Genre and period controls (three parliamentary epistles; three 1644 toleration pamphlets)

All parameters live in `config/` (`settings.json`, `families.tsv` with 54 lemma-family definitions, `stopwords.txt`). Change them there and re-run.

## Repository layout

| Path | Content |
|---|---|
| `reproduce.py` | one-command reproduction and check |
| `docs/` | website (GitHub Pages); `docs/data/` is generated by `scripts/build_site.py` |
| `verification/approvals.json` | researcher approval of each AI-assisted reading (exported from the website review mode) |
| `scripts/` | `milton_pipeline.py` (main), `control_and_ci.py`, `topic_control.py`, `usage_context.py`, `collocates_compare.py`, `verify_witnesses.py`, `usage_macberth_optional.py` (optional MacBERTh embedding variant, not used for reported results) |
| `corpus/raw/` | raw transcriptions |
| `corpus/input/` | analysis inputs (regenerated by the pipeline) |
| `corpus/sentences/` | sentence segmentation |
| `corpus/citations/` | page-number citation map for all 1,486 sentences, and the verification of 114 anchor and dissertation citations |
| `corpus/bilingual_ko/` | Korean parallel text of the 1,486 sentences (four TSV files and one Excel workbook) |
| `corpus/logs/` | correction, collation and verification logs |
| `corpus/witness/` | Wikisource 1644 text, used only to verify the corpus |
| `output/tables/` | 58 CSV tables; `TH_*.csv` reproduce dissertation tables cell by cell |
| `output/figures/` | figures (SVG) |
| `docs/analysis/` | Korean report on argument trajectory and agent structure with tables S0–S18 and the script that regenerates them |
| `expected/tables.sha256` | reference checksums of the reported results |

`docs/` is the website and its static additions: `docs/analysis/` holds a PDF report, its Markdown source and nineteen CSV tables, all downloadable without the site build.

Tables and comments in the scripts are written in Korean, the language of the dissertation; column names are self-explanatory and an English guide to every output file is in [docs/OUTPUTS.md](docs/OUTPUTS.md).

## Use of generative AI

Generative AI was used openly in this project, and how it was used is documented in [AI_USE.md](AI_USE.md). In short: the Python programs were written with Claude Code, and AI assisted and with reading 17th-century page images during collation; every number is produced by the deterministic scripts here (no AI model is called at run time), and every research question, editorial policy, and interpretation is the author's.

## How to cite

Please cite both the dataset and the dissertation. Citation metadata is in [CITATION.cff](CITATION.cff) (GitHub shows a "Cite this repository" button).

> Kim, Suyung. (2026). *Milton's Divorce Tracts and Areopagitica: Original-Spelling Corpus and Reproducible Analysis Pipeline* (Version 1.3.4) [Data set and software]. Zenodo. https://doi.org/10.5281/zenodo.24883832

All versions: https://doi.org/10.5281/zenodo.24857903 (concept DOI). Version 1.3.4 is this version (https://doi.org/10.5281/zenodo.24883832): it aligns the verdict column of `TOPIC_2` with table 5.6 and adds `S1-3d`, and changes no number in the earlier tables. The version cited in the dissertation is Version 1.3.4; Versions 1.3.1–1.3.3 changed no number reported there (label fixes, four appendix tables, and the verification record).

## License

- Code (`reproduce.py`, `scripts/`): MIT License, see [LICENSE](LICENSE).
- Corpus, logs, configuration, and results: CC BY-SA 4.0, see [LICENSE-DATA.md](LICENSE-DATA.md). The EEBO-TCP base texts are in the public domain (CC0); the share-alike condition follows from the Wikisource material used to verify the 1644 text.

---

## 한국어 안내

존 밀턴 『이혼의 교리와 규율』(1643 초판, 1644 증보판 1·2권과 의회 헌정 서한)과 『아레오파기티카』(1644)의 원철자 코퍼스, 분석 코드, 논문 수치 전체를 공개합니다. 연세대학교 영어영문학과 박사학위논문(김수영)의 전자 부록입니다.

- `python reproduce.py` 한 번으로 논문의 모든 표가 다시 만들어지고, 공개된 기준값과 같으면 PASS가 나옵니다.
- 1644 증보판은 원본 이미지와 한 단어씩 대조해 바로잡았고, 모든 교정은 `corpus/logs/`에 기록되어 있습니다.
- 생성형 AI 활용 내역은 [AI_USE.md](AI_USE.md)에 밝혔습니다.
- v1.3.5에 세 가지 부속 자료를 더했습니다. `corpus/citations/`는 1,486문장 전체의 원간본 쪽수 매핑표와 인용 114곳 검증표, `corpus/bilingual_ko/`는 같은 1,486문장의 한영대조(TSV 4개·엑셀 1개), `docs/analysis/`는 논증 궤적·행위자 분석 한국어 보고서와 표 S0~S18입니다. 기존 표 수치는 바뀐 것이 없습니다.
- 코드는 MIT, 코퍼스와 결과는 CC BY-SA 4.0입니다. 사용하실 때는 Zenodo DOI와 학위논문을 함께 인용해 주세요.
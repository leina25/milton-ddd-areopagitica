# Analysis report and data tables

This folder holds the Korean-language analysis report on the argument structure of the four corpora and the nineteen data tables behind it. The report and the tables are part of the v1.3.5 companion materials; nothing in this folder changes a number in `output/` or in `expected/tables.sha256`.

## Files

| File | Content |
|---|---|
| `argument_agency_analysis_ko.pdf` | Report (15 pages, Korean): argument trajectory, agent categories, syntax position and deontic expressions across DDD 1643, the 1644 epistle, the 1644 body and *Areopagitica* |
| `argument_agency_analysis_ko.md` | Same text in Markdown, the source of the PDF |
| `tables/S0`–`S18` (19 CSV files) | Every number quoted in the report, one table per indicator family |
| `tables/arg_agency_analysis.py` | The script that writes all nineteen tables (standard library only, fixed seed); run it from the repository root and it writes the CSVs into this folder |

The report analyses 1,482 sentences / 79,713 words: the 1,486 rows of the parallel text minus two title rows (DDD1643 No. 1, AREO1644 No. 1) and two closing markers (`The end.`). Sentence numbers (`No.`) are those of `corpus/sentences/` and of the parallel text in `corpus/bilingual_ko/`, so any quotation in the report can be located in both.

## Table map (S0–S18)

| Table | Content |
|---|---|
| `S0_corpus_overview` | Sentences, tokens and mean sentence length per corpus |
| `S1_quintile_boundaries` | The five segments (Q1–Q5) of each work, cut by cumulative token volume at sentence boundaries |
| `S2_axis_overall` | The five concept axes: raw count, per 1,000 words, share of the five-axis total |
| `S3_axis_by_quintile` | Axis × segment densities |
| `S4_q1_to_q5_delta` | Q1 → Q5 difference with a 1,000-resample sentence bootstrap interval |
| `S5_arc_tests` | Order-randomisation test of the observed trajectory, with χ² and Cramér's V |
| `S6_agent_rates` | Four agent categories (divine / state / person / custom, canon, censor) plus 1st–3rd person pronouns |
| `S7_agent_position` | Syntactic position of the first mention in the sentence (subject / object-complement / prepositional phrase / undecided) |
| `S8_deontic` | Five deontic families (obligation, prohibition, permission, compulsion, impossibility) |
| `S9_deontic_x_agent` | Co-occurrence of deontic sentences with each agent category |
| `S10_connectives` | Logical connectives (condition, inference, cause, contrast) |
| `S11_alignment_summary` | 1643 → 1644 alignment recomputed with the pipeline settings (355 preserved, 316 new, 31 in between; 21,257 vs 13,476 tokens) |
| `S12_layers` | Layer comparison: 1643 / preserved / new / *Areopagitica* |
| `S13_book1_vs_book2` | Book I vs Book II of the 1644 edition |
| `S14_homogeneity` | Between-work homogeneity tests (descriptive; sentence observations are not independent) |
| `S15_axis_lexeme_detail` | Every lexeme of every axis with its per-1,000 rate |
| `S16_split_sensitivity` | Whether the peak segment survives when segments are cut by sentence count instead of token volume |
| `S17_quintile_agency` | Agent and deontic rates by segment (source data of figures F5–F6) |
| `S18_turning_points` | Largest step between adjacent segments, and the dominant axis of each segment |

Each CSV starts with a `#` comment line stating the rule behind the table, and column headers are Korean, as in the rest of the dissertation outputs. Abbreviations: A1 내면·고독·사랑·양심 (inwardness, solitude, love, conscience); A2 성경·신학·율법주해 (Scripture, theology, exegesis); A3 자연법·이성·형평 (natural law, reason, equity); A4 법·의회·공공성·관습 (law, Parliament, public sphere, custom); A5 자유·속박·진리·검열 (liberty, bondage, truth, censorship); DIV/STATE/PERSON/NORM = divine, state and legislator, person, custom·canon·censor; M1–M5 = obligation, prohibition, permission, compulsion, impossibility.

## Reproducing the tables

From the repository root, with Python 3.8 or later and the standard library only:

```
python3 docs/analysis/tables/arg_agency_analysis.py
```

The script reads `corpus/sentences/{DDD1643,DDD1644_epistle,DDD1644_body,AREO1644}_sentences.tsv` and takes the tokenisation rule and alignment thresholds from `config/settings.json`, so it analyses exactly the corpus published here. It writes the nineteen `S*.csv` files, `run_log.txt` and an (otherwise empty) `charts/` folder into its own folder; the committed CSVs are the output of this command and were re-generated from the committed corpus on 2026-12-16: all nineteen tables were identical.

Appendix B of the report gives the same command in the author's working-directory layout (`documents/milton_methodology/analysis_tables`); inside this repository the paths above apply. The figures in the PDF are drawn by `make_charts.py` from the same tables, which needs matplotlib and is not part of this folder.

## Checksums (SHA-256, as stored in this repository)

```
c5f7c257a0def2c4451b4317470029f9367b22e53900777d43340012ab98a947  tables/S0_corpus_overview.csv
b5afa9ccdd5b83e10bd7d85cffe99046288a39ca2737ef06188cf84af79d979c  tables/S1_quintile_boundaries.csv
89181ca2b53a3e0e8fc5dc0978ba7e65cbb69109fd394c4b261eda95a93523a7  tables/S2_axis_overall.csv
5a7e195c7cd149390cb73114072ba1563d97a483a63a9cba3235580aa3596c74  tables/S3_axis_by_quintile.csv
5cff39de000b6c0c4938ec24b36ac6309431410afbfabf5ff1e3676d223f396e  tables/S4_q1_to_q5_delta.csv
cef142a23eb3807621a616e752382c39c3f8d576a959e35df3c46ad26d43269a  tables/S5_arc_tests.csv
710c33d2feb03162ac355abe4e94cf54c33c6241a3acd8802a9079c55f867e33  tables/S6_agent_rates.csv
404a4d8c6a4a694a40567d6993898405dcb1cc673274b7897e419e21a2353b72  tables/S7_agent_position.csv
d2e9d6c400c194efed3999837216c0ac104e9eaceb48a7b0b211f614cf9a5609  tables/S8_deontic.csv
408b86ea72cc9bc368ea73b2707b26e4294e69af3c05334dffb05a83b1de5839  tables/S9_deontic_x_agent.csv
f5d94c93d5c9e77397ca7d6ae08952fd9cbdde98c775bc622bd37ffd7c97ed6d  tables/S10_connectives.csv
c9b11ee5b97cf7ec04924e512997667bf30d6b996acd4057552cf43dc65f7912  tables/S11_alignment_summary.csv
bb9b18c57b57cfda099bcdfeb93b94a208f735edf0b0dd0afb2ac430b9c4c4b9  tables/S12_layers.csv
6207328ea92a5cd6c148d8b6a0092d9b9b80b189e32f57762cdef37913f4f247  tables/S13_book1_vs_book2.csv
04424f058e3d2f4dc9880923e7bf426a85fb9a49345e318b97ff10febca64ebe  tables/S14_homogeneity.csv
8870247b8b6fede793b2b43bfd72972fec006d3118112359d5792ba0a0af86ea  tables/S15_axis_lexeme_detail.csv
b0ad704123cfc532cee4faf1d1903f5fa329ceeb3ace8f9e44305b8e481e99b0  tables/S16_split_sensitivity.csv
5f738dbbfd9b4717aa23166bf32f8fcb9df83a39aaacd01bbe4accf4047d6e23  tables/S17_quintile_agency.csv
4cdf7edccfb01f8635be113316a02e68c6bf5889598a15cd1d4072d5ff6955d2  tables/S18_turning_points.csv
a3b61c238f5a21b5b490e0db428ee3e43a2ab346ad5d496e196e967b56b09851  tables/arg_agency_analysis.py
f82eea72f8d89fc9c43a54fb659b8ca00b3b705e30c67289fe2834000cba2293  argument_agency_analysis_ko.md
d2835e57399e0f6cdab9bcd7d6ba9840d0cc936d74ec22c41e2794debaea8a56  argument_agency_analysis_ko.pdf
```

## License and AI use

The tables and the report are covered by CC BY-SA 4.0 (`LICENSE-DATA.md`), the script by the MIT license (`LICENSE`), as the rest of the repository. As stated in [AI_USE.md](../../AI_USE.md), the script was written with AI assistance; every research question, category definition and interpretation is the author's, and every figure in the report comes from the deterministic script above.

## 한국어 안내

이 폴더에는 4개 코퍼스(1643년판, 1644년판 헌정서한·본문, 『아레오파기티카』)의 논증 궤적과 행위자·당위 구문을 분석한 한국어 보고서(PDF 15쪽)와, 그 보고서에 인용된 수치 전체를 담은 표 S0~S18(CSV 19개), 표를 다시 만드는 스크립트가 있습니다. 분석 대상은 1,482문장 79,713어이며, 문장 번호는 `corpus/sentences/`와 한영대조 자료(`corpus/bilingual_ko/`)의 번호와 같습니다.

저장소 루트에서 `python3 docs/analysis/tables/arg_agency_analysis.py`를 실행하면 표 19개가 다시 만들어집니다(파이썬 3.8 이상, 표준 라이브러리만 사용). 2026-12-16에 공개된 코퍼스로 다시 돌려 19개 표가 모두 같은 것을 확인했습니다. 보고서 부록 B의 명령은 집필 당시 폴더 기준이므로 이 저장소에서는 위 명령을 쓰시면 됩니다.

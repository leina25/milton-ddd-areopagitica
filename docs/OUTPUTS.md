# Guide to output files

Abbreviations: DDD43 = 1643 first edition; BODY = 1644 Books I–II; EP = 1644 epistle "To the Parlament"; ED = whole 1644 edition (EP + BODY); AREO = *Areopagitica*; TOL = three 1644 toleration pamphlets. Frequencies are per 1,000 words unless "원빈도" (raw count). LL stars: * 3.84, ** 6.63, *** 10.83, **** 15.13.

## Dissertation tables (`TH_*`, reproduced cell by cell)
| File | Dissertation table |
|---|---|
| TH_1.1 | 1.1 Characteristic vocabulary of EP compared with the other corpora |
| TH_3.2 | 3.2 Key concepts, DDD43 vs BODY (17 tests, Bonferroni LL ≥ 8.84) |
| TH_3.3 | 3.3 Chains of legal terms by edition |
| TH_3.4 | 3.4 Top collocates of key concepts by edition (±5, stop words removed) |
| TH_3.5 | 3.5 Sentence alignment DDD43 → BODY (TF-IDF cosine) |
| TH_3.6 | 3.6 Keyness, EP vs BODY |
| TH_3.7 | 3.7 Shared vocabulary of EP and AREO against BODY |
| TH_4.1 | 4.1 Vocabulary of private and public space |
| TH_4.2 | 4.2 Concept reconfiguration, ED vs AREO |
| TH_4.3 | 4.3 Distribution across ten segments of AREO |
| TH_4.4 | 4.4 Concept co-occurrence of truth and reason (±10) |
| TH_5.1, TH_5.1n | 5.1 Three movements of key concepts; note: semantic fields |
| TH_5.3, TH_5.3n | 5.3 Spatial indicators; note: EP vs AREO LL |
| TH_5.4 | 5.4 Mean position of concepts in the text |
| CTRL_1–3 | 3.8 Three epistles to Parliament compared |
| COLL_1, COLL_2 | 4.5, 4.6 Collocates of truth and judgement |
| TOPIC_1–3 | 5.6 AREO and ED compared with TOL |
| CI_1–4 | Block-bootstrap 95% intervals cited in sections 1.1, 3.3.2, 4.2, 5.1 |
| USAGE_1 | Context permutation test for usage (section 4.3, table 5.5) |

## Analysis tables
| File | Content |
|---|---|
| S0_corpus | Corpus composition and size |
| S1-1 | Key concepts DDD43 vs BODY (12 concepts, LL ≥ 8.21) |
| S1-2 | Collocates (±5) |
| S1-2b | Word-form keyness DDD43 vs BODY with function words and one-letter forms kept (`keyword_mode: form_all`) |
| S1-2c | Top 15 collocates of *law* and *reason* by edition and in AREO, ties at the fifteenth frequency included; AREO rows from two co-occurrences up |
| S1-3, S1-3b, S1-3c, S1-3d | Sentence alignment summary, examples, per-sentence best scores; token share and concept densities of new (cos<0.35) vs preserved (cos≥0.55) sentences |
| S1-4, S1-5 | Legal and theological terms; words of added argument |
| S2-1 … S2-8 | Three-corpus comparisons: concepts, legal chains, keywords, shared concepts, co-occurrence network, discourse space, reconfiguration, collocates of liberty |
| S2-3b | Word-form keyness EP vs BODY with function words and one-letter forms kept |
| S2-5b | Concept co-occurrence network (±10) for the *liberty* and *free* hubs, DDD43 / BODY / AREO |
| S2x-1, S2x-2 | Segment distribution and mean position in AREO |
| T-1 … T-4 | Profile and keyness of EP |
| COLL_3 | Collocates of conscience, AREO vs TOL |
| W_1, W_2 | Word-level comparison with the Dartmouth and Wikisource witnesses (`--witness` only) |

## Companion materials (v1.3.5, outside the checksum check)

| Path | Content |
|---|---|
| `corpus/citations/citation_map.tsv` | Printed page of every one of the 1,486 sentences; columns `Corpus`, `No.`, `Book`, `Chapter`, `Para`, `OrigPage`, `Signature`, `PageConfidence` (`exact` / `bounded_range`), `SourceBasis`, `English` |
| `corpus/citations/anchor_citations_verified.tsv` | 15 close-reading anchors and 99 dissertation quotations with the page, the recommended citation form and the evidence; Korean columns |
| `corpus/bilingual_ko/*.tsv` | Korean parallel text, one file per corpus, same `No.` as `corpus/sentences/`; `Milton_1643_1644_한영대조_전체문장.xlsx` holds all 1,486 sentences in five sheets |
| `docs/analysis/argument_agency_analysis_ko.pdf` | Korean report on the argument trajectory and the agent and deontic structure of the four corpora (15 pages) |
| `docs/analysis/tables/S0`–`S18` | The nineteen tables behind the report (Korean column names; the guide is `docs/analysis/README.md`) |
| `docs/analysis/tables/arg_agency_analysis.py` | Script that regenerates those nineteen tables from `corpus/sentences/` and `config/settings.json` |

Unlike the `output/` tables above, these are not compared against `expected/tables.sha256`; `reproduce.py` neither writes nor checks them.
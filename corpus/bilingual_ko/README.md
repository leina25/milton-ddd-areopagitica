# Korean parallel text (1,486 sentences)

Sentence-by-sentence Korean rendering of the four corpora, kept in the sentence numbering of `corpus/sentences/`. It was prepared so that a sentence read in the original spelling can be followed in Korean, cited by the same `No.`, and checked against the printed page in `corpus/citations/`.

## Files

| File | Sentences | Columns |
|---|---|---|
| `DDD1643_ko.tsv` | 364 | `No.`, `Para`, `English`, `Korean` |
| `DDD1644_epistle_ko.tsv` | 68 | `No.`, `Para`, `English`, `Korean` |
| `DDD1644_body_ko.tsv` | 702 | `No.`, `Book`, `Chapter`, `Para`, `English`, `Korean` |
| `AREO1644_ko.tsv` | 352 | `No.`, `Para`, `English`, `Korean` |
| `Milton_1643_1644_한영대조_전체문장.xlsx` | 1,486 | five sheets: `요약` (summary), `DDD1643`, `DDD1644_epistle`, `DDD1644_body`, `AREO1644`, with the same columns as the TSV files |

UTF-8 without BOM, LF line endings, tab separated, one record per sentence; no field is empty. The `English` column reproduces `corpus/sentences/` word for word, and `No.`/`Para` (with `Book`/`Chapter` for the 1644 body) are those of the corpus, so nothing here needs to be re-aligned. The workbook and the four TSV files were compared cell by cell (1,486 rows × every column): no difference.

## How the Korean was made

The rendering was drafted with AI assistance at the author's direction on 2026-12-15, in blocks of 12–24 sentences, and each sentence was kept as one sentence or one connected period: no summary, no omission, no merging of two corpus sentences. The English side was copied from the corpus by program rather than retyped. Terminology was fixed across the four texts:

| English | Korean |
|---|---|
| *The Doctrine and Discipline of Divorce* | 『이혼의 교리와 규율』 |
| *Areopagitica* | 『아레오파기티카』 |
| canon law | 교회법 |
| charity | 사랑 |
| ordinance | 규범(제정) |
| conversation | 교제 |
| frigidity | 냉담 |
| fornication | 음행 |
| bill of divorce | 이혼 증서 |
| help meet for him | 그를 위한 합당한 도움 |

Checks run on the published files: row counts (364 / 68 / 702 / 352 = 1,486), `No.` sequence unbroken and identical to the corpus, `English` identical to the corpus sentence for sentence, no empty `Korean`, no duplicate Korean sentence, no tab or line break inside a field, and the workbook equal to the TSV files.

## What this is and is not

It is a reading aid and a translation memory for the Korean quotations of the dissertation: a sentence can be located by `No.`, read beside the original, and cited by the page that `corpus/citations/citation_map.tsv` gives. It is not a published literary translation, it is not offered as a model of how Milton should be rendered into Korean, and it plays no part in any number reported in `output/` — the quantitative results use the English corpus only. Readers quoting Milton in Korean should quote their own translation, or this one with the sentence number.

Its production is disclosed in [AI_USE.md](../../AI_USE.md) like the rest of the project's AI-assisted work.

## License and checksums

CC BY-SA 4.0, as the rest of the corpus (`LICENSE-DATA.md`). SHA-256 as stored here:

```
c38ed29ebf760253a8a2cc19da3383deee877f196a2d1adbcb54cb8b0b7b1fc0  AREO1644_ko.tsv
5dd09ca650f0333d3789e6555045368cc6d9a3778dc06e1e9af65fd7f13ca57f  DDD1643_ko.tsv
064c7e7f0564142f14ca653f4eab2e017cae2efb475cd916376c8206979c1bd0  DDD1644_body_ko.tsv
0aefc755bb7f011076122b7f16a44a0b97193c3b59ba6223d1e4fd1106ddc95c  DDD1644_epistle_ko.tsv
```

The workbook is binary and its checksum changes with the office program that re-saves it; verify it against the TSV files instead, as described above.

## 한국어 안내

네 작품(1643년판 364문장, 1644년판 헌정서한 68문장·본문 702문장, 『아레오파기티카』 352문장) 모두 **1,486문장**을 한 문장씩 영어 원문과 한국어로 나란히 놓은 자료입니다. 문장 번호(`No.`)는 `corpus/sentences/`와 같으므로, 원문 한 문장에서 한국어로, 다시 `corpus/citations/citation_map.tsv`의 원간본 쪽수로 그대로 따라갈 수 있습니다. 엑셀 파일은 같은 내용을 시트 5개(요약 + 작품별 4개)로 묶은 것이고, TSV 4개와 셀 단위로 대조해 차이가 없음을 확인했습니다.

한국어는 2026-12-15에 12~24문장 단위로 옮겼으며 요약·생략 없이 문장마다 대응하는 한 문장으로 처리했습니다(핵심 용어는 위 표대로 고정). **논문에 인용하실 때는 각자 번역을 쓰시거나, 이 번역을 쓴다면 문장 번호를 함께 적어 주세요.** 이 번역은 논문의 어떤 수치에도 쓰이지 않았고(계량 분석은 영어 코퍼스만 사용), 문학적 번역본으로 공개하는 것이 아닙니다.

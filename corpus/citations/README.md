# Page-number citation map

The corpus files keep no page marks (page numbers and running heads were stripped when the analysis inputs were prepared), so a quotation from the corpus could not be cited by the page of the printed book. This folder restores that link: every one of the 1,486 sentences of the four corpora is mapped to the page of its edition, and every citation already used in the dissertation was checked against it.

| File | Rows | Content |
|---|---|---|
| `citation_map.tsv` | 1,486 + header | sentence → printed page, one row per sentence |
| `anchor_citations_verified.tsv` | 114 | 15 close-reading anchors (A01–A15) and 99 quotations already used in the dissertation (C01–C99), each with the recommended citation form and the evidence |

## `citation_map.tsv`

| Column | Content |
|---|---|
| `Corpus` | `DDD1643` (1643 first edition), `DDD1644_epistle` (1644 dedicatory epistle), `DDD1644_body` (1644 Books I–II), `AREO1644` (*Areopagitica* 1644) |
| `No.` | sentence number, identical to `corpus/sentences/` and to `corpus/bilingual_ko/` |
| `Book`, `Chapter` | Book and chapter of the 1644 body; empty for the other texts |
| `Para` | paragraph number within the text |
| `OrigPage` | printed page (`21`) or, when a sentence crosses a page break, a bounded range (`33-34`) |
| `Signature` | gathering signature (`D3r`, `A4v`) of the 1644 edition; empty where the edition gives no signature evidence (1643, *Areopagitica*) — nothing is guessed |
| `PageConfidence` | `exact` (every word of the sentence falls on one page), `bounded_range` (it crosses a page break), `unmapped` (none here) |
| `SourceBasis` | the witness that fixed the page: `TCP A70591 <pb n=…>`, `TCP A50883 <pb n=…>`, `WS1644 p.…` (page-by-page transcript of the 1644 edition) |
| `English` | the sentence, original spelling |

Page bases differ by edition, because each had to be aligned with a page-level witness of the same edition:

| Corpus | Sentences | Pages | Page evidence |
|---|---|---|---|
| `DDD1643` | 364 | 48 | EEBO-TCP A70591 (Wing M2108) TEI `<pb n="1"…"48">` — the corpus was built from this transcription, so the alignment is exact |
| `AREO1644` | 352 | 40 | EEBO-TCP A50883 (Wing M2092) TEI `<pb n="1"…"40">`, checked against page images of the UC copy |
| `DDD1644_body` | 702 | 82 (incl. errata) | page-by-page transcript of the 1644 edition (UC copy; running head gives the printed page) |
| `DDD1644_epistle` | 68 | 6 | signature table of the same transcript, A2r–A4v |

Confidence: `exact` 1,331 · `bounded_range` 155 · `unmapped` 0 — DDD1643 323/41, AREO1644 316/36, DDD1644 body 628/74, epistle 64/4.

## How the mapping was made and checked

1. The corpus sentences and the page-by-page text were each reduced to a word stream and aligned globally (difflib); a page's boundary in the corpus is the earlier of its first aligned word and the previous page's last aligned word plus one, so chapter headings and missing leaves do not shift the boundary.
2. A sentence whose words all fall inside one page is `exact`; a sentence cut by a page break is given as a bounded range rather than forced onto one page.
3. **Check 1 — the page text itself.** The opening seven words of each sentence were searched in the text of the page the map gives: found for 1,462 of 1,486 sentences (98.4%), no mismatch. The 24 not found are places where the page transcript and the corpus differ in a word (e.g. No. 76, No. 543) or where the top line of the page is damaged; their position comes from the alignment of the neighbouring sentences, and `SourceBasis` says so.
4. **Check 2 — the image collation log.** Of the 195 page readings logged while the 1644 text was collated against the page images, the 184 whose phrase is unique in the corpus all agree with the page this map gives (body 173/173, epistle 11/11); the other 11 use words too common to identify a sentence.
5. **Check 3 — an independent copy.** For *Areopagitica* the mapping from the TCP page tags and a separately built mapping from OCR of the UC page images agree 352/352. For the 1643 edition the TCP page tags and an alignment against the Internet Archive copy agree 359/364; the five differences are all one-sentence page-boundary shifts, and the TCP tags are right (page 26, for instance, begins with No. 176).

## `anchor_citations_verified.tsv`

Columns are Korean, as in the dissertation: `유형` (앵커 anchor / 기존인용 existing citation), `순번`, `논문 위치` (chapter), `논지/인용표기` (the claim or the citation as it stands), `권장 인용형식` (the form to use, e.g. `(DDD 1644, p.21; No.155)`), `인용문(영어)`, `Corpus`, `No.`, `원간본 쪽수` (printed page), `PageConfidence`, `검증근거` (evidence), `비고` (notes).

- The 15 anchors are the sentences read closely in the argument analysis (`docs/analysis/`); all 15 pages were confirmed in the page text, and the recommended form is given for each: 14 `exact`, 1 `bounded_range` (No. 240, pp. 33–34).
- Of the 99 quotations in the dissertation, 85 were matched to a corpus sentence and a page (75 `exact`, 10 `bounded_range`), and 14 remain `unmapped`: 6 quote works outside the four corpora (*The Second Defence*, CPW 2 source and bibliographic matter) and 8 are given only as a Korean rendering or summary, so no single sentence can be identified. Where one citation marker covers two quotations (e.g. `(CPW 2: 232; 552-53)`), the page is attached to one of them and `비고` says so.

For the 85 matched quotations the page is that of the sentence quoted, so a citation can always be written in the form `(DDD 1644, p.21; No.155)` — page, then sentence number — and the sentence can then be read in `corpus/bilingual_ko/`.

## Notes on the 1644 edition

- Signatures for the body are derived, not read: five signature marks (p. 3 `B 2`, p. 25 `E`, p. 49 `H`, p. 65 `K`, p. 81 `M`) fix eight pages per gathering, B1r = p. 1, with J omitted; the rest follow from that. They are given as a convenience and should not be cited in place of the page.
- djvu page 14 (A4v), which carries epistle No. 55–68, has no page image in the working set; its page was fixed from the page transcript only.
- djvu page 86 (printed p. 72) has an unreadable running head; the page was fixed by position (71 and 73 on either side), and `SourceBasis` for its sentences reads `WS1644 p.72`.

## License and checksums

CC BY-SA 4.0, as the rest of the corpus (`LICENSE-DATA.md`). The page witnesses are public: EEBO-TCP (CC0), Wikisource (CC BY-SA), Internet Archive. SHA-256 as stored here:

```
11170bc7873a14c9dc62fabbf3d500220305b22bbb0d88da92fbba107b2388db  citation_map.tsv
0eafa040a3d002844100a50baf0b3ca7677e180f5ed15a4ce9d9afee7e2f3066  anchor_citations_verified.tsv
```

## 한국어 안내

`citation_map.tsv`는 4개 코퍼스 1,486문장 각각이 원간본 어느 쪽에 실렸는지 적은 표입니다(정확히 한 쪽 1,331, 쪽 경계를 걸친 문장 155, 미배정 0). 쪽수는 추정하지 않고 같은 판본의 쪽 단위 전사(EEBO-TCP의 `<pb>` 태그, 1644년판 쪽 전사)로 위치를 계산한 뒤, 문장 선두 어구가 그 쪽 본문에 실제로 있는지 1,462문장(98.4%)에서 확인해 불일치 0건이었습니다. `anchor_citations_verified.tsv`는 정독 앵커 15문장과 논문에 이미 쓴 인용 99곳의 쪽수를 검증한 표이며, 인용 형식은 `(DDD 1644, p.21; No.155)`처럼 쓰시면 됩니다. 쪽 이미지 대조 로그와 독립 사본으로 이중 확인했습니다.

# Data sources and provenance

## 1643 first edition (`corpus/raw/DDD1643_first_edition_TCP-A70591.txt`)
- Milton, *The Doctrine and Discipline of Divorce* (London, 1643). EEBO-TCP A70591, Wing M2108. Public domain (CC0).
- Processing: TEI XML to plain text, long s → s, TCP line-break marks joined; two printed errata applied. Report: `corpus/logs/DDD1643_preprocessing_report.md`.

## 1644 second edition (`corpus/raw/DDD1644_*`)
- Milton, *The Doctrine & Discipline of Divorce … in two books* (London, 1644). Wing M2109, ESTC R11274. There is no EEBO-TCP transcription of this edition.
- Working text: assembled in July 2026 from public web transcriptions (structural scaffold: Roman Law Library, Université Grenoble Alpes; verification: Wikisource transcription of the 1644 DjVu facsimile).
- Final text: collated word by word with the page images of the University of California copy (digitised by Google; HathiTrust https://hdl.handle.net/2027/uc1.31175035188625), covering the dedicatory epistle and Books I–II (88 printed pages). 161 readings corrected (56 lexical, word order or omission; 105 spelling). Compositorial errors are kept in their printed form, as in TCP practice; 4 physical lacunae restored from context. Log: `corpus/logs/DDD1644_image_collation_2026-11-28.tsv`; earlier cross-validation: `corpus/logs/DDD1644_crossvalidation_report.md`, `DDD1644_BookII_errata_log_v2.tsv`.
- Only one copy was collated; press variants between copies were not examined.
- License: CC BY-SA 4.0 (credit: Wikisource contributors; Kim Suyong for collation and correction).

## *Areopagitica* (`corpus/raw/AREO1644_TCP-A50883.txt`)
- Milton, *Areopagitica* (London, 1644). EEBO-TCP A50883, Wing M2092. Public domain (CC0).
- 15 TCP gaps that are also illegible in the EEBO (Thomason) images were restored from the University of California copy (HathiTrust 100158354): `corpus/logs/AREO1644_gap_verification_2026-11-30.tsv`.
- 35 TCP keying errors were checked against the EEBO images: 31 corrected, 4 kept as printed: `corpus/logs/AREO1644_keying_corrections.tsv`. Variants against the Dartmouth Reading Room text are listed (word level only) in `AREO1644_variants_vs_Dartmouth.tsv`.

## Control texts (`corpus/control/`, `corpus/topic_control/`)
All from EEBO-TCP (CC0), normalised in the same way as above, spelling not modernised:
- Milton, epistle "To the Parlament" in *The Judgement of Martin Bucer* (1644), A69646 (Wing B5270)
- Milton, epistle "To the Parlament" in *Tetrachordon* (1645), A89158
- Roger Williams, *The Bloudy Tenent* (1644), A66445 (Williams's own sections; speaker labels removed)
- Henry Robinson, *Liberty of Conscience* (1644), A91883
- William Walwyn, *The Compassionate Samaritane*, 2nd ed. (1644), A97096

Control texts are used for quantitative comparison only.

## Witnesses (`corpus/witness/`)
Wikisource transcription of the 1644 edition (CC BY-SA 4.0), used only by `scripts/verify_witnesses.py` to verify the corpus. The Dartmouth John Milton Reading Room texts are not redistributed (their terms do not allow it); the script downloads them for comparison.

## Integrity
SHA-256 checksums of all corpus files: `corpus/MANIFEST.tsv`. On Windows, line-ending conversion can change the checksums of `corpus/input/` files without changing their content.
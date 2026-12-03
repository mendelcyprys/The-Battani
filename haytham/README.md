# Ibn al-Haytham, *al-Shukūk ʿalā Baṭlamyūs* ("Doubts concerning Ptolemy")

English translation, with commentary, of al-Ḥasan ibn al-Ḥasan ibn al-Haytham (Alhazen, c. 965 – c. 1040). He wrote it in Cairo, c. 1025–1028. The translation is made from the Arabic edition of A. I. Sabra and N. Shehaby (Cairo: Dār al-Kutub, 1971).

- Source scan: `../sources/Ibn_al-Haytham_Shukuk_1971_Sabra_Shehaby.pdf`. Edition page *n* = PDF page *n* + 25.
  - pp. ٥–ث: front matter, Madkour's preface and Sabra's introduction (in Arabic)
  - pp. 3–70: the text
  - pp. 71 ff.: the editors' notes and indexes
- OCR: `../sources/Ibn_al-Haytham_Shukuk_1971_Sabra_Shehaby_ocr.txt`. It is noisy, so translate from the page images.
- Manuscripts used by the editors: Bodleian Library, Oxford (siglum ب); Municipal Library, Alexandria (siglum س). The notes also cite a British Museum copy of the Arabic *Almagest* (Isḥāq ibn Ḥunayn's translation, corrected by Thābit ibn Qurra).
- The only earlier English translation is D. L. Voss's unpublished Chicago dissertation (1985). See `../sources/SOURCES.md`.
- Rights: the 1971 edition is not public domain. See `../sources/SOURCES.md`.

## Why it belongs here

Ibn al-Haytham writes about a century after al-Battānī and a century before Jābir. All three correct Ptolemy, each in a different way:
- al-Battānī corrects his **parameters** by new observation.
- Jābir corrects his **mathematics**.
- Ibn al-Haytham argues that Ptolemy's **models** cannot exist as physical bodies.

The commentary cross-refers to the al-Battānī chapters (`../text/`) and to Jābir (`../jabir/text/`).

## Plan

The work has three parts, in Ibn al-Haytham's own order. Page numbers are those of the 1971 edition.

| Part | Subject | Pages | Status |
|---|---|---|---|
| — | [Synopsis of every doubt](text/00-synopsis.md) | 3–70 | draft |
| 0 | Preface: on seeking truth in the books of the learned | 3–5 | draft: [A-01](text/A-01.md) |
| A | Doubts on the *Almagest* | 5–42 | complete, first draft: [A-01](text/A-01.md) (Preface, A1–A3), [A-02](text/A-02.md) (A4–A5), [A-03](text/A-03.md) (A6), [A-04](text/A-04.md) (A7), [A-05](text/A-05.md) (A8), [A-06](text/A-06.md) (A9–A10), [A-07](text/A-07.md) (A11–A12) |
| B | Doubts on the *Planetary Hypotheses* (*Kitāb al-Iqtiṣāṣ*) | 42–64 | — |
| C | Doubts on the *Optics* (*Kitāb al-Manāẓir*) | 64–70 | — |

Each part will get `text/A-01.md` etc. Each file will hold the Arabic, the English and a commentary, in the same format as the al-Battānī chapters.

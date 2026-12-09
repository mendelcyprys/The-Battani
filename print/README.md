# Printer-friendly PDF

`al-battani-print.pdf` — the English translation and commentary of all 57 chapters and the eight appendix chapters A–H in a compact two-column A4 layout (8.4 pt text, 8 mm margins), about 108 pages. Each chapter opens with its Arabic title and first lines, and selected key passages are inset, in a larger Naskh face (Amiri, 14.5 pt); the diagrams from Nallino's edition (Pars III) are placed beside the text. The full Arabic of every chapter is in `text/`; the tables are not included.

`al-battani-print-en.pdf` — the same without the Arabic insets: English translation, commentary and diagrams only, about 92 pages. Arabic words quoted inside the commentary are kept.

Rebuild after editing `text/`:

    pip install markdown
    NODE_PATH=$(npm root -g) python3 print/build_pdf.py
    NODE_PATH=$(npm root -g) python3 print/build_pdf.py --no-arabic

(needs Node with Playwright/Chromium). Which Arabic passages and diagrams are included is set in the `EXTRA` and `FIGS` tables at the top of `build_pdf.py`. Fonts: Noto Serif and Amiri (SIL Open Font License), in `fonts/`.

## Ibn al-Haytham, *Doubts concerning Ptolemy*, Part A

`haytham-part-A.pdf` — the *Almagest* doubts (`haytham/text/A-01.md` … `A-07.md`) in the same two-column A4 layout: full Arabic text (Amiri, 11.5 pt, with edition-page and folio markers), selected apparatus, English translation and commentary. About 19 pages.

Rebuild after editing `haytham/text/`:

    NODE_PATH=$(npm root -g) python3 print/build_haytham_pdf.py

`haytham-part-A-en.pdf` — the same without the Arabic text and apparatus: English translation and commentary only (about 10 pages). Build with `--no-arabic`.

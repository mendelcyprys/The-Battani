# Printer-friendly PDF

`al-battani-print.pdf` — the English translation and commentary of all 57 chapters in a compact two-column A4 layout (8.4 pt text, 8 mm margins), with the most important Arabic passages inset in a larger Naskh face (Amiri, 14.5 pt) and the diagrams from Nallino's edition (Pars III) placed beside the text.

Rebuild after editing `text/`:

    pip install markdown
    NODE_PATH=$(npm root -g) python3 print/build_pdf.py

(needs Node with Playwright/Chromium). Which Arabic passages and diagrams are included is set in the `EXTRA` and `FIGS` tables at the top of `build_pdf.py`. Fonts: Noto Serif and Amiri (SIL Open Font License), in `fonts/`.

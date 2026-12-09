#!/usr/bin/env python3
"""Build a compact, printer-friendly PDF of the translation.

English translation + commentary in two narrow columns at a small size;
selected Arabic passages inset in a larger Naskh face (Amiri); the diagrams
from Nallino's Arabic edition (Pars III) placed beside the relevant text.

Usage:  python3 print/build_pdf.py [--no-arabic]   (needs: pip install markdown; node + playwright)
Output: print/al-battani-print.pdf, or with --no-arabic print/al-battani-print-en.pdf
        (English translation, commentary and diagrams only)
"""
import re, os, glob, html, subprocess, json, datetime, sys
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = os.path.join(ROOT, 'text')
OUT_DIR = os.path.join(ROOT, 'print')

# ---------------------------------------------------------------------------
# Arabic passages to inset.  Every chapter that has Arabic gets its title and
# first paragraph at the head of the chapter, unless 'opening': False.
# Extra passages: (start-of-Arabic-text, end-of-Arabic-text or None for the
# whole paragraph, English anchor text after whose paragraph the inset goes).
# ---------------------------------------------------------------------------
EXTRA = {
    1: [("وإنّي لمّا اطلتُ النظر", "وبالله التوفيق.", "Now when I had long studied this science")],
    3: [("فامّا نحن فانّا أخذنا", "الّا ما خصّصناه منها بأسمه", "We, then, have taken the half-chord")],
    27: [("ثمّ رصدنا نحن بمدينة الرقّة", "بالتقريب.", "Then we observed at al-Raqqa")],
    28: [("فبيّنٌ أنّ نقطة البُعد الأبعد من الفلك الخارج المركز", "وذلك ما اردنا أن نُبيّن.", "at 82°17′ from the beginning of Aries")],
    30: [("وأمّا أبعاد الشمس", "قليل غير محسوس.", "### 5. Al-Battānī's eclipse observations"),
         ("وقد كان بان لنا بالقياس أنّ قطر القمر في مجازه الأبعد", "بدقيقتين وثُلث", "But we had found by reasoning that the Moon's diameter")],
    41: [("ولمّا كانت المعرفة برؤية الهلال الموجود بالرصد", "من ازمان معدّل النهار بالتقريب.", "### 3. The visibility arc"),
         ("فإن كان الذي حفظتَ ممّا بين الشمس والقمر", "فإنّه لا يُرى في ذلك البلد.", "8. If what you kept of the distance between the Sun and the Moon"),
         ("وقد يُعين على رؤية الهلال", "وحينئذ يُؤيَس منه.", "### 6. The air and the observer")],
    45: [("وكانت أبعاد الكواكب", "عطارد ‹را كح›.", "### 6. The apogees of the planets")],
    47: [("واعلَمْ ❊ أنّ جميع عَرْض زُحَل", "ايضًا.", "as Ptolemy found them")],
    48: [("فإذا اردتَ ان تعلَم ❊ اوّل طُلوع", "فإنّه لم يختَفِ", "2. Find the times of the ascensions of the degree")],
    51: [("ورصَدْنا نحن هذه الكواكب", "دَرَجة واحدة", "We ourselves observed these stars that we have named")],
}
NO_OPENING = set()

# Figures: (file, English anchor after whose paragraph it goes, caption)
FIGS = {
    2: [("ch02_table_mult.png", "[Multiplication table, Nallino p. 10.]", "Table of the orders of products (Nallino III, p. 10)."),
        ("ch02_table_div.png", "[Division table, Nallino p. 12.]", "Table of the orders of quotients (Nallino III, p. 12).")],
    12: [("ch12_fig1.png", "[Figure, p. 35:", "The 'Indian circle' (Nallino III, p. 35)."),
         ("ch12_fig2.png", "[Figure, p. 38:", "The prime-vertical altitude in the meridian plane (p. 38).")],
    28: [("ch28_fig1.png", "[First demonstration — the eccentric model.]", "The Sun's eccentric (p. 67)."),
         ("ch28_fig2.png", "so arc NB of the ecliptic is 31;1,24", "The epicycle model (p. 70)."),
         ("ch28_fig3.png", "This suffices for this anomaly", "The eccentric model (p. 72).")],
    30: [("ch30_fig1.png", "**First figure (p. 77).**", "The four spheres of the Moon (p. 77)."),
         ("ch30_fig2.png", "**The third column: the difference of the apogees", "Computing the prosneusis HG (p. 81)."),
         ("ch30_fig3.png", "**The figure (p. 89).**", "Sun, Moon, Earth and the shadow cone (p. 89)."),
         ("ch30_fig4.png", "[Figure (p. 94): the Sun", "The phases of the Moon (p. 94).")],
    31: [("ch31_fig.png", "*[Figure.]*", "The spheres of a planet (p. 96).")],
    41: [("ch41_fig1.png", "*[Figure, p. 136:", "Drawing the crescent (p. 136)."),
         ("ch41_fig2.png", "*[Figure, p. 137:", "Sighting the crescent from a levelled pillar (p. 137).")],
    43: [("ch43_fig.png", "*[Figure, p. 154:", "Diagram of a lunar eclipse (p. 154).")],
    44: [("ch44_fig.png", "*[Figure, p. 171:", "Diagram of a solar eclipse (p. 171).")],
    56: [("ch56_fig.png", "*[Figure. The dial as redrawn", "The horizontal sundial (p. 207).")],
    57: [("ch57_quadrant.png", "*[Figure: a square ABGD", "The mural quadrant (p. 215)."),
         ("ch57_triquetrum.png", "*[Figure: a vertical line from Z", "The triquetrum (p. 216).")],
}

LATIN_IN_BRACKETS = re.compile(r'\s*\[[^\]؀-ۿ]*[A-Za-z][^\]]*\]')


def arabic_html(txt):
    """Arabic plain text -> HTML: ❊…❊ bold, ‹…› overlined numerals."""
    txt = re.sub(r'\s*\*\[[^\]]*\]\*', '', txt)        # *[p. 77]*, *[Figure…]* notes
    txt = LATIN_IN_BRACKETS.sub('', txt)
    txt = html.escape(txt)
    txt = re.sub(r'❊\s*(.+?)\s*❊', r'<b>\1</b>', txt)
    txt = txt.replace('❊', '')
    txt = re.sub(r'‹([^›]+)›', r'<span class="ab">\1</span>', txt)
    txt = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', txt)
    return txt.strip()


def split_sections(md):
    """Return dict of top-level '## ' sections plus 'head'."""
    out = {}
    parts = re.split(r'^## ', md, flags=re.M)
    out['head'] = parts[0]
    for p in parts[1:]:
        name, _, body = p.partition('\n')
        out[name.strip()] = body
    return out


def arabic_paragraphs(sec):
    paras = [p.strip() for p in re.split(r'\n\s*\n', sec) if p.strip()]
    keep = []
    for p in paras:
        # a leading page marker, *[p. 174]*, belongs to the text that follows it
        p = re.sub(r'^\*\[p\.[^\]]*\]\*\s*', '', p)
        if p.startswith('*Nallino') or p.startswith('---') or p.startswith('*[') or p.startswith('[…') or p.startswith('*Pp.'):
            continue
        if not re.search(r'[؀-ۿ]', p):
            continue
        keep.append(p)
    return keep


def clean_english(md):
    lines = []
    for para in re.split(r'\n\s*\n', md):
        s = para.strip()
        if not s or s == '---':
            continue
        if s.startswith('*To check') or s.startswith('*To do') or s.startswith('Status:'):
            continue
        lines.append(s)
    return lines


LIST = re.compile(r'^(\s*)([-*]|\d+\.)\s')


def md2html(s):
    # markdown needs a blank line before a list that follows a paragraph line
    # Python-Markdown nests a list only at four spaces; the text files indent
    # sub-items by two or three, so map each indentation level to 4n spaces.
    lines = s.split('\n')
    indents = sorted({len(m.group(1)) for m in map(LIST.match, lines) if m})
    if any(0 < i < 4 or i % 4 for i in indents):
        lvl = {i: k for k, i in enumerate(indents)}
        lines = [' ' * (4 * lvl[len(m.group(1))]) + l.lstrip() if (m := LIST.match(l)) else l
                 for l in lines]
    out, prev = [], ''
    for line in lines:
        if LIST.match(line) and prev.strip() and not LIST.match(prev) and not prev.startswith('|'):
            out.append('')
        out.append(line)
        prev = line
    return markdown.markdown('\n'.join(out), extensions=['tables', 'sane_lists'])


def inline_md(s):
    s = html.escape(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return re.sub(r'\*(.+?)\*', r'<i>\1</i>', s)


def truncate_ar(txt, maxw=95):
    words = txt.split()
    if len(words) <= maxw:
        return txt
    cut = ' '.join(words[:maxw])
    k = max(cut.rfind('، '), cut.rfind('. '), cut.rfind('، '))
    if k > len(cut) * 0.5:
        cut = cut[:k + 1]
    return cut + ' …'


def find_after(paras, anchor):
    for i, p in enumerate(paras):
        if anchor in p:
            return i
    return None


def build_chapter(path, arabic=True):
    md = open(path, encoding='utf-8').read()
    m = re.search(r'(ch|app)(\w+)\.md$', path)
    n = int(m.group(2)) if m.group(1) == 'ch' else m.group(2)
    sec = split_sections(md)
    m = re.search(r'^# (.+)$', sec['head'], re.M)
    title = m.group(1).replace('Chapter ', '').strip()
    num, _, rest = title.partition(' — ')
    src = re.search(r'\| Arabic \| (.+?) \|\n', sec['head'])
    src = src.group(1) if src else ''
    pages = re.search(r'(Nallino, Pars III, pp?\. [^(|]+)', src)
    src_txt = pages.group(1).strip().rstrip('(').strip() if pages else ''

    ar_key = next((k for k in sec if k.startswith('Arabic text')), None)
    ar_full = sec.get(ar_key, '') if ar_key else ''
    ar_paras = arabic_paragraphs(ar_full)
    ar_joined = '\n'.join(ar_paras)

    en_key = next((k for k in sec if k.startswith('English translation')), None)
    en_paras = clean_english(sec[en_key]) if en_key else []
    com_paras = clean_english(sec['Commentary']) if 'Commentary' in sec else []

    # placements: list of (index in en_paras, html)
    inserts = {}
    def add(idx, h):
        inserts.setdefault(idx, []).append(h)

    # figures
    for fn, anchor, cap in FIGS.get(n, []):
        i = find_after(en_paras, anchor)
        if i is None:
            i = find_after(com_paras, anchor)
            if i is None:
                print(f'  ! ch{n}: figure anchor not found: {anchor[:40]}')
                i = len(en_paras) - 1
            else:
                i = ('c', i)
        add(i, f'<figure><img src="figures/{fn}"><figcaption>{html.escape(cap)}</figcaption></figure>')
        # drop the textual "[Figure …]" placeholder paragraph if it is only that
        if isinstance(i, int) and 0 <= i < len(en_paras) and en_paras[i].strip().startswith('*[') and en_paras[i].strip().endswith(']*'):
            en_paras[i] = ''

    # extra Arabic insets
    for start, end, anchor in (EXTRA.get(n, []) if arabic else []):
        k = ar_joined.find(start.replace('❊ ', ''))
        if k < 0:
            k = ar_joined.find(start)
        if k < 0:
            print(f'  ! ch{n}: Arabic start not found: {start}')
            continue
        # back up to include a leading ❊ marker
        if ar_joined[max(0, k - 2):k].strip() == '❊':
            k = ar_joined.rfind('❊', 0, k)
        if end:
            e = ar_joined.find(end, k)
            if e < 0:
                print(f'  ! ch{n}: Arabic end not found: {end}')
            e = e + len(end) if e >= 0 else ar_joined.find('\n', k)
        else:
            e = ar_joined.find('\n', k)
        if e < 0:
            e = len(ar_joined)
        frag = ar_joined[k:e]
        i = find_after(en_paras, anchor)
        if i is None:
            print(f'  ! ch{n}: English anchor not found: {anchor[:40]}')
            i = 0
        add(i, f'<div class="ar" lang="ar" dir="rtl">{arabic_html(frag)}</div>')

    out = [f'<section class="ch"><h1><span class="n">{html.escape(num)}</span> {inline_md(rest)}</h1>']
    if src_txt:
        out.append(f'<div class="src">Arabic: {html.escape(src_txt)}</div>')

    # opening inset: title + first paragraph
    if arabic and ar_paras and n not in NO_OPENING:
        first = [p for p in ar_paras[:2]]
        h = ''
        if first and first[0].startswith('**'):
            h += f'<div class="art">{arabic_html(first[0])}</div>'
            body = first[1] if len(first) > 1 else ''
        else:
            body = first[0] if first else ''
        if body and not any(body.replace('❊', '').strip()[:25] in s.replace('❊ ', '') for s, _, _ in EXTRA.get(n, [])):
            h += f'<p>{arabic_html(truncate_ar(body))}</p>'
        out.append(f'<div class="ar open" lang="ar" dir="rtl">{h}</div>')

    for i, p in enumerate(en_paras):
        if p:
            out.append(md2html(p))
        for h in inserts.get(i, []):
            out.append(h)
    if com_paras:
        out.append('<div class="com"><h2>Commentary</h2>')
        for i, p in enumerate(com_paras):
            out.append(md2html(p))
            for h in inserts.get(('c', i), []):
                out.append(h)
        out.append('</div>')
    out.append('</section>')
    return '\n'.join(out)


CSS = r"""
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-400-normal.woff2'); font-weight: 400; font-style: normal; }
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-ext-400-normal.woff2'); font-weight: 400; font-style: normal; unicode-range: U+0100-02FF, U+1E00-1EFF, U+2020, U+20A0-20AB, U+20AD-20CF, U+2113, U+2C60-2C7F, U+A720-A7FF; }
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-400-italic.woff2'); font-weight: 400; font-style: italic; }
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-ext-400-italic.woff2'); font-weight: 400; font-style: italic; unicode-range: U+0100-02FF, U+1E00-1EFF, U+2C60-2C7F, U+A720-A7FF; }
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-700-normal.woff2'); font-weight: 700; font-style: normal; }
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-ext-700-normal.woff2'); font-weight: 700; font-style: normal; unicode-range: U+0100-02FF, U+1E00-1EFF, U+2C60-2C7F, U+A720-A7FF; }
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-700-italic.woff2'); font-weight: 700; font-style: italic; }
@font-face { font-family: 'Amiri'; src: url('fonts/amiri-arabic-400-normal.woff2'); font-weight: 400; }
@font-face { font-family: 'Amiri'; src: url('fonts/amiri-arabic-700-normal.woff2'); font-weight: 700; }

@page { size: A4; margin: 8mm 8mm 9mm 8mm; }
html { -webkit-print-color-adjust: exact; }
body { font-family: 'NS', 'Amiri', 'DejaVu Serif', serif; font-size: 8.4pt; line-height: 1.24; color: #000;
       column-count: 2; column-gap: 5mm; column-rule: 0.3pt solid #bbb; margin: 0; hyphens: auto; }
p, li { margin: 0 0 2.6pt; text-align: justify; orphans: 2; widows: 2; }
ul, ol { margin: 0 0 2.6pt; padding-left: 11pt; }
li { margin-bottom: 0.8pt; }
h1 { column-span: all; font-size: 10.5pt; font-weight: 700; margin: 5pt 0 1pt; padding-top: 2.5pt;
     border-top: 0.8pt solid #000; break-after: avoid; }
h1 .n { display: inline-block; min-width: 14pt; }
.src { column-span: none; font-size: 7pt; color: #444; margin: 0 0 2pt; font-style: italic; }
h2 { font-size: 8.4pt; font-weight: 700; margin: 3pt 0 1pt; break-after: avoid; font-variant: small-caps; letter-spacing: .3pt; }
.com { font-size: 7.8pt; line-height: 1.22; }
.com p, .com li { margin-bottom: 2.2pt; }
table { border-collapse: collapse; font-size: 7pt; margin: 2pt 0 4pt; width: 100%; break-inside: avoid; }
th, td { border: 0.3pt solid #888; padding: 0.6pt 2pt; text-align: left; vertical-align: top; }
th { font-weight: 700; }
code { font-size: 7.5pt; }
.ar { direction: rtl; unicode-bidi: isolate; font-family: 'Amiri', serif; font-size: 14.5pt; line-height: 1.72;
      text-align: justify; margin: 3pt 0 4pt; padding: 1pt 4pt 2pt; border-right: 1.6pt solid #000;
      border-left: 0.3pt solid #999; border-top: 0.3pt solid #999; border-bottom: 0.3pt solid #999; hyphens: none; }
.ar p { margin: 0; text-align: justify; }
.ar b { font-weight: 700; }
.art { font-weight: 700; font-size: 15.5pt; text-align: center; line-height: 1.5; margin-bottom: 1pt; }
.ab { text-decoration: overline; text-decoration-thickness: 0.6pt; text-underline-offset: 2pt; }
figure { margin: 3pt 0 4pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; max-height: 62mm; }
figcaption { font-size: 6.8pt; font-style: italic; color: #333; margin-top: 1pt; }
.front { column-span: all; margin-bottom: 3pt; }
.front h1 { border-top: none; font-size: 14pt; margin: 0 0 1pt; padding: 0; }
.front p { font-size: 7.6pt; text-align: left; margin: 0 0 1.5pt; }
.front .arT { font-family: 'Amiri'; font-size: 17pt; direction: rtl; text-align: left; line-height: 1.3; }
"""


def main():
    files = sorted(glob.glob(os.path.join(TEXT, 'ch*.md'))) + sorted(glob.glob(os.path.join(TEXT, 'app*.md')))
    today = datetime.date.today().isoformat()
    arabic = '--no-arabic' not in sys.argv
    stem = 'al-battani-print' if arabic else 'al-battani-print-en'
    if arabic:
        front = f"""<div class="front">
<h1>Al-Battānī, <i>Kitāb al-Zīj</i> (the <i>Ṣābiʾ Zīj</i>) — English translation with selected Arabic</h1>
<div class="arT" dir="rtl" lang="ar">كتاب الزيج الصابئ للبتّاني</div>
<p>Working draft, {today}. English from the Arabic of Nallino's edition (Milan 1899–1907), with commentary. All 57 chapters and the eight appendix chapters A–H. Arabic insets: the title and opening of each chapter, and selected key passages, typeset from Nallino Pars III; the full Arabic of every chapter is in the repository text files. Diagrams are reproduced from Nallino Pars III. Conventions: overlined letters in the Arabic are abjad numerals; [ ] marks editorial supplements; [?] doubtful readings.</p>
</div>"""
    else:
        front = f"""<div class="front">
<h1>Al-Battānī, <i>Kitāb al-Zīj</i> (the <i>Ṣābiʾ Zīj</i>) — English translation</h1>
<p>Working draft, {today}. English from the Arabic of Nallino's edition (Milan 1899–1907), with commentary. All 57 chapters and the eight appendix chapters A–H. This edition leaves out the Arabic; a companion PDF sets the opening of each chapter and selected passages in Arabic, and the full Arabic of every chapter is in the repository text files. Diagrams are reproduced from Nallino Pars III. Conventions: [ ] marks editorial supplements; [?] doubtful readings.</p>
</div>"""
    body = [front]
    for f in files:
        body.append(build_chapter(f, arabic))
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Al-Battani print</title>
<style>{CSS}</style></head><body>{''.join(body)}</body></html>"""
    hp = os.path.join(OUT_DIR, stem + '.html')
    open(hp, 'w', encoding='utf-8').write(doc)
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://{hp}', {{ waitUntil: 'networkidle' }});
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({{ path: '{os.path.join(OUT_DIR, stem + '.pdf')}', format: 'A4', printBackground: true,
    preferCSSPageSize: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:6.5pt;width:100%;text-align:center;color:#555;">al-Battānī, <i>Zīj</i> — draft — <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
    margin: {{ top: '8mm', bottom: '9mm', left: '8mm', right: '8mm' }} }});
  await b.close();
}})();
"""
    jp = os.path.join(OUT_DIR, '.render.js')
    open(jp, 'w').write(js)
    subprocess.run(['node', jp], check=True)
    os.remove(jp)
    print('wrote', os.path.join(OUT_DIR, stem + '.pdf'))


if __name__ == '__main__':
    main()

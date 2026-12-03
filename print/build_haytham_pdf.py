#!/usr/bin/env python3
"""Build a compact two-column A4 PDF of Ibn al-Haytham, al-Shukūk ʿalā Baṭlamyūs, Part A
(haytham/text/A-01.md … A-07.md): Arabic text, apparatus, English translation, commentary.

Usage:  python3 print/build_haytham_pdf.py [--no-arabic]   (needs: pip install markdown; node + playwright)
Output: print/haytham-part-A.pdf, or print/haytham-part-A-en.pdf (English and commentary only)
"""
import datetime, glob, html, os, re, subprocess, sys
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = os.path.join(ROOT, 'haytham', 'text')
OUT_DIR = os.path.join(ROOT, 'print')
REPO = 'https://github.com/mendelcyprys/the-battani/blob/main/'

CSS = """
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-400-normal.woff2'); font-weight: 400; font-style: normal; }
@font-face { font-family: 'NS'; src: url('fonts/noto-serif-latin-ext-400-normal.woff2'); font-weight: 400; font-style: normal; unicode-range: U+0100-02FF, U+1E00-1EFF, U+2020, U+2113, U+2C60-2C7F, U+A720-A7FF; }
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
a { color: inherit; text-decoration: none; }
p, li { margin: 0 0 2.6pt; text-align: justify; orphans: 2; widows: 2; }
ul, ol { margin: 0 0 2.6pt; padding-left: 11pt; }
li { margin-bottom: 0.8pt; }
li > ul, li > ol { margin-top: 0.8pt; }
h1 { column-span: all; font-size: 10.5pt; font-weight: 700; margin: 6pt 0 2pt; padding-top: 2.5pt;
     border-top: 0.8pt solid #000; break-after: avoid; }
h2 { font-size: 8.6pt; font-weight: 700; margin: 4pt 0 1.5pt; break-after: avoid; font-variant: small-caps;
     letter-spacing: .3pt; border-bottom: 0.3pt solid #999; }
h3 { font-size: 8.4pt; font-weight: 700; margin: 3pt 0 1pt; break-after: avoid; }
blockquote { margin: 1pt 0 3pt 6pt; padding-left: 4pt; border-left: 0.8pt solid #888; }
blockquote p { margin-bottom: 1.5pt; }
table { border-collapse: collapse; font-size: 7pt; margin: 2pt 0 4pt; width: 100%; break-inside: avoid; }
th, td { border: 0.3pt solid #888; padding: 0.6pt 2pt; text-align: left; vertical-align: top; }
th { font-weight: 700; }
table.meta { column-span: all; width: auto; }
table.meta td:first-child { font-weight: 700; white-space: nowrap; }
.com { font-size: 7.8pt; line-height: 1.22; }
.app { font-size: 7.2pt; line-height: 1.25; }
.app li { margin-bottom: 0.5pt; }
.ar { direction: rtl; unicode-bidi: isolate; font-family: 'Amiri', serif; font-size: 11.5pt; line-height: 1.62;
      text-align: justify; hyphens: none; margin: 0 0 3pt; }
h3.ar { font-size: 11.5pt; text-align: right; margin-top: 3pt; }
blockquote.ar { margin: 1pt 6pt 3pt 0; padding: 0 4pt 0 0; border-left: none; border-right: 0.8pt solid #888;
                color: #222; }
.mk { font-family: 'NS', serif; font-size: 6.3pt; color: #666; unicode-bidi: isolate; }
.front { column-span: all; margin-bottom: 3pt; }
.front h1 { border-top: none; font-size: 13pt; margin: 0 0 2pt; padding: 0; }
.arT { direction: rtl; font-family: 'Amiri', serif; font-size: 16pt; text-align: center; margin: 2pt 0; }
.front p { font-size: 7.8pt; }
.toc { column-span: all; font-size: 7.6pt; margin: 0 0 4pt; }
.toc td { border: none; border-bottom: 0.3pt solid #ccc; }
"""

INTRO_AR = ("Arabic text transcribed by hand from the edition of A. I. Sabra and N. Shehaby (Cairo 1971), pp. 3–42, "
  "with [p. N] edition pages and folio markers of the manuscripts ب (Bodleian) and س (Alexandria); selected variants; "
  "English translation from the Arabic; commentary with references to Toomer's <i>Almagest</i> (chapter numbers in the "
  "Arabic tradition sometimes run one behind Toomer's) and to al-Battānī and Jābir ibn Aflaḥ in this repository. "
  "First draft throughout: readings marked [?] are doubtful.")
INTRO_EN = ("English translation, made from the Arabic of the edition of A. I. Sabra and N. Shehaby (Cairo 1971), pp. 3–42, "
  "with commentary. References are to Toomer's <i>Almagest</i> (chapter numbers in the Arabic tradition sometimes run "
  "one behind Toomer's) and to al-Battānī and Jābir ibn Aflaḥ in this repository. The Arabic text and apparatus are in "
  "the companion edition, haytham-part-A.pdf. First draft throughout.")

AR = re.compile(r'[؀-ۿ]')
LAT = re.compile(r'[A-Za-z]')


def is_arabic(fragment):
    text = re.sub(r'<[^>]+>', '', fragment)
    a, l = len(AR.findall(text)), len(LAT.findall(text))
    return a > 20 and a > 3 * l


def mark(fragment):
    """Make page and folio markers small and grey."""
    return re.sub(r'\[(p\. \d+|[بس] [^\]]{1,8})\]', r'<span class="mk">[\1]</span>', fragment)


def md2html(s):
    out, prev = [], ''
    for line in s.split('\n'):
        if re.match(r'^\s*([-*]|\d+\.)\s', line) and prev.strip() and not re.match(r'^\s*([-*]|\d+\.)\s', prev) \
                and not prev.startswith('|'):
            out.append('')
        out.append(line)
        prev = line
    return markdown.markdown('\n'.join(out), extensions=['tables', 'sane_lists'])


def fix_links(h):
    h = re.sub(r'href="(A-0\d)\.md"', r'href="#\1"', h)
    return re.sub(r'href="\.\./\.\./([^"]+)"', lambda m: f'href="{REPO}{m.group(1)}"', h)


def build(path, arabic=True):
    fid = os.path.basename(path)[:-3]
    md = open(path, encoding='utf-8').read()
    title, rest = md.split('\n', 1)
    title = title.lstrip('# ').strip()
    # drop status line and horizontal rules
    rest = '\n'.join(l for l in rest.split('\n') if not l.startswith('Status:') and l.strip() != '---')
    # split into the table header + sections at '## '
    parts = re.split(r'^## ', rest, flags=re.M)
    head = md2html(parts[0]).replace('<table>', '<table class="meta">', 1)
    out = [f'<h1 id="{fid}">{md2html(title)[3:-4]}</h1>', head]
    for sec in parts[1:]:
        name, body = sec.split('\n', 1)
        h = md2html(body)
        if name.startswith('Arabic'):
            if not arabic:
                continue
            # apparatus list styled small
            h = re.sub(r'(<p><strong>Selected apparatus:</strong></p>\s*<ul>)', r'<div class="app">\1', h)
            if '<div class="app">' in h:
                h = re.sub(r'(<div class="app">.*?</ul>)', r'\1</div>', h, count=1, flags=re.S)
            # Arabic paragraphs / quotes / headings → RTL
            def rtl(m):
                frag = m.group(0)
                if not is_arabic(frag):
                    return frag
                tag = m.group(1)
                return mark(frag.replace(f'<{tag}>', f'<{tag} class="ar" dir="rtl" lang="ar">', 1))
            h = re.sub(r'<(blockquote)>.*?</blockquote>', rtl, h, flags=re.S)
            h = re.sub(r'<(p|h3)>(?:(?!</?(?:p|h3)>).)*</(?:p|h3)>',
                       lambda m: m.group(0) if 'class="ar"' in m.group(0) else rtl(m), h, flags=re.S)
            # paragraphs inside an RTL blockquote need no class of their own
            out.append(f'<h2>Arabic text</h2>{h}')
        elif name.startswith('English'):
            out.append(f'<h2>English translation</h2>{h}')
        else:
            out.append(f'<h2>{html.escape(name.strip())}</h2><div class="com">{h}</div>')
    return fix_links('\n'.join(out)), fid, title


def main():
    arabic = '--no-arabic' not in sys.argv
    stem = 'haytham-part-A' if arabic else 'haytham-part-A-en'
    files = sorted(glob.glob(os.path.join(TEXT, 'A-0*.md')))
    today = datetime.date.today().isoformat()
    built = [build(f, arabic) for f in files]
    toc = ''.join(f'<tr><td><a href="#{fid}">{fid}</a></td><td>{md2html(t)[3:-4]}</td></tr>' for _, fid, t in built)
    intro = INTRO_AR if arabic else INTRO_EN
    front = f"""<div class="front">
<h1>Ibn al-Haytham, <i>Doubts concerning Ptolemy</i> (<i>al-Shukūk ʿalā Baṭlamyūs</i>), Part A: the <i>Almagest</i></h1>
<div class="arT" dir="rtl" lang="ar">الشكوك على بطلميوس</div>
<p>Working draft, {today}. {intro}</p>
</div>
<table class="toc">{toc}</table>"""
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Ibn al-Haytham, Shukuk, Part A</title>
<style>{CSS}</style></head><body>{front}{''.join(b for b, _, _ in built)}</body></html>"""
    hp = os.path.join(OUT_DIR, stem + '.html')
    pdf = os.path.join(OUT_DIR, stem + '.pdf')
    open(hp, 'w', encoding='utf-8').write(doc)
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://{hp}', {{ waitUntil: 'networkidle' }});
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({{ path: '{pdf}', format: 'A4', printBackground: true,
    preferCSSPageSize: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:6.5pt;width:100%;text-align:center;color:#555;">Ibn al-Haytham, <i>Shukūk</i>, Part A{' (English)' if not arabic else ''} — draft — <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
    margin: {{ top: '8mm', bottom: '9mm', left: '8mm', right: '8mm' }} }});
  await b.close();
}})();
"""
    jp = os.path.join(OUT_DIR, '.render-haytham.js')
    open(jp, 'w').write(js)
    subprocess.run(['node', jp], check=True)
    os.remove(jp)
    print('wrote', pdf)


if __name__ == '__main__':
    main()

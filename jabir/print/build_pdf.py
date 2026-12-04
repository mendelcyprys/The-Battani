#!/usr/bin/env python3
"""Build a compact printer-friendly PDF of one book (or a range of books) of the
Jabir translation, with the woodcut diagrams of the 1534 print (re-extracted at
350 dpi by extract_figures.py) set in the column at the propositions, and for
Book I, beside each woodcut, a reconstruction drawn from the text
(recon/b1_*.svg, made by recon_book1.py).

Usage: NODE_PATH=$(npm root -g) python3 jabir/print/build_pdf.py 1      (or 1-9)
Output: jabir/print/jabir-book1.pdf (jabir-books1-9.pdf)
"""
import re, os, sys, glob, html, subprocess, datetime
import markdown
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'print'))
from build_pdf import CSS as BASE_CSS, md2html, inline_md, clean_english, split_sections  # reuse al-Battani styles

HERE = os.path.dirname(os.path.abspath(__file__))
TEXT = os.path.join(HERE, '..', 'text')

# figure files (figures/b<book>_<page>_<k>.png) per proposition numeral
FIGS = {1: {
    'I': ['92_0'], 'II': ['92_1'], 'III': ['93_0'], 'IV': ['93_1'], 'V': ['94_0'], 'VI': ['94_1'],
    'VII': ['95_0'], 'VIII': ['95_1', '95_2'], 'IX': ['96_0'], 'X': ['96_1'],
    'XI': ['97_0', '98_0'], 'XII': ['99_0'], 'XIII': ['100_0', '100_1'], 'XIV': ['100_2'],
    'XV': ['101_0'], 'XVI': ['101_1'], 'XVII': ['102_0'], 'XVIII': ['103_0'], 'XIX': ['104_0'],
    'XX': ['105_0'], 'XXI': ['105_1', '105_2'], 'XXII': ['105_3'], 'XXIII': ['106_0', '106_1', '106_2'],
    'XXIV': ['107_0'], 'XXV': ['107_1'], 'XXVI': ['107_2'],
}}
# reconstructed diagrams (recon/b<book>_<name>.svg) per proposition, with a label for each case
RECON = {1: {
    'I': ['I'], 'II': ['II'], 'III': ['III'], 'IV': ['IV'], 'V': ['V'], 'VI': ['VI'], 'VII': ['VII'],
    'VIII': ['VIII'], 'IX': ['IX'], 'X': ['X'],
    'XI': [('XI_a', 'angle <i>a</i> obtuse'), ('XI_b', '<i>ab</i>, <i>bg</i> less than a quarter'),
           ('XI_c', '<i>ab</i>, <i>bg</i> greater than a quarter'), ('XI_d', '<i>ab</i> greater, <i>bg</i> less')],
    'XII': ['XII'],
    'XIII': [('XIII_a', 'right angle at <i>b</i>'), ('XIII_b', 'perpendicular inside'), ('XIII_c', 'perpendicular outside')],
    'XIV': ['XIV'], 'XV': ['XIV'], 'XVI': ['XVI'], 'XVII': ['XVII'], 'XVIII': ['XVIII'], 'XIX': ['XIX'], 'XX': ['XX'],
    'XXI': [('XXI_a', 'difference of the arcs'), ('XXI_b', 'sum of the arcs')], 'XXII': ['XXII'],
    'XXIII': [('XXIII_a', 'the lemma'), ('XXIII_b', 'arcs of 36° and 60°'), ('XXIII_c', 'arcs of 1° and ¾°, enlarged')],
    'XXIV': ['XXIV'], 'XXV': ['XXV'], 'XXVI': ['XXVI'],
}}
RECON_MM = 0.18    # mm per SVG unit: letters about 8.7 pt, a plain sphere 36 mm across
BOOKNAMES = {1: 'Book I — Spherical trigonometry', 2: 'Book II — The order of the science; spherical astronomy', 3: 'Book III — The motion of the Sun', 4: 'Book IV — The motion of the Moon', 5: 'Book V — Parallax, distances, eclipses', 6: 'Book VI — The fixed stars', 7: 'Book VII — The five planets', 8: 'Book VIII — Stations and retrogradations', 9: 'Book IX — Latitudes and visibility of the planets'}
# figures placed after the first paragraph that starts with the anchor text
ANCHORS = {8: [('**The theorem of the station', ['214_0']), ('**Lemma.', ['214_1']), ('**Proof of the theorem', ['215_0']), ('**The times of retrogradation', ['216_0']), ("**Jābir's criticism: the station", ['217_0']), ('**Second error', ['218_0']), ('**Third error', ['219_0']), ('**The greatest elongations', ['220_0', '221_0'])], 9: [('**The amounts for Venus and Mercury', ['225_0']), ('**The amounts for the upper', ['226_0']), ('**Particular latitudes', ['227_0', '228_0']), ("**Jābir's criticism of the longitude", ['229_0', '229_1']), ('**The reflection of the epicycles', ['230_0']), ('[Figure.] So let us take', ['231_0']), ("**Ptolemy's observations of the arcs", ['232_0']), ('**The tests', ['233_0', '234_0'])], 7: [('[Figure.] As to how', ['192_0']), ('**Mercury** moves', ['196_0', '196_1']), ('**Symmetry of the equations', ['197_0', '197_1']), ('[Figure.] I shall show it', ['199_0']), ("**Mercury's eccentricity", ['202_0']), ('[Figure.] He found the point', ['203_0']), ("**Mercury's mean motions", ['204_0']), ('**The three upper planets', ['205_0']), ('**To show the eccentricity', ['206_0']), ('[Figures.] I show it more easily', ['207_0', '208_0']), ("**Jābir's own method", ['208_1', '210_0']), ('[Figure.] Once the two places', ['210_1']), ('**The epicycles of the upper', ['211_0', '211_1']), ('**On correcting the motions', ['212_0'])], 6: [('**On the declination and the culmination', ['190_0']), ('[Figure.] How the points', ['191_0'])], 5: [("**Jābir's instrument", ['150_0']), ('[Figure.] To find the arc', ['150_1']), ('[Figure.] To observe one', ['151_0']), ('**Ecliptic coordinates', ['151_1']), ('[Figure.] With the instrument', ['153_0']), ("**Ptolemy's measurement", ['154_0']), ('[Figure.] Since he could', ['155_0']), ('[Figure.] After these things', ['156_0']), ('**Parallax in the circle', ['157_0']), ('**Parallax in longitude', ['158_0']), ('[Figure.] He showed it', ['159_0']), ('**The magnitude of eclipses', ['164_0']), ('**Apparent diameters', ['165_0']), ('**The eclipsed area', ['167_0']), ('**Solar eclipses', ['168_0']), ('**The two half-durations', ['169_0']), ('**The direction of eclipses', ['171_0'])], 4: [('**The first anomaly', ['135_0']), ('**The latitude epoch', ['138_0', '139_0']), ('**The instrument', ['140_0']), ('[Figure: the ecliptic', ['142_0']), ('**The amount of the eccentricity', ['143_0']), ('[Figure: deferent about', ['144_0']), ('[Figure: eccentric', ['146_0']), ('**The true place', ['146_1']), ('[Figure: deferent *abg* about *d*, centre of the world *e*, epicycle *zh*', ['148_0'])], 3: [('**The two hypotheses.**', ['127_0', '127_1']), ("**Jābir's demonstration", ['128_0', '128_1', '129_0', '129_1']), ('**On the anomaly of the Sun.**', ['130_0'])], 2: [
    ('**The meridian line.**', ['115_0']), ('**The declination of each degree', ['116_0']),
    ('**Oblique ascensions;', ['117_0']), ('**Gnomon shadows.**', ['118_0']),
    ('**Risings in a given horizon.**', ['119_0', '119_1', '120_0']),
    ('**The angles between the ecliptic and the meridian.**', ['121_0', '121_1', '122_0']),
    ('**The angles between the ecliptic and the horizon.**', ['122_1', '123_0', '123_1', '123_2']),
    ('**The arcs and angles between the ecliptic and the circle of altitude.**', ['123_3', '124_0', '125_0', '125_1', '125_2', '126_0']),
]}

# Diagrams are printed at FIG_SCALE of their size in the 1534 print (figures/ are 350 dpi),
# so the lettering is about as large as the text; none is wider than a column or taller than FIG_MAX_H.
FIG_SCALE, FIG_DPI, COL_W, FIG_MAX_H = 0.9, 350, 92.0, 78.0  # mm

CSS = BASE_CSS + r"""
body { font-size: 8.8pt; line-height: 1.25; }
h1 { font-size: 11pt; }
h2 { font-size: 8.8pt; }
.src { font-size: 7.4pt; }
.com { font-size: 8.2pt; }
table { font-size: 7.4pt; }
code { font-size: 7.9pt; }
.front p { font-size: 8pt; }
figure.w { margin: 4pt 0 5pt; break-inside: avoid; }
figure.w .imgs { display: flex; flex-wrap: wrap; justify-content: center; align-items: flex-end; gap: 2mm 4mm; }
figure.w img { display: block; max-width: 100%; height: auto; max-height: none; }
figure.w figcaption { font-size: 7pt; margin-top: 1.5pt; }
figure.w .fi { display: flex; flex-direction: column; align-items: center; }
figure.w .fi svg { display: block; }
figure.w .fi span { font-size: 6.4pt; color: #444; margin-top: 1pt; }
h1 .n { min-width: 0; }
"""


def recon_svg(book, name):
    """a reconstruction, inlined so that its letters are set in the text font"""
    svg = open(os.path.join(HERE, 'recon', f'b{book}_{name}.svg'), encoding='utf-8').read()
    w, h = (float(v) for v in re.search(r'width="([\d.]+)" height="([\d.]+)"', svg).groups())
    k = min(RECON_MM, COL_W / w, FIG_MAX_H / h)
    svg = svg.replace(f'width="{w:.1f}" height="{h:.1f}"', f'width="{w * k:.1f}mm" height="{h * k:.1f}mm"', 1)
    return svg.replace('font-family="Noto Serif, DejaVu Serif, serif"', 'font-family="NS, Noto Serif, serif"')


def fig_html(book, files, caption='', recon=()):
    imgs = []
    for f in files:
        src = f'figures/b{book}_{f}.png'
        with Image.open(os.path.join(HERE, src)) as im:
            w, h = (v / FIG_DPI * 25.4 * FIG_SCALE for v in im.size)
        k = min(1, COL_W / w, FIG_MAX_H / h)
        img = f'<img src="{src}" style="width:{w * k:.1f}mm">'
        imgs.append(f'<div class="fi">{img}<span>1534</span></div>' if recon else img)
    for r in recon:
        name, label = (r, 'reconstruction') if isinstance(r, str) else (r[0], 'reconstruction: ' + r[1])
        imgs.append(f'<div class="fi">{recon_svg(book, name)}<span>{label}</span></div>')
    cap = f'<figcaption>{caption}</figcaption>' if caption else ''
    return f'<figure class="w"><div class="imgs">{"".join(imgs)}</div>{cap}</figure>'


def section(path, book):
    md = open(path, encoding='utf-8').read()
    sec = split_sections(md)
    title = re.search(r'^# (.+)$', sec['head'], re.M).group(1)
    src = re.search(r'\| Latin \| (.+?) \|', sec['head'])
    out = [f'<section class="ch"><h1>{inline_md(title)}</h1>']
    if src:
        out.append(f'<div class="src">{inline_md(src.group(1))}</div>')
    for name in sec:
        if name.startswith('Title'):
            for p in clean_english(sec[name]):
                out.append(md2html(p))
    en_key = next((k for k in sec if k.startswith('English translation')), None)
    for p in clean_english(sec.get(en_key, '')):
        for anc, fl in ANCHORS.get(book, []):
            if p.startswith(anc):
                out.append(fig_html(book, fl))
        m = re.match(r'\*\*([IVXL]+)\.', p)
        if m and m.group(1) in FIGS.get(book, {}):
            out.append(fig_html(book, FIGS[book][m.group(1)], f'Prop. {m.group(1)}', RECON.get(book, {}).get(m.group(1), ())))
        out.append(md2html(p))
    if 'Commentary' in sec:
        out.append('<div class="com"><h2>Commentary</h2>')
        for p in clean_english(sec['Commentary']):
            out.append(md2html(p))
        out.append('</div>')
    out.append('</section>')
    return '\n'.join(out)


RECON_NOTE = (' In Book I each woodcut is followed by a reconstruction drawn from the text of the proposition and lettered as in'
              ' the translation (far side of the sphere dashed); its geometry is computed and the relations the proof'
              ' establishes are checked numerically (recon/book1_checks.md).')


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else '1'
    lo, _, hi = arg.partition('-')
    books = list(range(int(lo), int(hi or lo) + 1))
    book = arg if len(books) > 1 else books[0]
    label = f'Books {lo}–{hi}' if len(books) > 1 else BOOKNAMES.get(book, f'Book {book}')
    pairs = [(f, b) for b in books for f in sorted(glob.glob(os.path.join(TEXT, f'{b}-*.md')))]
    front = f"""<div class="front"><h1>Jābir ibn Aflaḥ, <i>De astronomia</i> (<i>Iṣlāḥ al-Majisṭī</i>) — {label}</h1>
<p>English translation with commentary, from Gerard of Cremona's Latin as printed by Apian (Nuremberg 1534). Working draft, {datetime.date.today().isoformat()}. Diagrams are the woodcuts of the 1534 print, re-extracted from the scan with the surrounding text removed.{RECON_NOTE if 1 in books else ''}</p></div>"""
    body = front + ''.join(section(f, b) for f, b in pairs)
    css = CSS.replace("url('fonts/", "url('../../print/fonts/")
    doc = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Jabir Book {book}</title><style>{css}</style></head><body>{body}</body></html>'
    hp = os.path.join(HERE, f'jabir-book{"s" if len(books) > 1 else ""}{book}.html')
    open(hp, 'w', encoding='utf-8').write(doc)
    pdf = os.path.join(HERE, f'jabir-book{"s" if len(books) > 1 else ""}{book}.pdf')
    js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
 await p.goto('file://{hp}', {{ waitUntil: 'networkidle' }}); await p.evaluate(() => document.fonts.ready);
 await p.pdf({{ path: '{pdf}', format: 'A4', printBackground: true, preferCSSPageSize: true, displayHeaderFooter: true,
  headerTemplate: '<span></span>', footerTemplate: '<div style="font-size:6.5pt;width:100%;text-align:center;color:#555;">Jābir ibn Aflaḥ, {'Books ' + arg if len(books) > 1 else 'Book ' + str(book)} — draft — <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
  margin: {{ top: '8mm', bottom: '9mm', left: '8mm', right: '8mm' }} }}); await b.close(); }})();"""
    jp = os.path.join(HERE, '.render.js'); open(jp, 'w').write(js)
    subprocess.run(['node', jp], check=True); os.remove(jp)
    print('wrote', pdf)


if __name__ == '__main__':
    main()

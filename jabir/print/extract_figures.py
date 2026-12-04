#!/usr/bin/env python3
"""Re-extract the woodcut diagrams of the 1534 print for the Jabir PDFs.

Each figure in `figures.json` names its page of the scan
(../../sources/Jabir_ibn_Aflah_1534_Apian.pdf) and a crop box in pixels at the
scan's native 350 dpi. The page is rendered at 350 dpi and binarised; the
drawing (strokes longer than a letter) inside the box is kept, with the letters
labelling it, while the surrounding Latin text, stray marks and labels that
belong to a neighbouring figure are removed:

- small components are grouped into text lines; a line that runs out of the box
  (or is long) and lies mostly outside the drawing's convex hull is text;
- a label must lie close to the drawing (and, outside the box, closer to it than
  to any other drawing);
- `keep` / `drop` list page points of components to force in or out.

Output: figures/<name>.png (8-bit grey, white background), about 350 dpi.

Usage: python3 jabir/print/extract_figures.py [name ...]
Needs: pdftoppm (poppler), numpy, opencv-python-headless.
"""
import json, os, subprocess, sys, tempfile
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'sources', 'Jabir_ibn_Aflah_1534_Apian.pdf')
OUT = os.path.join(HERE, 'figures')
DPI = 350
BIG = 95      # px: components larger than this are drawing strokes, not letters
D = 85        # px: labels must lie within this distance of a stroke
GAP = 26      # px: largest gap between letters of one text line
NEAR_OUT = 55 # px: labels outside the crop box must be this close to a stroke
PAD = 14      # px: white margin around the result


class UF:
    def __init__(s, n): s.p = list(range(n))
    def f(s, a):
        while s.p[a] != a:
            s.p[a] = s.p[s.p[a]]; a = s.p[a]
        return a
    def u(s, a, b): s.p[s.f(a)] = s.f(b)


def render(page, tmp):
    base = os.path.join(tmp, 'p')
    subprocess.run(['pdftoppm', '-r', str(DPI), '-gray', '-png', '-f', str(page), '-l', str(page), SRC, base], check=True)
    path = next(os.path.join(tmp, f) for f in os.listdir(tmp) if f.startswith('p-'))
    g = cv2.imread(path, 0); os.remove(path)
    return g


def analyse(g):
    _, bw = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
    x, y, w, h, a = st[:, 0], st[:, 1], st[:, 2], st[:, 3], st[:, 4]
    small = [i for i in range(1, n) if a[i] >= 12 and max(w[i], h[i]) <= BIG]
    uf = UF(n)
    order = sorted(small, key=lambda i: x[i]); xs = [x[i] for i in order]
    for j, i in enumerate(order):
        k = j + 1
        while k < len(order) and xs[k] <= x[i] + w[i] + GAP:
            o = order[k]
            ov = min(y[i] + h[i], y[o] + h[o]) - max(y[i], y[o])
            if ov > 0.45 * min(h[i], h[o]) and abs((y[i] + h[i]) - (y[o] + h[o])) < 0.6 * max(h[i], h[o]):
                uf.u(i, o)
            k += 1
    groups = {}
    for i in small: groups.setdefault(uf.f(i), []).append(i)
    return lab, st, groups


def inside(hull, i, st):
    x, y, w, h = st[i, :4]
    return hull is not None and cv2.pointPolygonTest(hull, (float(x + w / 2), float(y + h / 2)), False) >= 0


def extract(name, fig, g, lab, st, groups):
    H, W = lab.shape
    x, y, w, h, a = st[:, 0], st[:, 1], st[:, 2], st[:, 3], st[:, 4]
    cx0, cy0, cx1, cy1 = fig['box']
    ids, cnt = np.unique(lab[cy0:cy1, cx0:cx1], return_counts=True)
    inbox = dict(zip(ids.tolist(), cnt.tolist()))
    strokes = [i for i in inbox if i and max(w[i], h[i]) > BIG and inbox[i] >= 0.3 * a[i]
               and not (w[i] > 0.6 * W or h[i] > 0.6 * H)]
    smask = np.isin(lab, strokes)
    pts = cv2.findNonZero(smask.astype(np.uint8))
    hull = cv2.convexHull(pts) if pts is not None else None
    dist = cv2.distanceTransform((~smask).astype(np.uint8), cv2.DIST_L2, 5)
    # other drawings and big glyphs nearby, to give labels to the nearest drawing
    ox0, oy0, ox1, oy1 = max(cx0 - 400, 0), max(cy0 - 400, 0), min(cx1 + 400, W), min(cy1 + 400, H)
    big = [i for i in np.unique(lab[oy0:oy1, ox0:ox1]).tolist() if i and max(w[i], h[i]) > BIG and i not in strokes]
    odist = cv2.distanceTransform((~np.isin(lab, big)).astype(np.uint8), cv2.DIST_L2, 5) if big else None
    m = 60
    keep = list(strokes)
    for mem in groups.values():
        cand = [i for i in mem if cx0 - m <= x[i] + w[i] / 2 <= cx1 + m and cy0 - m <= y[i] + h[i] / 2 <= cy1 + m]
        if not cand: continue
        gx0 = min(x[i] for i in mem); gx1 = max(x[i] + w[i] for i in mem)
        n_in = sum(inside(hull, i, st) for i in mem)
        out_of_box = gx0 < cx0 - 5 or gx1 > cx1 + 5
        if (len(mem) >= 3 and out_of_box and n_in < 0.5 * len(mem)) or (len(mem) >= 5 and n_in < 0.5 * len(mem)):
            continue  # a line of text
        for i in cand:
            sl = (slice(y[i], y[i] + h[i]), slice(x[i], x[i] + w[i]))
            pix = lab[sl] == i
            near = dist[sl][pix].min()
            if not (cx0 <= x[i] + w[i] / 2 <= cx1 and cy0 <= y[i] + h[i] / 2 <= cy1):
                if near > NEAR_OUT: continue
                if odist is not None and odist[sl][pix].min() < near: continue
            tiny = max(w[i], h[i]) < 14 or a[i] < 60 or h[i] < 11 or (h[i] < 16 and w[i] > 1.6 * h[i])
            if tiny:
                if near <= 10 or (inside(hull, i, st) and near <= D): keep.append(i)
            elif near <= D:
                keep.append(i)
    for px, py in fig.get('keep', []):
        if lab[py, px]: keep.append(lab[py, px])
    for pt in fig.get('drop', []):
        best = None
        for i in set(keep) - set(strokes):
            d = np.hypot(x[i] + w[i] / 2 - pt[0], y[i] + h[i] / 2 - pt[1])
            if d < 70 and (best is None or d < best[0]): best = (d, i)
        if best: keep = [k for k in keep if k != best[1]]
        else: print('drop: nothing near', name, pt)
    km = np.isin(lab, keep).astype(np.uint8)
    ys, xs = np.nonzero(km)
    X0, Y0 = max(xs.min() - PAD, 0), max(ys.min() - PAD, 0)
    X1, Y1 = min(xs.max() + PAD + 1, W), min(ys.max() + PAD + 1, H)
    mk = cv2.dilate(km[Y0:Y1, X0:X1], np.ones((3, 3), np.uint8))
    o = np.clip((g[Y0:Y1, X0:X1].astype(np.float32) - 40) / (175 - 40) * 255, 0, 255)
    o[mk == 0] = 255
    cv2.imwrite(os.path.join(OUT, name + '.png'), o.astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])


def main():
    figs = json.load(open(os.path.join(HERE, 'figures.json'), encoding='utf-8'))
    names = sys.argv[1:] or list(figs)
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for page in sorted({figs[n]['page'] for n in names}):
            g = render(page, tmp)
            lab, st, groups = analyse(g)
            for n in names:
                if figs[n]['page'] == page:
                    extract(n, figs[n], g, lab, st, groups)
    print('wrote', len(names), 'figures to', OUT)


if __name__ == '__main__':
    main()

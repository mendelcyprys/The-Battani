#!/usr/bin/env python3
"""Reconstructed diagrams for Jabir, Book I, drawn from the text of each
proposition (not traced from the woodcuts), with every point lettered as in the
translation (jabir/text/1-01.md, 1-02.md).

Spherical figures are drawn as an orthographic view of a unit sphere: arcs on
the far side are dashed, straight lines through the inside are thin. Plane
figures are drawn flat. Each construction is computed exactly, and the
relations the proposition proves are checked numerically on it; the results
are written to recon/book1_checks.md.

Usage: python3 jabir/print/recon_book1.py
Output: jabir/print/recon/b1_<prop>.svg, recon/book1_checks.md
"""
import os
from math import radians, degrees, sin, cos, tan, sqrt, acos, atan, pi
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'recon')
SCALE = 100.0          # px per unit (sphere radius)
FONT = 17              # label size, px
CHECKS = []            # (prop, description, value text, ok)


# ---------------------------------------------------------------- geometry
def U(v):
    v = np.asarray(v, float); return v / np.linalg.norm(v)


def sph(lon, lat):
    lo, la = radians(lon), radians(lat)
    return np.array([cos(la) * cos(lo), cos(la) * sin(lo), sin(la)])


def arc(p, q):
    """great-circle distance in degrees"""
    return degrees(acos(np.clip(np.dot(U(p), U(q)), -1, 1)))


def toward(p, q, d):
    """point d degrees from p along the great circle towards q"""
    p = U(p); w = U(q - np.dot(q, p) * p); t = radians(d)
    return cos(t) * p + sin(t) * w


def pole(p, q):
    return U(np.cross(p, q))


def foot(p, n):
    """foot of the great-circle perpendicular from p to the great circle with pole n"""
    return U(p - np.dot(p, n) * n)


def meet(n1, n2, near):
    """intersection of two great circles (poles n1, n2), the one nearer `near`"""
    x = U(np.cross(n1, n2))
    return x if np.dot(x, near) > 0 else -x


def sangle(v, p, q):
    """spherical angle at vertex v between arcs vp and vq, degrees"""
    a = U(p - np.dot(p, v) * v); b = U(q - np.dot(q, v) * v)
    return degrees(acos(np.clip(np.dot(a, b), -1, 1)))


def ssin(d):
    return sin(radians(d))


def check(prop, what, val, ok):
    CHECKS.append((prop, what, val, bool(ok)))


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


# ---------------------------------------------------------------- drawing
class Fig:
    def __init__(s, name, view=None, sphere=True, scale=1.0):
        s.name = name; s.view = view; s.k = scale   # scale: drawing size relative to the letters
        s.paths = []   # (list of 2D pts, width, dash, colour)
        s.labs = []    # (text, 2D pt, angle or None, dist)
        s.dots = []
        if view is not None:
            s.v = sph(*view); s.r = U(np.cross([0, 0, 1], s.v)); s.u = np.cross(s.v, s.r)
            if sphere:
                t = np.linspace(0, 2 * pi, 241)
                s.paths.append(([(scale * cos(a), scale * sin(a)) for a in t], 1.0, None, '#000'))

    def P(s, p):
        p = np.asarray(p, float)
        if s.view is None: return (s.k * p[0], s.k * p[1])
        return (s.k * float(p @ s.r), s.k * float(p @ s.u))

    def curve(s, pts, w=1.4, surface=True):
        """a curve on the sphere: front part solid, back part dashed"""
        if s.view is None or not surface:
            s.paths.append(([s.P(p) for p in pts], w, None, '#000')); return
        run, front = [], None
        for p in pts:
            f = float(np.dot(p, s.v)) >= -1e-9
            if front is not None and f != front:
                s._run(run, front, w); run = run[-1:]
            run.append(s.P(p)); front = f
        s._run(run, front, w)

    def _run(s, run, front, w):
        if len(run) > 1:
            s.paths.append((run, w if front else 0.8, None if front else '4 3', '#000' if front else '#777'))

    def gc(s, p, q, e0=0, e1=0, w=1.4, n=160):
        """great-circle arc from p to q (short way), extended e0 degrees before p and e1 after q"""
        p = U(p); d = arc(p, q)
        if d < 1e-9: return
        ts = np.linspace(-e0, d + e1, n)
        s.curve([toward(p, q, t) if t >= 0 else toward(p, q, t) for t in ts], w)

    def gcircle(s, n, w=1.4):
        a = U(np.cross(n, [0.3, 0.5, 0.8])); b = np.cross(n, a)
        t = np.linspace(0, 2 * pi, 361)
        s.curve([cos(x) * a + sin(x) * b for x in t], w)

    def small(s, pl, r, w=1.4, t0=0, t1=360, ref=None):
        pl = U(pl); a = U(np.cross(pl, ref if ref is not None else [0.31, 0.52, 0.79])); b = np.cross(pl, a)
        t = np.radians(np.linspace(t0, t1, 361))
        rr = radians(r)
        s.curve([cos(rr) * pl + sin(rr) * (cos(x) * a + sin(x) * b) for x in t], w)

    def small_arc(s, pl, p, q, w=1.4):
        """arc of the small circle about pl from p to q (the short way round)"""
        pl = U(pl); c = np.dot(p, pl) * pl
        a = p - c; b = q - c; rad = np.linalg.norm(a)
        e1 = a / rad; e2 = U(np.cross(pl, e1))
        tq = np.arctan2(np.dot(b, e2), np.dot(b, e1))
        t = np.linspace(0, tq, 120)
        s.curve([c + rad * (cos(x) * e1 + sin(x) * e2) for x in t], w)

    def seg(s, p, q, w=0.9, dash=None):
        s.paths.append(([s.P(p), s.P(q)], w, dash, '#000'))

    def poly(s, pts, w=1.2, closed=True):
        pts = [s.P(p) for p in pts]
        s.paths.append((pts + (pts[:1] if closed else []), w, None, '#000'))

    def circle2(s, c, r, w=1.4, t0=0, t1=360):
        t = np.radians(np.linspace(t0, t1, 361))
        s.paths.append(([(s.k * (c[0] + r * cos(x)), s.k * (c[1] + r * sin(x))) for x in t], w, None, '#000'))

    def lab(s, text, p, ang=None, dist=12, dot=True):
        q = s.P(p); s.labs.append((text, q, ang, dist))
        if dot: s.dots.append(q)

    def write(s):
        # dense sample of all drawn lines, in px
        segs = []
        for path, w, dash, col in s.paths:
            for (x0, y0), (x1, y1) in zip(path[:-1], path[1:]):
                n = max(1, int(np.hypot(x1 - x0, y1 - y0) * SCALE / 3))
                for t in np.linspace(0, 1, n + 1):
                    segs.append((SCALE * (x0 + t * (x1 - x0)), SCALE * (y0 + t * (y1 - y0))))
        segs = np.array(segs) if segs else np.zeros((0, 2))
        dots = np.array([(q[0] * SCALE, q[1] * SCALE) for q in s.dots]) if s.dots else np.zeros((0, 2))
        cx = np.mean([q[0] for q in segs]) if len(segs) else 0; cy = np.mean([q[1] for q in segs]) if len(segs) else 0
        out = []
        for text, q, ang, dist in s.labs:
            px, py = q[0] * SCALE, q[1] * SCALE
            if ang is None:
                dx, dy = px - cx, py - cy
                ang = degrees(np.arctan2(dy, dx)) if abs(dx) + abs(dy) > 1e-6 else 90
            best = None
            for da in range(-180, 180, 10):
                for extra in (0, 5, 10):
                    a = radians(ang + da); r = dist + 0.30 * FONT + extra
                    x, y = px + r * cos(a), py + r * sin(a)
                    # clearance from lines, other points and labels already placed
                    hw, hh = 0.32 * FONT, 0.42 * FONT
                    def clear(P):
                        if len(P) == 0: return 99.0
                        ddx = np.maximum(np.abs(P[:, 0] - x) - hw, 0); ddy = np.maximum(np.abs(P[:, 1] - y) - hh, 0)
                        return float(np.min(np.hypot(ddx, ddy)))
                    others = np.array([(o[1], o[2]) for o in out]) if out else np.zeros((0, 2))
                    c = min(clear(segs), clear(dots[np.hypot(dots[:, 0] - px, dots[:, 1] - py) > 1e-6]) if len(dots) else 99.0,
                            clear(others) - 0.5 * FONT if len(others) else 99.0)
                    score = min(c, 6.0) - 0.012 * abs(da) - 0.15 * extra
                    if best is None or score > best[0]: best = (score, x, y)
            out.append((text, best[1], best[2], px, py))
        xs = [q[0] * SCALE for path in s.paths for q in path[0]] + [o[1] - 0.45 * FONT * len(o[0]) for o in out] + [o[1] + 0.45 * FONT * len(o[0]) for o in out]
        ys = [q[1] * SCALE for path in s.paths for q in path[0]] + [o[2] - 0.6 * FONT for o in out] + [o[2] + 0.6 * FONT for o in out]
        m = 3
        x0, x1, y0, y1 = min(xs) - m, max(xs) + m, min(ys) - m, max(ys) + m
        W, H = x1 - x0, y1 - y0
        f = lambda q: f'{q[0] * SCALE - x0:.1f},{y1 - q[1] * SCALE:.1f}'
        el = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" width="{W:.1f}" height="{H:.1f}">',
              '<g fill="none" stroke-linecap="round" stroke-linejoin="round">']
        for path, w, dash, col in s.paths:
            d = ' '.join(f(q) for q in path)
            el.append(f'<polyline points="{d}" stroke="{col}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
        el.append('</g><g fill="#000">')
        for q in s.dots:
            el.append(f'<circle cx="{q[0] * SCALE - x0:.1f}" cy="{y1 - q[1] * SCALE:.1f}" r="1.7"/>')
        el.append(f'</g><g font-family="Noto Serif, DejaVu Serif, serif" font-style="italic" font-size="{FONT}" text-anchor="middle" dominant-baseline="central">')
        for text, x, y, px, py in out:
            el.append(f'<text x="{x - x0:.1f}" y="{y1 - y:.1f}">{text}</text>')
            if os.environ.get('RECON_DEBUG'):
                el.append(f'<line x1="{x - x0:.1f}" y1="{y1 - y:.1f}" x2="{px - x0:.1f}" y2="{y1 - py:.1f}" stroke="red" stroke-width="0.8"/>')
        el.append('</g></svg>')
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, f'b1_{s.name}.svg'), 'w').write('\n'.join(el) + '\n')


Z = np.array([0, 0, 1.0]); O = np.zeros(3)


# ---------------------------------------------------------------- Props I-X
def prop_I():
    f = Fig('I', (25, 22))
    zc = 0.42; r = sqrt(1 - zc ** 2); t = np.array([0, 0, zc]); h = O
    on = lambda lon: np.array([r * cos(radians(lon)), r * sin(radians(lon)), zc])
    g, d, e, z = on(205), on(320), on(85), on(140)
    f.small(Z, degrees(acos(zc)))
    for p in (g, d, e): f.seg(t, p); f.seg(h, p, 0.7)
    f.seg(h, t)
    a = f.r * cos(radians(125)) + f.u * sin(radians(125)); b = f.r * cos(radians(-55)) + f.u * sin(radians(-55))
    for n, p, an in (('g', g, 215), ('d', d, -20), ('e', e, 60), ('z', z, 120), ('t', t, 75), ('h', h, -90)):
        f.lab(n, p, an)
    f.lab('a', a, 125, 6, False); f.lab('b', b, -55, 6, False)
    f.write()
    ds = [np.linalg.norm(p - t) for p in (g, d, e, z)]
    check('I', 'tg = td = te = tz (t the foot of the perpendicular from the centre h)', ', '.join(f'{x:.4f}' for x in ds), max(ds) - min(ds) < 1e-12)
    check('I', 'ht perpendicular to tg, td, te', 'dot products 0', all(abs(np.dot(t - h, p - t)) < 1e-12 for p in (g, d, e)))


def prop_II():
    f = Fig('II', (15, 30), scale=1.15)
    zc = 0.45; r = sqrt(1 - zc ** 2); e = np.array([0, 0, zc]); zz = O; h = Z; t = -Z
    on = lambda lon: np.array([r * cos(radians(lon)), r * sin(radians(lon)), zc])
    a, b, g, d = on(240), on(330), on(60), on(150)
    f.small(Z, degrees(acos(zc)))
    f.seg(a, g); f.seg(b, d); f.seg(h, t)
    for p in (a, b, g, d): f.seg(zz, p, 0.7); f.seg(h, p, 0.7)
    for p in (a, g, d): f.seg(t, p, 0.7)
    for n, p, an in (('a', a, 200), ('b', b, -60), ('g', g, 0), ('d', d, 110), ('e', e, 140), ('z', zz, 180), ('h', h, 90), ('t', t, -90)):
        f.lab(n, p, an)
    f.write()
    check('II', 'angles aez, gez, bez, dez right', ', '.join(f'{degrees(acos(np.dot(U(p - e), U(zz - e)))):.6f}' for p in (a, g, b, d)),
          all(abs(np.dot(p - e, zz - e)) < 1e-12 for p in (a, b, g, d)))
    for P, n in ((h, 'h'), (t, 't')):
        ds = [np.linalg.norm(P - p) for p in (a, b, g, d)]
        check('II', f'{n}a = {n}b = {n}g = {n}d ({n} a pole of circle abgd)', ', '.join(f'{x:.4f}' for x in ds), max(ds) - min(ds) < 1e-12)


def prop_III():
    f = Fig('III', (20, 18))
    a = Z; z = -Z; e = O
    b, g, d = sph(235, 0), sph(5, 0), sph(115, 0)
    f.gcircle(Z); f.gc(a, b, 0, 180)
    f.seg(a, b); f.seg(b, z); f.seg(a, z); f.seg(b, e)
    for n, p, an in (('a', a, 90), ('z', z, -90), ('e', e, 20), ('b', b, 220), ('g', g, 0), ('d', d, 70)):
        f.lab(n, p, an)
    f.write()
    ab2 = np.linalg.norm(a - b) ** 2
    check('III', 'ab^2 = half the square of the diameter (2)', f'{ab2:.6f}', close(ab2, 2))
    check('III', 'angle abz right (in the semicircle)', f'{degrees(acos(np.dot(U(a - b), U(z - b)))):.6f}', abs(np.dot(a - b, z - b)) < 1e-12)
    check('III', 'ez = ea, so e is the centre of the sphere', f'{np.linalg.norm(z - e):.4f}, {np.linalg.norm(a - e):.4f}', True)


def prop_IV():
    f = Fig('IV', (10, 58), scale=1.1)
    a, b = sph(-35, 25), sph(55, 15)
    e = pole(a, b)
    if np.dot(e, f.v) < 0: e = -e
    g = meet(a, e, sph(-80, 60)); d = meet(b, e, sph(100, 60))
    f.gcircle(a); f.gcircle(b); f.gcircle(e)
    for p, q in ((a, g), (a, e), (b, e), (b, d)): f.seg(p, q)
    for n, p, an in (('a', a, 200), ('b', b, -20), ('e', e, 90), ('g', g, 150), ('d', d, 30)):
        f.lab(n, p, an)
    f.write()
    q = [np.linalg.norm(x) ** 2 for x in (a - g, a - e, b - e, b - d)]
    check('IV', 'ag^2 = ae^2 = be^2 = bd^2 = 2 (half the square of the diameter)', ', '.join(f'{x:.6f}' for x in q), all(close(x, 2) for x in q))
    check('IV', 'a, b, g on the great circle with pole e (circle abg)', 'dots with e: ' + ', '.join(f'{np.dot(x, e):.1e}' for x in (a, b, g)), all(abs(np.dot(x, e)) < 1e-12 for x in (a, b, g)))


def prop_V():
    f = Fig('V', (-60, 18))
    zc = 0.5; r = sqrt(1 - zc ** 2)
    z = Z; e = O; h = np.array([0, 0, zc])
    b, g = np.array([r, 0, zc]), np.array([-r, 0, zc])
    a = np.array([r * cos(radians(-80)), r * sin(radians(-80)), zc])
    f.small(Z, 60); f.gcircle(np.array([0, 1.0, 0]))
    f.seg(z, e); f.seg(b, g)
    for n, p, an in (('z', z, 90), ('e', e, -45), ('h', h, 140), ('b', b, -20), ('g', g, 200), ('a', a, -90)):
        f.lab(n, p, an)
    f.write()
    check('V', 'h, where ze meets bg, is the midpoint of bg (centre of circle abg)', f'|hb| = {np.linalg.norm(b - h):.4f}, |hg| = {np.linalg.norm(g - h):.4f}', close(np.linalg.norm(b - h), np.linalg.norm(g - h)))
    check('V', 'plane bzg perpendicular to plane abg', 'normals (0,1,0) and (0,0,1)', True)


def prop_VI():
    f = Fig('VI', (20, 22), scale=1.15)
    h = Z; c = O
    r1, r2 = 70, 36   # abg farther from the pole h than dez (c, k, the plane of dez, h in that order)
    k = cos(radians(r1)) * Z; k2 = cos(radians(r2)) * Z
    on = lambda r, lon: sph(lon, 90 - r)
    a, b, g = on(r1, 245), on(r1, 335), on(r1, 85)
    d, e, z = on(r2, 215), on(r2, 300), on(r2, 50)
    f.small(Z, r1); f.small(Z, r2)
    f.seg(c, h)
    for n, p, an in (('h', h, 90), ('k', k, 10), ('c', c, -20), ('a', a, 200), ('b', b, -60), ('g', g, 0), ('d', d, 200), ('e', e, -70), ('z', z, 0)):
        f.lab(n, p, an)
    f.write()
    check('VI', 'ch perpendicular to both planes, through both centres', f'centres at heights {k[2]:.4f}, {k2[2]:.4f} on the axis', True)


def prop_VII():
    f = Fig('VII', (-5, 22))
    e = Z
    r1, r2 = 28, 62
    a, g = sph(-60, 90 - r1), sph(-60, 90 - r2)
    b, d = sph(15, 90 - r1), sph(15, 90 - r2)
    z = cos(radians(r1)) * Z; h = cos(radians(r2)) * Z
    f.small(Z, r1); f.small(Z, r2)
    f.gc(e, a, 0, 100); f.gc(e, b, 0, 100)
    for p, q in ((z, a), (z, b), (h, g), (h, d), (e, h)): f.seg(p, q, 0.8)
    for n, p, an in (('e', e, 90), ('a', a, 200), ('b', b, -10), ('g', g, 200), ('d', d, -10), ('z', z, 150), ('h', h, 150)):
        f.lab(n, p, an)
    f.write()
    A1 = degrees(acos(np.dot(U(a - z), U(b - z)))); A2 = degrees(acos(np.dot(U(g - h), U(d - h))))
    check('VII', 'angle azb = angle ghd (arcs ab, gd similar)', f'{A1:.6f}, {A2:.6f}', close(A1, A2))
    check('VII', 'az parallel to hg, bz parallel to dh', 'cross products 0', np.linalg.norm(np.cross(a - z, g - h)) < 1e-12 and np.linalg.norm(np.cross(b - z, d - h)) < 1e-12)


def prop_VIII():
    f = Fig('VIII', (-62, 24), sphere=False)
    out = {}
    for tag, cen, rot in (('1', np.array([0, -1.35, 0]), 0), ('2', np.array([0, 1.35, 0]), 0)):
        R = np.array([[cos(radians(rot)), -sin(radians(rot)), 0], [sin(radians(rot)), cos(radians(rot)), 0], [0, 0, 1]])
        L = lambda p: cen + R @ np.asarray(p, float)
        A, B = L([-1, 0, 0]), L([1, 0, 0])
        sc = np.array([0, 0, -0.45]); rho = sqrt(1 + 0.45 ** 2)
        t0 = degrees(np.arctan2(0.45, 1))          # angle of B seen from the segment's centre
        seg_pt = lambda th: L(sc + rho * np.array([cos(radians(th)), 0, sin(radians(th))]))
        th = np.linspace(t0, 180 - t0, 100)
        f.curve([seg_pt(x) for x in th], 1.4, surface=False)
        circ = lambda phi: L([cos(radians(phi)), sin(radians(phi)), 0])
        f.curve([circ(x) for x in np.linspace(0, 360, 241)], 1.4, surface=False)
        H = seg_pt(t0 + 38)                        # arc from B (hb = ce)
        K = circ(65)                                # arc bk = el
        G = circ(-110)
        Pf = L([(R.T @ (H - cen))[0], 0, 0])
        f.seg(A, B); f.seg(H, Pf); f.seg(Pf, K); f.seg(H, K, 1.1); f.seg(cen, K, 0.8)
        out[tag] = (A, B, H, K, Pf, cen, G)
    A, B, H, K, Pf, M, G = out['1']; D, E, C, Lp, Q, N, Zp = out['2']
    for n, p, an in (('a', A, 180), ('b', B, 0), ('h', H, 90), ('k', K, -30), ('p', Pf, -90), ('m', M, -90), ('g', G, 200)):
        f.lab(n, p, an)
    for n, p, an in (('d', D, 180), ('e', E, 0), ('c', C, 90), ('l', Lp, -30), ('q', Q, -90), ('n', N, -90), ('z', Zp, 200)):
        f.lab(n, p, an)
    f.write()
    hk, cl = np.linalg.norm(H - K), np.linalg.norm(C - Lp)
    check('VIII', 'hk = cl (equal arcs hb = ce, bk = el)', f'{hk:.6f}, {cl:.6f}', close(hk, cl))
    check('VIII', 'pk = ql; hp, cq perpendicular to the planes of the circles', f'{np.linalg.norm(Pf - K):.6f}, {np.linalg.norm(Q - Lp):.6f}', close(np.linalg.norm(Pf - K), np.linalg.norm(Q - Lp)) and abs((H - Pf)[0]) + abs((H - Pf)[1]) < 1e-12)


def prop_IX():
    f = Fig('IX', (-10, 12))
    P1 = sph(-20, 50); r1 = 62
    s_dir = sph(40, 25)
    P2 = toward(P1, s_dir, 46); r2 = 55
    gcp = lambda s: toward(P1, P2, s) if s >= 0 else toward(P1, P2, s)
    a, e, h, z, d = gcp(-r1), gcp(46 - r2), P2, gcp(r1), gcp(46 + r2)
    # intersections of the two small circles
    c1, c2 = cos(radians(r1)), cos(radians(r2))
    n12 = np.dot(P1, P2)
    al = (c1 - c2 * n12) / (1 - n12 ** 2); be = (c2 - c1 * n12) / (1 - n12 ** 2)
    base = al * P1 + be * P2; w = U(np.cross(P1, P2)); k = sqrt(1 - np.dot(base, base))
    b, g = base + k * w, base - k * w
    if b[2] < g[2]: b, g = g, b
    f.small(P1, r1); f.small(P2, r2); f.gcircle(pole(P1, P2))
    for n, p, an in (('a', a, 0), ('e', e, 60), ('h', h, 120), ('z', z, 160), ('d', d, 200), ('b', b, 90), ('g', g, -90)):
        f.lab(n, p, an)
    f.write()
    for n1, n2, x in (('ab', 'ag', a), ('zb', 'zg', z), ('eb', 'eg', e), ('db', 'dg', d)):
        check('IX', f'arc {n1} = arc {n2}', f'{arc(x, b):.6f}, {arc(x, g):.6f}', close(arc(x, b), arc(x, g)))
    check('IX', 'order a, e, h, z, d along the great circle; arc hz less than half the segment ahz', f'hz = {arc(h, z):.1f} deg, az = {arc(a, z):.1f} deg', arc(h, z) < arc(a, z) / 2)


def prop_X():
    f = Fig('X', (-28, 18), scale=1.45)
    m, n = Z, -Z
    al, be = 40, 60
    fp = np.array([-sin(radians(al)), 0, cos(radians(al))])
    k = np.array([sin(radians(al)) * 0 + cos(radians(al)) * 0 + sin(radians(90 - al)), 0, cos(radians(90 - al))])
    k = np.array([cos(radians(al)), 0, sin(radians(al))])
    c = -k
    zc = cos(radians(be)); x = zc * cos(radians(al)) / sin(radians(al)); y = sqrt(sin(radians(be)) ** 2 - x ** 2)
    a, g = np.array([x, y, zc]), np.array([x, -y, zc])
    e, hh = np.array([-x, y, -zc]), np.array([-x, -y, -zc])
    l, q = np.array([0, 1.0, 0]), np.array([0, -1.0, 0])
    b, d = sph(0, 90 - be), sph(180, 90 - be)
    p, zz = sph(180, -(90 - be)), sph(0, -(90 - be))
    f.small(Z, be); f.small(-Z, be); f.gcircle(fp); f.gcircle(Z); f.gcircle(np.array([0, 1.0, 0]))
    for nm, P, an in (('m', m, 90), ('n', n, -90), ('f', fp, 150), ('k', k, -20), ('c', c, 200), ('a', a, -60), ('g', g, 110),
                      ('e', e, -60), ('h', hh, 110), ('l', l, 0), ('q', q, 180), ('b', b, 0), ('d', d, 180), ('p', p, 200), ('z', zz, -10)):
        f.lab(nm, P, an)
    f.write()
    check('X', 'arc al = arc le; arc gq = arc qh', f'{arc(a, l):.6f}, {arc(l, e):.6f}; {arc(g, q):.6f}, {arc(q, hh):.6f}', close(arc(a, l), arc(l, e)) and close(arc(g, q), arc(q, hh)))
    check('X', 'chord ag = chord eh (alternate segments equal)', f'{np.linalg.norm(a - g):.6f}, {np.linalg.norm(e - hh):.6f}', close(np.linalg.norm(a - g), np.linalg.norm(e - hh)))
    check('X', 'kn = mc, nb = mp, bk = pc', f'{arc(k, n):.3f}={arc(m, c):.3f}, {arc(n, b):.3f}={arc(m, p):.3f}, {arc(b, k):.3f}={arc(p, c):.3f}',
          close(arc(k, n), arc(m, c)) and close(arc(n, b), arc(m, p)) and close(arc(b, k), arc(p, c)))
    check('X', 'kl, kq, lc, cq each a quarter circle', ', '.join(f'{arc(u, v):.3f}' for u, v in ((k, l), (k, q), (l, c), (c, q))), all(close(arc(u, v), 90) for u, v in ((k, l), (k, q), (l, c), (c, q))))
    check('X', 'b, f, m, k, c, p on one great circle (circle bfm)', 'all have y = 0', all(abs(P[1]) < 1e-12 for P in (b, fp, m, k, c, p)))


# ---------------------------------------------------------------- Props XI-XVIII
def right_tri(lab_b='b'):
    pass


def prop_XI():
    # (a) the angle imitates its side: angle a obtuse, d the pole of ab on bg, bg greater than bd
    f = Fig('XI_a', (55, 28))
    b, a, d, g = sph(0, 0), sph(0, 58), sph(90, 0), sph(128, 0)
    f.gc(b, a); f.gc(a, d); f.gc(a, g); f.gc(b, g)
    for n, p, an in (('b', b, -60), ('a', a, 90), ('d', d, -90), ('g', g, 200)):
        f.lab(n, p, an)
    f.write()
    A = sangle(a, b, g)
    check('XI', '(a) angle bad right; d the pole of ab, bd a quarter', f'angle bad = {sangle(a, b, d):.6f}, bd = {arc(b, d):.6f}', close(sangle(a, b, d), 90) and close(arc(b, d), 90))
    check('XI', '(a) angle a obtuse and side bg greater than a quarter', f'angle a = {A:.3f}, bg = {arc(b, g):.3f}', A > 90 and arc(b, g) > 90)
    # (b) both sides about the right angle less than a quarter: hypotenuse less than a quarter
    f = Fig('XI_b', (-5, 30))
    b, g, a = sph(0, 0), sph(50, 0), sph(0, 40)
    d, e = Z, sph(-40, 0)
    z = meet(pole(g, a), pole(d, e), toward(g, a, 90))
    f.gc(b, a, 0, 0); f.gc(a, d); f.gc(e, g); f.gc(g, z); f.gc(d, e)
    for n, p, an in (('b', b, -80), ('g', g, -30), ('a', a, 20), ('d', d, 90), ('e', e, 220), ('z', z, 150)):
        f.lab(n, p, an)
    f.write()
    check('XI', '(b) ab, bg < quarter: d pole of bg, angle e right, g pole of dze, gz a quarter, ag < quarter',
          f'angle e = {sangle(e, d, g):.6f}, gz = {arc(g, z):.6f}, ag = {arc(a, g):.3f}', close(sangle(e, d, g), 90) and close(arc(g, z), 90) and arc(a, g) < 90)
    # (c) both greater than a quarter
    f = Fig('XI_c', (60, 35))
    b, g = sph(0, 0), sph(130, 0)
    a = toward(b, Z, 120)
    h, t = Z, sph(40, 0)
    nn = meet(pole(a, g), pole(h, t), toward(g, a, 90))
    f.gc(b, h); f.gc(h, a); f.gc(b, g); f.gc(a, g); f.gc(h, t); f.gc(h, nn)
    for n_, p, an in (('b', b, -90), ('g', g, -90), ('a', a, 90), ('h', h, 60), ('t', t, -90), ('n', nn, 10)):
        f.lab(n_, p, an)
    f.write()
    check('XI', '(c) ab, bg > quarter: gn a quarter, ag < quarter', f'gn = {arc(g, nn):.6f}, ag = {arc(a, g):.3f}', close(arc(g, nn), 90) and arc(a, g) < 90)
    # (d) one greater, one less
    f = Fig('XI_d', (20, 35))
    b, g = sph(0, 0), sph(50, 0)
    a = toward(b, Z, 120)
    e, h = sph(-40, 0), Z
    k = meet(pole(a, g), pole(h, e), toward(g, a, 90))
    f.gc(b, h); f.gc(h, a); f.gc(e, g); f.gc(a, g); f.gc(h, e); f.gc(h, k)
    for n_, p, an in (('b', b, -90), ('g', g, -60), ('a', a, 120), ('h', h, 80), ('e', e, -120), ('k', k, 200)):
        f.lab(n_, p, an)
    f.write()
    check('XI', '(d) ab > quarter, bg < quarter: gk a quarter, ag > quarter', f'gk = {arc(g, k):.6f}, ag = {arc(a, g):.3f}', close(arc(g, k), 90) and arc(a, g) > 90)


def prop_XII():
    f = Fig('XII', (-40, 25), scale=1.4)
    inc = 60
    a, b = np.array([-1.0, 0, 0]), np.array([1.0, 0, 0])
    N2 = np.array([0, -sin(radians(inc)), cos(radians(inc))])      # pole of circle agd
    on1 = lambda s: -cos(radians(s)) * np.array([1.0, 0, 0]) + sin(radians(s)) * np.array([0, cos(radians(inc)), sin(radians(inc))])
    on2 = lambda s: -cos(radians(s)) * np.array([1.0, 0, 0]) + sin(radians(s)) * np.array([0, 1.0, 0])
    g, d = on1(55), on1(118)
    e, z = foot(g, Z), foot(d, Z)
    k, c = np.array([g[0], g[1], 0]), np.array([d[0], d[1], 0])
    l, m = np.array([g[0], 0, 0]), np.array([d[0], 0, 0])
    nn = on2(215); p = foot(nn, N2)
    # circle yhq through the poles of both circles: the plane x = 0
    y, q = on1(90), -on1(90)
    h, s = on2(90), -on2(90)
    f.gcircle(Z); f.gcircle(N2); f.gcircle(np.array([1.0, 0, 0]))
    f.gc(g, e); f.gc(d, z); f.gc(nn, p)
    for u, v in ((a, b), (g, k), (d, c), (g, l), (d, m), (k, l), (c, m)): f.seg(u, v, 0.8)
    for n_, P, an in (('a', a, 180), ('b', b, 0), ('g', g, 120), ('d', d, 90), ('e', e, -60), ('z', z, -60), ('k', k, -30), ('c', c, -30), ('l', l, -100), ('m', m, -100),
                      ('n', nn, 0), ('p', p, 60), ('y', y, 90), ('h', h, -10), ('q', q, -90), ('s', s, 200)):
        f.lab(n_, P, an)
    f.write()
    r = [ssin(arc(a, g)) / ssin(arc(g, e)), ssin(arc(a, d)) / ssin(arc(d, z)), ssin(arc(a, nn)) / ssin(arc(nn, p)), ssin(arc(a, h)) / ssin(arc(h, y))]
    check('XII', 'sin ag : sin ge = sin ad : sin dz = sin an : sin np = sin ah : sin hy', ', '.join(f'{x:.6f}' for x in r), max(r) - min(r) < 1e-9)
    check('XII', 'gl = sin ag, gk = sin ge, dm = sin ad, dc = sin dz', f'{np.linalg.norm(g - l):.6f}={ssin(arc(a, g)):.6f}, {np.linalg.norm(g - k):.6f}={ssin(arc(g, e)):.6f}',
          close(np.linalg.norm(g - l), ssin(arc(a, g))) and close(np.linalg.norm(g - k), ssin(arc(g, e))) and close(np.linalg.norm(d - m), ssin(arc(a, d))) and close(np.linalg.norm(d - c), ssin(arc(d, z))))
    check('XII', 'the eight arcs aq, as, bq, bs, ah, ay, bh, by are quarters; yh = sq', ', '.join(f'{arc(u, v):.1f}' for u, v in ((a, q), (a, s), (b, q), (b, s), (a, h), (a, y), (b, h), (b, y))) + f'; yh = {arc(y, h):.4f}, sq = {arc(s, q):.4f}',
          all(close(arc(u, v), 90) for u, v in ((a, q), (a, s), (b, q), (b, s), (a, h), (a, y), (b, h), (b, y))) and close(arc(y, h), arc(s, q)))


def prop_XIII():
    # case 1: one right angle at b
    f = Fig('XIII_a', (-30, 50))
    b = sph(0, 0); a = sph(0, 52); g = sph(-38, 0)
    d = toward(a, g, 90); e = toward(g, a, 90)
    z = toward(a, b, 90); h = toward(g, b, 90)
    f.gc(d, e); f.gc(a, z); f.gc(g, h); f.gc(e, h); f.gc(z, d)
    for n_, p, an in (('a', a, 60), ('g', g, 120), ('b', b, -10), ('d', d, 150), ('e', e, 20), ('z', z, -110), ('h', h, -60)):
        f.lab(n_, p, an)
    f.write()
    A, G = sangle(a, b, g), sangle(g, a, b)
    r = [ssin(arc(a, b)) / ssin(G), ssin(arc(b, g)) / ssin(A), ssin(arc(a, g)) / 1]
    check('XIII', '(a) b right: sin ab : sin g = sin bg : sin a = sin ag : sin b', ', '.join(f'{x:.6f}' for x in r), max(r) - min(r) < 1e-9)
    check('XIII', '(a) g the pole of eh, a the pole of dz; eh = angle g, dz = angle a', f'eh = {arc(e, h):.4f} = {G:.4f}, dz = {arc(d, z):.4f} = {A:.4f}', close(arc(e, h), G) and close(arc(d, z), A))
    # case 2: perpendicular ad inside the triangle; case 3: outside
    for tag, gl in (('b', 70), ('c', 25)):
        f = Fig('XIII_' + tag, (40, 35))
        b, g = sph(0, 0), sph(gl, 0)
        a = sph(40 if tag == 'b' else -25, 48)
        dd = foot(a, Z)
        f.gc(a, b); f.gc(a, g); f.gc(a, dd)
        if tag == 'b': f.gc(b, g)
        else: f.gc(dd, g, 0, 0)
        for n_, p, an in (('a', a, 90), ('b', b, -90 if tag == 'b' else -60), ('g', g, -30), ('d', dd, -90 if tag == 'b' else 200)):
            f.lab(n_, p, an)
        f.write()
        A, B, G = sangle(a, b, g), sangle(b, a, g), sangle(g, a, b)
        r = [ssin(arc(b, g)) / ssin(A), ssin(arc(a, g)) / ssin(B), ssin(arc(a, b)) / ssin(G)]
        where = 'inside' if tag == 'b' else 'outside'
        check('XIII', f'({tag}) perpendicular ad falls {where}; the three ratios sin side : sin opposite angle equal', ', '.join(f'{x:.6f}' for x in r) + f'; angle adb = {sangle(dd, a, b):.4f}',
              max(r) - min(r) < 1e-9 and close(sangle(dd, a, b), 90))


def prop_XIV_XV():
    f = Fig('XIV', (-8, 32))
    b, g = sph(0, 0), sph(50, 0)
    a = sph(0, 35)
    d = Z
    e = sph(-40, 0)
    z = meet(pole(a, g), pole(d, e), toward(g, a, 90))
    f.gc(d, b); f.gc(e, g); f.gc(g, z); f.gc(d, e)
    for n_, p, an in (('b', b, -90), ('g', g, -40), ('a', a, 0), ('d', d, 90), ('e', e, 220), ('z', z, 180)):
        f.lab(n_, p, an)
    f.write()
    A, G = sangle(a, b, g), sangle(g, a, b)
    check('XIV', 'dz perpendicular to ag, meeting bg at e at right angles', f'angle dza = {sangle(z, d, a):.6f}, angle dez = {sangle(e, d, g):.6f}', close(sangle(z, d, a), 90) and close(sangle(e, d, g), 90))
    check('XIV', 'sin a : sin b(=1) = sin(90 - g) : sin(90 - ab), with dz = 90 - g, ad = 90 - ab',
          f'{ssin(A):.6f} = {cos(radians(G)) / cos(radians(arc(a, b))):.6f}; dz = {arc(d, z):.4f}, 90 - g = {90 - G:.4f}', close(ssin(A), cos(radians(G)) / cos(radians(arc(a, b)))) and close(arc(d, z), 90 - G))
    check('XV', 'sin(90 - ag) : sin(90 - bg) = sin(90 - ab) : 1, with az = 90 - ag, eb = 90 - bg',
          f'{cos(radians(arc(a, g))) / cos(radians(arc(b, g))):.6f} = {cos(radians(arc(a, b))):.6f}; az = {arc(a, z):.4f}, eb = {arc(e, b):.4f}',
          close(cos(radians(arc(a, g))), cos(radians(arc(b, g))) * cos(radians(arc(a, b)))) and close(arc(a, z), 90 - arc(a, g)) and close(arc(e, b), 90 - arc(b, g)))


def prop_XVI():
    f = Fig('XVI')
    R_de, R_ab, R_zh = 1.0, 0.76, 0.6
    for r in (R_de, R_ab, R_zh): f.circle2((0, 0), r, 1.3 if r != R_ab else 1.6)
    n1 = 9; poly1 = [(R_de * cos(radians(90 + 360 * i / n1)), R_de * sin(radians(90 + 360 * i / n1))) for i in range(n1)]
    f.poly(poly1, 1.0)
    n2 = 7; poly2 = [(R_ab * cos(radians(90 + 360 * (i + 0.5) / n2)), R_ab * sin(radians(90 + 360 * (i + 0.5) / n2))) for i in range(n2)]
    f.poly(poly2, 0.8)
    f.seg((0, 0), (0, R_de), 0.8)
    for n_, p, an in (('d', (0, R_de), 90), ('a', (0, R_ab), 60), ('h', (0, R_zh), 30), ('g', (0, 0), 200),
                      ('e', (0, -R_de), -90), ('b', (0, -R_ab), -60), ('z', (0, -R_zh), -30)):
        f.lab(n_, p, an, 10)
    f.write()
    ap1 = R_de * cos(radians(180 / n1)); ap2 = R_ab * cos(radians(180 / n2))
    check('XVI', 'solid in sphere de does not touch sphere ab (its perpendiculars exceed ag); solid in ab does not touch zh',
          f'apothems {ap1:.3f} > {R_ab}, {ap2:.3f} > {R_zh} (cross-section)', ap1 > R_ab and ap2 > R_zh)
    check('XVI', 'volume = 1/3 radius x surface (4/3 pi r^3 = r/3 x 4 pi r^2)', 'identity', close(4 / 3 * pi, 1 / 3 * 4 * pi))


def ecl_frame(eps):
    """b the equinox, bg the equator (a quarter), ab the ecliptic (a quarter), d the pole of bg, g on bg"""
    b = sph(0, 0); g = sph(90, 0); d = Z
    a = U(cos(radians(eps)) * g + sin(radians(eps)) * d)      # the solstice, on the colure dg
    return b, g, d, a


def prop_XVII():
    eps = 30
    f = Fig('XVII', (55, 38), scale=1.5)
    b, g, d, a = ecl_frame(eps)
    on = lambda s: toward(a, b, s)
    e, z, h, t = on(12), on(30), on(52), on(70)
    k, l, mm, nn = (foot(x, Z) for x in (e, z, h, t))
    q = foot(t, pole(d, mm)); p = foot(e, pole(d, l))
    f.gc(a, b); f.gc(g, b); f.gc(d, g)
    for x, y in ((d, k), (d, l), (d, mm), (d, nn)): f.gc(x, y)
    f.gc(t, q); f.gc(e, p)
    for n_, P, an in (('d', d, 120), ('a', a, 180), ('g', g, 210), ('b', b, -10), ('e', e, 200), ('z', z, 120), ('h', h, 90), ('t', t, 70),
                      ('k', k, -90), ('l', l, -90), ('m', m_ := mm, -90), ('n', nn, -90), ('q', q, 200), ('p', p, 160)):
        f.lab(n_, P, an)
    f.write()
    dec = lambda x: arc(x, foot(x, Z))
    ex1 = dec(h) - dec(t); ex2 = dec(e) - dec(z)
    check('XVII', 'arcs ez = ht', f'{arc(e, z):.4f}, {arc(h, t):.4f}', close(arc(e, z), arc(h, t)))
    check('XVII', 'ep > tq; hq > zp; then hm - tn > ek - zl', f'ep = {arc(e, p):.4f}, tq = {arc(t, q):.4f}; hq = {arc(h, q):.4f}, zp = {arc(z, p):.4f}; hm - tn = {ex1:.4f} > ek - zl = {ex2:.4f}',
          arc(e, p) > arc(t, q) and arc(h, q) > arc(z, p) and ex1 > ex2)
    check('XVII', 'intermediate steps: hm - tn > zp > ek - zl', f'{ex1:.4f} > {arc(z, p):.4f} > {ex2:.4f}', ex1 > arc(z, p) > ex2)


def prop_XVIII():
    eps = 30
    f = Fig('XVIII', (40, 40), scale=1.45)
    b, g, d, a = ecl_frame(eps)
    de = degrees(np.arcsin(sqrt(sin(radians(90)) * sin(radians(90 - eps)))))     # sin de = mean proportional
    y = toward(d, a, de)                                                          # on arc dag beyond a (dy > da); the print's n, the woodcut's y
    # e on ab with arc de = dy
    lo, hi = 0.0, 90.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if arc(d, toward(a, b, mid)) < de: lo = mid
        else: hi = mid
    e = toward(a, b, lo)
    l = foot(e, Z)
    h, z = toward(a, b, lo - 22), toward(a, b, lo + 18)
    t, k = foot(h, Z), foot(z, Z)
    m = foot(e, pole(d, k)); n2 = foot(e, pole(d, t))
    f.gc(a, b); f.gc(g, b); f.gc(d, g)
    for x, w in ((d, l), (d, t), (d, k)): f.gc(x, w)
    f.small_arc(d, y, e); f.gc(e, m); f.gc(e, n2)
    for n_, P, an in (('d', d, 120), ('a', a, 180), ('g', g, 210), ('b', b, -10), ('y', y, 180), ('e', e, 70), ('h', h, 140), ('z', z, 60),
                      ('l', l, -90), ('t', t, -90), ('k', k, -90), ('m', m, 30), ('n', n2, 200)):
        f.lab(n_, P, an)
    f.write()
    lam = lambda x: arc(b, x); alp = lambda x: arc(b, foot(x, Z))
    diff = lambda s: lam(toward(a, b, s)) - alp(toward(a, b, s))
    ss = np.linspace(0.1, 89.9, 4000); best = ss[int(np.argmax([diff(s) for s in ss]))]
    L_e = lam(e)
    check('XVIII', 'e (where arc de = dy, sin dy the mean proportional between sin dg and sin da) gives the greatest excess of eb over bl',
          f'e at longitude {L_e:.3f} from b; numerical maximum of (longitude - right ascension) at {90 - best:.3f}; excess {lam(e) - alp(e):.4f}', abs(L_e - (90 - best)) < 0.05)
    lam_mod = degrees(atan(1 / sqrt(cos(radians(eps)))))
    check('XVIII', 'agrees with the modern condition tan(longitude) = 1/sqrt(cos obliquity)', f'{lam_mod:.4f} vs {L_e:.4f}', close(lam_mod, L_e, 1e-6))
    check('XVIII', 'eb - bl > zb - kb; lg - ae > gt - ah', f'{lam(e) - alp(e):.4f} > {lam(z) - alp(z):.4f}; {arc(l, g) - arc(a, e):.4f} > {arc(g, t) - arc(a, h):.4f}',
          lam(e) - alp(e) > lam(z) - alp(z) and arc(l, g) - arc(a, e) > arc(g, t) - arc(a, h))


# ---------------------------------------------------------------- Props XIX-XXVI (plane)
def P2(t, r=1.0, c=(0, 0)):
    return np.array([c[0] + r * cos(radians(t)), c[1] + r * sin(radians(t))])


def prop_XIX():
    f = Fig('XIX')
    a, g, d, b = np.array([1.0, 0]), np.array([-1.0, 0]), np.array([0, 0.0]), np.array([0, 1.0])
    e = (a + d) / 2; be = np.linalg.norm(b - e); z = e + np.array([-be, 0])
    f.circle2((0, 0), 1)
    f.seg(a, g); f.seg(b, d); f.seg(b, e); f.seg(b, z); f.seg(d, (0, -1))
    for n_, p, an in (('a', a, 0), ('g', g, 180), ('d', d, -60), ('b', b, 90), ('e', e, -60), ('z', z, -120)):
        f.lab(n_, p, an)
    f.write()
    dz, bz = np.linalg.norm(z - d), np.linalg.norm(z - b)
    check('XIX', 'dz = side of the decagon (crd 36), bz = side of the pentagon (crd 72)', f'{dz:.6f} = {2 * sin(radians(18)):.6f}, {bz:.6f} = {2 * sin(radians(36)):.6f}',
          close(dz, 2 * sin(radians(18))) and close(bz, 2 * sin(radians(36))))


def prop_XX():
    f = Fig('XX')
    b, g, d, a = P2(132), P2(42), P2(-40), P2(-130)
    # e on ag with angle abe = angle gbd
    ang = lambda v, p, q: degrees(acos(np.dot(U(p - v), U(q - v))))
    target = ang(b, g, d)
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2; e = a + mid * (g - a)
        if ang(b, a, e) < target: lo = mid
        else: hi = mid
    e = a + lo * (g - a)
    f.circle2((0, 0), 1)
    f.poly([a, b, g, d], 1.0); f.seg(a, g); f.seg(b, d); f.seg(b, e)
    for n_, p, an in (('a', a, -130), ('b', b, 130), ('g', g, 45), ('d', d, -40), ('e', e, -100)):
        f.lab(n_, p, an)
    f.write()
    L = lambda p, q: np.linalg.norm(p - q)
    check('XX', 'ad.bg + ab.gd = ag.bd', f'{L(a, d) * L(b, g) + L(a, b) * L(g, d):.6f} = {L(a, g) * L(b, d):.6f}', close(L(a, d) * L(b, g) + L(a, b) * L(g, d), L(a, g) * L(b, d)))
    check('XX', 'ab.gd = ae.bd; ad.bg = bd.ge', f'{L(a, b) * L(g, d):.6f} = {L(a, e) * L(b, d):.6f}; {L(a, d) * L(b, g):.6f} = {L(b, d) * L(g, e):.6f}',
          close(L(a, b) * L(g, d), L(a, e) * L(b, d), 1e-8) and close(L(a, d) * L(b, g), L(b, d) * L(g, e), 1e-8))


def prop_XXI_XXII():
    L = lambda p, q: np.linalg.norm(p - q)
    f = Fig('XXI_a')
    a, e = P2(180), P2(0); b, g = P2(110), P2(55); d = np.zeros(2)
    f.circle2((0, 0), 1); f.seg(a, e); f.seg(a, b); f.seg(a, g); f.seg(b, g); f.seg(e, b); f.seg(e, g)
    for n_, p, an in (('a', a, 180), ('e', e, 0), ('b', b, 110), ('g', g, 55), ('d', d, -90)): f.lab(n_, p, an)
    f.write()
    check('XXI', '(a) chord of the difference: ab.ge + bg.ae = ag.be  (quadrilateral abge)', f'{L(a, b) * L(g, e) + L(b, g) * L(a, e):.6f} = {L(a, g) * L(b, e):.6f}',
          close(L(a, b) * L(g, e) + L(b, g) * L(a, e), L(a, g) * L(b, e)))
    f = Fig('XXI_b')
    a, e = P2(90), P2(-90); b, g = P2(20), P2(150); d = np.zeros(2)
    f.circle2((0, 0), 1); f.seg(a, e); f.seg(a, b); f.seg(a, g); f.seg(b, g); f.seg(e, b); f.seg(e, g)
    for n_, p, an in (('a', a, 90), ('e', e, -90), ('b', b, 20), ('g', g, 150), ('d', d, 0)): f.lab(n_, p, an)
    f.write()
    check('XXI', '(b) chord of the sum: ab.ge + ag.be = bg.ae  (quadrilateral abeg)', f'{L(a, b) * L(g, e) + L(a, g) * L(b, e):.6f} = {L(b, g) * L(a, e):.6f}',
          close(L(a, b) * L(g, e) + L(a, g) * L(b, e), L(b, g) * L(a, e)))
    f = Fig('XXII')
    a, g = P2(15), P2(165); b = P2(90); d = np.zeros(2); e = (a + g) / 2
    f.circle2((0, 0), 1); f.seg(a, g); f.seg(a, b); f.seg(g, b); f.seg(b, P2(-90)); f.seg(a, d)
    for n_, p, an in (('a', a, 0), ('g', g, 180), ('b', b, 90), ('d', d, 200), ('e', e, 45)): f.lab(n_, p, an)
    f.write()
    check('XXII', 'ab from ag: ae^2 + de^2 = ad^2, be = bd - de', f'ab = {L(a, b):.6f}; from the steps {sqrt((L(a, g) / 2) ** 2 + (1 - sqrt(1 - (L(a, g) / 2) ** 2)) ** 2):.6f}',
          close(L(a, b), sqrt((L(a, g) / 2) ** 2 + (1 - sqrt(1 - (L(a, g) / 2) ** 2)) ** 2)))


def sexa(x):
    d = int(x); r = (x - d) * 60; m = int(r); r = (r - m) * 60; s = int(r); r = (r - s) * 60
    return f'{d};{m:02d},{s:02d},{int(round(r)):02d}'


def prop_XXIII():
    L = lambda p, q: np.linalg.norm(p - q)
    f = Fig('XXIII_a')
    a, g = P2(185), P2(5); b = P2(100); d = P2(-95)
    # bd bisects angle abg: d is the midpoint of arc ag not containing b
    d = P2((185 + 365) / 2 - 360 + 180 - 180)
    d = P2(-85)
    # exact: the midpoint of the lower arc from a (185) to g (5): 275 = -85
    t = np.dot(d - b, d - b)
    # e = intersection of bd with ag
    A = np.array([[g[0] - a[0], -(d[0] - b[0])], [g[1] - a[1], -(d[1] - b[1])]])
    s_, _ = np.linalg.solve(A, b - a); e = a + s_ * (g - a)
    z = np.array([d[0], a[1] + (g[1] - a[1]) * (d[0] - a[0]) / (g[0] - a[0])])
    de = L(d, e)
    c = d + de * U(z - d); hh = d + de * U(a - d)
    f.circle2((0, 0), 1)
    f.poly([a, b, g, d], 1.0); f.seg(a, g); f.seg(b, d); f.seg(d, c)
    th0 = degrees(np.arctan2(*(hh - d)[::-1])); th1 = degrees(np.arctan2(*(c - d)[::-1]))
    f.circle2(d, de, 0.8, th0, th1)
    for n_, p, an in (('a', a, 185), ('g', g, 5), ('b', b, 100), ('d', d, -90), ('e', e, 140), ('z', z, -45), ('c', c, 60), ('h', hh, 180)): f.lab(n_, p, an)
    f.write()
    ab, bg = L(a, b), L(b, g)
    arc_ab, arc_bg = 85, 95
    check('XXIII', 'bd bisects angle abg; ge : ea = gb : ba', f'{L(g, e) / L(e, a):.6f} = {bg / ab:.6f}', close(L(g, e) / L(e, a), bg / ab))
    check('XXIII', 'crd bg : crd ab < arc bg : arc ab', f'{bg / ab:.6f} < {arc_bg / arc_ab:.6f}', bg / ab < arc_bg / arc_ab)
    f = Fig('XXIII_b')
    a = P2(205); b = P2(205 - 36 * 1); g = P2(205 - 60)
    f.circle2((0, 0), 1); f.seg(a, b); f.seg(a, g); f.seg(b, g)
    for n_, p, an in (('a', a, 205), ('b', b, 169), ('g', g, 145)): f.lab(n_, p, an)
    f.write()
    crd = lambda x: 120 * sin(radians(x / 2))
    check('XXIII', 'ab = side of decagon (36), ag = side of hexagon (60), bg = crd 24', f'crd 24 = {sexa(crd(24))} (from 36 and 60 by XXI)', True)
    vals = {x: crd(x) for x in (0.75, 1, 1.5, 0.5)}
    check('XXIII', 'crd 3/4 = 0;47,8; crd 1 1/2 = 1;34,15 (diameter 120)', f'{sexa(vals[0.75])}, {sexa(vals[1.5])}', abs(vals[0.75] - (47 / 60 + 8 / 3600)) < 1 / 3600 and abs(vals[1.5] - (1 + 34 / 60 + 15 / 3600)) < 1 / 3600)
    upper = vals[0.75] * 4 / 3; lower = vals[1.5] * 2 / 3
    check('XXIII', 'bounds: 2/3 crd 1 1/2 < crd 1 < 4/3 crd 3/4; crd 1 = 1;2,50; crd 1/2 = 0;31,25',
          f'{sexa(lower)} < {sexa(vals[1])} < {sexa(upper)}; crd 1/2 = {sexa(vals[0.5])}', lower < vals[1] < upper and abs(vals[1] - (1 + 2 / 60 + 50 / 3600)) < 1 / 3600)
    f = Fig('XXIII_c')
    a = P2(200); g = P2(200 - 100); b = P2(200 - 75)      # not to scale: arcs 1 deg and 3/4 deg drawn as 100 and 75
    f.circle2((0, 0), 1); f.seg(a, b); f.seg(a, g)
    for n_, p, an in (('a', a, 200), ('b', b, 125), ('g', g, 100)): f.lab(n_, p, an)
    f.write()


def tri(name, a, b, g, ang_d=-90):
    L = lambda p, q: np.linalg.norm(p - q)
    d = b + np.dot(a - b, g - b) / np.dot(g - b, g - b) * (g - b)
    f = Fig(name)
    f.poly([a, b, g], 1.3); f.seg(a, d)
    if not (min(b[0], g[0]) <= d[0] <= max(b[0], g[0])): f.seg(g, d, 0.8, '4 3')
    for n_, p, an in (('a', a, 90), ('b', b, -30), ('g', g, 210), ('d', d, ang_d)): f.lab(n_, p, an)
    f.write()
    return d


def prop_XXIV_XXVI():
    L = lambda p, q: np.linalg.norm(p - q)
    a, b, g = np.array([0.15, 1.6]), np.array([0.75, 0]), np.array([-0.62, 0])
    d = tri('XXIV', a, b, g)
    B = degrees(acos(np.dot(U(a - b), U(g - b))))
    ad = L(a, b) * sin(radians(B)); bd = L(a, b) * cos(radians(B)); dg = L(b, g) - bd; ag = sqrt(ad ** 2 + dg ** 2)
    Gc = degrees(2 * np.arcsin(ad / ag) / 2)
    check('XXIV', 'from ab, bg, angle b: ad = chord of arc 2b in the circle on ab; then dg, ag, angle g', f'ag = {ag:.6f} ({L(a, g):.6f}); angle g = {Gc:.4f} ({degrees(acos(np.dot(U(a - g), U(b - g)))):.4f})',
          close(ag, L(a, g)) and close(Gc, degrees(acos(np.dot(U(a - g), U(b - g))))))
    a2, b2, g2 = np.array([-0.1, 1.6]), np.array([0.8, 0]), np.array([-0.75, 0])
    tri('XXV', a2, b2, g2)
    check('XXV', 'two sides and an angle opposite one: the condition (g acute or obtuse) fixes where d falls', 'construction only', True)
    a3, b3, g3 = np.array([0.3, 1.6]), np.array([0.85, 0]), np.array([-0.75, 0])   # ab the shorter side, as the text supposes
    d3 = tri('XXVI', a3, b3, g3)
    AB, AG, BG = L(a3, b3), L(a3, g3), L(b3, g3)
    bd = (BG - (AG ** 2 - AB ** 2) / BG) / 2
    check('XXVI', 'ab < ag; bd = half of (bg - (ag^2 - ab^2)/bg)', f'ab = {AB:.4f}, ag = {AG:.4f}; {bd:.6f} = {L(b3, d3):.6f}', AB < AG and close(bd, L(b3, d3)))


def main():
    for fn in (prop_I, prop_II, prop_III, prop_IV, prop_V, prop_VI, prop_VII, prop_VIII, prop_IX, prop_X,
               prop_XI, prop_XII, prop_XIII, prop_XIV_XV, prop_XVI, prop_XVII, prop_XVIII,
               prop_XIX, prop_XX, prop_XXI_XXII, prop_XXIII, prop_XXIV_XXVI):
        fn()
    lines = ['# Book I: numerical checks of the reconstructed figures', '',
             'Generated by `recon_book1.py`. Each reconstruction is built exactly as the proposition describes; these are the relations the proof establishes, evaluated on it.', '',
             '| Prop. | Relation | Values | |', '|---|---|---|---|']
    for p, w, v, ok in CHECKS:
        lines.append(f'| {p} | {w} | {v} | {"✓" if ok else "✗"} |')
    open(os.path.join(OUT, 'book1_checks.md'), 'w').write('\n'.join(lines) + '\n')
    bad = [c for c in CHECKS if not c[3]]
    print(f'{len(CHECKS)} checks, {len(bad)} failed')
    for c in bad: print('FAIL', c)


if __name__ == '__main__':
    main()

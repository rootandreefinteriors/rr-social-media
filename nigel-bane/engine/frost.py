"""Frost on the inside of the window glass (the cold arc, D83-86), and his breath showing.
draw_frost(c, ww, wh, cover, glow=0.0): from window_hook(c, t, env, ww, wh). cover 0..1 is how far the frost has grown
in from the edges and corners (1 = it would meet in the middle; the arc keeps it under ~0.8). It is drawn as fern-like
crystals plus a pale haze, densest at the corners. glow 0..1 lights it gold-pink (low sun on it).
draw_breath(cr, x, y, u, dx=1.0): one puff of breath leaving his mouth at (x, y), world space; u 0..1 = its life."""
import math
import random

_FERNS = {}


def _ferns(ww, wh, seed=83):
    key = (int(ww), int(wh), seed)
    if key in _FERNS:
        return _FERNS[key]
    rng = random.Random(seed)
    segs = []   # (x0, y0, x1, y1, depth 0..1 from the edge, width)
    def grow(x, y, ang, length, depth, w, gen):
        n = max(2, int(length / 9))
        for i in range(n):
            nx = x + math.cos(ang) * length / n
            ny = y + math.sin(ang) * length / n
            d = depth + (length / n) / (0.5 * min(ww, wh))
            segs.append((x, y, nx, ny, depth, w))
            if gen < 2 and rng.random() < 0.45:
                for side in (-1, 1):
                    if rng.random() < 0.8:
                        grow(nx, ny, ang + side * rng.uniform(0.6, 1.0), length * rng.uniform(0.25, 0.4), d, w * 0.7, gen + 1)
            x, y, depth = nx, ny, d
            ang += rng.uniform(-0.12, 0.12)
    starts = []
    for k in range(26):   # along the four edges, more near the corners
        e = k % 4
        u = rng.random() ** 1.8
        u = u if rng.random() < 0.5 else 1 - u
        if e == 0: starts.append((u * ww, 0, math.pi / 2))
        elif e == 1: starts.append((ww, u * wh, math.pi))
        elif e == 2: starts.append((u * ww, wh, -math.pi / 2))
        else: starts.append((0, u * wh, 0.0))
    for (x, y, a) in starts:
        cxd, cyd = ww / 2 - x, wh / 2 - y
        aim = math.atan2(cyd, cxd)
        grow(x, y, 0.55 * a + 0.45 * aim + rng.uniform(-0.3, 0.3), rng.uniform(0.35, 0.6) * min(ww, wh), 0.0, 2.2, 0)
    _FERNS[key] = segs
    return segs


def draw_frost(c, ww, wh, cover, glow=0.0, alpha=1.0):
    if cover <= 0.01 or alpha <= 0.01:
        return
    import cairo
    col = (1.0, 0.92 + 0.04 * (1 - glow), 0.86 + 0.14 * (1 - glow))
    # pale haze, thickest at the edges
    for k in range(6):
        inset = cover * 0.5 * min(ww, wh) * (k + 1) / 6
        c.set_source_rgba(*col, alpha * 0.13 * (1 - k / 7))
        c.rectangle(0, 0, ww, wh); c.rectangle(inset, inset, ww - 2 * inset, wh - 2 * inset)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    for (x0, y0, x1, y1, d, w) in _ferns(ww, wh):
        if d > cover:
            continue
        a = alpha * (0.95 - 0.45 * (d / max(cover, 1e-3)))
        c.set_source_rgba(*col, max(0.0, a)); c.set_line_width(w * 1.5)
        c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()


def draw_breath(cr, x, y, u, dx=1.0, alpha=1.0):
    if not (0 <= u <= 1) or alpha <= 0.01:
        return
    a = alpha * math.sin(math.pi * min(1.0, u * 1.4)) ** 0.8 * (1 - u)
    r = 14 + 34 * u
    px, py = x + dx * 46 * u, y - 30 * u
    for k, (ox, oy, rr) in enumerate([(0, 0, 1.0), (0.7, -0.35, 0.7), (-0.6, -0.3, 0.6), (0.2, -0.75, 0.55)]):
        cr.arc(px + ox * r, py + oy * r, r * rr, 0, 2 * math.pi)
        cr.set_source_rgba(0.80, 0.85, 0.93, 0.7 * a); cr.fill_preserve()
        cr.set_source_rgba(0.07, 0.07, 0.08, 0.3 * a); cr.set_line_width(1.6); cr.stroke()

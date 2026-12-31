"""The seed's plant (the seed arc, D83-86): a stem growing out of the crack between two floorboards.
stem_points(x, y, L, angle_at, n): a polyline of length L from (x, y), where angle_at(s) gives the heading at distance
s along it (0 = straight up, +pi/2 = flat along the floor to the right, toward the window side).
draw_plant(cr, pts, leaves, flowers): ink stem (tapering), almond leaves [(u 0..1 along, side +-1, size)], white
five-petal flowers [(u, size, open 0..1)]. Black-and-white like the room; paper-white fills."""
import math
import nigel as N


def stem_points(x, y, L, angle_at, n=40):
    pts = [(x, y)]
    ds = L / n
    for i in range(n):
        a = angle_at((i + 0.5) * ds)
        x, y = x + math.sin(a) * ds, y - math.cos(a) * ds
        pts.append((x, y))
    return pts


def _at(pts, u):
    if u <= 0:
        return pts[0], pts[1]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    target = u * cum[-1]
    for i in range(1, len(cum)):
        if cum[i] >= target:
            k = (target - cum[i - 1]) / max(cum[i] - cum[i - 1], 1e-6)
            a, b = pts[i - 1], pts[i]
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), (b[0] - a[0], b[1] - a[1])
    return pts[-1], (pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])


def draw_plant(cr, pts, leaves=(), flowers=(), width=4.0, alpha=1.0):
    if alpha <= 0.01 or len(pts) < 2:
        return
    n = len(pts) - 1
    for i in range(n):   # tapering stem
        w = width * (1.0 - 0.6 * i / n)
        N.path(cr, [pts[i], pts[i + 1]]); N.stroke_ink(cr, w, alpha=0.92 * alpha)
    for u, side, size in leaves:
        (lx, ly), (dx, dy) = _at(pts, u)
        ang = math.atan2(dy, dx) + side * 0.9
        cr.save(); cr.translate(lx, ly); cr.rotate(ang)
        L, W = 30 * size, 11 * size
        cr.move_to(0, 0); cr.curve_to(L * 0.3, -W, L * 0.75, -W, L, 0); cr.curve_to(L * 0.75, W, L * 0.3, W, 0, 0)
        cr.close_path(); cr.set_source_rgba(0.96, 0.96, 0.93, alpha); cr.fill_preserve()
        cr.set_source_rgba(*N.INK, 0.9 * alpha); cr.set_line_width(2.2); cr.stroke()
        cr.move_to(L * 0.08, 0); cr.line_to(L * 0.85, 0); cr.set_line_width(1.1); cr.stroke()
        cr.restore()
    for u, size, op in flowers:
        if op <= 0.01:
            continue
        (fx, fy), _ = _at(pts, u)
        r = 11 * size * (0.4 + 0.6 * op)
        for k in range(5):
            a = k / 5 * 2 * math.pi + 0.3
            px, py = fx + math.cos(a) * r * 0.75, fy + math.sin(a) * r * 0.75
            cr.arc(px, py, r * 0.55, 0, 2 * math.pi)
            cr.set_source_rgba(0.99, 0.99, 0.97, alpha); cr.fill_preserve()
            cr.set_source_rgba(*N.INK, 0.85 * alpha); cr.set_line_width(1.6); cr.stroke()
        cr.arc(fx, fy, r * 0.32, 0, 2 * math.pi); cr.set_source_rgba(*N.INK, 0.9 * alpha); cr.fill()


def draw_crack(cr, x, F):
    """The crack between two floorboards the seed was planted in (same as D83)."""
    cr.move_to(x - 7, F); cr.line_to(x - 1.5, F + 16); cr.line_to(x + 1.5, F + 16); cr.line_to(x + 7, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.85); cr.fill()
    N.path(cr, N.sketch_pts([(x, F + 16), (x - 4, F + 60)], amp=0.6, sid=831, step=8)); N.stroke_ink(cr, 1.4, alpha=0.5)

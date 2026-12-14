"""The bricks arc (D64-68): a wall Nigel builds in his sleep across the front of the room, between him and the glass.

World coords. Rows count up from the floor; row r spans y in [F - (r+1)*BH, F - r*BH]. Odd rows are offset half a
brick (running bond). A wall is described by `rows` (complete rows from the floor) plus optional sets of extra bricks
(`extra`, (row, col) present above the complete rows) and `missing` ((row, col) holes in complete rows).
"""
import math
import random
import nigel as N

F = N.FLOOR_Y
BW, BH = 96.0, 44.0
X_LEFT, X_RIGHT = -700.0, 1800.0
BRICK = (0.93, 0.915, 0.89)
WET = (0.80, 0.79, 0.77)
MORTAR = (0.84, 0.835, 0.82)


def brick_rect(row, col):
    x = X_LEFT + col * BW + (BW / 2 if row % 2 else 0)
    return x, F - (row + 1) * BH, BW, BH


def col_at(row, x):
    off = BW / 2 if row % 2 else 0
    return int(math.floor((x - X_LEFT - off) / BW))


def row_at(y):
    return int(math.floor((F - y) / BH))


def ncols():
    return int((X_RIGHT - X_LEFT) / BW) + 2


def draw_brick(cr, x, y, w, h, sid, alpha=1.0, wet=0.0, rot=0.0):
    cr.save()
    cr.translate(x + w / 2, y + h / 2)
    if rot:
        cr.rotate(rot)
    rr = random.Random(sid)
    j = lambda: rr.uniform(-1.6, 1.6)
    pts = [(-w / 2 + 2 + j(), -h / 2 + 2 + j()), (w / 2 - 2 + j(), -h / 2 + 2 + j()),
           (w / 2 - 2 + j(), h / 2 - 2 + j()), (-w / 2 + 2 + j(), h / 2 - 2 + j())]
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.close_path()
    col = tuple(a + (b - a) * wet for a, b in zip(BRICK, WET))
    cr.set_source_rgba(*col, alpha)
    cr.fill_preserve()
    N.stroke_ink(cr, 2.6, alpha=0.85 * alpha)
    # a couple of pits so it reads as brick, not paper
    for _ in range(2):
        px, py = rr.uniform(-w * 0.35, w * 0.35), rr.uniform(-h * 0.25, h * 0.25)
        cr.arc(px, py, rr.uniform(1.2, 2.2), 0, 2 * math.pi)
        cr.set_source_rgba(*N.INK, 0.35 * alpha)
        cr.fill()
    cr.restore()


def draw_wall(cr, rows, extra=(), missing=(), wet_rows=(), x_range=None, alpha=1.0, wet=0.6):
    """Complete rows 0..rows-1, minus `missing`, plus `extra` bricks above."""
    x0, x1 = x_range or (X_LEFT, X_RIGHT)
    miss = set(missing)
    if rows > 0:   # solid mortar behind the bricks, so nothing behind the wall shows through the joints
        import cairo
        cr.save()
        cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        cr.rectangle(x0, F - rows * BH + 1, x1 - x0, rows * BH - 1)
        for r, c in miss:
            if r < rows:
                x, y, w, h = brick_rect(r, c)
                cr.rectangle(x, y, w, h)     # whole cell, so neighbouring holes merge with no mortar strip
        cr.set_source_rgba(*MORTAR, alpha)
        cr.fill()
        cr.restore()
    cells = [(r, c) for r in range(rows) for c in range(ncols()) if (r, c) not in miss]
    cells += list(extra)
    for r, c in cells:
        x, y, w, h = brick_rect(r, c)
        if x + w < x0 or x > x1:
            continue
        draw_brick(cr, x, y, w, h, sid=r * 1000 + c, alpha=alpha, wet=wet if r in wet_rows else 0.0)
    # mortar shadow along the top of the wall
    if rows > 0:
        cr.set_source_rgba(*N.INK, 0.10 * alpha)
        cr.rectangle(x0, F - rows * BH - 3, x1 - x0, 3)
        cr.fill()


def loose_stack(cr, x, n, sid=5):
    """A small untidy stack of loose bricks on the floor (n bricks), centred at x."""
    rr = random.Random(sid)
    per = [3, 2, 2, 1, 1]
    k = 0
    for lvl, m in enumerate(per):
        for i in range(m):
            if k >= n:
                return
            bx = x - m * BW * 0.45 + i * BW * 0.92 + rr.uniform(-6, 6)
            by = F - (lvl + 1) * (BH - 2)
            draw_brick(cr, bx, by, BW * 0.9, BH - 2, sid=900 + k, rot=rr.uniform(-0.03, 0.03))
            k += 1


def held_brick(cr, pose, alpha=1.0, which="both"):
    """A brick held in his hands (between both hands, or in one)."""
    if which == "both":
        (ax, ay), (bx, by) = pose["lhand"], pose["rhand"]
        cx, cy = (ax + bx) / 2, (ay + by) / 2
    else:
        cx, cy = pose[which]
    draw_brick(cr, cx - BW / 2, cy - BH / 2 - 6, BW, BH, sid=777, alpha=alpha)


def dust(cr, pose, alpha=0.6):
    """Grey mortar dust on his fingertips."""
    for k, hand in enumerate(("lhand", "rhand")):
        hx, hy = pose[hand]
        rr = random.Random(30 + k)
        for _ in range(7):
            cr.arc(hx + rr.uniform(-10, 10), hy + rr.uniform(-8, 8), rr.uniform(1.5, 3.2), 0, 2 * math.pi)
            cr.set_source_rgba(0.45, 0.45, 0.45, alpha)
            cr.fill()

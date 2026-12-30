"""Day 69: TikTok @parrothaircut: "He creates his own video game and plays it". See BEATS.md.
THE COURT (LeBron, the crater, ? WINS): he reads the card and runs out right.
THE PAGE: an endless sheet of graph paper. A giant pencil out of his hip; he draws a level (bricks, a ? block, a pipe,
a mushroom goon) and scribbles something HUGE off screen. A controller, PRESS START: the page colours in, WORLD 1-1,
chiptune. Stomp, coin, the pipe hop lands over a pit he never drew - PAUSE - he draws ground under his own feet.
The huge scribble is the boss (a giant goon); he bounces off it; the cheat code; a power-up mushroom; he grows way too
big; ground pound - KABOOM - coins. The last coin hits him (shrinks back). Flagpole, fireworks, the castle sign:
THANK YOU ? ! BUT YOUR TACO IS IN ANOTHER CASTLE. The ask by the castle.
MUSIC: an original NES-style square-wave tune written for this episode (not a copy of any game's music).
"""
import sys, os, math, random
import importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import character as C
import cairo
from ltcd import ramp, lerp, FLOOR_Y, pulse
from ink import sketch_line, draw_text, back_out

_RF = L.render_frame; _SF = L.sign_front; _DG = L.draw_guy; _SOFT = L._soften
_spec = importlib.util.spec_from_file_location("ep068_episode", os.path.join(HERE, "..", "ep068", "episode.py"))
E68 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E68)
L.render_frame = _RF; L.sign_front = _SF; L.draw_guy = _DG; L._soften = _SOFT
E63 = E68.E63; E66 = E68.E66

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
WHITE = (0.98, 0.98, 0.97)
cam = E68.cam
R = C.HEAD_R

# ================================================================ places
CT = E68.CT
HX68 = E68.HX                              # where day 68 left him on THE COURT
TFIX = E68.CUT_ASK + 1.0                   # the court frozen as in the day-68 ask
G = 1300000000.0                           # THE PAGE / his game, WORLD 1-1
GOON0 = G + 900
QB = G + 1050; QB_B = 380; QB_S = 150      # ? block centre x, bottom y, size
PIPE = G + 1450; PIPE_W = 230; PIPE_TOP = FLOOR_Y - 330
GE = G + 1650; FAR0 = G + 2150             # end of the drawn ground; the far ground starts
FX = G + 3500                              # flagpole
SIGN = G + 4500                            # the castle sign
CASTLE = G + 5000
BOSS_S = 5.0

# ================================================================ timeline
T_READ = 0.3; LOOKR = 1.35; RUN0 = 1.55; RUN_D = 0.9
CUT1 = 2.55; SKID = 3.0
LOOK_L = 3.3; LOOK_R = 3.65; LOOK_US1 = 4.0
PEN_DIG = 4.3; PEN_PULL0 = 4.75; PEN_OUT = 5.75
D_GROUND = (6.0, 7.0); D_BLOCK = (7.2, 7.45); D_PIPE = (7.7, 7.95); D_GOON = (8.2, 8.45)
SCRIB0 = 8.8; SCRIB1 = 9.9
LOOK_US2 = 10.0; PEN_IN0 = 10.3; PEN_IN1 = 10.7
PAD_DIG = 10.8; PAD_POP = 11.4
PRESS_ON = 11.6; LOOK_PS = 11.9; START = 12.5
COLOR0 = 12.65; COLOR1 = 12.95
GOON_GO = 13.0; WALK1 = (13.2, 13.9)
J1 = (14.2, 14.7); BNC1 = (14.7, 15.1)
WALK2 = (15.4, 16.0); J2 = (16.05, 16.3); J2B = (16.3, 16.6)
WALK3 = (16.75, 17.1); J3 = (17.15, 17.85)
HANG = 17.85; LOOK_DN = 18.05; LOOK_US3 = 18.45; PAUSE = 18.75
PEN2_DIG = 19.15; PEN2_PULL0 = 19.45; PEN2_OUT = 19.95
D_BRIDGE = (20.05, 20.9); PEN2_IN0 = 21.0; PEN2_IN1 = 21.3
UNPAUSE = 21.55; LOOK_US4 = 21.85
THUD0 = 22.3; BOSS_IN = (23.0, 24.4); BAR_ON = 23.6; LOOK_US5 = 24.6
J4 = (25.05, 25.4); J4B = (25.4, 25.9); LIFE_LOST = 25.45; GETUP = 26.3
BOSS_STEP = (26.5, 29.0)
CODE0 = 26.7; CODE1 = 28.95
CHEAT = 29.05; MUSH0 = 29.1; MUSH1 = 29.6
GROW0 = 29.75; GROW_F = 30.45; GROW1 = 31.8
BOSS_BACK = (30.6, 31.6)
POUND_CR = 32.25; POUND0 = 32.5; POUND_TOP = 32.85; HIT = 33.0; POUND1 = 33.12
COIN_ROLL = (33.25, 34.5)
LAST_COIN = 34.65; SHRINK0 = 34.75; SHRINK1 = 35.55
RUN_F = (35.9, 36.4); J6 = (36.6, 37.0); SLIDE = (37.2, 38.0); HOPOFF = (38.1, 38.5)
FW = (38.5, 38.9, 39.3); JINGLE = 38.05
WALK_S = (39.0, 39.9); READ_S = 40.0; LOOK_US6 = 41.6
CUT_ASK = 42.4
T_ASK = 42.55; ASK_HOLD = 11.4
T_END = T_ASK + 6.9 + ASK_HOLD

def in_court(t): return t < CUT1 - FR
def in_game(t): return t >= CUT1 - FR
def color_amt(t): return ramp(t, COLOR0, COLOR1, "linear")
def paused(t): return PAUSE <= t < UNPAUSE

# ================================================================ poses (body-local, centre x 540)
def P_(name, **kw): L.POSES[name] = kw
PADA = dict(lelb=(468, 975), lhand=(505, 1010), relb=(612, 975), rhand=(575, 1010), lhand_t="grip", rhand_t="grip")
P_("pad", **PADA)
P_("pad_jump", **PADA, lknee=(500, 1240), lfoot=(505, 1370), rknee=(585, 1240), rfoot=(580, 1370), nowalk=1.0)
P_("pad_sit", **{**L.POSES["sit_floor"], **PADA, "lelb": (468, 1200), "lhand": (505, 1240), "relb": (612, 1200), "rhand": (575, 1240)})
P_("pad_pound", **{**L.POSES["cannonball"], **PADA, "lelb": (468, 1020), "lhand": (505, 1050), "relb": (612, 1020), "rhand": (575, 1050)})
P_("pad_pen", lelb=(455, 990), lhand=(480, 1030), lhand_t="grip")      # controller in the left hand only
P_("pen_hold", relb=(640, 960), rhand=(650, 860), rhand_t="grip")

# ================================================================ HIM: size + lift (applied when drawing)
JUMPS = [  # (t0, t1, h0, h1, peak)
    (J1[0], J1[1], 0, 192, 230), (BNC1[0], BNC1[1], 192, 0, 170),
    (J2[0], J2[1], 0, 142, 40), (J2B[0], J2B[1], 142, 0, 0),
    (J3[0], J3[1], 0, 0, 430),
    (J4[0], J4[1], 0, 150, 120), (J4B[0], J4B[1], 150, 0, 110),
    (POUND0, POUND_TOP, 0, 1700, 0), (POUND_TOP, HIT, 1700, 1500, 0), (HIT, POUND1, 1500, 0, 0),
    (J6[0], J6[1], 0, 650, 120), (SLIDE[0], SLIDE[1], 650, 0, 0), (HOPOFF[0], HOPOFF[1], 0, 0, 110),
]
def lift(t):
    for a, b, h0, h1, pk in JUMPS:
        if a <= t < b:
            u = (t - a) / (b - a)
            if (a, b) == (POUND0, POUND_TOP): u = 1 - (1 - u) ** 2
            return lerp(h0, h1, u) + pk * 4 * u * (1 - u)
    if J6[1] <= t < SLIDE[0]: return 650
    return 0.0

GIANT = 2.4
def gscale(t):
    if t < GROW0 or t >= SHRINK1: return 1.0
    if t < GROW_F:                                   # the classic flicker: small/big/small/big...
        k = int((t - GROW0) / 0.1)
        return 1.0 if k % 2 == 0 else 1.35
    if t < SHRINK0:
        return 1.35 + (GIANT - 1.35) * ramp(t, GROW_F, GROW1, "smooth")
    k = int((t - SHRINK0) / 0.1)
    return GIANT if k % 2 == 0 else 1.0

def draw_guy_w(cr, t, p, bl):
    if in_court(t):
        _DG(cr, t, p, bl); attached(cr, t, p); return
    k, lf = gscale(t), lift(t)
    fx = (p["lfoot"][0] + p["rfoot"][0]) / 2
    cr.save(); cr.translate(fx, FLOOR_Y - lf); cr.scale(k, k); cr.translate(-fx, -FLOOR_Y)
    if lf < 5 and not (HANG <= t < UNPAUSE):
        L.draw_shadow(cr, fx, scale=0.9)
    _DG(cr, t, p, bl)
    attached(cr, t, p)
    cr.restore()
L.draw_guy = draw_guy_w

def attached(cr, t, p):
    E63.draw_tag(cr, p, written=1.0); E66.draw_bracelet(cr, p)
    if t >= CUT_ASK - FR: return
    draw_pencil_held(cr, t, p)
    pad = pad_pos(t, p)
    if pad:
        O.draw_controller(cr, pad[0], pad[1], s=0.85, ang=pad[2], sid=69010)
        L.draw_grips(cr, p)

# ================================================================ the pencil
PEN_L = 720
def draw_pencil(cr, x0, y0, x1, y1, sid=69020, w=54):
    """a long yellow pencil from its back end (x0, y0) to its tip (x1, y1)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 4: return
    ang = math.atan2(y1 - y0, x1 - x0)
    cr.save(); cr.translate(x0, y0); cr.rotate(ang)
    cone = min(90, ln * 0.25)
    sk_rect(cr, 0, -w / 2, 50, w / 2, 4, sid=sid, fill=(0.95, 0.55, 0.62), amp=0.4)           # eraser
    sk_rect(cr, 50, -w / 2, 80, w / 2, 4, sid=sid + 1, fill=(0.75, 0.75, 0.78), amp=0.4)       # ferrule
    sk_rect(cr, 80, -w / 2, ln - cone, w / 2, 4, sid=sid + 2, fill=(0.99, 0.80, 0.20), amp=0.4)
    sk_poly(cr, [(ln - cone, -w / 2), (ln, 0), (ln - cone, w / 2)], 4, sid=sid + 3, fill=(0.93, 0.80, 0.62), amp=0.3)
    sk_poly(cr, [(ln - cone * 0.3, -w * 0.15), (ln, 0), (ln - cone * 0.3, w * 0.15)], 3, sid=sid + 4, fill=(0.2, 0.2, 0.22), amp=0.2)
    cr.restore()

POCKET = (588, 1092)
PULL_B = (720, 560)
def pen_phase(t):
    """('out', u) while it slides out of his hip, ('in', u) going back, ('held', None), or None."""
    for d, p0, o, i0, i1 in ((PEN_DIG, PEN_PULL0, PEN_OUT, PEN_IN0, PEN_IN1), (PEN2_DIG, PEN2_PULL0, PEN2_OUT, PEN2_IN0, PEN2_IN1)):
        if p0 <= t < o: return ("out", (t - p0) / (o - p0))
        if o <= t < i0: return ("held", None)
        if i0 <= t < i1: return ("in", (t - i0) / (i1 - i0))
    return None

def pen_tip_dir(t):
    """angle of the held pencil (tip direction)."""
    if D_GROUND[0] - 0.2 <= t < D_GROUND[1] + 0.1: return 1.25
    if SCRIB0 - 0.1 <= t < SCRIB1: return 0.15
    if D_BRIDGE[0] - 0.1 <= t < D_BRIDGE[1] + 0.05: return 1.3
    return -1.15

def draw_pencil_held(cr, t, p):
    ph = pen_phase(t)
    if not ph: return
    hx, hy = p["rhand"]
    ox = p["hip"][0] - 540
    pk = (POCKET[0] + ox, POCKET[1] + 0)
    if ph[0] in ("out", "in"):
        # the pencil comes out of nowhere at his hip: tip still inside, back end in his hand
        dx, dy = hx - pk[0], hy - pk[1]
        ln = math.hypot(dx, dy)
        if ln < 10: return
        ux, uy = dx / ln, dy / ln
        draw_pencil(cr, hx + ux * 40, hy + uy * 40, pk[0], pk[1])
        return
    a = pen_tip_dir(t)
    bx, by = hx - math.cos(a) * PEN_L * 0.3, hy - math.sin(a) * PEN_L * 0.3
    draw_pencil(cr, bx, by, bx + math.cos(a) * PEN_L, by + math.sin(a) * PEN_L)

def pen_hook(t, p):
    ph = pen_phase(t)
    ox = p["hip"][0] - 540 if False else 0
    for d, p0, o, i0, i1 in ((PEN_DIG, PEN_PULL0, PEN_OUT, PEN_IN0, PEN_IN1), (PEN2_DIG, PEN2_PULL0, PEN2_OUT, PEN2_IN0, PEN2_IN1)):
        if d <= t < p0:
            u = ramp(t, d, d + 0.2); dig = ramp(t, d + 0.2, d + 0.25) * (1 - ramp(t, p0 - 0.1, p0))
            hx = p["hip"][0] + 48
            p["rhand"] = lerp(p["rhand"], (hx + 14 * math.sin(t * 24) * dig, POCKET[1] + 6 * math.sin(t * 31) * dig), u)
            p["rhand_t"] = "mitt"
    if ph and ph[0] in ("out", "in"):
        u = ph[1] if ph[0] == "out" else 1 - ph[1]
        hx0 = p["hip"][0] + 48
        a = (hx0, POCKET[1]); b = (p["hip"][0] + 180, PULL_B[1])
        e = u if ph[0] == "out" else u
        p["rhand"] = lerp(a, b, e); p["relb"] = (p["hip"][0] + 130, lerp(1000, 760, e)); p["rhand_t"] = "grip"
    return p

# ================================================================ the controller
PRESSES = [START, 13.2, J1[0] - 0.05, WALK2[0], J2[0] - 0.05, WALK3[0], J3[0] - 0.05, PAUSE, UNPAUSE, J4[0] - 0.05,
           POUND0 - 0.05, RUN_F[0], J6[0] - 0.05, HOPOFF[0] - 0.05]
CODE = ["U", "U", "D", "D", "L", "R", "L", "R", "B", "A"]
CODE_T = [CODE0 + (CODE1 - CODE0) * (1 - (1 - k / 9) ** 1.6) for k in range(10)]
PRESSES += CODE_T

def pad_on(t): return PAD_POP <= t < CUT_ASK - FR
def pad_pos(t, p):
    if not pad_on(t): return None
    if PEN2_DIG - 0.1 <= t < PEN2_IN1 + 0.15:
        lx, ly = p["lhand"]; return (lx + 20, ly + 8, -0.5)
    lx, ly = p["lhand"]; rx, ry = p["rhand"]
    return ((lx + rx) / 2, (ly + ry) / 2 + 10, 0.0)

def press_hook(t, p):
    if not pad_on(t): return p
    d = sum(pulse(t, tp + 0.03, 0.05) for tp in PRESSES)
    if d > 0.01 and not (PEN2_DIG - 0.1 <= t < PEN2_IN1 + 0.15):
        p["rhand"] = (p["rhand"][0] - 4 * d, p["rhand"][1] + 12 * d)
    return p

def pad_pop_hook(t, p):
    if PAD_DIG <= t < PAD_POP:
        u = ramp(t, PAD_DIG, PAD_DIG + 0.18); dig = ramp(t, PAD_DIG + 0.18, PAD_DIG + 0.22) * (1 - ramp(t, PAD_POP - 0.2, PAD_POP - 0.12))
        hx = p["hip"][0] + 48
        tgt = (hx + 14 * math.sin(t * 24) * dig, POCKET[1] + 6 * math.sin(t * 31) * dig)
        if t > PAD_POP - 0.15: tgt = (p["hip"][0] + 60, 980)
        p["rhand"] = lerp(p["rhand"], tgt, u); p["rhand_t"] = "mitt"
    return p

# ================================================================ game things
BRICK = (0.80, 0.42, 0.20); BRICK_D = (0.45, 0.20, 0.10)
SKY = (0.56, 0.76, 0.98)
GRID = (0.62, 0.78, 0.92)
def vis_range(t, pad=300):
    cx, cy, z = L.cam_track.at(t)
    return cx - 540 / z - pad, cx + 540 / z + pad, cy - 960 / z - pad, cy + 960 / z + pad

BS = 120
def bricks(cr, t, x0, x1, c, reveal=1.0, dim=0.0):
    """ground blocks with their top on the floor line, x0..x1 (reveal: fraction drawn from the left)."""
    vx0, vx1, _, vy1 = vis_range(t)
    rows = max(3, int((vy1 - FLOOR_Y) / BS) + 1)
    xr = x0 + (x1 - x0) * reveal
    a = max(x0, vx0); b = min(xr, vx1)
    if b <= a: return
    k0 = int((a - x0) // BS)
    cr.save(); cr.rectangle(a, FLOOR_Y, b - a, rows * BS); cr.clip()
    col = lerp(WHITE, BRICK, c)
    cr.rectangle(a, FLOOR_Y, b - a, rows * BS); cr.set_source_rgb(*col); cr.fill()
    x = x0 + k0 * BS
    while x < b:
        for r in range(rows):
            cr.rectangle(x, FLOOR_Y + r * BS, BS, BS)
            cr.move_to(x + 6, FLOOR_Y + r * BS + BS / 2); cr.line_to(x + BS - 6, FLOOR_Y + r * BS + BS / 2)
            cr.move_to(x + BS / 2, FLOOR_Y + r * BS + BS / 2); cr.line_to(x + BS / 2, FLOOR_Y + r * BS + BS - 6)
        x += BS
    cr.set_source_rgb(*lerp((0.35, 0.35, 0.38), BRICK_D, c)); cr.set_line_width(5); cr.stroke()
    cr.restore()
    sketch_line(cr, [(a, FLOOR_Y), (b, FLOOR_Y)], 6, sid=69100, amp=0.6)
    if reveal < 1.0 and xr < vx1 + 400:
        # the drawing edge: a pencil line still being drawn
        sketch_line(cr, [(xr, FLOOR_Y), (xr, FLOOR_Y + rows * BS)], 6, sid=69101, amp=0.8)

def draw_qblock(cr, t, x, yb, s, c, hit_t=None, reveal=1.0):
    bump = 0.0
    if hit_t is not None and hit_t <= t < hit_t + 0.25: bump = 40 * math.sin(math.pi * (t - hit_t) / 0.25)
    used = hit_t is not None and t >= hit_t
    cr.save(); cr.translate(x, yb - s / 2 - bump)
    sc = back_out(reveal, 2.2) if reveal < 1 else 1.0
    cr.scale(max(0.01, sc), max(0.01, sc))
    fill = lerp(WHITE, (0.55, 0.35, 0.18) if used else (0.98, 0.72, 0.15), c)
    sk_rect(cr, -s / 2, -s / 2, s / 2, s / 2, 7, sid=69110, fill=fill, amp=0.5)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cr.new_sub_path(); cr.arc(dx * s * 0.36, dy * s * 0.36, 7, 0, 2 * math.pi)
    cr.set_source_rgb(*INKC); cr.fill()
    if not used:
        draw_text(cr, "?", 0, 4, 110, color=(255, 255, 250) if c > 0.5 else (20, 20, 24))
        if c > 0.5:
            cr.save(); cr.translate(4, 6); draw_text(cr, "?", 0, 4, 110, color=(120, 60, 10), alpha=0.0); cr.restore()
    cr.restore()

def draw_pipe(cr, x, top, w, c, reveal=1.0):
    col = lerp(WHITE, (0.25, 0.70, 0.30), c); col2 = lerp(WHITE, (0.45, 0.85, 0.45), c)
    h = max(2.0, (FLOOR_Y - top) * (back_out(reveal, 1.6) if reveal < 1 else 1.0))
    tp = FLOOR_Y - h
    sk_rect(cr, x - w / 2 + 18, tp + 70, x + w / 2 - 18, FLOOR_Y, 7, sid=69120, fill=col, amp=0.5)
    sk_rect(cr, x - w / 2, tp, x + w / 2, tp + 80, 7, sid=69121, fill=col, amp=0.5)
    if c > 0.3:
        cr.rectangle(x - w / 2 + 40, tp + 90, 28, FLOOR_Y - tp - 100); cr.set_source_rgba(*col2, c); cr.fill()
        cr.rectangle(x - w / 2 + 22, tp + 10, 30, 60); cr.set_source_rgba(*col2, c); cr.fill()

def draw_goon(cr, t, x, yb, s, c, squash=0.0, walk=0.0, look=-1.0, mad=1.0, sweat=0.0, up=0.0, sid=69200, crown=False):
    """a generic mushroom goon (facing left by default): brown cap, tan face, angry brows, two stubby feet."""
    cr.save(); cr.translate(x, yb); cr.scale(s, s * (1 - 0.82 * squash))
    cap = lerp(WHITE, (0.58, 0.33, 0.17), c); face = lerp(WHITE, (0.96, 0.86, 0.66), c); foot = lerp(WHITE, (0.25, 0.14, 0.08), c)
    ph = math.sin(walk * 9.0)
    for d in (-1, 1):
        fy = -22 - (14 * max(0.0, ph * d) if walk > 0 else 0)
        sk_ell(cr, d * 62 + 8 * ph * d, fy, 58, 26, 5, sid=sid + (d > 0), fill=foot)
    sk_rect(cr, -95, -175, 95, -35, 6, sid=sid + 2, fill=face, amp=0.4)
    cr.move_to(-175, -120); cr.curve_to(-190, -270, -90, -320, 0, -320); cr.curve_to(90, -320, 190, -270, 175, -120)
    cr.curve_to(100, -100, -100, -100, -175, -120); cr.close_path()
    cr.set_source_rgb(*cap); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(7); cr.stroke()
    # eyes
    for d in (-1, 1):
        ex = d * 38; ey = -120
        cr.save(); cr.translate(ex, ey); cr.scale(1, 1.5); cr.arc(0, 0, 18, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
        cr.arc(ex + 8 * look, ey + 6 - 14 * up, 9, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
        # angry brows slanting down toward the middle
        cr.move_to(ex - 26 * d * -1 if False else ex - 24, ey - 40 + (12 * mad if d < 0 else -2 * mad))
        cr.line_to(ex + 24, ey - 40 + (-2 * mad if d < 0 else 12 * mad))
        cr.set_line_width(8); cr.stroke()
    sketch_line(cr, [(-30, -62), (30, -62)], 5, sid=sid + 3, amp=0.3)
    if sweat > 0.01:
        for k in range(2):
            v = ((t * 1.4 + k * 0.5) % 1.0)
            cr.save(); cr.translate(110 + 20 * k, -190 + 120 * v)
            cr.move_to(0, -18); cr.curve_to(12, 0, 10, 14, 0, 14); cr.curve_to(-10, 14, -12, 0, 0, -18)
            cr.set_source_rgba(0.55, 0.8, 1.0, sweat * (1 - v)); cr.fill(); cr.restore()
    if crown:
        cr.move_to(-60, -312); cr.line_to(-60, -380); cr.line_to(-30, -345); cr.line_to(0, -395); cr.line_to(30, -345)
        cr.line_to(60, -380); cr.line_to(60, -312); cr.close_path()
        cr.set_source_rgb(*lerp(WHITE, (0.98, 0.80, 0.22), c)); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    cr.restore()

def draw_coin(cr, t, x, y, r=34, spin=1.0, c=1.0, alpha=1.0):
    sx = max(0.18, abs(math.cos(t * 9 * spin + x * 0.01))) if spin else 1.0
    cr.save(); cr.translate(x, y); cr.scale(sx, 1)
    cr.arc(0, 0, r, 0, 2 * math.pi)
    cr.set_source_rgba(*lerp(WHITE, (1.0, 0.80, 0.15), c), alpha); cr.fill_preserve()
    cr.set_source_rgba(*INKC, alpha); cr.set_line_width(5); cr.stroke()
    cr.rectangle(-5, -r * 0.55, 10, r * 1.1); cr.set_source_rgba(0.75, 0.5, 0.05, alpha); cr.fill()
    cr.restore()

def draw_mushroom(cr, x, y, s=1.0):
    """the power-up: a red cap with white spots on a pale stem with two eyes. (x, y) = bottom centre."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    sk_rect(cr, -55, -95, 55, 0, 6, sid=69300, fill=(0.98, 0.93, 0.82), amp=0.4)
    for d in (-1, 1):
        cr.save(); cr.translate(d * 20, -55); cr.scale(1, 1.6); cr.arc(0, 0, 7, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*INKC); cr.fill()
    cr.move_to(-110, -80); cr.curve_to(-120, -200, 120, -200, 110, -80); cr.close_path()
    cr.set_source_rgb(0.90, 0.18, 0.15); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(7); cr.stroke()
    for dx, dy, r in ((-55, -125, 26), (30, -150, 22), (70, -105, 18), (-5, -100, 14)):
        cr.arc(dx, dy, r, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.restore()

def draw_hills(cr, t, c):
    if c < 0.01: return
    col = lerp(WHITE, (0.45, 0.78, 0.40), c)
    for hx, w, h in ((G - 900, 900, 420), (G + 2700, 1100, 520), (G + 5200, 900, 380)):
        cr.move_to(hx - w, FLOOR_Y); cr.curve_to(hx - w * 0.6, FLOOR_Y - h * 1.3, hx + w * 0.6, FLOOR_Y - h * 1.3, hx + w, FLOOR_Y)
        cr.close_path(); cr.set_source_rgba(*col, c); cr.fill_preserve(); cr.set_source_rgba(*INKC, c); cr.set_line_width(6); cr.stroke()

def draw_flagpole(cr, t, c):
    cr.rectangle(FX - 70, FLOOR_Y - 140, 140, 140)
    cr.set_source_rgb(*lerp(WHITE, (0.55, 0.40, 0.25), c)); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(6); cr.stroke()
    top = FLOOR_Y - 1460
    cr.rectangle(FX - 9, top, 18, FLOOR_Y - 140 - top)
    cr.set_source_rgb(*lerp(WHITE, (0.30, 0.65, 0.30), c)); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
    sk_circ(cr, FX, top - 20, 28, 5, sid=69400, fill=lerp(WHITE, (0.35, 0.75, 0.35), c))
    fy = top + 30 + (FLOOR_Y - 140 - 260 - top - 30) * ramp(t, SLIDE[0], SLIDE[1], "linear")
    w = 6 * math.sin(t * 6)
    sk_poly(cr, [(FX + 10, fy), (FX + 230, fy + 70 + w), (FX + 10, fy + 150)], 5, sid=69401, fill=lerp(WHITE, (1.0, 1.0, 1.0), c))
    sk_circ(cr, FX + 70, fy + 75, 26, 4, sid=69402, fill=lerp(WHITE, (0.30, 0.65, 0.30), c))

def draw_castle(cr, t, c):
    col = lerp(WHITE, BRICK, c)
    x0, x1 = CASTLE - 420, CASTLE + 420
    sk_rect(cr, x0, FLOOR_Y - 560, x1, FLOOR_Y, 7, sid=69500, fill=col, amp=0.4)
    for k in range(7):
        bx = x0 + k * 140
        sk_rect(cr, bx, FLOOR_Y - 640, bx + 80, FLOOR_Y - 560, 5, sid=69501 + k, fill=col, amp=0.4)
    sk_rect(cr, CASTLE - 220, FLOOR_Y - 920, CASTLE + 220, FLOOR_Y - 560, 7, sid=69510, fill=col, amp=0.4)
    for k in range(4):
        bx = CASTLE - 220 + k * 125
        sk_rect(cr, bx, FLOOR_Y - 990, bx + 70, FLOOR_Y - 920, 5, sid=69511 + k, fill=col, amp=0.4)
    for wx in (CASTLE - 90, CASTLE + 90):
        sk_rect(cr, wx - 30, FLOOR_Y - 820, wx + 30, FLOOR_Y - 700, 5, sid=69520 + int(wx > CASTLE), fill=(0.1, 0.1, 0.12), amp=0.3)
    cr.move_to(CASTLE - 110, FLOOR_Y); cr.line_to(CASTLE - 110, FLOOR_Y - 230); cr.arc(CASTLE, FLOOR_Y - 230, 110, math.pi, 2 * math.pi)
    cr.line_to(CASTLE + 110, FLOOR_Y); cr.close_path(); cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()

def draw_sign(cr, t, c):
    sk_rect(cr, SIGN - 18, FLOOR_Y - 600, SIGN + 18, FLOOR_Y, 5, sid=69600, fill=lerp(WHITE, (0.55, 0.38, 0.22), c), amp=0.3)
    x0, y0, x1, y1 = SIGN - 300, FLOOR_Y - 1000, SIGN + 300, FLOOR_Y - 560
    sk_rect(cr, x0, y0, x1, y1, 7, sid=69601, fill=lerp(WHITE, (0.99, 0.96, 0.86), c), amp=0.5)
    draw_text(cr, "THANK YOU ?!", SIGN, y0 + 70, 66)
    draw_text(cr, "BUT YOUR TACO", SIGN, y0 + 175, 62)
    draw_text(cr, "IS IN ANOTHER", SIGN, y0 + 260, 62)
    draw_text(cr, "CASTLE.", SIGN, y0 + 345, 62)

def draw_clouds(cr, t, c):
    if c < 0.01: return
    for k, (cx, cy, s) in enumerate(((G - 400, -300, 1.6), (G + 900, 50, 1.4), (G + 2200, -150, 1.7), (G + 3400, -600, 1.5),
                                     (G + 4600, -1100, 1.6), (G + 5600, -400, 1.4))):
        O.draw_cloud(cr, cx, cy, s=s, alpha=c)

# ---------------------------------------------------------------- the goon + the boss
def goon_x(t):
    if t < GOON_GO: return GOON0
    return GOON0 - 176 * (min(t, J1[1]) - GOON_GO)
def boss_x(t):
    if t < BOSS_IN[0]: return G + 3900
    if t < BOSS_IN[1]: return lerp(G + 3900, G + 3100, ramp(t, BOSS_IN[0], BOSS_IN[1], "linear"))
    if t < BOSS_STEP[0]: return G + 3100
    if t < BOSS_STEP[1]: return lerp(G + 3100, G + 2900, ramp(t, BOSS_STEP[0], BOSS_STEP[1], "linear"))
    if t < BOSS_BACK[0]: return G + 2900
    return lerp(G + 2900, G + 3100, ramp(t, BOSS_BACK[0], BOSS_BACK[1], "out"))
BOSS_THUDS = [BOSS_IN[0] + 0.45 * k for k in range(4)] + [BOSS_STEP[0] + 0.62 * k for k in range(5)]

def draw_boss(cr, t, c):
    if t < BOSS_IN[0] - 0.5 or t >= HIT + 0.22: return
    x = boss_x(t)
    walking = (BOSS_IN[0] <= t < BOSS_IN[1]) or (BOSS_STEP[0] <= t < BOSS_STEP[1])
    sq = 0.0
    if t >= HIT: sq = ramp(t, HIT, HIT + 0.12, "out")
    up = ramp(t, GROW_F, GROW1)
    sweat = ramp(t, GROW1 - 0.6, GROW1)
    mad = 1.0 - 0.8 * up
    look = -1.0 if t < GROW_F else -0.6
    w = (t - BOSS_IN[0]) * 0.9 if walking else 0.0
    draw_goon(cr, t, x, FLOOR_Y, BOSS_S, c, squash=sq, walk=w, look=look, mad=mad, sweat=sweat, up=up, sid=69250, crown=True)

# ---------------------------------------------------------------- coins from the boss
def _mk_coins():
    rr = random.Random(69); out = []
    for k in range(34):
        vx = rr.uniform(-1500, 1500); vy = rr.uniform(-3600, -1800); t0 = HIT + 0.12 + rr.uniform(0, 0.25)
        out.append((t0, vx, vy, rr.uniform(0.6, 1.4)))
    return out
COINS = _mk_coins()
CG = 5200.0
def coin_pos(cn, t):
    t0, vx, vy, sp = cn
    if t < t0: return None
    x0, y0 = G + 3100, FLOOR_Y - 300
    tl = (-vy + math.sqrt(vy * vy + 2 * CG * (FLOOR_Y - 40 - y0))) / CG
    u = min(t - t0, tl)
    x = x0 + vx * u; y = y0 + vy * u + 0.5 * CG * u * u
    return (x, y, t - t0 >= tl)

def last_coin(t):
    """the last coin: falls from the sky onto his giant head."""
    if t < LAST_COIN - 0.6 or t >= SHRINK0 + 0.9: return None
    hx = G + 3100; hy = FLOOR_Y - (FLOOR_Y - 640 + R) * GIANT
    if t < LAST_COIN:
        u = ramp(t, LAST_COIN - 0.6, LAST_COIN, "inn")
        return (hx + 40, lerp(hy - 1800, hy, u))
    u = ramp(t, LAST_COIN, SHRINK0 + 0.9, "linear")
    return (hx + 40 + 500 * u, hy - 500 * math.sin(math.pi * u * 0.8) + 2200 * u * u)

# ================================================================ the world
def page(cr, t):
    vx0, vx1, vy0, vy1 = vis_range(t, 100)
    cr.rectangle(vx0, vy0, vx1 - vx0, vy1 - vy0); cr.set_source_rgb(0.985, 0.985, 0.975); cr.fill()
    gs = 80
    x = math.floor(vx0 / gs) * gs
    while x < vx1:
        cr.move_to(x, vy0); cr.line_to(x, vy1); x += gs
    y = math.floor(vy0 / gs) * gs
    while y < vy1:
        cr.move_to(vx0, y); cr.line_to(vx1, y); y += gs
    cr.set_source_rgb(*GRID); cr.set_line_width(2.5); cr.stroke()
    sketch_line(cr, [(vx0, FLOOR_Y), (vx1, FLOOR_Y)], 4, sid=69099, amp=0.8, alpha=0.7)
    c = color_amt(t)
    if c > 0:
        cr.rectangle(vx0, vy0, vx1 - vx0, FLOOR_Y - vy0); cr.set_source_rgba(*SKY, c); cr.fill()
        cr.rectangle(vx0, FLOOR_Y, vx1 - vx0, vy1 - FLOOR_Y); cr.set_source_rgba(0.98, 0.97, 0.95, c * 0.0); cr.fill()

def game_world(cr, t):
    c = color_amt(t)
    page(cr, t)
    draw_clouds(cr, t, c); draw_hills(cr, t, c)
    gr = ramp(t, D_GROUND[0], D_GROUND[1], "linear")
    bricks(cr, t, G - 1600, GE, c, reveal=gr if t < D_GROUND[1] else 1.0)
    br = ramp(t, D_BRIDGE[0], D_BRIDGE[1], "linear")
    if t >= D_BRIDGE[0]: bricks(cr, t, GE, FAR0, c if t >= UNPAUSE else 0.0, reveal=br)
    if t >= COLOR0 or t >= SCRIB0: bricks(cr, t, FAR0, G + 7000, c)
    if t >= D_BLOCK[0]:
        draw_qblock(cr, t, QB, QB_B, QB_S, c, hit_t=J2[1], reveal=ramp(t, D_BLOCK[0], D_BLOCK[1], "linear"))
    if t >= D_PIPE[0]:
        draw_pipe(cr, PIPE, PIPE_TOP, PIPE_W, c, reveal=ramp(t, D_PIPE[0], D_PIPE[1], "linear"))
    draw_flagpole(cr, t, c); draw_castle(cr, t, c); draw_sign(cr, t, c)
    if t >= D_GOON[0]:
        r = ramp(t, D_GOON[0], D_GOON[1], "linear")
        sq = ramp(t, J1[1], J1[1] + 0.08, "out")
        walk = (min(t, J1[1]) - GOON_GO) if t >= GOON_GO else 0.0
        cr.save(); cr.translate(goon_x(t), FLOOR_Y); s0 = max(0.01, back_out(r, 2.0)) if r < 1 else 1.0; cr.scale(s0, s0); cr.translate(-goon_x(t), -FLOOR_Y)
        draw_goon(cr, t, goon_x(t), FLOOR_Y, 1.0, c, squash=sq, walk=walk if sq < 0.5 else 0.0, look=-1.0)
        cr.restore()
        if J1[1] <= t < J1[1] + 0.8:
            u = (t - J1[1]) / 0.8
            draw_text(cr, "100", goon_x(t), FLOOR_Y - 260 - 200 * u, 70, color=(255, 255, 255), alpha=1 - u * u)
    # the coin out of the ? block
    if J2[1] <= t < J2[1] + 0.7:
        u = (t - J2[1]) / 0.7
        draw_coin(cr, t, QB, QB_B - QB_S - 70 - 380 * math.sin(math.pi * min(1.0, u * 1.1)), r=52, c=c, alpha=1 - ramp(u, 0.8, 1.0))
    draw_boss(cr, t, c)
    if HIT <= t < HIT + 0.6:
        O.draw_boom(cr, G + 3100, FLOOR_Y - 500, 1300 * back_out(min(1.0, (t - HIT) / 0.2), 1.3), t, sid=69700,
                    alpha=1 - ramp(t, HIT + 0.3, HIT + 0.6))
    for cn in COINS:
        cp = coin_pos(cn, t)
        if cp: draw_coin(cr, t, cp[0], cp[1], r=40, spin=0.0 if cp[2] else cn[3], c=c)
    lc = last_coin(t)
    if lc: draw_coin(cr, t, lc[0], lc[1], r=95, c=c)
    if t >= MUSH0 and t < MUSH1 + 0.1:
        u = ramp(t, MUSH0, MUSH1, "inn")
        hy = FLOOR_Y - (FLOOR_Y - 640 + R)
        draw_mushroom(cr, G + 1950, lerp(hy - 1500, hy + 60, u), s=1.8)
    # fireworks over the castle
    for k, tf in enumerate(FW):
        if tf <= t < tf + 0.9:
            u = (t - tf) / 0.9
            fx, fy = CASTLE - 350 + 350 * k, FLOOR_Y - 1500 - 250 * (k % 2)
            col = ((1.0, 0.85, 0.3), (0.95, 0.35, 0.35), (0.5, 0.8, 1.0))[k]
            for m in range(12):
                a = m * math.pi / 6
                r0, r1 = 60 + 260 * u, 120 + 320 * u
                cr.move_to(fx + r0 * math.cos(a), fy + r0 * math.sin(a)); cr.line_to(fx + r1 * math.cos(a), fy + r1 * math.sin(a))
            cr.set_source_rgba(*col, 1 - u * u); cr.set_line_width(14); cr.stroke()
    if paused(t):
        vx0, vx1, vy0, vy1 = vis_range(t, 100)
        cr.rectangle(vx0, vy0, vx1 - vx0, vy1 - vy0); cr.set_source_rgba(0.15, 0.15, 0.2, 0.45); cr.fill()
        # in the paused game the bridge he draws is bright pencil on top of the dim
        if t >= D_BRIDGE[0]: bricks(cr, t, GE, FAR0, 0.0, reveal=br)

def court_world(cr, t):
    E68.court(cr, TFIX)
    bend, shake, sw, sh = E68.hoop_state(TFIX)
    O.draw_hoop(cr, E68.HB, part="back", t=TFIX, bend=bend, shake=shake, swish=sw, shatter=sh)
    E68.fallen_net(cr, TFIX)
    E68.front_rim_only(cr, TFIX, bend)
    O.draw_basketball(cr, E68.RIMX, FLOOR_Y + 10 - 30, E68.BR, ang=0.3, sid=68010)
    E68.draw_lb(cr, TFIX, False); E68.draw_lb(cr, TFIX, True)
    g = (HX68, FLOOR_Y - 14, R * 1.3 * 1.25, 1.0)
    E68.band_draw(cr, g, "back"); E68.band_draw(cr, g, "front")

def world(cr, t):
    if in_court(t): court_world(cr, t)
    else: game_world(cr, t)

# ================================================================ screen overlays
def hud(cr, t):
    if t < COLOR0 or t >= CUT_ASK - FR: return
    a = color_amt(t)
    lives = 3 if t < LIFE_LOST else 2
    coins = 0 if t < J2[1] else 1
    if t >= COIN_ROLL[0]: coins = int(1 + 98 * ramp(t, COIN_ROLL[0], COIN_ROLL[1], "linear"))
    draw_text(cr, f"? x{lives}", 70, 125, 52, color=(20, 20, 24), alpha=a, anchor="left")
    draw_text(cr, f"COINS {coins:02d}", 70, 185, 46, color=(20, 20, 24), alpha=a, anchor="left")
    draw_text(cr, "WORLD 1-1", 70, 240, 40, color=(20, 20, 24), alpha=a, anchor="left")
    if BAR_ON <= t < HIT + 1.0:
        hp = 1.0 - ramp(t, HIT, HIT + 0.4, "linear")
        draw_text(cr, "BOSS", 70, 300, 42, color=(170, 20, 20), anchor="left")
        cr.rectangle(200, 284, 150, 30); cr.set_source_rgb(0.2, 0.2, 0.25); cr.fill()
        cr.rectangle(200, 284, 150 * hp, 30); cr.set_source_rgb(0.9, 0.2, 0.2); cr.fill()
        cr.rectangle(200, 284, 150, 30); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()

def banner(cr, t):
    if PRESS_ON <= t < START + 0.1:
        if int((t - PRESS_ON) / 0.4) % 2 == 0:
            draw_text(cr, "PRESS START", 540, 760, 104)
    if COLOR0 <= t < COLOR0 + 1.4:
        a = 1 - ramp(t, COLOR0 + 1.0, COLOR0 + 1.4)
        draw_text(cr, "WORLD 1-1", 540, 700, 120, color=(255, 255, 255), alpha=a)
    if paused(t):
        draw_text(cr, "PAUSED", 540, 640, 120, color=(255, 255, 255))
    # the code
    if CODE0 - 0.1 <= t < CHEAT + 0.9:
        a = 1 - ramp(t, CHEAT + 0.5, CHEAT + 0.9)
        for k, (ch, tk) in enumerate(zip(CODE, CODE_T)):
            if t < tk: continue
            x = 540 + (k - 4.5) * 82; y = 430
            s = max(0.01, back_out(min(1.0, (t - tk) / 0.12), 2.0))
            cr.save(); cr.translate(x, y); cr.scale(s, s)
            cr.arc(0, 0, 36, 0, 2 * math.pi); cr.set_source_rgba(0.12, 0.12, 0.15, a); cr.fill()
            if ch in "UDLR":
                ang = {"U": -math.pi / 2, "D": math.pi / 2, "L": math.pi, "R": 0.0}[ch]
                cr.rotate(ang)
                cr.move_to(22, 0); cr.line_to(-6, -20); cr.line_to(-6, -8); cr.line_to(-22, -8); cr.line_to(-22, 8)
                cr.line_to(-6, 8); cr.line_to(-6, 20); cr.close_path(); cr.set_source_rgba(1, 1, 1, a); cr.fill()
            else:
                draw_text(cr, ch, 0, 2, 50, color=(255, 90, 90) if ch == "A" else (255, 210, 80), alpha=a)
            cr.restore()
    if CHEAT <= t < CHEAT + 0.9:
        a = 1 - ramp(t, CHEAT + 0.5, CHEAT + 0.9)
        draw_text(cr, "CHEAT ON", 540, 530, 70, color=(255, 240, 120), alpha=a)

def scribble_ov(cr, t):
    """the giant off-screen scribble: pencil lines thrash in from the right edge."""
    if not (SCRIB0 <= t < SCRIB1 + 0.2): return
    u = ramp(t, SCRIB0, SCRIB1)
    rr = random.Random(int(t * 15))
    n = int(4 + 20 * u)
    for k in range(n):
        y0 = rr.uniform(300, 1500); x0 = 1100
        x1 = rr.uniform(760, 980); y1 = y0 + rr.uniform(-250, 250)
        cr.move_to(x0, y0); cr.curve_to(x1, y0 + rr.uniform(-150, 150), x1 - 40, y1, x0, y1)
    cr.set_source_rgba(0.2, 0.2, 0.22, 0.85 * (1 - ramp(t, SCRIB1, SCRIB1 + 0.2))); cr.set_line_width(6); cr.stroke()

def flash_ov(cr, t):
    if COLOR0 <= t < COLOR0 + 0.25:
        cr.set_source_rgba(1, 1, 1, 0.8 * (1 - (t - COLOR0) / 0.25)); cr.paint()

# ================================================================ HIM
S = M.Scene(start_body="stand", start_face="deadpan", x0=HX68 - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He creates his own video game and plays it", "0", t0=0.3)
CAM0 = cam(HX68 - 40, 0.72, up=-40)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0
S.background(world)
S.hook(pen_hook); S.hook(pad_pop_hook); S.hook(press_hook)
S.overlay(scribble_ov); S.overlay(hud); S.overlay(banner); S.overlay(flash_ov)

# ---------------------------------------------------------------- A: the court
S.read_card(T_READ, react="deadpan", lines=1, dur=1.0, face="deadpan")
S.set(LOOKR, "stand", "deadpan", dur=0.15, look=(1.0, 0.0), lid=0.4)
S.set(LOOKR + 0.12, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.4)
S.run_to(RUN0, HX68 + 1500 - 540, RUN_D)
S.camera(RUN0 + 0.1, *cam(HX68 + 1300, 0.72, up=-40), RUN_D, "inn")
S.sfx(RUN0, "whoosh", 0.05, dur=0.6)

# ---------------------------------------------------------------- B: the page
CAM_P = cam(G + 60, 0.62, up=-60)
S.cut(CUT1 - FR, cam=CAM_P, x=G - 1400 - 540)
S.set(CUT1 - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.4, run=1.0)
S.xkeys.append((CUT1, G - 540, SKID - CUT1, "out")); S.x = G - 540
S.set(SKID - 0.1, run=0.0, lean=-0.12, dur=0.1, ease="snap", clear=False)
S.set(SKID + 0.15, lean=0.0, dur=0.3, ease="back", clear=False)
S.sfx(SKID - 0.15, "skid", 0.06, dur=0.35)
S.set(LOOK_L, "stand", "deadpan", dur=0.25, turn=-0.5, look=(-1.0, 0.0), lid=0.4)
S.set(LOOK_R, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.0), lid=0.4)
S.set(LOOK_US1, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.45)
# the pencil
S.set(PEN_DIG, "stand", "deadpan", dur=0.3, look=(0.4, 0.8), tilt=0.05, lid=0.4)
S.sfx(PEN_DIG + 0.2, "rummage", 0.05, dur=0.45)
S.set(PEN_PULL0, "stand", "deadpan", dur=0.4, look=(0.5, -0.6), lid=0.3)
S.sfx(PEN_PULL0, "slide_up", 0.04, dur=PEN_OUT - PEN_PULL0)
S.set(PEN_OUT, "pen_hold", "deadpan", dur=0.2, ease="back", look=(0.6, -0.8), lid=0.35)
S.sfx(PEN_OUT, "pop", 0.08)
S.set(PEN_OUT + 0.3, "pen_hold", "deadpan", dur=0.25, look=(0.0, 0.0), lid=0.45)
S.camera(PEN_DIG, *cam(G + 60, 0.7, up=-80), 1.2, "smooth")
# drawing the level
S.camera(D_GROUND[0] - 0.2, *cam(G + 420, 0.46, up=40), 0.9, "smooth")
S.set(D_GROUND[0] - 0.2, "stand", "deadpan", dur=0.2, relb=(450, 1080), rhand=(350, 1200), rhand_t="grip", look=(-0.8, 0.7), lid=0.4)
S.set(D_GROUND[1], "stand", "deadpan", dur=D_GROUND[1] - D_GROUND[0], ease="linear", relb=(680, 1090), rhand=(800, 1210), rhand_t="grip", look=(0.9, 0.7), lid=0.4, turn=0.3)
S.sfx(D_GROUND[0], "scribble", 0.06, dur=D_GROUND[1] - D_GROUND[0])
S.set(D_BLOCK[0] - 0.1, "stand", "deadpan", dur=0.15, ease="snap", relb=(680, 760), rhand=(760, 560), rhand_t="grip", look=(1.0, -0.8), lid=0.4, turn=0.5)
S.sfx(D_BLOCK[0], "scribble", 0.05, dur=0.25); S.sfx(D_BLOCK[1], "tok", 0.05)
S.set(D_PIPE[0] - 0.1, "stand", "deadpan", dur=0.15, ease="snap", relb=(700, 900), rhand=(820, 900), rhand_t="grip", look=(1.0, 0.0), lid=0.4, turn=0.5)
S.sfx(D_PIPE[0], "scribble", 0.05, dur=0.25); S.sfx(D_PIPE[1], "tok", 0.05)
S.set(D_GOON[0] - 0.1, "stand", "deadpan", dur=0.15, ease="snap", relb=(690, 1060), rhand=(790, 1150), rhand_t="grip", look=(1.0, 0.5), lid=0.4, turn=0.5)
S.sfx(D_GOON[0], "scribble", 0.05, dur=0.25); S.sfx(D_GOON[1], "tok", 0.05)
# the huge scribble to the right
S.set(SCRIB0 - 0.1, "stand", "deadpan", dur=0.2, relb=(700, 860), rhand=(850, 780), rhand_t="grip", look=(1.0, -0.2), lid=0.3, turn=0.7)
def scrib_hook(t, p):
    if SCRIB0 <= t < SCRIB1:
        k = ramp(t, SCRIB0, SCRIB0 + 0.2) * (1 - ramp(t, SCRIB1 - 0.15, SCRIB1))
        p["rhand"] = (p["rhand"][0] + k * (40 * math.sin(t * 31) + 20 * math.sin(t * 13)), p["rhand"][1] + k * (90 * math.sin(t * 23) + 40 * math.sin(t * 7)))
        p["relb"] = (p["relb"][0] + k * 15 * math.sin(t * 31), p["relb"][1] + k * 40 * math.sin(t * 23))
    return p
S.hook(scrib_hook)
S.sfx(SCRIB0, "scribble", 0.10, dur=SCRIB1 - SCRIB0); S.shake(SCRIB0 + 0.2, SCRIB1 - SCRIB0 - 0.2, 7)
S.camera(SCRIB0, *cam(G + 250, 0.5, up=20), 0.6, "smooth")
S.set(LOOK_US2, "pen_hold", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.5, turn=0.0)
S.set(PEN_IN0, "stand", "deadpan", dur=0.25, look=(0.4, 0.7), lid=0.45)
S.sfx(PEN_IN0, "slide_down", 0.04, dur=PEN_IN1 - PEN_IN0)
# the controller
S.set(PAD_DIG, "stand", "deadpan", dur=0.2, look=(0.4, 0.8), lid=0.45)
S.sfx(PAD_DIG + 0.15, "rummage", 0.04, dur=0.35)
S.set(PAD_POP, "pad", "deadpan", dur=0.12, ease="back", look=(0.0, 0.6), lid=0.4)
S.sfx(PAD_POP, "pop", 0.08)
def pad_burst(cr, t, p, ly):
    if ly == "front" and PAD_POP <= t < PAD_POP + 0.3:
        pp = pad_pos(t, p)
        if pp: L.burst_lines(cr, pp[0], pp[1], (t - PAD_POP) / 0.35, r0=80, r1=150, n=10, sid=69)
S.prop(pad_burst)
S.camera(PAD_DIG, *cam(G + 120, 0.6, up=-40), 0.8, "smooth")
S.set(PAD_POP + 0.3, "pad", "deadpan", dur=0.25, look=(0.0, 0.0), lid=0.45)
S.set(LOOK_PS, "pad", "deadpan", dur=0.3, look=(0.0, -0.9), lid=0.3)
S.set(START - 0.2, "pad", "deadpan", dur=0.25, look=(0.0, 0.7), lid=0.45, tilt=0.05)

# ---------------------------------------------------------------- C: the game
S.sfx(START + 0.03, "tok", 0.04)
S.camera(COLOR0, *cam(G + 300, 0.5), 0.6, "smooth")
S.set(GOON_GO, "pad", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.2), lid=0.4)
def xmove(t0, t1, x, ease="linear"):
    S.xkeys.append((t0, x - 540, t1 - t0, ease)); S.x = x - 540
xmove(*WALK1, G + 250)
S.camera(WALK1[0], *cam(G + 500, 0.5), 1.4, "smooth")
# J1: stomp the goon
S.set(J1[0] - 0.12, "pad", "deadpan", dur=0.1, turn=0.6, look=(1.0, 0.5), lid=0.4, stretch=-0.2)
S.set(J1[0], "pad_jump", "deadpan", dur=0.1, ease="snap", turn=0.6, look=(1.0, 0.8), lid=0.3)
xmove(J1[0], J1[1], G + 600, "linear")
xmove(BNC1[0], BNC1[1], G + 720, "linear")
S.set(BNC1[1] - 0.05, "pad", "deadpan", dur=0.12, ease="snap", turn=0.6, look=(1.0, 0.3), lid=0.4, stretch=-0.15)
S.set(BNC1[1] + 0.15, "pad", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.0), lid=0.45)
# J2: the ? block
S.set(WALK2[0], "pad", "deadpan", dur=0.2, turn=0.6, look=(1.0, -0.4), lid=0.4)
xmove(*WALK2, G + 1050)
S.set(J2[0], "pad_jump", "deadpan", dur=0.08, ease="snap", turn=0.3, look=(0.3, -1.0), lid=0.3)
S.set(J2B[1] - 0.04, "pad", "deadpan", dur=0.1, ease="snap", turn=0.2, look=(0.2, -0.9), lid=0.4)
S.set(J2B[1] + 0.1, "pad", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.camera(WALK2[0], *cam(G + 1150, 0.5), 1.2, "smooth")
# J3: over the pipe... onto nothing
S.set(WALK3[0], "pad", "deadpan", dur=0.15, turn=0.6, look=(1.0, -0.2), lid=0.4)
xmove(*WALK3, G + 1250)
S.set(J3[0], "pad_jump", "deadpan", dur=0.1, ease="snap", turn=0.6, look=(1.0, 0.3), lid=0.35)
xmove(J3[0], J3[1], G + 1900)
S.set(HANG - 0.05, "pad", "deadpan", dur=0.12, ease="snap", turn=0.6, look=(1.0, 0.0), lid=0.4)
S.camera(J3[0], *cam(G + 1800, 0.55, up=-80), 0.9, "smooth")
S.set(LOOK_DN, "pad", "deadpan", dur=0.3, turn=0.2, look=(0.2, 1.0), lid=0.3, tilt=0.06)
S.set(LOOK_US3, "pad", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.sfx(PAUSE + 0.03, "tok", 0.05)
# paused: the pencil again, ground under his own feet
S.set(PEN2_DIG - 0.05, "pad_pen", "deadpan", dur=0.25, look=(0.4, 0.8), lid=0.45)
S.sfx(PEN2_DIG + 0.15, "rummage", 0.04, dur=0.3)
S.sfx(PEN2_PULL0, "slide_up", 0.04, dur=PEN2_OUT - PEN2_PULL0)
S.set(PEN2_OUT, "pad_pen", "deadpan", dur=0.15, relb=(640, 960), rhand=(650, 860), rhand_t="grip", look=(0.3, 0.6), lid=0.4)
S.set(D_BRIDGE[0] - 0.05, "pad_pen", "deadpan", dur=0.15, relb=(560, 1180), rhand=(420, 1330), rhand_t="grip", look=(-0.6, 1.0), lid=0.35, tilt=0.06)
S.set(D_BRIDGE[1], "pad_pen", "deadpan", dur=D_BRIDGE[1] - D_BRIDGE[0], ease="linear", relb=(660, 1180), rhand=(790, 1330), rhand_t="grip", look=(0.9, 1.0), lid=0.35, tilt=0.06)
S.sfx(D_BRIDGE[0], "scribble", 0.06, dur=D_BRIDGE[1] - D_BRIDGE[0])
S.set(PEN2_IN0, "pad_pen", "deadpan", dur=0.2, look=(0.4, 0.7), lid=0.45)
S.sfx(PEN2_IN0, "slide_down", 0.04, dur=PEN2_IN1 - PEN2_IN0)
S.set(PEN2_IN1 + 0.05, "pad", "deadpan", dur=0.2, look=(0.0, 0.5), lid=0.45)
S.camera(PEN2_DIG, *cam(G + 1900, 0.62, up=-60), 0.8, "smooth")
S.sfx(UNPAUSE + 0.03, "tok", 0.05)
S.set(LOOK_US4, "pad", "deadpan", dur=0.25, look=(0.0, 0.0), lid=0.5)
# the boss
for k, tb in enumerate(BOSS_THUDS):
    S.sfx(tb, "thud", 0.18 if k < 4 else 0.2); S.shake(tb, 0.3, 9 if k < 4 else 12)
S.sfx(THUD0, "thud", 0.12); S.shake(THUD0, 0.3, 6); S.sfx(THUD0 + 0.4, "thud", 0.14); S.shake(THUD0 + 0.4, 0.3, 8)
S.set(THUD0 + 0.3, "pad", "deadpan", dur=0.2, turn=0.6, look=(1.0, -0.2), lid=0.2, eyescale=1.06)
S.camera(BOSS_IN[0] - 0.2, *cam(G + 2600, 0.4, up=60), 1.2, "smooth")
S.set(BOSS_IN[0] + 0.4, "pad", "deadpan", dur=0.6, turn=0.6, look=(1.0, -1.0), lid=0.15, eyescale=1.08)
S.set(LOOK_US5, "pad", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)
# J4: bounces off it
S.set(J4[0] - 0.1, "pad", "deadpan", dur=0.1, turn=0.6, look=(1.0, -0.3), lid=0.4, stretch=-0.2)
S.set(J4[0], "pad_jump", "deadpan", dur=0.08, ease="snap", turn=0.6, look=(1.0, -0.3), lid=0.35)
xmove(J4[0], J4[1], G + 2300, "out")
S.sfx(J4[1], "boing", 0.08, dur=0.5)
S.set(J4[1] + 0.02, "pad_jump", "deadpan", dur=0.08, ease="snap", turn=0.6, look=(1.0, -0.3), lid=0.0, eyescale=1.12, lean=-0.2)
xmove(J4B[0], J4B[1], G + 1950, "out")
S.set(J4B[1] - 0.05, "pad_sit", "deadpan", dur=0.08, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.5, nowalk=1.0)
S.sfx(J4B[1], "thud", 0.12)
S.set(GETUP, "pad", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.6), lid=0.35)
S.camera(J4[0], *cam(G + 2500, 0.42, up=60), 1.0, "smooth")
# the code
S.set(CODE0, "pad", "deadpan", dur=0.25, turn=0.2, look=(0.2, 0.9), lid=0.4, tilt=0.05)
for tk in CODE_T: S.sfx(tk + 0.03, "tok", 0.04)
S.camera(BOSS_STEP[0], *cam(G + 2350, 0.46, up=40), 2.5, "smooth")
S.set(CHEAT + 0.05, "pad", "deadpan", dur=0.2, turn=0.0, look=(0.0, -1.0), lid=0.2)
S.sfx(MUSH1, "bloop.wav" if False else "pop", 0.08)
S.set(MUSH1 + 0.02, "pad", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(0.0, -0.6), lid=0.0, eyescale=1.1, stretch=-0.25)
S.set(MUSH1 + 0.2, "pad", "deadpan", dur=0.15, ease="back", turn=0.0, look=(0.0, 0.0), lid=0.45)
# grows
S.camera(GROW_F - 0.1, *cam(G + 2500, 0.3, up=900), GROW1 - GROW_F + 0.2, "smooth")
S.set(GROW1 - 0.3, "pad", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.6), lid=0.45)
S.set(GROW1 + 0.2, "pad", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)
# ground pound
S.set(POUND_CR, "crouch", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.5), lid=0.35, **{k: v for k, v in PADA.items() if k in ("lhand_t", "rhand_t")})
S.set(POUND0, "pad_jump", "deadpan", dur=0.1, ease="snap", turn=0.6, look=(1.0, 0.8), lid=0.3)
S.set(POUND_TOP - 0.05, "pad_pound", "deadpan", dur=0.1, ease="snap", turn=0.4, look=(0.3, 1.0), lid=0.3)
xmove(POUND0, POUND_TOP, G + 3100, "out")
S.camera(POUND0, *cam(G + 2900, 0.3, up=1000), 0.4, "smooth")
S.sfx(HIT, "kaboom", 0.5); S.shake(HIT, 1.0, 26); S.flash(HIT, 0.35, color=(1.0, 0.95, 0.7))
S.set(POUND1 - 0.02, "crouch", "deadpan", dur=0.08, ease="snap", turn=0.0, look=(0.0, 0.3), lid=0.4, lhand_t="grip", rhand_t="grip")
S.set(POUND1 + 0.4, "pad", "deadpan", dur=0.4, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.camera(HIT + 0.2, *cam(G + 3000, 0.32, up=700), 1.2, "smooth")
S.set(LAST_COIN - 0.5, "pad", "deadpan", dur=0.3, turn=0.0, look=(0.2, -1.0), lid=0.4)
S.sfx(LAST_COIN, "bonk", 0.08)
S.set(LAST_COIN + 0.02, "pad", "deadpan", dur=0.08, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.0, eyescale=1.1)
S.set(SHRINK1 + 0.05, "pad", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.camera(SHRINK0, *cam(G + 3150, 0.5), 0.9, "smooth")
# the flagpole
S.set(RUN_F[0] - 0.1, "pad", "deadpan", dur=0.15, turn=0.6, look=(1.0, -0.3), lid=0.4)
S.xkeys.append((RUN_F[0], G + 3400 - 540, RUN_F[1] - RUN_F[0], "smooth")); S.x = G + 3400 - 540
S.set(RUN_F[0], run=1.0, dur=0.1, clear=False); S.set(RUN_F[1] - 0.1, run=0.0, dur=0.1, clear=False)
S.camera(RUN_F[0], *cam(FX, 0.46, up=150), 1.0, "smooth")
S.set(J6[0], "pad_jump", "deadpan", dur=0.08, ease="snap", turn=0.6, look=(1.0, -0.8), lid=0.35)
S.set(J6[1], "pad_jump", "deadpan", dur=0.1, turn=0.4, look=(0.4, 1.0), lid=0.4)
S.set(SLIDE[1] - 0.05, "pad", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.45)
S.sfx(SLIDE[0], "slide_down", 0.05, dur=SLIDE[1] - SLIDE[0])
S.set(HOPOFF[0], "pad_jump", "deadpan", dur=0.08, turn=0.6, look=(1.0, 0.0), lid=0.4)
xmove(HOPOFF[0], HOPOFF[1], G + 3650)
S.set(HOPOFF[1] - 0.04, "pad", "deadpan", dur=0.1, turn=0.6, look=(1.0, -0.6), lid=0.4)
for tf in FW: S.sfx(tf, "pop", 0.08); S.sfx(tf + 0.05, "thud", 0.06)
S.camera(HOPOFF[0], *cam(G + 4100, 0.36, up=500), 1.0, "smooth")
S.set(FW[1], "pad", "deadpan", dur=0.3, turn=0.6, look=(1.0, -1.0), lid=0.4)
xmove(*WALK_S, G + 4050)
S.camera(WALK_S[0] + 0.3, *cam(G + 4250, 0.6, up=150), 1.0, "smooth")
S.set(READ_S, "pad", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.9), lid=0.4)
S.set(READ_S + 0.8, "pad", "deadpan", dur=0.4, turn=0.6, look=(0.8, -0.7), lid=0.45)
S.set(LOOK_US6, "pad", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.55)

def nowalk_hook(t, p):
    # airborne / hanging: no walk cycle (legs stay in the jump pose)
    if lift(t) > 1 or (HANG <= t < UNPAUSE) or (LIFE_LOST - 0.1 <= t < GETUP) or (GROW0 <= t < SHRINK1 + 0.1):
        p["nowalk"] = 1.0
    return p
S.hook(nowalk_hook)

# ---------------------------------------------------------------- the ask (by the castle)
HXA = G + 3850
S.cut(CUT_ASK - FR, cam=cam(HXA - 60, 0.8), x=HXA - 540)
S.set(CUT_ASK - FR, "stand", "deadpan", dur=0.0, nowalk=0.0)
S.x = HXA - 540
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HXA - 40, 0.86), 2.0)

S.blink(1.2, 5.2, 9.0, 12.0, 15.8, 19.0, 22.8, 27.3, 31.0, 34.2, 37.6, 40.9, 47.0, 53.0, 58.0)
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

# ================================================================ music + game sounds (original)
SR = L.SR
def _t(d): return np.arange(int(d * SR)) / SR
def nfreq(n): return 440.0 * 2 ** ((n - 69) / 12)
NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
def nm(s): return NOTE[s[:-1]] + 12 * (int(s[-1]) + 1)
def sq(f, d, duty=0.5, vol=1.0):
    tt = _t(d); ph = (tt * f) % 1.0
    s = np.where(ph < duty, 1.0, -1.0).astype(np.float32)
    env = np.clip(tt / 0.005, 0, 1) * np.clip((d - tt) / 0.02, 0, 1) * (0.75 + 0.25 * np.exp(-tt / 0.08))
    return s * env * vol
def tri(f, d):
    tt = _t(d); ph = (tt * f) % 1.0
    s = (4 * np.abs(ph - 0.5) - 1).astype(np.float32)
    return s * np.clip(tt / 0.005, 0, 1) * np.clip((d - tt) / 0.02, 0, 1)
def nz(d, decay=0.03):
    tt = _t(d); return (np.random.default_rng(3).uniform(-1, 1, len(tt)) * np.exp(-tt / decay)).astype(np.float32)
def put(buf, sig, t0, g):
    i = int(t0 * SR)
    if i < 0 or i >= len(buf): return
    m = min(len(sig), len(buf) - i); buf[i:i + m] += sig[:m] * g

BPM = 150; E8 = 60 / BPM / 2
# an ORIGINAL bouncy platformer tune (8ths: note or None), C major / A minor
MEL = ["E5", "G5", None, "C6", "B5", "G5", "A5", None, "F5", "A5", None, "D6", "C6", "A5", "B5", None,
       "G5", "E5", "G5", "C6", "E6", "D6", "C6", "A5", "B5", "G5", "A5", "F5", "G5", None, "G4", None]
BASS = ["C3", "G3", "C3", "G3", "F2", "C3", "F2", "C3", "G2", "D3", "G2", "D3", "C3", "G2", "C3", "G2"]
def music(buf, t0, t1):
    n = 0; t = t0
    while t < t1:
        m = MEL[n % len(MEL)]
        if m: put(buf, sq(nfreq(nm(m)), E8 * 0.9, 0.25), t, 0.35)
        if n % 2 == 0:
            b = BASS[(n // 2) % len(BASS)]; put(buf, tri(nfreq(nm(b)), E8 * 1.8), t, 0.6)
        put(buf, nz(0.04, 0.01), t, 0.12 if n % 2 else 0.2)
        n += 1; t += E8
def blip(f0, f1, d, duty=0.5):
    tt = _t(d); f = f0 * (f1 / f0) ** (tt / d)
    ph = np.cumsum(f) / SR % 1.0
    return (np.where(ph < duty, 1.0, -1.0) * np.clip((d - tt) / 0.02, 0, 1)).astype(np.float32)
def coin_snd():
    a = sq(nfreq(nm("B5")), 0.07, 0.5); b = sq(nfreq(nm("E6")), 0.3, 0.5) * np.exp(-_t(0.3) / 0.12).astype(np.float32)
    out = np.zeros(len(a) + len(b), np.float32); out[:len(a)] += a; out[len(a):] += b; return out
def arp(notes, step, d_each):
    out = np.zeros(int((len(notes) * step + d_each) * SR) + 10, np.float32)
    for k, n_ in enumerate(notes):
        s = sq(nfreq(nm(n_)), d_each, 0.5); i = int(k * step * SR); out[i:i + len(s)] += s
    return out
def game_audio(n):
    buf = np.zeros(n, np.float32)
    mus = np.zeros(n, np.float32)
    music(mus, START + 0.15, PAUSE); music(mus, UNPAUSE + 0.05, THUD0)
    buf += mus * 0.16
    fx = np.zeros(n, np.float32)
    for tj in (J1[0], J2[0], J3[0], J4[0], POUND0, J6[0], HOPOFF[0]): put(fx, blip(300, 900, 0.16, 0.25), tj, 0.25)
    put(fx, blip(600, 150, 0.12, 0.5), J1[1], 0.3)                                   # stomp
    put(fx, blip(200, 120, 0.06, 0.5), J2[1], 0.3); put(fx, coin_snd(), J2[1] + 0.02, 0.28)
    put(fx, arp(["E5", "C5", "E5", "C5"], 0.06, 0.06), PAUSE + 0.05, 0.22)
    put(fx, arp(["C5", "E5", "C5", "E5"], 0.06, 0.06), UNPAUSE + 0.05, 0.22)
    put(fx, arp(["C5", "G5", "C6", "E6", "G6", "C7"], 0.05, 0.08), CHEAT, 0.22)          # cheat on
    pu = arp(["C5", "G4", "C5", "E5", "G5", "C6", "G5", "C6", "E6", "G6", "C7"], 0.065, 0.07)
    put(fx, pu, GROW0, 0.25)
    pd = arp(["C7", "G6", "E6", "C6", "G5", "E5", "C5", "G4"], 0.08, 0.08)
    put(fx, pd, SHRINK0, 0.22)
    rr = random.Random(5)
    for k in range(24):
        put(fx, coin_snd(), COIN_ROLL[0] + (COIN_ROLL[1] - COIN_ROLL[0]) * k / 24 + rr.uniform(0, 0.02), 0.12)
    # level clear jingle (original)
    jg = [("G4", 0), ("C5", 1), ("E5", 2), ("G5", 3), ("C6", 4), ("E6", 5), ("G6", 6), ("E6", 8),
          ("G#4", 10), ("C5", 11), ("D#5", 12), ("G#5", 13), ("C6", 14), ("D#6", 15), ("G#6", 16), ("D#6", 18),
          ("A#4", 20), ("D5", 21), ("F5", 22), ("A#5", 23), ("D6", 24), ("F6", 25), ("A#6", 26), ("C7", 28)]
    for n_, st in jg:
        put(fx, sq(nfreq(nm(n_)), 0.11 if st < 28 else 0.6, 0.5), JINGLE + st * 0.075, 0.2)
    buf += fx * 0.5
    return buf * 0.32

def _soften_plus(x):
    return _SOFT(x) + game_audio(len(x))
L._soften = _soften_plus

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build(T_END)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day069.mp4", T_END)

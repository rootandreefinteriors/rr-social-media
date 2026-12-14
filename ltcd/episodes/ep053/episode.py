"""Day 53: TikTok @slane.pex: "everyone eats rocks". See BEATS.md.
The town (day 52): he reads the card, looks at a pebble, runs out right into a ROCK QUARRY; the family (HER, the four grown kids)
skids in behind him and Jerry stomps in. GEOLOGISTS RECOMMEND 1 SMALL ROCK PER DAY. He eats one: CRUNCH, one eyebrow up, BOOM.
Everyone eats one (Jerry swallows a boulder). A bib from the hip; the quarry belt starts: he eats every rock it brings, faster and
faster, belly swelling, the ground cracking. The belt stops; one huge boulder teeters... GULP. CRACK - HER's arm grabs at air - he
falls through the Earth (NEVER DIG STRAIGHT DOWN, a T. rex fossil, diamonds, the heat) and SLAMS into ROCK BOTTOM: every rock bursts
out of him. A pebble falls after him, bonks his head. He eats it. Eyebrow. BOOM. The ask at ROCK BOTTOM.
"""
import sys, os, math, random
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import cairo
from ltcd import ramp, lerp, FLOOR_Y
from ink import smooth, sketch_line, draw_text

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep052_episode", os.path.join(HERE, "..", "ep052", "episode.py"))
E52 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E52)
L.render_frame = _RF; L.sign_front = _SF
E51 = E52.E51
E48 = E52.E48

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E48.cam
alien = E48.alien
cap = E52.cap
back_out = E48.back_out
deadpan_pull = E52.deadpan_pull
kid = E51.kid
ADULT = E51.ADULT
alien_head = E51.alien_head

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("skidstop", lean=-0.12, lelb=(430, 900), lhand=(380, 820), relb=(650, 900), rhand=(700, 820), lhand_t="open", rhand_t="open")
P_("peb_hold", relb=(650, 930), rhand=(640, 800), rhand_t="grip")
P_("peb_eat", relb=(650, 900), rhand=(575, 712), rhand_t="grip")
P_("belt_face", lelb=(400, 860), lhand=(330, 760), lhand_t="grip", turn=-0.9)
P_("flail", lelb=(430, 820), lhand=(380, 700), relb=(650, 820), rhand=(700, 700), lhand_t="open", rhand_t="open",
   lknee=(500, 1290), rknee=(590, 1300), lfoot=(470, 1440), rfoot=(610, 1450), tiptoe=1.0)
P_("palm_up", relb=(650, 1240), rhand=(700, 1170), rhand_t="open")
P_("palm_eat", relb=(650, 1180), rhand=(570, 1045), rhand_t="grip")

# ================================================================ places
HXA = E52.EX - 120.0                   # where day 52 left him (the front yard on Earth)
TF52 = E52.T_END - 1.0
PEB_X = HXA + 230.0
QX = 310000000.0                       # THE QUARRY
QH = QX                                # him (hip x) in the quarry
QS = QH - 140.0                        # him at the belt end (phase 2)
SIGN_X = QH - 1250.0
BELT0 = (QH - 2700.0, FLOOR_Y - 2000.0)
BELT1 = (QH - 400.0, FLOOR_Y - 800.0)  # the end of the belt (rocks come off here)
CATCH = (QH - 345.0, 860.0)            # his left hand under the belt end
HER_Q = QH + 360.0
KIDS_Q = [QH + 880.0, QH + 1400.0, QH + 1920.0, QH + 2440.0]
JERRY_Q = QH + 3350.0
BOULDER_J = JERRY_Q - 700.0            # the boulder Jerry swallows
BX = 320000000.0                       # ROCK BOTTOM
BH = BX                                # him (hip x) at the bottom
RB_SIGN = BX + 820.0
SHX = 315000000.0                      # the shaft (screen-space background)

# ================================================================ timeline
T_READ = 0.3
T_PEB = 1.55; T_US0 = 2.05; T_LR = 2.45
RUN0 = 2.75; RUN_D = 0.9
CUT_Q = 3.9; SKID = 4.35
ARR = [4.45, 4.75, 5.05, 5.35, 5.65]   # HER, kid 0..3 skid in
JER0, JER1 = 5.9, 7.0
T_SIGN = 7.25
CUT_PICK = 8.7; T_CROUCH = 8.85; T_PICK = 9.15; T_HOLD = 9.45; T_EAT1 = 10.3
T_BROW = 11.35; T_BOOM = 11.65
CUT_ALL = 12.9; EAT_HER = 13.2; EAT_K = [13.6, 13.9, 14.2, 14.5]
J_PITCH0 = 14.65; J_BITE = 15.05; J_GULP = 15.5
T_ALLLOOK = 15.85; T_US1 = 16.25
PULL_B = 16.55; POP_B = PULL_B + 2.1
CUT_TIE = 19.05
T_BELT = 19.35; T_BELTSTOP = 26.1
DROPS1 = [19.95, 20.65, 21.25, 21.75, 22.2, 22.6, 22.95]
T_STEP = 23.25
def _launches():
    out, tt = [], 23.55
    while tt < 26.0:
        out.append(tt); tt += lerp(0.30, 0.06, ramp(tt, 23.55, 25.3) ** 1.2)
    return out
LAUNCH2 = _launches()
FLY2 = 0.2                             # rock flight time end -> mouth (phase 2)
T_CRK0 = 24.0
T_LEAN = 24.8
T_BROLL1 = 27.4; T_BDROP = 27.95; T_BHIT = 28.15
CUT_FULL = 28.2; T_GULP2 = 28.35
T_CRACK = 29.05; T_LOOKD = 29.3; T_US2 = 29.8
T_GRAB = 30.15; T_FALL = 30.35
CUT_SHAFT = 31.0
T_DIGSIGN = 32.2; T_SKULL = 33.45; T_DIAM = 34.6; T_HOT = 35.2
CUT_BOTTOM = 36.6; T_IMP = 36.8
T_SIT = 39.4; T_SIGNLOOK = 40.0; T_US3 = 40.6
T_PEB2 = 41.1; T_BONK = 41.45; T_INHAND = 41.85; T_LOOKP = 42.05; T_US4 = 42.6; T_EAT2 = 43.2
T_BROW2 = 44.25; T_BOOM2 = 44.55
CUT_ASK = 45.6
T_ASK = 45.8; ASK_HOLD = 8.3
T_END = T_ASK + 6.9 + ASK_HOLD

BOUNDS = [("town", CUT_Q), ("quarry", CUT_SHAFT), ("shaft", CUT_BOTTOM)]
def mode(t):
    for name, c in BOUNDS:
        if t < c - FR: return name
    return "bottom"

# ================================================================ rocks
ROCK_COL = (0.64, 0.61, 0.58)
def rock(cr, x, y, r, sid, ang=0.0, col=ROCK_COL, lw=4):
    rr = random.Random(sid)
    n = 7
    pts = []
    for k in range(n):
        a = ang + 2 * math.pi * k / n + rr.uniform(-0.2, 0.2)
        d = r * rr.uniform(0.78, 1.08)
        pts.append((x + d * math.cos(a), y + d * math.sin(a) * 0.86))
    sk_poly(cr, pts, lw, sid=sid, fill=col, amp=0.25)
    if r > 40:
        sketch_line(cr, [(x - r * 0.3, y - r * 0.2), (x + r * 0.1, y - r * 0.35)], 3, sid=sid + 1, amp=0.2, alpha=0.5)

def belt_pt(s):
    return (lerp(BELT0[0], BELT1[0], s), lerp(BELT0[1], BELT1[1], s))

BELT_V = 0.18                           # belt lengths per second
def belt_tau(t):
    return min(max(t, T_BELT), T_BELTSTOP)

def rock_arrivals():
    """(time the rock reaches the belt end, kind, index)"""
    a = [(d - 0.28, "catch", i) for i, d in enumerate(DROPS1)]
    a += [(l, "fly", i) for i, l in enumerate(LAUNCH2)]
    return a
ARRIVALS = rock_arrivals()
EAT_TIMES = sorted([d + 0.24 for d in DROPS1] + [l + FLY2 for l in LAUNCH2])
N_EAT = len(EAT_TIMES)

def eaten(t):
    n = 0
    for e in EAT_TIMES:
        if t >= e: n += 1
    return n

def belly_b(t):
    if t < EAT_TIMES[0]: return 0.0
    if mode(t) == "bottom":
        if t < T_IMP: return 1.3
        u = ramp(t, T_IMP, T_IMP + 0.18, "linear")
        return 1.3 * (1 - u)
    if t >= T_BHIT: return 1.3
    return 0.95 * eaten(t) / N_EAT

def belt(cr, t, sid=60000):
    (x0, y0), (x1, y1) = BELT0, BELT1
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang), math.cos(ang)            # down-normal
    th = 70
    # legs
    for s in (0.12, 0.42, 0.72, 0.95):
        bx, by = belt_pt(s)
        for d in (-40, 40):
            sketch_line(cr, [(bx + d, by + th), (bx + d * 2.2, FLOOR_Y)], 9, sid=sid + int(s * 100) + d, amp=0.1, color=(0.35, 0.33, 0.30))
        sketch_line(cr, [(bx - 40, by + th + (FLOOR_Y - by) * 0.5), (bx + 40, by + th + (FLOOR_Y - by) * 0.5)], 6, sid=sid + 200 + int(s * 100), amp=0.1, color=(0.35, 0.33, 0.30))
    # the frame + belt
    pts = [(x0, y0), (x1, y1), (x1 + nx * th, y1 + ny * th), (x0 + nx * th, y0 + ny * th)]
    sk_poly(cr, pts, 6, sid=sid + 1, fill=(0.93, 0.70, 0.20), amp=0.2)
    sketch_line(cr, [(x0, y0 - 6), (x1, y1 - 6)], 10, sid=sid + 2, amp=0.1, color=(0.12, 0.12, 0.14))
    # tread marks moving
    tau = belt_tau(t)
    L_ = math.hypot(x1 - x0, y1 - y0)
    off = (tau * BELT_V * L_) % 120
    for k in range(int(L_ // 120) + 1):
        d = k * 120 + off
        if d > L_: continue
        px, py = x0 + (x1 - x0) * d / L_, y0 + (y1 - y0) * d / L_
        sketch_line(cr, [(px + nx * 10, py + ny * 10), (px + nx * 55, py + ny * 55)], 4, sid=sid + 10 + k % 9, amp=0.1, alpha=0.5)
    sk_circ(cr, x1 + nx * th / 2, y1 + ny * th / 2, th / 2 + 6, 5, sid=sid + 3, fill=(0.35, 0.33, 0.30))
    sk_circ(cr, x1 + nx * th / 2, y1 + ny * th / 2, 10, 3, sid=sid + 4, fill=(0.8, 0.8, 0.8))
    # rocks riding on the belt
    for (ta, kind, i) in ARRIVALS:
        s = 1.0 - (ta - tau) * BELT_V
        if s < 0.02 or s > 1.0 or (t >= ta and tau >= ta): continue
        if t >= ta: continue
        px, py = belt_pt(s)
        r = 30 + 6 * ((i * 7) % 3)
        rock(cr, px + nx * -r * 0.8, py - r * 0.8, r, sid=sid + 300 + (i % 40) + (0 if kind == "catch" else 50))
    # the boulder
    if t >= T_BELTSTOP - 0.6 and t < T_BDROP:
        s = lerp(0.55, 1.0, smooth(ramp(t, T_BELTSTOP - 0.6, T_BROLL1)))
        px, py = belt_pt(s)
        wob = 0.0
        if t >= T_BROLL1: wob = 0.18 * math.sin((t - T_BROLL1) * 22) * (0.5 + ramp(t, T_BROLL1, T_BDROP))
        R = 125
        cr.save(); cr.translate(px, py - 6); cr.rotate(wob + s * 4); rock(cr, 0, -R, R, sid=sid + 400, col=(0.58, 0.55, 0.52), lw=6)
        cr.restore()

def boulder_fall(cr, t, p):
    if T_BDROP <= t < CUT_FULL - FR:
        u = ramp(t, T_BDROP, T_BHIT, "inn")
        x0, y0 = BELT1[0], BELT1[1] - 131
        hx, hy = p["head"]
        x = lerp(x0, hx - 70, u); y = lerp(y0, hy - 10, u) - 120 * math.sin(math.pi * u)
        rock(cr, x, y, 125, sid=60400, col=(0.58, 0.55, 0.52), lw=6)

def sign_board(cr, x, top, w, h, lines, sizes, colors, sid, post_h=None):
    yb = FLOOR_Y
    for d in (-1, 1):
        sk_rect(cr, x + d * w * 0.35 - 14, top + h - 20, x + d * w * 0.35 + 14, yb - 10, 3, sid=sid + (d > 0), fill=(0.55, 0.40, 0.28))
    sk_rect(cr, x - w / 2, top, x + w / 2, top + h, 6, sid=sid + 2, fill=(0.98, 0.95, 0.85))
    n = len(lines); y = top + h / (n + 1)
    for j, (ln, sz, col) in enumerate(zip(lines, sizes, colors)):
        draw_text(cr, ln, x, top + h * (j + 1) / (n + 1), sz, color=col)

# ================================================================ worlds
def bands(cr, vx0, vy0, vx1, vy1, c_top, c_bot, y_top, y_bot, step=140):
    for k in range(int((vy1 - vy0) // step) + 2):
        y = vy0 + k * step
        u = min(1.0, max(0.0, (y - y_top) / (y_bot - y_top)))
        cr.rectangle(vx0 - 10, y, vx1 - vx0 + 20, step + 1); cr.set_source_rgb(*lerp(c_top, c_bot, u)); cr.fill()

def quarry_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    bands(cr, vx0, vy0, vx1, vy1, (0.60, 0.77, 0.95), (0.90, 0.91, 0.92), FLOOR_Y - 3500, FLOOR_Y - 900)
    # terraced quarry walls (3 layers)
    W = 700
    for i, (H, col) in enumerate(((1900, (0.80, 0.76, 0.71)), (1350, (0.72, 0.68, 0.63)), (780, (0.65, 0.60, 0.56)))):
        j0 = int((vx0 - QX) // W) - 1; j1 = int((vx1 - QX) // W) + 1
        for j in range(j0, j1 + 1):
            h = H + 140 * ((j * 7 + i * 3) % 4)
            x = QX + j * W
            cr.rectangle(x, FLOOR_Y - h, W + 1, h); cr.set_source_rgb(*col); cr.fill()
            sketch_line(cr, [(x, FLOOR_Y - h), (x + W, FLOOR_Y - h)], 5, sid=61000 + (j * 3 + i) % 50, amp=0.2, alpha=0.8)
            hp = H + 140 * (((j - 1) * 7 + i * 3) % 4)
            sketch_line(cr, [(x, FLOOR_Y - h), (x, FLOOR_Y - hp)], 5, sid=61100 + (j * 3 + i) % 50, amp=0.2, alpha=0.8)
            for k in range(2):   # drill lines on the faces
                xx = x + 180 + 300 * k
                sketch_line(cr, [(xx, FLOOR_Y - h + 40), (xx + 20, FLOOR_Y - h + 160)], 3, sid=61200 + (j * 5 + k + i) % 50, amp=0.2, alpha=0.35)
    # the floor: gravel
    cr.rectangle(vx0 - 10, FLOOR_Y, vx1 - vx0 + 20, max(10, vy1 - FLOOR_Y + 10)); cr.set_source_rgb(0.82, 0.78, 0.72); cr.fill()
    sketch_line(cr, [(vx0 - 10, FLOOR_Y), (vx1 + 10, FLOOR_Y)], 6, sid=61300, amp=0.2)
    g0 = int(vx0 // 70) - 1
    for k in range(int((vx1 - vx0) // 70) + 3):
        gx = (g0 + k) * 70
        h = (gx // 70 * 2654435761) % 1000 / 1000.0
        cr.arc(gx + 30 * h, FLOOR_Y + 30 + 120 * ((h * 7) % 1), 6 + 6 * h, 0, 2 * math.pi)
    cr.set_source_rgba(0.45, 0.42, 0.38, 0.5); cr.fill()
    # loose boulders
    for j, (bx, r) in enumerate(((QH - 1800, 120), (QH - 2400, 80), (QH + 3500, 150), (QH + 4100, 90))):
        if vx0 - 200 < bx < vx1 + 200: rock(cr, bx, FLOOR_Y - r * 0.8, r, sid=61400 + 3 * j)
    if t < J_BITE and vx0 - 200 < BOULDER_J < vx1 + 200:
        rock(cr, BOULDER_J, FLOOR_Y - 90, 110, sid=61420, col=(0.58, 0.55, 0.52), lw=6)
    belt(cr, t)
    if vx0 - 700 < SIGN_X < vx1 + 700:
        sign_board(cr, SIGN_X, FLOOR_Y - 1560, 1000, 560, ["GEOLOGISTS RECOMMEND", "1 SMALL ROCK", "PER DAY"],
                   [60, 96, 60], [(60, 60, 70), (190, 50, 50), (60, 60, 70)], sid=61500)
    cracks(cr, t)

def crack_len(t):
    if t < T_CRK0: return 0.0
    if t < T_CRACK: return 350 * ramp(t, T_CRK0, T_CRACK - 0.2, "linear")
    return lerp(350, 900, ramp(t, T_CRACK, T_CRACK + 0.25))

def cracks(cr, t):
    L_ = crack_len(t)
    if L_ <= 0: return
    cx = QS
    for d in (-1, 1):
        pts = [(cx, FLOOR_Y + 4)]
        x, y = cx, FLOOR_Y + 4
        k = 0
        while abs(x - cx) < L_:
            x += d * 70; y = FLOOR_Y + 4 + (28 if k % 2 else 6) + (k % 3) * 8; k += 1
            pts.append((min(x, cx + L_) if d > 0 else max(x, cx - L_), y))
        sketch_line(cr, pts, 6, sid=61600 + (d > 0), amp=0.1)
        if L_ > 300:   # a branch
            sketch_line(cr, [(cx + d * 210, FLOOR_Y + 30), (cx + d * 280, FLOOR_Y + 110), (cx + d * 360, FLOOR_Y + 140)], 5, sid=61610 + (d > 0), amp=0.1)

def hole(cr, t):
    if t < T_FALL: return
    k = back_out(ramp(t, T_FALL, T_FALL + 0.12), 1.3)
    sk_ell(cr, QS, FLOOR_Y + 20, 330 * k, 46 * k, 5, sid=61700, fill=(0.05, 0.04, 0.04))

def ground_front(cr, t):
    """repaint the gravel in front of him while he drops through the hole."""
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 10, FLOOR_Y + 44, vx1 - vx0 + 20, vy1 - FLOOR_Y); cr.set_source_rgb(0.82, 0.78, 0.72); cr.fill()
    cr.save(); cr.translate(QS, FLOOR_Y + 20); cr.scale(1.0, 46 / 330)
    cr.arc(0, 0, 330, 0.0, math.pi); cr.restore()
    cr.set_source_rgb(0.05, 0.04, 0.04); cr.fill()
    cr.save(); cr.translate(QS, FLOOR_Y + 20); cr.scale(1.0, 46 / 330)
    cr.arc(0, 0, 330, 0.0, math.pi); cr.restore()
    cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    cracks(cr, t)

def screen_space(cr):
    cr.save(); cr.identity_matrix()

SHAFT_V = 2400.0
def shaft_bg(cr, t):
    screen_space(cr)
    D = (t - CUT_SHAFT) * SHAFT_V
    # the soil, in bands that rush upward
    for k in range(16):
        dep = math.floor(D / 160) * 160 + (k - 1) * 160 - 960
        y = 960 + dep - D
        u = min(1.0, max(0.0, dep / 13000))
        if u < 0.35: col = lerp((0.58, 0.43, 0.30), (0.46, 0.36, 0.28), u / 0.35)
        elif u < 0.7: col = lerp((0.46, 0.44, 0.44), (0.40, 0.38, 0.40), (u - 0.35) / 0.35)
        else: col = lerp((0.40, 0.38, 0.40), (0.62, 0.25, 0.12), (u - 0.7) / 0.3)
        cr.rectangle(0, y, 1080, 161); cr.set_source_rgb(*col); cr.fill()
        # pebbles / strata
        rr = random.Random(int(dep // 160) + 7)
        for j in range(4):
            cr.arc(rr.uniform(20, 1060), y + rr.uniform(10, 150), rr.uniform(6, 16), 0, 2 * math.pi)
        cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()
    # the shaft walls (darker either side)
    for x0, x1 in ((0, 150), (930, 1080)):
        cr.rectangle(x0, 0, x1 - x0, 1920); cr.set_source_rgba(0, 0, 0, 0.25); cr.fill()
    sketch_line(cr, [(150, 0), (150, 1920)], 6, sid=62000, amp=0.3)
    sketch_line(cr, [(930, 0), (930, 1920)], 6, sid=62001, amp=0.3)
    def at(tc): return 960 + (tc - CUT_SHAFT) * SHAFT_V - D        # screen y of a thing he passes at tc
    # roots near the top
    for j in range(5):
        y = at(31.25 + 0.12 * j)
        if -200 < y < 2100:
            xs = 150 if j % 2 == 0 else 930; d = 1 if xs == 150 else -1
            sketch_line(cr, [(xs, y), (xs + d * 90, y + 40), (xs + d * 150, y + 120), (xs + d * 170, y + 200)], 6, sid=62010 + j, amp=0.3,
                        color=(0.35, 0.24, 0.16))
    # NEVER DIG STRAIGHT DOWN
    y = at(T_DIGSIGN)
    if -400 < y < 2300:
        cr.save(); cr.translate(250, y); cr.rotate(-0.12)
        sk_rect(cr, -150, -14, 40, 14, 3, sid=62020, fill=(0.55, 0.40, 0.28))
        sk_rect(cr, -90, -150, 330, 110, 6, sid=62021, fill=(0.90, 0.78, 0.55))
        draw_text(cr, "NEVER DIG", 120, -70, 64, color=(60, 40, 30))
        draw_text(cr, "STRAIGHT DOWN", 120, 30, 54, color=(170, 40, 40))
        cr.restore()
    # the T. rex fossil (right wall)
    y = at(T_SKULL)
    if -800 < y < 2700:
        fossil(cr, 760, y)
    # diamonds in blocky ore
    for j, (x, dt) in enumerate(((260, 0.0), (820, 0.25), (300, 0.5), (780, 0.7))):
        y = at(T_DIAM + dt)
        if -200 < y < 2100:
            ore(cr, x, y, sid=62100 + 10 * j)
    # heat glow from below
    if t > T_HOT - 0.4:
        k = ramp(t, T_HOT - 0.4, CUT_BOTTOM, "linear")
        g = cairo.LinearGradient(0, 1920, 0, 600)
        g.add_color_stop_rgba(0, 1.0, 0.45, 0.1, 0.65 * k); g.add_color_stop_rgba(1, 1.0, 0.45, 0.1, 0.0)
        cr.rectangle(0, 600, 1080, 1320); cr.set_source(g); cr.fill()
    # speed lines
    for i in range(9):
        x = 190 + (i * 97) % 700; yy = 1920 - ((t * 4800 + i * 331) % 2300)
        sketch_line(cr, [(x, yy), (x, yy + 240)], 4, sid=62200 + i, amp=0.2, color=(1, 1, 1), alpha=0.45)
    cr.restore()

BONE = (0.95, 0.93, 0.86)
def fossil(cr, x, y):
    """a T. rex skeleton lying in the rock, skull at (x, y) facing left (toward the shaft)."""
    # spine + ribs going off right/down
    spine = [(x + 120, y + 30), (x + 260, y + 90), (x + 420, y + 200), (x + 560, y + 360), (x + 650, y + 560)]
    sketch_line(cr, spine, 16, sid=62300, amp=0.1, color=BONE)
    sketch_line(cr, spine, 4, sid=62301, amp=0.1, alpha=0.6)
    for k in range(5):
        bx, by = spine[1][0] + 60 * k, spine[1][1] + 40 * k + 20 * k * k / 4
        sketch_line(cr, [(bx, by), (bx - 60, by + 150), (bx - 20, by + 230)], 12, sid=62310 + k, amp=0.1, color=BONE)
    # skull
    pts = [(x - 230, y - 20), (x - 180, y - 110), (x - 20, y - 150), (x + 130, y - 120), (x + 170, y - 20), (x + 120, y + 60),
           (x - 60, y + 80), (x - 230, y + 40)]
    sk_poly(cr, pts, 5, sid=62320, fill=BONE, amp=0.2)
    sk_ell(cr, x + 40, y - 70, 38, 42, 4, sid=62321, fill=(0.15, 0.12, 0.12))   # eye socket
    sk_ell(cr, x - 160, y - 60, 16, 12, 3, sid=62322, fill=(0.15, 0.12, 0.12))  # nostril
    for k in range(7):   # teeth
        tx = x - 210 + 40 * k
        sk_poly(cr, [(tx, y + 30), (tx + 14, y + 72), (tx + 28, y + 34)], 2, sid=62330 + k, fill=(1, 1, 1))
    sketch_line(cr, [(x - 230, y + 30), (x + 100, y + 40)], 4, sid=62340, amp=0.1)

def ore(cr, x, y, sid):
    s = 120
    sk_rect(cr, x - s, y - s, x + s, y + s, 4, sid=sid, fill=(0.50, 0.50, 0.52))
    for j, (dx, dy) in enumerate(((-55, -45), (45, -10), (-20, 55), (60, 60))):
        pts = [(x + dx, y + dy - 26), (x + dx + 22, y + dy), (x + dx, y + dy + 26), (x + dx - 22, y + dy)]
        sk_poly(cr, pts, 3, sid=sid + 1 + j, fill=(0.40, 0.92, 0.95))
    if True:
        cr.arc(x + 45, y - 10, 46, 0, 2 * math.pi); cr.set_source_rgba(0.6, 1.0, 1.0, 0.25); cr.fill()

def bottom_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    bands(cr, vx0, vy0, vx1, vy1, (0.10, 0.08, 0.09), (0.30, 0.25, 0.23), FLOOR_Y - 3000, FLOOR_Y - 200)
    # cave wall texture
    for k in range(int((vx1 - vx0) // 420) + 2):
        x = vx0 - (vx0 % 420) + k * 420
        sketch_line(cr, [(x, FLOOR_Y - 900), (x + 120, FLOOR_Y - 1300), (x + 60, FLOOR_Y - 1700)], 4, sid=63000 + k % 20, amp=0.3,
                    color=(0.05, 0.04, 0.04), alpha=0.5)
    # stalactites
    for k in range(int((vx1 - vx0) // 300) + 2):
        x = vx0 - (vx0 % 300) + k * 300
        h = 200 + 140 * ((int(x // 300) * 7) % 3)
        top = vy0 - 10
        sk_poly(cr, [(x - 70, top), (x + 70, top), (x + 5, top + h)], 4, sid=63100 + k % 20, fill=(0.22, 0.19, 0.18))
    # the light from the hole far above
    cr.move_to(BH - 220, vy0 - 10); cr.line_to(BH + 220, vy0 - 10); cr.line_to(BH + 520, FLOOR_Y); cr.line_to(BH - 520, FLOOR_Y)
    cr.close_path(); cr.set_source_rgba(1.0, 0.95, 0.75, 0.18); cr.fill()
    # floor
    cr.rectangle(vx0 - 10, FLOOR_Y, vx1 - vx0 + 20, max(10, vy1 - FLOOR_Y + 10)); cr.set_source_rgb(0.36, 0.31, 0.28); cr.fill()
    sketch_line(cr, [(vx0 - 10, FLOOR_Y), (vx1 + 10, FLOOR_Y)], 6, sid=63200, amp=0.2)
    cr.save(); cr.translate(BH, FLOOR_Y + 10); cr.scale(1.0, 0.12)
    cr.arc(0, 0, 640, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(1.0, 0.95, 0.75, 0.12); cr.fill()
    # glowing crystals
    for j, (cx, h) in enumerate(((BX - 1300, 260), (BX - 1150, 180), (BX + 1500, 300), (BX + 1650, 200))):
        if vx0 - 300 < cx < vx1 + 300:
            cr.arc(cx, FLOOR_Y - h * 0.4, h * 0.9, 0, 2 * math.pi); cr.set_source_rgba(0.5, 0.9, 1.0, 0.12); cr.fill()
            sk_poly(cr, [(cx - 40, FLOOR_Y), (cx - 30, FLOOR_Y - h * 0.7), (cx, FLOOR_Y - h), (cx + 30, FLOOR_Y - h * 0.7), (cx + 40, FLOOR_Y)],
                    4, sid=63300 + j, fill=(0.55, 0.88, 0.98))
    if vx0 - 700 < RB_SIGN < vx1 + 700:
        sign_board(cr, RB_SIGN, FLOOR_Y - 900, 560, 300, ["ROCK", "BOTTOM"], [92, 92], [(60, 40, 30), (60, 40, 30)], sid=63400)
    # the crater
    if t >= T_IMP:
        O.draw_crater(cr, BH + 120, 2.0, t, smoke=max(0.0, 1.0 - ramp(t, T_IMP + 1.0, T_IMP + 3.0)))

def world(cr, t):
    m = mode(t)
    if m == "town": E52.town(cr, TF52)
    elif m == "quarry": quarry_world(cr, t)
    elif m == "shaft": shaft_bg(cr, t)
    else: bottom_world(cr, t)

# ================================================================ the family (quarry)
def arrive_x(t, t0, target, frm=None):
    frm = target - 2600 if frm is None else frm
    u = ramp(t, t0, t0 + 0.6, "out")
    return lerp(frm, target, u)

def kid_rock_t(i): return EAT_K[i]

def family(cr, t, p):
    if mode(t) != "quarry": return
    hx, hy = p["head"]
    looks_him = t >= T_ALLLOOK
    # HER
    if t >= ARR[0]:
        x = arrive_x(t, ARR[0], HER_Q)
        hop = 26 * abs(math.sin((t - ARR[0]) * 9)) * (1 - ramp(t, ARR[0] + 0.5, ARR[0] + 0.6))
        reach = None; smile = 0.4; mo = 0.0; lean = 0.0
        ahx, ahy = alien_head(x, FLOOR_Y, 1.25)
        if EAT_HER - 0.45 <= t < EAT_HER + 0.05:
            reach = (ahx + 10, ahy + 70); mo = 0.6
            rock(cr, ahx + 15, ahy + 60, 22, sid=64000)
        if EAT_HER <= t < EAT_HER + 0.9: mo = 0.3 * abs(math.sin((t - EAT_HER) * 18)); smile = 0.7
        crunch_text(cr, ahx, ahy - 330, EAT_HER, t, size=200)
        look = (-0.9, 0.2) if (t < CUT_ALL or looks_him) else (0.2, 0.2)
        if T_LEAN <= t < CUT_FULL: lean = 0.12 * smooth(ramp(t, T_LEAN, T_LEAN + 0.4)); look = (-0.9, 0.5)
        if T_GRAB <= t:   # the stretchy grab
            u = ramp(t, T_GRAB, T_GRAB + 0.15, "out")
            tgt = (QS + 60, lerp(820, 600, ramp(t, T_FALL, T_FALL + 0.3)))
            reach = (lerp(x + 60, tgt[0], u), lerp(FLOOR_Y - 250, tgt[1], u))
            look = (-1.0, 0.6)
        alien(cr, x, FLOOR_Y - hop, 1.25, look=look, reach=reach, smile=smile, lean=lean, sid=48000, mouth_open=mo)
    for i in range(4):
        if t < ARR[1 + i]: continue
        x = arrive_x(t, ARR[1 + i], KIDS_Q[i])
        hop = 30 * abs(math.sin((t - ARR[1 + i]) * 8 + i)) * (1 - ramp(t, ARR[1 + i] + 0.5, ARR[1 + i] + 0.6))
        ahx, ahy = alien_head(x, FLOOR_Y, ADULT)
        reach = None; smile = 0.35
        te = kid_rock_t(i)
        if te - 0.4 <= t < te + 0.05:
            reach = (ahx + 30, ahy + 150)
            rock(cr, ahx + 40, ahy + 140, 34, sid=64010 + i)
        if te <= t < te + 0.8: smile = 0.7
        crunch_text(cr, ahx, ahy - 420, te, t, size=200)
        look = (-0.9, 0.3) if looks_him or t < CUT_ALL else (0.1, 0.2)
        if T_LEAN <= t < CUT_FULL: look = (-1.0, 0.6)
        kid(cr, t, i, x, FLOOR_Y - hop, ADULT, False, look=look, reach=reach, cap_on=False, smile=smile)

def jerry(cr, t):
    if mode(t) != "quarry" or t < JER0: return
    u = ramp(t, JER0, JER1, "linear")
    X = lerp(JERRY_Q + 3200, JERRY_Q, u)
    walk = (t - JER0) * 1.6 if t < JER1 else 0.0
    st = dict(O.DINO); st.update(s=1.8, look=(-0.7, 0.4), smile=0.8, lid=0.0, mouth=0.0, arms=0.0, walk=walk)
    pitch = 0.0
    if J_PITCH0 <= t < J_GULP + 0.6:
        pitch = 0.75 * smooth(ramp(t, J_PITCH0, J_BITE)) * (1 - smooth(ramp(t, J_BITE + 0.1, J_GULP)))
        if t < J_BITE: st["mouth"] = 0.9 * ramp(t, J_PITCH0 + 0.1, J_BITE - 0.05)
    if t >= T_ALLLOOK: st["look"] = (-1.0, 0.4)
    if T_LEAN <= t < CUT_FULL: st["look"] = (-1.0, 0.6); st["smile"] = 0.2
    O.draw_trex(cr, X, st, t, face=-1, pitch=pitch)
    if J_BITE <= t < J_GULP:   # the boulder in his jaws, then the lump going down
        mx, my = O.trex_pt(X, st, face=-1, pitch=pitch, which="mouth")
        mx = X + mx if abs(mx) < 50000 else mx
        rock(cr, mx, my, 90 * (1 - 0.3 * ramp(t, J_BITE, J_GULP)), sid=61420, col=(0.58, 0.55, 0.52), lw=6)

# ================================================================ him: props
def bib(cr, p, sid=64500):
    nx, ny = p["neck"]
    b = belly_b_cur[0]
    w = 80 + 40 * b
    sketch_line(cr, [(nx - 40, ny + 6), (nx + 40, ny + 6)], 4, sid=sid, amp=0.1)
    pts = [(nx - 55, ny + 14), (nx + 55, ny + 14), (nx + w, ny + 120 + 60 * b), (nx + w * 0.7, ny + 200 + 90 * b),
           (nx - w * 0.7, ny + 200 + 90 * b), (nx - w, ny + 120 + 60 * b)]
    sk_poly(cr, pts, 5, sid=sid + 1, fill=(1, 1, 1), amp=0.2)
    sk_circ(cr, nx, ny + 110 + 60 * b, 26, 3, sid=sid + 2, fill=None)
    draw_text(cr, "R", nx, ny + 110 + 60 * b, 34, color=(60, 60, 70))

def bib_in_hand(cr, x, y, s, t, p):
    mx, my = p["rhand"]
    cr.save(); cr.translate(mx, my - 40); cr.rotate(0.15)
    sk_poly(cr, [(-60, -30), (60, -30), (80, 80), (50, 140), (-50, 140), (-80, 80)], 5, sid=64510, fill=(1, 1, 1), amp=0.2)
    sk_circ(cr, 0, 60, 24, 3, sid=64511, fill=None)
    draw_text(cr, "R", 0, 60, 30, color=(60, 60, 70))
    cr.restore()

belly_b_cur = [0.0]
def rock_belly(cr, p, b, t):
    if b < 0.02: return
    wob = 0.0
    if mode(t) == "bottom" and t < T_IMP + 0.5: wob = math.sin((t - T_IMP) * 40) * (1 - ramp(t, T_IMP, T_IMP + 0.5))
    O.draw_belly(cr, p, b, wob_=wob)
    (cx, cy), r = O.belly_geom(p, b)
    cr.save(); cr.arc(cx, cy, r * 0.9, 0, 2 * math.pi); cr.clip()
    n = min(9, int(2 + 7 * b))
    rr = random.Random(5)
    for k in range(n):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0.1, 0.65) * r
        sk_poly(cr, [(cx + d * math.cos(a) + r * 0.16 * math.cos(a + j * 1.3), cy + d * math.sin(a) + r * 0.14 * math.sin(a + j * 1.3))
                     for j in range(5)], 3, sid=64600 + k, fill=None, amp=0.3)
    cr.restore()

def crunch_text(cr, x, y, t0, t, size=110, word="CRUNCH", sid=0):
    if t0 <= t < t0 + 0.5:
        q = ramp(t, t0, t0 + 0.5)
        k = back_out(ramp(t, t0, t0 + 0.12), 1.8)
        cr.save(); cr.translate(x, y - 50 * q); cr.rotate(-0.12); cr.scale(max(0.05, k), max(0.05, k))
        draw_text(cr, word, 0, 0, size, color=(70, 70, 80), alpha=1 - ramp(t, t0 + 0.35, t0 + 0.5))
        cr.restore()

def mouth_pt(p):
    hx, hy = p["head"]
    tn = p.get("turn", 0.0)
    return (hx + 40 * tn, hy + 58)

def props_main(cr, t, p, ly):
    m = mode(t)
    hx, hy = p["head"]
    b = belly_b(t); belly_b_cur[0] = b
    if m == "town" and ly == "back":
        rock(cr, PEB_X, FLOOR_Y - 14, 24, sid=65000)
    if m == "quarry":
        if ly == "back":
            jerry(cr, t)
            family(cr, t, p)
            if T_FALL <= t: hole(cr, t)
            if CUT_TIE - FR <= t < T_STEP + 0.3:   # (nothing on the ground)
                pass
        if ly == "front":
            # the pebble
            if CUT_PICK - FR <= t < T_EAT1:
                if t < T_PICK: rock(cr, QH + 160, FLOOR_Y - 12, 18, sid=65001)
                else:
                    rx, ry = p["rhand"]; rock(cr, rx, ry - 14, 18, sid=65001)
            crunch_text(cr, hx - 260, hy - 120, T_EAT1, t)
            # his rocks (phase 1: caught in the left hand, then eaten)
            for i, d in enumerate(DROPS1):
                if d - 0.28 <= t < d:
                    u = ramp(t, d - 0.28, d, "inn")
                    x = lerp(BELT1[0] + 10, CATCH[0], u); y = lerp(BELT1[1] - 30, CATCH[1] - 30, u)
                    rock(cr, x, y, 30, sid=65100 + i)
                elif d <= t < d + 0.24:
                    lx, ly_ = p["lhand"]; rock(cr, lx, ly_ - 26, 30, sid=65100 + i)
                if i < 3: crunch_text(cr, hx - 250, hy - 170, d + 0.24, t, size=90, sid=i)
            # phase 2: they fly straight in
            for i, l in enumerate(LAUNCH2):
                if l <= t < l + FLY2:
                    u = ramp(t, l, l + FLY2, "linear")
                    mx, my = mouth_pt(p)
                    x = lerp(BELT1[0] + 10, mx, u); y = lerp(BELT1[1] - 28, my, u) - 60 * math.sin(math.pi * u)
                    rock(cr, x, y, 26 + 6 * (i % 3), sid=65200 + i % 40)
            if T_STEP + 0.4 <= t < T_BELTSTOP:
                crunch_text(cr, hx - 260 + 40 * math.sin(t * 9), hy - 200, math.floor(t / 0.5) * 0.5, t, size=90 + 40 * ramp(t, 23.5, 26.0))
            if CUT_TIE - FR <= t < T_FALL + 0.5 or (t >= T_FALL):
                pass
            boulder_fall(cr, t, p)
            if T_GULP2 <= t < T_GULP2 + 0.5:
                crunch_text(cr, hx - 260, hy - 160, T_GULP2, t, size=120, word="GULP")
            if T_CRACK <= t < T_CRACK + 0.5:
                crunch_text(cr, QS + 380, FLOOR_Y - 150, T_CRACK, t, size=120, word="CRACK")
    if m == "bottom" and ly == "front":
        burst(cr, t)
        crunch_text(cr, hx - 240, hy - 150, T_EAT2 + 0.25, t)
        if T_IMP <= t < T_IMP + 0.7:
            q = ramp(t, T_IMP, T_IMP + 0.7)
            for j in range(7):
                O.draw_smoke_puff(cr, BH - 700 + 230 * j, FLOOR_Y - 60 - 120 * q, 110 + 170 * q, alpha=0.8 * (1 - q), dark=-0.2)
        # the button pebble
        if T_PEB2 <= t < T_EAT2 + 0.25:
            if t < T_BONK:
                u = ramp(t, T_PEB2, T_BONK, "inn")
                x, y = hx + 10, lerp(hy - 1800, hy - 110, u)
            elif t < T_INHAND:
                u = ramp(t, T_BONK, T_INHAND)
                rx, ry = p["rhand"]
                x = lerp(hx + 10, rx, u); y = lerp(hy - 110, ry - 18, u) - 160 * math.sin(math.pi * u)
            else:
                rx, ry = p["rhand"]; x, y = rx, ry - 18
            rock(cr, x, y, 26, sid=65300)
            if T_BONK <= t < T_BONK + 0.3:
                L.burst_lines(cr, hx + 10, hy - 120, ramp(t, T_BONK, T_BONK + 0.3), r0=40, r1=110, n=8, sid=65310)
    if m == "shaft" and ly == "front":
        pass
    if ly == "front":
        if b > 0.02: rock_belly(cr, p, b, t)
        if (m == "quarry" and t >= CUT_TIE - FR) or m == "shaft" or (m == "bottom" and t < T_IMP):
            bib(cr, p)
        his_cap(cr, t, p)

def his_cap(cr, t, p):
    hx, hy = p["head"]
    if p.get("show", 1.0) < 0.5: return
    cap(cr, hx, hy - 112, s=1.2, ang=p.get("tilt", 0.0) - 0.08)

def fall_front(cr, t, p, ly):
    if ly == "front" and mode(t) == "quarry" and t >= T_FALL:
        ground_front(cr, t)
        # HER's hand closing on air (drawn over the ground mask: it's above the floor anyway)

# ---------------------------------------------------------------- the burst at ROCK BOTTOM
BURST = []
_rr = random.Random(53)
for k in range(26):
    ang = _rr.uniform(-math.pi * 0.95, -math.pi * 0.05)
    sp = _rr.uniform(900, 2300)
    BURST.append((sp * math.cos(ang), sp * math.sin(ang) * _rr.uniform(0.6, 1.0), _rr.uniform(22, 44), _rr.uniform(-6, 6)))
G = 4200.0
def burst(cr, t):
    if t < T_IMP: return
    x0, y0 = BH + 120, FLOOR_Y - 120
    for k, (vx, vy, r, spin) in enumerate(BURST):
        u = t - T_IMP
        # time to land: y0 + vy u + G u^2/2 = FLOOR_Y - r*0.8
        a, b_, c = G / 2, vy, y0 - (FLOOR_Y - r * 0.8)
        tl = (-b_ + math.sqrt(b_ * b_ - 4 * a * c)) / (2 * a)
        uu = min(u, tl)
        x = x0 + vx * uu * (0.35 if abs(vx) > 1500 else 0.55)
        y = y0 + vy * uu + G * uu * uu / 2
        rock(cr, x, y, r, sid=66000 + k, ang=spin * uu)
    # the bib flies off and lands by the sign
    u = min(t - T_IMP, 0.9)
    x = lerp(x0, RB_SIGN - 380, u / 0.9); y = lerp(y0 - 200, FLOOR_Y - 30, u / 0.9) - 700 * math.sin(math.pi * u / 0.9)
    cr.save(); cr.translate(x, y); cr.rotate(0.8 * u if u < 0.9 else 1.45)
    sk_poly(cr, [(-60, -30), (60, -30), (80, 80), (50, 140), (-50, 140), (-80, 80)], 5, sid=64510, fill=(1, 1, 1), amp=0.2)
    cr.restore()

# ================================================================ his body hooks
def shift(p, dx, dy):
    for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
    p["nowalk"] = 1.0

def chew(p, t, t0, dur, rate=9.0, amt=0.35):
    if t0 <= t < t0 + dur:
        p["mouth"] = "auto"
        p["open"] = amt * abs(math.sin((t - t0) * rate))

def hook_pre(t, p):
    m = mode(t)
    if m == "quarry":
        chew(p, t, T_EAT1, 1.0)
        # phase 1: catch with the left hand, to the mouth, crunch
        if T_BELT + 0.3 <= t < T_STEP:
            ox = p["hip"][0] - 540
            hand = (CATCH[0], CATCH[1]); elb = (QH - 190, 900)
            mo = (QH - 40, 712); elb2 = (QH - 170, 880)
            k = 0.0
            for d in DROPS1:
                if d - 0.05 <= t < d + 0.45:
                    if t < d + 0.22: k = smooth(ramp(t, d + 0.02, d + 0.22))
                    else: k = 1 - smooth(ramp(t, d + 0.26, d + 0.45))
            p["lhand"] = lerp(hand, mo, k); p["lelb"] = lerp(elb, elb2, k); p["lhand_t"] = "grip"
            p["turn"] = lerp(-0.5, -0.1, k)
            p["look"] = lerp((-1.0, -0.2), (-0.6, 0.0), k)
            for d in DROPS1: chew(p, t, d + 0.24, 0.4, 14, 0.3)
        if T_STEP + 0.25 <= t < T_BELTSTOP + 0.2:
            p["mouth"] = "auto"
            p["open"] = 0.75 + 0.25 * abs(math.sin(t * 17))
        if T_BELTSTOP + 0.2 <= t < T_BHIT:
            p["mouth"] = "auto"; p["open"] = 0.9
        b = belly_b(t)
        if b > 0.02:
            p["stretch"] = p.get("stretch", 0.0) - 0.10 * b
            p["sweat"] = max(p.get("sweat", 0.0), min(1.0, b * 0.9))
    if m == "bottom":
        chew(p, t, T_EAT2 + 0.25, 1.0)
    if m == "shaft":
        p["curl"] = p.get("curl", 0.0) - 1.1 + 0.2 * math.sin(t * 40)
    return p

def hook_post(t, p):
    m = mode(t)
    if m == "quarry" and T_FALL <= t:
        u = t - T_FALL
        shift(p, 0, 5200 * u * u + 300 * u)
    if m == "shaft":
        shift(p, 12 * math.sin(t * 30), -380 + 8 * math.sin(t * 3))
    if m == "bottom" and t < T_IMP:
        u = ramp(t, CUT_BOTTOM - FR, T_IMP, "inn")
        shift(p, 0, -2600 * (1 - u))
    if m == "bottom" and T_IMP <= t < T_IMP + 0.35:
        shift(p, 0, 30 * math.sin(math.pi * ramp(t, T_IMP, T_IMP + 0.35)) * -1)
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=HXA - 540)
S.auto_blinks = True
S.floor = False
S.card("slane.pex", "everyone eats rocks", "0", t0=0.3)
CAM_A = cam(HXA + 260, 0.50, fs=1520)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)
S.background(world)
S.prop(props_main)
S.prop(fall_front)

# ---------------------------------------------------------------- A: the town
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_PEB, "stand", "deadpan", dur=0.3, turn=0.3, look=(0.7, 1.0), lid=0.3, tilt=0.05)
S.set(T_US0, "stand", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0))
S.set(T_LR, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, HXA + 1400 - 540, RUN_D)
S.camera(RUN0, *cam(HXA + 1200, 0.50, fs=1520), RUN_D, "linear")
S.sfx(RUN0, "whoosh", 0.03, dur=0.4)

# ---------------------------------------------------------------- B: THE QUARRY
CAM_W = cam(QH + 1450, 0.25, fs=1680)
S.cut(CUT_Q - FR, cam=cam(QH + 150, 0.42, fs=1560), x=QH - 1100 - 540)
S.set(CUT_Q - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(CUT_Q, QH - 540, SKID - CUT_Q)
S.set(SKID - 0.05, "skidstop", "deadpan", dur=0.1, ease="snap", turn=0.3, look=(0.6, 0.0), lid=0.4, nowalk=1.0)
S.sfx(SKID - 0.1, "skid", 0.05, dur=0.4)
S.set(SKID + 0.4, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.camera(ARR[0] - 0.1, *CAM_W, 0.6)
for j, a in enumerate(ARR):
    S.sfx(a + 0.45, "skid", 0.03, dur=0.25)
S.set(ARR[1], "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.35)
S.sfx(JER0 + 0.3, "thud", 0.10); S.shake(JER0 + 0.3, 0.2, 7)
S.sfx(JER0 + 0.75, "thud", 0.10); S.shake(JER0 + 0.75, 0.2, 7)
S.sfx(JER1 - 0.05, "thud", 0.12); S.shake(JER1 - 0.05, 0.25, 9)
S.set(JER0 + 0.5, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.4), lid=0.3)
S.set(JER1 + 0.1, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
# the sign
S.camera(T_SIGN, *cam(SIGN_X, 0.62, fs=1840), 0.55)
S.set(T_SIGN, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.6), lid=0.25)

# the first rock
S.cut(CUT_PICK - FR, cam=cam(QH + 60, 0.56, fs=1520))
S.set(CUT_PICK - FR, "stand", "deadpan", dur=0.0, turn=0.3, look=(0.6, 1.0), lid=0.3)
S.set(T_CROUCH, "crouch", "deadpan", dur=0.25, turn=0.3, look=(0.6, 1.0), lid=0.3, relb=(640, 1150), rhand=(700, 1440), rhand_t="grip")
S.sfx(T_PICK, "tok", 0.03)
S.set(T_HOLD, "peb_hold", "deadpan", dur=0.35, turn=0.1, look=(0.5, 0.2), lid=0.3)
S.set(T_HOLD + 0.45, "peb_hold", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_EAT1 - 0.2, "peb_eat", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.35)
S.sfx(T_EAT1, "clack", 0.07); S.sfx(T_EAT1 + 0.05, "chomp", 0.05)
for k in range(3): S.sfx(T_EAT1 + 0.33 * (k + 1), "tok", 0.03)
S.set(T_EAT1 + 0.3, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35)
S.set(T_BROW, "stand", "deadpan", dur=0.45, look=(0.15, 0.0), lid=0.38, skeptic=2.3, brow=0.25, mouth="flat")
S.camera(T_BOOM - 0.05, *cam(QH + 30, 0.88, fs=1400), 0.12, "out")
S.sfx(T_BOOM, "kaboom", 0.14)

# everyone eats
S.cut(CUT_ALL - FR, cam=CAM_W)
S.set(CUT_ALL - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.sfx(EAT_HER, "clack", 0.05)
for i, te in enumerate(EAT_K): S.sfx(te, "clack", 0.05)
S.sfx(J_BITE, "clack", 0.10); S.sfx(J_BITE + 0.03, "chomp", 0.08); S.sfx(J_GULP, "gulp", 0.10)
S.shake(J_GULP, 0.25, 8)
S.set(T_ALLLOOK - 0.2, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.2), lid=0.4)
S.set(T_US1, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.camera(T_ALLLOOK, *cam(QH + 500, 0.36, fs=1600), 0.8)

# the bib
S.cut(PULL_B - 0.2 - FR, cam=cam(QH + 100, 0.52, fs=1520))
S.set(PULL_B - 0.2 - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
deadpan_pull(S, PULL_B, "bib", bib_in_hand, (0, 0), held=True, narrow_w=40)
S.hide("bib", CUT_TIE - FR)

# the belt
CAM_B = cam(QH - 200, 0.54, fs=1540)
S.cut(CUT_TIE - FR, cam=CAM_B)
S.set(CUT_TIE - FR, "stand", "deadpan", dur=0.0, turn=-0.5, look=(-1.0, -0.4), lid=0.35)
S.sfx(CUT_TIE, "pat", 0.04)
S.sfx(T_BELT, "clack", 0.08); S.sfx(T_BELT + 0.05, "rumble", 0.05, dur=T_BELTSTOP - T_BELT)
for d in DROPS1:
    S.sfx(d, "pat", 0.03); S.sfx(d + 0.24, "clack", 0.05); S.sfx(d + 0.27, "chomp", 0.03)
S.camera(DROPS1[2], *cam(QH - 180, 0.60, fs=1520), 3.0, "linear")
# phase 2: face at the belt end
S.xkeys.append((T_STEP, QS - 540, 0.25, "smooth")); S.x = QS - 540
S.set(T_STEP, "belt_face", "deadpan", dur=0.25, look=(-1.0, -0.1), lid=0.35)
S.set(T_STEP + 1.2, "belt_face", "holding_it", dur=1.2, look=(-1.0, 0.0), sweat=0.7)
for j, l in enumerate(LAUNCH2):
    if j % 2 == 0 or l < 24.5: S.sfx(l + FLY2, "clack", lerp(0.05, 0.03, ramp(l, 23.5, 26.0)))
S.camera(T_STEP, *cam(QS - 150, 0.58, fs=1500), 2.6, "linear")
S.sfx(T_CRK0, "squeak", 0.02); S.sfx(T_CRK0 + 0.8, "tok", 0.03); S.sfx(T_CRK0 + 1.4, "tok", 0.03)
S.camera(T_LEAN - 0.3, *cam(QS + 250, 0.42, fs=1560), 0.6)
# the belt stops; the boulder
S.sfx(T_BELTSTOP, "clack", 0.08)
S.camera(T_BELTSTOP + 0.1, *cam(QS - 180, 0.50, fs=1500), 1.2)
S.set(T_BELTSTOP + 0.2, "belt_face", "deadpan", dur=0.4, look=(-1.0, -0.6), lid=0.25)
for k in range(3): S.sfx(T_BROLL1 + 0.15 * k, "tok", 0.03)
S.set(T_BDROP - 0.1, "belt_face", "deadpan", dur=0.2, look=(-0.8, -0.8), lid=0.1, eyescale=1.08)
S.sfx(T_BHIT, "thud", 0.12)
# the gulp
S.cut(CUT_FULL - FR, cam=cam(QS + 60, 0.50, fs=1520))
S.set(CUT_FULL - FR, "stand", "resigned", dur=0.0, turn=0.0, look=(0.0, 0.0), sweat=1.0, lid=0.5)
S.sfx(T_GULP2, "gulp", 0.10)
S.set(T_GULP2 + 0.3, "stand", "holding_it", dur=0.4, look=(0.0, 0.0), sweat=1.0)
S.sfx(T_CRACK, "kaboom", 0.06); S.sfx(T_CRACK, "clack", 0.10); S.shake(T_CRACK, 0.3, 9)
S.set(T_LOOKD, "stand", "deadpan", dur=0.3, look=(0.0, 1.0), lid=0.2, sweat=1.0)
S.set(T_US2, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0), sweat=1.0)
S.camera(T_GRAB - 0.1, *cam(QS + 250, 0.42, fs=1560), 0.25)
S.sfx(T_GRAB, "boing", 0.04); S.sfx(T_FALL, "kaboom", 0.10); S.shake(T_FALL, 0.35, 10)
S.set(T_FALL, "flail", "surprised", dur=0.1, ease="snap", look=(0.0, -1.0), nowalk=1.0)
S.sfx(T_FALL + 0.1, "whoosh", 0.06, dur=0.6)

# ---------------------------------------------------------------- C: the shaft
S.cut(CUT_SHAFT - FR, cam=cam(SHX, 0.62, fs=1560), x=SHX - 540)
S.set(CUT_SHAFT - FR, "flail", "deadpan", dur=0.0, look=(0.0, 0.0), lid=0.4, nowalk=1.0, sweat=0.4)
S.sfx(CUT_SHAFT, "wind", 0.08, dur=CUT_BOTTOM - CUT_SHAFT)
S.set(T_DIGSIGN - 0.35, "flail", "deadpan", dur=0.25, turn=-0.5, look=(-1.0, 0.4), lid=0.3, nowalk=1.0)
S.set(T_DIGSIGN + 0.35, "flail", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0), nowalk=1.0)
S.set(T_SKULL - 0.4, "flail", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.3, nowalk=1.0)
S.set(T_SKULL + 0.4, "flail", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), nowalk=1.0)
S.sfx(T_DIAM, "twinkle", 0.03); S.sfx(T_DIAM + 0.3, "twinkle", 0.02)
S.set(T_DIAM, "flail", "deadpan", dur=0.3, turn=-0.3, look=(-0.6, 0.2), lid=0.3, nowalk=1.0)
S.set(T_HOT, "flail", "holding_it", dur=0.6, look=(0.0, 1.0), sweat=1.0, quiver=0.6, nowalk=1.0)
S.sfx(T_HOT, "simmer", 0.04, dur=1.2)

# ---------------------------------------------------------------- D: ROCK BOTTOM
S.cut(CUT_BOTTOM - FR, cam=cam(BH + 250, 0.40, fs=1600), x=BH - 540)
S.set(CUT_BOTTOM - FR, "flail", "holding_it", dur=0.0, look=(0.0, 1.0), sweat=1.0, nowalk=1.0)
S.cut(T_IMP - FR)
S.set(T_IMP - FR, "lie_back", "deadpan", dur=0.0, look=(0.6, -1.0), lid=0.5, nowalk=1.0)
S.sfx(T_IMP, "kaboom", 0.5); S.sfx(T_IMP + 0.02, "thud", 0.2); S.shake(T_IMP, 0.7, 22)
for k in range(10): S.sfx(T_IMP + 0.45 + 0.09 * k, "tok", 0.04 - 0.003 * k)
S.camera(T_IMP + 0.1, *cam(BH + 200, 0.44, fs=1600), 1.5)
S.set(T_IMP + 1.2, "lie_back", "dead_stare", dur=0.5, look=(0.6, -1.0), nowalk=1.0)
S.cut(T_SIT - FR, cam=cam(BH + 200, 0.60, fs=1480))
S.set(T_SIT - FR, "sit_floor", "deadpan", dur=0.0, look=(0.0, 0.0), lid=0.45)
S.set(T_SIGNLOOK, "sit_floor", "deadpan", dur=0.35, turn=0.6, look=(1.0, -0.4), lid=0.35)
S.set(T_US3, "sit_floor", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.sfx(T_PEB2, "whine", 0.01, dur=0.35)
S.sfx(T_BONK, "bonk", 0.07)
S.set(T_BONK, "sit_floor", "deadpan", dur=0.08, ease="snap", look=(0.0, 0.0), lid=0.6, stretch=-0.06)
S.set(T_BONK + 0.15, "palm_up", "deadpan", dur=0.3, look=(0.4, 0.6), lid=0.4, head=(540, 985), neck=(540, 1108), hip=(540, 1450),
      lknee=(468, 1325), rknee=(612, 1325), lfoot=(432, FLOOR_Y), rfoot=(648, FLOOR_Y), lelb=(470, 1240), lhand=(470, 1318))
S.sfx(T_INHAND, "pat", 0.03)
SIT = dict(head=(540, 985), neck=(540, 1108), hip=(540, 1450), lknee=(468, 1325), rknee=(612, 1325), lfoot=(432, FLOOR_Y),
           rfoot=(648, FLOOR_Y), lelb=(470, 1240), lhand=(470, 1318), lfoot_dir=-0.5, rfoot_dir=0.5)
S.set(T_LOOKP, "palm_up", "deadpan", dur=0.3, look=(0.5, 0.8), lid=0.35, **SIT)
S.set(T_US4, "palm_up", "dead_stare", dur=0.3, look=(0.0, 0.0), **SIT)
S.set(T_EAT2 - 0.05, "palm_eat", "deadpan", dur=0.25, look=(0.0, 0.0), lid=0.35, **SIT)
S.sfx(T_EAT2 + 0.25, "clack", 0.07); S.sfx(T_EAT2 + 0.3, "chomp", 0.05)
for k in range(3): S.sfx(T_EAT2 + 0.25 + 0.33 * (k + 1), "tok", 0.03)
S.set(T_EAT2 + 0.5, "sit_floor", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35)
S.set(T_BROW2, "sit_floor", "deadpan", dur=0.45, look=(0.15, 0.0), lid=0.38, skeptic=2.3, brow=0.25, mouth="flat")
S.camera(T_BOOM2 - 0.05, *cam(BH + 20, 0.9, fs=1150), 0.12, "out")
S.sfx(T_BOOM2, "kaboom", 0.14)

# ---------------------------------------------------------------- the ask (ROCK BOTTOM)
AX = BH - 150
S.cut(CUT_ASK - FR, cam=cam(AX + 260, 0.50, fs=1520), x=AX - 540)
S.x = AX - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(AX + 240, 0.55, fs=1500), 3.0)
S.blink(5.0, 8.3, 17.6, 38.2, 48.0)
S.hook(hook_post)
S.camkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day053.mp4")

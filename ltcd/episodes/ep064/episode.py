"""Day 64: TikTok @parrothaircut: "He dresses up as Santa for the 25th for kids". See BEATS.md.
THE PLAYGROUND (day 63) -> snow, sleigh bells -> he and the friend run out RIGHT through a whiteout -> THE TOWN SQUARE on
Christmas night (new world). SANTA IS SICK. Hat (over his eyes), beard, POOF suit. A kid doubts the stick belly -> one burger
-> BOING. The sack. Gifts, the line goes off screen, faster and faster, the sack runs out. The shy smallest kid: his hip is
empty - the friend's hip isn't. Teddy. Group hug -> PFFFT -> across the full moon -> snowbank. Hat floats back, TO: ?.
Donation page (Toys for Tots), the ask, in the square.
"""
import sys, os, math, random
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import character as C
import cairo
from ltcd import ramp, lerp, FLOOR_Y, Track
from ink import smooth, sketch_line, draw_text, back_out

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep063_episode", os.path.join(HERE, "..", "ep063", "episode.py"))
E63 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E63)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
NPC = E63.NPC
cam = E63.cam
RED = (0.84, 0.14, 0.16); WHITE = (0.98, 0.98, 0.98); GOLD = (1.0, 0.84, 0.35); GREEN = (0.20, 0.52, 0.30)
BLUE = E63.BLUE

# ================================================================ places
PG, BEN = E63.PG, E63.BEN
AX0 = BEN - 520                    # where the day-63 ask left him
TS = 900000000.0                   # THE TOWN SQUARE
TREE_X = TS - 1650
CHX = TS + 250                     # the Santa chair
SACK_X = TS - 300
KC_X = TS - 1000                   # the shy smallest kid, by the tree
GIVE_X = TS + 640                  # where a kid stands to get a present

# ================================================================ timeline
T_READ = 0.3
FLAKE0 = 1.3; FLAKE_HIT = 2.0
BELLS = 2.5; T_LOOKR = 2.65
RUN0 = 3.05; RUN_D = 0.8
WHITE0 = 3.4
CUT_T = 4.1
T_SIGN = 4.85; T_KIDS = 5.75; T_TEAR = 6.0; T_FRIEND = 6.6; T_NOD = 7.0
HAT0 = 7.35; T_HATON = 8.85; T_HATUP = 9.5
BEARD0 = 9.95; T_BEARDON = 11.15
COAT0 = 11.55; T_POOF = 12.6
TADA = 13.1
KA_SQ = 13.6; KA_CROSS = 13.95; KA_POINT = 14.45
T_LOOKDN = 14.95
BURG0 = 15.4; T_GULP = 16.75; INFL0 = 17.15; INFL1 = 17.55
KA_WOW = 17.85
WALK_CH = 18.4; T_SIT = 18.95
SACK0 = 19.4; SACK_POP = 20.9
G1 = 21.5; G1_GIVE = 21.95; G1_OFF = 22.5
G2 = 22.75; G2_GIVE = 23.05; G2_OFF = 23.4
PULL = 23.8; T_STARE = 24.4
FAST0 = 25.4; FAST1 = 31.0
EMPTY = 31.1; SHAKE_S = 31.5
KC_UP = 32.0; KC_AT = 32.8
DIG_E1 = 32.5; DIG_E2 = 33.4; T_QUIV = 33.8
FR_DIG = 34.25; FR_POP = 35.15; FR_GIVE = 35.5; T_HANDKC = 35.9; TEDDY = 36.35; T_SMILE = 36.75
HUG0 = 37.3; SQZ = 37.75; PFFT = 38.3
FLY0 = 38.55; FLY1 = 40.5
LAND = 40.6; CHEER = 40.95
HAT_BACK = 41.6; HAT_ON2 = 42.0; GIFT_DROP = 42.15; GIFT_LAND = 42.45; T_TAG = 42.6; T_US = 43.1
CUT_ASK = 43.6
T_ASK = 43.75; ASK_HOLD = 6.5
T_PAGE = T_ASK + 6.9 + ASK_HOLD
T_END = T_PAGE + 3.6

def in_pg(t): return t < CUT_T - FR
def flying(t): return FLY0 - FR <= t < LAND - FR

# ================================================================ helpers
def _vis(cr):
    x0, y0 = cr.device_to_user(0, 0); x1, y1 = cr.device_to_user(L.W, L.H)
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def snowflakes(cr, t, density=1.0, seed=64, size=1.0):
    """falling snow in world space over the visible area (cheap, deterministic)."""
    vx0, vy0, vx1, vy1 = _vis(cr)
    w, h = vx1 - vx0, vy1 - vy0
    rr = random.Random(seed)
    n = int(90 * density)
    for i in range(n):
        fx = rr.random(); fy = rr.random(); sp = rr.uniform(0.08, 0.16); r = rr.uniform(5, 11) * size * (w / 1900)
        y = vy0 + ((fy + t * sp) % 1.0) * h
        x = vx0 + ((fx + 0.02 * math.sin(t * 1.3 + i)) % 1.0) * w
        cr.new_sub_path(); cr.arc(x, y, r, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()

def draw_present(cr, x, y, s=1.0, col=RED, rib=GOLD, sid=64000, lid=0.0):
    """a wrapped present, (x, y) = bottom centre."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    sk_rect(cr, -70, -120, 70, 0, 5, sid=sid, fill=col)
    cr.rectangle(-12, -120, 24, 120); cr.set_source_rgb(*rib); cr.fill()
    if lid < 0.5:
        sk_rect(cr, -80, -150, 80, -118, 5, sid=sid + 1, fill=col)
        cr.rectangle(-12, -150, 24, 32); cr.set_source_rgb(*rib); cr.fill()
        for d in (-1, 1):
            sk_ell(cr, d * 32, -170, 34, 20, 4, sid=sid + 2 + (d > 0), fill=rib)
    cr.restore()

GIFT_COLS = [(RED, GOLD), (GREEN, (0.95, 0.30, 0.30)), (BLUE, WHITE), ((0.95, 0.75, 0.2), RED), ((0.7, 0.35, 0.8), GOLD)]

def draw_teddy(cr, x, y, s=1.0, sid=64100):
    """teddy bear, (x, y) = centre of the belly."""
    BR = (0.66, 0.45, 0.28)
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for d in (-1, 1):
        sk_circ(cr, d * 55, 70, 34, 4, sid=sid + (d > 0), fill=BR)
        sk_circ(cr, d * 70, -20, 28, 4, sid=sid + 2 + (d > 0), fill=BR)
        sk_circ(cr, d * 50, -165, 28, 4, sid=sid + 4 + (d > 0), fill=BR)
    sk_ell(cr, 0, 20, 70, 85, 5, sid=sid + 6, fill=BR)
    sk_circ(cr, 0, -110, 70, 5, sid=sid + 7, fill=BR)
    sk_ell(cr, 0, -88, 30, 22, 3, sid=sid + 8, fill=(0.9, 0.78, 0.62))
    for d in (-1, 1):
        cr.arc(d * 24, -125, 8, 0, 2 * math.pi); cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()
    cr.arc(0, -96, 9, 0, 2 * math.pi); cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()
    sk_poly(cr, [(-30, -45), (30, -45), (0, -25)], 3, sid=sid + 9, fill=RED)
    cr.restore()

def draw_sack(cr, x, yb, s=1.0, empty=0.0, sid=64200):
    """the big brown sack; s=1 is ~ his height. empty 0..1 flattens it."""
    BRN = (0.62, 0.44, 0.26)
    h = lerp(1150, 170, empty) * s; w = lerp(560, 640, empty) * s
    cr.save(); cr.translate(x, yb)
    pts = [(-w * 0.45, 0), (-w * 0.55, -h * 0.35), (-w * 0.42, -h * 0.75), (-w * 0.18, -h * 0.92), (0, -h * 0.88),
           (w * 0.18, -h * 0.92), (w * 0.42, -h * 0.75), (w * 0.55, -h * 0.35), (w * 0.45, 0)]
    sk_poly(cr, pts, 6, sid=sid, fill=BRN)
    if empty < 0.7:
        # neck + tie, a few gifts peeking out of the top
        for k in range(3):
            c, r = GIFT_COLS[k]
            draw_present(cr, (-120 + 120 * k) * s, -h * 0.86, s=0.8 * s * (1 - empty), col=c, rib=r, sid=sid + 10 + 5 * k)
        sk_poly(cr, pts[2:7], 6, sid=sid + 1, fill=BRN, closed=False) if False else None
    for k in range(4):
        cr.move_to(-w * 0.3 + k * w * 0.18, -h * 0.1); cr.line_to(-w * 0.25 + k * w * 0.17, -h * 0.6)
    cr.set_source_rgba(0, 0, 0, 0.2); cr.set_line_width(4); cr.stroke()
    cr.restore()

def mini_kid(cr, x, t, s=0.55, col=RED, seed=0, carry=False, arms_up=0.0, walk=0.0, face=1):
    """a simple little kid (for the crowd): head, body, legs, arms, a beanie. (x) on the floor."""
    ph = t * 9 + seed
    bob = 8 * abs(math.sin(ph)) * walk
    cr.save(); cr.translate(x, FLOOR_Y - bob); cr.scale(s, s)
    hy = -840
    for d in (-1, 1):
        sw = 45 * math.sin(ph + (0 if d < 0 else math.pi)) * walk
        sketch_line(cr, [(0, -340), (d * 30 + sw, -170), (d * 40 + sw * 1.4, 0)], 9, sid=64300 + seed % 7, amp=0.3)
    sketch_line(cr, [(0, hy + 118), (0, -340)], 9, sid=64310 + seed % 5, amp=0.3)
    for d in (-1, 1):
        if arms_up > 0.5:
            sketch_line(cr, [(0, hy + 200), (d * 110, hy + 90), (d * 150, hy - 60)], 8, sid=64320, amp=0.3)
        elif carry:
            sketch_line(cr, [(0, hy + 200), (d * 90, hy + 330), (d * 60, hy + 410)], 8, sid=64320, amp=0.3)
        else:
            sketch_line(cr, [(0, hy + 200), (d * 80, hy + 360), (d * 90, hy + 500)], 8, sid=64320, amp=0.3)
    if carry:
        c, r = GIFT_COLS[seed % 5]
        draw_present(cr, 0, hy + 520, s=1.3, col=c, rib=r, sid=64330 + seed % 5)
    sk_circ(cr, 0, hy, 118, 7, sid=64340 + seed % 6, fill=WHITE)
    for d in (-1, 1):
        cr.arc(d * 36 + 20 * face, hy + 5, 14, 0, 2 * math.pi); cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()
    cr.arc(20 * face, hy + 55, 26, 0.2, math.pi - 0.2); cr.set_source_rgb(0.08, 0.08, 0.1); cr.set_line_width(7); cr.stroke()
    cr.arc(0, hy - 18, 124, math.pi, 2 * math.pi); cr.close_path(); cr.set_source_rgb(*col); cr.fill_preserve()
    cr.set_source_rgb(0.07, 0.07, 0.08); cr.set_line_width(7); cr.stroke()
    sk_circ(cr, 0, hy - 155, 26, 5, sid=64350, fill=WHITE)
    cr.restore()

KID_COLS = [RED, GREEN, BLUE, (0.95, 0.70, 0.2), (0.7, 0.35, 0.8), (0.95, 0.45, 0.6), (0.3, 0.7, 0.8)]

# ================================================================ THE TOWN SQUARE
NIGHT = [(0.17, 0.20, 0.38), (0.13, 0.15, 0.32), (0.10, 0.11, 0.26), (0.07, 0.08, 0.20)]
SNOW = (0.93, 0.95, 0.99); SNOW_SH = (0.80, 0.85, 0.94)

def draw_tree(cr, x, t):
    """the big town Christmas tree with bulbs and a star."""
    sketch_line(cr, [(x, FLOOR_Y - 10), (x, FLOOR_Y - 200)], 40, sid=64400, amp=0.2, color=(0.45, 0.30, 0.18))
    tiers = [(FLOOR_Y - 160, 560, 520), (FLOOR_Y - 560, 450, 480), (FLOOR_Y - 920, 330, 440), (FLOOR_Y - 1240, 210, 380)]
    for i, (yb, hw, hh) in enumerate(tiers):
        sk_poly(cr, [(x - hw, yb), (x, yb - hh), (x + hw, yb)], 6, sid=64401 + i, fill=GREEN)
        sk_poly(cr, [(x - hw * 0.96, yb - 4), (x + hw * 0.96, yb - 4), (x + hw * 0.8, yb + 18), (x - hw * 0.8, yb + 18)], 4,
                sid=64410 + i, fill=SNOW)
    rr = random.Random(5)
    for i, (yb, hw, hh) in enumerate(tiers):
        for k in range(7):
            u = (k + 0.5) / 7
            bx = x - hw * 0.8 + 2 * hw * 0.8 * u; by = yb - 40 - 50 * math.sin(u * math.pi)
            col = (GOLD, RED, (0.4, 0.8, 1.0), (1.0, 0.5, 0.8))[(k + i) % 4]
            on = 0.65 + 0.35 * math.sin(t * 4 + k * 1.7 + i)
            cr.arc(bx, by, 34, 0, 2 * math.pi); cr.set_source_rgba(*col, 0.22 * on); cr.fill()
            cr.arc(bx, by, 16, 0, 2 * math.pi); cr.set_source_rgba(*col, on); cr.fill()
    O.draw_star(cr, x, FLOOR_Y - 1650, 110, color=GOLD)

def draw_santa_chair(cr, x):
    """a big red armchair, front-on, slightly turned."""
    sk_rect(cr, x - 260, FLOOR_Y - 930, x + 260, FLOOR_Y - 420, 6, sid=64420, fill=(0.70, 0.10, 0.14))
    sk_ell(cr, x, FLOOR_Y - 930, 260, 70, 6, sid=64421, fill=(0.70, 0.10, 0.14))
    sk_rect(cr, x - 300, FLOOR_Y - 420, x + 300, FLOOR_Y - 250, 6, sid=64422, fill=(0.78, 0.14, 0.18))
    for d in (-1, 1):
        sk_rect(cr, x + d * 300 - 50, FLOOR_Y - 560, x + d * 300 + 50, FLOOR_Y - 260, 6, sid=64423 + (d > 0), fill=(0.70, 0.10, 0.14))
        sketch_line(cr, [(x + d * 260, FLOOR_Y - 250), (x + d * 250, FLOOR_Y - 10)], 16, sid=64425 + (d > 0), amp=0.2, color=GOLD)
    for k in range(3):
        cr.arc(x - 150 + 150 * k, FLOOR_Y - 780, 12, 0, 2 * math.pi); cr.set_source_rgb(*GOLD); cr.fill()

def draw_cookies(cr, x):
    """a little table with milk and a plate of cookies by the chair."""
    sk_rect(cr, x - 90, FLOOR_Y - 380, x + 90, FLOOR_Y - 350, 5, sid=64430, fill=(0.55, 0.38, 0.22))
    sketch_line(cr, [(x, FLOOR_Y - 350), (x, FLOOR_Y - 10)], 12, sid=64431, amp=0.2, color=(0.55, 0.38, 0.22))
    sk_ell(cr, x - 30, FLOOR_Y - 390, 60, 14, 4, sid=64432, fill=WHITE)
    for k in range(3):
        sk_circ(cr, x - 60 + 30 * k, FLOOR_Y - 405, 20, 3, sid=64433 + k, fill=(0.80, 0.60, 0.35))
    sk_rect(cr, x + 35, FLOOR_Y - 470, x + 80, FLOOR_Y - 382, 4, sid=64436, fill=WHITE)

def draw_santa_sign(cr, x, t):
    """VISIT SANTA board on two posts, with the taped note."""
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 300, FLOOR_Y - 10), (x + d * 300, FLOOR_Y - 1150)], 14, sid=64440 + (d > 0), amp=0.2, color=(0.45, 0.30, 0.18))
    sk_rect(cr, x - 380, FLOOR_Y - 1420, x + 380, FLOOR_Y - 1120, 6, sid=64442, fill=(0.98, 0.95, 0.86))
    draw_text(cr, "VISIT SANTA", x, FLOOR_Y - 1350, 92, color=(200, 30, 40))
    draw_text(cr, "TONIGHT!", x, FLOOR_Y - 1225, 70, color=(30, 110, 60))

def draw_note(cr, x):
    cr.save(); cr.translate(x, FLOOR_Y - 1150); cr.scale(1.15, 1.15); cr.rotate(-0.06)
    sk_rect(cr, -210, -110, 210, 110, 4, sid=64443, fill=(1.0, 1.0, 0.85))
    for d in (-1, 1):
        cr.save(); cr.translate(d * 180, -110); cr.rotate(0.6 * d); cr.rectangle(-40, -14, 80, 28)
        cr.set_source_rgba(0.85, 0.85, 0.80, 0.85); cr.fill(); cr.restore()
    draw_text(cr, "SANTA IS SICK.", 0, -42, 50, color=(25, 25, 40))
    draw_text(cr, "SORRY KIDS", 0, 34, 50, color=(25, 25, 40))
    cr.restore()

def ts_world(cr, t):
    vx0, vy0, vx1, vy1 = _vis(cr)
    a, b = vx0 - 50, vx1 + 50
    top = min(vy0, FLOOR_Y - 600) - 100
    y = FLOOR_Y - 380; k = 0
    while y > top:
        cr.rectangle(a, y - 700, b - a, 701); cr.set_source_rgb(*NIGHT[min(len(NIGHT) - 1, k)]); cr.fill()
        y -= 700; k += 1
    rr = random.Random(64)
    for i in range(160):
        sx = TS + rr.uniform(-9000, 9000); sy = FLOOR_Y - rr.uniform(1500, 7000)
        if a < sx < b and vy0 - 20 < sy < vy1:
            cr.arc(sx, sy, rr.uniform(4, 9), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.92, 0.75); cr.fill()
    # moon
    cr.arc(TS + 1300, FLOOR_Y - 2500, 330, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.97, 0.85, 0.25); cr.fill()
    cr.arc(TS + 1300, FLOOR_Y - 2500, 260, 0, 2 * math.pi); cr.set_source_rgb(0.99, 0.96, 0.84); cr.fill()
    # rooftops with snow + lit windows
    for i in range(int((a - TS) // 760) - 1, int((b - TS) // 760) + 2):
        hx = TS + i * 760; hh = 420 + 120 * ((i * 5) % 3)
        base = FLOOR_Y - 380
        cr.move_to(hx, base); cr.line_to(hx, base - hh); cr.line_to(hx + 330, base - hh - 200); cr.line_to(hx + 660, base - hh)
        cr.line_to(hx + 660, base); cr.close_path(); cr.set_source_rgb(0.26, 0.22, 0.36); cr.fill()
        cr.move_to(hx - 20, base - hh + 10); cr.line_to(hx + 330, base - hh - 210); cr.line_to(hx + 680, base - hh + 10)
        cr.line_to(hx + 640, base - hh + 20); cr.line_to(hx + 330, base - hh - 170); cr.line_to(hx + 20, base - hh + 20); cr.close_path()
        cr.set_source_rgb(*SNOW); cr.fill()
        for wx in (hx + 120, hx + 430):
            cr.rectangle(wx, base - hh + 110, 110, 110); cr.set_source_rgba(1.0, 0.82, 0.45, 0.9); cr.fill()
        # string lights along the roof edge
        for kk in range(8):
            u = kk / 7; lx = hx + 660 * u; ly = base - hh + 20 + 20 * math.sin(u * math.pi * 2)
            cr.arc(lx, ly, 9, 0, 2 * math.pi)
            col = (GOLD, RED, (0.4, 0.8, 1.0), (0.4, 0.9, 0.4))[(kk + i) % 4]
            cr.set_source_rgba(*col, 0.6 + 0.4 * math.sin(t * 3 + kk + i)); cr.fill()
    # snowy ground
    cr.rectangle(a, FLOOR_Y - 380, b - a, max(900, vy1 - FLOOR_Y + 500)); cr.set_source_rgb(*SNOW); cr.fill()
    sketch_line(cr, [(a, FLOOR_Y - 380), (b, FLOOR_Y - 380)], 4, sid=64450, amp=0.6, alpha=0.5)
    for i in range(int((a - TS) // 500) - 1, int((b - TS) // 500) + 2):
        cr.save(); cr.translate(TS + i * 500 + 130, FLOOR_Y + 40 + 30 * (i % 3)); cr.scale(1, 0.12)
        cr.arc(0, 0, 160, 0, 2 * math.pi); cr.restore(); cr.set_source_rgb(*SNOW_SH); cr.fill()
    # lamp posts with wreaths
    for lx in (TS - 2900, TS + 2100, TS + 4600):
        if a - 300 < lx < b + 300:
            sketch_line(cr, [(lx, FLOOR_Y - 20), (lx, FLOOR_Y - 1350)], 14, sid=64460, amp=0.2, color=(0.15, 0.15, 0.2))
            cr.arc(lx, FLOOR_Y - 1380, 130, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.9, 0.6, 0.22); cr.fill()
            sk_circ(cr, lx, FLOOR_Y - 1380, 50, 5, sid=64461, fill=(1.0, 0.92, 0.6))
            cr.arc(lx, FLOOR_Y - 1000, 70, 0, 2 * math.pi); cr.set_source_rgb(*GREEN); cr.set_line_width(34); cr.stroke()
            sk_poly(cr, [(lx - 30, FLOOR_Y - 940), (lx + 30, FLOOR_Y - 940), (lx, FLOOR_Y - 900)], 3, sid=64462, fill=RED)
    draw_tree(cr, TREE_X, t)
    draw_santa_sign(cr, CHX, t)
    draw_note(cr, CHX)
    draw_santa_chair(cr, CHX)
    draw_cookies(cr, CHX + 470)

def world(cr, t):
    if in_pg(t):
        E63.pg_world(cr, t)
    else:
        ts_world(cr, t)
    # snow
    if in_pg(t):
        if t >= FLAKE_HIT + 0.2:
            snowflakes(cr, t, density=ramp(t, FLAKE_HIT + 0.2, RUN0 + 0.6) * 1.6 + 0.01)
    else:
        snowflakes(cr, t, density=0.9)

# ================================================================ NPCs
SIT = E63.SIT
# the friend
FD = NPC(E63.FB_X, "sit_bench", "deadpan", s=1.0, turn=-0.4, look=(-0.6, 0.0), smile=0.3, lid=0.3)
FD.key(BELLS + 0.15, "sit_bench", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.1), lid=0.25)
FD.key(RUN0 - 0.25, "stand", "deadpan", dur=0.2, turn=0.5, look=(1.0, 0.0), lid=0.3)
FD.move(RUN0, E63.FB_X + 2200, RUN_D + 0.2, ease="inn", run=1.0)
FD_X1 = TS - 720
FD.move(CUT_T - FR, TS - 1900, 0.001, walk=False)
FD.move(CUT_T, FD_X1, 0.6, ease="out", run=1.0)
FD.key(CUT_T + 0.6, "stand", "deadpan", dur=0.2, turn=0.4, look=(1.0, -0.2), lid=0.3, lean=-0.08)
FD.key(T_SIGN + 0.1, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.4), lid=0.3)
FD.key(T_TEAR + 0.2, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.2), lid=0.35)
FD.key(T_FRIEND + 0.2, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.3)
FD.key(T_NOD + 0.25, "stand", "deadpan", dur=0.2, turn=0.5, look=(1.0, 0.3), lid=0.35, tilt=0.06)
FD.key(T_NOD + 0.5, "stand", "deadpan", dur=0.2, turn=0.5, look=(1.0, 0.0), lid=0.3)
FD.key(INFL1 + 0.2, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.1), lid=0.15, eyescale=1.1)
FD.key(KA_WOW + 0.5, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.3)
FD_X2 = SACK_X - 380                # by the sack, helping
FD.move(WALK_CH + 0.2, FD_X2, 0.9, ease="smooth")
FD.key(SACK_POP + 0.2, "stand", "deadpan", dur=0.2, turn=0.5, look=(1.0, -0.6), lid=0.1, eyescale=1.1)
FD.key(PULL + 0.4, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.1), lid=0.2, eyescale=1.15)
FD.key(EMPTY + 0.3, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.4), lid=0.35)
FD.key(KC_UP + 0.2, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.2), lid=0.35)
FD.key(T_QUIV, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.1), lid=0.35)
FD.key(FR_DIG, "stand", "deadpan", dur=0.3, turn=0.4, look=(0.4, 0.9), lid=0.35, tilt=0.05)
FD.key(FR_POP - 0.05, "stand", "deadpan", dur=0.2, ease="back", turn=0.5, look=(1.0, 0.0), lid=0.3,
       relb=(640, 930), rhand=(740, 880), rhand_t="grip")
FD.key(FR_GIVE + 0.3, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.3)
FD.key(T_SMILE, "stand", "happy", dur=0.5, turn=0.4, look=(1.0, 0.0), smile=0.5, eyes="normal", lid=0.15)
FD.key(CHEER, "cheer", "happy", dur=0.3, turn=0.0, look=(0.0, -0.3), smile=0.6, lid=0.1)
FD.key(HAT_BACK, "stand", "deadpan", dur=0.3, turn=0.5, look=(0.8, -0.6), lid=0.3)
FD.key(T_TAG, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.3), lid=0.3)
FD_XA = TS - 740
FD.move(CUT_ASK - FR, FD_XA, 0.001, walk=False)
FD.key(CUT_ASK - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.0), lid=0.3, smile=0.3)
FD.blinks = [5.2, 9.0, 16.0, 26.5, 33.0, 39.0, CUT_ASK + 2.0, CUT_ASK + 7.5, CUT_ASK + 12.0]
FD.done()

def fd_dig_hook(t, p, x):
    if FR_DIG + 0.2 <= t < FR_POP - 0.05:
        hip = p["hip"]
        dig = ramp(t, FR_DIG + 0.3, FR_DIG + 0.4)
        p["rhand"] = (hip[0] + 55 + 14 * math.sin(t * 24) * dig, hip[1] - 20 + 6 * math.sin(t * 31) * dig)
    return p

_fd_pose = FD.pose_at
def _fd_pose_at(t):
    p, x = _fd_pose(t)
    return fd_dig_hook(t, p, x), x
FD.pose_at = _fd_pose_at

def draw_friend(cr, t):
    def extra(c, tt, p):
        E63.draw_beanie(c, p)
        E63.draw_tag(c, p, written=1.0, sid=64600, s=0.95)
        if FR_POP - 0.05 <= tt < T_HANDKC:
            hx, hy = p["rhand"]
            draw_present(c, hx + 20, hy + 70, s=0.8, col=GREEN, rib=RED, sid=64610)
    FD.draw(cr, t, extra)
    if FR_POP <= t < FR_POP + 0.35:
        p, x = FD.pose_at(t)
        hx, hy = FD.world_pt(t, p["rhand"])
        L.burst_lines(cr, hx, hy - 60, (t - FR_POP) / 0.4, r0=80, r1=150, n=10, sid=9)

# kid A (doubter, red beanie), kid B (green cap), kid C (smallest, shy, pink beanie)
KA_X = TS + 900; KB_X = TS + 1120
KA = NPC(KA_X, "stand", "sad", s=0.62, turn=-0.5, look=(-1.0, -0.3), lid=0.4)
KA.key(TADA + 0.3, "stand", "neutral", dur=0.3, turn=-0.5, look=(-1.0, -0.4), lid=0.2)
KA.key(KA_SQ, "stand", "skeptical", dur=0.3, turn=-0.5, look=(-1.0, -0.2), lid=0.55)
KA.key(KA_CROSS, "arms_crossed", "skeptical", dur=0.3, turn=-0.5, look=(-1.0, -0.2), lid=0.55)
KA.key(KA_POINT, "arms_crossed", "skeptical", dur=0.25, turn=-0.5, look=(-1.0, -0.2), lid=0.55,
       lelb=(420, 900), lhand=(300, 880), lhand_t="point")
KA.key(KA_POINT + 1.0, "arms_crossed", "skeptical", dur=0.3, turn=-0.5, look=(-1.0, -0.2), lid=0.55)
KA.key(INFL1 + 0.15, "stand", "shocked", dur=0.12, ease="snap", turn=-0.5, look=(-1.0, -0.3), eyescale=1.3)
KA.key(KA_WOW + 0.4, "stand", "delighted", dur=0.3, turn=-0.5, look=(-1.0, -0.3))
KA.move(G1, GIVE_X, 0.4, ease="smooth")
KA.key(G1 + 0.4, "stand", "happy", dur=0.2, turn=-0.5, look=(-1.0, -0.3))
KA.key(G1_GIVE + 0.1, "hold_front", "delighted", dur=0.2, turn=-0.3, look=(-0.5, 0.0))
KA.move(G1_OFF, TS - 2600, 1.6, ease="inn", run=1.0)
KA.done()

KB = NPC(KB_X, "stand", "sad", s=0.58, turn=-0.5, look=(-1.0, -0.3), lid=0.45)
KB.key(INFL1 + 0.2, "stand", "shocked", dur=0.12, ease="snap", turn=-0.5, look=(-1.0, -0.3), eyescale=1.25)
KB.key(KA_WOW + 0.5, "stand", "happy", dur=0.3, turn=-0.5, look=(-1.0, -0.3))
KB.move(G2 - 0.3, GIVE_X, 0.35, ease="smooth")
KB.key(G2_GIVE + 0.1, "hold_front", "delighted", dur=0.2, turn=-0.3, look=(-0.5, 0.0))
KB.move(G2_OFF, TS - 2600, 1.4, ease="inn", run=1.0)
KB.done()

KC = NPC(KC_X, "hug_self", "sad", s=0.5, turn=0.5, look=(1.0, 0.1), lid=0.5)
KC.key(T_TEAR, "hug_self", "crying", dur=0.4, turn=0.5, look=(1.0, -0.2), lid=0.4, tear1=0.6)
KC.key(T_TEAR + 1.4, "hug_self", "sad", dur=0.4, turn=0.5, look=(1.0, -0.2), lid=0.45)
KC.key(INFL1 + 0.3, "hug_self", "surprised", dur=0.2, turn=0.5, look=(1.0, -0.3), eyescale=1.2)
KC.key(KA_WOW + 0.6, "hug_self", "shy", dur=0.3, turn=0.5, look=(1.0, -0.3))
KC.move(KC_UP, GIVE_X - 60, KC_AT - KC_UP, ease="smooth")
KC.key(KC_AT, "stand", "hopeful", dur=0.3, turn=-0.5, look=(-1.0, -0.6))
KC.key(T_QUIV, "stand", "sad", dur=0.3, turn=-0.5, look=(-1.0, -0.6), quiver=1.0, tear1=0.4)
KC.key(FR_POP + 0.1, "stand", "surprised", dur=0.2, turn=-0.7, look=(-1.0, -0.2), eyescale=1.2)
KC.key(T_HANDKC + 0.15, "hold_front", "delighted", dur=0.25, turn=-0.4, look=(-0.6, -0.5))
KC.key(TEDDY + 0.2, "hug_self", "happy", dur=0.3, turn=-0.3, look=(-0.6, -0.5), smile=0.8)
KC.key(CHEER + 0.1, "cheer", "delighted", dur=0.3, turn=0.0, look=(0.0, -0.3))
KC.move(LAND - FR, TS - 30, 0.001, walk=False)
KC.key(HAT_BACK, "hug_self", "happy", dur=0.3, turn=-0.4, look=(-0.6, -0.6), smile=0.7)
KC.move(CUT_ASK - FR, TS - 470, 0.001, walk=False)
KC.key(CUT_ASK - FR, "hug_self", "happy", dur=0.0, turn=-0.3, look=(-0.4, 0.0), smile=0.6)
KC.blinks = [8.0, 15.5, 27.0, CUT_ASK + 4.0, CUT_ASK + 10.0]
KC.done()

def kc_state(t):
    if t < TEDDY: return "none"
    return "teddy"

def draw_kids(cr, t):
    if t < LAND - FR:
        if t < G1_OFF + 1.6:
            KA.draw(cr, t, lambda c, tt, p: (E63.draw_beanie(c, p, col=RED, sid=64700),
                                            draw_present(c, p["lhand"][0] + 70, p["lhand"][1] + 100, s=0.9, sid=64710)
                                            if tt >= G1_GIVE else None))
        if t < G2_OFF + 1.4:
            KB.draw(cr, t, lambda c, tt, p: (E63.draw_cap(c, p, col=(0.25, 0.55, 0.35), sid=64720),
                                            draw_present(c, p["lhand"][0] + 70, p["lhand"][1] + 100, s=0.9, col=GREEN, rib=RED, sid=64730)
                                            if tt >= G2_GIVE else None))
    def kcx(c, tt, p):
        E63.draw_beanie(c, p, col=(0.95, 0.5, 0.7), sid=64740)
        if T_HANDKC <= tt < TEDDY:
            draw_present(c, (p["lhand"][0] + p["rhand"][0]) / 2, p["lhand"][1] + 130, s=0.9, col=GREEN, rib=RED, sid=64610,
                         lid=ramp(tt, TEDDY - 0.15, TEDDY))
        if tt >= TEDDY:
            draw_teddy(c, p["neck"][0] + 10, p["neck"][1] + 220, s=0.9)
    if not flying(t):
        KC.draw(cr, t, kcx)

# the crowd (the line), queue Q(t)
NQ = 44
def Q(t):
    if t < FAST0: return 0.0
    u = ramp(t, FAST0, FAST1, "linear")
    return (NQ + 4) * (0.25 * u + 0.75 * u * u)

def crowd_x(i, t):
    """(x, state): state 'line' or 'out' (got a present, leaving to the left in front)."""
    j = i + 4 - Q(t)
    if j >= 0:
        return GIVE_X + 170 * j, "line", 0.0
    return GIVE_X - 900 * (-j) - 2200 * max(0.0, t - FAST1), "out", -j

def draw_crowd(cr, t, front):
    if t < G2 or t >= HUG0: return
    vx0, vy0, vx1, vy1 = _vis(cr)
    for i in range(NQ):
        x, st, d = crowd_x(i, t)
        if x < vx0 - 200 or x > vx1 + 200: continue
        if st == "line" and not front:
            walk = 1.0 if (FAST0 <= t < FAST1) else 0.0
            mini_kid(cr, x, t, s=0.5 + 0.08 * ((i * 7) % 3) / 2, col=KID_COLS[i % 7], seed=i, walk=walk, face=-1)
        elif st == "out" and front:
            mini_kid(cr, x, t, s=0.55, col=KID_COLS[i % 7], seed=i, carry=True, walk=1.0, face=-1)

def gift_flights(cr, t):
    """during the rush: presents fly from the sack up and over to the kid at the front."""
    if not (FAST0 <= t < FAST1 + 0.2): return
    for k in range(NQ):
        # time when kid k reaches the front: Q = k + 4
        tk = q_time(k + 4)
        dt = 0.45
        if tk - dt <= t < tk:
            u = (t - (tk - dt)) / dt
            x = lerp(SACK_X, GIVE_X, u); y = FLOOR_Y - 1000 - 500 * math.sin(math.pi * u) + 500 * u
            c, r = GIFT_COLS[k % 5]
            cr.save(); cr.translate(x, y); cr.rotate(6 * u)
            draw_present(cr, 0, 60, s=0.8, col=c, rib=r, sid=64800 + k % 5); cr.restore()

_qt = {}
def q_time(v):
    if v in _qt: return _qt[v]
    lo, hi = FAST0, FAST1
    for _ in range(40):
        m = (lo + hi) / 2
        if Q(m) < v: lo = m
        else: hi = m
    _qt[v] = hi; return hi

def sack_empty(t):
    if t < FAST0: return 0.0
    return min(1.0, Q(t) / (NQ + 4))

def draw_sack_world(cr, t):
    if t < SACK_POP or flying(t): return
    if t < SACK_POP + 0.25:
        s = 0.3 + 0.7 * ((t - SACK_POP) / 0.25)
    else: s = 1.0
    e = sack_empty(t)
    if t >= SHAKE_S:
        if t < SHAKE_S + 0.9:
            return   # he's holding it up (drawn on him)
        e = 1.0
    draw_sack(cr, SACK_X, FLOOR_Y - 5, s=s * 0.95, empty=e)

# ================================================================ HIM
def P_(name, **kw): L.POSES[name] = kw
P_("hold_hat", relb=(640, 900), rhand=(680, 780), rhand_t="grip")
P_("hat_on", lelb=(440, 700), lhand=(470, 520), relb=(640, 700), rhand=(610, 520), lhand_t="grip", rhand_t="grip")
P_("hat_up", relb=(640, 700), rhand=(580, 560), rhand_t="mitt")
P_("hold_beard", relb=(640, 900), rhand=(680, 800), rhand_t="grip")
P_("beard_on", lelb=(450, 800), lhand=(480, 700), relb=(630, 800), rhand=(600, 700), lhand_t="grip", rhand_t="grip")
P_("ta_da", lelb=(400, 820), lhand=(280, 760), relb=(680, 820), rhand=(800, 760), lhand_t="open", rhand_t="open")
P_("hold_burger", relb=(640, 880), rhand=(660, 760), rhand_t="grip")
P_("eat", relb=(620, 780), rhand=(560, 700), rhand_t="grip")
P_("sit_chair", **dict(SIT, hip=(540, 1150), head=(540, 674), neck=(540, 800), lknee=(420, 1190), rknee=(660, 1190),
                       lelb=(470, 1000), lhand=(470, 1120), relb=(612, 1000), rhand=(612, 1120)))
P_("sit_give", **dict(L.POSES["sit_chair"], relb=(660, 950), rhand=(780, 900), rhand_t="open"))
P_("sit_reach", **dict(L.POSES["sit_chair"], lelb=(430, 980), lhand=(330, 920), lhand_t="grip"))
P_("sit_shake", **dict(L.POSES["sit_chair"], lelb=(440, 700), lhand=(420, 520), relb=(640, 700), rhand=(660, 520),
                       lhand_t="grip", rhand_t="grip"))
P_("sit_take", **dict(L.POSES["sit_chair"], relb=(660, 960), rhand=(760, 940), rhand_t="grip"))
P_("sit_hug", **dict(L.POSES["sit_chair"], lelb=(400, 900), lhand=(330, 1010), relb=(680, 900), rhand=(750, 1010)))
P_("sit_snow", **dict(L.POSES["sit_floor"]))

HX_PG = AX0
S = M.Scene(start_body="stand", start_face="deadpan", x0=HX_PG - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He dresses up as Santa for the 25th for kids", "0", t0=0.3)
CAM_PG = cam(BEN - 260, 0.58)
S.camkeys[0] = (0.0, CAM_PG, 0); S.cam = CAM_PG
S.background(world)

def dig_pull(t0, hold_pose, look=(0.4, -0.2), body0="stand", deep=False, dur=1.2, empty=False, **kw):
    S.set(t0, body0, "deadpan", dur=0.35, look=(0.35, 0.9), tilt=0.05, **kw)
    td = dur
    def hk(tt, p):
        if t0 + 0.2 <= tt < t0 + td - 0.05:
            hip = p["hip"]
            POCK = (hip[0] + 55, hip[1] - 20 + (60 if deep else 0))
            u = ramp(tt, t0 + 0.2, t0 + 0.45)
            dig = ramp(tt, t0 + 0.45, t0 + 0.55) * (1 - ramp(tt, t0 + td - 0.25, t0 + td - 0.15))
            amp = 2.0 if deep else 1.0
            p["rhand"] = lerp(p["rhand"], (POCK[0] + 14 * amp * math.sin(tt * 24) * dig, POCK[1] + 6 * amp * math.sin(tt * 31) * dig), u)
            if deep: p["lean"] = p.get("lean", 0.0) + 0.10 * dig
        return p
    S.hook(hk)
    S.sfx(t0 + 0.5, "rummage", 0.04, dur=td - 0.7)
    S.set(t0 + td - 0.05, hold_pose, "deadpan", dur=0.2, ease="back", look=look, **kw)
    if not empty: S.sfx(t0 + td, "pop", 0.07)
    return t0 + td

def burst_at(t0, getpt, r0=90, r1=160):
    def pr(cr, tt, p, ly):
        if ly == "front" and t0 <= tt < t0 + 0.35:
            x, y = getpt(tt, p)
            L.burst_lines(cr, x, y, (tt - t0) / 0.4, r0=r0, r1=r1, n=10, sid=9)
    S.prop(pr)

# ---------------------------------------------------------------- A: the playground
S.read_card(T_READ, react="deadpan", lines=1, dur=1.0, face="deadpan")
S.set(FLAKE0 + 0.2, "stand", "deadpan", dur=0.4, look=(0.2, -0.8), lid=0.3)
S.set(FLAKE_HIT + 0.05, "stand", "deadpan", dur=0.2, look=(0.0, 0.6), lid=0.25, tilt=-0.04)
S.sfx(FLAKE_HIT, "tap", 0.02)
S.sfx(BELLS, "twinkle", 0.06); S.sfx(BELLS + 0.18, "twinkle", 0.05); S.sfx(BELLS + 0.36, "ding", 0.03)
S.set(T_LOOKR, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, -0.1), lid=0.3)
S.camera(RUN0, *cam(BEN + 900, 0.52), 0.9, "smooth")
S.run_to(RUN0, BEN + 2400 - 540, RUN_D)
S.sfx(RUN0, "whoosh", 0.04); S.sfx(WHITE0, "wind", 0.05, dur=1.0)

def flake_prop(cr, t, p, ly):
    if ly != "front" or not (FLAKE0 <= t < FLAKE_HIT + 0.6): return
    hx, hy = p["head"]
    nose = (hx + 10, hy + 20)
    if t < FLAKE_HIT:
        u = ramp(t, FLAKE0, FLAKE_HIT, "linear")
        x = nose[0] + 120 * math.sin(u * 5) * (1 - u); y = lerp(nose[1] - 700, nose[1], u)
    else:
        x, y = nose
    a = 1.0 if t < FLAKE_HIT + 0.4 else 1 - ramp(t, FLAKE_HIT + 0.4, FLAKE_HIT + 0.6)
    for k in range(3):
        ang = k * math.pi / 3
        cr.move_to(x - 18 * math.cos(ang), y - 18 * math.sin(ang)); cr.line_to(x + 18 * math.cos(ang), y + 18 * math.sin(ang))
    cr.set_source_rgba(0.55, 0.75, 1.0, a); cr.set_line_width(5); cr.stroke()
S.prop(flake_prop)

def white_ov(cr, t):
    if WHITE0 <= t < CUT_T + 0.4:
        a = ramp(t, WHITE0, CUT_T - FR) if t < CUT_T else 1 - ramp(t, CUT_T, CUT_T + 0.4)
        cr.set_source_rgba(0.96, 0.97, 1.0, a); cr.paint()

# ---------------------------------------------------------------- B: the town square
HX1 = TS - 450
CAM_T = cam(TS - 80, 0.5)
S.cut(CUT_T - FR, cam=CAM_T, x=TS - 1700 - 540)
S.set(CUT_T - FR, "stand", "deadpan", dur=0.0, run=1.0, turn=0.5, look=(1.0, 0.0), lean=0.1)
S.xkeys.append((CUT_T, HX1 - 540, 0.55, "out")); S.x = HX1 - 540
S.set(CUT_T + 0.4, "stand", "deadpan", dur=0.15, nowalk=1.0, lean=-0.1, turn=0.4, look=(1.0, 0.0))
S.sfx(CUT_T + 0.35, "skid", 0.05, dur=0.35)
S.set(CUT_T + 0.62, "stand", "deadpan", dur=0.3, ease="back", turn=0.4, look=(1.0, -0.2), lid=0.3)
S.set(T_SIGN, "stand", "deadpan", dur=0.35, turn=0.5, look=(1.0, -0.5), lid=0.35)
S.camera(T_SIGN - 0.1, *cam(TS + 250, 0.62), 0.6, "smooth")
S.set(T_KIDS, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.1), lid=0.4)
S.camera(T_TEAR - 0.25, *cam(TS - 350, 0.55), 0.45, "smooth")
S.set(T_TEAR + 0.15, "stand", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, 0.2), lid=0.4)
S.sfx(T_TEAR + 0.1, "whine", 0.02)
S.set(T_FRIEND, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -0.1), lid=0.35)
S.set(T_NOD, "stand", "deadpan", dur=0.15, turn=-0.5, look=(-1.0, 0.4), lid=0.4, tilt=0.06)
S.set(T_NOD + 0.2, "stand", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.0), lid=0.3)
S.camera(HAT0, *cam(HX1 + 150, 0.62), 0.8, "smooth")

# hat
HAT_POP = dig_pull(HAT0, "hold_hat", look=(0.6, -0.3), dur=1.2)
burst_at(HAT_POP, lambda tt, p: (p["rhand"][0], p["rhand"][1] - 60))
S.set(T_HATON - 0.3, "hat_on", "deadpan", dur=0.3, look=(0.0, -0.6), lid=0.3)
S.sfx(T_HATON, "pat", 0.05)
S.set(T_HATON + 0.15, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.3)
S.sfx(T_HATON + 0.2, "slide_down", 0.03, dur=0.2)
S.set(T_HATUP - 0.15, "hat_up", "deadpan", dur=0.2, look=(0.0, -0.3), lid=0.35)
S.set(T_HATUP + 0.25, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35)
# beard
BEARD_POP = dig_pull(BEARD0, "hold_beard", look=(0.6, -0.2), dur=1.0)
burst_at(BEARD_POP, lambda tt, p: (p["rhand"][0], p["rhand"][1] - 50))
S.set(T_BEARDON - 0.25, "beard_on", "deadpan", dur=0.25, look=(0.0, 0.2), lid=0.35)
S.sfx(T_BEARDON, "pat", 0.04)
S.set(T_BEARDON + 0.2, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35)
# suit
dig_pull(COAT0, "stand", look=(0.3, 0.0), dur=1.0, empty=True)
S.poof(T_POOF, at=(HX1, FLOOR_Y - 600), r=330)
S.set(TADA, "ta_da", "deadpan", dur=0.35, ease="back", turn=0.3, look=(0.6, 0.0), lid=0.3)
S.sfx(TADA, "ding", 0.025)
S.set(KA_SQ + 0.4, "ta_da", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.1), lid=0.35)
S.set(KA_POINT + 0.45, "ta_da", "deadpan", dur=0.3, turn=0.4, look=(0.5, 0.9), lid=0.35)
S.set(T_LOOKDN, "stand", "deadpan", dur=0.4, turn=0.2, look=(0.0, 1.0), lid=0.4, tilt=0.08)
S.camera(KA_SQ, *cam(TS + 250, 0.55), 0.7, "smooth")
# burger
BURG_POP = dig_pull(BURG0, "hold_burger", look=(0.6, -0.2), dur=1.0)
burst_at(BURG_POP, lambda tt, p: (p["rhand"][0], p["rhand"][1] - 60))
S.set(BURG_POP + 0.2, "hold_burger", "deadpan", dur=0.3, turn=0.0, look=(0.7, -0.3), lid=0.35)
S.set(T_GULP - 0.2, "eat", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.0), lid=0.4, open=0.7)
S.sfx(T_GULP, "chomp", 0.06); S.sfx(T_GULP + 0.2, "gulp", 0.06)
S.set(T_GULP + 0.15, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.3, open=0.0)
S.sfx(INFL0, "boing", 0.08); S.shake(INFL0 + 0.1, 0.25, 6)
S.set(INFL1, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.8), lid=0.4)
S.set(KA_WOW, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.3)
# the chair
S.camera(WALK_CH, *cam(TS + 250, 0.5), 0.8, "smooth")
S.xkeys.append((WALK_CH, CHX - 540, 0.5, "smooth")); S.x = CHX - 540
S.set(T_SIT - 0.2, "sit_chair", "deadpan", dur=0.3, turn=0.4, look=(0.8, 0.0), lid=0.4)
S.sfx(T_SIT, "squeak", 0.04)
# NB: no deep lean while seated
SACK_DONE = dig_pull(SACK0, "sit_chair", look=(-0.6, -0.4), body0="sit_chair", dur=1.5, turn=0.0)
burst_at(SACK_POP, lambda tt, p: (SACK_X, FLOOR_Y - 600), r0=320, r1=520)
S.sfx(SACK_POP + 0.05, "thud", 0.12); S.shake(SACK_POP, 0.3, 10)
S.set(SACK_POP + 0.15, "sit_chair", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, -0.3), lid=0.3)
# gifts 1 + 2
for gt, gg in ((G1, G1_GIVE), (G2, G2_GIVE)):
    S.set(gt, "sit_reach", "deadpan", dur=0.25, turn=-0.3, look=(-1.0, 0.0), lid=0.35)
    S.set(gg - 0.15, "sit_give", "deadpan", dur=0.2, turn=0.5, look=(1.0, 0.2), lid=0.35)
    S.sfx(gg, "pop", 0.04)
S.set(G2_GIVE + 0.3, "sit_chair", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.35)
CAM_WIDE = cam(TS + 1500, 0.24)
S.camera(PULL, *CAM_WIDE, 0.9, "smooth")
S.set(T_STARE, "sit_chair", "dead_stare", dur=0.4, turn=0.5, look=(1.0, 0.0), lid=0.2)
S.sfx(PULL + 0.1, "slide_down", 0.025, dur=0.5)
S.camera(FAST0 - 0.1, *cam(TS + 400, 0.42), 0.8, "smooth")
S.set(FAST0, "sit_chair", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)

def rush_hook(t, p):
    if FAST0 + 0.2 <= t < FAST1:
        k = ramp(t, FAST0 + 0.2, FAST0 + 0.5)
        # arms swing between the sack (left) and the kid (right), faster and faster
        q = Q(t)
        ph = q * math.pi
        s = 0.5 + 0.5 * math.sin(ph)
        hip = p["hip"]; nk = p["neck"]
        p["lhand"] = lerp(p["lhand"], (nk[0] - 200 + 40 * s, nk[1] + 200 - 60 * s), k)
        p["lelb"] = lerp(p["lelb"], (nk[0] - 110, nk[1] + 210), k)
        p["rhand"] = lerp(p["rhand"], (nk[0] + 120 + 140 * s, nk[1] + 210 - 120 * s), k)
        p["relb"] = lerp(p["relb"], (nk[0] + 110, nk[1] + 220), k)
        p["sweat"] = ramp(t, FAST0 + 1.5, FAST1 - 0.5)
        p["turn"] = 0.5 * math.sin(ph + 1.0) * k
    return p
S.hook(rush_hook)
for k in range(NQ):
    tk = q_time(k + 4)
    if k < 14 or k % 3 == 0:
        S.sfx(tk, "pop", 0.03 if k < 14 else 0.02)
S.sfx(FAST1 - 2.0, "whoosh", 0.04, dur=1.5)
S.set(FAST1, "sit_chair", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5, sweat=1.0)
S.set(EMPTY, "sit_reach", "deadpan", dur=0.25, turn=-0.4, look=(-1.0, 0.4), lid=0.4, sweat=0.6)
S.camera(EMPTY, *cam(TS + 250, 0.55), 0.6, "smooth")
S.set(SHAKE_S, "sit_shake", "deadpan", dur=0.25, turn=-0.2, look=(-0.4, -0.6), lid=0.35, sweat=0.4)
S.sfx(SHAKE_S + 0.2, "flip", 0.04); S.sfx(SHAKE_S + 0.5, "flip", 0.03)
S.set(SHAKE_S + 0.9, "sit_chair", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.0), lid=0.4, sweat=0.0)
S.set(KC_UP + 0.2, "sit_chair", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, 0.0), lid=0.35)
S.set(KC_AT - 0.1, "sit_chair", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.3), lid=0.35)
# empty digs
dig_pull(DIG_E1, "sit_take", look=(0.8, -0.2), body0="sit_chair", dur=0.8, empty=True, turn=0.4)
S.set(DIG_E1 + 0.85, "sit_take", "deadpan", dur=0.2, turn=0.4, look=(0.8, -0.1), lid=0.45)
dig_pull(DIG_E2, "sit_take", look=(0.8, -0.2), body0="sit_chair", dur=0.6, empty=True, turn=0.4)
S.set(T_QUIV, "sit_chair", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.3), lid=0.45)
S.sfx(T_QUIV, "whine", 0.02)
S.set(FR_POP + 0.15, "sit_chair", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.0), lid=0.3)
S.set(FR_GIVE, "sit_take", "deadpan", dur=0.25, turn=-0.3, look=(-1.0, 0.0), lid=0.3, lelb=(430, 980), lhand=(330, 940), lhand_t="grip")
S.set(T_HANDKC - 0.15, "sit_give", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.3), lid=0.3)
S.sfx(TEDDY, "pop", 0.03); S.sfx(TEDDY + 0.1, "squeak", 0.03)
S.set(T_SMILE, "sit_chair", "happy", dur=0.6, turn=0.4, look=(1.0, 0.2), smile=0.5, lid=0.2, eyes="normal")
# the hug
S.camera(HUG0, *cam(CHX, 0.5), 0.6, "smooth")
S.set(HUG0 + 0.2, "sit_chair", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.2, eyescale=1.1)
S.set(SQZ, "sit_hug", "happy", dur=0.3, turn=0.0, look=(0.0, 0.0), smile=0.5, lid=0.3)
S.sfx(SQZ, "squeak", 0.05)
S.set(PFFT - 0.3, "sit_hug", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.6), lid=0.0, eyescale=1.25)
S.sfx(PFFT - 0.25, "blub", 0.04)
S.sfx(PFFT, "whoosh", 0.12, dur=1.6); S.sfx(PFFT, "slide_up", 0.05, dur=1.2)
S.set(PFFT + 0.05, "sit_chair", "deadpan", dur=0.05, ease="snap", show=0.0)
S.shake(PFFT, 0.3, 10)

# flight across the moon (overlay, screen space); he is hidden
def flight_ov(cr, t):
    if not flying(t): return
    u = ramp(t, FLY0, FLY1, "linear")
    for k, col in enumerate(NIGHT[::-1] + [NIGHT[0]]):
        cr.rectangle(0, k * 400, L.W, 401); cr.set_source_rgb(*col); cr.fill()
    rr = random.Random(9)
    for i in range(70):
        cr.arc(rr.uniform(0, L.W), rr.uniform(0, L.H), rr.uniform(2, 5), 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 0.9, 0.8); cr.fill()
    MX, MY, MR = 540, 1050, 460
    cr.arc(MX, MY, MR + 70, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.97, 0.85, 0.25); cr.fill()
    cr.arc(MX, MY, MR, 0, 2 * math.pi); cr.set_source_rgb(0.99, 0.96, 0.84); cr.fill()
    for (cx, cy, r) in ((-140, -90, 70), (120, 120, 50), (60, -180, 35), (-60, 200, 40)):
        cr.arc(MX + cx, MY + cy, r, 0, 2 * math.pi); cr.set_source_rgba(0.85, 0.82, 0.70, 0.6); cr.fill()
    # his silhouette: arcs across, left -> right, a little loop in the middle
    x = lerp(-250, L.W + 250, u)
    y = MY + 120 - 420 * math.sin(math.pi * u) + 140 * u
    ang = 0.4 * math.sin(u * 7) + 2 * math.pi * ramp(u, 0.55, 0.75)
    # air jet behind (runs off screen)
    for k in range(18):
        f = k / 18
        uu = max(0.0, u - f * 0.4)
        jx = lerp(-250, L.W + 250, uu); jy = MY + 120 - 420 * math.sin(math.pi * uu) + 140 * uu
        cr.arc(jx - 40, jy + 30, 34 * (1 - f) + 8, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.55 * (1 - f)); cr.fill()
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    ink = (0.06, 0.06, 0.09)
    cr.set_source_rgb(*ink); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.arc(0, -120, 52, 0, 2 * math.pi); cr.fill()
    cr.move_to(0, -70); cr.line_to(0, 70); cr.stroke()
    w = math.sin(t * 20)
    cr.move_to(0, -40); cr.line_to(-70, -80 + 20 * w); cr.move_to(0, -40); cr.line_to(70, -90 - 20 * w)
    cr.move_to(0, 70); cr.line_to(-50, 150 + 15 * w); cr.move_to(0, 70); cr.line_to(55, 140 - 15 * w); cr.stroke()
    if u < 0.5:   # the hat (still on), then it blows off (falls behind)
        cr.move_to(-50, -150); cr.line_to(70, -260); cr.line_to(50, -150); cr.close_path(); cr.fill()
        cr.arc(75, -265, 18, 0, 2 * math.pi); cr.fill()
    cr.restore()
    # the suit + beard fluttering off behind him
    for k, (col, du) in enumerate(((RED, 0.12), (WHITE, 0.2))):
        uu = max(0.0, u - du)
        sx = lerp(-250, L.W + 250, uu) - 60; sy = MY + 120 - 420 * math.sin(math.pi * uu) + 140 * uu + 300 * (u - uu) * 3
        if u > du:
            cr.save(); cr.translate(sx, sy); cr.rotate(t * 3 + k)
            sk_rect(cr, -50, -40, 50, 40, 4, sid=64900 + k, fill=col); cr.restore()
    if u >= 0.5:
        uu = 0.5
        hx = lerp(-250, L.W + 250, uu) + 80 - 200 * (u - 0.5); hy = MY + 120 - 420 + 70 + 900 * (u - 0.5)
        cr.save(); cr.translate(hx, hy); cr.rotate(t * 2)
        sk_poly(cr, [(-40, 0), (40, 0), (10, -90)], 4, sid=64910, fill=RED); cr.restore()
S.sfx(FLY0 + 0.3, "whine", 0.03)
S.sfx(FLY0 + 0.6, "twinkle", 0.04)

# landing
HX_L = TS - 300
S.cut(LAND - FR, cam=cam(TS - 200, 0.5), x=HX_L - 540)
S.set(LAND - FR, "sit_snow", "deadpan", dur=0.0, show=1.0, turn=0.0, look=(0.0, 0.0), lid=0.5, squash=0.3)
S.set(LAND + 0.2, "sit_snow", "deadpan", dur=0.3, ease="back", show=1.0, squash=0.0, look=(0.0, 0.0), lid=0.45)
S.sfx(LAND, "thud", 0.12); S.sfx(LAND + 0.02, "poof", 0.06); S.shake(LAND, 0.3, 10)
S.sfx(CHEER, "clap", 0.04); S.sfx(CHEER + 0.25, "clap", 0.03)
S.set(CHEER + 0.3, "sit_snow", "deadpan", dur=0.3, turn=0.3, look=(0.6, 0.0), lid=0.4)
S.set(HAT_BACK, "sit_snow", "deadpan", dur=0.4, turn=0.0, look=(0.0, -1.0), lid=0.3)
S.sfx(HAT_ON2, "pat", 0.03)
S.set(HAT_ON2 + 0.05, "sit_snow", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.sfx(GIFT_DROP - 0.1, "twinkle", 0.05); S.sfx(GIFT_DROP + 0.05, "twinkle", 0.04)
S.sfx(GIFT_LAND, "tok", 0.06)
S.set(GIFT_LAND + 0.1, "sit_snow", "deadpan", dur=0.3, turn=0.0, look=(0.2, 0.9), lid=0.4, tilt=0.05)
S.set(T_US, "sit_snow", "happy", dur=0.4, turn=0.0, look=(0.0, 0.0), smile=0.4, lid=0.25, eyes="normal")
S.camera(HAT_BACK, *cam(TS - 250, 0.6), 1.2, "smooth")

def land_prop(cr, t, p, ly):
    if t < LAND - FR: return
    hx = p["hip"][0]
    if ly == "back":
        # the suit + beard lying in the snow by the chair
        sk_ell(cr, CHX + 120, FLOOR_Y - 20, 200, 40, 5, sid=64920, fill=RED)
        sk_ell(cr, CHX + 260, FLOOR_Y - 30, 90, 30, 4, sid=64921, fill=WHITE)
    if ly == "front" and t < CUT_ASK - FR:
        # snowbank around his lower half
        sk_ell(cr, hx, FLOOR_Y - 40, 330, 110, 5, sid=64930, fill=SNOW)
        if t < LAND + 0.5:
            u = (t - LAND) / 0.5
            for k in range(6):
                ang = math.pi + k * math.pi / 5
                O.draw_smoke_puff(cr, hx + 300 * u * math.cos(ang), FLOOR_Y - 120 + 200 * u * math.sin(ang), 60 + 50 * u, alpha=0.8 * (1 - u))
        # the button present
        if t >= GIFT_DROP:
            u = ramp(t, GIFT_DROP, GIFT_LAND, "inn")
            gx = hx + 150; gy = lerp(FLOOR_Y - 2400, FLOOR_Y - 120, u)
            draw_present(cr, gx, gy, s=0.7, col=RED, rib=GOLD, sid=64940)
            # tag: TO: ?
            cr.save(); cr.translate(gx + 70, gy - 60); cr.rotate(0.25)
            sk_rect(cr, 0, -36, 140, 36, 3, sid=64941, fill=(1.0, 1.0, 0.92))
            draw_text(cr, "TO: ?", 70, 0, 36, color=(25, 25, 40)); cr.restore()
S.prop(land_prop)

def crowd_cheer(cr, t):
    """a few kids cheering behind him after he lands."""
    if not (LAND - FR <= t < CUT_ASK - FR): return
    up = 1.0 if t >= CHEER and int((t - CHEER) * 4) % 2 == 0 else 0.0
    for k, x in enumerate((TS - 900, TS + 300, TS + 520, TS + 760, TS + 1000)):
        mini_kid(cr, x, t, s=0.5, col=KID_COLS[k], seed=k, arms_up=up if k % 2 == 0 else (1 - up if t >= CHEER else 0), face=-1 if x > HX_L else 1)

# ---------------------------------------------------------------- the costume (drawn on him)
def hat_on(t): return HAT_POP <= t and not flying(t) and not (PFFT <= t < HAT_ON2)
def suit_on(t): return T_POOF + 0.1 <= t < PFFT
def beard_on(t): return T_BEARDON <= t < PFFT

def belly(t):
    if t < INFL0 or t >= PFFT: return 0.0
    b = back_out(ramp(t, INFL0, INFL1, "linear"), 2.2)
    if SQZ <= t < PFFT:
        b *= 1.0 + 0.12 * math.sin((t - SQZ) * 30) * ramp(t, SQZ, SQZ + 0.2)
    return b

def draw_hat(cr, p, t, over_eyes=0.0, flop=0.0):
    hx, hy = p["head"]; R = C.HEAD_R
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    yb = -R * 0.55 + R * 0.75 * over_eyes
    sway = 0.15 * math.sin(t * 2.5)
    tip = (R * (0.95 + 0.2 * sway), yb - R * 1.25)
    sk_poly(cr, [(-R * 0.95, yb), (R * 0.1, yb - R * 1.35), tip, (R * 0.95, yb)], 6, sid=64950, fill=RED)
    sk_rect(cr, -R * 1.08, yb - R * 0.12, R * 1.08, yb + R * 0.28, 6, sid=64951, fill=WHITE)
    sk_circ(cr, tip[0] + 6, tip[1] + 12, R * 0.22, 5, sid=64952, fill=WHITE)
    cr.restore()

def draw_beard(cr, p):
    hx, hy = p["head"]; R = C.HEAD_R; tn = p.get("turn", 0.0)
    cr.save(); cr.translate(hx + tn * R * 0.25, hy); cr.rotate(p.get("tilt", 0.0))
    pts = []
    n = 14
    for k in range(n + 1):
        a = math.pi * k / n
        r = R * 0.95 + 18 * math.sin(k * 2.3)
        pts.append((-math.cos(a) * r * 0.95, R * 0.25 + math.sin(a) * r * 0.95))
    pts += [(R * 0.75, R * 0.2), (R * 0.3, R * 0.35), (0, R * 0.25), (-R * 0.3, R * 0.35), (-R * 0.75, R * 0.2)]
    sk_poly(cr, pts, 5, sid=64960, fill=WHITE)
    # moustache
    for d in (-1, 1):
        sk_ell(cr, d * R * 0.25, R * 0.33, R * 0.28, R * 0.13, 4, sid=64961 + (d > 0), fill=WHITE)
    cr.restore()

def draw_suit(cr, p, t, b):
    nk, hp = p["neck"], p["hip"]
    # sleeves
    for e, h in (("lelb", "lhand"), ("relb", "rhand")):
        pts = [nk, p[e], p[h]]
        sketch_line(cr, pts, 40, sid=64970, amp=0.2, color=(0.07, 0.07, 0.08))
        sketch_line(cr, pts, 30, sid=64971, amp=0.2, color=RED)
        cx, cy = lerp(p[e], p[h], 0.86)
        cr.arc(cx, cy, 22, 0, 2 * math.pi); cr.set_source_rgb(*WHITE); cr.fill_preserve()
        cr.set_source_rgb(0.07, 0.07, 0.08); cr.set_line_width(4); cr.stroke()
    # torso
    w0, w1 = 70, 85
    sk_poly(cr, [(nk[0] - w0, nk[1] + 10), (nk[0] + w0, nk[1] + 10), (hp[0] + w1, hp[1] + 40), (hp[0] - w1, hp[1] + 40)], 6,
            sid=64972, fill=RED)
    if b > 0.02:
        (cx, cy), r = O.belly_geom(p, b)
        r *= 1.05
        sk_ell(cr, cx, cy, r, r * 0.96, 6, sid=64973, fill=RED)
        by = cy + r * 0.15
        cr.rectangle(cx - r * 0.98, by - 22, r * 1.96, 44); cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()
        sk_rect(cr, cx - 30, by - 30, cx + 30, by + 30, 5, sid=64974, fill=GOLD)
    else:
        by = lerp(nk[1], hp[1], 0.7)
        cr.rectangle(nk[0] - 80, by - 20, 160, 40); cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()
        sk_rect(cr, nk[0] - 26, by - 26, nk[0] + 26, by + 26, 5, sid=64974, fill=GOLD)
    sk_rect(cr, hp[0] - w1 - 10, hp[1] + 20, hp[0] + w1 + 10, hp[1] + 60, 5, sid=64975, fill=WHITE)
    sk_rect(cr, nk[0] - 70, nk[1] - 5, nk[0] + 70, nk[1] + 30, 5, sid=64976, fill=WHITE)

def costume(cr, t, p, ly):
    if ly != "front" or p.get("show", 1.0) < 0.5 or flying(t): return
    sc = suit_on(t)
    if not sc and not in_pg(t) or (in_pg(t)):
        E63.draw_tag(cr, p, written=1.0)
    # bracelet (right wrist)
    if not sc:
        el, hd = p["relb"], p["rhand"]
        x, y = lerp(el, hd, 0.8); ang = math.atan2(hd[1] - el[1], hd[0] - el[0])
        E63.draw_bracelet(cr, x, y, ang=ang + math.pi / 2, s=0.8)
    if sc:
        draw_suit(cr, p, t, belly(t))
        L.draw_grips(cr, p)
    if beard_on(t): draw_beard(cr, p)
    if hat_on(t):
        if t < T_HATON:
            hx, hy = p["rhand"]
            cr.save(); cr.translate(hx - C.HEAD_R * 0.1 + 0 * 1, hy - 40 + C.HEAD_R * 0.55);
            draw_hat(cr, dict(head=(0, 0), tilt=0.3), t); cr.restore()
        elif HAT_BACK <= t < HAT_ON2:
            hx, hy = p["head"]
            u = ramp(t, HAT_BACK, HAT_ON2, "out")
            cr.save(); cr.translate(0, -900 * (1 - u)); cr.translate(hx, hy); cr.rotate(0.4 * math.sin(t * 6) * (1 - u)); cr.translate(-hx, -hy)
            draw_hat(cr, p, t); cr.restore()
        else:
            oe = 0.0
            if T_HATON <= t < T_HATUP + 0.2:
                oe = ramp(t, T_HATON + 0.15, T_HATON + 0.35, "out") * (1 - ramp(t, T_HATUP - 0.05, T_HATUP + 0.15))
            draw_hat(cr, p, t, over_eyes=oe)
    if BEARD_POP <= t < T_BEARDON:
        hx, hy = p["rhand"]
        draw_beard(cr, dict(head=(hx - 10, hy - 140), turn=0.0, tilt=0.2))
    if BURG_POP <= t < T_GULP:
        hx, hy = p["rhand"]
        O.draw_burger(cr, hx, hy - 60, s=0.8, sid=64980)
    # carried gift (G1/G2 + the friend's present to the kid)
    for gt, gg in ((G1, G1_GIVE), (G2, G2_GIVE)):
        if gt + 0.2 <= t < gg:
            hx, hy = (p["lhand"] if t < gg - 0.15 else p["rhand"])
            draw_present(cr, hx, hy + 70, s=0.8, sid=64990)
    if FR_GIVE + 0.1 <= t < T_HANDKC:
        hx, hy = p["lhand"] if t < T_HANDKC - 0.15 else p["rhand"]
        draw_present(cr, hx, hy + 70, s=0.8, col=GREEN, rib=RED, sid=64610)
    # shaking the empty sack upside down
    if SHAKE_S <= t < SHAKE_S + 0.9:
        hx = (p["lhand"][0] + p["rhand"][0]) / 2; hy = (p["lhand"][1] + p["rhand"][1]) / 2
        cr.save(); cr.translate(hx, hy - 20); cr.rotate(math.pi + 0.15 * math.sin(t * 25))
        draw_sack(cr, 0, 0, s=0.5, empty=1.0); cr.restore()
S.prop(costume)

def poof_cover(cr, t, p, ly):
    pass

def back_layer(cr, t, p, ly):
    if in_pg(t):
        if ly == "back":
            draw_friend(cr, t)
        return
    if ly == "back":
        draw_sack_world(cr, t)
        draw_crowd(cr, t, False)
        crowd_cheer(cr, t)
        draw_kids(cr, t)
        draw_friend(cr, t)
    else:
        draw_crowd(cr, t, True)
        gift_flights(cr, t)
        # the group hug: kids pile in around him
        if HUG0 <= t < PFFT:
            u = ramp(t, HUG0, SQZ, "out")
            for k in range(7):
                d = -1 if k % 2 else 1
                x0 = CHX + d * (1400 + 200 * k)
                x1 = CHX + d * (150 + 60 * (k // 2))
                x = lerp(x0, x1, u)
                mini_kid(cr, x, t, s=0.5 + 0.04 * (k % 3), col=KID_COLS[k], seed=k + 3, arms_up=0.0, walk=1.0 - u, face=-d)
S.prop(back_layer)

# ---------------------------------------------------------------- the ask (donation page first)
AX = TS - 200
S.cut(CUT_ASK - FR, cam=cam(TS - 330, 0.58), x=AX - 540)
S.set(CUT_ASK - FR, "stand", "deadpan", dur=0.0, nowalk=0.0, show=1.0, smile=0.3)
S.x = AX - 540
DONATE = ["TO GIVE A REAL", "KID A TOY,", "PLEASE DONATE", "TO TOYS FOR TOTS", "AT TOYSFORTOTS", ".ORG"]
ASKL = ["TELL ME", "WHAT TO DO", "NEXT IN THE", "COMMENTS"]
NOW = [0.0]
_orig_front = L.sign_front
F_DON = _orig_front(" ".join(DONATE), lines=DONATE)
F_ASK = _orig_front(" ".join(ASKL), lines=ASKL)
def _front(cr, w, h): (F_ASK if NOW[0] >= T_PAGE + 0.18 else F_DON)(cr, w, h)
L.sign_front = lambda *a, **k: _front
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD + 3.6, push=False, keep=dict(smile=0.3))
L.sign_front = _orig_front
S.sfx(T_PAGE, "flip", 0.07)
S.camera(T_ASK + 6.9, *cam(AX - 60, 0.66), 2.0)
def page_flip(cr, t, p, ly):
    if ly != "front" or not (T_PAGE <= t < T_PAGE + 0.36): return
    u = (t - T_PAGE) / 0.36
    cx, cy = AX, 1120 - 16
    top = cy - 280 + 26
    if u < 0.5:
        L.sketch_rect(cr, cx - 205, top, cx + 205, top + (560 - 60) * (1 - 2 * u), 4, sid=58900, fill=(1, 1, 1))
    else:
        L.sketch_rect(cr, cx - 205, top - 160 * (u - 0.5) * 2, cx + 205, top, 4, sid=58901, fill=(0.95, 0.95, 0.93))
S.prop(page_flip)

def ask_extra(cr, t, p, ly):
    """during the ask: the hat on him, the shy kid with the teddy + the friend (drawn by back_layer)."""
    pass

def now_ov(cr, t):
    NOW[0] = t
S.overlays.insert(0, now_ov)
S.overlays.insert(1, white_ov)
S.overlays.insert(2, flight_ov)
S.blink(1.4, 5.5, 10.6, 20.0, 27.5, 39.9, 46.0, 52.0, 58.5)
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build(T_END)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); NOW[0] = tt; L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day064.mp4", T_END)

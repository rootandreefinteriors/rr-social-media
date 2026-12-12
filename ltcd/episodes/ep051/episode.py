"""Day 51: IG @cr1ms0n_h0rnet: "Have fun playing with the children and watch them grow up until they're big enough that you
have to say goodbye". See BEATS.md.
At LUNAR CENTRAL he reads the card; the train doors open and Bub's three siblings hop out; Bub hops onto his head; they all run
out to the right to MOON PARK (LOW GRAVITY - HOLD ON TO YOUR KIDS). Seesaw: three babies don't budge him, Bub does - he's
launched into the sandbox; they build a sandcastle round his head and Bub plants a flag on it. Swings: one push and the babies
loop the loop; he laughs. The growth chart: 1, 6 (they can't stand still), 13 (phones), 18 (he needs a ladder). Grown-up Bub
pushes HIM on the swing with one finger. The shuttle to Earth lands. Suitcases, a group hug that lifts him off the ground, Bub
gives him the conductor's cap. They board, it launches, a dot reaches the Earth. A tiny parachute brings back one giant bag:
LAUNDRY. LOVE, BUB. The ask in the park, in the cap.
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
_spec = importlib.util.spec_from_file_location("ep050_episode", os.path.join(HERE, "..", "ep050", "episode.py"))
E50 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E50)
L.render_frame = _RF; L.sign_front = _SF
E49 = E50.E49
E48 = E50.E48

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E48.cam
baby = E48.baby
alien = E48.alien
GREEN = E48.GREEN
back_out = E48.back_out
deadpan_pull = E48.deadpan_pull
cap = E50.cap

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("push", lelb=(640, 1010), lhand=(790, 1040), relb=(660, 990), rhand=(810, 1000), lhand_t="open", rhand_t="open", lean=0.06)
P_("wave_up", relb=(650, 760), rhand=(640, 600), rhand_t="open", lelb=(470, 980), lhand=(460, 1130))
P_("hands_up", lelb=(450, 900), lhand=(420, 760), relb=(630, 900), rhand=(660, 760), lhand_t="open", rhand_t="open")

# ================================================================ places
HZ = E50.HZ                           # where day 50 left him (the platform)
STOPX = E50.STOPX
TF50 = E50.T_END - 1.0                # LUNAR CENTRAL, frozen as it was left
DOOR_X = STOPX - 800.0
TR_TOP = E50.TRAIN_B - E50.TRAIN_H
PX = 240000000.0                      # MOON PARK
SIGN_X = PX - 700.0
SSX = PX + 900.0                      # the seesaw pivot
SS_L = 480.0; SS_PY = FLOOR_Y - 110.0; SS_A = 0.21
SBX = SSX + 1800.0                    # the sandbox
SWX = PX + 5200.0                     # the swings
BEAM_Y = FLOOR_Y - 1050.0; RL = 820.0
SW_XS = [SWX - 540.0, SWX - 180.0, SWX + 180.0, SWX + 540.0]
GCX = PX + 8200.0                     # the growth chart
SHX = PX + 11500.0                    # the shuttle pad
HXB = SHX + 1750.0                    # him at the goodbye (right of the pad)

# ================================================================ timeline
T_READ = 0.3
T_DOOR = 2.5
SIB_HOP = (2.85, 3.15, 3.45)
T_LOOKK = 3.4
T_BUBHOP = 4.3; T_BUBON = 4.8
T_US0 = 5.0
CUT_RUN = 5.5; RUN_D = 1.0
CUT_PARK = 6.5; PARK_IN = 7.1
CUT_SS = 7.8
SS_LAND = (8.2, 8.65, 9.1)
T_BUBSS = 9.7; T_FLIP = 10.2; T_LAND = 12.0
CUT_SB = 12.0
CASTLE0, CASTLE1 = 12.6, 14.4
T_FLAG = 14.6; T_US1 = 15.1; T_SMILE1 = 15.5
CUT_SW = 16.4
PUSH = (16.8, 17.55, 18.3)
LOOP0 = 18.3; T_HAPPY = 18.7; T_LAUGH = 19.3
CUT_GC = 21.0
MARKS = [(21.5, "1"), (24.6, "6"), (26.2, "13"), (31.6, "18")]
GROW = (22.6, 25.5, 27.9)
T_LOOKUP = 28.3; PULL_L = 28.8; CUT_LAD = 31.3; T_US2 = 32.4
CUT_SW2 = 33.0; PUSH2 = 33.5
CUT_SH = 36.2; SH_DOWN = 37.8
CUT_BAGS = 38.6
HUG0 = 39.2; LIFT0 = 39.5; LIFT1 = 41.3
CAP0 = 41.7; CAP1 = 42.6; T_SMILE2 = 42.8
CUT_BOARD = 43.5
CUT_DOOR = 45.0; DOOR_SHUT = 46.0
CUT_LAUNCH = 46.4; CNT = (46.5, 46.9, 47.3); LIFT = 47.7; GONE = 49.0
CUT_WAVE = 49.0; DOT0, DOT1 = 49.2, 50.8
T_LOWER = 51.1
T_CHUTE = 51.5; T_THUD = 53.0; T_POPOUT = 53.8; T_US3 = 54.4
CUT_ASK = 55.1
T_ASK = 55.3; ASK_HOLD = 5.6
T_END = T_ASK + 6.9 + ASK_HOLD

BOUNDS = [("station", CUT_RUN), ("run", CUT_PARK), ("park", CUT_SS), ("seesaw", CUT_SB), ("sand", CUT_SW), ("swing", CUT_GC),
          ("chart", CUT_SW2), ("swing2", CUT_SH), ("shuttle", CUT_BAGS), ("bye", CUT_BOARD), ("board", CUT_DOOR),
          ("door", CUT_LAUNCH), ("launch", CUT_WAVE), ("wave", CUT_ASK)]
def mode(t):
    for name, c in BOUNDS:
        if t < c - FR: return name
    return "ask"

def pw(t, a, b):
    return 1.0 if a <= t < b else 0.0

# ================================================================ the kids
ADULT = 2.5
STAGES = [0.0, 0.75, 1.35, ADULT]       # 0 = baby, else alien scale
def stage_s(t):
    """(scale, is_baby) for the chart montage onwards (pops at GROW[i])."""
    if t < GROW[0]: return (0.0, True)
    i = max(j for j, g in enumerate(GROW) if t >= g)
    u = ramp(t, GROW[i], GROW[i] + 0.35, "linear")
    a, b = STAGES[i], STAGES[i + 1]
    if i == 0:
        if u < 0.5: return (0.0, True)
        return (b * back_out(ramp(u, 0.5, 1.0, "linear")), False)
    return (lerp(a, b, back_out(u)), False)

def alien_head(x, yf, s):
    return x, yf - 345 * s

def kid(cr, t, i, x, yf, s, is_baby, look=(0.0, 0.0), blink=0.0, smile=0.0, reach=None, larm=None, phone=False,
        bag=False, cap_on=True, curl_k=None, ang=0.0, wow=0.0):
    """kid i (0 = BUB) standing/sitting with feet at (x, yf)."""
    sid = 80000 + i * 60
    if curl_k is None: curl_k = 0.3 * math.sin(t * 3 + i)
    if is_baby:
        by = yf - 112
        if ang:
            cr.save(); cr.translate(x, by); cr.rotate(ang); cr.translate(-x, -by)
        baby(cr, x, by, s=1.0, look=look, blink=blink, sid=sid, curl_k=curl_k)
        if i == 0:
            E50.bub_tag(cr, x, by, 1.0)
            if cap_on: cap(cr, x, by - 38, s=1.25, ang=-0.12)
        if ang: cr.restore()
        return
    if phone:
        reach = (x + 26 * s, yf - 205 * s); larm = (x - 26 * s, yf - 205 * s)
    alien(cr, x, yf, s, look=look, reach=reach, larm=larm, blink=blink, sid=sid, smile=smile, bow=False)
    hx, hy = alien_head(x, yf, s)
    sketch_line(cr, [(hx, hy - 90 * s), (hx + 6 * s, hy - 122 * s - 10 * curl_k * s), (hx + 26 * s, hy - 130 * s),
                     (hx + 30 * s, hy - 112 * s)], 5 * max(0.8, s), sid=sid + 30, amp=0.15)
    if i == 0:
        E49.name_tag(cr, x, yf - 150 * s, s=0.28 * s, ang=0.05, text="BUB")
        if cap_on: cap(cr, hx, hy - 78 * s, s=1.15 * s, ang=-0.08)
    if phone:
        px_, py_ = x, yf - 215 * s
        cr.save(); cr.translate(px_, py_); cr.scale(s, s)
        cr.arc(0, -40, 70, 0, 2 * math.pi); cr.set_source_rgba(0.5, 0.8, 1.0, 0.25); cr.fill()
        sk_rect(cr, -26, -42, 26, 10, 3, sid=sid + 40, fill=(0.12, 0.12, 0.16))
        sk_rect(cr, -20, -36, 20, 2, 2, sid=sid + 41, fill=(0.55, 0.85, 1.0))
        cr.restore()
    if bag:
        hxr, hyr = reach if reach is not None else (x + 80 * s, yf - 110 * s)
        suitcase(cr, hxr, hyr, s * 0.8, sid=sid + 45, sticker=(i == 0))

def suitcase(cr, x, y, s=1.0, sid=81000, sticker=False, on_ground=False):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if not on_ground:
        sketch_line(cr, [(-18, 0), (-18, 30)], 5, sid=sid, amp=0.1); sketch_line(cr, [(18, 0), (18, 30)], 5, sid=sid + 1, amp=0.1)
        sketch_line(cr, [(-18, 0), (18, 0)], 5, sid=sid + 2, amp=0.1)
        oy = 30
    else:
        oy = -150
    sk_rect(cr, -95, oy, 95, oy + 150, 4, sid=sid + 3, fill=(0.62, 0.36, 0.22))
    sketch_line(cr, [(-95, oy + 50), (95, oy + 50)], 3, sid=sid + 4, amp=0.1, alpha=0.6)
    if sticker:   # a little train sticker
        sk_rect(cr, -60, oy + 70, 20, oy + 125, 3, sid=sid + 5, fill=(0.85, 0.87, 0.92))
        sk_circ(cr, -40, oy + 128, 9, 2, sid=sid + 6, fill=(0.2, 0.2, 0.22)); sk_circ(cr, 0, oy + 128, 9, 2, sid=sid + 7, fill=(0.2, 0.2, 0.22))
    cr.restore()

# ================================================================ park furniture
def park_sign(cr, t, sid=82000):
    x = SIGN_X
    for d in (-1, 1):
        sk_rect(cr, x + d * 300 - 14, FLOOR_Y - 900, x + d * 300 + 14, FLOOR_Y - 10, 3, sid=sid + (d > 0), fill=(0.55, 0.40, 0.28))
    sk_rect(cr, x - 400, FLOOR_Y - 1240, x + 400, FLOOR_Y - 860, 6, sid=sid + 2, fill=(0.98, 0.95, 0.85))
    draw_text(cr, "MOON PARK", x, FLOOR_Y - 1150, 92, color=(40, 110, 60))
    draw_text(cr, "LOW GRAVITY", x, FLOOR_Y - 1035, 50, color=(60, 60, 70))
    draw_text(cr, "HOLD ON TO YOUR KIDS", x, FLOOR_Y - 960, 44, color=(190, 50, 50))

def ss_angle(t):
    """+ = his (left) end down."""
    m = mode(t)
    if m in ("seesaw",) and t >= T_FLIP:
        return lerp(SS_A, -SS_A, back_out(ramp(t, T_FLIP, T_FLIP + 0.15, "linear"), 1.2))
    if m in ("sand", "swing", "chart", "swing2", "shuttle", "bye", "board", "door", "launch", "wave", "ask"): return -SS_A
    return SS_A

def ss_point(a, d):
    """point on the board at distance d from the pivot (d < 0 = left)."""
    return (SSX + d * math.cos(a), SS_PY - d * math.sin(a))

def seesaw(cr, t, sid=82100):
    sk_poly(cr, [(SSX - 80, FLOOR_Y), (SSX, SS_PY), (SSX + 80, FLOOR_Y)], 5, sid=sid, fill=(0.85, 0.30, 0.25))
    a = ss_angle(t)
    l = ss_point(a, -SS_L - 40); r = ss_point(a, SS_L + 40)
    nx, ny = math.sin(a) * 0 , 0
    pts = [(l[0], l[1] - 14), (r[0], r[1] - 14), (r[0], r[1] + 14), (l[0], l[1] + 14)]
    sk_poly(cr, pts, 5, sid=sid + 1, fill=(0.98, 0.80, 0.25))
    for d in (-SS_L + 30, SS_L - 30):   # handles
        hx, hy = ss_point(a, d)
        sketch_line(cr, [(hx, hy - 14), (hx, hy - 90)], 7, sid=sid + 2 + (d > 0), amp=0.1)
        sketch_line(cr, [(hx - 40, hy - 90), (hx + 40, hy - 90)], 7, sid=sid + 4 + (d > 0), amp=0.1)

def sandbox(cr, t, layer, sid=82200):
    x0, x1 = SBX - 480, SBX + 480
    if layer == "back":
        sk_ell(cr, SBX, FLOOR_Y - 100, 470, 60, 4, sid=sid, fill=(0.80, 0.80, 0.82))
        sk_rect(cr, x0, FLOOR_Y - 100, x1, FLOOR_Y + 10, 5, sid=sid + 2, fill=(0.76, 0.56, 0.34))
        return
    # the dust mound (front)
    pts = [(x0 + 20, FLOOR_Y - 40)]
    for k in range(13):
        xx = lerp(x0 + 40, x1 - 40, k / 12)
        pts.append((xx, FLOOR_Y - 230 - 30 * math.sin(k * 1.7) - 40 * math.sin(math.pi * k / 12)))
    pts.append((x1 - 20, FLOOR_Y - 40))
    sk_poly(cr, pts, 5, sid=sid + 1, fill=(0.80, 0.80, 0.82), amp=0.3)
    sk_rect(cr, x0, FLOOR_Y - 100, x1, FLOOR_Y + 10, 5, sid=sid + 2, fill=(0.76, 0.56, 0.34))
    for k in range(4):
        sketch_line(cr, [(x0 + 30 + 240 * k, FLOOR_Y - 60), (x0 + 200 + 240 * k, FLOOR_Y - 60)], 3, sid=sid + 3 + k, amp=0.2, alpha=0.5)

def castle(cr, t, sid=82300):
    """the sandcastle built round his head."""
    if mode(t) != "sand" or t < CASTLE0: return
    b = ramp(t, CASTLE0, CASTLE1, "linear")
    parts = [(-400, 0.0), (400, 0.15), (-235, 0.35), (235, 0.5), (0, 0.7)]
    yb = FLOOR_Y - 210
    for j, (dx, b0) in enumerate(parts):
        k = back_out(ramp(b, b0, b0 + 0.14, "linear"))
        if k <= 0: continue
        if dx == 0:   # the wall in front of his neck
            h = 120 * k
            sk_rect(cr, SBX - 260, yb - h, SBX + 260, yb + 40, 4, sid=sid + j, fill=(0.86, 0.86, 0.88))
            for c in range(5):
                cx = SBX - 230 + 115 * c
                sk_rect(cr, cx - 28, yb - h - 40 * k, cx + 28, yb - h + 2, 3, sid=sid + 20 + c, fill=(0.86, 0.86, 0.88))
            continue
        h = (320 if abs(dx) < 400 else 230) * k
        w = 80 if abs(dx) < 400 else 70
        x = SBX + dx
        sk_rect(cr, x - w, yb - h, x + w, yb + 40, 4, sid=sid + j, fill=(0.84, 0.84, 0.86))
        for c in (-1, 0, 1):
            sk_rect(cr, x + c * w * 0.7 - 18, yb - h - 34 * k, x + c * w * 0.7 + 18, yb - h + 2, 3, sid=sid + 30 + j * 3 + c, fill=(0.84, 0.84, 0.86))
        sk_rect(cr, x - 18, yb - h * 0.6, x + 18, yb - h * 0.6 + 50, 2, sid=sid + 50 + j, fill=(0.3, 0.3, 0.34))
        if k > 0.9:
            sketch_line(cr, [(x, yb - h - 34), (x, yb - h - 110)], 4, sid=sid + 60 + j, amp=0.1)
            sk_poly(cr, [(x, yb - h - 110), (x + 50, yb - h - 95), (x, yb - h - 80)], 3, sid=sid + 70 + j, fill=(0.9, 0.3, 0.3))

def swing_theta(i, t):
    m = mode(t)
    if m == "swing":
        if i == 0:
            if t < PUSH[0]: return 0.0
            if t < LOOP0:
                amp = 0.55 * smooth(ramp(t, PUSH[0], PUSH[0] + 0.3)) + 0.7 * smooth(ramp(t, PUSH[1], PUSH[1] + 0.3))
                return amp * math.sin(2 * math.pi * (t - PUSH[0]) / 0.75)
            return 7.0 * (t - LOOP0) + 1.2 * (t - LOOP0) ** 2 * (1 - ramp(t, LOOP0, LOOP0 + 0.5)) * 0
        t0 = LOOP0 + 0.35 + 0.25 * i
        if t < t0: return 0.35 * math.sin(2 * math.pi * (t - CUT_SW) / 1.4 + i * 1.3)
        return 0.35 * math.sin(2 * math.pi * (t0 - CUT_SW) / 1.4 + i * 1.3) + 7.0 * (t - t0) * smooth(ramp(t, t0, t0 + 0.4)) \
            + 0.0
    if m == "swing2" and i == 0:
        if t < PUSH2: return 0.0
        d = t - PUSH2
        return 3.0 * d * d if d < 0.6 else 1.08 + 3.6 * (d - 0.6)
    return 0.0

def seat_pt(i, th, dist=RL):
    x0 = SW_XS[i]
    return (x0 + dist * math.sin(th), BEAM_Y + dist * math.cos(th))

def swings(cr, t, sid=82400, skip_kids=False):
    # the frame
    for d in (-1, 1):
        x = SWX + d * 1150
        sketch_line(cr, [(x - 160, FLOOR_Y), (x, BEAM_Y - 20), (x + 160, FLOOR_Y)], 10, sid=sid + (d > 0), amp=0.15,
                    color=(0.80, 0.25, 0.22))
    sk_rect(cr, SWX - 1200, BEAM_Y - 34, SWX + 1200, BEAM_Y + 6, 4, sid=sid + 3, fill=(0.80, 0.25, 0.22))
    m = mode(t)
    for i in range(4):
        th = swing_theta(i, t)
        c, sn = math.cos(th), math.sin(th)
        x0 = SW_XS[i]
        for d in (-1, 1):
            a = (x0 + d * 70 * c, BEAM_Y + d * 70 * -sn * -1 * 0 + 0)
            a = (x0 + d * 70 * c, BEAM_Y - d * 70 * sn)
            b = (x0 + d * 70 * c + RL * sn, BEAM_Y - d * 70 * sn + RL * c)
            sketch_line(cr, [a, b], 3.5, sid=sid + 10 + i * 2 + (d > 0), amp=0.1, color=(0.35, 0.35, 0.4))
        sx, sy = seat_pt(i, th)
        cr.save(); cr.translate(sx, sy); cr.rotate(-th)
        sk_rect(cr, -95, -8, 95, 16, 3, sid=sid + 20 + i, fill=(0.25, 0.45, 0.85))
        cr.restore()
        if m == "swing" and not skip_kids:
            hx, hy = seat_pt(i, th, RL - 112)
            look = (-math.sin(th) * 0.5, -0.4)
            cr.save(); cr.translate(sx, sy); cr.rotate(-th); cr.translate(-sx, -sy)
            kid(cr, t, i, sx, sy + 4, 0, True, look=look, curl_k=0.8 * math.sin(t * 9 + i))
            cr.restore()

def chart(cr, t, sid=82500):
    x = GCX
    sk_rect(cr, x - 95, FLOOR_Y - 1300, x + 95, FLOOR_Y, 5, sid=sid, fill=(0.93, 0.80, 0.58))
    for k in range(1, 13):
        y = FLOOR_Y - 100 * k
        sketch_line(cr, [(x - 95, y), (x - (40 if k % 5 else 10), y)], 3, sid=sid + k, amp=0.1, alpha=0.8)
    sk_rect(cr, x - 160, FLOOR_Y - 1420, x + 160, FLOOR_Y - 1300, 4, sid=sid + 20, fill=(0.40, 0.65, 0.90))
    draw_text(cr, "HOW BIG?", x, FLOOR_Y - 1360, 50, color=(255, 255, 255))
    for j, (tm, lab) in enumerate(MARKS):
        if t < tm + 0.3: continue
        y = MARK_Y[j]
        k = ramp(t, tm + 0.3, tm + 0.6, "linear")
        sketch_line(cr, [(x - 85, y), (x - 85 + 170 * k, y)], 7, sid=sid + 30 + j, amp=0.2)
        if t >= tm + 0.6:
            draw_text(cr, lab, x - 30, y - 34, 46, color=(30, 30, 40))

MARK_Y = [FLOOR_Y - 190, FLOOR_Y - 345, FLOOR_Y - 610, FLOOR_Y - 1120]

def ladder(cr, x, yb, s=1.0, sid=82600, h=1.0):
    cr.save(); cr.translate(x, yb); cr.scale(s, s * h)
    sketch_line(cr, [(-110, 0), (-40, -400)], 9, sid=sid, amp=0.1, color=(0.95, 0.72, 0.15))
    sketch_line(cr, [(110, 0), (40, -400)], 9, sid=sid + 1, amp=0.1, color=(0.95, 0.72, 0.15))
    for k in range(1, 4):
        y = -100 * k; w = 110 - 70 * k / 4
        sketch_line(cr, [(-w, y), (w, y)], 7, sid=sid + 2 + k, amp=0.1, color=(0.85, 0.6, 0.1))
    sk_rect(cr, -70, -414, 70, -394, 3, sid=sid + 9, fill=(0.6, 0.6, 0.65))
    cr.restore()

# ---------------------------------------------------------------- the shuttle
def shuttle_y(t):
    m = mode(t)
    if m == "shuttle":
        u = ramp(t, CUT_SH, SH_DOWN, "linear")
        return FLOOR_Y - 3600 * (1 - u) ** 2.2
    if m == "launch":
        if t < LIFT: return FLOOR_Y
        u = ramp(t, LIFT, GONE, "linear")
        return FLOOR_Y - 5200 * u ** 2.0
    if m in ("wave", "ask"): return None
    return FLOOR_Y

def shuttle_board(t):
    m = mode(t)
    if m in ("shuttle", "bye"): return "BOARDING", (120, 230, 110), False
    if m in ("board", "door"): return "LAST CALL", (255, 120, 40), int(t * 3) % 2 == 0
    if m == "launch":
        if t < CNT[0]: return "LAST CALL", (255, 120, 40), False
        if t < CNT[1]: return "3", (255, 190, 40), False
        if t < CNT[2]: return "2", (255, 190, 40), False
        if t < LIFT: return "1", (255, 90, 50), False
        return "BYE", (120, 230, 110), False
    return "", (0, 0, 0), False

def door_open(t):
    m = mode(t)
    if m in ("shuttle",): return smooth(ramp(t, SH_DOWN + 0.3, SH_DOWN + 0.7))
    if m in ("bye", "board"): return 1.0
    if m == "door": return 1.0 - smooth(ramp(t, DOOR_SHUT - 0.4, DOOR_SHUT))
    return 0.0

PORTS = [(-230, 1800), (0, 1800), (230, 1800)]
def shuttle(cr, t, sid=82700, kids_inside=False):
    yb = shuttle_y(t)
    if yb is None: return
    x = SHX
    moving = (mode(t) == "shuttle" and t < SH_DOWN) or (mode(t) == "launch" and t >= LIFT - 0.3)
    if moving:   # the flame
        fl = 1.0 if mode(t) == "launch" else 0.8
        for k in range(3):
            w = (220 - 50 * k) * (0.9 + 0.1 * math.sin(t * 40 + k))
            h = (900 - 200 * k) * fl * (0.9 + 0.1 * math.sin(t * 33 + k))
            sk_poly(cr, [(x - w, yb - 170), (x, yb - 170 + h), (x + w, yb - 170)], 0.01, sid=sid + 90 + k,
                    fill=[(1.0, 0.55, 0.15), (1.0, 0.8, 0.25), (1.0, 0.97, 0.7)][k], amp=0.5)
    # legs
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 300, yb - 600), (x + d * 560, yb)], 12, sid=sid + d, amp=0.1)
        sk_rect(cr, x + d * 560 - 70, yb - 16, x + d * 560 + 70, yb + 4, 3, sid=sid + 3 + d, fill=(0.4, 0.4, 0.45))
    # fins
    for d in (-1, 1):
        sk_poly(cr, [(x + d * 400, yb - 1100), (x + d * 640, yb - 420), (x + d * 400, yb - 420)], 5, sid=sid + 6 + d, fill=(0.85, 0.25, 0.22))
    # body
    sk_rect(cr, x - 420, yb - 2500, x + 420, yb - 170, 6, sid=sid + 10, fill=(0.95, 0.95, 0.97))
    sk_poly(cr, [(x - 420, yb - 2500), (x - 300, yb - 2850), (x, yb - 3100), (x + 300, yb - 2850), (x + 420, yb - 2500)], 6,
            sid=sid + 11, fill=(0.85, 0.25, 0.22))
    sk_rect(cr, x - 420, yb - 2380, x + 420, yb - 2300, 3, sid=sid + 12, fill=(0.85, 0.25, 0.22))
    draw_text(cr, "LUNAR SHUTTLE", x, yb - 2420, 70, color=(40, 40, 60))
    draw_text(cr, "EARTH", x, yb - 2120, 120, color=(40, 90, 170))
    # portholes (the siblings' faces once they're aboard)
    for j, (dx, h) in enumerate(PORTS):
        px_, py_ = x + dx, yb - h
        sk_circ(cr, px_, py_, 92, 5, sid=sid + 20 + j, fill=(0.65, 0.82, 0.96))
        if kids_inside:
            cr.save(); cr.arc(px_, py_, 88, 0, 2 * math.pi); cr.clip()
            s = 0.78
            alien(cr, px_, py_ + 345 * s + 10, s, look=(-0.5, 0.2), sid=80060 + j * 60, bow=False, smile=0.6,
                  reach=(px_ + 120, py_ - 40 + 30 * math.sin(t * 10 + j)))
            cr.restore()
            sk_circ(cr, px_, py_, 92, 5, sid=sid + 20 + j, fill=None)
    # the board over the door
    txt, col, blink_off = shuttle_board(t)
    sk_rect(cr, x - 260, yb - 1640, x + 260, yb - 1500, 4, sid=sid + 30, fill=(0.08, 0.08, 0.10))
    if txt and not blink_off:
        draw_text(cr, txt, x, yb - 1570, 84 if len(txt) <= 4 else 66, color=col)
    # the door
    k = door_open(t)
    sk_rect(cr, x - 230, yb - 1480, x + 230, yb - 170, 5, sid=sid + 31, fill=(0.80, 0.80, 0.84))
    if k > 0.01:
        cr.rectangle(x - 225, yb - 1475, 450 * k, 1300); cr.set_source_rgb(0.98, 0.90, 0.60); cr.fill()
    # ramp
    if k > 0.01 and mode(t) in ("bye", "board", "door", "shuttle"):
        sk_poly(cr, [(x + 230, yb - 170), (x + 230 + 700 * k, FLOOR_Y), (x + 230 + 700 * k, FLOOR_Y + 20), (x + 230, yb - 150)], 4,
                sid=sid + 32, fill=(0.6, 0.6, 0.65))

def pad(cr, t):
    sk_ell(cr, SHX, FLOOR_Y + 20, 900, 90, 4, sid=82800, fill=(0.62, 0.62, 0.66))
    draw_text(cr, "H", SHX, FLOOR_Y + 20, 80, color=(250, 250, 250))

# ================================================================ backgrounds
def park_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    ex, ey, eR = E48.view_earth(cr)
    E48.moon_sky(cr, t, vx0, vy0, vx1, vy1, ex, ey, eR)
    E48.moon_ground(cr, t, vx0 - 400, vx1 + 400, vy1, yb=FLOOR_Y - 330, hy=FLOOR_Y - 1050)
    if vx1 > SIGN_X - 500 and vx0 < SIGN_X + 500: park_sign(cr, t)
    if vx1 > SSX - 700 and vx0 < SSX + 700: seesaw(cr, t)
    if vx1 > SBX - 600 and vx0 < SBX + 600: sandbox(cr, t, "back")
    if vx1 > SWX - 1400 and vx0 < SWX + 1400: swings(cr, t, skip_kids=False)
    if vx1 > GCX - 300 and vx0 < GCX + 300: chart(cr, t)
    if vx1 > SHX - 1200 and vx0 < SHX + 1700:
        pad(cr, t)
        shuttle(cr, t, kids_inside=mode(t) == "door")

SHOW_CAB = [True]
_cab = E50.cab_bub
E50.cab_bub = lambda tt: _cab(tt) if SHOW_CAB[0] else None

def station(cr, t):
    SHOW_CAB[0] = t < T_BUBHOP
    E50.station_world(cr, TF50)
    k = smooth(ramp(t, T_DOOR, T_DOOR + 0.35))
    if k > 0.01:   # the passenger door slides open
        w = 180 * k
        cr.rectangle(DOOR_X - w / 2, TR_TOP + 125, w, E50.PLAT_Y - TR_TOP - 125); cr.set_source_rgb(0.95, 0.88, 0.55); cr.fill()

def world(cr, t):
    m = mode(t)
    if m in ("station", "run"): station(cr, t)
    else: park_world(cr, t)

# ================================================================ kid positions per shot
def hop_arc(t, t0, dur, a, b, h):
    u = ramp(t, t0, t0 + dur, "linear")
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u) - h * math.sin(math.pi * u)), u

def draw_kids(cr, t, p, ly):
    m = mode(t)
    hx, hy = p["head"]
    hipx = p["hip"][0]
    if m == "station":
        if ly != "back": return
        for i, t0 in enumerate(SIB_HOP):
            if t < t0: continue
            land = (HZ + 260 + 190 * i, FLOOR_Y)
            (x, y), u = hop_arc(t, t0, 0.55, (DOOR_X, FLOOR_Y - 250), land, 260)
            kid(cr, t, i + 1, x, y, 0, True, look=(-0.8, -0.3) if u >= 1 else (1, 0), ang=0.0 if u >= 1 else 2.5 * u)
        return
    if m == "run" or (m == "park" and t < PARK_IN + 0.4):
        if ly != "back": return
        for i in range(3):
            ph = (t * 2.6 + i * 0.33) % 1.0
            x = hipx - 300 - 210 * i
            if m == "park" and t >= PARK_IN: x = hipx - 300 - 210 * i + 900 * ramp(t, PARK_IN, PARK_IN + 0.4) * (0 if i else 0)
            kid(cr, t, i + 1, x, FLOOR_Y - 160 * math.sin(math.pi * ph), 0, True, look=(1, -0.2), curl_k=0.8 * math.sin(t * 9 + i))
        return
    if m == "park":
        if ly != "back": return
        for i in range(3):
            kid(cr, t, i + 1, PX + 300 + 190 * i, FLOOR_Y, 0, True, look=(-0.8, -0.2))
        return
    if m == "seesaw":
        if ly != "back": return
        a = ss_angle(t)
        for i, t0 in enumerate(SS_LAND):
            d = SS_L - 60 - 120 * (i + 1)
            bx, by = ss_point(a, d)
            start = (SSX + 300 + 190 * i, FLOOR_Y)
            if t < t0:
                kid(cr, t, i + 1, start[0], start[1], 0, True, look=(-0.6, -0.4))
                continue
            (x, y), u = hop_arc(t, t0, 0.4, start if t < t0 + 0.4 else (bx, by - 10), (bx, by - 10), 200)
            bounce = 0.0
            if t >= T_FLIP: bounce = 60 * math.sin(math.pi * ramp(t, T_FLIP, T_FLIP + 0.6))
            kid(cr, t, i + 1, x, y - bounce, 0, True, look=(-1, -0.6) if t >= T_FLIP else (-0.8, 0.0))
        return
    if m == "sand":
        spots = [(SBX - 620, FLOOR_Y), (SBX + 620, FLOOR_Y), (SBX - 760, FLOOR_Y - 10), (SBX + 760, FLOOR_Y - 10)]
        if ly != "back": return
        for i in range(4):
            x, y = spots[i]
            hp = 0.0
            if CASTLE0 <= t < CASTLE1: hp = 60 * abs(math.sin((t - CASTLE0) * 7 + i))
            if i == 0 and T_FLAG - 0.5 <= t < T_FLAG + 0.3:
                (x, y), u = hop_arc(t, T_FLAG - 0.5, 0.4, (SBX - 620, FLOOR_Y), (SBX - 140, FLOOR_Y - 420), 200)
                if t >= T_FLAG - 0.1:
                    (x, y), u = hop_arc(t, T_FLAG - 0.1, 0.4, (SBX - 140, FLOOR_Y - 420), (SBX - 620, FLOOR_Y), 200)
            lk = (math.copysign(1, SBX - x) * 0.8, -0.5)
            kid(cr, t, i, x, y - hp, 0, True, look=lk)
        return
    if m == "chart":
        s, isb = stage_s(t)
        gap = 240 if isb else max(240, 215 * s)
        for i in range(4):
            x = GCX + 120 + gap * (i + 0.5) if i else GCX + 105 + (60 if isb else 95 * s)
            if i: x = GCX + 105 + (60 if isb else 95 * s) * 2 + gap * (i - 0.4)
            yf = FLOOR_Y
            look = (-0.7, -0.4)
            phone = (not isb) and s > 1.0 and s < 2.0
            if (not isb) and s < 1.0:   # they can't stand still
                yf -= 70 * abs(math.sin(t * 5 + i * 1.1))
            if phone: look = (0.0, 1.0)
            smile = 0.0
            if (not isb) and s >= 2.0: look = (-1.0, 0.6)
            if ly == "back":
                kid(cr, t, i, x, yf, s, isb, look=look, phone=phone, smile=smile)
        # the pops
        if ly == "front":
            for g in GROW:
                if g <= t < g + 0.4:
                    for i in range(4):
                        O.draw_smoke_puff(cr, GCX + 250 + 300 * i, FLOOR_Y - 150, 90 + 200 * ramp(t, g, g + 0.4),
                                          alpha=0.5 * (1 - ramp(t, g, g + 0.4)), dark=-0.3)
        return
    if m == "swing2":
        if ly != "back": return
        th = swing_theta(0, t)
        # Bub pushes with one finger, the others laugh
        bx = SW_XS[0] - 640
        reach = (SW_XS[0] - 200, FLOOR_Y - 330) if PUSH2 - 0.4 <= t < PUSH2 + 0.25 else None
        kid(cr, t, 0, bx, FLOOR_Y, ADULT, False, look=(0.8, -0.3 if t > PUSH2 else 0.3), reach=reach, smile=1.0 if t > PUSH2 + 0.8 else 0.0)
        for i in range(1, 4):
            kid(cr, t, i, SW_XS[3] + 250 + 420 * (i - 1), FLOOR_Y, ADULT, False, look=(-0.7, -0.5),
                smile=1.0 if t > PUSH2 + 0.8 else 0.3)
        return
    if m in ("shuttle", "bye", "board"):
        if ly != "back": return
        hug = 0.0
        if m == "bye": hug = smooth(ramp(t, HUG0, HUG0 + 0.3)) * (1 - smooth(ramp(t, LIFT1, LIFT1 + 0.3)))
        base = [HXB + 520, HXB - 520, HXB + 980, HXB - 980]
        hugx = [HXB + 300, HXB - 300, HXB + 560, HXB - 560]
        for i in range(4):
            x = lerp(base[i], hugx[i], hug)
            if m == "board":
                u = ramp(t, CUT_BOARD + 0.15 * i, CUT_BOARD + 1.4 + 0.15 * i)
                x = lerp(base[i], SHX + 1000 + 260 * i, u)
            if m == "shuttle":
                x = base[i]
            reach = larm = None
            lk = (-0.8 if x > HXB else 0.8, 0.5)
            torso = (p["neck"][0], p["neck"][1] + 140)
            if hug > 0.3:
                if x > HXB: larm = (torso[0] + 60, torso[1])
                else: reach = (torso[0] - 60, torso[1])
            capk = None
            if i == 0 and m == "bye" and CAP0 <= t < CAP1 + 0.2:
                hx_, hy_ = alien_head(x, FLOOR_Y, ADULT)
                u = smooth(ramp(t, CAP0, CAP1))
                cx = lerp(hx_, p["head"][0], u); cy = lerp(hy_ - 78 * ADULT, p["head"][1] - 112, u) - 250 * math.sin(math.pi * u)
                larm = (cx - 40, cy + 30)
                capk = (cx, cy, lerp(1.15 * ADULT, 1.2, u))
            capped = (i == 0) and (m == "shuttle" or (m == "bye" and t < CAP0))
            bag = (m in ("shuttle", "board")) or (m == "bye" and (t < HUG0 or t >= CAP1 + 0.3))
            kid(cr, t, i, x, FLOOR_Y, ADULT, False, look=lk, reach=reach, larm=larm, bag=bag and reach is None, cap_on=capped,
                smile=0.7 if (m == "bye" and hug > 0.5) else 0.2)
            if capk is not None: cap(cr, capk[0], capk[1], s=capk[2], ang=-0.1)
            if m == "bye" and HUG0 <= t < CAP1 + 0.3 and i < 4:   # suitcases set down
                suitcase(cr, base[i] + 200, FLOOR_Y, 0.8 * ADULT * 0.55, sid=81100 + i * 10, sticker=(i == 0), on_ground=True)
        return
    if m == "door":
        if ly != "back": return
        x = SHX - 20
        yb = shuttle_y(t)
        if t < DOOR_SHUT - 0.2:
            kid(cr, t, 0, x, yb - 175, 2.1, False, look=(-0.6, 0.3), reach=(x + 330, yb - 1050 + 60 * math.sin(t * 10)), smile=0.8,
                cap_on=False, bag=False)
        return

# ================================================================ his props
def his_cap(cr, t, p):
    m = mode(t)
    on = (m == "bye" and t >= CAP1) or m in ("board", "door", "launch", "wave", "ask")
    if not on: return
    if m == "wave" and T_THUD - 0.02 <= t < T_POPOUT: return
    hx, hy = p["head"]
    cap(cr, hx, hy - 112, s=1.2, ang=p.get("tilt", 0.0) - 0.08)

def bag_y(t):
    """the laundry bag's bottom y."""
    if t < T_CHUTE: return None
    u = ramp(t, T_CHUTE, T_THUD, "linear")
    return lerp(FLOOR_Y - 3600, FLOOR_Y, u ** 1.2)

def laundry(cr, t, x, yb, chute=True, sid=82900):
    if chute:   # the tiny parachute
        cy = yb - 1100
        sk_poly(cr, [(x - 70, cy), (x - 50, cy - 50), (x, cy - 64), (x + 50, cy - 50), (x + 70, cy)], 3, sid=sid, fill=(0.95, 0.3, 0.3))
        for d in (-1, 1):
            sketch_line(cr, [(x + d * 70, cy), (x + d * 20, yb - 830)], 2, sid=sid + 1 + (d > 0), amp=0.1)
    sk_poly(cr, [(x - 360, yb), (x - 380, yb - 400), (x - 260, yb - 720), (x - 60, yb - 800), (x + 60, yb - 800), (x + 260, yb - 720),
                 (x + 380, yb - 400), (x + 360, yb)], 6, sid=sid + 5, fill=(0.88, 0.84, 0.74))
    sketch_line(cr, [(x - 80, yb - 790), (x + 80, yb - 790)], 8, sid=sid + 6, amp=0.1, color=(0.5, 0.4, 0.3))
    draw_text(cr, "LAUNDRY", x, yb - 430, 92, color=(60, 60, 80))
    # the tag
    sketch_line(cr, [(x + 60, yb - 780), (x + 230, yb - 650)], 3, sid=sid + 7, amp=0.1)
    cr.save(); cr.translate(x + 260, yb - 600); cr.rotate(0.15)
    sk_rect(cr, -120, -55, 120, 55, 3, sid=sid + 8, fill=(1, 1, 1))
    draw_text(cr, "LOVE, BUB", 0, 0, 40, color=(40, 40, 60))
    cr.restore()
    # a sock hanging out
    sk_poly(cr, [(x - 200, yb - 700), (x - 260, yb - 560), (x - 220, yb - 540), (x - 160, yb - 690)], 3, sid=sid + 9, fill=(0.95, 0.5, 0.6))

def props_main(cr, t, p, ly):
    m = mode(t)
    draw_kids(cr, t, p, ly)
    hx, hy = p["head"]
    # Bub on his head: station (after the hop) -> run -> park -> seesaw (until he hops off)
    if ly == "front":
        if m == "station" and T_BUBHOP <= t:
            win = E50.cab_window(STOPX)
            a = (STOPX - 390, win[0][1] + 118)
            u = ramp(t, T_BUBHOP, T_BUBON, "linear")
            if u < 1:
                x = lerp(a[0], hx, u); y = lerp(a[1], hy - 230, u) - 300 * math.sin(math.pi * u)
            else:
                x, y = hx, hy - 230
            kid(cr, t, 0, x, y + 112, 0, True, look=(-0.5, 0.3), curl_k=0.6 * math.sin(t * 10))
        if m in ("run", "park") or (m == "seesaw" and t < T_BUBSS):
            kid(cr, t, 0, hx, hy - 230 + 112, 0, True, look=(0.6, 0.0) if m == "run" else (0.7, 0.2), curl_k=0.6 * math.sin(t * 10))
        if m == "seesaw" and T_BUBSS <= t:
            a = ss_angle(t)
            bx, by = ss_point(a, SS_L - 60)
            (x, y), u = hop_arc(t, T_BUBSS, T_FLIP - T_BUBSS, (hx, hy - 230 + 112) if t < T_BUBSS + 0.02 else START_BUB[0],
                                (bx, by - 10), 380)
            if t < T_BUBSS + 0.02: START_BUB[0] = (hx, hy - 230 + 112)
            bounce = 60 * math.sin(math.pi * ramp(t, T_FLIP, T_FLIP + 0.6)) if t >= T_FLIP else 0.0
            kid(cr, t, 0, x, y - bounce, 0, True, look=(1, 0.3) if t < T_FLIP else (-1, -0.7))
    # seesaw: flight speed lines / landing poof
    if m == "seesaw" and ly == "front" and T_FLIP <= t < T_FLIP + 0.35:
        L.burst_lines(cr, SSX - SS_L, FLOOR_Y - 60, (t - T_FLIP) / 0.35, r0=80, r1=200, n=8, sid=83000)
    if m == "sand":
        if ly == "back": pass
        if ly == "front":
            cr.rectangle(SBX - 260, FLOOR_Y + 8, 520, 900); cr.set_source_rgb(0.74, 0.74, 0.76); cr.fill()
            sandbox(cr, t, "front")
            castle(cr, t)
            if t < CUT_SB + 0.6:
                q = ramp(t, CUT_SB, CUT_SB + 0.6)
                for j in range(6):
                    O.draw_smoke_puff(cr, SBX - 400 + 160 * j, FLOOR_Y - 250 - 200 * q, 90 + 120 * q, alpha=0.8 * (1 - q), dark=-0.3)
            if t >= T_FLAG:   # the flag on his head
                k = back_out(ramp(t, T_FLAG, T_FLAG + 0.2))
                fx, fy = hx - 40, hy - 100
                sketch_line(cr, [(fx, fy), (fx, fy - 230 * k)], 5, sid=83010, amp=0.1)
                sk_rect(cr, fx, fy - 230 * k, fx + 120 * k, fy - 230 * k + 75 * k, 3, sid=83011, fill=(1, 1, 1))
                if k > 0.8:
                    sketch_line(cr, [(fx + 45, fy - 200), (fx + 52, fy - 222), (fx + 70, fy - 224), (fx + 72, fy - 212)], 3, sid=83012, amp=0.1)
    if m == "chart":
        if ly == "back" and t >= CUT_LAD - FR:
            ladder(cr, p["hip"][0], FLOOR_Y, h=450 / 414)
        if ly == "front" and not (PULL_L <= t < CUT_LAD):
            mx, my = p["rhand"]
            cr.save(); cr.translate(mx, my); cr.rotate(-0.6)
            sk_rect(cr, -12, -60, 12, 30, 3, sid=83020, fill=(0.15, 0.15, 0.2)); sk_rect(cr, -8, 30, 8, 48, 2, sid=83021, fill=(0.1, 0.1, 0.1))
            cr.restore()
    if m == "swing2" and ly == "back":
        pass
    if ly == "front":
        his_cap(cr, t, p)
    if m == "bye" and ly == "front" and LIFT0 <= t < LIFT1 and t >= 40.3:
        pass
    if m == "wave":
        if ly == "front":
            yb = bag_y(t)
            if yb is not None:
                u = ramp(t, T_CHUTE, T_THUD, "linear")
                laundry(cr, t, lerp(HXB - 900, HXB, smooth(u) ** 3), yb, chute=t < T_THUD + 0.4)
                if T_THUD <= t < T_THUD + 0.5:
                    q = ramp(t, T_THUD, T_THUD + 0.5)
                    for j in range(5):
                        O.draw_smoke_puff(cr, HXB - 400 + 200 * j, FLOOR_Y - 40 - 80 * q, 70 + 90 * q, alpha=0.7 * (1 - q), dark=-0.3)
            if t < T_THUD and t >= T_CHUTE + 0.6:   # its shadow
                pass
    if m == "ask" and ly == "back":
        laundry(cr, t, HXB + 560, FLOOR_Y, chute=False)

START_BUB = [(0.0, 0.0)]

def dot_overlay(cr, t):
    """the shuttle, a dot, reaching the Earth (screen space)."""
    if mode(t) != "wave" or not (DOT0 <= t < DOT1 + 0.8): return
    ex, ey = 300, 520
    u = smooth(ramp(t, DOT0, DOT1))
    sx, sy = lerp(640, ex + 40, u), lerp(900, ey + 30, u) - 160 * math.sin(math.pi * u)
    if t < DOT1:
        for k in range(10):
            uu = max(0.0, u - 0.03 * k)
            x, y = lerp(640, ex + 40, uu), lerp(900, ey + 30, uu) - 160 * math.sin(math.pi * uu)
            cr.arc(x, y, 9 - 0.7 * k, 0, 2 * math.pi); cr.set_source_rgba(1, 0.9, 0.6, 0.8 * (1 - k / 10)); cr.fill()
        cr.arc(sx, sy, 9, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill()
    else:
        q = ramp(t, DOT1, DOT1 + 0.8)
        for a in range(4):
            ang = a * math.pi / 2 + 0.3
            r = 14 + 26 * math.sin(math.pi * q)
            cr.move_to(ex + 40, ey + 30); cr.line_to(ex + 40 + r * math.cos(ang), ey + 30 + r * math.sin(ang))
        cr.set_line_width(4); cr.set_source_rgba(1, 1, 0.8, 1 - q); cr.stroke()

def flicker_overlay(cr, t):
    """days going by: the light flickers at each growth spurt."""
    for g in GROW:
        if g - 0.45 <= t < g:
            q = ramp(t, g - 0.45, g)
            dark = 0.35 * abs(math.sin(q * math.pi * 4))
            cr.set_source_rgba(0.0, 0.0, 0.05, dark); cr.paint()

# ================================================================ his body hooks
def xform(p, pivot, ang, dx=0.0, dy=0.0):
    cx, cy = pivot
    c, s_ = math.cos(ang), math.sin(ang)
    for k in L.JOINTS:
        ox, oy = p[k][0] - cx, p[k][1] - cy
        p[k] = (cx + ox * c - oy * s_ + dx, cy + ox * s_ + oy * c + dy)
    p["lag"] = 0.0
    p["nowalk"] = 1.0

def shift(p, dx, dy):
    for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
    p["nowalk"] = 1.0

def hook_post(t, p):
    m = mode(t)
    if m == "seesaw" and t >= T_FLIP:
        u = ramp(t, T_FLIP, T_LAND, "linear")
        hx0, hy0 = SSX - 430, FLOOR_Y - 30
        tx = lerp(hx0, SBX, u); ty = lerp(hy0, FLOOR_Y - 300, u) - 1150 * 4 * u * (1 - u)
        hip = p["hip"]
        xform(p, hip, 2 * math.pi * u, tx - hip[0], ty - hip[1])
    if m == "sand":
        shift(p, 0, 400)
    if m == "chart" and t >= CUT_LAD - FR:
        shift(p, 0, -450)
    if m == "chart" and any(tm + 0.25 <= t < tm + 0.65 for tm, _ in MARKS):   # scribble
        x, y = p["rhand"]; p["rhand"] = (x + 10 * math.sin(t * 40), y + 6 * math.sin(t * 31))
    if m == "swing2":
        th = swing_theta(0, t)
        piv = (SW_XS[0], BEAM_Y)
        hip = p["hip"]
        # sit on the seat, then the whole swing rotates around the beam
        shift(p, SW_XS[0] - hip[0], BEAM_Y + RL - 12 - hip[1])
        for side, d in (("lhand", -1), ("rhand", 1)):
            p[side] = (SW_XS[0] + d * 70, BEAM_Y + RL * 0.55)
            p[side[0] + "elb"] = (SW_XS[0] + d * 95, BEAM_Y + RL * 0.68)
        xform(p, piv, -th)
    if m == "bye":
        lift = smooth(ramp(t, LIFT0, LIFT0 + 0.4)) * (1 - smooth(ramp(t, LIFT1 - 0.3, LIFT1)))
        if lift > 0:
            shift(p, 0, -260 * lift + 12 * math.sin(t * 6) * lift)
            for side in ("lfoot", "rfoot"):
                x, y = p[side]; p[side] = (x, y + 40 * lift)
    if m == "wave" and T_THUD <= t < T_POPOUT:
        p["show"] = 0.0
    if m == "wave" and T_POPOUT <= t:
        pass
    return p

def hook_pre(t, p):
    m = mode(t)
    if m == "launch" and t >= LIFT:
        p["curl"] = p.get("curl", 0.0) - 1.2 * (1 - ramp(t, GONE - 0.3, GONE)) + 0.15 * math.sin(t * 50)
    if m == "shuttle" and SH_DOWN - 0.3 <= t < SH_DOWN + 0.8:
        p["curl"] = p.get("curl", 0.0) + 1.0 * (1 - ramp(t, SH_DOWN + 0.4, SH_DOWN + 0.8))
    if m == "wave" and T_POPOUT <= t < T_POPOUT + 0.7:
        p["curl"] = p.get("curl", 0.0) + 1.4 * math.sin((t - T_POPOUT) * 22) * (1 - ramp(t, T_POPOUT, T_POPOUT + 0.7))
    if m == "sand" and T_FLAG <= t < T_FLAG + 0.5:
        p["curl"] = p.get("curl", 0.0) + 1.0 * math.sin((t - T_FLAG) * 25) * (1 - ramp(t, T_FLAG, T_FLAG + 0.5))
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=HZ - 540)
S.auto_blinks = True
S.floor = False
S.card("cr1ms0n_h0rnet", "Have fun playing with the children and watch them grow up until they’re big enough that you have to say goodbye",
       "0", t0=0.3)
CAM_A = cam(HZ + 220, 0.56, fs=1520)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)
S.background(world)
S.prop(props_main)
S.overlays.insert(0, flicker_overlay)
S.overlays.insert(0, dot_overlay)

# ---------------------------------------------------------------- A: LUNAR CENTRAL
S.read_card(T_READ, react="deadpan", lines=3)
S.sfx(T_DOOR, "poof", 0.05)
for t0 in SIB_HOP: S.sfx(t0, "boing", 0.04); S.sfx(t0 + 0.55, "pat", 0.03)
S.set(T_LOOKK, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.6), lid=0.35)
S.camera(T_LOOKK, *cam(HZ + 300, 0.60, fs=1540), 0.8)
S.sfx(T_BUBHOP, "boing", 0.05); S.sfx(T_BUBON, "pat", 0.05)
S.set(T_BUBON, "stand", "deadpan", dur=0.12, ease="snap", turn=0.2, look=(0.2, -1.0), lid=0.3, stretch=-0.2)
S.set(T_US0, "stand", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0))

# ---------------------------------------------------------------- B: out to the right
S.cut(CUT_RUN - FR, cam=cam(HZ + 500, 0.52, fs=1500))
S.set(CUT_RUN - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(CUT_RUN, HZ + 1700 - 540, RUN_D)
S.camera(CUT_RUN, *cam(HZ + 1500, 0.52, fs=1500), RUN_D, "linear")
S.sfx(CUT_RUN, "whoosh", 0.03, dur=0.4)

# ---------------------------------------------------------------- C: MOON PARK
S.cut(CUT_PARK - FR, cam=cam(PX - 250, 0.50, fs=1520), x=PX - 1200 - 540)
S.set(CUT_PARK - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35, run=1.0)
S.run_to(CUT_PARK, PX - 540, PARK_IN - CUT_PARK)
S.sfx(PARK_IN, "skid", 0.05, dur=0.35)
S.set(PARK_IN + 0.25, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -0.6), lid=0.3)

# the seesaw
S.cut(CUT_SS - FR, cam=cam(SSX + 50, 0.62, fs=1560), x=SSX - 430 - 540)
S.set(CUT_SS - FR, "sit_floor", "deadpan", dur=0.0, turn=0.4, look=(1.0, 0.2), lid=0.35, nowalk=1.0)
for t0 in SS_LAND: S.sfx(t0, "boing", 0.04); S.sfx(t0 + 0.4, "tok", 0.04)
S.set(9.3, "sit_floor", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4, nowalk=1.0)
S.set(T_BUBSS, "sit_floor", "deadpan", dur=0.25, turn=0.0, look=(0.3, -1.0), lid=0.3, nowalk=1.0)
S.sfx(T_BUBSS, "boing", 0.05)
S.set(T_FLIP - FR, "cannonball", "deadpan", dur=0.08, ease="snap", look=(0.0, 0.0), lid=0.7, nowalk=1.0)
S.sfx(T_FLIP, "thud", 0.10); S.sfx(T_FLIP + 0.05, "whoosh", 0.08, dur=0.9)
S.camera(T_FLIP, *cam((SSX + SBX) / 2, 0.42, fs=1560), 0.6)
S.set(T_FLIP + 0.6, "cannonball", "dead_stare", dur=0.4, look=(0.0, 0.0), nowalk=1.0)

# the sandbox
S.cut(CUT_SB - FR, cam=cam(SBX, 0.56, fs=1560), x=SBX - 540)
S.set(CUT_SB - FR, "stand", "dead_stare", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(CUT_SB, "poof", 0.12); S.sfx(CUT_SB, "thud", 0.10)
S.shake(CUT_SB, 0.4, 10)
S.set(CASTLE0, "stand", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, 0.5), lid=0.4)
tt = CASTLE0 + 0.1
while tt < CASTLE1:
    S.sfx(tt, "tok", 0.03); tt += 0.26
S.set(13.6, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.5), lid=0.45)
S.set(T_FLAG - 0.3, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, -1.0), lid=0.3)
S.sfx(T_FLAG, "tok", 0.06); S.sfx(T_FLAG + 0.05, "spring", 0.03)
S.set(T_US1, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_SMILE1, "stand", "happy", dur=0.6, look=(0.0, 0.0), smile=0.45)
S.camera(T_US1, *cam(SBX, 0.66, fs=1520), 1.2)

# the swings
HXS = SW_XS[0] - 380
S.cut(CUT_SW - FR, cam=cam(SWX - 200, 0.44, fs=1560), x=HXS - 540)
S.set(CUT_SW - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.2), lid=0.35)
for pt in PUSH:
    S.set(pt - 0.15, "push", "deadpan", dur=0.15, ease="snap", turn=0.5, look=(1.0, 0.0), lid=0.35)
    S.set(pt + 0.25, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.3), lid=0.35)
    S.sfx(pt, "pat", 0.04); S.sfx(pt + 0.1, "squeak", 0.015)
S.sfx(LOOP0 + 0.2, "whoosh", 0.05, dur=0.6)
S.set(LOOP0 + 0.4, "stand", "surprised", dur=0.25, turn=0.3, look=(0.5, -1.0), eyescale=1.1)
S.set(T_HAPPY, "stand", "happy", dur=0.4, turn=0.2, look=(0.4, -0.8))
S.set(T_LAUGH, "stand", "laughing", dur=0.3, turn=0.0)
S.set(20.4, "stand", "happy", dur=0.4, turn=0.2, look=(0.5, -0.6))
for k in range(5): S.sfx(LOOP0 + 0.6 + 0.5 * k, "whoosh", 0.025, dur=0.4)

# the growth chart
HXC = GCX - 330
S.cut(CUT_GC - FR, cam=cam(GCX + 250, 0.62, fs=1560), x=HXC - 540)
S.set(CUT_GC - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.5), lid=0.35)
def mark(tm, y_world, crouch=False, dy=0.0):
    yl = y_world - dy
    body = "crouch" if crouch else "stand"
    S.set(tm, body, "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.0 if not crouch else 0.3), lid=0.4,
          rhand=(800, yl), relb=(690, (yl + (1080 if crouch else 975)) / 2), rhand_t="grip")
    S.sfx(tm + 0.25, "scribble", 0.03, dur=0.4)
    S.set(tm + 0.75, "stand", "deadpan", dur=0.3, turn=0.3, look=(0.6, 0.2), lid=0.4)
mark(MARKS[0][0], MARK_Y[0] + 20, crouch=True)
for g in GROW: S.sfx(g - 0.45, "whoosh", 0.03, dur=0.45); S.sfx(g + 0.05, "pop", 0.06); S.sfx(g + 0.1, "boing", 0.04)
S.camera(GROW[0], *cam(GCX + 350, 0.56, fs=1560), 0.4)
S.set(GROW[0] + 0.4, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.2), lid=0.3)
for k in range(4): S.sfx(23.0 + 0.4 * k, "boing", 0.015)
mark(MARKS[1][0], MARK_Y[1])
S.camera(GROW[1], *cam(GCX + 450, 0.50, fs=1560), 0.4)
mark(MARKS[2][0], MARK_Y[2])
S.set(26.95, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.camera(GROW[2], *cam(GCX + 750, 0.36, fs=1580), 0.5)
S.set(T_LOOKUP, "stand", "deadpan", dur=0.5, turn=0.5, look=(0.8, -1.0), lid=0.2, tilt=-0.1)
S.set(PULL_L - 0.15, "stand", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.4)
S.camera(PULL_L - 0.2, *cam(GCX + 150, 0.50, fs=1560), 0.4)
deadpan_pull(S, PULL_L, "ladder", lambda cr, x, y, s, t, p: ladder(cr, x, y + 200, 0.55 * s), (0, 0), held=True, narrow_w=40)
S.hide("ladder", CUT_LAD - FR)
S.cut(CUT_LAD - FR, cam=cam(GCX + 300, 0.42, fs=1560))
S.set(CUT_LAD - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, -0.3), lid=0.35)
S.sfx(CUT_LAD, "clack", 0.04)
mark(MARKS[3][0], MARK_Y[3], dy=-450)
S.set(T_US2, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# grown-up Bub pushes him on the swing
S.cut(CUT_SW2 - FR, cam=cam(SWX - 300, 0.40, fs=1580), x=SW_XS[0] - 540)
S.set(CUT_SW2 - FR, "sit_floor", "deadpan", dur=0.0, turn=-0.4, look=(-1.0, -0.4), lid=0.35, nowalk=1.0)
S.set(PUSH2 + 0.05, "sit_floor", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.6, nowalk=1.0)
S.sfx(PUSH2, "tap", 0.05); S.sfx(PUSH2 + 0.3, "whoosh", 0.06, dur=0.6)
S.set(PUSH2 + 0.6, "sit_floor", "dead_stare", dur=0.3, look=(0.0, 0.0), nowalk=1.0)
for k in range(4): S.sfx(PUSH2 + 1.0 + 0.6 * k, "whoosh", 0.03, dur=0.4)

# ---------------------------------------------------------------- the shuttle
S.cut(CUT_SH - FR, cam=cam(SHX + 1250, 0.29, fs=1640), x=HXB - 540)
S.set(CUT_SH - FR, "stand", "deadpan", dur=0.0, turn=-0.5, look=(-1.0, -1.0), lid=0.3)
S.sfx(CUT_SH, "rumble", 0.10, dur=SH_DOWN - CUT_SH + 0.2); S.shake(CUT_SH, SH_DOWN - CUT_SH, 5)
S.sfx(SH_DOWN, "thud", 0.18); S.shake(SH_DOWN, 0.4, 14); S.sfx(SH_DOWN, "wind", 0.06, dur=0.8)
S.set(SH_DOWN + 0.05, "stand", "deadpan", dur=0.1, ease="snap", turn=-0.4, look=(-1.0, -0.5), lid=0.7, tilt=-0.06)
S.sfx(SH_DOWN + 0.3, "poof", 0.05)
S.set(SH_DOWN + 0.4, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -0.4), lid=0.35)

S.cut(CUT_BAGS - FR, cam=cam(HXB + 100, 0.40, fs=1600))
S.set(CUT_BAGS - FR, "stand", "deadpan", dur=0.0, turn=0.4, look=(1.0, -1.0), lid=0.3)
S.set(38.9, "stand", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, -1.0), lid=0.3)
S.sfx(HUG0, "pat", 0.05); S.sfx(HUG0 + 0.1, "pat", 0.04)
S.set(HUG0 + 0.1, "hug_self", "deadpan", dur=0.3, turn=0.0, look=(0.0, -0.3), lid=0.45)
S.camera(HUG0, *cam(HXB, 0.48, fs=1600), 0.8)
S.set(40.0, "hug_self", "holding_it", dur=0.8, look=(0.0, 0.0), tear1=0.6)
S.sfx(LIFT1, "pat", 0.04)
S.set(LIFT1 + 0.1, "stand", "holding_it", dur=0.3, look=(0.7, -1.0), tear1=0.7, turn=0.4)
S.sfx(CAP1, "pat", 0.05)
S.set(CAP1 + 0.05, "stand", "deadpan", dur=0.12, ease="snap", look=(0.0, -1.0), lid=0.3, tear1=0.7, stretch=-0.15)
S.set(T_SMILE2, "stand", "happy", dur=0.6, look=(0.0, 0.0), smile=0.4, tear1=0.7)

# boarding (LAST CALL)
S.cut(CUT_BOARD - FR, cam=cam(SHX + 1250, 0.29, fs=1640))
S.set(CUT_BOARD - FR, "stand", "deadpan", dur=0.0, turn=-0.6, look=(-1.0, -0.3), lid=0.35)
tt = CUT_BOARD + 0.1
while tt < CUT_DOOR:
    S.sfx(tt, "blink", 0.02); tt += 0.34
S.cut(CUT_DOOR - FR, cam=(SHX + 700, FLOOR_Y - 900, 0.36))
S.sfx(DOOR_SHUT - 0.4, "whine", 0.02, dur=0.4); S.sfx(DOOR_SHUT, "clack", 0.06)

# launch
S.cut(CUT_LAUNCH - FR, cam=cam(SHX + 1250, 0.29, fs=1640))
S.set(CUT_LAUNCH - FR, "stand", "deadpan", dur=0.0, turn=-0.6, look=(-1.0, -0.5), lid=0.35)
for c in CNT: S.sfx(c, "ding", 0.03)
S.sfx(LIFT, "kaboom", 0.25); S.sfx(LIFT, "rumble", 0.12, dur=GONE - LIFT); S.shake(LIFT, GONE - LIFT, 12)
S.set(LIFT + 0.05, "stand", "deadpan", dur=0.1, ease="snap", look=(-1.0, -0.8), lid=0.75, tilt=-0.08, turn=-0.5)
S.set(LIFT + 0.6, "stand", "deadpan", dur=0.4, look=(-0.6, -1.0), lid=0.3, turn=-0.3)

# waving at the Earth
S.cut(CUT_WAVE - FR, cam=cam(HXB + 120, 0.58, fs=1520))
S.set(CUT_WAVE - FR, "wave_up", "holding_it", dur=0.0, turn=-0.3, look=(-0.6, -1.0), tear1=0.8)
def wave_hook(t, p):
    if mode(t) == "wave" and CUT_WAVE <= t < T_LOWER:
        x, y = p["rhand"]; p["rhand"] = (x + 50 * math.sin((t - CUT_WAVE) * 5), y)
    return p
S.hook(wave_hook)
S.sfx(DOT1, "twinkle", 0.04)
S.set(50.3, "wave_up", "holding_it", dur=0.4, look=(-0.6, -1.0), tear1=1.0)
S.set(T_LOWER, "stand", "holding_it", dur=0.5, turn=0.0, look=(0.0, 0.3), tear1=0.4)
S.sfx(T_CHUTE, "whistle" if "whistle" in L.SYNTH else "slide_down", 0.02, dur=1.4)
S.set(T_CHUTE + 0.2, "stand", "deadpan", dur=0.4, turn=0.0, look=(0.0, -1.0), lid=0.25)
S.camera(T_CHUTE, *cam(HXB, 0.48, fs=1560), 1.2)
S.sfx(T_THUD, "thud", 0.25); S.shake(T_THUD, 0.5, 16)
S.set(T_POPOUT - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.sfx(T_POPOUT, "pop", 0.06)
S.set(T_US3, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))

# ---------------------------------------------------------------- the ask (in the park)
S.cut(CUT_ASK - FR, cam=cam(HXB + 180, 0.56, fs=1500), x=HXB - 540)
S.x = HXB - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HXB + 170, 0.61, fs=1500), 3.0)
S.blink(8.6, 22.0, 29.5, 44.0)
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
        S.render("day051.mp4")

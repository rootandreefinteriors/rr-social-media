"""Day 71: TikTok @parrothaircut: "He sneaks into Area 51". See BEATS.md.
THE STAGE (the scarf pile, the judges): he reads the card and runs out right.
THE DESERT at night: the arms-back run to the fence. AREA 51 - RESTRICTED - KEEP OUT / THEY CAN STOP ONE OF YOU.
The searchlight sweeps: he drops flat; the light stops at his toes; he pulls his feet in. A shovel from his hip: he digs
down. His curl cuts through the dirt like a fin, under the fence; the searchlight finds it; it sinks; it moves on.
He pops up at HANGAR 18. A guard: a cardboard box from his hip. "!" - the flashlight - the box only moves when the guard
looks away. "?" The guard leaves. The side door opens by itself: a little green janitor with a mop. Shh. Come in.
INSIDE: a flying saucer, ROSWELL 1947 crates, I WANT TO BELIEVE. A selfie with the janitor - FLASH - ALARM. The big
doors open: guards with flashlights. Behind him every crate opens: little green men. The janitor puts his arms back.
They all do. So does he. THEY CAN'T STOP ALL OF US: the stampede spins the guards like tops. Everyone runs out into
the night - he stops at the door (he was told to get IN). The janitor comes back, hands him the mop and the STAFF
badge, runs. He mops. A guard in the heap looks up: "!" - too late. The ask inside Hangar 18.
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
def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", rel, "episode.py"))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    L.render_frame = _RF; L.sign_front = _SF; L.draw_guy = _DG; L._soften = _SOFT
    return m
E70 = _load("ep070_episode", "ep070")
L.render_frame = _RF; L.sign_front = _SF; L.draw_guy = _DG; L._soften = _SOFT
E63 = E70.E63; E66 = E70.E66; E67 = E70.E67

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
WHITE = (0.98, 0.98, 0.97)
RED = (0.86, 0.14, 0.16)
GREEN = (0.58, 0.84, 0.44); GREEN_D = (0.40, 0.66, 0.30)
NAVY = (0.14, 0.18, 0.30)
CARD = (0.80, 0.62, 0.38); CARD_D = (0.62, 0.45, 0.25)
SKY = (0.07, 0.09, 0.20); SAND = (0.66, 0.58, 0.46); SAND_D = (0.55, 0.47, 0.36); DIRT = (0.42, 0.32, 0.22)
R = C.HEAD_R
def cam(x, z, fs=1560, up=0.0): return (x, FLOOR_Y - up - (fs - 960) / z, z)

# ================================================================ places
HX70 = E70.HXA                              # where day 70 left him (stage left)
TF70 = E70.T_END - 0.5
FX = 1500000000.0                           # THE FENCE (desert)
HS_X = FX - 1500                            # E.T. highway sign
AS_X = FX - 1080                            # the AREA 51 sign
HX1 = FX - 600                              # he stops here (outside)
TWX = FX + 1000                             # the watchtower
LAMP = (TWX - 120, FLOOR_Y - 1240)
POP_X = FX + 2250                           # he pops up here (inside)
HG0, HG1 = FX + 2560, FX + 4300             # HANGAR 18 (outside)
DOOR_X = FX + 2760                          # its side door (centre)
BOX2 = POP_X + 130; BOX3 = BOX2 + 100      # the box scoots
IG = 1500040000.0                           # INSIDE HANGAR 18 (his mark)
SAU_X, SAU_Y, SAU_R = IG + 700, FLOOR_Y - 700, 900
BD0, BD1 = IG + 1900, IG + 2700             # the big doors
WALL_B = FLOOR_Y - 250                      # the back wall's base
HXA = IG + 300                              # the ask
STOP_IN = IG + 1600                         # he stops at the doors
GUARD_IN = [IG + 2230, IG + 2440, IG + 2650]

# ================================================================ timeline
T_READ = 0.3; LOOKR = 1.35; RUN0 = 1.55; RUN_D = 0.8
CUT1 = 2.45; SKID = 4.2
READ_S = 4.5; LOOK_US1 = 5.55
SL_GO = 5.85; NOTICE = 6.15; DROP = 6.4
SPOT_IN = 7.3; FEET = 7.55; CREEP1 = 8.0; SPOT_OUT = 8.25; SPOT_GONE = 9.0
GETUP = 8.9
DIG_SH = 9.15; POP_SH = 9.65
DIG0 = 9.85; SINK0 = 10.2; SINK1 = 11.1
TUN0 = 11.15; TUN_STOP = 12.55
CATCH0 = 12.3; CATCH = 12.7; CSINK0 = 12.9; CSINK1 = 13.2; CLEAVE = 13.7; CLEFT = 14.3
CRISE = 14.0; TUN_GO = 14.2; TUN1 = 15.45
RISE0 = 15.5; RISE1 = 15.75
G_IN = 15.6; G_STOP = 18.3
SEE_G = 16.0; DIG_BX = 16.2; POP_BX = 16.7; BOX_ON = 16.85; BOX_LAND = 17.05
LOOKBACK = 18.55; ALERT = 18.7; LIGHT0 = 18.9; LIGHT1 = 19.8
AWAY1 = 19.9; SC1 = (20.0, 20.4); BACK1 = 20.5
AWAY2 = 21.0; SC2 = (21.1, 21.45); BACK2 = 21.55
QMARK = 21.9; SHRUG = 22.1; G_OFF = 22.5; G_GONE = 24.0
BOX_OFF = 22.9
KNOB = 23.25; DOOR_OPEN = 23.45
TWITCH = 24.4; SHH = 25.0; AL_L = 25.4; AL_R = 25.7; BECKON = 26.0; WALK_IN = 26.45
CUT_IN = 27.0
LOOK_S = 27.45; LOOK_A = 28.7; LOOK_US2 = 29.05
DIG_PH = 29.35; POP_PH = 29.85; SELFIE = 30.1; PEACE = 30.3; FLASH = 30.9
ALARM = 31.2; ALARM_OFF = 38.6
DOORS0, DOORS1 = 31.7, 32.5; BEAMS = 32.3
PH_AWAY = 32.75
CRATES0 = 32.9; LOOK_C = 33.15
JAN_N = 33.95; ALL_N = 34.25; LOOK_AL = 34.4; LOOK_US3 = 34.8; HIS_N = 35.2
STAMP = 35.5; HIM_RUN = 35.6; HIM_STOP = 37.2
SPIN0, SPIN1 = 36.9, 37.7; DUST0 = 37.45; HEAP = 37.75
LOOK_OUT = 37.5; LOOK_IN = 38.2
JAN_BACK0, JAN_BACK1 = 38.6, 38.95; MOP_GIVE = 39.2; BADGE = 39.6; PAT = 39.85; JAN_OFF0, JAN_OFF1 = 40.0, 40.6
LOOK_MOP = 40.6; LOOK_US4 = 41.0; MOP0, MOP1 = 41.4, 42.3
G_UP = 42.45; G_EX = 42.6; G_FLOP = 43.05
CUT_ASK = 43.4
T_ASK = 43.55; ASK_HOLD = 10.5
T_END = T_ASK + 6.9 + ASK_HOLD

def on_stage(t): return t < CUT1 - FR
def in_desert(t): return CUT1 - FR <= t < CUT_IN - FR
def inside(t): return t >= CUT_IN - FR
def asking(t): return t >= CUT_ASK - FR

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("naruto", head=(610, 700), neck=(588, 820), hip=(530, 1140), lelb=(470, 930), lhand=(350, 1000), relb=(490, 945),
   rhand=(370, 1020), lhand_t="open", rhand_t="open")
P_("dig_up", lelb=(560, 930), lhand=(600, 900), relb=(640, 1000), rhand=(650, 1060), lhand_t="grip", rhand_t="grip")
P_("dig_dn", lelb=(560, 1000), lhand=(610, 1060), relb=(650, 1060), rhand=(680, 1150), lhand_t="grip", rhand_t="grip")
P_("knob", relb=(690, 930), rhand=(790, 960), rhand_t="grab")
P_("selfie", relb=(650, 760), rhand=(640, 600), rhand_t="grip")
P_("hold_mop", relb=(640, 960), rhand=(660, 1000), rhand_t="grip")
P_("mop_l", relb=(600, 980), rhand=(560, 1050), rhand_t="grip", lelb=(470, 980), lhand=(520, 1000), lhand_t="grip")
P_("mop_r", relb=(680, 980), rhand=(720, 1050), rhand_t="grip", lelb=(560, 980), lhand=(640, 1000), lhand_t="grip")
P_("g_light", lelb=(440, 960), lhand=(380, 920), lhand_t="grip")
P_("g_light_r", relb=(640, 960), rhand=(700, 920), rhand_t="grip")
P_("g_shrug", **L.POSES["shrug"])
P_("g_flail", lelb=(420, 760), lhand=(360, 620), relb=(660, 760), rhand=(720, 620), lhand_t="open", rhand_t="open")

# ================================================================ helpers
def vis(cr):
    x0, y0 = cr.device_to_user(0, 0); x1, y1 = cr.device_to_user(L.W, L.H)
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def burst_at(cr, t, t0, x, y, r0=90, r1=170):
    if t0 <= t < t0 + 0.3: L.burst_lines(cr, x, y, (t - t0) / 0.35, r0=r0, r1=r1, n=10, sid=71)

def symbol(cr, t, t0, t1, x, y, ch, col=(210, 30, 40), size=190):
    """a big '!' or '?' popping over someone's head."""
    if not (t0 <= t < t1): return
    s = back_out(min(1.0, (t - t0) / 0.18), 2.2)
    cr.save(); cr.translate(x, y); cr.scale(max(0.05, s), max(0.05, s))
    draw_text(cr, ch, 0, 0, size, color=col)
    cr.restore()
    if ch == "!" and t < t0 + 0.3:
        L.burst_lines(cr, x, y, (t - t0) / 0.35, r0=110, r1=190, n=10, sid=72)

def curl_path(cr, x, y, s=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(0, 0); cr.curve_to(-14, -50, 44, -70, 40, -38)
    cr.curve_to(37, -18, 12, -22, 16, -40); cr.curve_to(19, -52, 30, -48, 28, -40)
    cr.restore()
    cr.set_source_rgb(*INKC); cr.set_line_width(6.5 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)

def smoke(cr, x, y, r, a=1.0, dark=0.0):
    O.draw_smoke_puff(cr, x, y, r, alpha=a, dark=dark)

# ================================================================ the aliens
def alien(cr, x, yf, s=1.0, look=(0.0, 0.0), blink=0.0, sid=71000, arms=None, run_ph=None, lean=0.0, flip=False,
          badge=False, mop=None, mouth=0.0):
    """a little green man, feet at (x, yf). arms = ((lx, ly), (rx, ry)) hand offsets from (x, yf) in unscaled units
    (facing right); run_ph = leg cycle phase; lean = forward lean (rad); flip = faces left; mop = 'stand' / 'trail'."""
    cr.save(); cr.translate(x, yf)
    if flip: cr.scale(-1, 1)
    cr.rotate(lean); cr.scale(s, s)
    if mop == "stand":
        sketch_line(cr, [(-95, -40), (-95, -330)], 8, sid=sid + 40, amp=0.2, color=(0.55, 0.40, 0.25))
        for k in range(7):
            sketch_line(cr, [(-95, -40), (-125 + k * 10, 0)], 6, sid=sid + 41 + k, amp=0.3, color=(0.97, 0.95, 0.86))
    if mop == "trail":
        sketch_line(cr, [(-130, -120), (-390, -20)], 8, sid=sid + 40, amp=0.2, color=(0.55, 0.40, 0.25))
        for k in range(7):
            sketch_line(cr, [(-390, -20), (-455, -40 + k * 12)], 6, sid=sid + 41 + k, amp=0.3, color=(0.97, 0.95, 0.86))
    # legs
    for i, d in enumerate((-1, 1)):
        if run_ph is None:
            fx, fy = d * 30, -14
        else:
            ph = run_ph * 2 * math.pi + (math.pi if d > 0 else 0)
            fx, fy = d * 10 + 46 * math.sin(ph), -14 - 34 * max(0.0, math.cos(ph))
        sketch_line(cr, [(d * 24, -100), (fx, fy)], 9, sid=sid + i, amp=0.2)
        sk_ell(cr, fx + 12, fy + 4, 28, 13, 4, sid=sid + 2 + i, fill=GREEN)
    sh_l, sh_r = (-46, -215), (46, -215)
    hl, hr = arms if arms else ((-80, -110), (80, -110))
    for k, (a, b) in enumerate(((sh_l, hl), (sh_r, hr))):
        m = ((a[0] + b[0]) / 2 + (-1 if k == 0 else 1) * 18, (a[1] + b[1]) / 2 + 10)
        sketch_line(cr, [a, m, b], 8, sid=sid + 4 + k, amp=0.2)
        sk_circ(cr, b[0], b[1], 15, 3, sid=sid + 6 + k, fill=GREEN)
    sk_ell(cr, 0, -165, 58, 80, 5, sid=sid + 8, fill=GREEN)
    if badge:
        sk_rect(cr, -30, -200, 30, -160, 3, sid=sid + 30, fill=WHITE)
        draw_text(cr, "STAFF", 0, -180, 15, color=(30, 30, 40))
    sketch_line(cr, [(0, -240), (0, -262)], 10, sid=sid + 9, amp=0.1)
    hx, hy = 0, -345
    for d in (-1, 1):
        tip = (hx + d * 62, hy - 150)
        sketch_line(cr, [(hx + d * 28, hy - 82), (hx + d * 48, hy - 120), tip], 5, sid=sid + 10 + (d > 0), amp=0.2)
        sk_circ(cr, tip[0], tip[1], 14, 3, sid=sid + 12 + (d > 0), fill=GREEN)
    pts = []
    for i in range(37):
        a = 2 * math.pi * i / 36
        rx = 95 * (1.0 if math.sin(a) < 0 else 1.0 - 0.38 * math.sin(a))
        pts.append((hx + rx * math.cos(a), hy + (98 if math.sin(a) > 0 else 92) * math.sin(a)))
    sk_poly(cr, pts, 5, sid=sid + 14, fill=GREEN)
    for d in (-1, 1):
        ex, ey = hx + d * 42 + look[0] * 6, hy - 4 + look[1] * 5
        ry = 22 * max(0.06, 1 - blink)
        cr.save(); cr.translate(ex, ey); cr.rotate(d * 0.5); cr.scale(36, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.04, 0.05, 0.06); cr.fill()
        if blink < 0.5:
            cr.arc(ex - 10 + look[0] * 6, ey - 7, 7, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
    if mouth > 0.01:
        cr.save(); cr.translate(hx, hy + 56); cr.scale(12, 10 * mouth); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.1, 0.1, 0.1); cr.fill()
    else:
        sketch_line(cr, [(hx - 12, hy + 56), (hx + 12, hy + 56)], 3, sid=sid + 16, amp=0.1)
    cr.restore()

NARUTO_ARMS = ((-170, -150), (-150, -130))
def a_blink(t, seeds):
    for b in seeds:
        if b <= t < b + 0.14: return math.sin(math.pi * (t - b) / 0.14)
    return 0.0

# ---------------------------------------------------------------- the janitor
def janitor(t):
    """state of the janitor alien: dict for alien() + 'x'."""
    st = dict(x=DOOR_X, yf=FLOOR_Y, look=(-0.6, 0.0), arms=None, run_ph=None, lean=0.0, flip=True, mop="stand", mouth=0.0)
    if t < CUT_IN - FR:
        if t < AL_L: st["look"] = (-1.0, 0.1)
        if SHH <= t < AL_L + 0.2:
            k = ramp(t, SHH, SHH + 0.15)
            st["arms"] = ((-80, -110), (lerp(80, 30, k), lerp(-110, -290, k)))
        if AL_L <= t < AL_R: st["look"] = (-1.0, 0.0); st["flip"] = True
        if AL_R <= t < BECKON: st["look"] = (1.0, 0.0)
        if BECKON <= t < WALK_IN + 0.4:
            st["look"] = (-1.0, 0.0)
            w = math.sin((t - BECKON) * 14)
            st["arms"] = ((-80, -110), (lerp(110, 60, 0.5 + 0.5 * w), lerp(-280, -240, 0.5 + 0.5 * w)))
        if t >= WALK_IN:
            st["x"] = DOOR_X + 260 * ramp(t, WALK_IN, WALK_IN + 0.5); st["flip"] = False; st["run_ph"] = (t - WALK_IN) * 2.5
        return st
    # inside
    st.update(x=IG - 300, flip=False, look=(1.0, 0.0))
    if t < LOOK_S + 0.3: st["look"] = (1.0, -0.4)
    elif t < SELFIE: st["look"] = (1.0, -0.2) if t < LOOK_A else (1.0, 0.0)
    if SELFIE <= t < ALARM + 0.3:
        st["x"] = lerp(IG - 300, IG - 170, ramp(t, SELFIE, SELFIE + 0.3))
        st["look"] = (0.6, -0.6)
        if t >= PEACE:
            k = ramp(t, PEACE, PEACE + 0.15)
            st["arms"] = ((-80, -110), (lerp(80, 120, k), lerp(-110, -400, k)))
    if FLASH <= t < FLASH + 0.5: st["look"] = (0.0, 0.0)
    if t >= ALARM + 0.3:
        st["x"] = IG - 170
        st["look"] = (1.0, 0.0) if t < CRATES0 else (-1.0, 0.0)
        if t >= CRATES0 + 0.8: st["look"] = (1.0, 0.0)
        st["mouth"] = 0.0
    if t >= JAN_N:
        k = ramp(t, JAN_N, JAN_N + 0.2)
        st["arms"] = ((lerp(-80, NARUTO_ARMS[0][0], k), lerp(-110, NARUTO_ARMS[0][1], k)),
                      (lerp(80, NARUTO_ARMS[1][0], k), lerp(-110, NARUTO_ARMS[1][1], k)))
        st["lean"] = 0.3 * k; st["mop"] = "trail"; st["look"] = (1.0, 0.0)
    if t >= STAMP:
        st["x"] = IG - 170 + 1600 * (t - STAMP); st["run_ph"] = (t - STAMP) * 3.2
    if t >= JAN_BACK0:
        u = ramp(t, JAN_BACK0, JAN_BACK1, "out")
        st["x"] = lerp(IG + 2900, IG + 2000, u); st["flip"] = True; st["run_ph"] = (t - JAN_BACK0) * 3.2 if u < 1 else None
        st["lean"] = 0.3 * (1 - ramp(t, JAN_BACK1 - 0.05, JAN_BACK1 + 0.15))
        k = 1 - ramp(t, JAN_BACK1, JAN_BACK1 + 0.2)
        st["arms"] = ((lerp(-80, NARUTO_ARMS[0][0], k), lerp(-110, NARUTO_ARMS[0][1], k)),
                      (lerp(80, NARUTO_ARMS[1][0], k), lerp(-110, NARUTO_ARMS[1][1], k)))
        st["mop"] = "trail" if k > 0.5 else None
        if JAN_BACK1 <= t < MOP_GIVE:
            st["arms"] = ((-80, -110), (170, -240)); st["mop"] = None
        if MOP_GIVE <= t < JAN_OFF0:
            st["mop"] = None
            if BADGE - 0.15 <= t < BADGE + 0.2: st["arms"] = ((-80, -110), (200, -330))
            elif PAT <= t < PAT + 0.15: st["arms"] = ((-80, -110), (190, -420))
            else: st["arms"] = ((-80, -110), (80, -110))
            st["look"] = (1.0, -0.4)
    if t >= JAN_OFF0:
        k = ramp(t, JAN_OFF0, JAN_OFF0 + 0.15)
        st["x"] = IG + 2000 + 1700 * max(0.0, t - JAN_OFF0); st["flip"] = False; st["run_ph"] = (t - JAN_OFF0) * 3.2
        st["lean"] = 0.3 * k; st["mop"] = None
        st["arms"] = ((lerp(-80, NARUTO_ARMS[0][0], k), lerp(-110, NARUTO_ARMS[0][1], k)),
                      (lerp(80, NARUTO_ARMS[1][0], k), lerp(-110, NARUTO_ARMS[1][1], k)))
    return st

def draw_janitor(cr, t):
    st = janitor(t)
    alien(cr, st["x"], st["yf"], s=1.0, look=st["look"], blink=a_blink(t, [24.15, 28.3, 33.6, 39.5]), sid=71100,
          arms=st["arms"], run_ph=st["run_ph"], lean=st["lean"], flip=st["flip"], badge=t < BADGE, mop=st["mop"],
          mouth=st["mouth"])

# ---------------------------------------------------------------- the crate aliens
CRATE_W, CRATE_H = 300, 250
CRATES = []          # (x, y_bottom, label, alien index or None, pop time)
_labels = ["ROSWELL 1947", "TOP SECRET", "DO NOT OPEN", "ROSWELL 1947", "THIS SIDE UP", "TOP SECRET", "ROSWELL 1947", "DO NOT OPEN"]
_k = 0
for cx, n in ((IG - 1450, 3), (IG - 1130, 2), (IG - 810, 3)):
    for j in range(n):
        CRATES.append((cx, FLOOR_Y - j * CRATE_H, _labels[_k % len(_labels)], _k, CRATES0 + [0.0, 0.45, 0.2, 0.7, 0.3, 0.55, 0.1, 0.8][_k % 8]))
        _k += 1
N_AL = len(CRATES)
AL_FLOOR_X = [IG - 1350 + k * 125 for k in range(N_AL)]
AL_DELAY = [0.12 * ((k * 5) % N_AL) / 2 for k in range(N_AL)]

def crate_alien_x(k, t):
    if t < STAMP + AL_DELAY[k]: return AL_FLOOR_X[k]
    return AL_FLOOR_X[k] + 1600 * (t - STAMP - AL_DELAY[k])

def draw_crates(cr, t):
    """crates; each front panel swings open like a door and a little green man is standing inside."""
    for (cx, yb, lab, k, tp) in CRATES:
        top = yb - CRATE_H
        x0, x1 = cx - CRATE_W / 2, cx + CRATE_W / 2
        op = back_out(min(1.0, max(0.0, (t - tp) / 0.22)), 1.4) if t >= tp else 0.0
        sk_rect(cr, x0, top, x1, yb, 5, sid=71400 + k, fill=CARD if k % 2 else (0.72, 0.55, 0.33))
        if op > 0:
            cr.rectangle(x0 + 16, top + 16, CRATE_W - 32, CRATE_H - 26); cr.set_source_rgb(0.18, 0.13, 0.08); cr.fill()
            if t < ALL_N + 0.03:
                alien(cr, cx + 10, yb - 14, s=0.44, look=(1.0 if t > LOOK_C + 0.3 else 0.2, 0.0),
                      blink=a_blink(t, [tp + 0.6 + 0.1 * k]), sid=71200 + 20 * k)
            w = CRATE_W * max(0.0, 1 - op) + 34 * min(1.0, op)
            sk_poly(cr, [(x0, top), (x0 - 0.0 * w, top), (x0 - w * 0.0 + (w if op < 0.5 else -34), top + 20),
                         (x0 + (w if op < 0.5 else -34), yb - 20), (x0, yb)], 4, sid=71450 + k, fill=CARD_D)
        else:
            for yy in (top + 30, yb - 30):
                cr.move_to(x0 + 10, yy); cr.line_to(x1 - 10, yy)
            cr.set_source_rgb(*CARD_D); cr.set_line_width(5); cr.stroke()
            draw_text(cr, lab, cx, top + CRATE_H / 2, 34 if len(lab) > 10 else 40, color=(60, 40, 20))

def draw_floor_aliens(cr, t):
    if t < ALL_N: return
    for k in range(N_AL):
        x = crate_alien_x(k, t)
        running = t >= STAMP + AL_DELAY[k]
        kk = ramp(t, ALL_N + 0.02 * k, ALL_N + 0.2 + 0.02 * k)
        arms = ((lerp(-80, NARUTO_ARMS[0][0], kk), lerp(-110, NARUTO_ARMS[0][1], kk)),
                (lerp(80, NARUTO_ARMS[1][0], kk), lerp(-110, NARUTO_ARMS[1][1], kk)))
        hop = 0.0
        if t < ALL_N + 0.25:
            hop = 160 * math.sin(math.pi * ramp(t, ALL_N, ALL_N + 0.25))
        alien(cr, x, FLOOR_Y - hop, s=0.7, look=(1.0, 0.0), blink=0.0, sid=71200 + 20 * k, arms=arms,
              run_ph=(t - STAMP - AL_DELAY[k]) * 3.3 + k * 0.3 if running else None, lean=0.3 * kk)
    if ALL_N <= t < ALL_N + 0.35:
        for k in range(N_AL):
            smoke(cr, AL_FLOOR_X[k], FLOOR_Y - 20, 70 * (1 + ramp(t, ALL_N, ALL_N + 0.35)), a=1 - ramp(t, ALL_N, ALL_N + 0.35))

# ================================================================ guards
NPC = E63.NPC
G1 = NPC(FX + 3300, "g_light", "deadpan", s=1.0, hair="bald", turn=-0.6, look=(-1.0, 0.0), lid=0.4)
G1.move(G_IN, FX + 1950, G_STOP - G_IN)
G1.key(G_STOP, "g_light", "deadpan", dur=0.2, turn=-0.6, look=(-1.0, 0.0), lid=0.4)
G1.key(LOOKBACK, "g_light_r", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.3)
G1.key(ALERT, "g_light_r", "deadpan", dur=0.08, ease="snap", turn=0.6, look=(1.0, 0.0), lid=0.0, brow=0.6, eyescale=1.1)
G1.key(LIGHT1, "g_light_r", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.1), lid=0.45, brow=-0.3)
G1.key(AWAY1, "g_light", "deadpan", dur=0.15, turn=-0.6, look=(-1.0, 0.0), lid=0.45)
G1.key(BACK1, "g_light_r", "deadpan", dur=0.06, ease="snap", turn=0.7, look=(1.0, 0.0), lid=0.2, brow=0.3)
G1.key(AWAY2 - 0.1, "g_light_r", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.5, brow=-0.4)
G1.key(AWAY2, "g_light", "deadpan", dur=0.12, turn=-0.6, look=(-1.0, 0.0), lid=0.45)
G1.key(BACK2, "g_light_r", "deadpan", dur=0.06, ease="snap", turn=0.7, look=(1.0, 0.0), lid=0.2, brow=0.3)
G1.key(QMARK, "g_light_r", "deadpan", dur=0.2, turn=0.6, look=(1.0, -0.2), lid=0.4, skeptic=1.0)
G1.key(SHRUG, "g_shrug", "deadpan", dur=0.25, turn=0.3, look=(0.0, 0.0), lid=0.5)
G1.key(G_OFF - 0.1, "g_light", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, 0.0), lid=0.45)
G1.move(G_OFF, FX + 1100, G_GONE - G_OFF)
G1.blinks = [17.0, 20.8, 22.8]; G1.done()

GIN = []
for i, gx in enumerate(GUARD_IN):
    N = NPC(gx, "g_light", "deadpan", s=1.0, hair="bald", turn=-0.6, look=(-1.0, 0.0), lid=0.2, brow=0.3)
    N.key(CRATES0 + 0.3 + 0.1 * i, "g_light", "deadpan", dur=0.2, turn=-0.6, look=(-1.0, -0.2), lid=0.0, brow=0.6, eyescale=1.1)
    N.key(ALL_N + 0.3, "g_light", "deadpan", dur=0.2, turn=-0.6, look=(-1.0, 0.0), lid=0.0, brow=0.9, eyescale=1.15)
    N.key(SPIN0 - 0.05, "g_flail", "deadpan", dur=0.1, ease="snap", turn=-0.6, lid=0.0, brow=1.0, eyescale=1.2)
    N.key(HEAP - FR, "lie_back", "dizzy", dur=0.0, nowalk=1.0)
    if i == 1:
        N.key(G_UP, "lie_back", "dizzy", dur=0.15, nowalk=1.0, head=(360, 1290), neck=(460, 1370), eyes="normal", look=(0.5, -0.3), lid=0.2)
        N.key(G_FLOP, "lie_back", "dizzy", dur=0.12, ease="inn", nowalk=1.0)
    N.blinks = [33.2 + 0.4 * i]
    N.done(); GIN.append(N)

def guard_clothes(c, q):
    E67.torso(c, q, NAVY, w_top=52, w_bot=54, sid=71500)
    nk = q["neck"]
    draw_text(c, "SECURITY", nk[0], nk[1] + 110, 26, color=(230, 230, 235))
def guard_head(c, q):
    E63.draw_cap(c, q, col=NAVY, sid=71510)

def flashlight(cr, p, hand, tgt=None, on=True, a=1.0):
    hx, hy = p[hand]
    if tgt is None: return
    ang = math.atan2(tgt[1] - hy, tgt[0] - hx)
    if on and a > 0.01:
        L_ = math.hypot(tgt[0] - hx, tgt[1] - hy)
        cr.save(); cr.translate(hx, hy); cr.rotate(ang)
        cr.move_to(30, -14); cr.line_to(L_, -150); cr.line_to(L_, 150); cr.line_to(30, 14); cr.close_path()
        cr.set_source_rgba(1.0, 0.97, 0.70, 0.22 * a); cr.fill()
        cr.restore()
    cr.save(); cr.translate(hx, hy); cr.rotate(ang)
    sk_rect(cr, -30, -13, 40, 13, 4, sid=71520, fill=(0.25, 0.25, 0.28))
    cr.restore()

def draw_guard(cr, t, N, tgt=None, light_a=1.0, spin=0.0, sid=0):
    p, x = N.pose_at(t)
    p = dict(p)
    if spin > 0:
        ph = t * 28 + sid
        p["turn"] = 1.4 * math.sin(ph)
        p["back"] = 1.0 if math.cos(ph) < -0.3 else 0.0
        p = C.constrain(p)
    cr.save()
    if spin > 0:
        cr.translate(x, FLOOR_Y - 500); cr.rotate(0.25 * math.sin(t * 17 + sid)); cr.translate(-x, -(FLOOR_Y - 500))
        cr.translate(0, -120 * spin)
    L.draw_shadow(cr, x, scale=0.85)
    E67._guy_clothed(cr, t, p, N, guard_clothes, guard_head if spin <= 0 else None)
    L.draw_grips(cr, p)
    hand = "lhand" if p.get("lhand_t") == "grip" else "rhand"
    if spin <= 0 and p.get("nowalk", 0.0) < 0.5:
        flashlight(cr, p, hand, tgt, on=tgt is not None, a=light_a)
    if spin > 0:
        for k in range(3):
            a0 = t * 9 + k * 2.1
            cr.arc(x, FLOOR_Y - 600, 260 + 30 * k, a0, a0 + 1.2)
            cr.set_source_rgba(0.1, 0.1, 0.12, 0.6); cr.set_line_width(6); cr.stroke()
    cr.restore()
    return p

# ================================================================ THE DESERT
def spot_default(t): return TWX + 250 + 380 * math.sin(t * 1.1)
def spot_x(t):
    d = spot_default
    if t < SL_GO: return d(t)
    if t < SPOT_IN: return lerp(d(SL_GO), FX - 30, ramp(t, SL_GO, SPOT_IN, "smooth"))
    if t < SPOT_OUT: return FX - 30 - 25 * ramp(t, CREEP1 - 0.3, CREEP1 + 0.2)
    if t < SPOT_GONE: return lerp(FX - 55, d(SPOT_GONE), ramp(t, SPOT_OUT, SPOT_GONE, "smooth"))
    if t < CATCH0: return d(t)
    cx = FX + 850
    if t < CATCH: return lerp(d(CATCH0), cx, ramp(t, CATCH0, CATCH, "out"))
    if t < CLEAVE: return cx + 60 * math.sin((t - CATCH) * 7) * ramp(t, CSINK1, CSINK1 + 0.2)
    if t < CLEFT: return lerp(cx, d(CLEFT) + 500, ramp(t, CLEAVE, CLEFT, "smooth"))
    return d(t) + 500 * (1 - ramp(t, CLEFT, CLEFT + 1.5))

def draw_searchlight(cr, t):
    sx = spot_x(t); gy = FLOOR_Y + 30
    lx, ly = LAMP
    cr.move_to(lx - 22, ly); cr.line_to(lx + 22, ly); cr.line_to(sx + 230, gy); cr.line_to(sx - 230, gy); cr.close_path()
    cr.set_source_rgba(1.0, 0.98, 0.78, 0.20); cr.fill()
    cr.save(); cr.translate(sx, gy); cr.scale(1, 0.22); cr.arc(0, 0, 230, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1.0, 0.98, 0.80, 0.45); cr.fill()

def stars(cr, vx0, vx1, vy0, y_max, seed=7):
    g = 260
    k0 = int(math.floor(vx0 / g)); k1 = int(math.ceil(vx1 / g))
    j0 = int(math.floor(vy0 / g)); j1 = int(math.ceil(y_max / g))
    for i in range(k0, k1 + 1):
        for j in range(j0, j1 + 1):
            rr = random.Random((i * 92821 + j * 68917 + seed) & 0xffffffff)
            if rr.random() < 0.55:
                x = i * g + rr.uniform(0, g); y = j * g + rr.uniform(0, g)
                if y < y_max:
                    cr.arc(x, y, rr.uniform(3, 7), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.92, rr.uniform(0.5, 1.0)); cr.fill()

HOR = FLOOR_Y - 220
def night_sky_ground(cr, vx0, vy0, vx1, vy1):
    cr.rectangle(vx0, vy0, vx1 - vx0, HOR - vy0); cr.set_source_rgb(*SKY); cr.fill()
    cr.rectangle(vx0, HOR - 500, vx1 - vx0, 500); cr.set_source_rgb(0.10, 0.12, 0.26); cr.fill()
    stars(cr, vx0, vx1, vy0, HOR - 300)
    # mesas on the horizon
    k0 = int(math.floor(vx0 / 1400)) - 1; k1 = int(math.ceil(vx1 / 1400)) + 1
    for k in range(k0, k1 + 1):
        rr = random.Random(k * 7 + 3)
        x = k * 1400 + rr.uniform(0, 500); w = rr.uniform(500, 900); h = rr.uniform(200, 380)
        cr.move_to(x - w / 2 - 120, HOR); cr.line_to(x - w / 2, HOR - h); cr.line_to(x + w / 2, HOR - h); cr.line_to(x + w / 2 + 140, HOR)
        cr.close_path(); cr.set_source_rgb(0.16, 0.13, 0.24); cr.fill()
    cr.rectangle(vx0, HOR, vx1 - vx0, vy1 - HOR); cr.set_source_rgb(*SAND); cr.fill()
    cr.rectangle(vx0, FLOOR_Y + 160, vx1 - vx0, vy1 - FLOOR_Y - 160); cr.set_source_rgb(*SAND_D); cr.fill()
    k0 = int(math.floor(vx0 / 330)); k1 = int(math.ceil(vx1 / 330))
    for k in range(k0, k1 + 1):                                     # pebbles / scrub
        rr = random.Random(k * 13 + 1)
        x = k * 330 + rr.uniform(0, 300); y = HOR + rr.uniform(40, 520)
        if abs(y - FLOOR_Y) < 40: continue
        cr.save(); cr.translate(x, y); cr.scale(1, 0.4); cr.arc(0, 0, rr.uniform(8, 22), 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.48, 0.41, 0.32); cr.fill()
    sketch_line(cr, [(vx0, HOR), (vx1, HOR)], 4, sid=71600, amp=0.4, color=(0.2, 0.17, 0.25))

def moon(cr, x, y):
    cr.arc(x, y, 120, 0, 2 * math.pi); cr.set_source_rgb(0.97, 0.95, 0.85); cr.fill()
    for dx, dy, r in ((-30, -20, 22), (35, 25, 16), (10, 50, 12)):
        cr.arc(x + dx, y + dy, r, 0, 2 * math.pi); cr.set_source_rgb(0.88, 0.86, 0.76); cr.fill()

def hwy_sign(cr, x):
    sketch_line(cr, [(x, FLOOR_Y - 60), (x, FLOOR_Y - 700)], 9, sid=71610, amp=0.2, color=(0.35, 0.35, 0.38))
    sk_rect(cr, x - 230, FLOOR_Y - 1060, x + 230, FLOOR_Y - 680, 6, sid=71611, fill=(0.10, 0.45, 0.25))
    cr.rectangle(x - 210, FLOOR_Y - 1040, 420, 340); cr.set_source_rgb(0.95, 0.95, 0.9); cr.set_line_width(4); cr.stroke()
    draw_text(cr, "EXTRATERRESTRIAL", x, FLOOR_Y - 990, 40, color=(245, 245, 240))
    draw_text(cr, "HIGHWAY", x, FLOOR_Y - 930, 56, color=(245, 245, 240))
    alien_head_icon(cr, x, FLOOR_Y - 790, 60)

def alien_head_icon(cr, x, y, r):
    cr.save(); cr.translate(x, y)
    pts = []
    for i in range(33):
        a = 2 * math.pi * i / 32
        rx = r * (1.0 if math.sin(a) < 0 else 1.0 - 0.38 * math.sin(a))
        pts.append((rx * math.cos(a), r * math.sin(a)))
    cr.move_to(*pts[0])
    for q in pts[1:]: cr.line_to(*q)
    cr.close_path(); cr.set_source_rgb(*GREEN); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
    for d in (-1, 1):
        cr.save(); cr.translate(d * r * 0.44, 0); cr.rotate(d * 0.5); cr.scale(r * 0.38, r * 0.22); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.05, 0.05, 0.06); cr.fill()
    cr.restore()

def area_sign(cr, x):
    for dx in (-260, 260):
        sketch_line(cr, [(x + dx, FLOOR_Y - 40), (x + dx, FLOOR_Y - 560)], 10, sid=71620 + (dx > 0), amp=0.2, color=(0.5, 0.45, 0.4))
    sk_rect(cr, x - 330, FLOOR_Y - 1140, x + 330, FLOOR_Y - 560, 7, sid=71622, fill=(0.97, 0.96, 0.92))
    cr.rectangle(x - 310, FLOOR_Y - 1120, 620, 110); cr.set_source_rgb(*RED); cr.fill()
    draw_text(cr, "AREA 51", x, FLOOR_Y - 1065, 86, color=(255, 255, 255))
    draw_text(cr, "RESTRICTED", x, FLOOR_Y - 955, 64, color=(25, 25, 30))
    draw_text(cr, "KEEP OUT", x, FLOOR_Y - 880, 64, color=(200, 30, 40))
    cr.move_to(x - 280, FLOOR_Y - 830); cr.line_to(x + 280, FLOOR_Y - 830); cr.set_source_rgb(0.3, 0.3, 0.3); cr.set_line_width(3); cr.stroke()
    draw_text(cr, "THEY CAN", x, FLOOR_Y - 770, 52, color=(25, 25, 30))
    draw_text(cr, "STOP ONE OF YOU.", x, FLOOR_Y - 700, 52, color=(25, 25, 30))
    draw_text(cr, "- MANAGEMENT", x + 130, FLOOR_Y - 625, 28, color=(90, 90, 95))

def fence(cr):
    nx, ny, nh = FX - 80, FLOOR_Y + 190, 760      # near end (bottom, height)
    fx_, fy, fh = FX + 70, HOR + 10, 430          # far end
    posts = 7
    tops = []
    for k in range(posts):
        u = k / (posts - 1)
        x = lerp(nx, fx_, u); y = lerp(ny, fy, u); h = lerp(nh, fh, u)
        tops.append((x, y, h))
    # mesh
    cr.save()
    cr.move_to(nx, ny); cr.line_to(fx_, fy); cr.line_to(fx_, fy - fh); cr.line_to(nx, ny - nh); cr.close_path(); cr.clip()
    for j in range(-30, 31):
        u0 = j / 30.0
        cr.move_to(lerp(nx, fx_, u0), lerp(ny, fy, u0)); cr.line_to(lerp(nx, fx_, u0 + 0.6), lerp(ny - nh, fy - fh, u0 + 0.6))
        cr.move_to(lerp(nx, fx_, u0), lerp(ny - nh, fy - fh, u0)); cr.line_to(lerp(nx, fx_, u0 + 0.6), lerp(ny, fy, u0 + 0.6))
    cr.set_source_rgba(0.75, 0.78, 0.82, 0.7); cr.set_line_width(3); cr.stroke()
    cr.restore()
    for (x, y, h) in tops:
        sketch_line(cr, [(x, y), (x, y - h - 40)], 10 if y > FLOOR_Y else 7, sid=71630 + int(x) % 7, amp=0.2, color=(0.55, 0.57, 0.6))
    # barbed wire on top
    pts = []
    for k in range(25):
        u = k / 24
        x = lerp(nx, fx_, u); y = lerp(ny - nh - 40, fy - fh - 40, u) + (10 if k % 2 else -10)
        pts.append((x, y))
    sketch_line(cr, pts, 3, sid=71640, amp=0.5, color=(0.75, 0.75, 0.78))
    # NO TRESPASSING plate on the near part
    sx, sy = lerp(nx, fx_, 0.15), lerp(ny, fy, 0.15) - 380
    sk_poly(cr, [(sx - 70, sy - 70), (sx + 70, sy - 110), (sx + 70, sy + 20), (sx - 70, sy + 60)], 4, sid=71645, fill=(0.98, 0.85, 0.2))
    draw_text(cr, "NO", sx, sy - 40, 34, color=(30, 30, 30), rot=-0.27)
    draw_text(cr, "ENTRY", sx, sy + 5, 30, color=(30, 30, 30), rot=-0.27)

def tower(cr, t):
    b = FLOOR_Y - 10
    for d in (-1, 1):
        sketch_line(cr, [(TWX + d * 170, b), (TWX + d * 90, FLOOR_Y - 1100)], 9, sid=71650 + (d > 0), amp=0.2, color=(0.2, 0.2, 0.24))
    for k in range(5):
        y0 = b - k * 220; y1 = b - (k + 1) * 220
        w0 = lerp(170, 90, (b - y0) / 1090); w1 = lerp(170, 90, (b - y1) / 1090)
        cr.move_to(TWX - w0, y0); cr.line_to(TWX + w1, y1); cr.move_to(TWX + w0, y0); cr.line_to(TWX - w1, y1)
    cr.set_source_rgb(0.2, 0.2, 0.24); cr.set_line_width(5); cr.stroke()
    sk_rect(cr, TWX - 170, FLOOR_Y - 1300, TWX + 170, FLOOR_Y - 1100, 6, sid=71652, fill=(0.22, 0.22, 0.27))
    sk_poly(cr, [(TWX - 200, FLOOR_Y - 1300), (TWX, FLOOR_Y - 1400), (TWX + 200, FLOOR_Y - 1300)], 5, sid=71653, fill=(0.18, 0.18, 0.22))
    cr.rectangle(TWX - 20, FLOOR_Y - 1270, 150, 100); cr.set_source_rgb(0.95, 0.85, 0.4); cr.fill()
    sk_circ(cr, LAMP[0], LAMP[1], 40, 4, sid=71654, fill=(1.0, 0.98, 0.8))

def far_base(cr):
    # distant hangars + a dish on the horizon (inside)
    for k, (x, w, h) in enumerate(((FX + 700, 600, 160), (FX + 1700, 800, 200), (FX + 4900, 700, 170))):
        cr.move_to(x - w / 2, HOR + 5); cr.curve_to(x - w / 2, HOR - h * 1.3, x + w / 2, HOR - h * 1.3, x + w / 2, HOR + 5)
        cr.close_path(); cr.set_source_rgb(0.24, 0.24, 0.30); cr.fill()
    dx = FX + 1350
    sketch_line(cr, [(dx, HOR), (dx, HOR - 160)], 6, sid=71660, amp=0.2, color=(0.3, 0.3, 0.36))
    cr.save(); cr.translate(dx, HOR - 200); cr.rotate(-0.5); cr.scale(1, 0.45); cr.arc(0, 0, 90, 0, math.pi); cr.restore()
    cr.set_source_rgb(0.32, 0.32, 0.38); cr.fill()

def hangar_out(cr, t):
    x0, x1 = HG0, HG1; top = FLOOR_Y - 1050
    cr.move_to(x0, FLOOR_Y); cr.line_to(x0, FLOOR_Y - 650); cr.curve_to(x0 + 100, top, x1 - 100, top, x1, FLOOR_Y - 650)
    cr.line_to(x1, FLOOR_Y); cr.close_path()
    cr.set_source_rgb(0.48, 0.50, 0.55); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(6); cr.stroke()
    cr.save()
    cr.move_to(x0, FLOOR_Y); cr.line_to(x0, FLOOR_Y - 650); cr.curve_to(x0 + 100, top, x1 - 100, top, x1, FLOOR_Y - 650)
    cr.line_to(x1, FLOOR_Y); cr.close_path(); cr.clip()
    k = x0
    while k < x1:
        cr.move_to(k, FLOOR_Y); cr.line_to(k, top - 50); k += 70
    cr.set_source_rgba(0.3, 0.32, 0.36, 0.6); cr.set_line_width(3); cr.stroke()
    cr.restore()
    draw_text(cr, "18", (x0 + x1) / 2 + 250, FLOOR_Y - 700, 300, color=(235, 235, 225))
    draw_text(cr, "HANGAR", (x0 + x1) / 2 + 250, FLOOR_Y - 920, 70, color=(235, 235, 225))
    # the side door
    d0, d1, dt = DOOR_X - 110, DOOR_X + 110, FLOOR_Y - 600
    op = ramp(t, DOOR_OPEN, DOOR_OPEN + 0.25, "out")
    if op > 0:
        cr.rectangle(d0, dt, d1 - d0, FLOOR_Y - dt); cr.set_source_rgb(1.0, 0.92, 0.6); cr.fill()
        cr.move_to(d0, FLOOR_Y); cr.line_to(d1, FLOOR_Y); cr.line_to(d1 + 160, FLOOR_Y + 90); cr.line_to(d0 - 100, FLOOR_Y + 90); cr.close_path()
        cr.set_source_rgba(1.0, 0.92, 0.6, 0.35); cr.fill()
    w = (d1 - d0) * (1 - 0.82 * op)
    sk_rect(cr, d1 - w, dt, d1, FLOOR_Y, 5, sid=71670, fill=(0.35, 0.37, 0.42))
    if op < 0.5:
        sk_circ(cr, d1 - w + 30, FLOOR_Y - 290, 12, 3, sid=71671, fill=(0.8, 0.75, 0.4))
        draw_text(cr, "STAFF", d1 - w / 2, dt + 90, 34, color=(230, 230, 230))
        draw_text(cr, "ONLY", d1 - w / 2, dt + 130, 34, color=(230, 230, 230))
    cr.rectangle(d0, dt, d1 - d0, FLOOR_Y - dt); cr.set_source_rgb(*INKC); cr.set_line_width(6); cr.stroke()
    # a lamp over the door
    cr.arc(DOOR_X, dt - 40, 24, 0, 2 * math.pi); cr.set_source_rgb(1.0, 0.92, 0.6); cr.fill()

HOLE1 = HX1 + 60
def holes_and_trail(cr, t):
    if t >= DIG0:
        w = 150 * ramp(t, DIG0, SINK0)
        cr.save(); cr.translate(HOLE1, FLOOR_Y + 5); cr.scale(1, 0.25); cr.arc(0, 0, max(1, w), 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.16, 0.11, 0.08); cr.fill()
        # the dirt pile beside it
        h = 120 * ramp(t, DIG0, SINK1)
        if h > 2:
            sk_poly(cr, [(HOLE1 - 420, FLOOR_Y + 30), (HOLE1 - 300, FLOOR_Y - h), (HOLE1 - 180, FLOOR_Y + 30)], 4, sid=71680, fill=DIRT)
    if t >= TUN0:
        x1 = tun_x(t)
        if x1 > HOLE1 + 60:
            pts = []
            n = int((x1 - HOLE1) / 40) + 2
            for k in range(n + 1):
                x = lerp(HOLE1 + 40, x1, k / n)
                pts.append((x, FLOOR_Y - 8 - 6 * math.sin(k * 1.7)))
            sketch_line(cr, pts, 18, sid=71681, amp=0.6, color=DIRT)
    if t >= RISE0:
        cr.save(); cr.translate(POP_X, FLOOR_Y + 5); cr.scale(1, 0.25); cr.arc(0, 0, 150, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.16, 0.11, 0.08); cr.fill()
        sk_poly(cr, [(POP_X - 300, FLOOR_Y + 30), (POP_X - 220, FLOOR_Y - 60), (POP_X - 150, FLOOR_Y + 30)], 4, sid=71682, fill=DIRT)

def tun_x(t):
    if t < TUN_STOP: return lerp(HOLE1, FX + 850, ramp(t, TUN0, TUN_STOP, "linear"))
    if t < TUN_GO: return FX + 850
    return lerp(FX + 850, POP_X, ramp(t, TUN_GO, TUN1, "linear"))

def desert(cr, t):
    vx0, vy0, vx1, vy1 = vis(cr)
    night_sky_ground(cr, vx0, vy0, vx1, vy1)
    moon(cr, FX - 300, FLOOR_Y - 2300)
    far_base(cr)
    hwy_sign(cr, HS_X)
    area_sign(cr, AS_X)
    tower(cr, t)
    hangar_out(cr, t)
    fence(cr)
    holes_and_trail(cr, t)
    draw_searchlight(cr, t)

# ================================================================ INSIDE HANGAR 18
def alarm_k(t): return 1.0 if ALARM <= t < ALARM_OFF else 0.0

def saucer(cr, t):
    x, y, Rr = SAU_X, SAU_Y, SAU_R
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 480, y + 160), (x + d * 640, FLOOR_Y - 10)], 12, sid=71700 + (d > 0), amp=0.2, color=(0.35, 0.37, 0.42))
        sk_ell(cr, x + d * 640, FLOOR_Y - 10, 70, 18, 4, sid=71702 + (d > 0), fill=(0.35, 0.37, 0.42))
    cr.save(); cr.translate(x, y + 0.17 * Rr); cr.scale(0.34 * Rr, 0.07 * Rr); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.75, 1.0, 0.70, 0.5); cr.fill()
    sk_ell(cr, x, y + 0.05 * Rr, Rr, 0.17 * Rr, 10, sid=71704, fill=(0.45, 0.47, 0.53))
    sk_ell(cr, x, y - 0.03 * Rr, 0.96 * Rr, 0.13 * Rr, 8, sid=71705, fill=(0.70, 0.72, 0.78))
    cr.save(); cr.rectangle(x - Rr, y - 0.6 * Rr, 2 * Rr, 0.55 * Rr); cr.clip()
    sk_ell(cr, x, y - 0.06 * Rr, 0.42 * Rr, 0.30 * Rr, 8, sid=71706, fill=(0.72, 0.93, 0.78))
    cr.arc(x - 0.2 * Rr, y - 0.2 * Rr, 0.08 * Rr, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.6); cr.fill()
    cr.restore()
    sk_ell(cr, x, y - 0.06 * Rr, 0.44 * Rr, 0.06 * Rr, 6, sid=71707, fill=(0.55, 0.57, 0.63))
    n = 12
    for k in range(n):
        a = math.pi * (0.06 + 0.88 * k / (n - 1))
        lx, ly = x - math.cos(a) * 0.9 * Rr, y + 0.07 * Rr + math.sin(a) * 0.08 * Rr
        on = (int(t * 6) - k) % 4 == 0
        sk_circ(cr, lx, ly, 0.035 * Rr, 4, sid=71710 + k % 5, fill=(1.0, 0.92, 0.35) if on else (0.85, 0.35, 0.30))
    # a DO NOT TOUCH sticker
    sk_rect(cr, x + 380, y + 40, x + 620, y + 110, 3, sid=71720, fill=(0.98, 0.85, 0.2))
    draw_text(cr, "DO NOT TOUCH", x + 500, y + 75, 30, color=(30, 30, 30))

def poster(cr, x, y):
    sk_rect(cr, x - 200, y - 260, x + 200, y + 260, 5, sid=71730, fill=(0.10, 0.12, 0.22))
    for k in range(14):
        rr = random.Random(k)
        cr.arc(x + rr.uniform(-170, 170), y + rr.uniform(-230, 60), 4, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 0.9); cr.fill()
    sk_ell(cr, x, y - 60, 130, 26, 4, sid=71731, fill=(0.7, 0.72, 0.78))
    sk_ell(cr, x, y - 82, 50, 26, 3, sid=71732, fill=(0.72, 0.93, 0.78))
    cr.move_to(x - 30, y - 40); cr.line_to(x + 30, y - 40); cr.line_to(x + 90, y + 110); cr.line_to(x - 90, y + 110); cr.close_path()
    cr.set_source_rgba(0.8, 1.0, 0.7, 0.35); cr.fill()
    draw_text(cr, "I WANT TO", x, y + 160, 50, color=(250, 250, 250))
    draw_text(cr, "BELIEVE", x, y + 215, 58, color=(250, 250, 250))

def big_doors(cr, t):
    top = FLOOR_Y - 1550
    op = ramp(t, DOORS0, DOORS1, "smooth")
    # what's behind: the night
    cr.rectangle(BD0, top, BD1 - BD0, WALL_B - top); cr.set_source_rgb(*SKY); cr.fill()
    cr.save(); cr.rectangle(BD0, top, BD1 - BD0, WALL_B - top); cr.clip()
    stars(cr, BD0, BD1, top, WALL_B - 200, seed=11)
    cr.rectangle(BD0, WALL_B - 200, BD1 - BD0, 200); cr.set_source_rgb(0.16, 0.13, 0.24); cr.fill()
    cr.restore()
    half = (BD1 - BD0) / 2
    w = half * (1 - 0.92 * op)
    for side in (0, 1):
        a0 = BD0 if side == 0 else BD1 - w
        sk_rect(cr, a0, top, a0 + w, WALL_B, 6, sid=71740 + side, fill=(0.40, 0.42, 0.47), amp=0.3)
        k = a0 + 60
        while k < a0 + w - 20:
            cr.move_to(k, top + 20); cr.line_to(k, WALL_B - 20); k += 80
        cr.set_source_rgba(0.25, 0.27, 0.3, 0.7); cr.set_line_width(4); cr.stroke()
    # the INTRUDER sign over the doors
    on = alarm_k(t) > 0 and int((t - ALARM) * 4) % 2 == 0
    sk_rect(cr, (BD0 + BD1) / 2 - 300, top - 170, (BD0 + BD1) / 2 + 300, top - 40, 5, sid=71745,
            fill=(0.95, 0.2, 0.2) if on else (0.25, 0.08, 0.08))
    draw_text(cr, "INTRUDER" if alarm_k(t) > 0 else "EXIT", (BD0 + BD1) / 2, top - 105, 80,
              color=(255, 240, 240) if on else (120, 60, 60))

def beacon(cr, t, x, y):
    sk_rect(cr, x - 50, y, x + 50, y + 40, 4, sid=71750, fill=(0.3, 0.3, 0.33))
    a = alarm_k(t)
    cr.save(); cr.translate(x, y); cr.scale(1, 0.9); cr.arc(0, 0, 55, math.pi, 2 * math.pi); cr.restore()
    cr.set_source_rgb(*((1.0, 0.2, 0.2) if a else (0.5, 0.2, 0.2))); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
    if a:
        ang = (t - ALARM) * 7
        for d in (0, math.pi):
            cr.move_to(x, y - 25)
            cr.line_to(x + 1400 * math.cos(ang + d - 0.15), y - 25 + 500 * math.sin(ang + d - 0.15))
            cr.line_to(x + 1400 * math.cos(ang + d + 0.15), y - 25 + 500 * math.sin(ang + d + 0.15))
            cr.close_path(); cr.set_source_rgba(1.0, 0.2, 0.2, 0.18); cr.fill()

def hangar_in(cr, t):
    vx0, vy0, vx1, vy1 = vis(cr)
    ceil_ = FLOOR_Y - 2700
    cr.rectangle(vx0, vy0, vx1 - vx0, WALL_B - vy0); cr.set_source_rgb(0.50, 0.53, 0.58); cr.fill()
    k0 = int(math.floor(vx0 / 90)); k1 = int(math.ceil(vx1 / 90))
    for k in range(k0, k1 + 1):
        cr.move_to(k * 90, vy0); cr.line_to(k * 90, WALL_B)
    cr.set_source_rgba(0.38, 0.40, 0.45, 0.6); cr.set_line_width(4); cr.stroke()
    # roof trusses
    cr.rectangle(vx0, vy0, vx1 - vx0, ceil_ - vy0); cr.set_source_rgb(0.22, 0.23, 0.27); cr.fill()
    k0 = int(math.floor(vx0 / 500)); k1 = int(math.ceil(vx1 / 500))
    for k in range(k0, k1 + 1):
        x = k * 500
        cr.move_to(x, ceil_); cr.line_to(x + 250, ceil_ + 220); cr.line_to(x + 500, ceil_)
    cr.move_to(vx0, ceil_ + 220); cr.line_to(vx1, ceil_ + 220)
    cr.set_source_rgb(0.25, 0.26, 0.3); cr.set_line_width(12); cr.stroke()
    for k in range(k0, k1 + 1):                                  # hanging lamps
        x = k * 500 + 250
        sketch_line(cr, [(x, ceil_ + 220), (x, ceil_ + 420)], 4, sid=71760, amp=0.1, color=(0.2, 0.2, 0.22))
        cr.move_to(x - 70, ceil_ + 470); cr.line_to(x - 30, ceil_ + 420); cr.line_to(x + 30, ceil_ + 420); cr.line_to(x + 70, ceil_ + 470)
        cr.close_path(); cr.set_source_rgb(0.2, 0.2, 0.22); cr.fill()
        cr.move_to(x - 70, ceil_ + 470); cr.line_to(x + 70, ceil_ + 470); cr.line_to(x + 350, WALL_B); cr.line_to(x - 350, WALL_B); cr.close_path()
        cr.set_source_rgba(1.0, 0.97, 0.85, 0.07); cr.fill()
    draw_text(cr, "18", IG + 1250, FLOOR_Y - 1900, 380, color=(235, 200, 60))
    poster(cr, IG - 50, FLOOR_Y - 1450)
    big_doors(cr, t)
    beacon(cr, t, IG + 1450, FLOOR_Y - 2250)
    # floor
    cr.rectangle(vx0, WALL_B, vx1 - vx0, vy1 - WALL_B); cr.set_source_rgb(0.62, 0.62, 0.60); cr.fill()
    sketch_line(cr, [(vx0, WALL_B), (vx1, WALL_B)], 5, sid=71770, amp=0.3)
    k0 = int(math.floor(vx0 / 160)); k1 = int(math.ceil(vx1 / 160))
    for k in range(k0, k1 + 1):                                   # hazard stripe on the floor
        x = k * 160
        cr.move_to(x, FLOOR_Y + 120); cr.line_to(x + 80, FLOOR_Y + 120); cr.line_to(x + 50, FLOOR_Y + 170); cr.line_to(x - 30, FLOOR_Y + 170)
        cr.close_path(); cr.set_source_rgb(0.95, 0.80, 0.15); cr.fill()
    saucer(cr, t)
    draw_crates(cr, t)
    # the guard heap is in front of the back, behind the aliens
    # (guards are drawn in the prop layer)

def world(cr, t):
    if on_stage(t):
        E70.stage(cr, TF70)
    elif in_desert(t):
        desert(cr, t)
    else:
        hangar_in(cr, t)

# ================================================================ HIM: wrapper (sinking / tunnel / box / held things)
def sink_px(t):
    if SINK0 <= t < TUN0: return 1150 * ramp(t, SINK0, SINK1, "inn")
    if TUN0 <= t < RISE0: return 1150
    if RISE0 <= t < RISE1 + 0.05: return 1150 * (1 - ramp(t, RISE0, RISE1, "out"))
    return 0.0
def tunnelling(t): return TUN0 <= t < RISE0
def boxed(t): return BOX_ON <= t < BOX_OFF

def draw_guy_w(cr, t, p, bl):
    if on_stage(t):
        _DG(cr, t, p, bl); attached(cr, t, p); return
    if tunnelling(t):
        return
    sk = sink_px(t)
    cr.save()
    if sk > 0.5:
        hx = p["hip"][0]
        cr.rectangle(hx - 900, FLOOR_Y - 4000, 1800, 4000 + 8); cr.clip()
        cr.translate(0, sk)
    _DG(cr, t, p, bl)
    attached(cr, t, p)
    cr.restore()
    if BOX_ON - 0.2 <= t < BOX_OFF + 0.6:
        draw_box(cr, t, p)
L.draw_guy = draw_guy_w

def attached(cr, t, p):
    E63.draw_tag(cr, p, written=1.0); E66.draw_bracelet(cr, p)
    if t >= BADGE:
        nk = p["neck"]
        bx, by = nk[0] + 30, nk[1] + 120
        s = back_out(min(1.0, (t - BADGE) / 0.2), 2.0) if t < BADGE + 0.2 else 1.0
        cr.save(); cr.translate(bx, by); cr.scale(max(0.05, s), max(0.05, s))
        sk_rect(cr, -46, -30, 46, 30, 3, sid=71800, fill=WHITE)
        draw_text(cr, "STAFF", 0, 0, 24, color=(30, 30, 40))
        cr.restore()
    if POP_SH <= t < SINK1 + 0.1:
        draw_shovel(cr, t, p)
    if POP_PH <= t < PH_AWAY:
        draw_phone(cr, t, p)
    if MOP_GIVE <= t < CUT_ASK - FR:
        draw_mop_held(cr, t, p)

def draw_shovel(cr, t, p):
    a, b = p["rhand"], p["lhand"]
    dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy) or 1
    ux, uy = dx / ln, dy / ln
    top = (b[0] + ux * 60, b[1] + uy * 60); bot = (a[0] - ux * 300, a[1] - uy * 300)
    if t < POP_SH + 0.2:
        s = back_out(min(1.0, (t - POP_SH) / 0.2), 2.0)
        top = lerp(a, top, s); bot = lerp(a, bot, s)
    sketch_line(cr, [top, bot], 10, sid=71810, amp=0.2, color=(0.55, 0.40, 0.25))
    ang = math.atan2(bot[1] - top[1], bot[0] - top[0])
    cr.save(); cr.translate(*bot); cr.rotate(ang - math.pi / 2)
    sk_poly(cr, [(-45, -10), (45, -10), (40, 70), (0, 100), (-40, 70)], 4, sid=71811, fill=(0.6, 0.62, 0.66))
    cr.restore()

def draw_phone(cr, t, p):
    hx, hy = p["rhand"]
    s = back_out(min(1.0, (t - POP_PH) / 0.2), 2.0) if t < POP_PH + 0.2 else 1.0
    if t >= PH_AWAY - 0.15: s *= 1 - ramp(t, PH_AWAY - 0.15, PH_AWAY)
    cr.save(); cr.translate(hx, hy - 50); cr.scale(max(0.05, s), max(0.05, s))
    sk_rect(cr, -36, -66, 36, 66, 4, sid=71820, fill=(0.15, 0.15, 0.18))
    cr.rectangle(-28, -56, 56, 104); cr.set_source_rgb(0.3, 0.5, 0.8); cr.fill()
    cr.restore()

def draw_mop_held(cr, t, p):
    hx, hy = p["rhand"]
    if MOP0 <= t < MOP1 or asking(t):
        foot = (hx + 30 + (0 if not (MOP0 <= t < MOP1) else 0), FLOOR_Y - 10)
    else:
        foot = (hx + 40, FLOOR_Y - 10)
    top = (hx - (foot[0] - hx) * 0.35, hy - 180)
    sketch_line(cr, [top, foot], 11, sid=71830, amp=0.2, color=(0.55, 0.40, 0.25))
    for k in range(10):
        sketch_line(cr, [foot, (foot[0] - 80 + k * 18, FLOOR_Y + 20)], 8, sid=71831 + k, amp=0.3, color=(0.97, 0.95, 0.86))

def draw_box(cr, t, p):
    hx = p["hip"][0]
    if t < BOX_ON:
        return
    if t < BOX_LAND:                                 # it drops over him from above
        u = ramp(t, BOX_ON, BOX_LAND, "inn"); y_off = -900 * (1 - u)
        cx, rot = hx, 0.0
    elif t < BOX_OFF:
        y_off = 0.0; cx = hx; rot = 0.0
    else:                                            # he throws it off: up and back, off screen
        u = (t - BOX_OFF) / 0.6
        cx = hx - 1400 * u; y_off = -1600 * u + 900 * u * u; rot = -4 * u
    w, h = 460, 860
    bot = FLOOR_Y - 45 + y_off
    cr.save(); cr.translate(cx, bot - h / 2); cr.rotate(rot)
    sk_rect(cr, -w / 2, -h / 2, w / 2, h / 2, 6, sid=71840, fill=CARD)
    sk_poly(cr, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2 + 50, -h / 2 - 70), (-w / 2 + 50, -h / 2 - 70)], 5, sid=71841, fill=CARD_D)
    cr.rectangle(-20, -h / 2, 40, h); cr.set_source_rgba(0.85, 0.75, 0.55, 0.9); cr.fill()
    draw_text(cr, "THIS SIDE UP", 0, -h / 2 + 90, 40, color=(70, 45, 20))
    draw_text(cr, "↑ ↑", 0, -h / 2 + 150, 50, color=(70, 45, 20))
    draw_text(cr, "FRAGILE", 0, h / 2 - 120, 50, color=(180, 40, 30))
    cr.restore()
    if BOX_LAND <= t < BOX_LAND + 0.3:
        smoke(cr, hx - 260, FLOOR_Y - 20, 90, a=1 - ramp(t, BOX_LAND, BOX_LAND + 0.3))
        smoke(cr, hx + 260, FLOOR_Y - 20, 90, a=1 - ramp(t, BOX_LAND, BOX_LAND + 0.3))

# ---------------------------------------------------------------- digging at his hip (no pocket)
HIP = (588, 1092)
DIGS = [(DIG_SH, POP_SH), (DIG_BX, POP_BX), (DIG_PH, POP_PH)]
def dig_hook(t, p):
    ox = p["hip"][0] - 540
    for d, pp in DIGS:
        if d <= t < pp:
            u = ramp(t, d, d + 0.2); dig = ramp(t, d + 0.2, d + 0.25) * (1 - ramp(t, pp - 0.1, pp))
            p["rhand"] = lerp(p["rhand"], (HIP[0] + ox + 14 * math.sin(t * 24) * dig, HIP[1] + 6 * math.sin(t * 31) * dig), u)
            p["rhand_t"] = "mitt"
    # the phone goes back to his hip
    if PH_AWAY - 0.35 <= t < PH_AWAY + 0.1:
        u = ramp(t, PH_AWAY - 0.35, PH_AWAY - 0.15) * (1 - ramp(t, PH_AWAY, PH_AWAY + 0.1))
        p["rhand"] = lerp(p["rhand"], (HIP[0] + ox, HIP[1]), u)
    return p

def shovel_hook(t, p):
    if DIG0 <= t < SINK1 + 0.1:
        k = (t - DIG0) * 3.2
        u = 0.5 + 0.5 * math.sin(k * 2 * math.pi)
        up, dn = L.POSES["dig_up"], L.POSES["dig_dn"]
        ox = p["hip"][0] - 540
        for j in ("lelb", "lhand", "relb", "rhand"):
            a, b = up[j], dn[j]
            p[j] = (lerp(a[0], b[0], u) + ox, lerp(a[1], b[1], u) + (p["hip"][1] - 1118))
        p["lhand_t"] = p["rhand_t"] = "grip"
    return p

def mop_hook(t, p):
    if MOP0 <= t < MOP1:
        u = 0.5 - 0.5 * math.cos((t - MOP0) / (MOP1 - MOP0) * 2 * math.pi)
        ox = p["hip"][0] - 540
        p["rhand"] = (lerp(600, 760, u) + ox, 1040); p["relb"] = (lerp(620, 700, u) + ox, 970)
    return p

def dirt_fx(cr, t, p):
    """clods flying over his shoulder while digging."""
    if not (DIG0 <= t < SINK1 + 0.3): return
    rr = random.Random(5)
    for k in range(18):
        t0 = DIG0 + k * 0.08
        u = (t - t0) / 0.6
        if 0 <= u < 1:
            x = HOLE1 - 40 - 380 * u - rr.uniform(0, 80); y = FLOOR_Y - 20 - 600 * 4 * u * (1 - u) * rr.uniform(0.7, 1.1)
            cr.arc(x, y, rr.uniform(14, 26), 0, 2 * math.pi); cr.set_source_rgb(*DIRT); cr.fill()

def tunnel_fx(cr, t):
    if not (TUN0 - 0.05 <= t < RISE0 + 0.05): return
    x = tun_x(t)
    # curl height above ground (sinks when the light catches it)
    h = 1.0
    if CSINK0 <= t < CRISE + 0.2:
        h = 1.0 - ramp(t, CSINK0, CSINK1) + ramp(t, CRISE, CRISE + 0.2)
    # the mound
    sk_ell(cr, x, FLOOR_Y, 130, 40, 4, sid=71850, fill=DIRT)
    cr.save(); cr.rectangle(x - 300, FLOOR_Y - 600, 600, 600 - 5); cr.clip()
    wob_ = 0.1 * math.sin(t * 9) if (t < TUN_STOP or t > TUN_GO) else 0.0
    cr.translate(x, FLOOR_Y - 22 + 150 * (1 - h)); cr.rotate(wob_)
    curl_path(cr, 0, 0, 2.3)
    cr.restore()
    moving = (TUN0 <= t < TUN_STOP) or (TUN_GO <= t < TUN1)
    if moving:
        rr = random.Random(int(t * 12))
        for k in range(4):
            cr.arc(x - 90 - rr.uniform(0, 90), FLOOR_Y - rr.uniform(10, 70), rr.uniform(8, 16), 0, 2 * math.pi)
            cr.set_source_rgb(*DIRT); cr.fill()

def rise_fx(cr, t):
    if RISE0 <= t < RISE0 + 0.6:
        u = (t - RISE0) / 0.6
        rr = random.Random(9)
        for k in range(14):
            a = -math.pi / 2 + rr.uniform(-1.1, 1.1); v = rr.uniform(500, 900)
            x = POP_X + math.cos(a) * v * u; y = FLOOR_Y - 60 + math.sin(a) * v * u + 1400 * u * u
            if y < FLOOR_Y + 10:
                cr.arc(x, y, rr.uniform(14, 26), 0, 2 * math.pi); cr.set_source_rgb(*DIRT); cr.fill()
        smoke(cr, POP_X, FLOOR_Y - 40, 180 * (0.6 + u), a=1 - u, dark=0.3)

# ================================================================ front layer
def front_props(cr, t, p, ly):
    if ly == "back":
        if in_desert(t) and G_IN - 0.5 <= t < G_GONE:
            draw_guard(cr, t, G1, tgt=None, sid=1)          # behind the box
        return
    if on_stage(t):
        E70.audience(cr, TF70)
        return
    if in_desert(t):
        dirt_fx(cr, t, p)
        tunnel_fx(cr, t)
        rise_fx(cr, t)
        burst_at(cr, t, POP_SH, p["rhand"][0], p["rhand"][1] - 40)
        burst_at(cr, t, POP_BX, p["rhand"][0], p["rhand"][1] - 40)
        if G_IN - 0.5 <= t < G_GONE:
            tgt = None
            if LIGHT0 <= t < LIGHT1: tgt = (p["hip"][0], FLOOR_Y - 450)
            elif t < LOOKBACK: tgt = None
            gp, gx = G1.pose_at(t)
            if tgt is not None:
                flashlight(cr, gp, "lhand" if gp.get("lhand_t") == "grip" else "rhand", tgt)
            symbol(cr, t, ALERT, ALERT + 0.9, gp["head"][0], gp["head"][1] - 250, "!")
            symbol(cr, t, QMARK, QMARK + 0.8, gp["head"][0], gp["head"][1] - 250, "?", col=(240, 240, 240))
        if DOOR_OPEN <= t:
            cr.save(); cr.rectangle(DOOR_X - 110, FLOOR_Y - 600, 220, 600 + 40); cr.clip()
            draw_janitor(cr, t)
            cr.restore()
        return
    # inside
    if not asking(t):
        draw_floor_aliens(cr, t)
        if t < JAN_BACK0:
            draw_janitor(cr, t)
        for i, N in enumerate(GIN):
            if t < DOORS0 + 0.3: continue
            spin = 1.0 if SPIN0 <= t < HEAP else 0.0
            tgt = (p["head"][0], p["head"][1] + 150) if BEAMS <= t < SPIN0 else None
            gp = draw_guard(cr, t, N, tgt=tgt, spin=spin, sid=i * 1.7)
            if i == 1:
                symbol(cr, t, G_EX, G_FLOP - 0.05, gp["head"][0] + 40, gp["head"][1] - 230, "!")
            if SPIN0 + 0.05 <= t < SPIN0 + 1.6:             # caps flying off
                u = (t - SPIN0 - 0.05) / 1.55
                cx_ = GUARD_IN[i] + (i - 1) * 500 * u; cy_ = FLOOR_Y - 980 - 1400 * u + 1900 * u * u
                cr.save(); cr.translate(cx_, cy_); cr.rotate(u * 9 + i)
                sk_poly(cr, [(-R, 0), (-R * 0.8, -R * 0.6), (R * 0.6, -R * 0.6), (R, 0), (R * 1.5, 10)], 5, sid=71860 + i, fill=NAVY)
                cr.restore()
        if JAN_BACK0 <= t < CUT_ASK:
            draw_janitor(cr, t)
        if DUST0 <= t < DUST0 + 0.8:
            u = (t - DUST0) / 0.8
            for k, gx in enumerate(GUARD_IN):
                smoke(cr, gx + 60 * math.sin(k * 2), FLOOR_Y - 250 - 80 * u, 360 * (0.7 + 0.5 * u), a=1 - u ** 2)
        if FLASH <= t < FLASH + 0.12:
            pass
    else:
        # the ask: the mop leaning on the saucer leg
        lx = HXA + 420
        sketch_line(cr, [(lx, FLOOR_Y - 10), (lx + 120, FLOOR_Y - 560)], 8, sid=71870, amp=0.2, color=(0.55, 0.40, 0.25))
        for k in range(8):
            sketch_line(cr, [(lx, FLOOR_Y - 10), (lx - 50 + k * 14, FLOOR_Y + 15)], 6, sid=71871 + k, amp=0.3, color=(0.97, 0.95, 0.86))

def alarm_overlay(cr, t):
    if alarm_k(t) > 0 and not asking(t):
        a = 0.10 + 0.10 * (0.5 + 0.5 * math.sin((t - ALARM) * 8))
        cr.set_source_rgba(1.0, 0.1, 0.1, a); cr.paint()

# ================================================================ HIM
S = M.Scene(start_body="stand", start_face="deadpan", x0=HX70 - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He sneaks into Area 51", "1", t0=0.3)
CAM0 = cam(HX70 - 60, 0.8)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0
S.background(world)
S.hook(dig_hook); S.hook(shovel_hook); S.hook(mop_hook)
S.prop(front_props)
S.overlays.insert(0, alarm_overlay)

# ---------------------------------------------------------------- A: the stage
S.read_card(T_READ, react="deadpan", lines=1, dur=1.0, face="deadpan")
S.set(LOOKR, "stand", "deadpan", dur=0.15, look=(1.0, 0.0), lid=0.4)
S.set(LOOKR + 0.12, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.4)
S.run_to(RUN0, HX70 + 650 - 540, RUN_D)
S.camera(RUN0 + 0.1, *cam(HX70 + 500, 0.8), RUN_D, "inn")
S.sfx(RUN0, "whoosh", 0.05, dur=0.6)

# ---------------------------------------------------------------- B: the desert
S.cut(CUT1 - FR, cam=cam(FX - 2200, 0.62), x=FX - 2350 - 540)
S.set(CUT1 - FR, "naruto", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.45, run=1.0)
S.set(CUT1 + 0.04, "naruto", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.45, run=1.0)
S.xkeys.append((CUT1, HX1 - 540, SKID - CUT1, "linear")); S.x = HX1 - 540
S.camera(CUT1, *cam(HX1 + 100, 0.62), SKID - CUT1 + 0.1, "linear")
S.sfx(CUT1 + 0.1, "wind", 0.06, dur=3.0)
S.set(SKID - 0.1, "stand", "deadpan", run=0.0, lean=-0.14, dur=0.12, ease="snap", turn=0.6, look=(1.0, 0.0), lid=0.4)
S.set(SKID + 0.15, "stand", "deadpan", lean=0.0, dur=0.3, ease="back", turn=0.6, look=(1.0, 0.0), lid=0.4)
S.sfx(SKID - 0.15, "skid", 0.07, dur=0.35)
S.set(READ_S, "stand", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, -0.6), lid=0.35)
S.set(READ_S + 0.5, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-0.8, -0.3), lid=0.4)
S.camera(READ_S - 0.2, *cam(AS_X + 300, 0.58, up=60), 0.6, "smooth")
S.set(LOOK_US1, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.55)
# the searchlight
S.camera(SL_GO, *cam(FX - 250, 0.5, up=80), 0.9, "smooth")
S.set(NOTICE, "stand", "deadpan", dur=0.15, turn=0.5, look=(1.0, -0.2), lid=0.1, eyescale=1.08)
S.set(DROP, "lie_back", "deadpan", dur=0.12, ease="snap", nowalk=1.0, look=(0.8, 0.0), lid=0.2)
S.sfx(DROP + 0.1, "thud", 0.08)
S.set(FEET, "lie_back", "deadpan", dur=0.25, nowalk=1.0, look=(1.0, 0.2), lid=0.15, eyescale=1.08,
      lknee=(800, 1300), rknee=(830, 1320), lfoot=(870, 1440), rfoot=(900, 1460))
S.set(SPOT_OUT + 0.2, "lie_back", "deadpan", dur=0.3, nowalk=1.0, look=(0.0, 0.0), lid=0.45,
      lknee=(800, 1300), rknee=(830, 1320), lfoot=(870, 1440), rfoot=(900, 1460))
hb = SL_GO + 0.5
while hb < SPOT_OUT + 0.2:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.16, "thud", 0.035); hb += 0.55
S.cut(GETUP - FR)
S.set(GETUP - FR, "stand", "deadpan", dur=0.0, nowalk=0.0, look=(0.0, 0.0), lid=0.5)
S.camera(GETUP, *cam(HX1 + 80, 0.62, up=20), 0.5, "smooth")
# the shovel
S.set(DIG_SH, "stand", "deadpan", dur=0.25, look=(0.4, 0.8), tilt=0.05, lid=0.45)
S.sfx(DIG_SH + 0.15, "rummage", 0.05, dur=0.4); S.sfx(POP_SH, "pop", 0.07)
S.set(POP_SH, "dig_up", "deadpan", dur=0.15, ease="back", look=(0.3, 0.6), lid=0.45)
S.set(DIG0, "dig_up", "deadpan", dur=0.2, look=(0.2, 0.9), lid=0.45, nowalk=1.0)
for k in range(5):
    S.sfx(DIG0 + 0.15 + k * 0.31, "tap", 0.05)
S.set(SINK0 + 0.3, "dig_up", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.5, nowalk=1.0)
S.camera(SINK0, *cam(HX1 + 200, 0.62, up=-80), 0.8, "smooth")
# the tunnel
S.set(TUN0, "stand", "deadpan", dur=0.0, nowalk=1.0)
S.xkeys.append((TUN0, FX + 850 - 540, TUN_STOP - TUN0, "linear")); S.x = FX + 850 - 540
S.camera(TUN0, *cam(FX + 650, 0.55, up=-40), TUN_STOP - TUN0 + 0.1, "smooth")
S.sfx(TUN0, "rummage", 0.04, dur=1.2)
S.sfx(CATCH, "clack", 0.06)
hb = CATCH + 0.1
while hb < CLEAVE:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.16, "thud", 0.035); hb += 0.5
S.xkeys.append((TUN_GO, POP_X - 540, TUN1 - TUN_GO, "linear")); S.x = POP_X - 540
S.camera(TUN_GO, *cam(POP_X + 100, 0.55, up=-40), TUN1 - TUN_GO + 0.2, "smooth")
S.sfx(TUN_GO, "rummage", 0.04, dur=1.0)
S.set(RISE0 - FR, "stand", "deadpan", dur=0.0, nowalk=1.0, look=(0.0, -0.3), lid=0.3)
S.sfx(RISE0, "poof", 0.08)
S.set(RISE1 + 0.05, "stand", "deadpan", dur=0.2, nowalk=0.0, look=(0.0, 0.0), lid=0.45)
# the guard + the box
S.camera(RISE1, *cam(POP_X + 150, 0.52, up=60), 0.8, "smooth")
S.set(SEE_G, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.2, eyescale=1.06)
S.set(DIG_BX, "stand", "deadpan", dur=0.2, turn=0.3, look=(0.4, 0.8), tilt=0.05, lid=0.4)
S.sfx(DIG_BX + 0.1, "rummage", 0.05, dur=0.35); S.sfx(POP_BX, "pop", 0.07)
S.set(BOX_ON - 0.05, "crouch", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(BOX_LAND, "thud", 0.07)
S.sfx(ALERT, "ding", 0.09)
for (a, b) in (SC1, SC2):
    S.set(a, "crouch", "deadpan", dur=0.05, sneak=1.0, look=(0.0, 0.0), lid=0.4)
for (a, b), x in ((SC1, BOX2), (SC2, BOX3)):
    S.xkeys.append((a, x - 540, b - a, "smooth"))
    S.sfx(a + 0.05, "tiptoe", 0.05); S.sfx(a + 0.2, "tiptoe", 0.05)
S.x = BOX3 - 540
S.camera(LOOKBACK, *cam(FX + 2200, 0.5, up=60), 0.6, "smooth")
S.sfx(BACK1, "tok", 0.05); S.sfx(BACK2, "tok", 0.05)
S.set(BOX_OFF, "stand", "deadpan", dur=0.15, ease="back", sneak=0.0, look=(-0.6, -0.5), lid=0.4, turn=0.0)
S.sfx(BOX_OFF, "whoosh", 0.05, dur=0.4)
S.camera(BOX_OFF, *cam(DOOR_X - 150, 0.62, up=20), 0.6, "smooth")
S.set(KNOB, "knob", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.45)
S.sfx(DOOR_OPEN, "squeak", 0.05)
S.set(DOOR_OPEN + 0.1, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.3), lid=0.2, eyescale=1.04)
S.camera(DOOR_OPEN + 0.2, *cam(DOOR_X - 130, 0.78, up=-40), 0.6, "smooth")
S.set(TWITCH, "stand", "deadpan", dur=0.1, turn=0.6, look=(1.0, 0.3), lid=0.3, twitch=1.0)
S.set(TWITCH + 0.4, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.3), lid=0.35, twitch=0.0)
S.set(AL_L + 0.1, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.3), lid=0.4)
S.set(WALK_IN - 0.15, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.2), lid=0.45)
S.xkeys.append((WALK_IN, DOOR_X - 60 - 540, CUT_IN - WALK_IN, "linear")); S.x = DOOR_X - 60 - 540
S.set(WALK_IN, sneak=1.0, dur=0.1, clear=False)

# ---------------------------------------------------------------- C: inside Hangar 18
S.cut(CUT_IN - FR, cam=cam(IG - 120, 0.75), x=IG - 540)
S.set(CUT_IN - FR, "stand", "deadpan", dur=0.0, sneak=0.0, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.set(LOOK_S, "stand", "deadpan", dur=0.3, turn=0.5, look=(0.7, -1.0), lid=0.1, eyescale=1.05)
S.camera(LOOK_S, *cam(IG + 450, 0.44, up=200), 1.3, "smooth")
S.sfx(LOOK_S + 0.1, "twinkle", 0.04)
S.set(LOOK_A, "stand", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, 0.3), lid=0.4)
S.set(LOOK_US2, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.55)
S.camera(LOOK_A, *cam(IG - 50, 0.6, up=80), 0.8, "smooth")
S.set(DIG_PH, "stand", "deadpan", dur=0.2, look=(0.4, 0.8), tilt=0.05, lid=0.45)
S.sfx(DIG_PH + 0.1, "rummage", 0.05, dur=0.35); S.sfx(POP_PH, "pop", 0.06)
S.set(SELFIE, "selfie", "deadpan", dur=0.25, turn=0.2, look=(0.5, -0.9), lid=0.4, tilt=-0.05)
S.set(FLASH - 0.05, "selfie", "deadpan", dur=0.05, turn=0.2, look=(0.5, -0.9), lid=0.4, tilt=-0.05)
S.sfx(FLASH, "clack", 0.1)
S.flash(FLASH, 0.35)
S.set(FLASH + 0.1, "selfie", "deadpan", dur=0.08, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.0, eyescale=0.9)
S.set(ALARM + 0.2, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.3), lid=0.1, eyescale=1.05)
S.camera(ALARM + 0.1, *cam(IG + 1150, 0.38, up=100), 0.9, "smooth")
S.sfx(DOORS0, "rummage", 0.06, dur=0.8)
hb = BEAMS
while hb < JAN_N + 0.4:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.16, "thud", 0.035); hb += 0.5
S.set(BEAMS + 0.2, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.0, eyescale=0.92, sweat=0.4)
S.set(PH_AWAY - 0.1, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.2, sweat=0.4)
for (cx, yb, lab, k, tp) in CRATES:
    S.sfx(tp, "pop", 0.035)
S.set(LOOK_C, "stand", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, -0.3), lid=0.2, sweat=0.4)
S.camera(CRATES0, *cam(IG - 620, 0.5, up=60), 0.8, "smooth")
S.set(LOOK_AL, "stand", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, 0.0), lid=0.4)
S.set(LOOK_US3, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.55)
S.sfx(ALL_N, "poof", 0.06)
S.set(HIS_N, "naruto", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.45)
S.sfx(HIS_N, "whoosh", 0.04, dur=0.3)
S.camera(HIS_N + 0.1, *cam(IG + 200, 0.42, up=80), 0.6, "smooth")
# the stampede
S.set(HIM_RUN, "naruto", "deadpan", dur=0.1, run=1.0, turn=0.6, look=(1.0, 0.0), lid=0.45)
S.xkeys.append((HIM_RUN, STOP_IN - 540, HIM_STOP - HIM_RUN, "linear")); S.x = STOP_IN - 540
S.camera(HIM_RUN + 0.2, *cam(IG + 1700, 0.42, up=80), 1.4, "smooth")
rr = random.Random(3)
for k in range(30):
    S.sfx(STAMP + k * 0.08 + rr.uniform(0, 0.04), "step", 0.05)
S.sfx(STAMP, "wind", 0.05, dur=2.5)
for k in range(5):
    S.sfx(SPIN0 + k * 0.16, "whoosh", 0.05, dur=0.3)
S.sfx(DUST0, "poof", 0.1); S.sfx(HEAP, "thud", 0.08)
S.shake(SPIN0, 0.6, 10)
S.set(HIM_STOP - 0.08, "stand", "deadpan", dur=0.12, ease="snap", run=0.0, lean=-0.14, turn=0.6, look=(1.0, 0.0), lid=0.4)
S.set(HIM_STOP + 0.15, "stand", "deadpan", lean=0.0, dur=0.3, ease="back", turn=0.6, look=(1.0, 0.0), lid=0.4)
S.sfx(HIM_STOP - 0.1, "skid", 0.06, dur=0.3)
S.set(LOOK_OUT, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.1), lid=0.4)
S.set(LOOK_IN, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.5)
S.camera(LOOK_OUT, *cam(STOP_IN + 200, 0.55, up=40), 0.8, "smooth")
S.set(JAN_BACK1 - 0.1, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.6), lid=0.4)
S.set(MOP_GIVE, "hold_mop", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.6), lid=0.45)
S.set(BADGE + 0.1, "hold_mop", "deadpan", dur=0.2, turn=0.3, look=(0.2, 1.0), lid=0.3)
S.sfx(BADGE, "tok", 0.05); S.sfx(PAT, "pat", 0.05)
S.set(JAN_OFF0 + 0.1, "hold_mop", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.45)
S.sfx(JAN_OFF0, "whoosh", 0.04, dur=0.3)
S.set(LOOK_MOP, "hold_mop", "deadpan", dur=0.3, turn=0.2, look=(0.5, -0.2), lid=0.4)
S.set(LOOK_US4, "hold_mop", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.55)
S.camera(LOOK_US4 - 0.2, *cam(STOP_IN + 250, 0.62, up=40), 0.8, "smooth")
S.sfx(MOP0 + 0.1, "zip_down", 0.03); S.sfx(MOP0 + 0.55, "zip", 0.03)
S.sfx(G_EX, "ding", 0.08); S.sfx(G_FLOP + 0.08, "thud", 0.05)
S.set(G_EX + 0.15, "hold_mop", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.5), lid=0.45)
S.set(G_FLOP + 0.15, "hold_mop", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.55)

# ---------------------------------------------------------------- the ask (inside Hangar 18, under the saucer)
S.cut(CUT_ASK - FR, cam=cam(HXA - 60, 0.8), x=HXA - 540)
S.set(CUT_ASK - FR, "stand", "deadpan", dur=0.0, nowalk=0.0, run=0.0, turn=0.0)
S.x = HXA - 540
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HXA - 40, 0.86), 2.0)

S.blink(1.2, 5.0, 9.3, 16.4, 22.4, 26.2, 28.9, 32.0, 36.5, 40.3, 44.0, 48.5, 54.0)
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

# ================================================================ extra audio: siren + the '!' sting
SR = L.SR
def _t(d): return np.arange(int(d * SR)) / SR
def put(buf, sig, t0, g):
    i = int(t0 * SR)
    if i < 0 or i >= len(buf): return
    m = min(len(sig), len(buf) - i); buf[i:i + m] += sig[:m] * g
def siren(d):
    tt = _t(d)
    f = 650 + 350 * (0.5 - 0.5 * np.cos(2 * np.pi * tt / 1.1))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + 0.2 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    env = np.clip(tt / 0.2, 0, 1) * np.clip((d - tt) / 0.4, 0, 1)
    return (s * env).astype(np.float32)
def sting():
    tt = _t(0.35)
    f = np.where(tt < 0.06, 700 + 900 * tt / 0.06, 1600)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-np.maximum(0, tt - 0.06) / 0.12) * 0.7).astype(np.float32)
def extra_audio(n):
    buf = np.zeros(n, np.float32)
    put(buf, siren(ALARM_OFF - ALARM), ALARM, 0.05)
    for t0 in (ALERT, G_EX):
        put(buf, sting(), t0, 0.12)
    return buf

def _soften_plus(x):
    return _SOFT(x) + extra_audio(len(x))
L._soften = _soften_plus

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build(T_END)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day071.mp4", T_END)

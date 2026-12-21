"""Day 60: TikTok @parrothaircut: "He listens to music". See BEATS.md.
THE OFFICE (day 59): he reads the card, runs out right. CUT: a night street outside a record shop. Earbuds -> a bass car
rolls in and drowns him out -> headphones -> the car's trunk of subwoofers -> a boombox over his head -> the car hops ->
he digs deeper: a concert speaker stack drops from the sky. Silence. Knob to 11. The car tries to flee. PLAY: the bass
drop blows the car down the street. The fuse blows. The pigeon walks in wearing his blown-off headphones, bobbing. The ask.
"""
import sys, os, math, random, wave
import importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import cairo
from ltcd import ramp, lerp, FLOOR_Y
from ink import smooth, sketch_line, draw_text

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep059_episode", os.path.join(HERE, "..", "ep059", "episode.py"))
E59 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E59)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E59.cam
TF59 = E59.T_END
AX59 = E59.ASK_X                       # where day 59 left him (beside the paper mountain)

# ================================================================ places
HX = 520000000.0                      # THE STREET: his spot (body centre)
CAR_X = HX - 870                      # where the car stops (its centre)
STK_X = HX + 860                      # the speaker stack (centre)
STK_W, STK_H = 900, 2300
PNL_X0, PNL_X1, PNL_TOP = HX + 80, HX + 370, FLOOR_Y - 470
KNOB = (HX + 180, PNL_TOP + 160)
BTN = (HX + 300, PNL_TOP + 52)
SHOP_X0, SHOP_X1 = HX - 1250, HX + 330
BOOM_X = HX - 300
PG_X = HX - 430                       # where the pigeon stops

# ================================================================ timeline
T_READ = 0.3
T_TURN = 1.9; RUN0 = 2.1; RUN_D = 1.1
CUT_ST = 3.3; SKID_D = 0.7
T_US1 = 4.1
PULL1 = 4.4
T_EARS = 7.0; T_IN = 7.45; T_EARS_DN = 7.8
MUS1 = 7.6
CAR0 = 9.3; CAR1 = 10.3
T_LOOKC = 10.7; T_US2 = 11.6
PULL2 = 12.0
T_HP_UP = 14.4; T_HP_ON = 14.85; T_HP_DN = 15.2
MUS2 = 14.9
T_TRUNK = 15.9; TRUNK1 = 16.5
T_LOOKC2 = 17.0; T_US3 = 17.6
PULL3 = 18.0
T_BOOM_UP = 20.5
MUS3 = 20.9
T_CAR_ANS = 22.0
T_BOOM_DN = 23.4; T_BOOM_SET = 24.0
T_US4 = 24.2
DIG0 = 24.8; TUGS = (25.5, 26.1, 26.7); YANK = 27.3
CUT_W = 27.45; LAND = 27.85
SIL = 28.25
T_LOOKUP = 28.6; T_US5 = 29.1
KNOB0 = 29.5; TURN0 = 29.8; TURN1 = 31.0
CUT_INS = 31.1; T_ELEVEN = 31.75; CUT_BACK = 32.4
REV = 32.5; T_LOOKC3 = 32.6; T_US6 = 33.0
PLAY = 33.4; DROP = 33.6
HP_OFF = 33.8; CAR_GO = 33.9
FUSE = 37.2
CURL_BACK = 37.8; STRAIGHT0 = 38.2; STRAIGHT1 = 39.0
PG_IN = 39.4; PG_STOP = 40.6
T_LOOKPG = 40.9; T_US7 = 42.2
T_ASK = 42.95; ASK_HOLD = 11.0
T_END = T_ASK + 6.9 + ASK_HOLD

BPM = 104.0; BEAT = 60.0 / BPM
CAR_BEAT = 0.5                          # the car plays its own thing (120 bpm)

def street(t): return t >= CUT_ST - FR

# ================================================================ helpers
def car_level(t):
    """0 = off, 1 = little, 2 = subs, 3 = hydraulics"""
    if t < CAR1 - 0.6 or t >= SIL: return 0
    if t < T_TRUNK: return 1
    if t < T_CAR_ANS: return 2
    return 3

def car_thump(t):
    """0..1 pulse on each car beat."""
    if car_level(t) == 0: return 0.0
    ph = ((t - BASS0) / CAR_BEAT) % 1.0
    return math.exp(-ph * 6)
BASS0 = CAR1 - 0.6

def his_level(t):
    """what he's listening to: 0 none, 1 earbuds, 2 headphones, 3 boombox, 4 the stack"""
    if t < MUS1: return 0
    if t < MUS2 - 0.05: return 1
    if t < MUS3: return 2
    if t < SIL: return 3
    if DROP <= t < FUSE: return 4
    return 0

def beat_pulse(t):
    ph = (t / BEAT) % 1.0
    return math.exp(-ph * 5)

def car_state(t):
    """(x, yb, ang, hop) or None"""
    if not street(t) or t < CAR0: return None
    if t < CAR1:
        u = smooth(ramp(t, CAR0, CAR1))
        x = lerp(CAR_X - 2200, CAR_X, 1 - (1 - ramp(t, CAR0, CAR1)) ** 2)
        return (x, FLOOR_Y, 0.0, 0.0)
    lv = car_level(t)
    hop = 0.0
    if lv:
        th = car_thump(t)
        hop = th * (8 if lv == 1 else 18 if lv == 2 else 70)
    if REV <= t < CAR_GO:
        hop = 6 * abs(math.sin(t * 40))
        return (CAR_X - 10 * math.sin(t * 50), FLOOR_Y, 0.0, hop)
    if t >= CAR_GO:
        u = ramp(t, CAR_GO, CAR_GO + 1.1, "linear")
        x = CAR_X - 2600 * u * u - 300 * u
        y = FLOOR_Y - 900 * math.sin(math.pi * min(1, u * 0.9)) * u
        return (x, y, -5.5 * u * u, 0.0)
    return (CAR_X, FLOOR_Y, 0.0, hop)

# ================================================================ colours
CARC = (0.30, 0.18, 0.52); CARC_D = (0.20, 0.12, 0.36)
TINT = (0.10, 0.10, 0.14)
CHROME = (0.82, 0.84, 0.88)
SHOPC = (0.22, 0.36, 0.34); SHOPC_D = (0.14, 0.24, 0.23)
STKC = (0.12, 0.12, 0.14); STKC_L = (0.22, 0.22, 0.25)
WHITE = (0.98, 0.98, 0.98)

# ================================================================ drawers
def draw_car(cr, x, yb, ang=0.0, hop=0.0, t=0.0, trunk=0.0, subs=0.0, spin=0.0, sid=99000):
    """a low purple bass car, side view, facing right. (x, yb) = ground under its middle. trunk 0..1 opens the trunk
    (rear = left end), subs 0..1 raises a rack of subwoofers out of it."""
    cr.save(); cr.translate(x, yb); cr.rotate(ang)
    by = -hop
    # wheels (stay on the ground)
    for wx in (-260, 250):
        sk_circ(cr, wx, -62, 64, 6, sid=sid + 1 + (wx > 0), fill=(0.10, 0.10, 0.12))
        sk_circ(cr, wx, -62, 34, 4, sid=sid + 3 + (wx > 0), fill=CHROME)
        for k in range(4):
            a = spin + k * math.pi / 2
            sketch_line(cr, [(wx, -62), (wx + 30 * math.cos(a), -62 + 30 * math.sin(a))], 4, sid=sid + 5 + k, amp=0.1)
    # body
    sk_poly(cr, [(-410, by - 90), (-420, by - 190), (-330, by - 215), (360, by - 210), (420, by - 170), (425, by - 95),
                 (380, by - 70), (-380, by - 70)], 6, sid=sid + 10, fill=CARC, amp=0.15)
    cr.rectangle(-400, by - 120, 820, 10); cr.set_source_rgb(*CHROME); cr.fill()
    # cabin
    sk_poly(cr, [(-240, by - 212), (-170, by - 340), (150, by - 340), (240, by - 212)], 6, sid=sid + 11, fill=CARC, amp=0.15)
    sk_poly(cr, [(-205, by - 220), (-150, by - 318), (-10, by - 318), (-10, by - 220)], 4, sid=sid + 12, fill=TINT, amp=0.1)
    sk_poly(cr, [(10, by - 220), (10, by - 318), (135, by - 318), (205, by - 220)], 4, sid=sid + 13, fill=TINT, amp=0.1)
    # headlight + tail light
    sk_ell(cr, 405, by - 150, 16, 22, 3, sid=sid + 14, fill=(1.0, 0.95, 0.6))
    sk_rect(cr, -420, by - 180, -400, by - 130, 3, sid=sid + 15, fill=(0.9, 0.15, 0.15))
    # trunk + subwoofer rack
    if subs > 0.01:
        rh = 330 * subs
        bx0, bx1 = -400, -110
        sk_rect(cr, bx0, by - 205 - rh, bx1, by - 205, 6, sid=sid + 20, fill=STKC)
        th = 0.0
        if car_level(t) >= 2: th = car_thump(t)
        for i in range(2):
            for j in range(2):
                cx = bx0 + 75 + 140 * i; cy = by - 205 - rh + 85 + 160 * j
                if cy > by - 215: continue
                sk_circ(cr, cx, cy, 60 + 8 * th, 5, sid=sid + 21 + 2 * i + j, fill=STKC_L)
                sk_circ(cr, cx, cy, 24 + 4 * th, 3, sid=sid + 25 + 2 * i + j, fill=(0.40, 0.40, 0.44))
    if trunk > 0.01:
        a = -1.9 * trunk
        cr.save(); cr.translate(-110, by - 212); cr.rotate(-a * 0 - 0.0)
        cr.restore()
        # the lid swings up from its hinge at the back of the cabin
        hx, hy = -230, by - 212
        L_ = 190
        ex, ey = hx - L_ * math.cos(1.25 * trunk), hy - L_ * math.sin(1.25 * trunk)
        sketch_line(cr, [(hx, hy), (ex, ey)], 18, sid=sid + 30, amp=0.1, color=CARC_D)
    cr.restore()

def draw_rings(cr, x, y, t, rate=2.0, n=3, r0=60, r1=420, alpha=0.6, width=8, col=(1, 1, 1), sid=0, ph0=0.0):
    for k in range(n):
        ph = ((t - ph0) * rate + k / n) % 1.0
        r = r0 + (r1 - r0) * ph
        cr.arc(x, y, r, 0, 2 * math.pi)
        cr.set_source_rgba(*col, alpha * (1 - ph)); cr.set_line_width(width * (1 - 0.5 * ph)); cr.stroke()

def draw_earbud(cr, x, y, s=1.0, sid=0):
    sk_circ(cr, x, y, 14 * s, 3, sid=sid, fill=WHITE)
    sketch_line(cr, [(x, y + 12 * s), (x + 2, y + 50 * s)], 3, sid=sid + 1, amp=0.1, color=(0.9, 0.9, 0.9))

def draw_headphones(cr, x, y, s=1.0, ang=0.0, sid=0):
    """headphones centred on a head at (x, y) with head radius 118*s."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    R = 118
    cr.arc(0, -10, R + 26, math.pi * 1.05, math.pi * 1.95)
    cr.set_source_rgb(*INKC); cr.set_line_width(30); cr.stroke()
    cr.arc(0, -10, R + 26, math.pi * 1.05, math.pi * 1.95)
    cr.set_source_rgb(0.85, 0.20, 0.22); cr.set_line_width(18); cr.stroke()
    for d in (-1, 1):
        sk_rect(cr, d * (R + 8) - 30, -55, d * (R + 8) + 30, 55, 6, sid=sid + (d > 0), fill=(0.85, 0.20, 0.22))
        sk_rect(cr, d * (R - 4) - 10, -45, d * (R - 4) + 10, 45, 3, sid=sid + 2 + (d > 0), fill=(0.15, 0.15, 0.18))
    cr.restore()

def shopfront(cr, t):
    x0, x1 = SHOP_X0, SHOP_X1; top = FLOOR_Y - 1150
    sk_rect(cr, x0, top, x1, FLOOR_Y, 7, sid=99100, fill=SHOPC)
    # window: lit, records on display
    wx0, wx1, wy0, wy1 = x0 + 80, x1 - 720, top + 330, FLOOR_Y - 160
    sk_rect(cr, wx0, wy0, wx1, wy1, 6, sid=99101, fill=(0.98, 0.86, 0.55))
    rr = random.Random(3)
    jit = 0.0
    if street(t) and car_level(t) >= 3: jit = 3 * car_thump(t)
    for k in range(4):
        cx = wx0 + 130 + k * ((wx1 - wx0 - 260) / 3); cy = wy0 + 210 + (k % 2) * 140
        cx += jit * math.sin(k + t * 60)
        sk_rect(cr, cx - 95, cy - 95, cx + 95, cy + 95, 4, sid=99110 + k, fill=[(0.85, 0.30, 0.30), (0.30, 0.55, 0.85), (0.95, 0.75, 0.25), (0.45, 0.75, 0.45)][k])
        sk_circ(cr, cx + 30, cy, 80, 4, sid=99120 + k, fill=(0.08, 0.08, 0.10))
        sk_circ(cr, cx + 30, cy, 26, 3, sid=99130 + k, fill=(0.95, 0.95, 0.90))
    draw_text(cr, "NOW SPINNING", (wx0 + wx1) / 2, wy0 + 60, 54, color=(120, 40, 40))
    # door
    dx0, dx1 = x1 - 330, x1 - 80
    sk_rect(cr, dx0, top + 380, dx1, FLOOR_Y, 6, sid=99102, fill=SHOPC_D)
    sk_rect(cr, dx0 + 50, top + 420, dx1 - 50, top + 500, 4, sid=99103, fill=(0.10, 0.10, 0.12))
    draw_text(cr, "OPEN", (dx0 + dx1) / 2, top + 462, 44, color=(255, 80, 120))
    # the sign (rattles, then rips off in the blast)
    sx = (x0 + x1) / 2; sy = top + 160
    ang = 0.0; ox = oy = 0.0
    if street(t):
        if car_level(t) >= 3: ang = 0.04 * math.sin(t * 50) * car_thump(t)
        if DROP <= t:
            u = ramp(t, DROP + 0.3, DROP + 1.3, "linear")
            if DROP < t < DROP + 0.3: ang = 0.08 * math.sin(t * 70)
            ox = -2600 * u * u; oy = -700 * u + 300 * u * u; ang += -4 * u
            if u >= 1: return
    cr.save(); cr.translate(sx + ox, sy + oy); cr.rotate(ang)
    sk_rect(cr, -480, -110, 480, 110, 7, sid=99104, fill=(0.12, 0.10, 0.14))
    draw_text(cr, "RECORDS", 0, 5, 140, color=(255, 210, 90))
    cr.restore()

def stack_drop(t):
    """vertical offset of the stack while it falls (0 = landed)."""
    if t >= LAND: return 0.0
    u = ramp(t, YANK + 0.1, LAND, "linear")
    return -(1 - u * u) * 3200

def draw_stack(cr, t):
    if t < CUT_W - FR: return
    dy = stack_drop(t)
    x0, x1 = STK_X - STK_W / 2, STK_X + STK_W / 2
    top = FLOOR_Y - STK_H + dy
    th = 0.0
    if his_level(t) == 4: th = beat_pulse(t)
    dead = t >= FUSE
    sk_rect(cr, x0, top, x1, FLOOR_Y + dy, 8, sid=99200, fill=STKC)
    rows = 4
    hh = STK_H / rows
    for r in range(rows):
        for c in range(2):
            cx0 = x0 + c * STK_W / 2; cy0 = top + r * hh
            sk_rect(cr, cx0 + 14, cy0 + 14, cx0 + STK_W / 2 - 14, cy0 + hh - 14, 5, sid=99210 + r * 2 + c, fill=STKC_L)
            ccx, ccy = cx0 + STK_W / 4, cy0 + hh / 2
            if r == 0:
                for k in (-1, 1):
                    sk_circ(cr, ccx + 95 * k, ccy, 70 + 6 * th, 4, sid=99230 + r * 4 + c * 2 + (k > 0), fill=(0.08, 0.08, 0.10))
                    sk_circ(cr, ccx + 95 * k, ccy, 26, 3, sid=99250 + c * 2 + (k > 0), fill=(0.45, 0.45, 0.50))
            else:
                sk_circ(cr, ccx, ccy, 190 + 18 * th, 6, sid=99260 + r * 2 + c, fill=(0.08, 0.08, 0.10))
                sk_circ(cr, ccx, ccy, 70 + 10 * th, 4, sid=99280 + r * 2 + c, fill=(0.45, 0.45, 0.50))
    # the knob panel at its foot (on a cable)
    px0, px1, pt = PNL_X0, PNL_X1, PNL_TOP + dy
    sketch_line(cr, [(px1, pt + 200), (x0 + 40, FLOOR_Y + dy - 40)], 8, sid=99300, amp=0.3, color=(0.1, 0.1, 0.1))
    sk_rect(cr, px0, pt, px1, FLOOR_Y + dy, 6, sid=99301, fill=(0.30, 0.30, 0.34))
    kx, ky = KNOB[0], KNOB[1] + dy
    sk_circ(cr, kx, ky, 52, 4, sid=99302, fill=(0.85, 0.85, 0.88))
    a = knob_angle(t)
    sketch_line(cr, [(kx, ky), (kx + 38 * math.sin(a), ky - 38 * math.cos(a))], 6, sid=99303, amp=0.05, color=(0.9, 0.2, 0.2))
    bx, by = BTN[0], BTN[1] + dy
    press = 1.0 if PLAY <= t < PLAY + 0.3 else 0.0
    sk_circ(cr, bx, by + 6 * press, 30, 4, sid=99304, fill=(0.90, 0.18, 0.18))
    draw_text(cr, "PLAY", bx, by + 6 * press, 17, color=(250, 250, 250))
    # the drop: rings off every cone
    if his_level(t) == 4:
        q = ramp(t, DROP, DROP + 0.4)
        for r in range(1, rows):
            for c in range(2):
                ccx = x0 + c * STK_W / 2 + STK_W / 4; ccy = top + r * hh + hh / 2
                draw_rings(cr, ccx, ccy, t, rate=1.0 / BEAT, n=3, r0=200, r1=900, alpha=0.5 * q, width=14, sid=99400 + r)
    if dead:
        q = ramp(t, FUSE, FUSE + 0.4)
        for j in range(4):
            ph = ((t - FUSE) * 0.45 + j / 4) % 1.0
            O.draw_smoke_puff(cr, x0 + 200 + 160 * j + 40 * math.sin(t + j), top - 60 - 600 * ph, 50 + 120 * ph,
                              alpha=0.55 * (1 - ph) * (1.0 if t < FUSE + 4 else 0.6))
        if t < FUSE + 0.5:
            L.burst_lines(cr, STK_X, top + 80, ramp(t, FUSE, FUSE + 0.5), r0=120, r1=300, n=12, sid=13)

def knob_angle(t):
    """dial angle: 0 -> 1 at -135deg ... 10 at +135deg; 11 at +162deg."""
    def ang(v): return math.radians(-135 + 27 * v)
    if t < TURN0: return ang(0)
    if t < TURN1:
        v = math.floor(10 * ramp(t, TURN0, TURN1, "linear") + 0.001)
        return ang(v)
    if t < T_ELEVEN: return ang(10)
    return ang(11)

def dial_insert(cr, t):
    """a big close-up of the knob dial (drawn in world space at the panel; the camera cuts in)."""
    kx, ky = KNOB
    # numbers around the knob
    for v in range(12):
        a = math.radians(-135 + 27 * v)
        r = 88
        col = (255, 80, 80) if v == 11 else (240, 240, 240)
        draw_text(cr, str(v), kx + r * math.sin(a), ky - r * math.cos(a) + 2, 26 if v < 11 else 32, color=col)

def pigeon_state(t):
    if t < PG_IN: return None
    if t < PG_STOP:
        u = ramp(t, PG_IN, PG_STOP, "linear")
        x = lerp(PG_X - 1300, PG_X, u)
        bob = 10 * abs(math.sin(t * 9))
        return (x, FLOOR_Y, 1, bob, True)
    # bobs its head to the music
    bob = 22 * beat_pulse(t)
    return (PG_X, FLOOR_Y, 1, bob, False)

def pigeon_hp(cr, x, y, s, facing, bob):
    E59.pigeon(cr, x, y, s=s, facing=facing, bob=bob)
    hx = x + 48 * s * facing; hy = y + (-128 + bob) * s
    draw_headphones(cr, hx, hy + 6 * s, s=0.42 * s, ang=0.1 * facing, sid=99500)

def notes(cr, t, x, y, s, rate, n, spread, rise, alpha=1.0, sid=0, t0=0.0, squash=0.0, drift=0.0):
    for k in range(n):
        ph = ((t - t0) * rate / n + k / n) % 1.0
        rr = random.Random(sid + k)
        xx = x + spread * (rr.random() - 0.5) + 40 * math.sin(t * 2 + k) + drift * ph
        yy = y - rise * ph
        a = alpha * min(1, ph * 5) * (1 - ph)
        O.draw_note(cr, xx, yy, s=s * (1 - squash), alpha=a, double=k % 2 == 1, sid=sid + 10 * k)

# ================================================================ world
def world(cr, t):
    if not street(t):
        E59.world(cr, TF59)
        return
    O.draw_city_night(cr, t, HX - 8000, HX + 8000)
    O.draw_lamp(cr, HX - 1650, sid=99600)
    O.draw_lamp(cr, HX + 1650, sid=99603)
    shopfront(cr, t)

# ================================================================ props
def props_main(cr, t, p, ly):
    if not street(t):
        if ly == "front":
            E59.props_main(cr, TF59, p, "front")
        return
    if ly == "back":
        st = car_state(t)
        if st:
            x, y, ang, hop = st
            trunk = smooth(ramp(t, T_TRUNK, T_TRUNK + 0.25))
            subs = smooth(ramp(t, T_TRUNK + 0.15, TRUNK1))
            spin = 0.0
            if t < CAR1: spin = -(t - CAR0) * 12 * (1 - ramp(t, CAR0, CAR1))
            if REV <= t < CAR_GO: spin = t * 40
            draw_car(cr, x, y, ang, hop, t, trunk, subs, spin)
            lv = car_level(t)
            if lv:
                # bass rings off the car
                rx, ry = (x - 250, y - 380 - hop) if lv >= 2 else (x, y - 200 - hop)
                draw_rings(cr, rx, ry, t, rate=1 / CAR_BEAT, n=2, r0=80, r1=280 + 220 * lv, alpha=0.55, width=10, ph0=BASS0)
            if REV <= t < CAR_GO:
                for wx in (-260, 250):
                    for j in range(2):
                        ph = (t * 3 + j / 2) % 1
                        O.draw_smoke_puff(cr, x + wx - 120 - 200 * ph, FLOOR_Y - 40 - 60 * ph, 40 + 60 * ph, alpha=0.6 * (1 - ph))
        draw_stack(cr, t)
        if CUT_W <= t < LAND + 0.9:
            if t >= LAND:
                q = ramp(t, LAND, LAND + 0.9)
                for j in range(5):
                    O.draw_smoke_puff(cr, STK_X - 600 + 300 * j, FLOOR_Y - 40 - 80 * q, 60 + 90 * q, alpha=0.7 * (1 - q))
        # the boombox on the sidewalk
        if T_BOOM_SET <= t:
            if t < HP_OFF:
                play = 1.0 if t < SIL else 0.0
                O.draw_boombox(cr, BOOM_X, FLOOR_Y - 64, s=0.55, t=t, play=play)
            else:
                u = ramp(t, HP_OFF, HP_OFF + 0.9, "linear")
                if u < 1:
                    O.draw_boombox(cr, BOOM_X - 2200 * u * u - 200 * u, FLOOR_Y - 64 - 300 * math.sin(math.pi * u), s=0.55,
                                   t=t, play=0.0)
        return
    # ---------------- front layer
    hx, hy = p["head"]
    lv = his_level(t)
    # earbuds in his ears
    if T_IN <= t < T_HP_ON:
        for d in (-1, 1):
            draw_earbud(cr, hx + d * 112, hy + 18, s=1.0, sid=99700 + (d > 0) * 2)
    # headphones on his head
    if T_HP_ON <= t < HP_OFF:
        draw_headphones(cr, hx, hy, s=1.0, ang=p.get("tilt", 0.0) * 0.5, sid=99710)
    if HP_OFF <= t < HP_OFF + 1.2:
        u = ramp(t, HP_OFF, HP_OFF + 1.2, "linear")
        draw_headphones(cr, hx - 2400 * u * u - 300 * u, hy - 500 * math.sin(math.pi * u * 0.8), s=1.0, ang=-7 * u, sid=99710)
    # his music
    if lv == 1:
        squash = 0.0
        if car_level(t): squash = 0.55
        notes(cr, t, hx + 100, hy - 60, 0.45, 2.2, 3, 90, 260 - 120 * squash, alpha=1.0 - 0.4 * squash, sid=99800,
              squash=squash, drift=-150 * squash)
    elif lv == 2:
        sq = 0.4 if car_level(t) >= 2 else 0.0
        notes(cr, t, hx + 60, hy - 120, 0.55, 2.6, 4, 220, 380 - 150 * sq, alpha=1.0 - 0.3 * sq, sid=99820, squash=sq,
              drift=-260 * sq)
    elif lv == 3:
        if t < T_BOOM_SET:
            bx, by = (p["lhand"][0] + p["rhand"][0]) / 2, (p["lhand"][1] + p["rhand"][1]) / 2
        else:
            bx, by = BOOM_X, FLOOR_Y - 64
        notes(cr, t, bx, by - 100, 0.8, 3.0, 5, 360, 520, sid=99840)
    elif lv == 4:
        # notes blasting left across the screen
        for k in range(14):
            ph = ((t - DROP) * 1.6 + k / 14) % 1.0
            rr = random.Random(99900 + k)
            xx = STK_X - 500 - 2600 * ph
            yy = FLOOR_Y - 300 - rr.uniform(0, 1700) + 60 * math.sin(t * 6 + k)
            O.draw_note(cr, xx, yy, s=1.3, alpha=min(1, ph * 6), double=k % 2 == 0, sid=99900 + 10 * k)
        # wind streaks
        for k in range(10):
            ph = ((t - DROP) * 2.3 + k / 10) % 1.0
            rr = random.Random(99990 + k)
            xx = STK_X - 500 - 2800 * ph; yy = FLOOR_Y - 100 - rr.uniform(0, 1600)
            sketch_line(cr, [(xx, yy), (xx + 320, yy)], 6, sid=99990 + k, amp=0.2, color=(0.9, 0.9, 1.0), alpha=0.7)
    # the earbuds while held (between the pop and putting them in)
    # the boombox while held
    if PULL3 + 2.1 <= t < T_BOOM_SET:
        bx, by = (p["lhand"][0] + p["rhand"][0]) / 2, (p["lhand"][1] + p["rhand"][1]) / 2
        if t < T_BOOM_UP:
            bx, by = p["rhand"][0], p["rhand"][1] + 40
        play = 1.0 if t >= MUS3 else 0.0
        O.draw_boombox(cr, bx, by, s=0.55, t=t, play=play)
    # the pigeon
    st = pigeon_state(t)
    if st:
        x, y, f, bob, walking = st
        pigeon_hp(cr, x, y, 1.6, f, bob)
    # the knob insert numbers (only matter close up, but always there)
    if t >= LAND:
        dial_insert(cr, t)

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("ears", lelb=(420, 820), lhand=(428, 660), relb=(660, 820), rhand=(652, 660), lhand_t="mitt", rhand_t="mitt")
P_("hp_on", lelb=(410, 760), lhand=(420, 600), relb=(670, 760), rhand=(660, 600), lhand_t="grip", rhand_t="grip")
P_("hold_buds", relb=(640, 960), rhand=(650, 900), rhand_t="mitt")
P_("boom_up", lelb=(410, 620), lhand=(445, 460), relb=(670, 620), rhand=(635, 460), lhand_t="grip", rhand_t="grip")
P_("boom_hold", relb=(650, 980), rhand=(660, 1040), rhand_t="grip")
P_("boom_down", lelb=(470, 1050), lhand=(330, 1300), relb=(560, 1050), rhand=(420, 1300), lhand_t="grip", rhand_t="grip",
   head=(500, 700), neck=(505, 825), tilt=-0.1)
P_("dig", relb=(650, 980), rhand=(600, 1150), rhand_t="none")
P_("yank", relb=(680, 720), rhand=(720, 520), rhand_t="mitt")
P_("knob", relb=(690, 960), rhand=(540 + 180, PNL_TOP + 140), rhand_t="mitt")
P_("press", relb=(720, 900), rhand=(540 + 300, PNL_TOP + 40), rhand_t="mitt")
P_("blast", lelb=(430, 850), lhand=(330, 790), relb=(560, 880), rhand=(440, 840), lhand_t="open", rhand_t="open")

# ================================================================ body hook
def hook_post(t, p):
    if not street(t): return p
    # deadpan nod to his music
    lv = his_level(t)
    amp = 0.0
    if lv == 1 and t >= MUS1 + 0.6 and t < CAR1 + 0.3: amp = 7
    elif lv == 2 and t >= T_HP_DN and t < T_TRUNK + 0.2: amp = 9
    elif lv == 3 and t >= MUS3 + 0.3 and t < T_CAR_ANS + 0.8: amp = 8
    if amp:
        d = amp * beat_pulse(t)
        for j in ("head",):
            p[j] = (p[j][0], p[j][1] + d)
        p["neck"] = (p["neck"][0], p["neck"][1] + d * 0.5)
    # the car's bass hits him
    cl = car_level(t)
    if cl >= 2 and t < CUT_W:
        th = car_thump(t)
        p["curl"] = p.get("curl", 0.0) - 0.5 * th * (cl - 1)
        jj = 3 * th * (cl - 1)
        p["head"] = (p["head"][0] - jj, p["head"][1])
    # the blast: curl flapping straight back
    if DROP <= t < CURL_BACK:
        k = smooth(ramp(t, DROP, DROP + 0.2))
        p["curl"] = -1.45 * k + 0.18 * math.sin(t * 38) * k
    elif CURL_BACK <= t < CURL_BACK + 0.8:
        u = ramp(t, CURL_BACK, CURL_BACK + 0.8, "linear")
        p["curl"] = 0.9 * math.sin(u * 14) * (1 - u)
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=AX59 - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He listens to music", "0", t0=0.3)
CAM_A = cam(AX59 - 300, 0.58, fs=1640)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.background(world)
S.prop(props_main)

def pull(t, name, drawer, land, held=True):
    """the signature pull, kept deadpan (pocket_pull's faces are swapped for flat ones)."""
    n0 = len(S.keys)
    S.pocket_pull(t, name, drawer, land, narrow_w=0, held=held)
    for i in range(n0, len(S.keys)):
        tk, d, dur, ease = S.keys[i]
        d2 = L.pose("stand", "deadpan", look=d.get("look", (0.0, 0.0)), tilt=d.get("tilt", 0.0))
        S.keys[i] = (tk, d2, dur, ease)
    S.keys[:] = [k for i, k in enumerate(S.keys) if i < n0 or k[0] <= t + 2.2]

# ---------------------------------------------------------------- A: THE OFFICE
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_TURN, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, AX59 + 900 - 540, RUN_D)
S.sfx(RUN0, "whoosh", 0.03, dur=0.5)

# ---------------------------------------------------------------- B: the street
CAM_B = cam(HX - 120, 0.64, fs=1560)
S.cut(CUT_ST - FR, cam=CAM_B, x=HX - 1100 - 540)
S.set(CUT_ST - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35, run=1.0)
S.xkeys.append((CUT_ST, HX - 540, SKID_D, "out")); S.x = HX - 540
S.set(CUT_ST + SKID_D * 0.4, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.35, run=0.0, lean=-0.15)
S.sfx(CUT_ST + SKID_D * 0.3, "skid", 0.05)
S.set(T_US1, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lean=0.0)

# earbuds
pull(PULL1, "buds", lambda cr, x, y, s, t, p: [draw_earbud(cr, x - 14 + 28 * k, y - 40, s, sid=99720 + 2 * k) for k in (0, 1)],
     (HX + 180, FLOOR_Y))
S.hide("buds", T_EARS + 0.3)
S.set(PULL1 + 2.6, "hold_buds", "deadpan", dur=0.3, look=(0.4, 0.4))
S.set(T_EARS, "ears", "deadpan", dur=0.4, look=(0.0, 0.0))
S.sfx(T_IN - 0.05, "pat", 0.04); S.sfx(T_IN, "pat", 0.04)
S.set(T_EARS_DN, "stand", "deadpan", dur=0.4, look=(0.0, 0.0), lid=0.45)
S.set(MUS1 + 0.6, "stand", "deadpan", dur=0.6, look=(0.0, 0.0), lid=0.5)
# the car
S.sfx(CAR0, "whoosh", 0.04, dur=1.0)
S.camera(CAR0 + 0.2, *cam(HX - 380, 0.60, fs=1560), 1.2, "smooth")
S.set(T_LOOKC, "stand", "deadpan", dur=0.15, look=(-1.0, 0.1), lid=0.4)
S.set(T_LOOKC + 0.2, "stand", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, 0.1), lid=0.4)
S.set(T_US2, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.45)
# headphones
pull(PULL2, "hp", lambda cr, x, y, s, t, p: draw_headphones(cr, x, y - 70, s=0.8 * s, sid=99730), (HX + 180, FLOOR_Y))
S.hide("hp", T_HP_ON)
S.set(T_HP_UP, "hp_on", "deadpan", dur=0.4, look=(0.0, -0.3))
S.sfx(T_HP_ON, "pat", 0.05)
S.set(T_HP_DN, "stand", "deadpan", dur=0.4, look=(0.0, 0.0), lid=0.5)
# the trunk
S.sfx(T_TRUNK, "clack", 0.06); S.sfx(T_TRUNK + 0.2, "whoosh", 0.03, dur=0.5)
S.shake(T_TRUNK + 0.6, 4.0, 3)
S.set(T_LOOKC2 - 0.2, "stand", "deadpan", dur=0.15, look=(-1.0, -0.2), lid=0.3)
S.set(T_LOOKC2, "stand", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, -0.3), lid=0.3)
S.set(T_US3, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.5)
# boombox
pull(PULL3, "boom", lambda cr, x, y, s, t, p: None, (HX + 180, FLOOR_Y))
S.set(PULL3 + 2.15, "boom_hold", "deadpan", dur=0.25, look=(0.3, 0.3))
S.set(T_BOOM_UP, "boom_up", "deadpan", dur=0.45, look=(0.0, 0.0), lid=0.4)
S.set(MUS3 + 0.4, "boom_up", "dead_stare", dur=0.5, look=(0.0, 0.0))
S.camera(T_BOOM_UP, *cam(HX - 360, 0.62, fs=1580), 1.0, "smooth")
S.sfx(T_CAR_ANS, "boing", 0.04); S.sfx(T_CAR_ANS + 1.0, "boing", 0.04)
S.set(T_CAR_ANS + 0.4, "boom_up", "deadpan", dur=0.2, look=(-1.0, 0.0), lid=0.3)
S.set(T_CAR_ANS + 0.9, "boom_up", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_BOOM_DN, "boom_down", "deadpan", dur=0.55, look=(-0.5, 0.8), lid=0.4)
S.sfx(T_BOOM_SET, "thud", 0.05)
S.set(T_BOOM_SET + 0.1, "stand", "dead_stare", dur=0.4, look=(0.0, 0.0))
# the deep dig
S.set(DIG0, "dig", "deadpan", dur=0.35, look=(0.4, 0.8), tilt=0.12, lean=0.06)
S.sfx(DIG0 + 0.3, "rummage", 0.05, dur=2.4)
for k, tg in enumerate(TUGS):
    S.set(tg - 0.12, "dig", "holding_it", dur=0.12, look=(0.4, 0.6), tilt=0.15, lean=0.1, sweat=0.3 + 0.25 * k)
    S.set(tg + 0.05, "dig", "holding_it", dur=0.2, ease="back", look=(0.2, 0.2), tilt=0.0, lean=-0.1, sweat=0.3 + 0.25 * k)
    S.sfx(tg, "thud", 0.04)
S.set(YANK - 0.05, "yank", "deadpan", dur=0.12, ease="snap", look=(0.3, -0.8), lean=-0.08, sweat=0.6)
S.sfx(YANK, "zip", 0.08)
# ---------------------------------------------------------------- C: the stack
CAM_W = cam(HX + 120, 0.42, fs=1610)
S.cut(CUT_W - FR, cam=CAM_W)
S.set(CUT_W - FR, "stand", "deadpan", dur=0.0, look=(0.6, -0.9), sweat=0.4)
S.sfx(CUT_W, "whoosh", 0.06, dur=0.4)
S.sfx(LAND, "kaboom", 0.22, dur=1.4); S.shake(LAND, 0.6, 16)
S.set(LAND + 0.3, "stand", "dead_stare", dur=0.3, look=(0.7, -0.9), sweat=0.2)
S.set(T_US5, "stand", "dead_stare", dur=0.35, look=(0.0, 0.0), sweat=0.0)
S.camera(T_US5, *cam(HX + 80, 0.56, fs=1620), 1.0, "smooth")
# knob
S.set(KNOB0, "knob", "deadpan", dur=0.3, look=(0.8, 0.6), lid=0.35)
for k in range(10):
    S.sfx(TURN0 + (TURN1 - TURN0) * (k + 0.5) / 10, "tick", 0.05)
S.set(TURN1 - 0.1, "knob", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.35)
S.cut(CUT_INS - FR, cam=(KNOB[0], KNOB[1] + 20, 3.6))
S.camera(CUT_INS, KNOB[0], KNOB[1] + 15, 3.9, CUT_BACK - CUT_INS, "linear")
S.sfx(T_ELEVEN, "clack", 0.1)
S.cut(CUT_BACK - FR, cam=cam(HX - 200, 0.50, fs=1620))
S.set(CUT_BACK - FR, "knob", "dead_stare", dur=0.0, look=(0.0, 0.0))
# the car revs
S.sfx(REV, "skid", 0.07, dur=1.0); S.sfx(REV + 0.1, "whine", 0.02, dur=1.0)
S.set(T_LOOKC3, "knob", "deadpan", dur=0.2, turn=-0.5, look=(-1.0, 0.0), lid=0.35)
S.set(T_US6, "knob", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0))
S.set(PLAY - 0.15, "press", "dead_stare", dur=0.15, look=(0.0, 0.0))
S.sfx(PLAY, "tok", 0.08)
# THE DROP
S.sfx(DROP, "kaboom", 0.5, dur=2.6); S.shake(DROP, 3.5, 20); S.flash(DROP, 0.5)
S.set(DROP + 0.05, "blast", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.62, lean=-0.42, tilt=-0.2, quiver=1.0, twitch=0.5,
      nowalk=1.0)
S.xkeys.append((DROP + 0.05, HX - 540 - 90, 2.8, "out"))
S.sfx(DROP + 0.1, "wind", 0.05, dur=FUSE - DROP)
for k in range(3): S.sfx(HP_OFF + 0.15 * k, "flip", 0.03)
S.camera(DROP + 0.1, *cam(HX - 360, 0.53, fs=1600), 2.5, "smooth")
S.set(DROP + 1.8, "blast", "dead_stare", dur=0.5, look=(0.0, 0.0), lid=0.55, lean=-0.45, tilt=-0.22, quiver=1.0, twitch=0.6,
      nowalk=1.0)
# the fuse
S.sfx(FUSE, "pop", 0.12); S.sfx(FUSE + 0.1, "poof", 0.06)
S.set(FUSE + 0.1, "blast", "dead_stare", dur=0.25, look=(0.0, 0.0), lid=0.4, lean=-0.45, tilt=-0.22, nowalk=1.0)
S.sfx(CURL_BACK, "boing", 0.06)
S.set(STRAIGHT0, "stand", "dead_stare", dur=STRAIGHT1 - STRAIGHT0, look=(0.0, 0.0), lean=0.0, tilt=0.0, nowalk=0.0)
S.x = HX - 540 - 90
S.camera(STRAIGHT0, *cam(HX - 300, 0.60, fs=1560), 1.5, "smooth")
# the pigeon
for k in range(int((PG_STOP - PG_IN) / 0.18)):
    S.sfx(PG_IN + 0.18 * k, "tiptoe", 0.03)
S.set(T_LOOKPG, "stand", "deadpan", dur=0.15, look=(-0.9, 0.9), lid=0.35)
S.set(T_LOOKPG + 0.2, "stand", "deadpan", dur=0.35, turn=-0.5, look=(-0.9, 0.9), lid=0.35, tilt=-0.08)
S.set(T_US7, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0), tilt=0.0)

# ---------------------------------------------------------------- the ask
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HX - 280, 0.64, fs=1560), 3.0)
S.blink(4.0, 9.0, 13.2, 19.3, 24.6, 29.3, 39.8, 42.6)
S.hook(hook_post)
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

# ================================================================ music: an original groove + the car's bass
SR = 48000
MUSIC = os.path.join(HERE, "music.wav")

def make_music(path, dur):
    n = int(dur * SR) + SR; tt = np.arange(n) / SR
    groove = np.zeros(n, np.float32)
    prog = [(45, 52, 57), (41, 48, 53), (43, 50, 55), (40, 47, 52)]          # Am F G Em
    def f(m): return 440.0 * 2 ** ((m - 69) / 12)
    lead = [69, 72, 76, 74, 72, 69, 67, 69]
    for b in range(int(dur / BEAT)):
        t0 = b * BEAT; ch = prog[(b // 4) % 4]
        for e in range(2):                                                   # 8th-note bass
            s0 = int((t0 + e * BEAT / 2) * SR); ln = int(BEAT / 2 * SR * 0.9)
            if s0 + ln >= n: continue
            x = np.arange(ln) / SR; fr = f(ch[0] - 12)
            groove[s0:s0 + ln] += 0.30 * (2 * ((x * fr) % 1.0) - 1) * np.exp(-x * 6)
        s0 = int(t0 * SR); ln = int(BEAT * SR)
        if s0 + ln >= n: continue
        x = np.arange(ln) / SR
        groove[s0:s0 + ln] += 0.10 * sum(np.sin(2 * np.pi * f(m + 12) * x + 0.3 * np.sin(2 * np.pi * 5 * x)) for m in ch) / 3
        ln2 = int(BEAT / 2 * SR * 0.8)                                       # a little square lead
        for e in range(2):
            s1 = int((t0 + e * BEAT / 2) * SR)
            if s1 + ln2 >= n: continue
            x2 = np.arange(ln2) / SR; m = lead[(2 * b + e) % 8]
            groove[s1:s1 + ln2] += 0.07 * np.sign(np.sin(2 * np.pi * f(m) * x2)) * np.exp(-x2 * 5)
        if b % 2 == 0:
            groove[s0:s0 + ln] += 0.5 * np.sin(2 * np.pi * (50 + 80 * np.exp(-x * 30)) * x) * np.exp(-x * 9)
        else:
            groove[s0:s0 + ln] += 0.22 * np.random.RandomState(b).standard_normal(ln) * np.exp(-x * 14)
    # thin, tinny version (earbuds / the pigeon's headphones)
    lp = np.zeros(n, np.float32); a = 0.06; acc = 0.0
    g = groove
    # one-pole low-pass via cumulative filter (vectorised approximation with scipy-free lfilter)
    from itertools import accumulate
    lp = np.array(list(accumulate(g, lambda acc_, xv: acc_ + a * (xv - acc_))), dtype=np.float32)
    tinny = (g - lp) * 1.6
    def env(t0, t1, fade=0.05):
        e = np.clip((tt - t0) / fade, 0, 1) * np.clip((t1 - tt) / fade, 0, 1)
        return e.astype(np.float32)
    out = np.zeros(n, np.float32)
    out += tinny * 0.30 * env(MUS1, MUS2 - 0.05)
    out += tinny * 0.20 * env(PG_IN, dur + 1, 0.4)
    out += groove * 0.22 * env(MUS2, MUS3, 0.08)
    out += groove * 0.34 * env(MUS3, SIL, 0.02)
    # the drop: everything, plus a sub
    sub = np.sin(2 * np.pi * 41 * tt) * (0.6 + 0.4 * np.array([beat_pulse(x) for x in tt[::480]]).repeat(480)[:n])
    out += (groove * 1.0 + 0.5 * sub.astype(np.float32)) * env(DROP, FUSE, 0.01)
    # the car's bass (its own tempo)
    k = 0
    while True:
        t0 = BASS0 + k * CAR_BEAT; k += 1
        if t0 >= SIL - 0.01: break
        lvl = car_level(t0 + 0.01)
        gn = {1: 0.45, 2: 0.70, 3: 0.90}.get(lvl, 0.0)
        s0 = int(t0 * SR); ln = int(0.42 * SR)
        x = np.arange(ln) / SR
        thump = np.sin(2 * np.pi * (45 + 60 * np.exp(-x * 25)) * x) * np.exp(-x * 7)
        e = min(ln, n - s0); out[s0:s0 + e] += gn * thump[:e] * np.clip((SIL - (t0 + x[:e])) / 0.01, 0, 1)
    out /= max(1e-6, np.abs(out).max())
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out[: int(dur * SR)] * 32000).astype(np.int16).tobytes())

if not os.path.exists(MUSIC) or os.path.getmtime(MUSIC) < os.path.getmtime(__file__):
    make_music(MUSIC, T_END)
S.sfx(0.0, MUSIC, 0.55)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day060.mp4")

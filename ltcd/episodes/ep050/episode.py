"""Day 50: TikTok @pioneer.zephyr: "make one of them be interested in trains teust". See BEATS.md.
In the Lunar Office of Names he reads the card, looks at Bub, puts him on his head and runs out to the right - to LUNAR
CENTRAL, a train platform on the moon. A wooden toy train: Bub is bored. A conductor's cap: too big, still bored. A whole
model railway, built faster and faster: Bub falls asleep. Then the board counts down, nothing... and the LUNAR ZEPHYR blasts
in, blowing the toys away. Bub's eyes go huge: "I LIKE TRAINS." He hops into the cab, HONK, and drives it all the way round
the moon. It comes back from the other side; Bub pumps his arm; HONK knocks him on his butt. The ask on the platform.
"""
import sys, os, math, random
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
_spec = importlib.util.spec_from_file_location("ep049_episode", os.path.join(HERE, "..", "ep049", "episode.py"))
E49 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E49)
L.render_frame = _RF; L.sign_front = _SF
E48 = E49.E48

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E48.cam
baby = E48.baby
deadpan_pull = E48.deadpan_pull
back_out = E48.back_out

# ================================================================ sound: a train horn (3-note chord, rounded off)
def sfx_horn(dur=1.0):
    tt = L._tt(dur)
    x = np.zeros(len(tt), np.float32)
    for f in (311.0, 370.0, 466.0):
        ph = 2 * np.pi * f * tt + 0.6 * np.sin(2 * np.pi * 5.5 * tt)
        x += np.tanh(2.2 * np.sin(ph)).astype(np.float32)
    return (L._onepole(x, 0.3) * L._env(dur, 0.04, 0.25) * 0.22).astype(np.float32)
def sfx_rumble(dur=2.0):
    tt = L._tt(dur)
    s = L._noise(dur, 0.01) * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * tt)) * L._env(dur, 0.5, 0.3) * 4.0
    return (s + np.sin(2 * np.pi * 45 * tt) * L._env(dur, 0.5, 0.3) * 0.3).astype(np.float32)
L.SYNTH["horn"] = sfx_horn
L.SYNTH["rumble"] = sfx_rumble

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
_cr = dict(L.POSES["crouch"])
P_("offer_low", **dict(_cr, relb=(650, 1110), rhand=(770, 1180), rhand_t="grip"))
P_("build", **dict(_cr, lelb=(470, 1120), lhand=(560, 1300), relb=(640, 1110), rhand=(700, 1290), lhand_t="mitt", rhand_t="mitt",
                   nowalk=1.0))
P_("hold_up", relb=(660, 1000), rhand=(720, 950), rhand_t="grip")
P_("braced", lelb=(450, 900), lhand=(400, 820), relb=(630, 900), rhand=(680, 820), lhand_t="open", rhand_t="open")

# ================================================================ places
OX = E49.OX
HASK0 = E49.HASK                     # where day 49 left him (the office)
TF49 = E49.T_ASK + 8.0               # the office, frozen as it was left
ZX = 230000000.0                     # LUNAR CENTRAL
HZ = ZX                              # him on the platform
BUBX = HZ + 320.0                    # Bub sitting on the platform (head centre x)
BUBY = FLOOR_Y - 112.0
PLAT_Y = FLOOR_Y - 130.0             # the far edge of the platform
TRAIN_B = FLOOR_Y - 110.0            # the train's bottom (hidden behind the platform edge)
TRAIN_H = 860.0
TRAIN_LEN = 3600.0
STOPX = BUBX + 330.0                 # the nose when it stops (the cab window right behind Bub)
BOARD_X = HZ - 430.0
TRK_C = (BUBX, FLOOR_Y - 4.0)        # the model railway's centre

# ================================================================ timeline
T_READ = 0.3
T_LOOKB = 2.75; T_US0 = 3.3
CUT_RUN = 3.8; RUN1 = 5.0
CUT_ST = 5.0; ST_IN = 5.7; T_BOARD = 6.0
CUT_SET = 6.7
PULL1 = 7.0                          # POP at +2.1
T_OFFER = 9.4; T_TOOT = 9.8; T_BBL1 = 10.25; T_AWAY = 10.7
T_DROP = 11.2; T_DOWN = 11.45
PULL2 = 11.8
CUT_CAP = 14.3; T_TIP = 15.0; T_BBL2 = 15.9
PULL3 = 16.3
B0 = 18.8; T_TRAIN_ON = 21.5; T_YAWN = 24.2; T_SLEEP = 24.9; B1 = 25.0
T_STOP = 25.3; T_LOOKBUB = 25.5; T_US1 = 26.2
T_RUMB = 26.8; T_BRD2 = 27.2
CNT = (27.6, 28.3, 29.0, 29.7)       # IN 3 / IN 2 / IN 1 / NOW
T_LEAN = 30.0
T_ARR = 30.6; T_HALT = 31.9; T_DOOR = 32.3
CUT_BUB = 32.8; T_WOW = 32.95; T_LIKE = 33.4
CUT_HIM = 35.2; T_US2 = 35.7
T_HOP = 36.2; T_INCAB = 36.75
T_HORN1 = 37.4
T_DEP = 38.7; T_GONE = 39.7
T_LOOKR = 40.0; T_US3 = 40.4
CUT_LAP = 40.8; LAP0, LAP1 = 41.0, 42.7
CUT_BACK = 43.0; T_TURNL = 43.25; T_RET = 43.5; T_RETSTOP = 44.3
T_PUMP = 44.6; T_HORN2 = 45.2; T_BUTT = 45.35
T_UP = 46.4
CUT_ASK = 47.4
T_ASK = 47.6; ASK_HOLD = 6.0
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    if t < CUT_RUN - FR: return "office"
    if t < CUT_ST - FR: return "run"
    if t < CUT_ASK - FR: return "station"
    return "ask"

def lap_on(t): return CUT_LAP - FR <= t < CUT_BACK - FR

# ================================================================ the train
SILVER = (0.80, 0.82, 0.86)
SILVER_D = (0.62, 0.64, 0.70)

def train_x(t):
    """the nose's x."""
    if t < T_ARR: return STOPX - 9000.0
    if t < T_HALT:
        u = ramp(t, T_ARR, T_HALT, "linear")
        return STOPX - 7000.0 * (1 - u) ** 3.2
    if t < T_DEP: return STOPX
    if t < CUT_BACK - FR:
        u = ramp(t, T_DEP, T_GONE, "linear")
        return STOPX + 9000.0 * u ** 2.2
    if t < T_RET: return STOPX - 9000.0
    if t < T_RETSTOP:
        u = ramp(t, T_RET, T_RETSTOP, "linear")
        return STOPX - 6000.0 * (1 - u) ** 3.0
    return STOPX

def train_speed(t):
    return abs(train_x(t + 0.02) - train_x(t - 0.02)) / 0.04

def cab_window(xf):
    top = TRAIN_B - TRAIN_H
    return [(xf - 520, top + 110), (xf - 330, top + 110), (xf - 190, top + 300), (xf - 520, top + 300)]

def draw_train(cr, xf, t, bub=None, door=0.0, light=0.0, sid=70000):
    bot = TRAIN_B; top = bot - TRAIN_H
    x0 = xf - TRAIN_LEN
    vx0, vy0, vx1, vy1 = O._visible(cr)
    if xf < vx0 - 200 or x0 > vx1 + 200: return
    # light glow ahead of the nose
    if light > 0.01:
        cr.save(); cr.translate(xf + 40, top + 560); cr.scale(1.0, 0.35)
        for k in range(4):
            cr.arc(0, 0, 260 + 260 * k, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.95, 0.6, 0.06 * light); cr.fill()
        cr.restore()
    body = [(x0, top + 40), (x0 + 30, top), (xf - 560, top), (xf - 330, top + 20), (xf - 170, top + 150), (xf - 60, top + 380),
            (xf - 10, bot - 200), (xf, bot - 40), (xf - 20, bot), (x0, bot)]
    sk_poly(cr, body, 6, sid=sid, fill=SILVER, amp=0.2)
    # fluting (the corrugated stainless sides)
    for j in range(7):
        y = bot - 40 - 38 * j
        xe = xf - 60 - 8 * j if j < 3 else xf - 90 - 22 * j
        cr.move_to(x0 + 20, y); cr.line_to(xe, y)
    cr.set_line_width(2.5); cr.set_source_rgba(0.45, 0.47, 0.52, 0.7); cr.stroke()
    # car joints
    for k in range(1, 4):
        xj = xf - 400 - 1050 * k
        if xj < x0 + 100: break
        cr.rectangle(xj - 14, top + 10, 28, bot - top - 10); cr.set_source_rgb(0.25, 0.26, 0.30); cr.fill()
    # windows
    for k in range(0, 14):
        wx = xf - 900 - 230 * k
        if wx < x0 + 150: break
        if abs(((xf - 400) - wx) % 1050 - 0) < 120 or (xf - 400 - wx) % 1050 > 950: continue
        sk_rect(cr, wx - 80, top + 150, wx + 80, top + 300, 4, sid=sid + 10 + k % 9, fill=(0.22, 0.26, 0.34))
    # the door (slides open)
    dx = xf - 800
    sk_rect(cr, dx - 95, top + 120, dx + 95, bot - 10, 4, sid=sid + 30, fill=SILVER_D)
    if door > 0.01:
        w = 180 * door
        cr.rectangle(dx - w / 2, top + 125, w, bot - top - 140); cr.set_source_rgb(0.95, 0.88, 0.55); cr.fill()
    # the name
    draw_text(cr, "LUNAR ZEPHYR", xf - 1170, top + 420, 62, color=(170, 30, 40))
    sketch_line(cr, [(x0 + 40, top + 500), (xf - 80, top + 500)], 5, sid=sid + 40, amp=0.1, color=(0.70, 0.15, 0.2))
    # the cab window (Bub drives)
    win = cab_window(xf)
    sk_poly(cr, win, 5, sid=sid + 41, fill=(0.70, 0.86, 0.98))
    if bub is not None:
        cr.save(); cr.new_path()
        cr.move_to(*win[0])
        for pt in win[1:]: cr.line_to(*pt)
        cr.close_path(); cr.clip()
        bub(cr)
        cr.restore()
        sk_poly(cr, win, 5, sid=sid + 41, fill=None)
    # the headlight
    hx, hy = xf - 70, top + 560
    sk_circ(cr, hx, hy, 34, 4, sid=sid + 50, fill=(1.0, 0.95, 0.6) if light > 0.1 else (0.85, 0.85, 0.8))
    # skirt
    sk_rect(cr, x0, bot - 30, xf - 40, bot, 3, sid=sid + 51, fill=SILVER_D)

# ================================================================ the station
def board_text(t):
    if t < T_RUMB: return "DELAYED", (255, 190, 40)
    if t < CNT[0]: return "ARRIVING", (255, 190, 40)
    if t < CNT[1]: return "IN 3", (255, 190, 40)
    if t < CNT[2]: return "IN 2", (255, 190, 40)
    if t < CNT[3]: return "IN 1", (255, 120, 40)
    if t < T_ARR: return "NOW", (255, 70, 50)
    if t < T_DEP: return "ON TIME", (120, 230, 110)
    if t < T_RET: return "DEPARTED", (255, 190, 40)
    return "ON TIME", (120, 230, 110)

def board(cr, t, sid=71000):
    x = BOARD_X
    for d in (-1, 1):
        sk_rect(cr, x + d * 200 - 14, FLOOR_Y - 1090, x + d * 200 + 14, FLOOR_Y - 10, 3, sid=sid + (d > 0), fill=(0.45, 0.47, 0.52))
    sk_rect(cr, x - 300, FLOOR_Y - 1500, x + 300, FLOOR_Y - 1400, 5, sid=sid + 2, fill=(0.20, 0.30, 0.55))
    draw_text(cr, "LUNAR CENTRAL", x, FLOOR_Y - 1450, 52, color=(255, 255, 255))
    sk_rect(cr, x - 300, FLOOR_Y - 1400, x + 300, FLOOR_Y - 1080, 5, sid=sid + 3, fill=(0.08, 0.08, 0.10))
    draw_text(cr, "LUNAR ZEPHYR", x, FLOOR_Y - 1345, 44, color=(255, 190, 40))
    draw_text(cr, "PLATFORM 1", x, FLOOR_Y - 1290, 36, color=(255, 190, 40))
    txt, col = board_text(t)
    flick = 0.0
    for tc in (T_RUMB,) + CNT + (T_ARR, T_DEP, T_RET):
        if tc <= t < tc + 0.12: flick = 1.0
    if flick < 0.5:
        draw_text(cr, txt, x, FLOOR_Y - 1170, 92 if len(txt) <= 7 else 78, color=col)
    else:
        for j in range(3):
            sketch_line(cr, [(x - 220, FLOOR_Y - 1200 + 25 * j), (x + 220, FLOOR_Y - 1200 + 25 * j)], 8, sid=sid + 10 + j, amp=0.2,
                        color=(0.9, 0.7, 0.2))

def platform(cr, t, vx0, vx1, vy1, sid=71100):
    cr.rectangle(vx0 - 200, PLAT_Y, vx1 - vx0 + 400, vy1 - PLAT_Y + 400); cr.set_source_rgb(0.84, 0.84, 0.86); cr.fill()
    cr.rectangle(vx0 - 200, PLAT_Y, vx1 - vx0 + 400, 34); cr.set_source_rgb(0.98, 0.82, 0.20); cr.fill()
    sketch_line(cr, [(vx0 - 200, PLAT_Y), (vx1 + 200, PLAT_Y)], 6, sid=sid, amp=0.3)
    sketch_line(cr, [(vx0 - 200, PLAT_Y + 34), (vx1 + 200, PLAT_Y + 34)], 3, sid=sid + 1, amp=0.3, alpha=0.6)
    k0 = int(math.floor((vx0 - ZX) / 900.0)) - 1; k1 = int(math.ceil((vx1 - ZX) / 900.0)) + 1
    for k in range(k0, k1 + 1):
        draw_text(cr, "MIND THE GAP", ZX + 900 * k + 120, PLAT_Y + 18, 26, color=(30, 30, 30))
    for k in range(k0 * 2, k1 * 2 + 2):   # paving joints
        xx = ZX + 450 * k
        sketch_line(cr, [(xx, PLAT_Y + 34), (xx - 260, vy1 + 200)], 2.5, sid=sid + 10 + k % 11, amp=0.2, alpha=0.25)
    sketch_line(cr, [(vx0 - 200, FLOOR_Y + 160), (vx1 + 200, FLOOR_Y + 160)], 2.5, sid=sid + 30, amp=0.3, alpha=0.2)

def station_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    ex, ey, eR = E48.view_earth(cr)
    E48.moon_sky(cr, t, vx0, vy0, vx1, vy1, ex, ey, eR)
    E48.moon_ground(cr, t, vx0 - 400, vx1 + 400, vy1, yb=PLAT_Y - 60, hy=FLOOR_Y - 800)
    # the track bed + rails
    cr.rectangle(vx0 - 200, PLAT_Y - 60, vx1 - vx0 + 400, 60); cr.set_source_rgb(0.42, 0.42, 0.45); cr.fill()
    k0 = int(math.floor((vx0 - ZX) / 120.0)) - 1; k1 = int(math.ceil((vx1 - ZX) / 120.0)) + 1
    for k in range(k0, k1 + 1):
        cr.rectangle(ZX + 120 * k, PLAT_Y - 46, 50, 14)
    cr.set_source_rgb(0.30, 0.25, 0.22); cr.fill()
    sketch_line(cr, [(vx0 - 200, PLAT_Y - 48), (vx1 + 200, PLAT_Y - 48)], 6, sid=71200, amp=0.2, color=(0.55, 0.55, 0.6))
    # a far headlight glow down the track during the countdown
    if CNT[0] <= t < T_ARR:
        k = ramp(t, CNT[0], CNT[3]) * (0.7 + 0.3 * math.sin(t * 9))
        gx = vx0 - 60
        cr.save(); cr.translate(gx, PLAT_Y - 500); cr.scale(1.0, 0.4)
        for j in range(4):
            cr.arc(0, 0, 150 + 200 * j, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.95, 0.6, 0.12 * k); cr.fill()
        cr.restore()
    xf = train_x(t)
    door = smooth(ramp(t, T_DOOR, T_DOOR + 0.4)) * (1 - smooth(ramp(t, T_HOP - 0.2, T_HOP + 0.2) if t < T_DEP else 1.0))
    if t >= T_RETSTOP: door = 0.0
    light = 1.0 if train_speed(t) > 150 else 0.25
    draw_train(cr, xf, t, bub=cab_bub(t), door=door, light=light)
    if (T_ARR <= t < T_HALT + 0.2) or (T_DEP <= t < T_GONE) or (T_RET <= t < T_RETSTOP + 0.1):   # speed lines + dust
        sp = min(1.0, train_speed(t) / 6000.0)
        for i in range(9):
            y = PLAT_Y - 900 + 110 * i
            x = vx1 - ((t * 5200 + i * 911) % (vx1 - vx0 + 1400))
            sketch_line(cr, [(x, y), (x + 700, y)], 6, sid=71300 + i, amp=0.2, color=(1, 1, 1), alpha=0.6 * sp)
    platform(cr, t, vx0, vx1, vy1)
    board(cr, t)

# ================================================================ small props
def toy_engine(cr, x, y, s=1.0, flip=1.0, sid=72000, bounce=0.0):
    """wooden toy engine, bottom-centre (x, y), facing right if flip > 0."""
    cr.save(); cr.translate(x, y - bounce); cr.scale(s * flip, s)
    sk_rect(cr, -70, -70, 50, -20, 4, sid=sid, fill=(0.88, 0.20, 0.18))
    sk_rect(cr, -75, -130, -20, -20, 4, sid=sid + 1, fill=(0.88, 0.20, 0.18))
    sk_rect(cr, -68, -118, -28, -90, 3, sid=sid + 2, fill=(0.95, 0.92, 0.8))
    sk_rect(cr, 20, -110, 42, -70, 3, sid=sid + 3, fill=(0.12, 0.12, 0.14))
    sk_rect(cr, 12, -122, 50, -108, 3, sid=sid + 4, fill=(0.12, 0.12, 0.14))
    for wx in (-48, 0, 34):
        sk_circ(cr, wx, -18, 18, 3, sid=sid + 5 + (wx > 0), fill=(0.15, 0.15, 0.17))
    cr.restore()

def toy_car(cr, x, y, s=1.0, col=(0.25, 0.45, 0.85), sid=72020, bounce=0.0):
    cr.save(); cr.translate(x, y - bounce); cr.scale(s, s)
    sk_rect(cr, -48, -66, 48, -20, 4, sid=sid, fill=col)
    for wx in (-28, 28):
        sk_circ(cr, wx, -16, 16, 3, sid=sid + 1 + (wx > 0), fill=(0.15, 0.15, 0.17))
    cr.restore()

def toy_row(cr, x, y, s=1.0, flip=1.0, bounce=0.0):
    toy_engine(cr, x + 60 * s * flip, y, s, flip, bounce=bounce)
    toy_car(cr, x - 60 * s * flip, y, s, (0.25, 0.45, 0.85), sid=72020, bounce=bounce * 0.5)
    toy_car(cr, x - 165 * s * flip, y, s, (0.98, 0.80, 0.20), sid=72030, bounce=bounce * 0.8)

def cap(cr, x, y, s=1.0, ang=0.0, sid=72100):
    """a conductor's cap, centred on (x, y) = where it sits on the head."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_poly(cr, [(-66, 6), (-74, -40), (-40, -62), (40, -62), (74, -40), (66, 6)], 4, sid=sid, fill=(0.14, 0.18, 0.36))
    sk_rect(cr, -66, -8, 66, 10, 3, sid=sid + 1, fill=(0.08, 0.08, 0.12))
    sk_ell(cr, 0, 16, 62, 14, 3, sid=sid + 2, fill=(0.05, 0.05, 0.07))
    sk_circ(cr, 0, -34, 12, 2.5, sid=sid + 3, fill=(0.95, 0.78, 0.25))
    cr.restore()

def track_bundle(cr, x, y, s=1.0, sid=72200):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for j in range(5):
        cr.save(); cr.rotate(-0.3 + 0.15 * j)
        sk_rect(cr, -90, -14 - 10 * j, 90, 6 - 10 * j, 3, sid=sid + j, fill=(0.80, 0.62, 0.40))
        cr.restore()
    cr.restore()

# ================================================================ Bub
def bub_tag(cr, bx, by, s=1.0):
    E49.name_tag(cr, bx, by + 80 * s, s=0.36 * s, ang=0.05, text="BUB")

def cap_down(t):
    """1 = the cap over his eyes, 0 = pushed back."""
    if t < CUT_CAP: return 1.0
    return 1.0 - smooth(ramp(t, T_TIP, T_TIP + 0.35))

def draw_bub(cr, t, bx, by, s=1.0, look=(0.0, 0.0), blink=0.0, curl_k=0.0, wear_cap=False, yawn=0.0, wow=0.0, arm=None,
             sid=72300):
    baby(cr, bx, by, s=s, sid=sid, look=look, blink=blink, curl_k=curl_k)
    bub_tag(cr, bx, by, s)
    if wow > 0.01:
        for d in (-1, 1):   # big shiny eyes
            cr.arc(bx + d * 22 * s + 4 * look[0], by + 2 * s, 17 * s * (1 + 0.25 * wow), 0, 2 * math.pi)
            cr.set_source_rgb(0.04, 0.05, 0.06); cr.fill()
            cr.arc(bx + d * 22 * s - 6 * s, by - 5 * s, 6 * s * wow, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.95); cr.fill()
            cr.arc(bx + d * 22 * s + 6 * s, by + 8 * s, 3 * s * wow, 0, 2 * math.pi); cr.fill()
    if yawn > 0.01:
        sk_ell(cr, bx, by + 30 * s, 12 * s, 16 * s * yawn, 2.5, sid=sid + 40, fill=(0.25, 0.08, 0.12))
    if arm is not None:   # one tiny arm raised to (arm) relative to his head centre
        sketch_line(cr, [(bx + 28 * s, by + 60 * s), (bx + arm[0] * s, by + arm[1] * s)], 5, sid=sid + 41, amp=0.2)
        sk_circ(cr, bx + arm[0] * s, by + arm[1] * s, 8 * s, 2.5, sid=sid + 42, fill=E48.GREEN)
    if wear_cap:
        k = cap_down(t)
        cap(cr, bx, by - 38 * s + 42 * s * k, s=1.25 * s, ang=-0.12 * (1 - k))

def cab_bub(t):
    if not (T_INCAB <= t < CUT_ASK + 100): return None
    if CUT_BACK - FR > t >= T_GONE: return None
    def dr(cr):
        xf = train_x(t); win = cab_window(xf)
        bx, by = xf - 390, win[0][1] + 118
        arm = None
        if T_HORN1 - 0.15 <= t < T_HORN1 + 1.0: arm = (60, -120 + (50 if t >= T_HORN1 else 0))
        if T_PUMP <= t < T_HORN2 + 0.6:
            arm = (60, -120 + 70 * abs(math.sin((t - T_PUMP) * 9)))
        if mode(t) == "ask" and int(t * 0.6) % 4 == 1:
            arm = (60, -120 + 70 * abs(math.sin(t * 9)))
        draw_bub(cr, t, bx, by, s=1.0, look=(-0.6, 0.0), curl_k=0.4 * math.sin(t * 4), wear_cap=True, arm=arm,
                 blink=1.0 if int(t * 10) % 37 == 0 else 0.0, wow=0.6, sid=72400)
        sketch_line(cr, [(xf - 300, win[0][1] - 10), (xf - 300, win[0][1] + 40)], 3, sid=72450, amp=0.1)   # the horn cord
    return dr

# ================================================================ the model railway
OVALS = [(250.0, 0.0), (360.0, 0.30), (470.0, 0.58)]   # (rx, appears at build progress)
def build_b(t):
    if t < B0: return 0.0
    return ramp(t, B0, B1, "linear") ** 1.25

def oval_pts(rx, a0, a1, n=40, r_off=0.0):
    ry = rx * 0.2
    cx, cy = TRK_C
    return [(cx + (rx + r_off) * math.cos(a0 + (a1 - a0) * i / n), cy + (ry + r_off * 0.2) * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]

def draw_oval(cr, rx, u, half, sid):
    """half: 'back' (upper half, behind Bub) or 'front'. u: how much of it is laid (0..1)."""
    if u <= 0: return
    a_laid = 2 * math.pi * u
    segs = [(math.pi, 2 * math.pi)] if half == "back" else [(0.0, math.pi)]
    for (a0, a1) in segs:
        # clip by the laid part (laid from angle pi/2 going round)
        s0 = math.pi / 2
        for (b0, b1) in ((s0, s0 + a_laid),):
            for off in (-2 * math.pi, 0.0, 2 * math.pi):
                lo, hi = max(a0, b0 + off), min(a1, b1 + off)
                if hi - lo > 0.01:
                    ry = rx * 0.2; cx, cy = TRK_C
                    n = max(3, int((hi - lo) * 10))
                    for i in range(n + 1):   # sleepers
                        a = lo + (hi - lo) * i / n
                        c, sn = math.cos(a), math.sin(a)
                        cr.move_to(cx + (rx - 22) * c, cy + (ry - 5) * sn); cr.line_to(cx + (rx + 22) * c, cy + (ry + 5) * sn)
                    cr.set_line_width(9); cr.set_source_rgb(0.70, 0.52, 0.32); cr.stroke()
                    for ro in (-13, 13):
                        sketch_line(cr, oval_pts(rx, lo, hi, n=max(4, n), r_off=ro), 4, sid=sid + (ro > 0), amp=0.1,
                                    color=(0.35, 0.36, 0.40))

def toy_theta(t):
    if t < T_TRAIN_ON: return math.pi / 2
    # speed ramps from 1.2 rad/s up to 9 rad/s by B1, then keeps going until the blast
    def spd(x): return 1.2 + 7.8 * ramp(x, T_TRAIN_ON, B1) ** 1.5
    th, x, dt = math.pi / 2, T_TRAIN_ON, 1 / 60
    while x < min(t, T_ARR):
        th += spd(x) * dt; x += dt
    return th

def railway(cr, t, half):
    if not (B0 <= t < T_ARR + 0.05) or mode(t) != "station": return
    b = build_b(t)
    for i, (rx, b0) in enumerate(OVALS):
        u = ramp(b, b0, min(1.0, b0 + 0.28), "linear")
        draw_oval(cr, rx, u, half, sid=73000 + i * 4)
    cx, cy = TRK_C
    if half == "back":
        if b > 0.72:   # a signal
            k = back_out(ramp(b, 0.72, 0.8))
            sketch_line(cr, [(cx - 520, cy - 40), (cx - 520, cy - 40 - 230 * k)], 6, sid=73100, amp=0.1)
            sk_rect(cr, cx - 545, cy - 40 - 300 * k, cx - 495, cy - 40 - 200 * k, 3, sid=73101, fill=(0.12, 0.12, 0.14))
            sk_circ(cr, cx - 520, cy - 40 - 270 * k, 13 * k, 2, sid=73102, fill=(0.3, 0.9, 0.3))
        if b > 0.86:   # the tiny station
            k = back_out(ramp(b, 0.86, 0.94))
            sx = cx + 300
            sk_rect(cr, sx - 90, cy - 100 - 90 * k, sx + 90, cy - 100, 3, sid=73110, fill=(0.95, 0.88, 0.70))
            sk_poly(cr, [(sx - 110, cy - 100 - 90 * k), (sx, cy - 100 - 150 * k), (sx + 110, cy - 100 - 90 * k)], 3, sid=73111,
                    fill=(0.75, 0.25, 0.2))
            if k > 0.8: draw_text(cr, "BUB JCT.", sx, cy - 145 - 0 * k, 30, color=(40, 40, 60))
    # the toy train laps oval 2
    if t >= T_TRAIN_ON:
        th = toy_theta(t)
        rx = OVALS[1][0]; ry = rx * 0.2
        rat = 0.0
        if t >= T_RUMB: rat = 10 * abs(math.sin(t * 40)) * ramp(t, T_RUMB, T_RUMB + 1.0)
        for j, (dth, kind) in enumerate(((0.0, "e"), (-0.42, "b"), (-0.84, "y"))):
            a = th + dth
            sn = math.sin(a)
            front = sn > 0
            if (half == "front") != front: continue
            x, y = cx + rx * math.cos(a), cy + ry * sn + 14
            flip = -1.0 if sn > 0 else 1.0
            sc = 0.55 * (0.92 + 0.08 * sn)
            if kind == "e": toy_engine(cr, x, y, sc, flip, bounce=rat)
            else: toy_car(cr, x, y, sc, (0.25, 0.45, 0.85) if kind == "b" else (0.98, 0.80, 0.20), sid=72020 if kind == "b" else 72030,
                          bounce=rat)

def blast_debris(cr, t):
    """the model railway + the toy train blown away by the arriving train (gone for good)."""
    if not (T_ARR <= t < T_ARR + 1.0): return
    u = ramp(t, T_ARR, T_ARR + 1.0, "linear")
    rr = random.Random(21)
    cx, cy = TRK_C
    for j in range(22):
        x0 = cx + rr.uniform(-470, 470); y0 = cy + rr.uniform(-80, 80)
        vx = rr.uniform(1800, 3200); vy = rr.uniform(-1300, -400)
        x, y = x0 + vx * u, y0 + vy * u + 1200 * u * u
        cr.save(); cr.translate(x, y); cr.rotate(rr.uniform(-3, 3) + 9 * u * (1 if j % 2 else -1))
        sk_rect(cr, -70, -10, 70, 10, 3, sid=73200 + j, fill=(0.80, 0.62, 0.40) if j % 3 else (0.35, 0.36, 0.40))
        cr.restore()
    toy_engine(cr, cx + 2600 * u, cy - 700 * u + 900 * u * u, 0.55, 1.0)
    toy_car(cr, cx - 120 + 2300 * u, cy - 900 * u + 1100 * u * u, 0.55, (0.25, 0.45, 0.85))
    toy_car(cr, cx - 250 + 2000 * u, cy - 500 * u + 800 * u * u, 0.55, (0.98, 0.80, 0.20), sid=72030)

# ================================================================ the lap (from space)
def lap_overlay(cr, t):
    if not lap_on(t): return
    cr.set_source_rgb(0.01, 0.01, 0.05); cr.paint()
    rr = random.Random(9)
    for i in range(180):
        cr.rectangle(rr.uniform(0, 1080), rr.uniform(0, 1920), 4, 4)
    cr.set_source_rgba(1, 1, 0.92, 0.9); cr.fill()
    E48.moon_sky  # (keeps the import obvious)
    # the Earth, small, low left
    ex, ey, eR = 230, 1640, 110
    cr.arc(ex, ey, eR, 0, 2 * math.pi); cr.set_source_rgb(0.30, 0.55, 0.88); cr.fill()
    cr.arc(ex - 30, ey - 20, eR * 0.4, 0, 2 * math.pi); cr.set_source_rgba(0.35, 0.68, 0.35, 0.85); cr.fill()
    cr.arc(ex, ey, eR, 0, 2 * math.pi); cr.set_line_width(4); cr.set_source_rgb(*INKC); cr.stroke()
    cx, cy, R = 540.0, 1080.0, 360.0
    RX, RY = 470.0, 120.0
    u = ramp(t, LAP0, LAP1, "linear")
    u = u * u * (3 - 2 * u)
    phi = math.pi / 2 - 2 * math.pi * u          # starts at the front (the station), goes right, round the back, back in from the left
    def pt(a): return (cx + RX * math.cos(a), cy + 40 + RY * math.sin(a))
    def ring(a0, a1):
        pts = [pt(a0 + (a1 - a0) * i / 60) for i in range(61)]
        sketch_line(cr, pts, 6, sid=74000 + int(a0 * 10) % 50, amp=0.1, color=(0.55, 0.55, 0.62))
    def trail_and_train(front):
        for k in range(14):   # the trail
            a = phi + 0.09 * k
            if (math.sin(a) > 0) != front: continue
            x, y = pt(a)
            cr.arc(x, y, 18 - k, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.5 * (1 - k / 14)); cr.fill()
        if (math.sin(phi) > 0) == front:
            x, y = pt(phi)
            dxp = -math.sin(phi); ang = math.atan2(RY * math.cos(phi) * -1, RX * -math.sin(phi))
            cr.save(); cr.translate(x, y); cr.rotate(ang)
            sk_rect(cr, -46, -13, 46, 13, 3, sid=74100, fill=SILVER)
            cr.restore()
    ring(math.pi, 2 * math.pi)
    trail_and_train(False)
    # the moon
    sk_circ(cr, cx, cy, R, 6, sid=74200, fill=(0.74, 0.74, 0.76))
    rq = random.Random(12)
    for i in range(9):
        a = rq.uniform(0, 2 * math.pi); d = rq.uniform(0.1, 0.75) * R; r = rq.uniform(25, 70)
        sk_ell(cr, cx + d * math.cos(a), cy + d * math.sin(a), r, r * 0.8, 3, sid=74210 + i, fill=(0.64, 0.64, 0.66))
    # the station (a dot at the front)
    sx, sy = pt(math.pi / 2)
    sk_rect(cr, sx - 20, sy - 30, sx + 20, sy, 2, sid=74250, fill=(0.20, 0.30, 0.55))
    ring(0.0, math.pi)
    trail_and_train(True)

# ================================================================ hooks
def hook_pre(t, p):
    m = mode(t)
    if m == "station" and B0 <= t < B1:   # building: the hands blur, faster and faster
        sp = 0.5 + 2.2 * ramp(t, B0, B1)
        for side, ph in (("lhand", 0.0), ("rhand", 1.7)):
            x, y = p[side]
            p[side] = (x + 40 * sp * math.sin(t * 17 * sp + ph), y + 14 * sp * math.sin(t * 23 * sp + ph))
    if m == "station" and T_ARR <= t < T_HALT + 0.3:   # the wind of the train
        p["curl"] = p.get("curl", 0.0) + 1.2 * (1 - ramp(t, T_HALT, T_HALT + 0.3))
    if m == "station" and T_HORN1 <= t < T_HORN1 + 1.1:
        p["curl"] = p.get("curl", 0.0) - 1.3 * (1 - ramp(t, T_HORN1 + 0.9, T_HORN1 + 1.1)) + 0.15 * math.sin(t * 50)
    if m == "station" and T_DEP <= t < T_GONE + 0.2:
        p["curl"] = p.get("curl", 0.0) - 1.0 * (1 - ramp(t, T_GONE - 0.2, T_GONE + 0.2))
    if m == "station" and T_HORN2 <= t < T_HORN2 + 0.9:
        p["curl"] = p.get("curl", 0.0) - 1.4 * (1 - ramp(t, T_HORN2 + 0.6, T_HORN2 + 0.9)) + 0.2 * math.sin(t * 50)
    return p

def hook_post(t, p):
    HAND[0] = p["rhand"]
    return p

HAND = [None]

def props_main(cr, t, p, ly):
    m = mode(t)
    if m == "office":
        if ly == "back":
            bx, by = E49.BABY_C
            lk = (-1.0, 0.0) if t < T_LOOKB + 0.3 else (-1.0, 0.3)
            draw_bub(cr, t, bx, by, look=lk, blink=1.0 if T_US0 - 0.1 <= t < T_US0 + 0.15 else 0.0, curl_k=0.3 * math.sin(t * 3))
        return
    if m == "run" or (m == "station" and t < CUT_SET - FR):
        if ly == "front":
            hx, hy = p["head"]
            draw_bub(cr, t, hx, hy - 230, look=(0.6, 0.0) if m == "run" else (-0.6, -0.5), curl_k=0.6 * math.sin(t * 10))
        return
    if m == "station":
        if ly == "back":
            railway(cr, t, "back")
            # Bub on the platform (until he hops into the cab)
            if t < T_HOP:
                lk = (-0.6, -0.2)
                bl = 0.0
                if T_OFFER <= t < T_AWAY: lk = (-1.0, 0.0)
                if T_AWAY <= t < T_DROP + 0.4: lk = (1.0, -0.3)
                if T_BBL1 <= t < T_BBL1 + 0.45: bl = 1.0
                if T_BBL2 <= t < T_BBL2 + 0.45: bl = 1.0
                if T_TRAIN_ON <= t < T_YAWN:
                    th = toy_theta(t); lk = (math.cos(th) * 0.9, 0.3)
                yawn = smooth(ramp(t, T_YAWN, T_YAWN + 0.3)) * (1 - smooth(ramp(t, T_YAWN + 0.6, T_YAWN + 0.8)))
                if T_YAWN <= t < T_YAWN + 0.8: bl = 0.8
                if T_SLEEP <= t < T_ARR + 0.15: bl = 1.0
                wow = 0.0
                sc = 1.0
                if t >= T_ARR + 0.15:
                    lk = (1.0, -0.3); wow = smooth(ramp(t, T_WOW, T_WOW + 0.2))
                    sc = 1.0 + 0.15 * back_out(ramp(t, T_WOW, T_WOW + 0.25)) * (1 - ramp(t, T_LIKE + 1.5, T_LIKE + 1.8))
                curl = 0.3 * math.sin(t * 3)
                if T_WOW <= t < T_WOW + 0.8:
                    curl += 1.5 * (1 - ramp(t, T_WOW + 0.4, T_WOW + 0.8)) * (0.8 + 0.2 * math.sin(t * 30))
                arm = None
                if T_TIP - 0.1 <= t < T_TIP + 0.6: arm = (40, -60 + 20 * ramp(t, T_TIP + 0.3, T_TIP + 0.6))
                by = BUBY - (1 - sc) * 0
                draw_bub(cr, t, BUBX, BUBY - 110 * (sc - 1), s=sc, look=lk, blink=bl, curl_k=curl, wear_cap=t >= CUT_CAP - FR,
                         yawn=yawn, wow=wow, arm=arm)
                if T_SLEEP <= t < T_ARR:
                    for j in range(3):
                        q = ((t - T_SLEEP) * 0.7 + j / 3) % 1.0
                        draw_text(cr, "z", BUBX + 70 + 60 * q + 10 * math.sin(t * 3 + j), BUBY - 120 - 220 * q, 40 + 30 * q,
                                  color=(60, 60, 80), alpha=1 - q)
                if T_LIKE <= t < CUT_HIM:
                    k = back_out(ramp(t, T_LIKE, T_LIKE + 0.25))
                    O.draw_bubble(cr, BUBX + 150, BUBY - 430, 560 * k + 1, 230 * k + 1, (BUBX + 40, BUBY - 90),
                                  text="I LIKE TRAINS." if k > 0.6 else None)
            elif t < T_INCAB:   # the hop: platform -> the cab
                u = ramp(t, T_HOP, T_INCAB)
                xf = train_x(t); win = cab_window(xf)
                tx, ty = xf - 390, win[0][1] + 118
                x = lerp(BUBX, tx, u); y = lerp(BUBY, ty, u) - 380 * math.sin(math.pi * u)
                draw_bub(cr, t, x, y, look=(1.0, -0.5), wear_cap=True, wow=1.0, curl_k=0.8)
            # the toy train on the platform (after he sets it down, before it goes on the track)
            if T_DOWN <= t < T_TRAIN_ON:
                toy_row(cr, BUBX - 260, FLOOR_Y + 30, 0.55, 1.0)
            if t < B0 + 0.1 and t >= PULL3 + 2.1 + 0.3:
                track_bundle(cr, HZ + 120, FLOOR_Y + 10, 1.0)
        if ly == "front":
            railway(cr, t, "front")
            blast_debris(cr, t)
            if T_TOOT <= t < T_TOOT + 0.7:
                hx, hy = p["rhand"]
                for j in range(2):
                    q = ramp(t, T_TOOT + 0.25 * j, T_TOOT + 0.25 * j + 0.4)
                    if 0 < q < 1:
                        O.draw_smoke_puff(cr, hx + 90, hy - 130 - 120 * q, 18 + 25 * q, alpha=0.6 * (1 - q), dark=-0.4)
            if T_HORN1 <= t < T_HORN1 + 1.1 or T_HORN2 <= t < T_HORN2 + 0.8:   # the horn blast (sound lines)
                t0 = T_HORN1 if t < T_HORN1 + 1.2 else T_HORN2
                xf = train_x(t); win = cab_window(xf)
                for j in range(3):
                    q = ((t - t0) * 2.5 + j / 3) % 1.0
                    r = 200 + 900 * q
                    cr.arc(xf - 300, win[0][1] + 200, r, math.pi * 0.35, math.pi * 1.0)
                    cr.set_line_width(10); cr.set_source_rgba(0.1, 0.1, 0.12, 0.5 * (1 - q)); cr.stroke()
                draw_text(cr, "HOOONK." if t0 == T_HORN1 else "HONK.", HZ + 120, FLOOR_Y - 1180, 130, color=(60, 60, 70),
                          alpha=1 - ramp(t, t0 + 0.5, t0 + 0.9))
            if T_ARR <= t < T_ARR + 0.5:
                draw_text(cr, "WHOOSH.", HZ + 150, FLOOR_Y - 1180, 130, color=(60, 60, 70), alpha=1 - ramp(t, T_ARR + 0.2, T_ARR + 0.5))
            if (T_ARR <= t < T_HALT + 0.3) or (T_DEP <= t < T_GONE + 0.6) or (T_RET <= t < T_RETSTOP + 0.4):   # dust
                k = 1.0
                for j in range(5):
                    q = ((t * 1.3) + j / 5) % 1.0
                    O.draw_smoke_puff(cr, HZ - 500 + 300 * j + 400 * q, FLOOR_Y - 60 - 60 * q, 50 + 40 * q, alpha=0.35 * (1 - q) * k,
                                      dark=-0.3)
            if T_BUTT <= t < T_BUTT + 0.3:
                L.burst_lines(cr, p["hip"][0], FLOOR_Y - 40, (t - T_BUTT) / 0.3, r0=80, r1=170, n=8, sid=73500)
        return
    if m == "ask":
        return

def world(cr, t):
    m = mode(t)
    if m in ("office", "run"):
        E49.counter_world(cr, TF49)
        E49.props_main(cr, TF49, None, "front")
    else:
        station_world(cr, t)

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=HASK0 - 540)
S.auto_blinks = True
S.floor = False
S.card("pioneer.zephyr", "make one of them be interested in trains teust", "0", t0=0.3)
CAM_A = cam(HASK0 + 170, 0.48, fs=1480)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)
S.background(world)
S.prop(props_main)
S.overlays.insert(0, lap_overlay)

# ---------------------------------------------------------------- A: the office
S.read_card(T_READ, react="deadpan", lines=2)
S.set(T_LOOKB, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.1), lid=0.35)
S.camera(T_LOOKB, *cam(HASK0 + 300, 0.52, fs=1500), 0.6)
S.set(T_US0, "stand", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0))

# ---------------------------------------------------------------- B: runs out right
S.cut(CUT_RUN - FR, cam=cam(HASK0 + 600, 0.50, fs=1480))
S.set(CUT_RUN - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(CUT_RUN, OX + 2700 - 540, RUN1 - CUT_RUN)
S.camera(CUT_RUN, *cam(OX + 2100, 0.50, fs=1480), RUN1 - CUT_RUN, "linear")
S.sfx(CUT_RUN, "whoosh", 0.03, dur=0.4)

# ---------------------------------------------------------------- C: LUNAR CENTRAL
CAM_C = cam(HZ - 60, 0.58, fs=1520)
S.cut(CUT_ST - FR, cam=CAM_C, x=HZ - 1000 - 540)
S.set(CUT_ST - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35, run=1.0)
S.run_to(CUT_ST, HZ - 540, ST_IN - CUT_ST)
S.sfx(ST_IN, "skid", 0.05, dur=0.35)
S.set(T_BOARD, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -1.0), lid=0.25, tilt=-0.06)
S.camera(T_BOARD, *cam(HZ - 160, 0.60, fs=1540), 0.6)

# Bub on the platform; try 1: the toy train
CAM_D = cam(HZ + 200, 0.84, fs=1600)
S.cut(CUT_SET - FR, cam=CAM_D)
S.set(CUT_SET - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.8), lid=0.35)
S.t = PULL1
deadpan_pull(S, PULL1, "toy", lambda cr, x, y, s, t, p: toy_row(cr, x + 20, y + 40, 0.55 * s, 1.0), (0, 0), held=True)
S.set(T_OFFER, "offer_low", "deadpan", dur=0.4, turn=0.6, look=(1.0, 0.7), lid=0.35)
S.sfx(T_TOOT, "boop", 0.05); S.sfx(T_TOOT + 0.25, "boop", 0.05)
S.sfx(T_BBL1 + 0.2, "blink", 0.02)
S.set(T_AWAY + 0.25, "offer_low", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.4), lid=0.45)
S.set(T_DROP, "crouch", "deadpan", dur=0.25, turn=0.4, look=(1.0, 0.9), lid=0.4)
S.hide("toy", T_DOWN)
S.sfx(T_DOWN, "tok", 0.05)

# try 2: the cap
S.set(PULL2 - 0.1, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35)
deadpan_pull(S, PULL2, "cap", lambda cr, x, y, s, t, p: cap(cr, x + 10, y - 20, 0.9 * s), (0, 0), held=True)
S.hide("cap", CUT_CAP - FR)
S.cut(CUT_CAP - FR, cam=cam(BUBX - 80, 1.0, fs=1640))
S.set(CUT_CAP - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.8), lid=0.35)
S.sfx(CUT_CAP + 0.05, "pat", 0.05)
S.sfx(T_TIP + 0.1, "squeak", 0.02)
S.set(T_TIP + 0.5, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.8), lid=0.45)
S.sfx(T_BBL2 + 0.2, "blink", 0.02)

# try 3: the model railway
S.camera(PULL3, *CAM_D, 0.5)
S.set(PULL3 - 0.1, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35)
deadpan_pull(S, PULL3, "track", lambda cr, x, y, s, t, p: track_bundle(cr, x, y - 10, 0.9 * s), (0, 0), held=True, narrow_w=40)
S.hide("track", PULL3 + 2.1 + 0.3)
S.sfx(PULL3 + 1.2, "rummage", 0.03, dur=0.9)
S.set(PULL3 + 2.4, "stand", "deadpan", dur=0.2, turn=0.3, look=(1.0, 0.9), lid=0.4)
S.set(B0, "build", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.9), lid=0.4)
tt = B0 + 0.2
while tt < B1:
    S.sfx(tt, "tok", 0.03); tt += max(0.07, 0.45 * (1 - ramp(tt, B0, B1)) ** 1.5)
S.camera(B0, *cam(BUBX - 40, 0.70, fs=1560), B1 - B0, "linear")
S.set(21.0, "build", "deadpan", dur=0.4, turn=0.5, look=(1.0, 0.9), lid=0.3, lean=0.05)
S.sfx(T_TRAIN_ON, "boop", 0.04)
tt = T_TRAIN_ON + 0.5
while tt < T_ARR:   # clackety-clack, faster
    S.sfx(tt, "tick", 0.02); tt += max(0.08, 0.5 * (1 - ramp(tt, T_TRAIN_ON, B1)) ** 1.3)
S.sfx(T_YAWN, "squeak", 0.02)
S.sfx(T_SLEEP + 0.3, "snore", 0.015, dur=1.4)
S.set(T_STOP, "stand", "deadpan", dur=0.35, turn=0.5, look=(1.0, 0.8), lid=0.4)
S.set(T_LOOKBUB, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.8), lid=0.5)
S.set(T_US1, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# the rumble + the countdown
S.sfx(T_RUMB, "rumble", 0.10, dur=T_ARR - T_RUMB + 0.3)
S.shake(T_RUMB, T_ARR - T_RUMB, 4)
S.set(T_BRD2, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -1.0), lid=0.25)
S.camera(T_BRD2, *cam(HZ - 60, 0.56, fs=1540), 0.8)
for c in CNT[:3]: S.sfx(c, "ding", 0.03)
hb = CNT[0] + 0.1; gap = 0.42
while hb < CNT[3]:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.11, "thud", 0.035); hb += gap; gap = max(0.26, gap * 0.9)
S.sfx(CNT[3], "ding", 0.05)
S.set(CNT[3] + 0.1, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.2), lid=0.3)
S.set(T_LEAN, "stand", "deadpan", dur=0.4, turn=-0.7, look=(-1.0, 0.1), lid=0.3, lean=0.06, tilt=-0.06)

# WHAM: the train
S.cut(T_ARR - FR, cam=cam(HZ + 100, 0.48, fs=1500))
S.sfx(T_ARR, "whoosh", 0.25, dur=0.6); S.sfx(T_ARR, "wind", 0.12, dur=1.3); S.sfx(T_ARR + 0.05, "horn", 0.10, dur=0.6)
S.sfx(T_ARR + 0.3, "skid", 0.07, dur=1.2); S.sfx(T_ARR + 0.3, "whine", 0.02, dur=1.2)
S.shake(T_ARR, 0.9, 16)
S.set(T_ARR - FR, "braced", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.75, tilt=0.12, lean=-0.05)
S.set(T_HALT, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.3)
S.sfx(T_HALT, "thud", 0.08)
S.sfx(T_DOOR, "poof", 0.05)

# Bub
S.cut(CUT_BUB - FR, cam=cam(BUBX, 0.85, fs=1620))
S.sfx(T_WOW, "spring", 0.05)
S.sfx(T_LIKE, "boop", 0.04); S.sfx(T_LIKE + 0.12, "boop", 0.03)
S.cut(CUT_HIM - FR, cam=cam(HZ + 160, 0.66, fs=1560))
S.set(CUT_HIM - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.6), lid=0.3)
S.set(T_US2, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.sfx(T_HOP, "boing", 0.05)
S.camera(T_HOP, *cam(HZ + 230, 0.52, fs=1500), 0.6)
S.set(T_HOP + 0.15, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.8), lid=0.3)
S.sfx(T_INCAB, "pat", 0.04)
S.sfx(T_HORN1, "horn", 0.30, dur=1.1)
S.shake(T_HORN1, 1.0, 14)
S.set(T_HORN1 + 0.05, "braced", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.8, tilt=-0.12, lean=-0.06)
S.set(T_HORN1 + 1.05, "stand", "deadpan", dur=0.3, turn=0.3, look=(1.0, -0.4), lid=0.35)
S.sfx(T_DEP, "whoosh", 0.18, dur=0.8); S.sfx(T_DEP, "wind", 0.08, dur=1.4)
S.shake(T_DEP, 0.6, 8)
S.set(T_DEP + 0.1, "stand", "deadpan", dur=0.15, turn=0.0, look=(0.0, 0.0), lid=0.7, tilt=0.08)
S.set(T_GONE, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.set(T_LOOKR, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.1), lid=0.35)
S.set(T_US3, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# the lap (overlay)
S.cut(CUT_LAP - FR)
S.sfx(LAP0, "whoosh", 0.06, dur=1.6); S.sfx(LAP1 - 0.2, "horn", 0.04, dur=0.4)

# back: it comes round the other side
S.cut(CUT_BACK - FR, cam=cam(HZ + 140, 0.54, fs=1520))
S.set(CUT_BACK - FR, "stand", "dead_stare", dur=0.0, turn=0.0, look=(0.0, 0.0))
S.sfx(CUT_BACK + 0.05, "rumble", 0.06, dur=0.6)
S.set(T_TURNL, "stand", "deadpan", dur=0.25, turn=-0.5, look=(-1.0, -0.2), lid=0.3)
S.sfx(T_RET, "whoosh", 0.15, dur=0.6); S.sfx(T_RET + 0.2, "skid", 0.06, dur=0.6)
S.shake(T_RET, 0.6, 10)
S.set(T_RET + 0.05, "braced", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.75, tilt=0.1)
S.set(T_RETSTOP, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.5), lid=0.3)
S.sfx(T_RETSTOP, "thud", 0.06)
S.sfx(T_PUMP, "squeak", 0.02); S.sfx(T_PUMP + 0.3, "squeak", 0.02)
S.sfx(T_HORN2, "horn", 0.32, dur=0.9)
S.shake(T_HORN2, 0.6, 14)
S.set(T_HORN2 + 0.02, "braced", "deadpan", dur=0.08, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.85, tilt=-0.1)
S.set(T_BUTT - 0.05, "sit_floor", "deadpan", dur=0.12, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.5, nowalk=1.0)
S.sfx(T_BUTT, "thud", 0.12)
S.set(T_BUTT + 0.5, "sit_floor", "dead_stare", dur=0.3, look=(0.0, 0.0), nowalk=1.0)
S.set(T_UP, "crouch", "deadpan", dur=0.25, lid=0.35)
S.set(T_UP + 0.35, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))

# ---------------------------------------------------------------- the ask (on the platform)
S.cut(CUT_ASK - FR, cam=cam(HZ + 170, 0.56, fs=1500), x=HZ - 540)
S.x = HZ - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HZ + 160, 0.61, fs=1500), 3.0)
S.blink(8.0, 19.5, 41.0, 50.5)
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
        S.render("day050.mp4")

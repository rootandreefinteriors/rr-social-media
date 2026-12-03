"""Day 42: TikTok @tripod843d: "Get a private jet". See BEATS.md.
A jet roars over the backyard; he and Jerry run right through the hedge to a PRIVATE TERMINAL with a red carpet and no jet. He
digs a TOY jet out of his hip, tosses it on the carpet and it POPs up to a giant private jet (N-JUST-ME). Celebrity wave from the
stairs to nobody; Jerry squeezes in. It's private, so he is the pilot, the flight attendant and the only passenger: safety demo to an
empty cabin, and every time he leaves the cockpit the nose dips - faster and faster. When he finally raises one warm nut to his
mouth, the jet noses over (zero-g), he swims back and pulls up; it skims the sea, skips like a stone and lands on a tiny PRIVATE
ISLAND, nose on the only palm. Jerry corks out of the door; the lost nut rolls down the stairs to his feet; he eats it. Ask there.
"""
import sys, os, math, random
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import cairo
from ltcd import ramp, lerp, FLOOR_Y, pulse
from ink import smooth, sketch_line, draw_text

_RF = L.render_frame
_SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep041_episode", os.path.join(HERE, "..", "ep041", "episode.py"))
E41 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E41)
L.render_frame = _RF; L.sign_front = _SF
E33, E35 = E41.E33, E41.E35

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E33.cam

def snd(name): return os.path.join(HERE, name)

# ================================================================ sounds
SR = 44100
def make_sfx():
    import numpy as np, wave
    def save(name, x):
        x = x / (np.abs(x).max() + 1e-9) * 0.9
        with wave.open(snd(name), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    def tt(d): return np.arange(int(d * SR)) / SR
    rng = np.random.default_rng(42)
    def lp(x, n): return np.convolve(x, np.ones(n) / n, mode="same")
    d = 2.2; t = tt(d); nz = rng.standard_normal(len(t))        # jet fly-over: rumble + whine, swells then fades
    env = np.sin(np.pi * t / d) ** 2
    save("jet_by.wav", (lp(nz, 40) * 1.2 + 0.15 * np.sin(2 * np.pi * np.cumsum(2600 - 500 * t / d) / SR)) * env)
    d = 2.6; t = tt(d); nz = rng.standard_normal(len(t))        # spool-up + takeoff roar
    env = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 0.6)
    save("jet_roar.wav", (lp(nz, 30) * 1.3 + 0.12 * np.sin(2 * np.pi * np.cumsum(900 + 1800 * np.minimum(1, t / 1.5)) / SR)) * env)
    d = 1.4; t = tt(d); nz = rng.standard_normal(len(t))        # splash
    save("splash.wav", lp(nz, 6) * np.exp(-t / 0.35) * np.minimum(1, t / 0.01))
    t = tt(0.22)                                                 # crunch
    save("crunch.wav", rng.standard_normal(len(t)) * (np.exp(-t / 0.03) + 0.6 * np.exp(-((t - 0.09) / 0.02) ** 2)
                                                      + 0.4 * np.exp(-((t - 0.15) / 0.02) ** 2)))

if not os.path.exists(snd("crunch.wav")): make_sfx()

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("sit_chair", head=(540, 790), neck=(540, 912), hip=(540, 1255), lknee=(478, 1268), rknee=(602, 1268),
   lfoot=(470, FLOOR_Y), rfoot=(612, FLOOR_Y), lelb=(470, 1100), lhand=(500, 1222), relb=(610, 1100), rhand=(580, 1222),
   lfoot_dir=-0.3, rfoot_dir=0.3, nowalk=1.0)
P_("pilot", head=(540, 790), neck=(540, 912), hip=(540, 1255), lknee=(478, 1268), rknee=(602, 1268),
   lfoot=(470, FLOOR_Y), rfoot=(612, FLOOR_Y), lelb=(600, 1080), lhand=(705, 1040), relb=(660, 1100), rhand=(712, 1056),
   lhand_t="grip", rhand_t="grip", lfoot_dir=-0.3, rfoot_dir=0.3, nowalk=1.0)
P_("pull_yoke", head=(520, 800), neck=(526, 920), hip=(545, 1255), lknee=(478, 1268), rknee=(602, 1268),
   lfoot=(470, FLOOR_Y), rfoot=(612, FLOOR_Y), lelb=(590, 1050), lhand=(670, 1030), relb=(640, 1070), rhand=(680, 1046),
   lhand_t="grip", rhand_t="grip", lfoot_dir=-0.3, rfoot_dir=0.3, nowalk=1.0)
P_("hold_toy", relb=(640, 960), rhand=(690, 905), rhand_t="grip")
P_("toss", relb=(650, 1010), rhand=(760, 990), rhand_t="open")
P_("to_head", lelb=(440, 720), lhand=(505, 540), relb=(642, 720), rhand=(577, 540), lhand_t="grip", rhand_t="grip")
P_("hat_swap", relb=(660, 700), rhand=(600, 520), rhand_t="grip")
P_("float", lelb=(420, 880), lhand=(360, 800), relb=(660, 880), rhand=(720, 800), lhand_t="open", rhand_t="open",
   lknee=(500, 1290), rknee=(590, 1270), lfoot=(470, 1430), rfoot=(625, 1410), nowalk=1.0)
P_("nut_mouth", head=(540, 790), neck=(540, 912), hip=(540, 1255), lknee=(478, 1268), rknee=(602, 1268),
   lfoot=(470, FLOOR_Y), rfoot=(612, FLOOR_Y), lelb=(470, 1100), lhand=(500, 1222), relb=(640, 960), rhand=(590, 860),
   rhand_t="grip", lfoot_dir=-0.3, rfoot_dir=0.3, nowalk=1.0)
P_("nut_hold", relb=(640, 980), rhand=(650, 900), rhand_t="grip")
P_("eat", relb=(630, 900), rhand=(575, 760), rhand_t="grip")
P_("present_r", relb=(660, 960), rhand=(770, 930), rhand_t="open")

# ================================================================ the jet
JET_W = (0.97, 0.97, 0.96)
GOLD = (0.86, 0.68, 0.25)
NAVY = (0.16, 0.20, 0.36)
F_BOT, F_TOP, F_FLOOR = -450.0, -1750.0, -530.0
DOOR0, DOOR1 = 1950.0, 2350.0
STAIR_FOOT = (1350.0, 0.0)
STAIR_HINGE = (2000.0, F_FLOOR)

def _bez(p0, c, p1, n=10):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1])
            for u in [k / n for k in range(n + 1)]]

BODY = (_bez((3400, -1050), (3250, -1720), (2450, -1750)) + [(-2600, F_TOP)] + _bez((-2600, F_TOP), (-3600, -1700), (-4150, -1520))
        + [(-4200, -1420)] + _bez((-4200, -1420), (-3500, -700), (-2600, F_BOT)) + [(2400, F_BOT)] + _bez((2400, F_BOT), (3300, -500), (3400, -1050)))

def _lw(cr, px=4.5):
    m = cr.get_matrix(); k = math.hypot(m.xx, m.yx); return px / max(k, 1e-6)

def body_path(cr):
    cr.move_to(*BODY[0])
    for p in BODY[1:]: cr.line_to(*p)
    cr.close_path()

def draw_jet(cr, X, Y, ang=0.0, s=1.0, mode="ext", door=0.0, gear=1.0, t=0.0, win=(0.62, 0.80, 0.98), engine=0.0, tail=0.0,
             interior=None, sid=60000):
    """business jet, nose to the right. (X, Y) = world point of the local origin (ground under the cabin, wheels touch y=0).
    mode "ext": the outside. mode "cut": the near wall removed; interior(cr) draws the cabin contents in local coords."""
    cr.save(); cr.translate(X, Y); cr.rotate(ang); cr.scale(s, s)
    lw = _lw(cr)
    # engine heat shimmer
    if engine > 0.01:
        for k in range(5):
            y = -1950 + (k - 2) * 90
            pts = [(-3300 - 160 * j, y + 30 * math.sin(t * 25 + j + k)) for j in range(8)]
            sketch_line(cr, pts, lw * 0.8, sid=sid + 900 + k, amp=0.2, alpha=0.35 * engine)
    # T-tail
    sk_poly(cr, [(-3000, -1700), (-3750, -3000), (-4300, -3000), (-4080, -1520)], lw * 1.3, sid=sid + 1, fill=JET_W)
    sk_poly(cr, [(-3330, -2300), (-3600, -2760), (-4180, -2760), (-4110, -2300)], lw * 0.6, sid=sid + 2, fill=NAVY)
    sk_ell(cr, -3950, -3000, 760, 80, lw * 1.2, sid=sid + 3, fill=JET_W)
    # wing (far side, under)
    if mode == "ext":
        sk_poly(cr, [(950, F_BOT - 60), (-600, F_BOT - 60), (-1800, F_BOT + 150), (-1500, F_BOT + 150)], lw * 1.2, sid=sid + 4,
                fill=(0.80, 0.81, 0.84))
    # landing gear
    if gear > 0.02:
        g = gear
        for gx, r in ((-700, 115), (2700, 90)):
            sketch_line(cr, [(gx, F_BOT), (gx, F_BOT + (450 - r) * g)], lw * 3.2, sid=sid + 5, amp=0.1, color=(0.45, 0.46, 0.50))
            cy = F_BOT + (450 - r) * g
            sk_circ(cr, gx, cy, r * (0.4 + 0.6 * g), lw * 1.2, sid=sid + 6, fill=(0.15, 0.15, 0.17))
            sk_circ(cr, gx, cy, r * 0.4 * (0.4 + 0.6 * g), lw * 0.8, sid=sid + 7, fill=(0.75, 0.76, 0.80))
    if mode == "ext":
        body_path(cr); cr.set_source_rgb(*JET_W); cr.fill()
        cr.save(); body_path(cr); cr.clip()
        cr.rectangle(-4300, -1010, 7800, 70); cr.set_source_rgb(*GOLD); cr.fill()
        cr.rectangle(-4300, -900, 7800, 120); cr.set_source_rgb(*NAVY); cr.fill()
        cr.rectangle(-4300, F_BOT - 120, 7800, 140); cr.set_source_rgb(0.86, 0.87, 0.89); cr.fill()
        cr.restore()
        for k in range(8):                                   # windows
            sk_ell(cr, -2000 + 480 * k, -1270, 100, 140, lw, sid=sid + 10 + k, fill=win)
        sk_poly(cr, [(2560, -1700), (3000, -1460), (3020, -1280), (2520, -1340)], lw * 1.2, sid=sid + 20, fill=(0.22, 0.30, 0.42))
        # the door / stairs
        if door < 0.02:
            sk_rect(cr, DOOR0, -1650, DOOR1, F_FLOOR, lw, sid=sid + 21, fill=None, alpha=0.8)
        else:
            sk_rect(cr, DOOR0, -1650, DOOR1, F_FLOOR, lw * 1.2, sid=sid + 22, fill=(0.24, 0.20, 0.18))
            cr.rectangle(DOOR0 + 20, -1630, DOOR1 - DOOR0 - 40, 1100); cr.set_source_rgba(0.95, 0.85, 0.60, 0.25); cr.fill()
        draw_text(cr, "N-JUST-ME", -3050, -1240, 190, color=(40, 50, 90))
        cr.set_line_width(lw * 1.6); body_path(cr); cr.set_source_rgb(*INKC); cr.stroke()
        if tail > 0.01:
            draw_tail_out(cr, t, tail, lw)
        if door > 0.02:
            draw_stairs(cr, door, lw, sid)
    else:
        # cutaway: far wall, floor, ceiling, cockpit
        cr.save(); body_path(cr); cr.clip()
        cr.rectangle(-4300, -2000, 7800, 2000); cr.set_source_rgb(0.95, 0.91, 0.83); cr.fill()
        cr.rectangle(-4300, F_FLOOR, 7800, 400); cr.set_source_rgb(0.32, 0.22, 0.30); cr.fill()      # carpet
        cr.rectangle(-4300, F_TOP, 7800, 130); cr.set_source_rgb(0.88, 0.86, 0.82); cr.fill()        # ceiling panel
        for k in range(8):
            sk_ell(cr, -2000 + 480 * k, -1270, 100, 140, lw, sid=sid + 30 + k, fill=win)
        cr.rectangle(-4300, -1010, 7800, 30); cr.set_source_rgb(*GOLD); cr.fill()
        if interior: interior(cr, lw)
        cr.restore()
        # hull section: thick rim around the cut
        cr.set_line_width(lw * 9); body_path(cr); cr.set_source_rgb(0.90, 0.90, 0.92); cr.stroke()
        cr.set_line_width(lw * 2.2); body_path(cr); cr.set_source_rgb(*INKC); cr.stroke()
    # engine nacelle (on top of the rear fuselage)
    sk_rect(cr, -2650, -1830, -2250, -1720, lw, sid=sid + 40, fill=(0.82, 0.83, 0.86))
    sk_ell(cr, -2550, -2000, 820, 250, lw * 1.3, sid=sid + 41, fill=(0.90, 0.90, 0.92))
    sk_ell(cr, -1760, -2000, 70, 230, lw, sid=sid + 42, fill=(0.25, 0.26, 0.30))
    cr.restore()

def draw_stairs(cr, door, lw, sid):
    hx, hy = STAIR_HINGE
    a = math.radians(lerp(-90.0, -219.2, smooth(door)))
    Ls = 845.0
    ex, ey = hx + Ls * math.cos(a), hy + Ls * math.sin(a)
    nx, ny = -math.sin(a), math.cos(a)
    th = 70
    sk_poly(cr, [(hx, hy), (ex, ey), (ex + nx * th, ey + ny * th), (hx + nx * th, hy + ny * th)], lw * 1.2, sid=sid + 50, fill=(0.85, 0.86, 0.88))
    for k in range(1, 6):
        u = k / 6
        px, py = hx + (ex - hx) * u, hy + (ey - hy) * u
        sketch_line(cr, [(px, py), (px - nx * 50, py - ny * 50)], lw * 1.1, sid=sid + 51 + k, amp=0.1)

def draw_tail_out(cr, t, k, lw):
    """Jerry's tail sticking out of the door (k = how much), wagging."""
    w = 0.35 * math.sin(t * 9)
    bx, by = (DOOR0 + DOOR1) / 2, -1000
    n = 8; top, bot = [], []
    for j in range(n + 1):
        u = j / n
        cx = bx + 1500 * u * k + 120 * w * u * u * 3
        cy = by + 250 * u * k - 700 * u * u * k + 350 * w * u * u
        hw = 190 * (1 - u) + 15
        top.append((cx, cy - hw)); bot.append((cx, cy + hw))
    sk_poly(cr, top + bot[::-1], lw * 1.4, sid=60070, fill=O.DINO_GREEN)

# ================================================================ places
YD = E41.YD                       # backyard: him (day 41 ask)
REX_Y = E41.REX_Y
HEDGE_X = YD + 3750.0
TM = 45000000.0                   # PRIVATE TERMINAL: him
CE = TM + 450.0                   # the end of the red carpet: the toy lands here (= the stairs' foot)
REX_T = TM - 1550.0
CX = 47000000.0                   # the cabin (cutaway): local x -> world CX + x
XP_SEAT, XP_HOOK, XA, XR, XTAB = 2050.0, 1620.0, 1330.0, 760.0, 1110.0
SEA = 60000000.0                  # the sea + the PRIVATE ISLAND
X_STOP = SEA + 5200.0             # the jet's origin when it stops on the island
PALM_X = X_STOP + 3470.0
REX_I = X_STOP + 250.0            # Jerry on the island
AXI = X_STOP + 1130.0             # him on the island (the ask)
WATER_Y = FLOOR_Y + 120.0

# ================================================================ timeline
T_READ = 0.3
T_FLY0, T_FLY1 = 1.75, 2.95
T_TURN = 2.95; T_RUN = 3.15; T_RUN1 = 4.25
CUT_TM = 4.6; T_SKID = 5.15
T_LOOKC = 5.45; T_LOOKUS = 6.15
T_PULL = 6.55; POP_TOY = T_PULL + 2.1
T_STARE = 8.95
T_TOSS = 9.8; T_LAND = 10.25
T_P1, T_P2, T_P3 = 10.9, 11.55, 12.15
T_DOOR0, T_DOOR1 = 13.05, 13.55
CUT_DOOR = 13.9; T_WAVE = 14.15
CUT_TAKE = 15.25; T_TAILIN = 15.6; T_ROLL = 16.0; T_ROT = 17.05; T_GEARUP = 17.6
CUT_CAB = 18.5; T_DING1 = 18.85
T_UP1 = 19.35
T_DEMO = 20.85
T_DIP1 = 22.35; T_NOTICE1 = 22.95
DIPS = []                          # (t0 start tilting, t_fix when he pulls, max angle)
T_OVER = 33.8; T_GRAB = 36.75; T_SLAM = 37.25
CUT_SEA = 37.6
T_WATER = 38.2; SKIPS = [(38.2, 38.9, 900.0), (38.9, 39.5, 520.0), (39.5, 39.95, 240.0)]
T_SKID0, T_STOP = 39.95, 41.3
T_COCO0, T_BONK, T_COCO1 = 41.75, 42.05, 42.55
CUT_ISL = 42.8; T_ST0, T_ST1 = 42.95, 43.35
T_CORK = 43.55; T_JLAND = 44.15
CUT_TOP = 44.45
CUT_BOT = 45.05; T_NUT0, T_NUT1, T_NUT2 = 45.25, 46.0, 46.35
T_PICK = 46.5; T_EAT = 47.45; T_CRUNCH = 47.7
T_HATS = 48.55; T_TOSS2 = 48.9; T_HATLAND = 49.35
T_ASK = 49.6; ASK_HOLD = 5.4
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    if t < CUT_TM - FR: return "yard"
    if t < CUT_DOOR - FR: return "tarmac"
    if t < CUT_TAKE - FR: return "door"
    if t < CUT_CAB - FR: return "takeoff"
    if t < CUT_SEA - FR: return "cab"
    if t < CUT_ISL - FR: return "sea"
    if t < CUT_TOP - FR: return "island"
    if t < CUT_BOT - FR: return "itop"
    return "island"

# ================================================================ backyard
def flyover(cr, t):
    if not (T_FLY0 <= t < T_FLY1): return
    u = ramp(t, T_FLY0, T_FLY1, "linear")
    x = lerp(YD - 2200, YD + 3500, u)
    draw_jet(cr, x, -250, ang=-0.06, s=0.16, gear=0.0, t=t, engine=1.0, sid=61000)
    # its shadow sweeps the lawn
    sx = lerp(YD - 2600, YD + 3800, u)
    cr.save(); cr.translate(sx, FLOOR_Y + 60); cr.scale(1, 0.18)
    cr.arc(0, 0, 900, 0, 2 * math.pi); cr.set_source_rgba(0.1, 0.2, 0.1, 0.22); cr.fill()
    cr.restore()

def jerry_yard(cr, t):
    if t < T_TURN + 0.2:
        st = E41.jerry_st(look=(-1.0, 0.3), smile=0.5)
        if T_FLY0 + 0.3 <= t: st.update(look=(-0.2 + 1.0 * ramp(t, T_FLY0 + 0.3, T_FLY1), -1.0), mouth=0.3, smile=0.2)
        E41.draw_jerry(cr, t, REX_Y, -1 if t < T_TURN + 0.1 else 1, st, helmet_on=False)
    else:
        u = t - (T_TURN + 0.2)
        X = REX_Y + 700 * u + 900 * u * u
        st = E41.jerry_st(walk=u * 14, look=(1.0, 0.0), smile=0.6, mouth=0.2)
        E41.draw_jerry(cr, t, X, 1, st, helmet_on=False)

def hedge(cr, t):
    x = HEDGE_X
    rr = random.Random(7)
    sk_rect(cr, x, FLOOR_Y - 1350, x + 3000, FLOOR_Y + 20, 7, sid=61100, fill=(0.28, 0.52, 0.26))
    for k in range(26):
        cx = x + rr.uniform(-40, 2800); cy = FLOOR_Y - rr.uniform(80, 1300)
        sk_circ(cr, cx, cy, rr.uniform(120, 220), 5, sid=61110 + k, fill=(0.32 + rr.uniform(0, 0.08), 0.58, 0.30))

def yard_world(cr, t):
    E41.yard_world(cr, 60.0 + t)
    flyover(cr, t)
    E41.jerry_helmet(cr, 60.0 + t)
    jerry_yard(cr, t)

def yard_front(cr, t):
    hedge(cr, t)
    if t >= T_RUN1 - 0.15:
        u = ramp(t, T_RUN1 - 0.15, CUT_TM - 0.05)
        leaves(cr, t, HEDGE_X + 100, FLOOR_Y - 700, u, n=40, spread=1800)
        vx0, vy0, vx1, vy1 = O._visible(cr)
        cr.rectangle(vx0 - 100, vy0 - 100, vx1 - vx0 + 200, vy1 - vy0 + 200)
        cr.set_source_rgba(0.30, 0.55, 0.28, ramp(t, T_RUN1 + 0.05, CUT_TM - 0.05)); cr.fill()

def leaves(cr, t, x, y, u, n=30, spread=1500, seed=3, fall=0.0):
    rr = random.Random(seed)
    for k in range(n):
        a = rr.uniform(0, 2 * math.pi); r = spread * (0.3 + 0.7 * rr.random()) * u
        lx = x + r * math.cos(a) + 120 * math.sin(t * 3 + k)
        ly = y + r * math.sin(a) * 0.7 + fall
        sk_ell(cr, lx, ly, 34, 16, 3, rot=t * 4 + k, sid=61200 + k % 9, fill=(0.35, 0.62, 0.30))

# ================================================================ the tarmac
def grad_bands(y0, y1, c0, c1, n=16):
    return [(-99999 if i == 0 else y0 + (y1 - y0) * i / n, tuple(lerp(a, b, i / (n - 1)) for a, b in zip(c0, c1))) for i in range(n)]
SKY = grad_bands(-3500, 600, (0.44, 0.64, 0.93), (0.70, 0.85, 0.98))
def sky(cr, bands=SKY, bottom=None):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    for i, (y, c) in enumerate(bands):
        y1 = bands[i + 1][0] if i + 1 < len(bands) else (bottom if bottom is not None else vy1 + 200)
        top = max(y, vy0 - 100); bot = min(y1, vy1 + 100)
        if bot > top: cr.rectangle(vx0 - 100, top, vx1 - vx0 + 200, bot - top + 1); cr.set_source_rgb(*c); cr.fill()

def tower(cr, x, yb=FLOOR_Y, sid=62000):
    sk_rect(cr, x - 110, yb - 1900, x + 110, yb - 260, 6, sid=sid, fill=(0.85, 0.85, 0.82))
    sk_poly(cr, [(x - 330, yb - 1900), (x + 330, yb - 1900), (x + 260, yb - 2200), (x - 260, yb - 2200)], 6, sid=sid + 1,
            fill=(0.40, 0.58, 0.74))
    sk_rect(cr, x - 300, yb - 2280, x + 300, yb - 2200, 5, sid=sid + 2, fill=(0.85, 0.85, 0.82))
    sketch_line(cr, [(x, yb - 2280), (x, yb - 2480)], 6, sid=sid + 3)

def terminal(cr, x, yb=FLOOR_Y, sid=62100):
    w = 3400
    sk_rect(cr, x - w / 2, yb - 950, x + w / 2, yb - 260, 6, sid=sid, fill=(0.93, 0.93, 0.90))
    for k in range(12):
        xx = x - w / 2 + 120 + k * 270
        sk_rect(cr, xx, yb - 760, xx + 200, yb - 300, 4, sid=sid + 1 + k % 5, fill=(0.55, 0.72, 0.86))
    sk_rect(cr, x - 1050, yb - 1130, x + 1050, yb - 940, 5, sid=sid + 10, fill=(0.14, 0.16, 0.22))
    draw_text(cr, "PRIVATE TERMINAL", x, yb - 1035, 120, color=(235, 200, 110))

def tarmac_ground(cr, x0, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 100, FLOOR_Y - 300, vx1 - vx0 + 200, 160); cr.set_source_rgb(0.56, 0.74, 0.46); cr.fill()
    cr.rectangle(vx0 - 100, FLOOR_Y - 140, vx1 - vx0 + 200, 6000); cr.set_source_rgb(0.62, 0.63, 0.66); cr.fill()
    sketch_line(cr, [(vx0 - 100, FLOOR_Y - 140), (vx1 + 100, FLOOR_Y - 140)], 4, sid=62200, amp=0.2, alpha=0.5)
    k0 = int((vx0 - x0) // 700) - 1
    for k in range(k0, k0 + int((vx1 - vx0) // 700) + 4):
        xx = x0 + k * 700
        cr.rectangle(xx, FLOOR_Y + 150, 380, 40); cr.set_source_rgb(0.95, 0.80, 0.25); cr.fill()
        sk_circ(cr, xx + 350, FLOOR_Y - 150, 22, 3, sid=62210 + k % 5, fill=(0.98, 0.90, 0.45))

def stanchions(cr, t, sid=62300):
    xs = [TM - 760 + 400 * k for k in range(4)]
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        pts = [(a + (b - a) * u, FLOOR_Y - 280 + 70 * math.sin(math.pi * u)) for u in [j / 8 for j in range(9)]]
        sketch_line(cr, pts, 16, sid=sid + i, amp=0.1, color=(0.65, 0.10, 0.16))
    for i, x in enumerate(xs):
        sketch_line(cr, [(x, FLOOR_Y), (x, FLOOR_Y - 300)], 14, sid=sid + 10 + i, amp=0.1, color=GOLD)
        sk_circ(cr, x, FLOOR_Y - 305, 22, 4, sid=sid + 20 + i, fill=GOLD)
        sk_ell(cr, x, FLOOR_Y - 5, 55, 14, 3, sid=sid + 30 + i, fill=GOLD)

def carpet(cr):
    sk_poly(cr, [(TM - 900, FLOOR_Y - 20), (CE + 60, FLOOR_Y - 20), (CE + 120, FLOOR_Y + 70), (TM - 960, FLOOR_Y + 70)], 4, sid=62400,
            fill=(0.78, 0.12, 0.16))

def reserved_sign(cr, sid=62500):
    x = TM - 1000
    sketch_line(cr, [(x - 120, FLOOR_Y), (x, FLOOR_Y - 700)], 8, sid=sid, amp=0.1, color=GOLD)
    sketch_line(cr, [(x + 120, FLOOR_Y), (x, FLOOR_Y - 700)], 8, sid=sid + 1, amp=0.1, color=GOLD)
    sk_rect(cr, x - 260, FLOOR_Y - 900, x + 260, FLOOR_Y - 560, 5, sid=sid + 2, fill=(0.14, 0.16, 0.22))
    draw_text(cr, "RESERVED", x, FLOOR_Y - 810, 66, color=(235, 200, 110))
    draw_text(cr, "PRIVATE JET", x, FLOOR_Y - 720, 54, color=(255, 255, 255))
    draw_text(cr, "VIP ONLY", x, FLOOR_Y - 625, 44, color=(235, 200, 110))

def jet_scale(t):
    if t < T_P1: return 0.05
    s = 0.05
    for t0, b in ((T_P1, 0.16), (T_P2, 0.42), (T_P3, 1.0)):
        if t >= t0:
            s = s + (b - s) * L.back_out(min(1.0, (t - t0) / 0.22), 1.7)
    return s

def tarmac_jet(cr, t):
    m = mode(t)
    if m == "tarmac":
        if t < T_LAND: return
        s = jet_scale(t)
        draw_jet(cr, CE - STAIR_FOOT[0] * s, FLOOR_Y, s=s, door=ramp(t, T_DOOR0, T_DOOR1), t=t, sid=60000)
    elif m == "door":
        draw_jet(cr, CE - STAIR_FOOT[0], FLOOR_Y, s=1.0, door=1.0, t=t, sid=60000)
    elif m == "takeoff":
        X, Y, a, g, tl, dr = takeoff_state(t)
        draw_jet(cr, X, Y, ang=a, s=1.0, door=dr, gear=g, t=t, engine=1.0 if t >= T_TAILIN + 0.2 else 0.3, tail=tl, sid=60000)

def takeoff_state(t):
    X0 = CE - STAIR_FOOT[0]
    tl = 1.0 if t < T_TAILIN else max(0.0, 1.0 - (t - T_TAILIN) / 0.12)
    dr = 1.0 if t < T_TAILIN + 0.05 else 1.0 - ramp(t, T_TAILIN + 0.05, T_TAILIN + 0.35)
    if t < T_ROLL: return X0, FLOOR_Y, 0.0, 1.0, tl, dr
    u = t - T_ROLL
    X = X0 + 0.5 * 5200 * u * u
    a = -0.16 * smooth(ramp(t, T_ROT, T_ROT + 0.45))
    lift = 0.0
    if t > T_ROT + 0.2:
        v = t - (T_ROT + 0.2); lift = 900 * v * v + 1400 * v
    g = 1.0 - ramp(t, T_GEARUP, T_GEARUP + 0.4)
    return X, FLOOR_Y - lift, a, g, tl, dr

def tarmac_world(cr, t):
    sky(cr)
    for k, (x, y, s) in enumerate(((TM - 2500, 150, 2.4), (TM + 1800, -300, 3.0), (TM + 6200, 0, 2.6), (TM + 11000, -500, 3.2),
                                    (TM - 7000, -400, 3.0), (TM + 16000, 100, 2.8))):
        O.draw_cloud(cr, x, y, s=s)
    O.draw_hangar(cr, TM - 5200, yb=FLOOR_Y - 260, w=2600, h=1500)
    terminal(cr, TM - 1300, yb=FLOOR_Y)
    tower(cr, TM + 2900, yb=FLOOR_Y - 150)
    tower(cr, TM + 14000, yb=FLOOR_Y - 150, sid=62050)
    tarmac_ground(cr, TM, t)
    O.draw_windsock(cr, TM + 1500, yb=FLOOR_Y - 150, t=t * (6.0 if T_P3 <= t < T_P3 + 1.2 else 1.0), h=700)
    carpet(cr)
    reserved_sign(cr)
    tarmac_jet(cr, t)
    stanchions(cr, t)
    if mode(t) == "tarmac":
        jerry_tarmac(cr, t)

def jerry_tarmac(cr, t):
    if t < CUT_TM + 0.15: return
    if t < CUT_TM + 0.75:
        u = ramp(t, CUT_TM + 0.15, CUT_TM + 0.75)
        X = lerp(REX_T - 1500, REX_T, smooth(u)); st = E41.jerry_st(walk=t * 14 * (1 - u), look=(1.0, 0.0), smile=0.5)
        E41.draw_jerry(cr, t, X, 1, st, helmet_on=False); return
    X = REX_T; lift = 0.0; pitch = 0.0
    st = E41.jerry_st(look=(1.0, 0.2), smile=0.5)
    if T_STARE - 0.1 <= t < T_TOSS:           # leans in to look at the toy
        pitch = 0.12 * smooth(ramp(t, T_STARE - 0.1, T_STARE + 0.4)); st.update(look=(1.0, 0.6), mouth=0.15)
    if t >= T_TOSS: st.update(look=(1.0, 0.5))
    if t >= T_P2:                              # hops back as it grows
        u = ramp(t, T_P2, T_P2 + 0.45, "linear"); X = REX_T - 500 * smooth(u); lift = 260 * 4 * u * (1 - u)
        st.update(look=(1.0, -0.6), pupil=0.6, mouth=0.4, smile=0.0)
    if t >= T_P3 + 0.4: st.update(look=(1.0, -1.0), mouth=0.6, smile=0.0, pupil=0.7)
    E41.draw_jerry(cr, t, X, 1, st, lift=lift, pitch=pitch, helmet_on=False)

def toy_in_hand(cr, x, y, s, t, p):
    if t >= T_TOSS + 0.12: return
    hx, hy = p["rhand"]
    draw_jet(cr, hx + 425 * 0.05 * s, hy + 30, s=0.05 * s, t=t, sid=60500)

def toy_flight(cr, t, p):
    if not (T_TOSS + 0.12 <= t < T_LAND): return
    u = ramp(t, T_TOSS + 0.12, T_LAND, "linear")
    x0, y0 = TM + 220, FLOOR_Y - 490
    x = lerp(x0, CE - STAIR_FOOT[0] * 0.05, u); y = lerp(y0, FLOOR_Y, u) - 260 * 4 * u * (1 - u)
    draw_jet(cr, x, y, ang=0.3 * math.sin(u * 6), s=0.05, t=t, sid=60500)

# ================================================================ the cabin (cutaway)
def dip_angle(t):
    """nose-down angle (rad, + = nose down) while nobody is flying."""
    a = 0.0
    for t0, t1, amax in DIPS:
        if t0 <= t < t1 + 0.6:
            a = max(a, amax * smooth(ramp(t, t0, t1)) * (1 - smooth(ramp(t, t1 + 0.05, t1 + 0.6))))
    if t >= T_OVER - 0.8:
        a = max(a, 0.03 * ramp(t, T_OVER - 0.8, T_OVER))
    if T_OVER <= t < T_SLAM:
        a = max(a, 0.03 + 0.17 * smooth(ramp(t, T_OVER, T_OVER + 0.45)))
    if T_SLAM <= t:
        a = (0.20 * (1 - smooth(ramp(t, T_SLAM - 0.2, T_SLAM + 0.15)))) - 0.05 * smooth(ramp(t, T_SLAM, T_SLAM + 0.2))
    return a

def float_k(t):
    if T_OVER <= t < T_SLAM: return smooth(ramp(t, T_OVER + 0.1, T_OVER + 0.7))
    return 0.0

def dive_k(t):
    """0 sky .. 1 ocean filling the windows."""
    if t < T_OVER: return 0.0
    return smooth(ramp(t, T_OVER, T_OVER + 1.2)) * (1 - smooth(ramp(t, T_SLAM + 0.05, T_SLAM + 0.35)))

def win_col(t):
    k = dive_k(t)
    return (lerp(0.62, 0.18, k), lerp(0.80, 0.45, k), lerp(0.98, 0.72, k))

# hats: None / "pilot" / "att" / "both", from a list of (time, state)
HAT = []
def hat_state(t):
    st = None
    for t0, s in sorted(HAT, key=lambda h: h[0]):
        if t >= t0: st = s
    return st

def draw_pilot_cap(cr, x, y, s=1.0, ang=0.0, sid=63000):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_poly(cr, [(-118, 0), (-130, -70), (-90, -118), (90, -118), (138, -70), (118, 0)], 5, sid=sid, fill=NAVY)
    sk_rect(cr, -120, -18, 120, 10, 4, sid=sid + 1, fill=(0.10, 0.10, 0.12))
    sk_poly(cr, [(40, 4), (175, 22), (165, 40), (30, 22)], 4, sid=sid + 2, fill=(0.08, 0.08, 0.10))
    sk_circ(cr, 0, -62, 24, 3, sid=sid + 3, fill=GOLD)
    sketch_line(cr, [(-60, -62), (-28, -62)], 4, sid=sid + 4, color=GOLD, amp=0.1)
    sketch_line(cr, [(28, -62), (60, -62)], 4, sid=sid + 5, color=GOLD, amp=0.1)
    cr.restore()

def draw_att_hat(cr, x, y, s=1.0, ang=0.0, sid=63100):
    cr.save(); cr.translate(x, y); cr.rotate(ang - 0.12); cr.scale(s, s)
    sk_rect(cr, -82, -78, 82, 0, 5, sid=sid, fill=(0.80, 0.14, 0.18))
    cr.rectangle(-82, -26, 164, 16); cr.set_source_rgb(*GOLD); cr.fill()
    sk_ell(cr, 0, -78, 82, 16, 4, sid=sid + 1, fill=(0.86, 0.20, 0.24))
    cr.restore()

def draw_hats_on(cr, t, p, st):
    hx, hy = p["head"]; tl = p.get("tilt", 0.0)
    bx, by = hx + 110 * math.sin(tl), hy - 96
    if st in ("pilot", "both"):
        draw_pilot_cap(cr, bx, by, 1.0, tl, sid=63000)
        by -= 100
    if st in ("att", "both"):
        draw_att_hat(cr, bx + 10, by + 4, 1.0, tl, sid=63100)

def nut_pts(cr, x, y, s=1.0, sid=63300, ang=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_ell(cr, 0, 0, 26 * s, 17 * s, 3, sid=sid, fill=(0.80, 0.62, 0.36))
    cr.restore()

def bowl_x(t):
    return XTAB + max(-150, min(160, 2600 * dip_angle(t)))

def nuts_level(t):
    return ramp(t, T_POUR0, T_POUR1)

FLOAT_NUTS = [(random.Random(k).uniform(-200, 200), random.Random(k + 50).uniform(-150, 50), random.Random(k + 99).uniform(0, 6))
              for k in range(9)]

def cabin_interior(cr, lw, t):
    """drawn in jet-local coords inside the cutaway clip."""
    fk = float_k(t)
    # bulkhead between cabin and cockpit, with an opening
    sk_rect(cr, 1700, F_TOP, 1780, F_FLOOR, lw, sid=64000, fill=(0.80, 0.70, 0.56))
    cr.rectangle(1702, -1500, 76, 970); cr.set_source_rgb(0.95, 0.91, 0.83); cr.fill()
    # seatbelt sign + call light over the bulkhead
    on = t < T_DING1
    sk_rect(cr, 1450, -1700, 1660, -1600, lw, sid=64010, fill=(0.98, 0.90, 0.40) if on else (0.60, 0.60, 0.62))
    sketch_line(cr, [(1500, -1650), (1610, -1650)], lw * 1.5, sid=64011, amp=0.1)
    if any(a <= t < a + 1.0 for a in CALLS):
        sk_circ(cr, 1380, -1650, 34, lw, sid=64012, fill=(0.40, 0.70, 1.0))
    # galley: the nut tin shelf + the hat hook on the bulkhead
    sk_rect(cr, 1450, -1000, 1690, -960, lw, sid=64020, fill=(0.70, 0.60, 0.48))
    hk = hat_state(t)
    hook_x, hook_y = XP_HOOK - 10, -1330
    sketch_line(cr, [(hook_x - 70, hook_y), (hook_x + 70, hook_y)], lw * 1.5, sid=64030, amp=0.1)
    if fk < 0.05 and t < T_OVER:
        if hk not in ("pilot", "both"): draw_pilot_cap(cr, hook_x - 40, hook_y + 125, 0.75, 0.0, sid=64040)
        if hk not in ("att", "both"): draw_att_hat(cr, hook_x + 70, hook_y + 85, 0.75, 0.0, sid=64050)
    # passenger recliner (behind him)
    for x in (XR,):
        sk_rect(cr, x - 210, -1350, x + 210, F_FLOOR - 230, lw * 1.2, sid=64100, fill=(0.90, 0.80, 0.62))
        sk_rect(cr, x - 260, F_FLOOR - 300, x + 260, F_FLOOR - 160, lw * 1.2, sid=64101, fill=(0.86, 0.75, 0.56))
        sk_rect(cr, x - 300, F_FLOOR - 420, x - 220, F_FLOOR - 140, lw, sid=64102, fill=(0.84, 0.72, 0.52))
        sk_rect(cr, x + 220, F_FLOOR - 420, x + 300, F_FLOOR - 140, lw, sid=64103, fill=(0.84, 0.72, 0.52))
        sk_rect(cr, x - 60, F_FLOOR - 160, x + 60, F_FLOOR, lw, sid=64104, fill=(0.55, 0.55, 0.58))
        sk_circ(cr, x + 262, F_FLOOR - 435, 20, lw, sid=64105, fill=(0.40, 0.70, 1.0) if any(a <= t < a + 1.0 for a in CALLS) else (0.8, 0.8, 0.8))
    # table + bowl
    sk_rect(cr, XTAB - 190, F_FLOOR - 440, XTAB + 190, F_FLOOR - 410, lw, sid=64200, fill=(0.62, 0.42, 0.26))
    sketch_line(cr, [(XTAB, F_FLOOR - 410), (XTAB, F_FLOOR)], lw * 2, sid=64201, amp=0.1, color=(0.5, 0.5, 0.54))
    if fk < 0.05:
        bx = bowl_x(t)
        lv = nuts_level(t)
        if lv > 0.01 and t < T_OVER:
            for k in range(int(9 * lv)):
                nut_pts(cr, bx - 60 + 30 * (k % 5), F_FLOOR - 470 - 22 * (k // 5), 1.0, sid=63310 + k)
        sk_poly(cr, [(bx - 100, F_FLOOR - 470), (bx + 100, F_FLOOR - 470), (bx + 60, F_FLOOR - 440), (bx - 60, F_FLOOR - 440)], lw,
                sid=64210, fill=(0.85, 0.86, 0.90))
    # cockpit: seat, panel, windscreen view
    sk_poly(cr, [(2560, -1700), (3000, -1460), (3020, -1280), (2520, -1340)], lw * 1.2, sid=64300, fill=win_col(t))
    if dive_k(t) > 0.2:
        for k in range(3):
            yy = -1450 + 60 * k + 40 * math.sin(t * 6 + k)
            sketch_line(cr, [(2620, yy), (2950, yy - 20)], lw * 1.2, sid=64310 + k, amp=0.4, color=(1, 1, 1), alpha=dive_k(t))
    sk_rect(cr, 2380, -1250, 2950, -1000, lw * 1.2, sid=64320, fill=(0.22, 0.22, 0.26))
    for k in range(4):
        sk_circ(cr, 2470 + 130 * k, -1130, 42, lw, sid=64330 + k, fill=(0.85, 0.90, 0.85))
        a = 0.8 * math.sin(t * (2 + k)) + (2.0 * dive_k(t) if k == 1 else 0.0)
        sketch_line(cr, [(2470 + 130 * k, -1130), (2470 + 130 * k + 32 * math.sin(a), -1130 - 32 * math.cos(a))], lw, sid=64340 + k, amp=0.1)
    sk_rect(cr, XP_SEAT - 190, -1330, XP_SEAT + 150, F_FLOOR - 230, lw * 1.2, sid=64400, fill=(0.40, 0.30, 0.24))
    sk_rect(cr, XP_SEAT - 220, F_FLOOR - 300, XP_SEAT + 200, F_FLOOR - 170, lw * 1.2, sid=64401, fill=(0.36, 0.27, 0.22))
    sk_rect(cr, XP_SEAT - 50, F_FLOOR - 170, XP_SEAT + 40, F_FLOOR, lw, sid=64402, fill=(0.55, 0.55, 0.58))
    # Jerry at the back (head under the ceiling), copies the demo with tiny arms
    jerry_cabin(cr, t, lw)
    # floating stuff in zero-g (in local coords)
    if fk > 0.01:
        for k, (dx, dy, ph) in enumerate(FLOAT_NUTS):
            nut_pts(cr, XTAB + dx + 60 * math.sin(t * 1.3 + ph), F_FLOOR - 500 + dy - 500 * fk + 40 * math.sin(t * 1.7 + ph), 1.0,
                    sid=63320 + k, ang=t * 2 + ph)
        bx, by = XTAB + 100 * math.sin(t * 0.9), F_FLOOR - 480 - 380 * fk
        cr.save(); cr.translate(bx, by); cr.rotate(0.6 * math.sin(t * 1.1))
        sk_poly(cr, [(-100, 0), (100, 0), (60, 30), (-60, 30)], lw, sid=64212, fill=(0.85, 0.86, 0.90)); cr.restore()
        draw_pilot_cap(cr, 1450 + 120 * math.sin(t * 1.2), -1250 + 60 * math.sin(t * 1.9), 0.8, t * 1.5, sid=64060)
        draw_att_hat(cr, 1250 + 100 * math.sin(t * 1.5 + 1), -1400 + 70 * math.sin(t * 1.4), 0.8, -t * 1.3, sid=64070)
    elif t >= T_SLAM:
        # everything slammed down: nuts on the carpet, hats on the floor (he grabs them later)
        for k in range(9):
            nut_pts(cr, 700 + 150 * k, F_FLOOR - 15, 1.0, sid=63330 + k)
        draw_pilot_cap(cr, 1350, F_FLOOR - 10, 0.8, 0.2, sid=64060)
        draw_att_hat(cr, 1150, F_FLOOR - 5, 0.8, -0.3, sid=64070)

JX_CAB = -230.0
def jerry_cabin(cr, t, lw):
    st = E41.jerry_st(look=(1.0, 0.2), smile=0.5)
    pitch = 0.55; lift = 0.0
    if T_DEMO <= t < T_DEMO + 2.0:
        st.update(arms=0.6 + 0.4 * math.sin(t * 9), look=(1.0, 0.1), mouth=0.1)
    if any(t0 <= t < t1 + 0.6 for t0, t1, a in DIPS): st.update(look=(1.0, 0.5), worry=0.6, smile=0.1)
    fk = float_k(t)
    if fk > 0.01:
        lift = 260 * fk + 30 * math.sin(t * 2); st.update(look=(1.0, -0.3), pupil=0.6, mouth=0.4, smile=0.0, worry=0.9, sweat=1.0)
        pitch = 0.55 + 0.06 * math.sin(t * 2)
    cr.save()
    # Jerry is drawn in world coords by draw_trex: undo the local origin (the cutaway origin is (CX, FLOOR_Y + 530))
    cr.translate(-CX, -(FLOOR_Y - F_FLOOR))
    E41.draw_jerry(cr, t, CX + JX_CAB, 1, st, lift=lift, pitch=pitch, helmet_on=False)
    cr.restore()

def cab_angle_pivot(t):
    return (L.x_track.at(t) + 540.0 if L.x_track else CX + XP_SEAT, FLOOR_Y)

def cab_world(cr, t):
    # sky (or the ocean rushing up in the dive) behind the cutaway
    dk = dive_k(t)
    sky(cr, grad_bands(-2600, 1800, (0.42, 0.62, 0.92), (0.66, 0.83, 0.98)))
    vx0, vy0, vx1, vy1 = O._visible(cr)
    if dk > 0.01:
        sea_top = lerp(vy1 + 200, vy0 + 600, dk)
        cr.rectangle(vx0 - 100, sea_top, vx1 - vx0 + 200, vy1 - sea_top + 300); cr.set_source_rgb(0.16, 0.44, 0.70); cr.fill()
        for k in range(14):
            yy = sea_top + 120 + ((k * 260 - t * 2600) % 4000)
            if yy < vy1 + 100:
                sketch_line(cr, [(vx0 + 200 * (k % 5), yy), (vx0 + 200 * (k % 5) + 500, yy - 30)], 6, sid=64500 + k % 7, amp=0.4,
                            color=(1, 1, 1), alpha=0.7)
    speed = 6000.0
    rr = random.Random(42)
    for k in range(9):
        bx = rr.uniform(0, 9000); by = rr.uniform(-1800, 2200)
        x = vx0 - 1500 + ((bx - t * speed) % 9000)
        y = by - 2500 * dk * (t - T_OVER if t > T_OVER else 0.0) % 4000 if dk > 0.01 else by
        O.draw_cloud(cr, x, y, s=rr.uniform(2.2, 3.4), alpha=0.95)
    for k in range(6):   # speed streaks
        yy = -1400 + 650 * k
        x = vx1 - ((t * 9000 + k * 977) % (vx1 - vx0 + 2000))
        sketch_line(cr, [(x, yy), (x + 600, yy)], 5, sid=64600 + k, amp=0.2, color=(1, 1, 1), alpha=0.6)
    ang = dip_angle(t)
    px, py = cab_angle_pivot(t)
    cr.save(); cr.translate(px, py); cr.rotate(ang); cr.translate(-px, -py)
    draw_jet(cr, CX, FLOOR_Y - F_FLOOR, mode="cut", t=t, win=win_col(t), gear=0.0, engine=1.0,
             interior=lambda c, lw: cabin_interior(c, lw, t), sid=60000)
    cr.restore()

def yoke(cr, t, p):
    """the yoke in front of his seat; moves forward by itself when nobody holds it."""
    ang = dip_angle(t)
    px, py = cab_angle_pivot(t)
    hold = held_yoke(t)
    bx = CX + XP_SEAT + 170
    push = 60 * min(1.0, ang / 0.06) if not hold else 0.0
    hx, hy = (p["rhand"] if hold else (bx + 40 + push, FLOOR_Y - 420))
    cr.save(); cr.translate(px, py); cr.rotate(ang); cr.translate(-px, -py)
    sketch_line(cr, [(bx + 60, FLOOR_Y), (bx + 40, FLOOR_Y - 250), (hx, hy + 20)], 22, sid=64700, amp=0.1, color=(0.35, 0.35, 0.38))
    sk_rect(cr, hx - 70, hy - 20, hx + 70, hy + 20, 4, sid=64701, fill=(0.20, 0.20, 0.22))
    sk_rect(cr, hx - 85, hy - 70, hx - 55, hy + 30, 4, sid=64702, fill=(0.20, 0.20, 0.22))
    sk_rect(cr, hx + 55, hy - 70, hx + 85, hy + 30, 4, sid=64703, fill=(0.20, 0.20, 0.22))
    cr.restore()

HOLD_YOKE = []
def held_yoke(t):
    return any(a <= t < b for a, b in HOLD_YOKE)

CALLS = []
T_POUR0, T_POUR1 = 0.0, 0.0
NUT_HAND = []      # (t0, t1): the one nut is in his hand

# ================================================================ sea + island
def sea_world(cr, t, near=False):
    sky(cr, grad_bands(-3000, FLOOR_Y - 600, (0.40, 0.62, 0.94), (0.74, 0.89, 0.99)), bottom=FLOOR_Y - 600)
    vx0, vy0, vx1, vy1 = O._visible(cr)
    for k, (x, y, s) in enumerate(((SEA - 6000, -500, 4.0), (SEA - 1000, 200, 3.0), (SEA + 4000, -300, 4.0), (SEA + 9000, 100, 3.2),
                                    (SEA - 11000, 0, 3.4))):
        O.draw_cloud(cr, x, y, s=s)
    cr.rectangle(vx0 - 100, FLOOR_Y - 600, vx1 - vx0 + 200, 6000); cr.set_source_rgb(0.20, 0.50, 0.76); cr.fill()
    cr.rectangle(vx0 - 100, FLOOR_Y - 600, vx1 - vx0 + 200, 260); cr.set_source_rgb(0.28, 0.58, 0.82); cr.fill()
    rr = random.Random(9)
    for k in range(40):
        x = rr.uniform(SEA - 14000, SEA + 14000); y = rr.uniform(FLOOR_Y - 500, FLOOR_Y + 1400)
        x += 80 * math.sin(t * 1.5 + k)
        sketch_line(cr, [(x, y), (x + 180, y - 18), (x + 360, y)], 5, sid=65000 + k % 7, amp=0.3, color=(1, 1, 1), alpha=0.55)
    island(cr, t)

def island(cr, t):
    x0, x1 = X_STOP - 2300, PALM_X + 900
    sk_poly(cr, [(x0 - 500, WATER_Y + 160), (x0, FLOOR_Y - 250), (x0 + 300, FLOOR_Y - 280), (x1 - 300, FLOOR_Y - 280), (x1, FLOOR_Y - 250),
                 (x1 + 500, WATER_Y + 160)], 7, sid=65100, fill=(0.95, 0.86, 0.62))
    for k in range(30):
        gx = x0 + 200 + k * 260
        sk_ell(cr, gx, FLOOR_Y - 120 + (k * 53) % 200, 18, 6, 2, sid=65120 + k % 5, fill=(0.85, 0.74, 0.50))
    cr.rectangle(x0 - 600, FLOOR_Y + 40, x1 - x0 + 1200, 2000); cr.set_source_rgb(0.92, 0.82, 0.56); cr.fill()
    sketch_line(cr, [(x0 - 500, WATER_Y + 160), (x1 + 500, WATER_Y + 160)], 6, sid=65101, amp=0.4, color=(1, 1, 1), alpha=0.8)
    cr.rectangle(x0 - 3000, WATER_Y + 170, x1 - x0 + 6000, 4000); cr.set_source_rgb(0.20, 0.50, 0.76); cr.fill()
    # PRIVATE ISLAND sign
    sx = PALM_X + 500
    sketch_line(cr, [(sx, FLOOR_Y), (sx, FLOOR_Y - 520)], 12, sid=65110, amp=0.2, color=(0.5, 0.36, 0.22))
    sk_rect(cr, sx - 300, FLOOR_Y - 760, sx + 300, FLOOR_Y - 500, 5, sid=65111, fill=(0.82, 0.66, 0.44))
    draw_text(cr, "PRIVATE", sx, FLOOR_Y - 680, 74, color=(60, 40, 25))
    draw_text(cr, "ISLAND", sx, FLOOR_Y - 590, 74, color=(60, 40, 25))
    # the palm (wobbles when the nose taps it)
    b = 0.0
    if t >= T_STOP: b = 0.25 * math.exp(-(t - T_STOP) * 2.5) * math.sin((t - T_STOP) * 14)
    O.draw_palm(cr, PALM_X, t=t, h=820, bend=b, yb=FLOOR_Y, s=2.2, sid=65200)

def sea_state(t):
    """(X, Y, ang, gear) of the jet in the dive/skip/skid shot."""
    if t < T_WATER:
        u = ramp(t, CUT_SEA, T_WATER)
        X = lerp(SEA - 10500, SEA - 5200, u)
        Y = lerp(FLOOR_Y - 2600, WATER_Y + 450, smooth(u * 0.5 + 0.5) if u > 0 else 0)
        Y = lerp(FLOOR_Y - 2600, WATER_Y + 450, 1 - (1 - u) ** 2)
        return X, Y, 0.22 * (1 - u) - 0.04 * u, 0.0
    xs = [SEA - 5200, SEA - 2100, SEA + 600, SEA + 2700]
    for i, (a, b, h) in enumerate(SKIPS):
        if a <= t < b:
            u = ramp(t, a, b, "linear")
            X = lerp(xs[i], xs[i + 1], u)
            base = WATER_Y + 450 if i < 2 else lerp(WATER_Y + 450, FLOOR_Y, u)
            return X, base - h * 4 * u * (1 - u), -0.10 * math.cos(math.pi * u), smooth(ramp(t, 39.45, 39.8))
    if t < T_STOP:
        u = ramp(t, T_SKID0, T_STOP, "linear")
        q = 1 - (1 - u) ** 2
        return lerp(xs[3], X_STOP, q), FLOOR_Y, 0.03 * math.sin(t * 30) * (1 - u), 1.0
    rock = 0.0
    if t >= T_CORK: rock = 0.03 * math.exp(-(t - T_CORK) * 3) * math.sin((t - T_CORK) * 12)
    return X_STOP, FLOOR_Y, rock, 1.0

def sea_fx(cr, t):
    X, Y, a, g = sea_state(t)
    for (t0, t1, h) in [(T_WATER, 0, 0)] + [(b, 0, 0) for a_, b, h_ in SKIPS[:2]]:
        if t0 <= t < t0 + 0.9:
            q = ramp(t, t0, t0 + 0.9)
            for k in range(9):
                ang = math.pi + 0.3 + 0.25 * k
                r = 300 + 1700 * q
                sx = X - 600 + r * math.cos(ang) * 0.9 - 400 * k * q
                sy = WATER_Y - r * 0.8 * abs(math.sin(ang)) * (1 - q) * 1.4 + 900 * q * q
                sk_circ(cr, sx, sy, 90 + 40 * (k % 3), 4, sid=65300 + k, fill=(0.85, 0.94, 1.0), alpha=1 - q)
    if T_WATER <= t < SKIPS[1][0]:  # rooster tail while skimming
        pass
    if T_SKID0 <= t < T_STOP + 0.5:
        q = ramp(t, T_SKID0, T_STOP + 0.5)
        for k in range(8):
            O.draw_smoke_puff(cr, X - 700 - 260 * k, FLOOR_Y - 60 - 40 * k * (1 - q), 160 + 70 * k * q, alpha=0.8 * (1 - q),
                              dark=-0.0)
    # coconut
    if T_COCO0 <= t:
        if t < T_BONK:
            u = ramp(t, T_COCO0, T_BONK, "inn"); cx, cy = PALM_X - 60, lerp(FLOOR_Y - 1700, FLOOR_Y - 1180, u)
        elif t < T_COCO1:
            u = ramp(t, T_BONK, T_COCO1, "linear"); cx = lerp(PALM_X - 60, PALM_X + 350, u); cy = lerp(FLOOR_Y - 1180, FLOOR_Y - 60, u) - 350 * 4 * u * (1 - u)
        else:
            cx, cy = PALM_X + 350, FLOOR_Y - 60
        sk_circ(cr, cx, cy, 60, 5, sid=65400, fill=(0.50, 0.34, 0.20))
        if T_BONK <= t < T_BONK + 0.3:
            L.burst_lines(cr, PALM_X - 60, FLOOR_Y - 1180, (t - T_BONK) / 0.3, r0=80, r1=200, n=8, sid=65401)

def island_jet(cr, t):
    X, Y, a, g = sea_state(t)
    door = 0.0
    if t >= T_ST0: door = ramp(t, T_ST0, T_ST1)
    tl = 0.0
    if T_ST1 <= t < T_CORK: tl = 0.0
    draw_jet(cr, X, Y, ang=a, s=1.0, door=door, gear=g, t=t, engine=1.0 if t < T_STOP else 0.0, sid=60000)
    if mode(t) == "sea": sea_fx(cr, t)
    elif t >= T_COCO1: sk_circ(cr, PALM_X + 350, FLOOR_Y - 60, 60, 5, sid=65400, fill=(0.50, 0.34, 0.20))

def jerry_island(cr, t):
    if t < T_CORK: return
    st = E41.jerry_st(look=(1.0, 0.0), smile=0.5)
    lift = 0.0
    if t < T_JLAND:
        u = ramp(t, T_CORK, T_JLAND, "linear")
        X = lerp(X_STOP + 2150, REX_I, u); lift = 600 + 700 * 4 * u * (1 - u) - 600 * u
        st.update(look=(-1.0, -0.4), pupil=0.6, mouth=0.4, smile=0.2)
        face = -1
    else:
        X = REX_I; face = 1
        if t >= T_PICK: st.update(look=(1.0, 0.3), smile=0.6)
    E41.draw_jerry(cr, t, X, face, st, lift=lift, helmet_on=False)
    if T_JLAND <= t < T_JLAND + 0.6:
        q = ramp(t, T_JLAND, T_JLAND + 0.6)
        for j in range(6):
            O.draw_smoke_puff(cr, REX_I - 600 + 240 * j, FLOOR_Y - 60 - 80 * q, 150 + 120 * q, alpha=0.8 * (1 - q), dark=-0.1)
    if T_CORK <= t < T_CORK + 0.5:
        q = ramp(t, T_CORK, T_CORK + 0.5)
        draw_text(cr, "POP!", X_STOP + 2150, FLOOR_Y - 2000, 200, alpha=1 - q, color=(200, 40, 40))

def nut_on_island(cr, t):
    """the one lost nut: rolls out of the door, down the stairs, to his feet."""
    if not (T_NUT0 <= t < T_PICK + 0.25): return
    top = (X_STOP + STAIR_HINGE[0], FLOOR_Y + F_FLOOR)
    foot = (X_STOP + STAIR_FOOT[0], FLOOR_Y)
    end = (AXI + 110, FLOOR_Y)
    if t < T_NUT1:
        u = ramp(t, T_NUT0, T_NUT1, "linear")
        steps = 5; k = min(steps - 1, int(u * steps)); f = u * steps - k
        x = lerp(top[0], foot[0], (k + f) / steps); y = lerp(top[1], foot[1], (k + 1) / steps) - 60 * math.sin(math.pi * f)
    elif t < T_NUT2:
        u = smooth(ramp(t, T_NUT1, T_NUT2)); x, y = lerp(foot[0], end[0], u), FLOOR_Y
    else:
        x, y = end
    nut_pts(cr, x, y - 17, 1.3, sid=63350, ang=-x / 30.0)

def hats_toss(cr, t):
    if not (T_TOSS2 <= t < T_HATLAND + 0.1): return
    u = ramp(t, T_TOSS2, T_HATLAND, "linear")
    a = (AXI, FLOOR_Y - 950); b = (X_STOP + 2150, FLOOR_Y - 1100)
    x = lerp(a[0], b[0], u); y = lerp(a[1], b[1], u) - 500 * 4 * u * (1 - u)
    draw_pilot_cap(cr, x, y, 1.0, u * 6, sid=63010); draw_att_hat(cr, x + 40, y - 90, 1.0, -u * 5, sid=63110)

def island_world(cr, t):
    sea_world(cr, t)
    island_jet(cr, t)
    if mode(t) in ("island", "itop"):
        jerry_island(cr, t)

# ================================================================ hooks + props
def float_hook(t, p):
    fk = float_k(t)
    if fk > 0.001:
        dy = -240 * fk + 25 * math.sin(t * 2.6)
        for k in L.JOINTS: p[k] = (p[k][0], p[k][1] + dy)
        if T_SWIM0 <= t < T_GRAB:
            ph = (t - T_SWIM0) * 7.0
            for side, k in ((1, "rhand"), (-1, "lhand")):
                q = ph + (0 if side > 0 else math.pi)
                p[k] = (p["neck"][0] + 150 + 120 * math.cos(q), p["neck"][1] + 60 + 90 * math.sin(q))
            p["lfoot"] = (p["lfoot"][0] - 30 * math.sin(ph * 1.3), p["lfoot"][1]); p["rfoot"] = (p["rfoot"][0] + 30 * math.sin(ph * 1.3), p["rfoot"][1])
    return p

T_SWIM0 = 35.0

def hook_main(t, p):
    m = mode(t)
    if m in ("takeoff", "sea"):
        p["show"] = 0.0
    if m == "island" and t < CUT_BOT - FR:
        p["show"] = 0.0
    if m == "tarmac" and T_TOSS <= t < T_TOSS + 0.25:
        pass
    return float_hook(t, p)

def held_nut(t):
    return any(a <= t < b for a, b in NUT_HAND)

def props_front(cr, t, p, ly):
    m = mode(t)
    if ly == "back":
        return
    if m == "yard":
        yard_front(cr, t)
    if m == "tarmac":
        toy_flight(cr, t, p)
        if T_LAND <= t < T_LAND + 0.3: L.burst_lines(cr, CE - 20, FLOOR_Y - 40, (t - T_LAND) / 0.3, r0=30, r1=90, n=6, sid=66000)
        for t0, r in ((T_P1, 500), (T_P2, 1200), (T_P3, 3000)):
            if t0 <= t < t0 + 0.4:
                s = jet_scale(t0 + 0.4)
                cx, cy = CE + (-400 - STAIR_FOOT[0]) * s, FLOOR_Y - 1000 * s
                L.burst_lines(cr, cx, cy, (t - t0) / 0.4, r0=r * 0.9, r1=r * 1.5, n=12, sid=66010, width=5 / max(0.13, s * 0.5))
                O.draw_smoke_puff(cr, CE - 900 * s, FLOOR_Y - 40, 400 * s + 100, alpha=0.8 * (1 - (t - t0) / 0.4), dark=0.0)
        if CUT_TM <= t < CUT_TM + 1.2:
            leaves(cr, t, TM - 300, FLOOR_Y - 900, 1.0, n=26, spread=1400, fall=900 * ramp(t, CUT_TM, CUT_TM + 1.2), seed=5)
    show = p.get("show", 1.0) >= 0.5
    if m == "cab":
        yoke(cr, t, p)
        if show:
            hs = hat_state(t) if float_k(t) < 0.05 else None
            draw_hats_on(cr, t, p, hs)
            if held_nut(t):
                hx, hy = p["rhand"]; nut_pts(cr, hx + 10, hy - 30, 1.2, sid=63350)
            if TIN0 <= t < T_POUR1 + 0.1:
                hx, hy = p["rhand"]
                sk_rect(cr, hx - 50, hy - 120, hx + 50, hy + 10, 4, sid=66100, fill=(0.80, 0.82, 0.86))
                draw_text(cr, "NUTS", hx, hy - 55, 30, color=(120, 60, 20))
                if T_POUR0 <= t < T_POUR1:
                    for k in range(5):
                        q = ((t * 3 + k / 5) % 1.0)
                        nut_pts(cr, hx + 20 + 10 * k, hy + 20 + 200 * q, 0.9, sid=63360 + k)
            if TOWEL0 <= t < TOWEL1:
                hx, hy = p["rhand"]
                sk_rect(cr, hx - 30, hy - 60, hx + 120, hy + 10, 4, sid=66110, fill=(1, 1, 1))
                for k in range(3):
                    q = ((t * 1.5 + k / 3) % 1.0)
                    sketch_line(cr, [(hx + 20 + 40 * k, hy - 70 - 120 * q), (hx + 40 + 40 * k, hy - 130 - 120 * q)], 4, sid=66111 + k,
                                amp=0.5, alpha=0.6 * (1 - q))
            for t0, t1 in BLUR:
                if t0 <= t < t1:
                    hx, hy = p["hip"]
                    for k in range(3):
                        L.motion_lines(cr, hx - 260 if BLUR_DIR.get(t0, 1) > 0 else hx + 260, hy - 300 + 200 * k,
                                       math.pi if BLUR_DIR.get(t0, 1) > 0 else 0.0, n=2, length=140, sid=66200 + k, width=5)
        # the one nut floating in zero-g
        if T_OVER <= t < T_SLAM:
            nx, ny = float_nut(t, p)
            nut_pts(cr, nx, ny, 1.3, sid=63350, ang=t * 3)
    if m == "itop" and show:
        draw_hats_on(cr, t, p, "both")
    if m == "island":
        nut_on_island(cr, t)
        if show:
            if t < T_TOSS2: draw_hats_on(cr, t, p, "both" if t < T_HATS + 0.15 else None)
            if T_HATS + 0.15 <= t < T_TOSS2:
                hx, hy = p["rhand"]
                draw_pilot_cap(cr, hx, hy - 10, 1.0, 0.0, sid=63010); draw_att_hat(cr, hx + 30, hy - 100, 1.0, 0.0, sid=63110)
            hats_toss(cr, t)
            if held_nut(t):
                hx, hy = p["rhand"]; nut_pts(cr, hx + 8, hy - 28, 1.3, sid=63350)
            if T_CRUNCH <= t < T_CRUNCH + 0.4:
                hx, hy = p["head"]; q = ramp(t, T_CRUNCH, T_CRUNCH + 0.4)
                for k in range(4):
                    nut_pts(cr, hx + 60 + 40 * k, hy + 60 + 250 * q * q, 0.4, sid=63370 + k)

def float_nut(t, p):
    hx0, hy0 = (CX + XR + 60, FLOOR_Y - 640)
    keys = [(T_OVER, (hx0, hy0)), (T_OVER + 1.0, (CX + XR + 400, FLOOR_Y - 1150)), (T_SWIM0 + 0.8, None),
            (T_SLAM, (CX + XP_SEAT - 300, FLOOR_Y - 1250))]
    if t < keys[1][0]:
        u = smooth(ramp(t, keys[0][0], keys[1][0])); return lerp(hx0, keys[1][1][0], u), lerp(hy0, keys[1][1][1], u)
    hx, hy = p["head"]
    near = (hx + 150, hy - 40)
    if t < keys[2][0]:
        u = smooth(ramp(t, keys[1][0], keys[2][0])); return lerp(keys[1][1][0], near[0], u), lerp(keys[1][1][1], near[1], u)
    u = smooth(ramp(t, keys[2][0], keys[3][0])); return lerp(near[0], keys[3][1][0], u), lerp(near[1], keys[3][1][1], u)

TIN0 = 0.0; TOWEL0 = TOWEL1 = 0.0
BLUR = []; BLUR_DIR = {}

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=YD - 540)
S.auto_blinks = True
S.floor = False
S.card("tripod843d", "Get a private jet", "0", t0=0.3)
CAM_A = cam(YD + 120, 0.52, fs=1655)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_main)
deadpan_pull = E35.deadpan_pull

# ---------------------------------------------------------------- A: backyard
S.read_card(T_READ, react="deadpan", lines=1)
S.sfx(T_FLY0, snd("jet_by.wav"), 0.10); S.shake(T_FLY0 + 0.4, 0.8, 6)
S.camera(T_FLY0, *cam(YD + 500, 0.44, fs=1700), 1.0)
S.set(T_FLY0 + 0.3, "stand", "deadpan", dur=0.3, look=(-0.6, -0.9), lid=0.25)
S.set(T_FLY0 + 0.75, "stand", "deadpan", dur=0.45, look=(0.9, -0.9), lid=0.2, tilt=-0.08)
S.set(T_TURN, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.3)
S.run_to(T_RUN, HEDGE_X - 200 - 540, dur=T_RUN1 - T_RUN)
S.camera(T_RUN, *cam(HEDGE_X - 600, 0.42, fs=1690), T_RUN1 - T_RUN)
S.sfx(T_RUN + 0.1, "whoosh", 0.05, dur=0.5)
for k in range(4): S.sfx(T_RUN + 0.25 + 0.3 * k, "thud", 0.04)
S.sfx(T_RUN1 - 0.05, "rummage", 0.10, dur=0.5); S.sfx(T_RUN1, "thud", 0.08)

# ---------------------------------------------------------------- B: the tarmac
CAM_T = cam(TM + 80, 0.50, fs=1650)
S.cut(CUT_TM - FR, cam=CAM_T, x=TM - 1300 - 540)
S.set(CUT_TM - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.3, run=1.0)
S.x = TM - 1300 - 540
S.run_to(CUT_TM, TM - 540, dur=T_SKID - CUT_TM)
S.sfx(T_SKID - 0.1, "skid", 0.06, dur=0.4)
S.sfx(CUT_TM + 0.4, "thud", 0.05); S.sfx(CUT_TM + 0.6, "thud", 0.05)
S.set(T_SKID + 0.1, "stand", "deadpan", dur=0.3, turn=0.0, look=(-0.8, 0.5), lid=0.35)
S.set(T_LOOKC, "stand", "deadpan", dur=0.3, turn=-0.3, look=(-1.0, 0.5), lid=0.35)
S.set(T_LOOKC + 0.35, "stand", "deadpan", dur=0.3, turn=0.3, look=(1.0, 0.6), lid=0.35)
S.set(T_LOOKUS, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0))
S.x = TM - 540
deadpan_pull(S, T_PULL, "toy", toy_in_hand, (0, 0), held=True)
S.hide("toy", T_TOSS + 0.12)
S.set(POP_TOY + 0.25, "hold_toy", "deadpan", dur=0.3, look=(0.6, 0.4), lid=0.35)
S.camera(T_PULL + 1.0, *cam(TM + 120, 0.62, fs=1640), 1.2)
S.set(T_STARE + 0.4, "hold_toy", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_TOSS - 0.2, "hold_toy", "deadpan", dur=0.2, look=(0.8, 0.6), lid=0.35, turn=0.3)
S.set(T_TOSS, "toss", "deadpan", dur=0.12, ease="snap", look=(0.9, 0.7), lid=0.35, turn=0.4)
S.sfx(T_TOSS + 0.05, "whoosh", 0.03, dur=0.25); S.sfx(T_LAND, "clack", 0.06)
S.set(T_TOSS + 0.4, "stand", "deadpan", dur=0.3, look=(0.9, 0.7), lid=0.35, turn=0.3)
S.camera(T_TOSS, *cam(TM + 250, 0.52, fs=1650), 0.5)
S.set(T_LAND + 0.3, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0), turn=0.0)
for t0, g in ((T_P1, 0.12), (T_P2, 0.18), (T_P3, 0.30)):
    S.sfx(t0, "pop", g); S.sfx(t0, "poof", g * 0.7)
S.sfx(T_P3, "kaboom", 0.25, dur=1.6); S.shake(T_P3, 0.6, 18)
S.camera(T_P1, *cam(TM + 200, 0.42, fs=1660), 0.3, "out")
S.camera(T_P2, *cam(TM - 300, 0.24, fs=1720), 0.3, "out")
S.camera(T_P3, *cam(TM - 600, 0.14, fs=1480), 0.35, "out")
S.set(T_P1 + 0.2, "stand", "deadpan", dur=0.25, look=(0.8, 0.5), lid=0.25)
S.set(T_P2 + 0.15, "stand", "deadpan", dur=0.25, look=(0.3, -0.7), lid=0.2)
S.set(T_P3 + 0.2, "stand", "deadpan", dur=0.4, look=(-0.4, -1.0), lid=0.15, tilt=-0.06)
S.set(T_P3 + 0.9, "stand", "dead_stare", dur=0.4, look=(0.0, 0.0), tilt=0.0)
S.sfx(T_DOOR0, "slide_down", 0.04, dur=0.5); S.sfx(T_DOOR1, "clack", 0.10); S.sfx(T_DOOR1 + 0.05, "thud", 0.06)

# the celebrity wave at the top of the stairs (the world is drawn 530 lower so the door sill is his floor)
DOOR_X = CE - STAIR_FOOT[0] + (DOOR0 + DOOR1) / 2
S.cut(CUT_DOOR - FR, cam=cam(DOOR_X + 60, 0.50, fs=1640), x=DOOR_X - 540)
S.x = DOOR_X - 540
S.set(CUT_DOOR - FR, "stand", "deadpan", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.set(T_WAVE, "wave", "deadpan", dur=0.25, ease="back", look=(0.0, 0.0), lid=0.4)
def _wave(tt, p):
    if T_WAVE + 0.2 <= tt < T_WAVE + 0.95: p["rhand"] = (p["rhand"][0] + 22 * math.sin((tt - T_WAVE) * 11), p["rhand"][1])
    return p
S.hook(_wave)
S.set(T_WAVE + 1.0, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.sfx(T_WAVE + 0.6, "tick", 0.03)

# ---------------------------------------------------------------- C: takeoff
X0J = CE - STAIR_FOOT[0]
S.cut(CUT_TAKE - FR, cam=cam(X0J + 700, 0.17, fs=1700))
S.sfx(T_TAILIN, E41.snd("cork.wav"), 0.10); S.sfx(T_TAILIN + 0.35, "clack", 0.06)
S.sfx(T_TAILIN + 0.2, snd("jet_roar.wav"), 0.16)
S.camera(T_ROLL, *cam(X0J + 2500, 0.17, fs=1700), 1.0, "inn")
S.camera(T_ROLL + 1.0, *cam(X0J + 9000, 0.15, fs=1950), CUT_CAB - T_ROLL - 1.0, "linear")
S.shake(T_ROLL, 1.5, 5)

# ---------------------------------------------------------------- D: the cabin
CAM_C = cam(CX + 1420, 0.47, fs=1610)
def at(xl): return CX + xl - 540
S.cut(CUT_CAB - FR, cam=CAM_C, x=at(XP_SEAT))
S.x = at(XP_SEAT)
HAT.append((0.0, "pilot"))
HOLD_YOKE.append((CUT_CAB - FR, T_UP1))
S.set(CUT_CAB - FR, "pilot", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.sfx(CUT_CAB, "wind", 0.05, dur=T_OVER - CUT_CAB)
S.sfx(T_DING1, "ding", 0.06)
S.set(T_DING1 + 0.25, "pilot", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)

def stand_up(t):
    S.set(t, "stand", "deadpan", dur=0.18, look=(-1.0, 0.0), turn=-0.5, lid=0.35)

def go(t, xl, dur, swap_to=None, swap_at=None, face_dir=None):
    """run to cabin x (local) and optionally swap hats on the way at the hook."""
    S.set(t, run=1.0, dur=0.1, clear=False)
    S.xkeys.append((t, at(xl), dur, "linear")); S.x = at(xl)
    S.set(t + dur, run=0.0, dur=0.08, clear=False)
    if swap_at is not None or swap_to is not None:
        HAT.append((swap_at if swap_at is not None else t + dur * 0.5, swap_to))
        S.sfx(swap_at if swap_at is not None else t + dur * 0.5, "pat", 0.04)
    for k in range(int(dur / 0.15)): S.sfx(t + 0.05 + 0.15 * k, "tap", 0.02)

def sit_pilot(t, pull_at, level_at):
    S.set(t, "pilot", "deadpan", dur=0.12, ease="snap", turn=0.6, look=(1.0, 0.0), lid=0.35)
    S.sfx(t, "thud", 0.04)
    HOLD_YOKE.append((t + 0.05, None))
    S.set(pull_at, "pull_yoke", "holding_it", dur=0.15, turn=0.6, look=(1.0, -0.2), quiver=0.5)
    S.sfx(pull_at, "squeak", 0.03)
    S.set(level_at, "pilot", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)

# first leaving: hat swap at the hook, safety demo
stand_up(T_UP1)
go(T_UP1 + 0.2, XP_HOOK + 60, 0.3)
S.set(T_UP1 + 0.55, "hat_swap", "deadpan", dur=0.15, turn=-0.4, look=(-1.0, -0.5), lid=0.35)
HAT.append((T_UP1 + 0.75, "att")); S.sfx(T_UP1 + 0.75, "pat", 0.05)
S.set(T_UP1 + 0.95, "stand", "deadpan", dur=0.15, turn=-0.4, look=(-1.0, 0.0), lid=0.35)
go(T_UP1 + 1.05, XA, 0.35)
S.set(T_DEMO, "point_left", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.set(T_DEMO + 0.5, "point_right", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.4)
S.set(T_DEMO + 1.0, "present", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.4)
S.set(T_DEMO + 1.4, "clap", "deadpan", dur=0.15, look=(0.0, 0.0), lid=0.4)
S.sfx(T_DEMO + 1.5, "clack", 0.04)
S.set(T_DEMO + 1.75, "stand", "deadpan", dur=0.25, look=(0.0, 0.0), lid=0.4)
DIPS.append((T_DIP1, T_NOTICE1 + 0.95, 0.055))
S.set(T_NOTICE1, "stand", "deadpan", dur=0.25, look=(-0.5, 0.8), lid=0.3)
S.set(T_NOTICE1 + 0.3, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.2)
S.sfx(T_NOTICE1 + 0.3, "thud", 0.04); S.sfx(T_NOTICE1 + 0.42, "thud", 0.03)
go(T_NOTICE1 + 0.5, XP_SEAT, 0.3, swap_to="pilot", swap_at=T_NOTICE1 + 0.62)
sit_pilot(T_NOTICE1 + 0.82, T_NOTICE1 + 0.9, T_NOTICE1 + 1.6)
HOLD_YOKE[-1] = (T_NOTICE1 + 0.85, 25.3)

# pass A: attendant pours the warm nuts
TA = 25.3
stand_up(TA)
go(TA + 0.1, XTAB + 210, 0.35, swap_to="att", swap_at=TA + 0.22)
TIN0 = TA + 0.3
T_POUR0, T_POUR1 = TA + 0.55, TA + 1.25
S.set(TA + 0.5, "present_r", "deadpan", dur=0.15, turn=-0.4, look=(-0.6, 0.7), lid=0.35)
S.sfx(T_POUR0, "rummage", 0.05, dur=T_POUR1 - T_POUR0)
DIPS.append((TA + 0.7, TA + 1.7, 0.07))
S.set(TA + 1.35, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.2)
go(TA + 1.5, XP_SEAT, 0.3, swap_to="pilot", swap_at=TA + 1.62)
sit_pilot(TA + 1.82, TA + 1.88, TA + 2.4)
HOLD_YOKE[-1] = (TA + 1.85, 27.95)

# pass B: passenger presses the call button
TB = 27.95
stand_up(TB)
go(TB + 0.08, XR, 0.4, swap_to=None)
HAT.append((TB + 0.25, None)); S.sfx(TB + 0.25, "pat", 0.04)
S.set(TB + 0.5, "sit_chair", "deadpan", dur=0.12, ease="snap", look=(0.0, 0.0), lid=0.4)
S.set(TB + 0.7, "present_r", "deadpan", dur=0.12, look=(0.7, 0.3), lid=0.4)
CALLS.append(TB + 0.8); S.sfx(TB + 0.8, "ding", 0.07)
S.set(TB + 1.0, "sit_chair", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.45)
DIPS.append((TB + 0.6, TB + 1.45, 0.08))
S.set(TB + 1.3, "stand", "deadpan", dur=0.1, turn=0.6, look=(1.0, 0.0), lid=0.2)
go(TB + 1.4, XP_SEAT, 0.3, swap_to="pilot", swap_at=TB + 1.5)
sit_pilot(TB + 1.72, TB + 1.78, TB + 2.2)
HOLD_YOKE[-1] = (TB + 1.75, 30.25)

# pass C: hot towel
TC = 30.25
stand_up(TC)
go(TC + 0.05, XA, 0.28, swap_to="att", swap_at=TC + 0.15)
TOWEL0, TOWEL1 = TC + 0.35, TC + 1.0
S.set(TC + 0.4, "present_r", "deadpan", dur=0.12, look=(0.6, 0.4), lid=0.35)
DIPS.append((TC + 0.45, TC + 1.0, 0.09))
S.set(TC + 0.9, "stand", "deadpan", dur=0.12, turn=0.6, look=(1.0, 0.0), lid=0.2)
go(TC + 1.0, XP_SEAT, 0.22, swap_to="pilot", swap_at=TC + 1.08)
sit_pilot(TC + 1.24, TC + 1.28, TC + 1.55)
HOLD_YOKE[-1] = (TC + 1.26, 31.9)

# pass D: blur runs, hats swapping, dings
TD = 31.9
xs = [XR, XP_SEAT, XR, XP_SEAT, XR]
hats = [None, "pilot", "att", "pilot", None]
tcur = TD
S.set(TD, "stand", "deadpan", dur=0.1, turn=0.0, look=(0.0, 0.0), lid=0.3)
for i, (xl, hs) in enumerate(zip(xs, hats)):
    d = 0.22
    BLUR.append((tcur, tcur + d)); BLUR_DIR[tcur] = 1 if xl > XR else -1
    go(tcur, xl, d, swap_to=hs, swap_at=tcur + d * 0.5)
    if i % 2 == 1:
        DIPS.append((tcur + d, tcur + d + 0.1, 0.02))
    S.sfx(tcur + d, "ding", 0.035)
    tcur += d + 0.04
# the nut moment
S.set(tcur, "sit_chair", "deadpan", dur=0.12, ease="snap", look=(0.0, 0.0), lid=0.4)
NUT_HAND.append((tcur, T_OVER))
S.set(tcur + 0.15, "nut_mouth", "deadpan", dur=T_OVER - tcur - 0.2, ease="linear", look=(0.4, 0.4), lid=0.3)
hb = tcur; gap = 0.35
while hb < T_OVER:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.1, "thud", 0.03); hb += gap
# NOSE OVER
S.sfx(T_OVER, "whoosh", 0.08, dur=0.6); S.shake(T_OVER, 0.6, 14)
S.set(T_OVER, "float", "deadpan", dur=0.4, look=(0.6, -0.5), lid=0.15)
S.set(T_OVER + 0.7, "float", "deadpan", dur=0.4, turn=0.6, look=(1.0, -0.2), lid=0.3)
hb = T_OVER + 0.3; gap = 0.5
while hb < T_GRAB:
    S.sfx(hb, "thud", 0.06); S.sfx(hb + 0.12, "thud", 0.04); hb += gap; gap = max(0.26, gap * 0.9)
S.xkeys.append((T_SWIM0, at(XP_SEAT - 120), T_GRAB - T_SWIM0, "smooth")); S.x = at(XP_SEAT - 120)
S.set(T_SWIM0 + 0.8, "float", "deadpan", dur=0.25, turn=0.4, look=(0.6, -0.4), lid=0.3)     # glances at the nut drifting by
S.set(T_SWIM0 + 1.3, "float", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.25)
S.set(T_GRAB, "pull_yoke", "holding_it", dur=0.15, turn=0.6, look=(1.0, 0.0), quiver=0.8, sweat=0.6)
HOLD_YOKE.append((T_GRAB, 99.0))
S.xkeys.append((T_GRAB, at(XP_SEAT), 0.3)); S.x = at(XP_SEAT)
S.sfx(T_GRAB + 0.1, "squeak", 0.05)
S.set(T_SLAM, "pilot", "deadpan", dur=0.06, ease="snap", stretch=-0.35, look=(0.0, 0.0), lid=0.5)
S.set(T_SLAM + 0.12, "pilot", "deadpan", dur=0.25, ease="back", stretch=0.0, look=(0.0, 0.0), lid=0.5)
S.sfx(T_SLAM, "thud", 0.20); S.shake(T_SLAM, 0.35, 16)
HAT.append((T_OVER, None))

# ---------------------------------------------------------------- E: sea, skips, island
S.cut(CUT_SEA - FR, cam=(SEA - 7000, FLOOR_Y - 2300, 0.14))
S.camera(CUT_SEA, SEA - 2500, FLOOR_Y - 2900, 0.13, T_WATER + 0.6 - CUT_SEA, "out")
S.camera(T_WATER + 0.6, SEA + 3700, FLOOR_Y - 3000, 0.13, T_STOP - T_WATER - 0.6, "smooth")
S.sfx(CUT_SEA, snd("jet_by.wav"), 0.10)
S.sfx(T_WATER, snd("splash.wav"), 0.18)
for (a, b, h), g in zip(SKIPS, (0.10, 0.07, 0.05)):
    S.sfx(b, snd("splash.wav"), g * 1.4); S.sfx(b, "boing", g * 0.6)
S.sfx(T_SKID0, "skid", 0.10, dur=T_STOP - T_SKID0); S.sfx(T_SKID0, "rummage", 0.06, dur=T_STOP - T_SKID0)
S.sfx(T_STOP, "tok", 0.06)
S.camera(T_STOP, X_STOP + 2600, FLOOR_Y - 1700, 0.24, 0.6, "smooth")
S.sfx(T_BONK, "bonk", 0.08)

# island: the stairs, Jerry corks out
S.cut(CUT_ISL - FR, cam=cam(X_STOP + 1200, 0.20, fs=1700))
S.sfx(T_ST0, "slide_down", 0.04, dur=0.4); S.sfx(T_ST1, "clack", 0.08)
S.sfx(T_CORK, E41.snd("cork.wav"), 0.15); S.shake(T_CORK, 0.3, 10)
S.sfx(T_JLAND, "thud", 0.14); S.shake(T_JLAND, 0.3, 10)
# him at the top of the stairs, both hats on
DOORI = X_STOP + (DOOR0 + DOOR1) / 2
S.cut(CUT_TOP - FR, cam=cam(DOORI + 40, 0.52, fs=1640), x=DOORI - 540)
S.x = DOORI - 540
S.set(CUT_TOP - FR, "stand", "deadpan", dur=0.0, look=(-0.8, 0.0), lid=0.4)
S.set(CUT_TOP + 0.3, "stand", "deadpan", dur=0.25, look=(0.8, 0.0), lid=0.4)
# at the foot of the stairs
S.cut(CUT_BOT - FR, cam=cam(AXI + 150, 0.52, fs=1655), x=AXI - 540)
S.x = AXI - 540
S.set(CUT_BOT - FR, "stand", "deadpan", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.set(T_NUT0, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.8), lid=0.3)
for k in range(5): S.sfx(T_NUT0 + 0.15 * k + 0.1, "tok", 0.035)
S.set(T_NUT1, "stand", "deadpan", dur=0.3, turn=0.4, look=(0.9, 0.8), lid=0.3)
S.set(T_NUT2, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.3, 1.0), lid=0.3)
S.set(T_PICK, "crouch", "deadpan", dur=0.25, look=(0.3, 1.0), lid=0.3, rhand=(650, 1450))
NUT_HAND.append((T_PICK + 0.25, T_CRUNCH))
S.set(T_PICK + 0.4, "nut_hold", "deadpan", dur=0.3, look=(0.6, 0.5), lid=0.3)
S.set(T_PICK + 0.8, "nut_hold", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_EAT, "eat", "deadpan", dur=0.25, look=(0.0, 0.0), lid=0.4)
S.sfx(T_CRUNCH, snd("crunch.wav"), 0.10)
S.set(T_CRUNCH + 0.05, "stand", "neutral", dur=0.3, look=(0.0, 0.0), lid=0.45, mouth="flat")
S.set(T_CRUNCH + 0.45, "stand", "neutral", dur=0.4, look=(0.0, 0.0), lid=0.3, smile=0.35)
S.set(T_HATS, "to_head", "neutral", dur=0.25, look=(0.0, -0.4), lid=0.35, smile=0.2)
S.set(T_HATS + 0.35, "hold_toy", "deadpan", dur=0.2, look=(0.5, -0.3), lid=0.35)
S.set(T_TOSS2, "toss", "deadpan", dur=0.12, ease="snap", turn=0.4, look=(1.0, -0.7), lid=0.3)
S.sfx(T_TOSS2, "whoosh", 0.03, dur=0.3); S.sfx(T_HATLAND, "pat", 0.04)
S.set(T_TOSS2 + 0.35, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.4)

# ---------------------------------------------------------------- the ask (private island)
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False, keep=dict(smile=0.15))
S.camera(T_ASK + 6.9, *cam(AXI + 100, 0.58, fs=1645), 3.0)
S.blink(6.1, 12.9, 19.9, 24.9, 29.0, 44.9, 48.3)
S.camkeys.sort(key=lambda k: k[0])

# ---------------------------------------------------------------- draw
def world(cr, t):
    m = mode(t)
    if m == "yard": yard_world(cr, t)
    elif m == "tarmac": tarmac_world(cr, t)
    elif m == "door":
        cr.save(); cr.translate(0, -F_FLOOR); tarmac_world(cr, t); cr.restore()
    elif m == "takeoff": tarmac_world(cr, t)
    elif m == "cab": cab_world(cr, t)
    elif m in ("sea", "island"): island_world(cr, t)
    elif m == "itop":
        cr.save(); cr.translate(0, -F_FLOOR); island_world(cr, t); cr.restore()
S.background(world)
S.prop(props_front)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day042.mp4")

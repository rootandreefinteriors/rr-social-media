"""Day 39: TikTok @andreykrasikov81: "make a trucking empire". See BEATS.md.
At the potato farm he pulls a whole semi out of his hip, reverses it (BEEP BEEP - the porta-potty gets flattened), bumps the potato
mound into the trailer, and drives out to the right (Jerry riding on the load) through a dust devil to HIGHWAY 1: a truck depot
with hungry aliens. He dumps the potatoes, gets paid, MARS TRUCKING CO. gets painted on the shed, and the fleet multiplies -
he drives every truck himself (coffee cups stacking up) until the trucks jam the planet and ring it like a ringed planet. A kid
does the arm-pump, he honks, a million trucks honk back and the blast launches him onto the potato pile. Button: a tiny bike horn.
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
from ltcd import ramp, lerp, FLOOR_Y
from ink import smooth, sketch_line, draw_text

_RF = L.render_frame
_spec = importlib.util.spec_from_file_location("ep038_episode", os.path.join(HERE, "..", "ep038", "episode.py"))
E38 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E38)
L.render_frame = _RF
E37, E36, E35, E34, E33, E32 = E38.E37, E38.E36, E38.E35, E38.E34, E38.E33, E38.E32

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
RS = E33.RS
cam = E33.cam
rex_world = E33.rex_world
helmet = E33.helmet
potato = E34.potato
GREEN = E36.GREEN

def snd(name): return os.path.join(HERE, name)

# ================================================================ places
FARM = E38.FARM
HX_L = E38.HX_L                    # him at the farm (day 38 ask)
POT_X = E38.POT_LAND               # the porta-potty (VACANT)
MOUND_X, MOUND_W, MOUND_N = HX_L - 1500.0, 750.0, 16
REX_F = HX_L - 2500.0              # Jerry at the farm, facing right, munching on the mound
TRL = 3600.0                       # rig: front bumper -> trailer rear
FX0 = HX_L + 1600.0 + TRL          # where the truck pops (trailer rear at HX_L+1600)
FX_L = HX_L - 850.0 + TRL          # loading position (trailer rear at the mound)
DD = FX_L + 4300.0                 # the dust devil (border)
DEP = 20000000.0                   # HIGHWAY 1 - the depot
FX_D = DEP + 500.0                # truck #1 parked at the dock
YB2 = FLOOR_Y + 300.0              # the highway lane (near)
FX_J = DEP + 1700.0                 # his orange truck in the jam
PILE_X = DEP - 3450.0              # the potato pile at the dock
PAY_X = DEP - 3980.0               # him getting paid
HB = DEP - 3450.0                  # him at the end (in front of the pile) + the ask
REX_D = DEP - 2000.0                # Jerry at the depot (facing left)
KID_X0 = FX_J - 1100.0              # the alien kid by the road
MONT = 25000000.0                  # montage cabs (on the road somewhere)
SPX = 30000000.0                   # space

# ================================================================ timeline
T_READ = 0.3
T_LOOKM = 1.45
T_PULL = 1.9; POP_TRUCK = T_PULL + 2.1
CUT_WIDE = 4.35; T_LOOKUS = 4.95
CUT_REV = 5.45; T_REV0, T_BUMP = 5.6, 6.95
T_AVA1 = 7.55
T_JHOP0, T_JHOP1 = 7.65, 8.1
T_JEAT = 8.3
CUT_STARE = 8.6
CUT_DRIVE = 9.15; T_GO = 9.25; T_HONK1 = 9.5
CUT_DEPOT = 10.85; T_STOP = 11.6
T_JOFF0, T_JOFF1 = 11.75, 12.2
T_TIP0, T_TIP1, T_TIPB = 12.25, 12.75, 13.7
T_POUR0, T_POUR1 = 12.45, 13.3
T_CHEER = 13.0
CUT_PAY = 13.75; T_GIVE0, T_GIVE1 = 13.95, 14.4; T_SACKLOOK = 14.65; T_SACKUS = 15.15
CUT_SIGN = 15.65; T_ROLL0, T_ROLL1 = 15.75, 16.4; T_HORN2 = 16.65; T_FLIP2 = 16.8
SHOTS = [("W", 17.1), ("C", 18.25), ("W", 19.1), ("C", 19.75), ("W", 20.45), ("C", 20.95), ("W", 21.4), ("C", 21.75),
         ("W", 22.1), ("C", 22.4), ("J", 24.6), ("S", 26.1), ("K", 28.1), ("S2", 32.3), ("B", 33.45)]
FLEET = [(0.0, "1"), (T_FLIP2, "2"), (17.75, "16"), (19.3, "128"), (20.55, "1,000"), (21.45, "50,000"), (22.15, "1,000,000")]
CABS = [  # (start time, colour, number, cups, lid)
    (18.25, (0.25, 0.45, 0.85), "16", 2, 0.40),
    (19.75, (0.30, 0.68, 0.35), "128", 4, 0.48),
    (20.95, (0.95, 0.78, 0.20), "1,000", 6, 0.56),
    (21.75, (0.62, 0.38, 0.78), "50,000", 8, 0.63),
    (22.4, (0.96, 0.55, 0.16), "1,000,000", 12, 0.70),
]
ORANGE = (0.96, 0.55, 0.16)
RED = (0.86, 0.22, 0.18)
T_SLOW0, T_SLOW1 = 23.6, 24.45       # the orange truck slows to a stop (traffic)
CUT_JAM = 24.6
CUT_SP1 = 26.1
CUT_K = 28.1; T_KID0 = 28.45; T_HLOOK = 29.0; T_CORD = 29.75; T_HONK = 30.0; T_KCHEER = 30.35
T_SIL = 30.95; T_HFRONT = 31.05; T_FAR = 31.3; T_WIDE = 31.75
CUT_SP2 = 32.3; T_WAVE0 = 32.4
CUT_BL = 33.45; T_LAUNCH = 33.7; T_LANDP = 35.75
T_KWALK0, T_KWALK1 = 36.35, 36.35; T_KPUMP0, T_KPUMP1 = 36.6, 37.6
CUT_STAND = 38.6
T_PULL2 = 38.75; POP_HORN = T_PULL2 + 2.1
T_SQ = 41.35; T_KC2 = 41.65; T_JPUMP0, T_JPUMP1 = 41.95, 43.0; T_LONE = 42.7; T_HELOOK = 43.15
CUT_ASK = 43.75
T_ASK = 43.9; HOLD = 10.0

def shot(t):
    """the montage shot active at t (kind, start)."""
    cur = None
    for k, t0 in SHOTS:
        if t >= t0 - FR: cur = (k, t0)
    return cur

def fleet(t):
    n = "1"
    for t0, s in FLEET:
        if t >= t0: n = s
    return n

def cab_info(t):
    c = None
    for row in CABS:
        if t >= row[0] - FR: c = row
    return c

def mode(t):
    """which part of the story we're in."""
    if t < CUT_REV - FR: return "farm_stand"
    if t < CUT_DEPOT - FR: return "farm_truck"
    if t < CUT_PAY - FR: return "depot_arrive"
    if t < CUT_SIGN - FR: return "pay"
    if t < SHOTS[0][1] - FR: return "sign"
    sh = shot(t)
    if sh is None: return "sign"
    return {"W": "W", "C": "C", "J": "JAM", "S": "SP1", "K": "K", "S2": "SP2", "B": "B"}[sh[0]]

# ================================================================ the rig
CHROME = (0.82, 0.84, 0.88)
DARK = (0.22, 0.22, 0.25)
TRAILER_C = (0.90, 0.90, 0.87)
WIN_IN = (0.30, 0.33, 0.40)

def wheel(cr, x, y, r, ang, sid):
    sk_circ(cr, x, y, r, 6, sid=sid, fill=(0.14, 0.14, 0.16))
    sk_circ(cr, x, y, r * 0.45, 4, sid=sid + 1, fill=(0.75, 0.75, 0.78))
    for k in range(3):
        a = ang + k * 2 * math.pi / 3
        cr.move_to(x, y); cr.line_to(x + 0.4 * r * math.cos(a), y + 0.4 * r * math.sin(a))
        cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()

LOAD_SPOTS = []
_rr = random.Random(391)
for _row in range(3):
    for _k in range(19 - _row * 3):
        LOAD_SPOTS.append((90 + _row * 170 + _k * 120 + _rr.uniform(-15, 15), -735 - 62 * _row - _rr.uniform(0, 25), _rr.uniform(-0.6, 0.6), _rr.uniform(62, 78)))

def rig_back(cr, FX, yb, t, load=0.0, tilt=0.0, sid=40000, smoke=0.0, banner=True):
    R = FX - TRL
    ang = -FX / 105.0
    sk_rect(cr, R + 120, yb - 335, FX - 160, yb - 245, 4, sid=sid, fill=DARK)                    # chassis
    for k, wx in enumerate((R + 330, R + 600)):
        wheel(cr, wx, yb - 105, 105, ang, sid + 2 + 2 * k)
    # the trailer, hinged at the rear
    cr.save(); cr.translate(R, yb - 430); cr.rotate(-tilt)
    n = int(len(LOAD_SPOTS) * max(0.0, min(1.0, load)) + 0.5)
    for i in range(n):
        x, y, a, r = LOAD_SPOTS[i]
        potato(cr, x, y, r, ang=a, sid=40500 + i % 9)
    sk_rect(cr, 0, -740, 2400, 0, 6, sid=sid + 10, fill=TRAILER_C)
    for k in range(1, 8):
        sketch_line(cr, [(k * 300, -720), (k * 300, -20)], 3, sid=sid + 11 + k, amp=0.1, alpha=0.3)
    draw_text(cr, "POTATOES", 1350, -420, 150, color=(150, 95, 50))
    if banner:
        sk_rect(cr, 140, -700, 760, -560, 4, sid=sid + 20, fill=(1.0, 0.86, 0.15))
        draw_text(cr, "WIDE LOAD", 450, -630, 62)
    sk_rect(cr, 150, -330, 700, -130, 4, sid=sid + 21, fill=(0.97, 0.97, 0.95))
    draw_text(cr, "HOW'S MY DRIVING?", 425, -270, 40)
    draw_text(cr, "CALL 1-800-MARS", 425, -185, 40, color=(200, 40, 40))
    cr.restore()
    # stacks
    for k, sx in enumerate((FX - 1175,)):
        sk_rect(cr, sx - 28, yb - 1820, sx + 28, yb - 420, 5, sid=sid + 30, fill=CHROME)
        sk_rect(cr, sx - 40, yb - 1840, sx + 40, yb - 1800, 4, sid=sid + 31, fill=CHROME)
        if smoke > 0.02:
            for j in range(4):
                q = ((t * 1.8 + j / 4) % 1.0)
                O.draw_smoke_puff(cr, sx - 200 * q, yb - 1900 - 500 * q, 70 + 140 * q, alpha=smoke * (1 - q) * 0.9, dark=0.55)
    for k, wx in enumerate((FX - 1250, FX - 1500, FX - 270)):
        wheel(cr, wx, yb - 105, 105, ang, sid + 40 + 2 * k)
    # the cab interior seen through the window
    cr.rectangle(FX - 1060, yb - 1300, 540, 430); cr.set_source_rgb(*WIN_IN); cr.fill()
    sk_rect(cr, FX - 1050, yb - 1230, FX - 930, yb - 880, 3, sid=sid + 50, fill=(0.24, 0.24, 0.29))

def rig_front(cr, FX, yb, t, col, num=None, decal=False, sid=40100):
    x0, x1, y0, y1 = FX - 1100, FX - 480, yb - 1400, yb - 250
    wx0, wx1, wy0, wy1 = FX - 1060, FX - 520, yb - 1300, yb - 870
    # horns on the roof
    for k in range(2):
        hx = FX - 960 + k * 150
        sk_poly(cr, [(hx, yb - 1418), (hx + 150, yb - 1452), (hx + 150, yb - 1392), (hx, yb - 1400)], 3, sid=sid + 60 + k, fill=CHROME)
    cr.save(); cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
    cr.set_source_rgb(*col); cr.fill(); cr.restore()
    sk_rect(cr, x0, y0, x1, y1, 6, sid=sid, fill=None)
    sk_rect(cr, wx0, wy0, wx1, wy1, 5, sid=sid + 1, fill=None)
    cr.move_to(wx0 + 40, wy0 + 30); cr.line_to(wx0 + 140, wy0 + 30); cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(8); cr.stroke()
    # hood + grill + bumper
    sk_poly(cr, [(FX - 480, yb - 250), (FX - 480, yb - 800), (FX - 130, yb - 765), (FX - 25, yb - 640), (FX, yb - 300), (FX, yb - 250)], 6,
            sid=sid + 2, fill=col)
    sk_rect(cr, FX - 55, yb - 640, FX + 15, yb - 300, 4, sid=sid + 3, fill=CHROME)
    for k in range(5):
        sketch_line(cr, [(FX - 45, yb - 600 + 60 * k), (FX + 5, yb - 600 + 60 * k)], 3, sid=sid + 4 + k, amp=0.05, alpha=0.6)
    sk_circ(cr, FX - 110, yb - 560, 40, 4, sid=sid + 10, fill=(1.0, 0.95, 0.70))
    sk_rect(cr, FX - 140, yb - 300, FX + 45, yb - 215, 4, sid=sid + 11, fill=CHROME)
    cr.arc(FX - 270, yb - 105, 150, math.pi, 2 * math.pi); cr.set_source_rgb(*INKC); cr.set_line_width(6); cr.stroke()
    # door, handle, step
    sk_rect(cr, x0 + 25, wy1 + 25, x1 - 40, y1 - 25, 3, sid=sid + 12, fill=None)
    sk_rect(cr, x1 - 130, yb - 800, x1 - 70, yb - 775, 3, sid=sid + 13, fill=CHROME)
    sk_rect(cr, x0 + 80, yb - 250, x0 + 420, yb - 210, 3, sid=sid + 14, fill=CHROME)
    if decal:
        draw_text(cr, "MARS TRUCKING CO.", FX - 800, yb - 720, 46, color=(255, 255, 255))
        if num: draw_text(cr, "#" + num, FX - 800, yb - 580, 70 if len(num) < 6 else 60, color=(255, 255, 255))
    # mirror
    sketch_line(cr, [(x1, yb - 1120), (x1 + 75, yb - 1150)], 6, sid=sid + 15, amp=0.05)
    sk_rect(cr, x1 + 55, yb - 1300, x1 + 115, yb - 1090, 4, sid=sid + 16, fill=CHROME)

def cups(cr, FX, yb, n, sid=40300):
    """paper coffee cups stacked on the dash, left + right of him (clipped to the window)."""
    if n <= 0: return
    cr.save(); cr.rectangle(FX - 1060, yb - 1300, 540, 430); cr.clip()
    for i in range(n):
        side = i % 2; lvl = i // 2
        cx = FX - 1010 if side == 0 else FX - 572
        y = yb - 875 - 72 * lvl
        sk_poly(cr, [(cx - 30, y - 70), (cx + 30, y - 70), (cx + 22, y), (cx - 22, y)], 3, sid=sid + i % 7, fill=(0.97, 0.97, 0.95))
        cr.rectangle(cx - 27, y - 50, 54, 18); cr.set_source_rgb(0.55, 0.35, 0.22); cr.fill()
    cr.restore()

def steering(cr, FX, yb):
    cr.save(); cr.rectangle(FX - 1060, yb - 1300, 540, 430); cr.clip()
    cr.save(); cr.translate(FX - 640, yb - 905); cr.rotate(0.25); cr.scale(28, 120); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(*INKC); cr.set_line_width(14); cr.stroke()
    cr.restore()

def cb_radio(cr, FX, yb, t, sid=40350):
    x, y = FX - 1050, yb - 1296
    sk_rect(cr, x, y, x + 320, y + 64, 4, sid=sid, fill=(0.18, 0.18, 0.20))
    if (t * 2.2) % 1.0 < 0.65:
        draw_text(cr, "BREAKER 1-9", x + 160, y + 33, 34, color=(110, 255, 120))

def mini_him(cr, x, y, s=1.0):
    """a tiny him in a truck window (wide shots: he drives every truck)."""
    sk_circ(cr, x, y, 118 * s, 5, sid=40400, fill=(1, 1, 1))
    for d in (-1, 1):
        cr.arc(x + d * 38 * s, y - 8 * s, 14 * s, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    sketch_line(cr, [(x - 30 * s, y + 55 * s), (x + 30 * s, y + 55 * s)], 5, sid=40401, amp=0.1)
    helmet(cr, x + 6 * s, y - 10 * s, 175 * s, sid=40402, collar=False)

def rig_all(cr, FX, yb, t, col, num=None, decal=True, load=0.0, him=True, smoke=0.0, sid=41000):
    rig_back(cr, FX, yb, t, load=load, sid=sid, smoke=smoke, banner=False)
    if him: mini_him(cr, FX - 790, yb - 1070)
    rig_front(cr, FX, yb, t, col, num=num, decal=decal, sid=sid + 200)

# ================================================================ truck #1: where it is
def rev_u(t): return ramp(t, T_REV0, T_BUMP, "smooth")
def fx1(t):
    if t < CUT_REV - FR: return FX0
    if t < T_BUMP: return lerp(FX0, FX_L, rev_u(t)) + (0 if t < T_BUMP else 0)
    if t < T_GO:
        k = ramp(t, T_BUMP, T_BUMP + 0.2, "linear")
        return FX_L + 40 * math.sin(math.pi * k)
    if t < CUT_DEPOT - FR:
        u = t - T_GO
        return FX_L + 700 * u + 1900 * u * u
    if t < T_STOP:
        u = ramp(t, CUT_DEPOT, T_STOP, "linear")
        return lerp(FX_D - 3200, FX_D, 1 - (1 - u) ** 2)
    return FX_D

def r1(t): return fx1(t) - TRL

# when the trailer passes the potty
T_CRUNCH = T_REV0
for _i in range(400):
    _t = T_REV0 + _i * 0.005
    if r1(_t) <= POT_X + 260: T_CRUNCH = _t; break

def load1(t):
    if t < T_BUMP + 0.05: return 0.0
    if t < T_POUR0: return smooth(ramp(t, T_BUMP + 0.05, T_AVA1))
    return 1 - ramp(t, T_POUR0, T_POUR1, "linear")

def tilt1(t):
    if t < T_TIP0: return 0.0
    if t < T_TIPB: return 0.55 * smooth(ramp(t, T_TIP0, T_TIP1))
    return 0.55 * (1 - smooth(ramp(t, T_TIPB, T_TIPB + 0.5)))

def smoke1(t):
    m = mode(t)
    if m == "farm_truck" and T_GO <= t: return 1.0
    if m == "farm_truck" and T_REV0 <= t < T_BUMP: return 0.6
    if m == "depot_arrive" and t < T_STOP + 0.3: return 0.8
    return 0.0

# ================================================================ farm things
def mound_spots():
    out = []
    rr = random.Random(3939)
    for j in range(MOUND_N):
        y = FLOOR_Y - 45 - j * 92
        hw = MOUND_W * (1 - j / MOUND_N) + 40
        n = max(1, int(2 * hw / 118))
        for k in range(n):
            x = MOUND_X - hw + (k + 0.5) * 2 * hw / n + rr.uniform(-20, 20)
            out.append((x, y + rr.uniform(-15, 15), rr.uniform(-0.7, 0.7), rr.uniform(62, 80), j))
    return out
MOUND = mound_spots()
CUT_ROW = 11

def draw_mound(cr, t):
    for i, (x, y, a, r, j) in enumerate(MOUND):
        if j >= CUT_ROW and t >= T_BUMP + 0.05:
            # flies into the trailer
            t0 = T_BUMP + 0.05 + (MOUND_N - j) * 0.06 + (i % 5) * 0.02
            if t < t0:
                potato(cr, x + 6 * math.sin(t * 50 + i), y, r, ang=a, sid=40600 + i % 9)
                continue
            u = ramp(t, t0, t0 + 0.45, "linear")
            if u >= 1: continue
            tx = r1(t) + 300 + (i * 137) % 2000
            ty = FLOOR_Y - 1220
            px = lerp(x, tx, u); py = lerp(y, ty, u) - 500 * 4 * u * (1 - u)
            potato(cr, px, py, r, ang=a + 8 * u, sid=40600 + i % 9)
            continue
        jig = 0.0
        if T_BUMP <= t < T_BUMP + 0.4: jig = 8 * math.sin(t * 60 + i) * (1 - ramp(t, T_BUMP, T_BUMP + 0.4))
        potato(cr, x + jig, y, r, ang=a, sid=40600 + i % 9)

def potty_squash(t):
    if t < T_CRUNCH: return 1.0
    return lerp(1.0, 0.12, smooth(ramp(t, T_CRUNCH, T_CRUNCH + 0.14)))

def draw_potty(cr, t):
    sy = potty_squash(t)
    sx = 1 + 0.5 * (1 - sy)
    cr.save(); cr.translate(POT_X, FLOOR_Y); cr.scale(sx, sy); cr.translate(-POT_X, -FLOOR_Y)
    E38.potty(cr, POT_X, FLOOR_Y, 80.0, occ=False)
    cr.restore()
    if T_CRUNCH <= t < T_CRUNCH + 0.7:
        q = ramp(t, T_CRUNCH, T_CRUNCH + 0.7)
        for j in range(5):
            O.draw_smoke_puff(cr, POT_X - 500 + 250 * j, FLOOR_Y - 120 - 200 * q, 150 + 120 * q, alpha=0.8 * (1 - q), dark=0.1)

# ================================================================ Jerry
def jerry_state(t):
    """(X, lift, face, pitch, st) or None."""
    st = dict(O.DINO); st.update(s=RS, look=(0.8, 0.5), smile=0.5, lid=0.0, mouth=0.0, arms=0.0, walk=0.0)
    m = mode(t)
    if m == "farm_stand":
        ph = t * 3.0
        st.update(look=(1.0, 0.6), smile=0.7, mouth=0.35 + 0.35 * math.sin(ph * 2) if t > 0.6 else 0.0)
        if t >= CUT_WIDE - FR: st.update(look=(1.0, 0.0), mouth=0.0, smile=0.5, pupil=0.8)
        return REX_F, 0.0, 1, 0.12 + 0.04 * math.sin(ph), st
    if m == "farm_truck":
        if t < T_JHOP0:
            st.update(look=(1.0, 0.2), smile=0.4)
            if T_BUMP <= t: st.update(look=(1.0, -0.4), pupil=1.0, smile=0.8, mouth=0.3)
            return REX_F, 0.0, 1, 0.0, st
        X_on = r1(t) + 1100
        if t < T_JHOP1:
            u = ramp(t, T_JHOP0, T_JHOP1, "linear")
            X = lerp(REX_F, X_on, smooth(u)); lift = lerp(0, 1240, u) + 700 * 4 * u * (1 - u)
            st.update(look=(1.0, 0.0), smile=0.7, mouth=0.2)
            return X, lift, 1, -0.1, st
        st.update(look=(1.0, 0.1), smile=0.6)
        pitch = 0.0
        if T_JEAT <= t < T_JEAT + 0.6:
            q = ramp(t, T_JEAT, T_JEAT + 0.6, "linear")
            pitch = 0.3 * math.sin(math.pi * q); st["mouth"] = 0.9 if q < 0.5 else 0.0
            st["look"] = (1.0, 0.9)
        if t >= T_JEAT + 0.6 and t < CUT_DRIVE: st.update(smile=0.9, lid=0.3)
        if t >= T_GO:
            st.update(look=(1.0, 0.0), smile=0.8, mouth=0.3, lid=0.0)
            pitch = -0.05 + 0.03 * math.sin(t * 14)
        return X_on, 1240 + (8 * abs(math.sin(t * 9)) if t >= T_GO else 0.0), 1, pitch, st
    if m == "depot_arrive":
        X_on = r1(t) + 1100
        if t < T_JOFF0:
            st.update(look=(1.0, 0.0), smile=0.6)
            return X_on, 1240, 1, 0.0 if t > T_STOP else 0.05, st
        if t < T_JOFF1:
            u = ramp(t, T_JOFF0, T_JOFF1, "linear")
            X = lerp(X_on, REX_D, smooth(u)); lift = lerp(1240, 0, u) + 500 * 4 * u * (1 - u)
            return X, lift, 1 if u < 0.5 else -1, 0.0, st
        st.update(look=(1.0, 0.3), smile=0.6)
        if t >= T_CHEER: st.update(look=(1.0, 0.5), smile=0.8, mouth=0.25)
        return REX_D, 0.0, -1, 0.0, st
    if m in ("pay", "W", "JAM", "B"):
        st.update(look=(1.0, 0.3), smile=0.5)
        if m == "W":
            st.update(look=(0.2 * math.sin(t * 4), 0.6), pupil=0.9, smile=0.4)
        if m == "JAM": st.update(look=(1.0, 0.6), smile=0.2, worry=0.4)
        if m == "B":
            if t < T_LAUNCH + 0.1: st.update(look=(0.0, -0.3), pupil=0.55, worry=0.9, smile=0.0, mouth=0.5)
            elif t < T_LANDP: st.update(look=(-0.5, -1.0), pupil=1.0, smile=0.3, mouth=0.4)
            else: st.update(look=(1.0, 0.4), smile=0.5)
            if T_JPUMP0 <= t < T_JPUMP1:
                st.update(arms=1.0, smile=0.9, mouth=0.2, look=(1.0, 0.5))
            if t >= T_JPUMP1: st.update(smile=0.7, look=(1.0, 0.4))
        return REX_D, 0.0, -1, 0.0, st
    return None

def draw_jerry(cr, t):
    s_ = jerry_state(t)
    if s_ is None: return
    X, lift, face, pitch, st = s_
    blink = 0.0
    for b in (2.2, 6.0, 12.5, 19.8, 25.2, 36.9, 44.9, 49.0, 55.0):
        if b <= t < b + 0.16: blink = math.sin(math.pi * (t - b) / 0.16)
    cr.save(); cr.translate(0, -lift)
    O.draw_trex(cr, X, st, t, face=face, pitch=pitch, blink=blink)
    cr.restore()
    bob = O._walkbob(st)
    x, y = rex_world(X, lift, pitch, face, 215, 600)
    E32.draw_saddle(cr, x, y + 10 - bob, pitch * face + 0.08 * face, 1.0, sid=33510, stirrups=False)
    tx, ty = rex_world(X, lift, pitch, face, *E34.TAG_LH)
    E34.name_tag(cr, tx, ty - bob, 1.1, ang=(-0.12 + pitch * face) * (1 if face == -1 else -1), sid=36010)
    hx, hy = rex_world(X, lift, pitch, face, -235, 930)
    helmet(cr, hx, hy - bob, 300, sid=33020)
    # the potato it steals
    if mode(t) == "farm_truck" and T_JEAT - 0.25 <= t < T_JEAT + 0.3:
        mx, my = O.trex_pt(X, st, face=face, pitch=pitch, which="mouth")
        potato(cr, mx - 20, my - lift + 30, 60, ang=0.4, sid=40690)

# ================================================================ aliens
ALX = [DEP - 4880, DEP - 4630, DEP - 4380, DEP - 4130]
def draw_aliens(cr, t, m):
    for i, x in enumerate(ALX):
        look = (1.0, 0.0) if t >= CUT_DEPOT + 0.3 + 0.1 * i else (0.0, 0.0)
        both = 0.0; bob = 0.0
        if i == 1 and t < T_CHEER: both = 1.0
        if t >= T_CHEER and (m == "depot_arrive"):
            both = 1.0; bob = 30 * abs(math.sin((t - T_CHEER) * 9 + i))
        if m in ("W", "JAM", "B"):
            look = (1.0, -0.2) if m != "B" else (1.0, 0.3)
            if m == "W": look = (math.sin(t * 6 + i), -0.1)
        if m == "pay" and i == 3:
            # hands over the sack
            if t < T_GIVE1:
                hand = PCACHE.get("p", {}).get("rhand", (PAY_X + 70, FLOOR_Y - 380))
                u = smooth(ramp(t, T_GIVE0, T_GIVE1 - 0.05))
                rx, ry = lerp(x + 80, hand[0] - 10, u), lerp(FLOOR_Y - 300, hand[1] - 10, u)
                E36.alien(cr, x, FLOOR_Y, 1.0, look=(1.0, -0.3), reach=(rx, ry), sid=41500 + 20 * i)
                sack(cr, rx + 10, ry - 70, 0.8)
                continue
            look = (1.0, -0.3)
        E36.alien(cr, x, FLOOR_Y, 1.0, look=look, both_up=both, bob=bob, sid=41500 + 20 * i)
        if i == 1 and t < T_CHEER and m in ("depot_arrive",):
            sk_rect(cr, x - 170, FLOOR_Y - 600 - bob, x + 170, FLOOR_Y - 430 - bob, 4, sid=41600, fill=(0.97, 0.96, 0.92))
            draw_text(cr, "POTATOES?", x, FLOOR_Y - 515 - bob, 50)

def sack(cr, x, y, s=1.0, sid=41700):
    sk_poly(cr, [(x - 70 * s, y + 60 * s), (x - 85 * s, y - 20 * s), (x - 35 * s, y - 75 * s), (x + 35 * s, y - 75 * s), (x + 85 * s, y - 20 * s),
                 (x + 70 * s, y + 60 * s)], 5, sid=sid, fill=(0.78, 0.62, 0.38))
    sk_poly(cr, [(x - 35 * s, y - 75 * s), (x - 20 * s, y - 105 * s), (x + 20 * s, y - 105 * s), (x + 35 * s, y - 75 * s)], 4, sid=sid + 1,
            fill=(0.70, 0.55, 0.32))
    draw_text(cr, "$", x, y + 5 * s, int(80 * s), color=(40, 110, 50))

def kid_state(t):
    """(x, yf, look, arm, both, bob) or None."""
    m = mode(t)
    yk = YB2 + 260
    if m in ("JAM",):
        return KID_X0, yk, (1.0, -0.6), 0.0, 0.0, 0.0
    if m == "K":
        arm, both, bob = 0.0, 0.0, 0.0
        look = (1.0, -1.0)
        if T_KID0 <= t < T_KCHEER:
            arm = 0.55 + 0.45 * abs(math.sin((t - T_KID0) * 7.5))
        if t >= T_KCHEER:
            both = smooth(ramp(t, T_KCHEER, T_KCHEER + 0.15)) * (1 - ramp(t, T_SIL, T_SIL + 0.3)); bob = 25 * abs(math.sin((t - T_KCHEER) * 9)) * (1 - ramp(t, T_SIL, T_SIL + 0.3))
        if t >= T_FAR: look = (-0.6, -0.8)
        return KID_X0, yk, look, arm, both, bob
    if m == "B":
        if t < T_KWALK0:
            look = (-1.0, -0.8) if t > T_LAUNCH else (1.0, -1.0)
            return KID_X0, yk, look, 0.0, 0.0, 0.0
        if t < T_KWALK1:
            u = ramp(t, T_KWALK0, T_KWALK1, "linear")
            return lerp(KID_X0, PILE_X + 520, u), lerp(yk, FLOOR_Y + 120, u), (-1.0, 0.0), 0.0, 0.0, 16 * abs(math.sin((t - T_KWALK0) * 12))
        look = (-1.0, -0.6)
        arm, both, bob = 0.0, 0.0, 0.0
        if T_KPUMP0 <= t < T_KPUMP1: arm = 0.55 + 0.45 * abs(math.sin((t - T_KPUMP0) * 7.5))
        if t >= T_KC2:
            both = smooth(ramp(t, T_KC2, T_KC2 + 0.15)); bob = 25 * abs(math.sin((t - T_KC2) * 9)) * (1 - ramp(t, T_KC2 + 1.2, T_KC2 + 1.5))
        return PILE_X + 520, FLOOR_Y + 120, look, arm, both, bob
    return None

def draw_kid(cr, t):
    k = kid_state(t)
    if k is None: return
    x, yf, look, arm, both, bob = k
    E36.alien(cr, x, yf, 0.72, look=look, arm=arm, both_up=both, bob=bob, sid=41800)

# ================================================================ depot world
def draw_depot_bg(cr, t, painted=1.0, board=None):
    a, b = E34.mars_sky_ground(cr, DEP, seed=39)
    HOR = E34.HOR
    sk_poly(cr, [(DEP - 12000, HOR), (DEP - 8000, HOR - 260), (DEP - 4500, HOR - 120), (DEP - 1000, HOR - 380), (DEP + 2500, HOR - 160),
                 (DEP + 7000, HOR - 300), (DEP + 12000, HOR)], 5, sid=42010, fill=(0.80, 0.52, 0.38))
    cr.rectangle(a, HOR, b - a, FLOOR_Y - HOR + 1); cr.set_source_rgb(0.80, 0.46, 0.30); cr.fill()
    cr.rectangle(a, FLOOR_Y, b - a, 4000); cr.set_source_rgb(0.74, 0.40, 0.26); cr.fill()
    sketch_line(cr, [(a, FLOOR_Y), (b, FLOOR_Y)], 6, sid=42011, amp=0.3)
    # the highway
    cr.rectangle(a, FLOOR_Y + 60, b - a, 420); cr.set_source_rgb(0.36, 0.34, 0.35); cr.fill()
    sketch_line(cr, [(a, FLOOR_Y + 60), (b, FLOOR_Y + 60)], 5, sid=42012, amp=0.2)
    sketch_line(cr, [(a, FLOOR_Y + 480), (b, FLOOR_Y + 480)], 5, sid=42013, amp=0.2)
    x = a - (a - DEP) % 700
    while x < b:
        cr.rectangle(x, FLOOR_Y + 262, 330, 22); cr.set_source_rgb(0.98, 0.84, 0.25); cr.fill(); x += 700
    # HIGHWAY 1 sign
    sx = DEP + 1250
    sketch_line(cr, [(sx, FLOOR_Y + 20), (sx, FLOOR_Y - 900)], 12, sid=42020, amp=0.1, color=(0.5, 0.5, 0.55))
    sk_poly(cr, [(sx - 190, FLOOR_Y - 1350), (sx + 190, FLOOR_Y - 1350), (sx + 190, FLOOR_Y - 1050), (sx, FLOOR_Y - 880), (sx - 190, FLOOR_Y - 1050)],
            6, sid=42021, fill=(0.97, 0.97, 0.95))
    draw_text(cr, "MARS", sx, FLOOR_Y - 1265, 56)
    draw_text(cr, "1", sx, FLOOR_Y - 1080, 150)
    # the shed
    x0, x1 = DEP - 4300, DEP - 1300
    sk_rect(cr, x0, FLOOR_Y - 1500, x1, FLOOR_Y, 7, sid=42030, fill=(0.84, 0.84, 0.82))
    for k in range(1, 20):
        sketch_line(cr, [(x0 + k * 150, FLOOR_Y - 1480), (x0 + k * 150, FLOOR_Y - 10)], 3, sid=42031 + k % 7, amp=0.1, alpha=0.25)
    sk_poly(cr, [(x0 - 80, FLOOR_Y - 1500), (x1 + 80, FLOOR_Y - 1500), (x1 - 20, FLOOR_Y - 1640), (x0 + 20, FLOOR_Y - 1640)], 6, sid=42040,
            fill=(0.62, 0.62, 0.64))
    sk_rect(cr, DEP - 2700, FLOOR_Y - 1150, DEP - 1450, FLOOR_Y, 6, sid=42041, fill=(0.66, 0.66, 0.68))       # roll-up door
    for k in range(1, 9):
        sketch_line(cr, [(DEP - 2690, FLOOR_Y - 1150 + 128 * k), (DEP - 1460, FLOOR_Y - 1150 + 128 * k)], 3, sid=42042 + k % 5, amp=0.1, alpha=0.5)
    sk_rect(cr, DEP - 2780, FLOOR_Y - 120, DEP - 1370, FLOOR_Y, 5, sid=42050, fill=(0.55, 0.50, 0.45))         # the dock
    # roof sign
    for d in (-1, 1):
        sketch_line(cr, [(DEP - 2900 + d * 650, FLOOR_Y - 1640), (DEP - 2900 + d * 650, FLOOR_Y - 1720)], 10, sid=42060 + (d > 0), amp=0.1)
    sk_rect(cr, DEP - 3700, FLOOR_Y - 2120, DEP - 2100, FLOOR_Y - 1710, 6, sid=42062, fill=(0.97, 0.96, 0.92))
    if painted > 0.01:
        cr.save(); cr.rectangle(DEP - 3700, FLOOR_Y - 2130, 1600 * painted, 430); cr.clip()
        draw_text(cr, "MARS TRUCKING CO.", DEP - 2900, FLOOR_Y - 1915, 150, color=(200, 40, 40))
        cr.restore()
    if 0.0 < painted < 1.0:
        rx = DEP - 3700 + 1600 * painted
        sketch_line(cr, [(rx + 30, FLOOR_Y - 1915), (rx + 160, FLOOR_Y - 1915), (rx + 160, FLOOR_Y - 1400)], 14, sid=42065, amp=0.05, color=(0.5, 0.5, 0.55))
        sk_rect(cr, rx - 40, FLOOR_Y - 2080, rx + 40, FLOOR_Y - 1750, 5, sid=42066, fill=(0.85, 0.20, 0.18))
        sk_rect(cr, rx + 140, FLOOR_Y - 1400, rx + 180, FLOOR_Y - 1100, 4, sid=42067, fill=(0.30, 0.30, 0.35))
    # fleet board
    nb = board if board is not None else fleet(t)
    if not nb: return
    sk_rect(cr, DEP - 4180, FLOOR_Y - 1400, DEP - 2880, FLOOR_Y - 1000, 6, sid=42070, fill=(0.16, 0.20, 0.18))
    draw_text(cr, "FLEET:", DEP - 3530, FLOOR_Y - 1320, 70, color=(240, 240, 230))
    draw_text(cr, nb, DEP - 3530, FLOOR_Y - 1150, 120 if len(nb) < 6 else (100 if len(nb) < 9 else 90), color=(255, 215, 80))

def depot_pile_k(t):
    if t < T_POUR0: return 0.0
    return smooth(ramp(t, T_POUR0, T_POUR1 + 0.2))

PILE = []
_rp = random.Random(3939)
for _j in range(70):
    _u = _rp.uniform(0.04, 0.96)
    PILE.append((PILE_X - 470 + 940 * _u, _rp.uniform(0, 1) ** 0.6, _rp.uniform(-0.6, 0.6), _rp.uniform(60, 78), _u))
PILE.sort(key=lambda q: -q[1])

def draw_pile(cr, t, front=False):
    k = depot_pile_k(t)
    if k <= 0: return
    for i, (x, rh, a, r, u) in enumerate(PILE):
        if front and i % 3: continue
        h = 360 * math.sin(math.pi * u) * k * rh
        y = FLOOR_Y - 30 - h + (0 if not front else 60)
        jig = 0.0
        if T_LANDP <= t < T_LANDP + 0.35: jig = -40 * math.sin(math.pi * ramp(t, T_LANDP, T_LANDP + 0.35)) * math.sin(i)
        potato(cr, x, y + jig, r, ang=a, sid=42100 + i % 9)

def pour(cr, t):
    """potatoes tumbling out of the tipped trailer onto the pile."""
    if not (T_POUR0 <= t < T_POUR1 + 0.4): return
    rr = random.Random(77)
    R = r1(t)
    for i in range(26):
        t0 = T_POUR0 + i * 0.035
        if t < t0: continue
        u = ramp(t, t0, t0 + 0.5, "linear")
        if u >= 1: continue
        x0, y0 = R + 60, FLOOR_Y - 800
        x1, y1 = PILE_X + rr.uniform(-300, 300), FLOOR_Y - 120
        px = lerp(x0, x1, u); py = lerp(y0, y1, u * u)
        potato(cr, px, py, rr.uniform(60, 76), ang=8 * u + i, sid=42200 + i % 9)

# traffic on the highway (montage wide shots)
TRAFFIC = []
_t, _gap, _v = 16.95, 1.15, 3200.0
_cols = [(0.25, 0.45, 0.85), (0.30, 0.68, 0.35), (0.95, 0.78, 0.20), (0.62, 0.38, 0.78), RED, (0.20, 0.70, 0.75), (0.95, 0.55, 0.16)]
_i = 0
while _t < CUT_JAM:
    TRAFFIC.append((_t, _v, _cols[_i % len(_cols)]))
    _i += 1; _v = min(16000.0, _v * 1.13); _gap = max(4300.0 / _v, _gap * 0.86); _t += _gap

def draw_traffic(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    for i, (t0, v, col) in enumerate(TRAFFIC):
        if t < t0: continue
        fx = vx0 - 600 + v * (t - t0)
        if fx - TRL > vx1 + 200: continue
        rig_all(cr, fx, YB2, t, col, num=None, decal=True, him=True, smoke=0.0, sid=43000 + (i % 5) * 400)

JAM_COLS = [(0.25, 0.45, 0.85), (0.30, 0.68, 0.35), (0.95, 0.78, 0.20), (0.62, 0.38, 0.78), RED, (0.20, 0.70, 0.75)]
def draw_jam(cr, t, skip_orange=False):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    for k in range(-12, 13):
        fx = FX_J + 3900 * k
        if fx < vx0 - 200 or fx - TRL > vx1 + 200: continue
        if k == -1: continue          # a gap in the jam in front of the dock
        if k == 0:
            if skip_orange: continue
            rig_all(cr, fx, YB2, t, ORANGE, num="1,000,000", him=True, sid=44000)
        else:
            rig_all(cr, fx, YB2, t, JAM_COLS[k % len(JAM_COLS)], num=None, him=True, sid=44000 + (k % 5) * 300)

# ================================================================ space
def wobble(t):
    if t < T_WAVE0: return 0.0, 0.0
    d = math.exp(-(t - T_WAVE0) * 2.0)
    return 30 * math.sin((t - T_WAVE0) * 40) * d, 20 * math.sin((t - T_WAVE0) * 33) * d

RING_A, RING_B, RING_TILT = 1250.0, 260.0, -0.22
def ring_pt(a, cx, cy):
    x, y = RING_A * math.cos(a), RING_B * math.sin(a)
    c, s_ = math.cos(RING_TILT), math.sin(RING_TILT)
    return cx + x * c - y * s_, cy + x * s_ + y * c

def ring_trucks(cr, t, cx, cy, back):
    n = 90
    for i in range(n):
        a = 2 * math.pi * i / n
        if (math.sin(a) < 0) != back: continue
        x, y = ring_pt(a, cx, cy)
        col = JAM_COLS[i % len(JAM_COLS)]
        s_ = 0.85 + 0.25 * math.sin(a)
        cr.save(); cr.translate(x, y); cr.rotate(RING_TILT + (0.25 * math.cos(a)))
        cr.rectangle(-48 * s_, -18 * s_, 70 * s_, 30 * s_); cr.set_source_rgb(0.95, 0.95, 0.93); cr.fill_preserve()
        cr.set_source_rgb(*INKC); cr.set_line_width(3); cr.stroke()
        cr.rectangle(24 * s_, -14 * s_, 26 * s_, 26 * s_); cr.set_source_rgb(*col); cr.fill_preserve()
        cr.set_source_rgb(*INKC); cr.set_line_width(3); cr.stroke()
        cr.restore()

def draw_space(cr, t):
    E33.stars(cr, t, seed=39)
    jx, jy = wobble(t)
    cx, cy = SPX + jx, jy
    ring_trucks(cr, t, cx, cy, back=True)
    E33.draw_mars_planet(cr, cx, cy, 700, sid=34600)
    ring_trucks(cr, t, cx, cy, back=False)
    if t >= T_WAVE0:
        for k in range(4):
            q = ramp(t, T_WAVE0 + 0.12 * k, T_WAVE0 + 0.12 * k + 0.9, "linear")
            if 0 < q < 1:
                sc = 1 + 2.2 * q
                cr.save(); cr.translate(cx, cy); cr.rotate(RING_TILT); cr.scale(RING_A * sc, RING_B * sc * 1.6)
                cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
                cr.set_source_rgba(1.0, 0.95, 0.6, 0.85 * (1 - q)); cr.set_line_width(60 * (1 - q) + 10); cr.stroke()
        q = ramp(t, T_WAVE0, T_WAVE0 + 0.9)
        draw_text(cr, "HONK", cx, cy + 950, int(150 + 120 * q), color=(255, 220, 60), alpha=1 - ramp(t, T_WAVE0 + 0.6, T_WAVE0 + 1.0))

# ================================================================ montage background
def mont_speed(t):
    if t < T_SLOW0: return 3000.0 + 300 * (t - 18.0)
    return 4500.0 * (1 - ramp(t, T_SLOW0, T_SLOW1))

def mont_pos(t):
    """distance travelled (for the scrolling ground)."""
    if t < T_SLOW0: return 3000 * t + 150 * (t - 18.0) ** 2
    base = 3000 * T_SLOW0 + 150 * (T_SLOW0 - 18.0) ** 2
    d = 0.0; tt = T_SLOW0; dt = 1 / 60
    while tt < t: d += mont_speed(tt) * dt; tt += dt
    return base + d

def draw_mont_bg(cr, t):
    a, b = E34.mars_sky_ground(cr, MONT, seed=392)
    HOR = E34.HOR
    d = mont_pos(t)
    off = -(d * 0.15) % 3000
    pts = []
    x = a - 3000 + off
    while x < b + 3000:
        pts += [(x, HOR), (x + 800, HOR - 260), (x + 1700, HOR - 120), (x + 2400, HOR - 330)]
        x += 3000
    pts += [(b + 3000, HOR), (b + 3000, HOR + 10), (a - 3000, HOR + 10)]
    sk_poly(cr, pts, 5, sid=42500, fill=(0.80, 0.52, 0.38))
    cr.rectangle(a, HOR, b - a, FLOOR_Y - HOR + 1); cr.set_source_rgb(0.80, 0.46, 0.30); cr.fill()
    cr.rectangle(a, FLOOR_Y, b - a, 4000); cr.set_source_rgb(0.36, 0.34, 0.35); cr.fill()
    x = a - ((a + d) % 700)
    while x < b:
        cr.rectangle(x, FLOOR_Y + 230, 330, 22); cr.set_source_rgb(0.98, 0.84, 0.25); cr.fill(); x += 700
    sp = mont_speed(t)
    if sp > 500:
        rr = random.Random(int(t * 30))
        for k in range(8):
            y = HOR + rr.uniform(-600, 250)
            x = rr.uniform(a, b)
            sketch_line(cr, [(x, y), (x + 500, y)], 5, sid=42510 + k, amp=0.1, alpha=0.35 * min(1.0, sp / 3000))

def mont_bob(t):
    return 6 * math.sin(t * 23) * min(1.0, mont_speed(t) / 3000)

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("cab", lelb=(470, 990), lhand=(500, 1110), relb=(610, 990), rhand=(580, 1110), nowalk=1.0, feet_lag=0.6)
P_("cab_cord", lelb=(470, 990), lhand=(500, 1110), relb=(690, 770), rhand=(772, 560), rhand_t="grip", nowalk=1.0, feet_lag=0.6)
P_("cab_pull", lelb=(470, 990), lhand=(500, 1110), relb=(690, 820), rhand=(772, 660), rhand_t="grip", nowalk=1.0, feet_lag=0.6)
P_("hold_sack", relb=(640, 960), rhand=(650, 1040), rhand_t="grip")
P_("hold_horn", relb=(650, 900), rhand=(660, 860), rhand_t="grip")
P_("squeeze", relb=(650, 905), rhand=(660, 870), rhand_t="fist")

# ================================================================ scene (him)
deadpan_pull = E35.deadpan_pull
S = M.Scene(start_body="stand", start_face="deadpan", x0=HX_L - 540)
S.auto_blinks = True
S.floor = False
S.card("andreykrasikov81", "make a trucking empire", "0", t0=0.3)
CAM_A = cam(HX_L - 250, 0.42, fs=1680)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A

# ---------------------------------------------------------------- A: the farm
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_LOOKM, "stand", "dead_stare", dur=0.35, turn=-0.5, look=(-1.0, -0.3), lid=0.3)
S.camera(T_LOOKM - 0.1, *cam(HX_L - 400, 0.42, fs=1680), 0.5)
S.sfx(T_LOOKM + 0.2, "chomp", 0.04)
deadpan_pull(S, T_PULL, "truck", lambda cr, x, y, s, t, p: None, (HX_L + 700, FLOOR_Y - 250))
S.camera(T_PULL, *cam(HX_L + 150, 0.46, fs=1670), 1.6)
S.sfx(POP_TRUCK + 0.05, "kaboom", 0.08, dur=0.8); S.sfx(POP_TRUCK + 0.08, "thud", 0.08)
S.cut(CUT_WIDE - FR, cam=cam(HX_L + 2050, 0.175, fs=1760))
S.set(CUT_WIDE, "stand", "dead_stare", dur=0.3, turn=0.6, look=(1.0, -0.6), lid=0.25)
S.set(T_LOOKUS, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)

# ---------------------------------------------------------------- B: reversing + loading (in the cab)
S.cut(CUT_REV - FR, cam=cam(HX_L + 500, 0.20, fs=1740))
S.set(CUT_REV - FR, "cab", "dead_stare", dur=0.0, turn=-0.4, look=(-1.0, 0.0), lid=0.4)
S.camera(T_REV0, *cam(HX_L + 100, 0.20, fs=1740), T_BUMP - T_REV0)
b_ = T_REV0
while b_ < T_BUMP - 0.1:
    S.sfx(b_, snd("beep.wav"), 0.035); b_ += 0.45
S.sfx(T_REV0, "whine", 0.012, dur=T_BUMP - T_REV0)
S.sfx(T_CRUNCH, "kaboom", 0.07, dur=0.5); S.sfx(T_CRUNCH, "clack", 0.08); S.sfx(T_CRUNCH + 0.06, "clack", 0.05)
S.sfx(T_BUMP, "thud", 0.12); S.shake(T_BUMP, 0.35, 10)
for k in range(10): S.sfx(T_BUMP + 0.1 + 0.05 * k, "pop", 0.025)
S.set(T_BUMP + 0.05, "cab", "dead_stare", dur=0.08, ease="snap", turn=-0.4, look=(-1.0, -0.2), lid=0.1, eyescale=1.05)
S.sfx(T_JHOP1, "thud", 0.09); S.shake(T_JHOP1, 0.25, 7)
S.sfx(T_JEAT + 0.2, "chomp", 0.08)
S.cut(CUT_STARE - FR, cam=(FX_L - 760, FLOOR_Y - 1000, 1.05))
S.set(CUT_STARE - FR, "cab", "dead_stare", dur=0.0, turn=-0.3, look=(-0.8, -0.8), lid=0.4)
S.set(CUT_STARE + 0.3, "cab", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.sfx(CUT_STARE + 0.15, "gulp", 0.04)

# ---------------------------------------------------------------- C: drive out
S.cut(CUT_DRIVE - FR, cam=cam(FX_L - 1500, 0.22, fs=1740))
S.set(CUT_DRIVE - FR, "cab", "deadpan", dur=0.0, look=(1.0, 0.0), turn=0.5)
S.set(T_HONK1 - 0.15, "cab_cord", "deadpan", dur=0.12, look=(1.0, 0.0), turn=0.5)
S.set(T_HONK1, "cab_pull", "deadpan", dur=0.08, ease="snap", look=(1.0, 0.0), turn=0.5)
S.set(T_HONK1 + 0.6, "cab", "deadpan", dur=0.2, look=(1.0, 0.0), turn=0.5)
S.sfx(T_HONK1, snd("honk.wav"), 0.10)
S.sfx(T_GO, "kaboom", 0.03, dur=1.5)
S.sfx(CUT_DEPOT - 0.9, "wind", 0.08, dur=1.2)
_ck = []
t_ = CUT_DRIVE
while t_ < CUT_DEPOT - FR:
    _ck.append((t_, cam(fx1(t_) - 1450, 0.22, fs=1740), 0.1, "linear")); t_ += 0.1
S.camkeys += _ck

# ---------------------------------------------------------------- D: the depot
S.cut(CUT_DEPOT - FR, cam=cam(DEP - 1450, 0.165, fs=1760))
S.set(CUT_DEPOT - FR, "cab", "deadpan", dur=0.0, look=(1.0, 0.0), turn=0.4)
S.sfx(T_STOP - 0.25, snd("brake.wav"), 0.06); S.sfx(T_STOP - 0.3, "skid", 0.05, dur=0.4)
S.set(T_STOP + 0.2, "cab", "dead_stare", dur=0.3, turn=-0.5, look=(-1.0, 0.2), lid=0.35)
S.sfx(T_JOFF1, "thud", 0.10); S.shake(T_JOFF1, 0.25, 7)
S.sfx(T_TIP0, "whine", 0.015, dur=0.5)
for k in range(16): S.sfx(T_POUR0 + 0.05 * k, "pop", 0.02 + 0.01 * (k % 2))
S.sfx(T_CHEER, "boing", 0.025); S.sfx(T_CHEER + 0.1, "pop", 0.03)

# pay
S.cut(CUT_PAY - FR, cam=cam(DEP - 4000, 0.46, fs=1670), x=PAY_X - 540)
S.set(CUT_PAY - FR, "stand", "dead_stare", dur=0.0, turn=-0.3, look=(-1.0, 0.0), lid=0.4)
S.set(T_GIVE1 - 0.15, "hold_sack", "dead_stare", dur=0.15, turn=-0.3, look=(-0.8, 0.3), lid=0.35)
S.sfx(T_GIVE1, "pat", 0.06); S.sfx(T_GIVE1 + 0.05, "clack", 0.03)
S.set(T_SACKLOOK, "hold_sack", "dead_stare", dur=0.3, turn=0.1, look=(0.6, 0.9), lid=0.3)
S.set(T_SACKUS, "hold_sack", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)

# the sign
S.cut(CUT_SIGN - FR, cam=(DEP - 3000, FLOOR_Y - 1450, 0.6))
S.sfx(T_ROLL0, "rummage", 0.03); S.sfx(T_ROLL0 + 0.3, "rummage", 0.03)
S.sfx(T_HORN2, snd("honk.wav"), 0.04); S.sfx(T_FLIP2, "flip", 0.06)

# ---------------------------------------------------------------- E: the empire (montage)
CAM_W = cam(DEP - 1450, 0.165, fs=1760)
CAM_C = (MONT - 760, FLOOR_Y - 1010, 1.05)
for kind, t0 in SHOTS:
    if kind == "W":
        S.cut(t0 - FR, cam=CAM_W)
        S.sfx(t0 + 0.05, "whoosh", 0.05, dur=0.4)
    elif kind == "C":
        S.cut(t0 - FR, cam=CAM_C)
for (t0, col, num, ncups, lid) in CABS:
    S.set(t0 - FR, "cab", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=lid, twitch=0.0 if lid < 0.5 else (lid - 0.5) * 2)
for t0, s_ in FLEET[2:]:
    S.sfx(t0, "flip", 0.05)
for (t0, v, col) in TRAFFIC:
    S.sfx(t0 + 0.35, snd("honk.wav"), 0.015)
# the exhausted hold in #1,000,000
c5 = CABS[-1][0]
S.set(c5 + 0.3, "cab", "dead_stare", dur=0.8, look=(0.0, 0.0), lid=0.74, twitch=0.7, quiver=0.3, sweat=0.0)
S.camera(c5, MONT - 760, FLOOR_Y - 1030, 1.15, CUT_JAM - c5, "linear")
hb = c5 + 0.25; gap = 0.6
while hb < CUT_JAM - 0.1:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.12, "thud", 0.03); hb += gap; gap = max(0.3, gap * 0.93)
S.sfx(T_SLOW0, snd("brake.wav"), 0.04)
S.set(T_SLOW1, "cab", "dead_stare", dur=0.3, look=(1.0, 0.0), turn=0.5, lid=0.6, twitch=0.3)

# the jam
S.cut(CUT_JAM - FR, cam=cam(DEP - 1450, 0.165, fs=1760))
S.camera(CUT_JAM + 0.2, *cam(DEP - 1000, 0.085, fs=1450), CUT_SP1 - CUT_JAM - 0.2)
S.sfx(CUT_JAM + 0.1, "wind", 0.05, dur=1.3)
# space
S.cut(CUT_SP1 - FR, cam=(SPX, 60, 0.36))
S.camera(CUT_SP1 + 0.1, SPX, 40, 0.42, CUT_K - CUT_SP1 - 0.1, "linear")
S.sfx(CUT_SP1 + 0.2, "twinkle", 0.02)

# ---------------------------------------------------------------- F: the kid + the honk
CAM_K = (FX_J - 700, YB2 - 650, 0.62)
S.cut(CUT_K - FR, cam=CAM_K)
S.set(CUT_K - FR, "cab", "dead_stare", dur=0.0, look=(1.0, 0.0), turn=0.4, lid=0.6, twitch=0.2)
S.set(T_HLOOK, "cab", "dead_stare", dur=0.35, turn=0.5, look=(0.8, 0.9), lid=0.45, twitch=0.0)
S.set(T_HLOOK + 0.6, "cab", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.set(T_CORD - 0.2, "cab_cord", "dead_stare", dur=0.2, turn=0.3, look=(0.8, 0.9), lid=0.45)
S.set(T_HONK, "cab_pull", "dead_stare", dur=0.08, ease="snap", turn=0.3, look=(0.8, 0.9), lid=0.4)
S.sfx(T_HONK, snd("honk.wav"), 0.12)
S.set(T_HONK + 0.75, "cab", "dead_stare", dur=0.25, turn=0.3, look=(0.8, 0.9), lid=0.45)
S.sfx(T_KCHEER, "boing", 0.02)
S.set(T_HFRONT, "cab", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.sfx(T_FAR, snd("honk_far.wav"), 0.04)
S.sfx(T_FAR + 0.45, snd("honk_far.wav"), 0.07)
S.sfx(T_FAR + 0.75, snd("honk.wav"), 0.06)
S.set(T_FAR + 0.3, "cab", "dead_stare", dur=0.6, turn=0.0, look=(0.0, 0.0), lid=0.0, eyescale=1.12, pupil=0.6)
S.camera(T_FAR, FX_J - 760, YB2 - 1000, 0.95, CUT_SP2 - T_FAR, "linear")
# space: the shockwave
S.cut(CUT_SP2 - FR, cam=(SPX, 60, 0.33))
S.sfx(T_WAVE0, snd("honk_far.wav"), 0.12); S.sfx(T_WAVE0, "kaboom", 0.25, dur=1.8)
S.shake(T_WAVE0, 0.9, 14)
# the blast
S.cut(CUT_BL - FR, cam=cam(DEP - 1450, 0.165, fs=1760))
S.set(CUT_BL - FR, "cab", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.0, eyescale=1.12)
S.sfx(CUT_BL, "kaboom", 0.45, dur=2.2); S.shake(CUT_BL, 1.0, 22)
S.sfx(T_LAUNCH, "whoosh", 0.10, dur=1.4)
S.set(T_LAUNCH - 0.05, "cannonball", "dead_stare", dur=0.1, look=(0.0, 0.0), lid=0.1, eyescale=1.05)
S.cut(T_LAUNCH - FR)
S.cut(T_LANDP - FR)
S.set(T_LANDP - FR, "sit_floor", "dead_stare", dur=0.08, ease="snap", look=(0.0, 0.0), lid=0.1)
S.sfx(T_LANDP, "thud", 0.14); S.shake(T_LANDP, 0.4, 14)
for k in range(6): S.sfx(T_LANDP + 0.05 + 0.05 * k, "pop", 0.03)
S.set(T_LANDP + 0.35, "sit_floor", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.45)
S.cut(T_KWALK0 - FR, cam=cam(PILE_X + 420, 0.40, fs=1690))
S.set(T_KPUMP0, "sit_floor", "dead_stare", dur=0.3, turn=0.4, look=(1.0, 0.2), lid=0.4)

# ---------------------------------------------------------------- G: the button
S.cut(CUT_STAND - FR, cam=cam(PILE_X + 450, 0.42, fs=1680), x=HB - 540)
S.set(CUT_STAND - FR, "stand", "dead_stare", dur=0.0, turn=0.4, look=(1.0, 0.3), lid=0.45)
S.x = HB - 540
deadpan_pull(S, T_PULL2, "horn", lambda cr, x, y, s, t, p: horn_drawer(cr, t, p), (0, 0), held=True)
S.set(POP_HORN + 0.25, "hold_horn", "dead_stare", dur=0.3, turn=0.3, look=(1.0, 0.3), lid=0.45)
S.set(T_SQ - 0.08, "squeeze", "dead_stare", dur=0.08, ease="snap", turn=0.3, look=(1.0, 0.3), lid=0.45)
S.sfx(T_SQ, snd("bikehorn.wav"), 0.06)
S.set(T_SQ + 0.25, "hold_horn", "dead_stare", dur=0.15, turn=0.3, look=(1.0, 0.3), lid=0.45)
S.sfx(T_KC2, "boing", 0.025)
S.set(T_JPUMP0 + 0.3, "hold_horn", "dead_stare", dur=0.3, turn=0.5, look=(1.0, -0.4), lid=0.4)
S.sfx(T_LONE, snd("honk.wav"), 0.025)
S.set(T_HELOOK, "hold_horn", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.camera(T_HELOOK, *cam(PILE_X + 350, 0.46, fs=1670), 0.6)

# ---------------------------------------------------------------- the ask (at the depot)
S.cut(CUT_ASK - FR, cam=cam(HB + 150, 0.48, fs=1665), x=HB - 540)
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.x = HB - 540
S.the_ask(T_ASK, hold=HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HB + 80, 0.52, fs=1655), 5.0)
T_END = S.t
S.blink(5.2, 11.2, 14.0, 27.5, 39.0, 46.0)
S.camkeys.sort(key=lambda k: k[0])

# ---------------------------------------------------------------- held things
def horn_drawer(cr, t, p):
    if t < CUT_STAND - FR or t >= CUT_ASK - FR: return
    hx, hy = p["rhand"]
    sq = 1.0
    if T_SQ - 0.08 <= t < T_SQ + 0.25: sq = 0.6
    cr.save(); cr.translate(hx + 10, hy - 20)
    sk_rect(cr, -10, -12, 70, 12, 3, sid=42800, fill=(0.95, 0.80, 0.25))                 # brass tube
    sk_poly(cr, [(70, -12), (120, -38), (120, 38), (70, 12)], 3, sid=42801, fill=(0.95, 0.80, 0.25))
    cr.save(); cr.translate(-40, 0); cr.scale(sq, 1)
    sk_ell(cr, 0, 0, 42, 34, 4, sid=42802, fill=(0.88, 0.15, 0.15))                       # rubber bulb
    cr.restore(); cr.restore()
    if T_SQ <= t < T_SQ + 0.45:
        draw_text(cr, "honk.", hx + 230, hy - 200, 120, alpha=1 - ramp(t, T_SQ + 0.25, T_SQ + 0.45))

# ---------------------------------------------------------------- the flight
FL_X0, FL_Y0 = FX_J - 790, YB2 - 592
FL_X1, FL_Y1 = PILE_X, FLOOR_Y - 28 - 250
def fly_pos(t):
    u = ramp(t, T_LAUNCH, T_LANDP, "linear")
    x = lerp(FL_X0, FL_X1, u)
    y = lerp(FL_Y0, FL_Y1, u) - 2300 * 4 * u * (1 - u)
    return x, y, -3 * math.pi * smooth(u)

# ---------------------------------------------------------------- hooks
def place(p, x, y):
    hx, hy = p["hip"]
    dx, dy = x - hx, y - hy
    for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)

def seated_legs(p):
    hx, hy = p["hip"]
    p["lknee"] = (hx - 70, hy + 107); p["lfoot"] = (hx - 65, hy + 242)
    p["rknee"] = (hx + 70, hy + 107); p["rfoot"] = (hx + 65, hy + 242)

def cab_where(t):
    """(FX, yb) of the cab he's sitting in, or None."""
    m = mode(t)
    if m == "farm_truck": return fx1(t), FLOOR_Y
    if m == "depot_arrive": return fx1(t), FLOOR_Y
    if m == "C": return MONT, FLOOR_Y + mont_bob(t)
    if m == "K": return FX_J, YB2
    if m == "B" and t < T_LAUNCH: return FX_J + 25 * math.sin(t * 50) * (1 - ramp(t, CUT_BL, T_LAUNCH)), YB2
    return None

def hook_main(t, p):
    m = mode(t)
    cw = cab_where(t)
    if cw is not None:
        FX, yb = cw
        place(p, FX - 790, yb - 592)
        seated_legs(p)
        p["nowalk"] = 1.0
    elif m in ("sign", "W", "JAM", "SP1", "SP2"):
        p["show"] = 0.0
    elif m == "B":
        if t < T_LANDP:
            x, y, ang = fly_pos(t)
            hx, hy = p["hip"]
            c, s_ = math.cos(ang), math.sin(ang)
            for k in L.JOINTS:
                dx, dy = p[k][0] - hx, p[k][1] - hy
                p[k] = (x + dx * c - dy * s_, y + dx * s_ + dy * c)
            p["nowalk"] = 1.0
        elif t < CUT_STAND - FR:
            hx, hy = p["hip"]
            place(p, FL_X1, hy - 250)
            p["nowalk"] = 1.0
    PCACHE["p"] = dict(p)
    return p
PCACHE = {}
S.hook(hook_main)

# ---------------------------------------------------------------- draw
def world(cr, t):
    m = mode(t)
    if m in ("farm_stand", "farm_truck"):
        E38.draw_farm(cr, 80.0)
        draw_potty(cr, t)
        draw_jerry_if = True
        if not (m == "farm_truck" and t >= T_JHOP0):
            draw_jerry(cr, t)
        draw_mound(cr, t)
        if t >= POP_TRUCK:
            rig_back(cr, fx1(t), FLOOR_Y, t, load=load1(t), smoke=smoke1(t))
        if m == "farm_truck" and t >= T_JHOP0:
            draw_jerry(cr, t)
        return
    if m == "depot_arrive":
        draw_depot_bg(cr, t, painted=0.0, board="")
        draw_pile(cr, t)
        rig_back(cr, fx1(t), FLOOR_Y, t, load=load1(t), tilt=tilt1(t), smoke=smoke1(t))
        draw_jerry(cr, t)
        return
    if m == "pay":
        draw_depot_bg(cr, t, painted=0.0, board="")
        rig_all(cr, FX_D, FLOOR_Y, t, RED, decal=False, him=False, sid=45000)
        draw_pile(cr, t)
        draw_jerry(cr, t)
        return
    if m == "sign":
        draw_depot_bg(cr, t, painted=ramp(t, T_ROLL0, T_ROLL1, "linear"), board=fleet(t))
        return
    if m in ("W", "JAM", "K", "B"):
        draw_depot_bg(cr, t, painted=1.0)
        rig_all(cr, FX_D, FLOOR_Y, t, RED, num="1", decal=True, him=False, sid=45000)
        draw_pile(cr, t)
        draw_jerry(cr, t)
        if m == "W": draw_traffic(cr, t)
        else: draw_jam(cr, t, skip_orange=True)
        if m in ("JAM", "W"):
            draw_jam_orange = (m == "JAM")
            if draw_jam_orange: rig_all(cr, FX_J, YB2, t, ORANGE, num="1,000,000", him=True, sid=44000)
        if m in ("K", "B"):
            jx = 25 * math.sin(t * 50) * (1 - ramp(t, CUT_BL, T_LAUNCH)) if m == "B" else 0.0
            rig_back(cr, FX_J + jx, YB2, t, smoke=1.0 if (m == "K" and T_HONK <= t < T_HONK + 0.9) else 0.0, banner=False, sid=46000)
            if m == "B" and t >= T_LAUNCH:
                cups(cr, FX_J, YB2, 12)
                rig_front(cr, FX_J, YB2, t, ORANGE, num="1,000,000", decal=True, sid=46200)
        return
    if m == "C":
        draw_mont_bg(cr, t)
        info = cab_info(t)
        rig_back(cr, MONT, FLOOR_Y + mont_bob(t), t, smoke=0.6, banner=False, sid=46000)
        return
    if m in ("SP1", "SP2"):
        draw_space(cr, t); return
S.background(world)

def draw_my_helmet(cr, t, p):
    if p.get("show", 1.0) < 0.5: return
    hx, hy = p["head"]
    helmet(cr, hx + 6, hy - 10, 175, sid=33000)

def cord(cr, FX, yb, t, p, pulled):
    cr.save(); cr.rectangle(FX - 1060, yb - 1300, 540, 430); cr.clip()
    top = (FX - 568, yb - 1300)
    if pulled:
        hx, hy = p["rhand"]
        end = (hx, hy)
    else:
        end = (FX - 568, yb - 1160)
    sketch_line(cr, [top, end], 5, sid=42900, amp=0.05, color=(0.85, 0.85, 0.80))
    sk_ell(cr, end[0], end[1] + 12, 12, 22, 3, sid=42901, fill=(0.2, 0.2, 0.22))
    cr.restore()

def props_front(cr, t, p, ly):
    if ly != "front": return
    m = mode(t)
    draw_my_helmet(cr, t, p)
    cw = cab_where(t)
    if cw is not None:
        FX, yb = cw
        pulled = (T_HONK1 - 0.15 <= t < T_HONK1 + 0.6) or (T_CORD - 0.2 <= t < T_HONK + 0.75)
        cord(cr, FX, yb, t, p, pulled)
        steering(cr, FX, yb)
        if m == "C":
            info = cab_info(t)
            cups(cr, FX, yb, info[3])
            if info[0] == CABS[-1][0]: cb_radio(cr, FX, yb, t)
            rig_front(cr, FX, yb, t, info[1], num=info[2], decal=True, sid=46200)
        elif m in ("K", "B"):
            cups(cr, FX, yb, 12)
            rig_front(cr, FX, yb, t, ORANGE, num="1,000,000", decal=True, sid=46200)
        else:
            rig_front(cr, FX, yb, t, RED, decal=(m == "depot_arrive" and False), sid=40100)
    elif m in ("farm_stand",) and t >= POP_TRUCK:
        rig_front(cr, fx1(t), FLOOR_Y, t, RED, sid=40100)
    # pop dust when the truck lands
    if m == "farm_stand" and POP_TRUCK <= t < POP_TRUCK + 0.8 and t >= CUT_WIDE - FR:
        pass
    if m in ("farm_stand",) and CUT_WIDE - FR <= t < CUT_WIDE + 0.6:
        q = ramp(t, CUT_WIDE - 0.3, CUT_WIDE + 0.6)
        for j in range(8):
            O.draw_smoke_puff(cr, FX0 - TRL + 450 * j, FLOOR_Y - 80 - 100 * q, 200 + 120 * q, alpha=0.7 * (1 - q), dark=0.15)
    if m == "farm_truck":
        if t >= T_GO:
            if t >= CUT_DEPOT - 1.6: E35.draw_dust_devil(cr, t, DD)
            if t >= CUT_DEPOT - 0.35:
                vx0, vy0, vx1, vy1 = O._visible(cr)
                cr.rectangle(vx0 - 100, vy0 - 100, vx1 - vx0 + 200, vy1 - vy0 + 200)
                cr.set_source_rgba(0.80, 0.55, 0.40, ramp(t, CUT_DEPOT - 0.35, CUT_DEPOT - 0.05)); cr.fill()
        if T_BUMP <= t < T_BUMP + 0.5:
            q = ramp(t, T_BUMP, T_BUMP + 0.5)
            for j in range(5):
                O.draw_smoke_puff(cr, MOUND_X + 500 + 140 * j, FLOOR_Y - 200 - 150 * j * q, 160 + 100 * q, alpha=0.7 * (1 - q), dark=0.15)
    if m == "depot_arrive":
        if t < CUT_DEPOT + 0.5:
            k = 1 - ramp(t, CUT_DEPOT, CUT_DEPOT + 0.5)
            for j in range(6):
                O.draw_smoke_puff(cr, DEP - 4600 + 200 * math.sin(j), FLOOR_Y - 300 - 300 * j, 400, alpha=0.9 * k, dark=0.15)
        pour(cr, t)
        draw_aliens(cr, t, m)
        draw_pile(cr, t, front=True)
    if m == "pay":
        draw_aliens(cr, t, m)
        if t >= T_GIVE1 - 0.05:
            hx, hy = p["rhand"]
            sack(cr, hx + 5, hy + 40, 0.85)
    if m in ("W", "JAM", "K", "B"):
        draw_aliens(cr, t, m)
        if m == "B" and t < CUT_STAND - FR: draw_pile(cr, t, front=True)
    if m in ("JAM", "K", "B"):
        draw_kid(cr, t)
    if m == "K" and T_HONK <= t < T_HONK + 0.6:
        draw_text(cr, "HONK", FX_J - 1300, YB2 - 1480, 120, color=(200, 40, 40), alpha=1 - ramp(t, T_HONK + 0.35, T_HONK + 0.6))
    if m == "B" and CUT_BL - FR <= t < CUT_BL + 1.0:
        q = ramp(t, CUT_BL, CUT_BL + 1.0)
        vx0, vy0, vx1, vy1 = O._visible(cr)
        x = lerp(vx1 + 400, vx0 - 1500, q)
        for j in range(14):
            O.draw_smoke_puff(cr, x + 400 * (j % 2) + 150 * math.sin(j * 1.7), FLOOR_Y + 300 - 300 * (j // 2), 450, alpha=0.55 * (1 - 0.6 * q), dark=0.0)
    if m == "B" and T_LAUNCH <= t < T_LANDP + 0.3:
        # potatoes flung with him
        rr = random.Random(5)
        for i in range(6):
            u = ramp(t, T_LAUNCH + 0.05 * i, T_LANDP + 0.2, "linear")
            if 0 < u < 1:
                x = lerp(PILE_X + rr.uniform(-200, 200), PILE_X + rr.uniform(-1500, 1500), u)
                y = FLOOR_Y - 200 - 3000 * 4 * u * (1 - u) * rr.uniform(0.4, 0.9) + 300 * u
                potato(cr, x, y, 60, ang=8 * u + i, sid=42300 + i)
S.prop(props_front)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END)
    else:
        S.render("day039.mp4")

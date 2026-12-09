"""Day 48: IG @cr1ms0n_h0rnet: "Go to the moon, date an alien and have children". See BEATS.md.
At the end of the antenna he reads the card and spots the moon up on the right. He jumps off. Drifting through space he tumbles,
drifts off course, pulls a fire extinguisher from his hip and jets himself round into the moon - head first into the dust.
A golf ball and an 18 pin. An alien with a pink bow sits alone on a rock looking at the Earth. A rose from the hip (it frosts
over); she eats it, her antennae glow. Date: a candlelit table - the match won't light (no air), her glowing antenna lights it.
No food: he cuts a wedge out of the ground - cheese. A cow jumps over. He moonwalks, floats off into space; she stretches her arm,
reels him back, hops the table and kisses his cheek (curl springs). A stork in a fishbowl helmet: SIGN HERE, a baby alien with
his curl. Another. Another. A shadow: a GIANT stork, a GIANT bundle - a waterfall of babies buries him. A mountain of curly
babies, his head on top; one boings his curl. The ask on top of the pile, on the moon.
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
_spec = importlib.util.spec_from_file_location("ep046_episode", os.path.join(HERE, "..", "ep046", "episode.py"))
E46 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E46)
L.render_frame = _RF; L.sign_front = _SF
E44, E41, E35 = E46.E44, E46.E41, E46.E35

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
_lw = E44._lw
hsh = E44.hsh
keys_at = E44.keys_at
deadpan_pull = E35.deadpan_pull

def cam(x, z, fs=1530):
    return (x, FLOOR_Y - (fs - 960) / z, z)

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("aim_l", lelb=(430, 1000), lhand=(360, 1050), relb=(520, 1010), rhand=(430, 1080), lhand_t="grip", rhand_t="grip")
P_("offer", relb=(660, 960), rhand=(790, 900), rhand_t="grip")
P_("match", relb=(640, 960), rhand=(720, 880), rhand_t="grip")
P_("flail", lelb=(420, 760), lhand=(340, 640), relb=(660, 760), rhand=(740, 640), lhand_t="open", rhand_t="open",
   lknee=(500, 1300), rknee=(600, 1290), lfoot=(470, 1450), rfoot=(640, 1440), nowalk=1.0)
P_("float", lelb=(420, 900), lhand=(330, 860), relb=(660, 900), rhand=(750, 860), lhand_t="open", rhand_t="open",
   lknee=(500, 1300), rknee=(590, 1290), lfoot=(480, 1440), rfoot=(620, 1430), nowalk=1.0)
P_("cut_down", relb=(660, 1080), rhand=(720, 1250), rhand_t="grip")
P_("hold_up", relb=(660, 1000), rhand=(720, 950), rhand_t="grip")
P_("sign_it", relb=(650, 980), rhand=(720, 950), rhand_t="grip")
P_("cradle", lelb=(450, 1000), lhand=(510, 1050), relb=(630, 1000), rhand=(590, 1050), lhand_t="mitt", rhand_t="mitt")
P_("reach_up", relb=(600, 640), rhand=(640, 480), rhand_t="open", lelb=(430, 900), lhand=(380, 860), lhand_t="open")

# ================================================================ places
TIPX = E46.TIPX                       # the end of the antenna
TF46 = E46.T_ASK + 3.0                # day 46's tip, frozen as it was left
MOON_A = (TIPX + 380.0, FLOOR_Y - 2150.0)  # the moon as seen from the antenna (small)
DX = 190000000.0                      # the drift
MX = 200000000.0                      # the moon (crash site)
CRASH_X = MX
EXT_REST = (MX - 330.0, FLOOR_Y - 30)   # the empty extinguisher where it fell
GOLF_X = MX + 300.0
ROCK_X = MX + 1050.0                  # her rock
TBX = MX + 3000.0                     # the date table
HXD = TBX - 470.0                     # him at the table
GXD = TBX + 470.0                     # her at the table
CANDLE = (TBX, FLOOR_Y - 360 - 240)   # the wick
EARTH_M = (MX + 300.0, FLOOR_Y - 2350.0, 330.0)   # the Earth in the moon's sky (moves with the camera: drawn relative)

# ================================================================ timeline
T_READ = 0.3
T_LOOKM = 2.7; T_HEADM = 2.95
T_CROUCH = 3.6; T_JUMP = 4.1; T_GONE = 4.85
CUT_DRIFT = 5.0
SPIN0, SPIN1 = 5.6, 9.2
OFF0, OFF1 = 8.0, 9.4
T_EXT = 9.4                            # pocket pull (POP at +2.1)
T_AIM = 11.65; T_SPRAY = 11.85; RUSH1 = 13.4
CUT_CRASH = 13.5; T_STANDC = 14.6
T_GOLF = 14.9; T_SEEHER = 15.5; T_LOOKUS = 16.6
T_ROSE = 17.6                          # POP at +2.1
T_FROST = T_ROSE + 2.25
WALK0, WALK1 = 20.5, 21.3; T_OFFER = 21.35
T_HTURN = 21.6; T_TAKE = 22.0; T_BITE = 22.45; T_CHEW1 = 23.1; T_GLOW = 22.9
CUT_DATE = 23.8
T_STRIKE1 = 24.15; T_STRIKE2 = 24.85; T_STARE1 = 25.4
T_LEAN0, T_LEAN1 = 25.85, 26.25; T_LIT = 26.3; T_UNLEAN = 26.75
T_KNIFE = 27.0                         # POP at +2.1
T_CUT = 29.4; T_LIFT = 29.8; T_PLATE = 30.25; T_NIBBLE = 30.6; T_TWIST = 30.9
COW0, COW1 = 31.3, 32.8
MW0 = 33.0; FLOAT0 = 34.1; MW1 = 35.6
T_GRAB = 35.6; T_REEL1 = 36.1
HOP0, HOP_K, HOP1 = 36.15, 36.55, 36.95
T_SMILE = 37.3
ST1_0, ST1_IN = 38.0, 38.6; T_SIGN0, T_SIGN1 = 38.75, 39.25; T_DROP1 = 39.4; T_OPEN1 = 39.7; ST1_OUT = 39.9
T_LITTLE = 40.15
ST2_0, T_DROP2 = 40.6, 41.0
ST3_0, T_DROP3 = 41.15, 41.5
T_SHADOW = 42.0; T_LOOKUP = 42.25
CUT_GIANT = 42.6; T_KNOT = 43.3
CUT_POUR = 43.8; POUR0, POUR1 = 43.85, 45.4
CUT_PILE = 45.6; T_POPUP = 45.85; T_CLIMB0, T_CLIMB1 = 46.4, 47.0; T_BOING = 47.1; T_LOOKUS2 = 47.6
CUT_TOP = 48.4
T_ASK = 48.6; ASK_HOLD = 5.6
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    if t < CUT_DRIFT - FR: return "tip"
    if t < CUT_CRASH - FR: return "drift"
    if t < T_STANDC - FR: return "crash"
    if t < CUT_DATE - FR: return "moon"
    if t < CUT_GIANT - FR: return "date"
    if t < CUT_POUR - FR: return "giant"
    if t < CUT_PILE - FR: return "pour"
    if t < CUT_TOP - FR: return "pile"
    return "top"

# ================================================================ small things
GREEN = (0.58, 0.84, 0.44)
GREEN_D = (0.40, 0.66, 0.30)
PINK = (0.98, 0.50, 0.70)
GLOW = (0.70, 1.0, 0.55)

def antenna_tips(x, yf, s, lean=0.0):
    hx, hy = x, yf - 345 * s
    out = []
    for d in (-1, 1):
        px, py = hx + d * 62 * s, hy - 150 * s
        if lean:
            dx, dy = px - x, py - yf; c, sn = math.cos(lean), math.sin(lean)
            px, py = x + dx * c - dy * sn, yf + dx * sn + dy * c
        out.append((px, py))
    return out

def alien(cr, x, yf, s=1.0, look=(0.0, 0.0), reach=None, larm=None, blink=0.0, sid=48000, glow=0.0, droop=0.0, twist=0.0,
          lean=0.0, smile=0.0, bow=True, mouth_open=0.0):
    """HER: a little green alien with a pink bow on her left antenna; feet at (x, yf). reach: right hand world target
    (stretchy arm); larm: left hand world target. glow: antenna tips glow. droop: antennae sag (sad). twist: antennae curl together."""
    cr.save()
    if lean:
        cr.translate(x, yf); cr.rotate(lean); cr.translate(-x, -yf)
        # targets are world-space; un-rotate them into the leaned frame
        def unrot(pt):
            if pt is None: return None
            dx, dy = pt[0] - x, pt[1] - yf; c, sn = math.cos(-lean), math.sin(-lean)
            return (x + dx * c - dy * sn, yf + dx * sn + dy * c)
        reach, larm = unrot(reach), unrot(larm)
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 24 * s, yf - 100 * s), (x + d * 30 * s, yf - 14 * s)], 9 * s, sid=sid + (d > 0), amp=0.2)
        sk_ell(cr, x + d * 40 * s, yf - 10 * s, 28 * s, 13 * s, 4 * s, sid=sid + 2 + (d > 0), fill=GREEN)
    sh_l, sh_r = (x - 46 * s, yf - 215 * s), (x + 46 * s, yf - 215 * s)
    hl = larm if larm is not None else (x - 80 * s, yf - 110 * s)
    hr = reach if reach is not None else (x + 80 * s, yf - 110 * s)
    for k, (a, b) in enumerate(((sh_l, hl), (sh_r, hr))):
        m = ((a[0] + b[0]) / 2 + (-1 if k == 0 else 1) * 18 * s, (a[1] + b[1]) / 2 + 10 * s)
        sketch_line(cr, [a, m, b], 8 * s, sid=sid + 4 + k, amp=0.2)
        sk_circ(cr, b[0], b[1], 15 * s, 3 * s, sid=sid + 6 + k, fill=GREEN)
    sk_ell(cr, x, yf - 165 * s, 58 * s, 80 * s, 5 * s, sid=sid + 8, fill=GREEN)
    sketch_line(cr, [(x, yf - 240 * s), (x, yf - 262 * s)], 10 * s, sid=sid + 9, amp=0.1)
    hx, hy = x, yf - 345 * s
    for d in (-1, 1):
        base = (hx + d * 28 * s, hy - 82 * s)
        tip = (hx + d * 62 * s, hy - 150 * s)
        if droop > 0: tip = (lerp(tip[0], hx + d * 120 * s, droop), lerp(tip[1], hy - 70 * s, droop))
        if twist > 0: tip = (lerp(tip[0], hx + d * 8 * s, twist), lerp(tip[1], hy - 190 * s, twist))
        mid = ((base[0] + tip[0]) / 2 + d * 12 * s, (base[1] + tip[1]) / 2 - 6 * s)
        sketch_line(cr, [base, mid, tip], 5 * s, sid=sid + 10 + (d > 0), amp=0.2)
        if glow > 0.01:
            cr.arc(tip[0], tip[1], 46 * s * glow, 0, 2 * math.pi); cr.set_source_rgba(GLOW[0], GLOW[1], GLOW[2], 0.45 * glow); cr.fill()
        sk_circ(cr, tip[0], tip[1], 14 * s, 3 * s, sid=sid + 12 + (d > 0), fill=lerp_c(GREEN, GLOW, glow))
        if bow and d < 0:   # the pink bow
            bx, by = mid
            sk_poly(cr, [(bx, by), (bx - 34 * s, by - 20 * s), (bx - 34 * s, by + 20 * s)], 3 * s, sid=sid + 20, fill=PINK)
            sk_poly(cr, [(bx, by), (bx + 34 * s, by - 20 * s), (bx + 34 * s, by + 20 * s)], 3 * s, sid=sid + 21, fill=PINK)
            sk_circ(cr, bx, by, 9 * s, 3 * s, sid=sid + 22, fill=PINK)
    pts = []
    for i in range(37):
        a = 2 * math.pi * i / 36
        rx = 95 * s * (1.0 if math.sin(a) < 0 else 1.0 - 0.38 * math.sin(a))
        pts.append((hx + rx * math.cos(a), hy + (98 if math.sin(a) > 0 else 92) * s * math.sin(a)))
    sk_poly(cr, pts, 5 * s, sid=sid + 14, fill=GREEN)
    for d in (-1, 1):
        ex, ey = hx + d * 42 * s + look[0] * 6 * s, hy - 4 * s + look[1] * 5 * s
        ry = 22 * s * max(0.06, 1 - blink)
        cr.save(); cr.translate(ex, ey); cr.rotate(d * 0.5); cr.scale(36 * s, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.04, 0.05, 0.06); cr.fill()
        if blink < 0.5:
            cr.arc(ex - 10 * s + look[0] * 6 * s, ey - 7 * s, 7 * s, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
    if mouth_open > 0.05:
        sk_ell(cr, hx, hy + 56 * s, 14 * s, 10 * s * mouth_open, 3 * s, sid=sid + 16, fill=(0.2, 0.1, 0.1))
    elif smile > 0.05:
        cr.save(); cr.translate(hx, hy + 50 * s); cr.scale(1, 0.6)
        cr.arc(0, 0, 16 * s, 0.25 * math.pi, 0.75 * math.pi); cr.restore()
        cr.set_line_width(3.5 * s); cr.set_source_rgb(*INKC); cr.stroke()
    else:
        sketch_line(cr, [(hx - 12 * s, hy + 56 * s), (hx + 12 * s, hy + 56 * s)], 3 * s, sid=sid + 16, amp=0.1)
    cr.restore()

def lerp_c(a, b, u): return tuple(lerp(a[i], b[i], max(0.0, min(1.0, u))) for i in range(3))

def baby(cr, x, y, s=1.0, look=(0.0, 0.0), blink=0.0, ang=0.0, sid=48100, bundle=False, curl_k=0.0):
    """a baby alien with HIS curl: centre of the head at (x, y). bundle: wrapped in a white blanket (body hidden)."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    if bundle:
        sk_ell(cr, 0, 70, 70, 60, 4, sid=sid, fill=(1, 1, 1))
        sketch_line(cr, [(-50, 60), (40, 100)], 3, sid=sid + 1, amp=0.2, alpha=0.5)
    else:
        sk_ell(cr, 0, 70, 34, 40, 4, sid=sid, fill=GREEN)
        for d in (-1, 1):
            sketch_line(cr, [(d * 28, 60), (d * 50, 85)], 5, sid=sid + 2 + (d > 0), amp=0.2)
    for d in (-1, 1):   # tiny antennae
        sketch_line(cr, [(d * 18, -36), (d * 30, -66)], 4, sid=sid + 4 + (d > 0), amp=0.2)
        sk_circ(cr, d * 30, -68, 8, 2.5, sid=sid + 6 + (d > 0), fill=GREEN)
    sk_ell(cr, 0, 0, 54, 46, 4, sid=sid + 8, fill=GREEN)
    for d in (-1, 1):
        ex, ey = d * 22 + look[0] * 4, 2 + look[1] * 3
        ry = 13 * max(0.06, 1 - blink)
        cr.save(); cr.translate(ex, ey); cr.rotate(d * 0.45); cr.scale(19, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.04, 0.05, 0.06); cr.fill()
        if blink < 0.5:
            cr.arc(ex - 5, ey - 4, 4, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
    # HIS curl
    c = curl_k
    sketch_line(cr, [(0, -44), (6, -74 - 10 * c), (26, -82 - 8 * c), (30, -64)], 5, sid=sid + 10, amp=0.15)
    cr.restore()

def extinguisher(cr, x, y, s=1.0, ang=0.0, sid=48200):
    """a red fire extinguisher, handle/grip at (x, y); body below; nozzle hose to the left."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -45, 30, 45, 290, 5, sid=sid, fill=(0.85, 0.15, 0.15))
    sk_ell(cr, 0, 30, 45, 18, 4, sid=sid + 1, fill=(0.85, 0.15, 0.15))
    sk_rect(cr, -20, -10, 20, 25, 4, sid=sid + 2, fill=(0.2, 0.2, 0.22))
    sketch_line(cr, [(-15, -5), (-70, -30)], 6, sid=sid + 3, amp=0.1)
    sketch_line(cr, [(10, 5), (-60, 60), (-110, 40)], 8, sid=sid + 4, amp=0.2)
    sk_rect(cr, -25, 120, 25, 190, 3, sid=sid + 5, fill=(1, 1, 1))
    cr.restore()

def nozzle_pt(x, y, s=1.0, ang=0.0):
    c, sn = math.cos(ang), math.sin(ang)
    return (x + s * (-110 * c - 40 * sn), y + s * (-110 * sn + 40 * c))

def spray(cr, x, y, t, k=1.0):
    """white extinguisher jet from (x, y) off to the left, tapering, continuous."""
    if k <= 0.01: return
    for i in range(14):
        q = ((t * 3.2 + i / 14) % 1.0)
        cx = x - 2200 * q; cy = y + 260 * q + 40 * math.sin(i * 2.1 + t * 9)
        r = 30 + 220 * q
        O.draw_smoke_puff(cr, cx, cy, r, alpha=0.85 * k * (1 - 0.55 * q), dark=-0.4)

def frosted_rose(cr, x, y, s, t, p, frost=0.0):
    O.draw_rose(cr, x, y - 20, s=s, ang=0.15)
    if frost > 0.01:
        cr.save(); cr.translate(x, y - 20); cr.rotate(0.15); cr.scale(s, s)
        cr.arc(-2, -185, 50, 0, 2 * math.pi); cr.set_source_rgba(0.85, 0.95, 1.0, 0.7 * frost); cr.fill()
        cr.move_to(4, 110); cr.line_to(-2, -150); cr.set_line_width(9); cr.set_source_rgba(0.85, 0.95, 1.0, 0.6 * frost); cr.stroke()
        for j in range(5):
            a = j * 1.25
            sketch_line(cr, [(-2 + 30 * math.cos(a), -185 + 30 * math.sin(a)), (-2 + 58 * math.cos(a), -185 + 58 * math.sin(a))],
                        4, sid=48300 + j, amp=0.1, color=(1, 1, 1), alpha=frost)
        cr.restore()

def knife(cr, x, y, s=1.0, ang=0.0, sid=48400):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -16, -10, 16, 110, 4, sid=sid, fill=(0.45, 0.28, 0.15))
    sk_poly(cr, [(-22, -10), (22, -10), (30, -260), (0, -300), (-22, -240)], 4, sid=sid + 1, fill=(0.85, 0.86, 0.9))
    for j in range(3):
        cr.arc(5, -60 - 60 * j, 8, 0, 2 * math.pi)
    cr.set_source_rgb(0.4, 0.4, 0.45); cr.fill()
    cr.restore()

def wedge(cr, x, y, s=1.0, sid=48500):
    """a wedge of moon cheese, bottom-centre (x, y): grey dusty top, yellow inside with holes."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    sk_poly(cr, [(-110, 0), (110, 0), (110, -120), (-110, -40)], 5, sid=sid, fill=(1.0, 0.84, 0.30))
    sk_poly(cr, [(-110, -40), (110, -120), (110, -140), (-110, -56)], 4, sid=sid + 1, fill=(0.70, 0.70, 0.72))
    for hx, hy, r in ((-50, -22, 16), (30, -40, 22), (75, -80, 12), (-5, -12, 9)):
        sk_circ(cr, hx, hy, r, 3, sid=sid + 2 + int(hx) % 7, fill=(0.88, 0.68, 0.18))
    cr.restore()

def match_stick(cr, x, y, t, k_spark=0.0, sid=48600):
    sketch_line(cr, [(x, y), (x + 20, y - 120)], 6, sid=sid, amp=0.1, color=(0.85, 0.72, 0.45))
    sk_circ(cr, x + 22, y - 128, 12, 3, sid=sid + 1, fill=(0.75, 0.15, 0.12) if k_spark < 0.5 else (0.25, 0.22, 0.2))
    if k_spark > 0.01:
        for j in range(6):
            a = j * 1.05 + t * 6
            r = 20 + 50 * k_spark
            sketch_line(cr, [(x + 22, y - 128), (x + 22 + r * math.cos(a), y - 128 + r * math.sin(a))], 3, sid=sid + 2 + j,
                        amp=0.1, color=(1.0, 0.8, 0.3), alpha=1 - k_spark)

def green_flame(cr, x, y, t, k=1.0):
    if k <= 0.01: return
    f = 1 + 0.12 * math.sin(t * 19) + 0.08 * math.sin(t * 31)
    cr.arc(x, y - 40, 70 * k, 0, 2 * math.pi); cr.set_source_rgba(0.6, 1.0, 0.5, 0.25 * k); cr.fill()
    sk_poly(cr, [(x - 16 * k, y), (x, y - 70 * k * f), (x + 16 * k, y)], 3, sid=48650, fill=(0.55, 0.95, 0.45))

def cow(cr, x, y, s=1.0, ang=0.0, sid=48700):
    """a black and white cow mid-leap (legs tucked), facing right."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    for lx in (-90, -50, 60, 100):
        sketch_line(cr, [(lx, 40), (lx + (30 if lx > 0 else -30), 110)], 12, sid=sid + lx % 11, amp=0.2)
    sk_ell(cr, 0, 0, 160, 80, 6, sid=sid + 20, fill=(1, 1, 1))
    for bx, by, r in ((-60, -20, 30), (40, 20, 26), (90, -30, 18)):
        sk_ell(cr, bx, by, r * 1.3, r, 3, sid=sid + 21 + bx % 5, fill=(0.1, 0.1, 0.12))
    sk_ell(cr, 185, -55, 60, 45, 5, sid=sid + 30, fill=(1, 1, 1))
    sk_ell(cr, 225, -40, 30, 24, 4, sid=sid + 31, fill=(0.98, 0.72, 0.75))
    cr.arc(180, -70, 7, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    sk_poly(cr, [(155, -95), (140, -130), (170, -100)], 3, sid=sid + 32, fill=(0.95, 0.9, 0.8))
    sketch_line(cr, [(-160, -10), (-215, -50), (-225, -30)], 5, sid=sid + 33, amp=0.2)
    sk_circ(cr, 0, 75, 20, 3, sid=sid + 34, fill=(0.98, 0.72, 0.75))
    cr.restore()

def fishbowl(cr, x, y, r, sid=48800):
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(0.8, 0.92, 1.0, 0.25); cr.fill()
    sk_circ(cr, x, y, r, 4, sid=sid, color=(0.75, 0.85, 0.95))
    sketch_line(cr, [(x - r * 0.5, y - r * 0.6), (x - r * 0.2, y - r * 0.8)], 6, sid=sid + 1, amp=0.1, color=(1, 1, 1), alpha=0.8)

def space_stork(cr, x, y, s, t, facing=1, bundle=True, clip=0.0, sid=48900):
    O.draw_stork(cr, x, y, s=s, t=t, flap=math.sin(t * 9), facing=facing, mode="fly", bundle=False, sid=sid)
    hx, hy = x + facing * (150 * s), y - 250 * s
    fishbowl(cr, hx, hy, 110 * s, sid=sid + 50)
    bx, by = O.stork_bundle_pt(x, y, s, facing)
    if bundle:
        kx, ky = bx, by - 165 * s
        sketch_line(cr, [(kx, ky), (bx - 60 * s, by - 60 * s)], 5, sid=sid + 60, amp=0.2)
        sketch_line(cr, [(kx, ky), (bx + 60 * s, by - 60 * s)], 5, sid=sid + 61, amp=0.2)
        sk_ell(cr, bx, by, 95 * s, 75 * s, 5, sid=sid + 62, fill=(1, 1, 1))
    if clip > 0.01:
        cx, cy = x + facing * 120 * s, y + 40 * s + 50
        sk_rect(cr, cx - 100, cy - 130, cx + 100, cy + 130, 5, sid=sid + 70, fill=(0.75, 0.55, 0.32))
        sk_rect(cr, cx - 80, cy - 100, cx + 80, cy + 115, 3, sid=sid + 71, fill=(1, 1, 1))
        draw_text(cr, "SIGN", cx, cy - 40, 44, color=(30, 30, 30))
        draw_text(cr, "HERE", cx, cy + 10, 44, color=(30, 30, 30))
        sketch_line(cr, [(cx - 60, cy + 70), (cx + 60, cy + 70)], 3, sid=sid + 72, amp=0.1)
        if clip > 1.01:
            k = min(1.0, clip - 1.0)
            pts = [(cx - 55 + 110 * j / 10, cy + 60 - 18 * math.sin(j * 1.9)) for j in range(int(11 * k) + 1)]
            if len(pts) > 1: sketch_line(cr, pts, 4, sid=sid + 73, amp=0.2, color=(0.1, 0.1, 0.5))

# ================================================================ the antenna (opening) - day 46's tip + the moon
def tip_scene(cr, t):
    E46.tip_world(cr, TF46)
    # the moon, up on the right (it was always there, behind the card's corner)
    mx, my = MOON_A
    cr.arc(mx, my, 200, 0, 2 * math.pi); cr.set_source_rgba(0.9, 0.9, 0.85, 0.12); cr.fill()
    sk_circ(cr, mx, my, 110, 5, sid=49000, fill=(0.88, 0.88, 0.84), color=(0.5, 0.5, 0.48))
    for dx, dy, r in ((-30, -20, 22), (40, 30, 16), (-5, 45, 11)):
        cr.arc(mx + dx, my + dy, r, 0, 2 * math.pi)
    cr.set_source_rgba(0.6, 0.6, 0.58, 0.7); cr.fill()
    E46.draw_flag(cr, E46.FLAG_X, FLOOR_Y - 5, 1.0, t, None, planted=True)
    if T_JUMP <= t < T_JUMP + 0.9:   # the cap boings
        k = 1 - ramp(t, T_JUMP, T_JUMP + 0.9)
        L.burst_lines(cr, TIPX, FLOOR_Y + 10, ramp(t, T_JUMP, T_JUMP + 0.35), r0=160, r1=260, n=7, sid=49010)
        for j in (-1, 1):
            sketch_line(cr, [(TIPX + j * 240, FLOOR_Y + 30), (TIPX + j * 300, FLOOR_Y + 30 + 30 * math.sin(t * 40) * k)], 6,
                        sid=49020 + j, amp=0.2, color=(1, 1, 1), alpha=k)

def jump_off(t):
    """his offset after the jump (up and to the right, out of frame)."""
    if t < T_JUMP: return 0.0, 0.0, 0.0
    u = ramp(t, T_JUMP, T_GONE, "linear")
    return 1500 * u, -2300 * u + 400 * u * u, 1.4 * u

# ================================================================ the drift
def drift_moon(t):
    """(x, y, R) of the moon in the drift shot."""
    if t < OFF0:
        u = ramp(t, CUT_DRIFT, OFF0)
        return DX + 600 - 60 * u, -160 + 40 * u, 130 + 60 * u
    if t < T_SPRAY:
        u = smooth(ramp(t, OFF0, OFF1))
        return lerp(DX + 540, DX - 1500, u), lerp(-120, 960, u), 190
    u = ramp(t, T_SPRAY, RUSH1, "inn")
    R = 190 * (4200 / 190) ** u
    x = lerp(DX - 1500, DX + 60, smooth(min(1.0, u * 1.6)))
    return x, lerp(960, 1260, u) + R, R

def scr2w(cr, sx, sy):
    ix = cairo.Matrix(*cr.get_matrix()); ix.invert()
    return ix.transform_point(sx, sy)

def moon_disc(cr, x, y, R, sid=49100):
    cr.arc(x, y, R * 1.25, 0, 2 * math.pi); cr.set_source_rgba(0.9, 0.9, 0.85, 0.10); cr.fill()
    cr.arc(x, y, R, 0, 2 * math.pi); cr.set_source_rgb(0.86, 0.86, 0.83); cr.fill()
    rr = random.Random(5)
    for k in range(14):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0.1, 0.85) * R
        cr.new_sub_path(); cr.arc(x + d * math.cos(a), y + d * math.sin(a), rr.uniform(0.04, 0.13) * R, 0, 2 * math.pi)
    cr.set_source_rgba(0.62, 0.62, 0.60, 0.8); cr.fill()
    cr.arc(x, y, R, 0, 2 * math.pi); cr.set_line_width(max(_lw(cr, 5), R * 0.01)); cr.set_source_rgb(*INKC); cr.stroke()

def drift_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 200, vy0 - 200, vx1 - vx0 + 400, vy1 - vy0 + 400); cr.set_source_rgb(0.01, 0.01, 0.05); cr.fill()
    sp = 380 if t < T_SPRAY else 380 + 3200 * ramp(t, T_SPRAY, T_SPRAY + 0.5)
    off = (t - CUT_DRIFT) * 380 + max(0.0, t - T_SPRAY) * 2400
    W_ = vx1 - vx0 + 400
    for layer, (n, seed, k, sz) in enumerate(((140, 91, 1.0, 3.5), (80, 92, 0.5, 2.5))):
        rr = random.Random(seed)
        for i in range(n):
            x = vx0 - 200 + ((rr.uniform(0, W_) - off * k) % W_); y = rr.uniform(vy0, vy1)
            cr.rectangle(x, y, _lw(cr, sz), _lw(cr, sz))
        cr.set_source_rgba(1, 1, 0.92, 0.9 if layer == 0 else 0.6); cr.fill()
    # the Earth fills the lower frame behind him and slowly falls away
    u = ramp(t, CUT_DRIFT, T_SPRAY)
    ex_, ey_ = scr2w(cr, 540, lerp(400, 560, u))
    E46.earth(cr, t, ex_ - 600, ey_, 9000.0, 1.0, 60)
    mx, my, R = drift_moon(t)
    moon_disc(cr, mx, my, R)
    if t >= T_SPRAY:   # speed lines
        k = ramp(t, T_SPRAY, T_SPRAY + 0.3)
        for i in range(10):
            y = vy0 + (i + 0.5) * (vy1 - vy0) / 10
            x = vx1 - ((t * 4200 + i * 977) % (vx1 - vx0 + 1200))
            sketch_line(cr, [(x, y), (x + 500, y)], 6, sid=49200 + i, amp=0.2, color=(1, 1, 1), alpha=0.5 * k)

def pulse_win(t, a, b):
    return smooth(ramp(t, a - 0.3, a)) * (1 - smooth(ramp(t, b, b + 0.3)))

def spin_ang(t):
    if t < SPIN0: return 0.0
    if t < SPIN1: return 2 * math.pi * smooth(ramp(t, SPIN0, SPIN1))
    return 0.0

# ================================================================ the moon
HORIZON = FLOOR_Y - 1700.0
def far_wall(cr, x0, x1, yb, hy, sid=49350):
    """the far crater wall: a grey plain/ridge from the horizon hy down to yb, so he always reads against grey."""
    pts = [(x0, yb)]
    k0 = int(math.floor(x0 / 500.0)) - 1; k1 = int(math.ceil(x1 / 500.0)) + 1
    for k in range(k0, k1 + 1):
        pts.append((k * 500.0, hy - 160 * hsh(k, 31) + 60 * hsh(k, 32)))
    pts.append((x1, yb))
    sk_poly(cr, pts, 5, sid=sid, fill=(0.60, 0.60, 0.63), amp=0.3)
    for k in range(k0, k1 + 1):   # a few far craters on the wall
        if hsh(k, 33) < 0.5: continue
        cx = k * 500.0 + 250 * hsh(k, 34); cy = lerp(hy + 150, yb - 120, hsh(k, 35)); rx = 90 + 120 * hsh(k, 36)
        sk_ell(cr, cx, cy, rx, rx * 0.25, 3, sid=sid + 1 + k % 7, fill=(0.54, 0.54, 0.57))

def moon_ground(cr, t, x0, x1, vy1, yb=FLOOR_Y, sid=49300, hy=None):
    far_wall(cr, x0, x1, yb, HORIZON if hy is None else hy)
    cr.rectangle(x0, yb, x1 - x0, vy1 - yb + 400); cr.set_source_rgb(0.74, 0.74, 0.76); cr.fill()
    # far rim bands
    cr.rectangle(x0, yb - 30, x1 - x0, 30); cr.set_source_rgb(0.64, 0.64, 0.66); cr.fill()
    sketch_line(cr, [(x0, yb - 30), (x1, yb - 30)], 4, sid=sid, amp=0.3, alpha=0.6)
    sketch_line(cr, [(x0, yb), (x1, yb)], 7, sid=sid + 1, amp=0.3)
    # craters: flat ellipses on the ground, a few on the far rim
    k0 = int(math.floor(x0 / 700.0)) - 1
    for k in range(k0, k0 + int((x1 - x0) / 700) + 3):
        if hsh(k, 7) < 0.45: continue
        cx = k * 700 + 300 * hsh(k, 8); cy = yb + 120 + 330 * hsh(k, 9); rx = 120 + 160 * hsh(k, 10)
        sk_ell(cr, cx, cy, rx, rx * 0.22, 4, sid=sid + 10 + k % 9, fill=(0.62, 0.62, 0.64))
        sketch_line(cr, [(cx - rx * 0.9, cy - rx * 0.12), (cx + rx * 0.9, cy - rx * 0.12)], 3, sid=sid + 20 + k % 9, amp=0.3,
                    color=(0.92, 0.92, 0.94), alpha=0.8)
    for k in range(k0, k0 + int((x1 - x0) / 700) + 3):   # far bumps on the horizon
        if hsh(k, 17) < 0.6: continue
        cx = k * 700 + 200 * hsh(k, 18); h = 40 + 70 * hsh(k, 19)
        sk_poly(cr, [(cx - 260, yb - 30), (cx - 80, yb - 30 - h), (cx + 90, yb - 30 - h * 0.8), (cx + 280, yb - 30)], 3,
                sid=sid + 40 + k % 9, fill=(0.64, 0.64, 0.66), amp=0.3)

def moon_sky(cr, t, vx0, vy0, vx1, vy1, ex, ey, eR):
    cr.rectangle(vx0 - 200, vy0 - 200, vx1 - vx0 + 400, vy1 - vy0 + 400); cr.set_source_rgb(0.01, 0.01, 0.05); cr.fill()
    rr = random.Random(77)
    for i in range(160):
        cr.rectangle(rr.uniform(vx0, vx1), rr.uniform(vy0, HORIZON), _lw(cr, 3.5), _lw(cr, 3.5))
    cr.set_source_rgba(1, 1, 0.92, 0.9); cr.fill()
    # the Earth (whole disc, half lit)
    cr.arc(ex, ey, eR * 1.12, 0, 2 * math.pi); cr.set_source_rgba(0.45, 0.70, 1.0, 0.25); cr.fill()
    cr.arc(ex, ey, eR, 0, 2 * math.pi); cr.set_source_rgb(0.30, 0.55, 0.88); cr.fill()
    rr = random.Random(3)
    for k in range(7):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0.1, 0.7) * eR
        cr.new_sub_path(); cr.save(); cr.translate(ex + d * math.cos(a), ey + d * math.sin(a)); cr.scale(1.6, 0.8)
        cr.arc(0, 0, rr.uniform(0.10, 0.2) * eR, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.35, 0.68, 0.35, 0.85); cr.fill()
    cr.save(); cr.arc(ex, ey, eR, 0, 2 * math.pi); cr.clip()
    cr.arc(ex - eR * 0.55, ey, eR * 1.05, 0, 2 * math.pi); cr.set_source_rgba(0.0, 0.02, 0.08, 0.55); cr.fill(); cr.restore()
    cr.arc(ex, ey, eR, 0, 2 * math.pi); cr.set_line_width(_lw(cr, 3)); cr.set_source_rgb(*INKC); cr.stroke()

def view_earth(cr):
    """the Earth always sits at the same place in the frame (it's very far away): screen (300, 520), r 150 px."""
    m = cr.get_matrix(); z = math.hypot(m.xx, m.yx)
    ix = cairo.Matrix(*m); ix.invert()
    x, y = ix.transform_point(300, 520)
    return x, y, 150 / z

def golf(cr, t):
    x = GOLF_X
    sk_circ(cr, x - 60, FLOOR_Y + 30, 16, 3, sid=49400, fill=(1, 1, 1))
    sketch_line(cr, [(x + 60, FLOOR_Y + 40), (x + 60, FLOOR_Y - 360)], 6, sid=49401, amp=0.1, color=(0.85, 0.85, 0.85))
    sk_poly(cr, [(x + 60, FLOOR_Y - 360), (x + 220, FLOOR_Y - 315), (x + 60, FLOOR_Y - 270)], 4, sid=49402, fill=(0.85, 0.15, 0.15))
    draw_text(cr, "18", x + 120, FLOOR_Y - 300, 46, color=(255, 255, 255))

def rock(cr, x, sid=49450):
    sk_poly(cr, [(x - 190, FLOOR_Y + 20), (x - 160, FLOOR_Y - 100), (x - 40, FLOOR_Y - 150), (x + 120, FLOOR_Y - 130),
                 (x + 200, FLOOR_Y - 40), (x + 190, FLOOR_Y + 20)], 5, sid=sid, fill=(0.58, 0.58, 0.60), amp=0.3)

def table(cr, t, part="all"):
    O.draw_table(cr, TBX, FLOOR_Y, t, part=part, candle=0.0)
    top = FLOOR_Y - 360
    sk_rect(cr, TBX - 40, top - 16, TBX + 40, top, 4, sid=49520, fill=(0.80, 0.82, 0.86))
    sk_rect(cr, TBX - 12, top - 120, TBX + 12, top - 16, 4, sid=49521, fill=(0.80, 0.82, 0.86))
    sk_rect(cr, TBX - 14, top - 240, TBX + 14, top - 120, 4, sid=49522, fill=(1, 1, 0.94))
    sketch_line(cr, [(TBX, top - 240), (TBX + 3, top - 262)], 4, sid=49523, amp=0.1)

def table_top(cr, t):
    top = FLOOR_Y - 360
    for d in (-1, 1):   # plates
        sk_ell(cr, TBX + d * 190, top - 4, 80, 16, 4, sid=49500 + (d > 0), fill=(1, 1, 1))
    if t >= T_PLATE: wedge(cr, TBX + 190, top - 8, 0.5)
    if T_PLATE <= t and t >= T_NIBBLE:   # a bite out of it
        cr.arc(TBX + 245, top - 60, 26, 0, 2 * math.pi); cr.set_source_rgb(0.74, 0.74, 0.76); cr.fill()
    if t >= T_PLATE: knife(cr, TBX - 220, top - 10, 0.45, ang=1.45)
    if t >= T_LIT: green_flame(cr, CANDLE[0], CANDLE[1], t, smooth(ramp(t, T_LIT, T_LIT + 0.25)))

CUT_X = HXD + 180.0

def moon_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    ex, ey, eR = view_earth(cr)
    if mode(t) == "giant":
        ex, ey, eR = TBX - 200, FLOOR_Y - 2600, 600
    moon_sky(cr, t, vx0, vy0, vx1, vy1, ex, ey, eR)
    if COW0 <= t < COW1 and mode(t) == "date":
        u = ramp(t, COW0, COW1, "linear")
        cxx, cyy = scr2w(cr, lerp(-260, 1340, u), 720 - 290 * math.sin(math.pi * u))
        cow(cr, cxx, cyy, s=1.0, ang=lerp(-0.3, 0.3, u))
    moon_ground(cr, t, vx0 - 400, vx1 + 400, vy1)
    # crash site: dent + the empty extinguisher
    sk_ell(cr, CRASH_X, FLOOR_Y + 20, 230, 40, 4, sid=49600, fill=(0.62, 0.62, 0.64))
    if t >= CUT_CRASH:
        extinguisher(cr, EXT_REST[0], EXT_REST[1] - 50, 0.8, ang=-1.45)
    golf(cr, t)
    rock(cr, ROCK_X)
    if t >= T_LIFT and mode(t) not in ("crash", "moon"):   # the hole where the wedge came out of the ground
        sk_poly(cr, [(CUT_X - 120, FLOOR_Y + 15), (CUT_X + 120, FLOOR_Y + 5), (CUT_X + 100, FLOOR_Y + 110), (CUT_X - 100, FLOOR_Y + 80)],
                4, sid=49510, fill=(1.0, 0.84, 0.30))
        for hx_, hy_, r_ in ((-50, 45, 14), (30, 60, 18), (70, 30, 9)):
            sk_circ(cr, CUT_X + hx_, FLOOR_Y + hy_, r_, 3, sid=49511 + r_ % 5, fill=(0.88, 0.68, 0.18))
    table(cr, t)
    table_top(cr, t)

# ---------------------------------------------------------------- HER over time
def her_state(t):
    """dict for alien(): x, yf, s, look, reach, larm, glow, droop, twist, lean, blink, smile, mouth_open."""
    st = dict(x=ROCK_X, yf=FLOOR_Y - 140, s=1.35, look=(-0.8, -0.8), reach=None, larm=None, glow=0.0, droop=0.9, twist=0.0,
              lean=0.0, blink=0.0, smile=0.0, mouth_open=0.0)
    m = mode(t)
    if m in ("crash", "moon"):
        sigh = 0.08 * math.sin(t * 1.3)
        st["yf"] -= 10 * sigh
        if t >= T_HTURN:
            st["look"] = (-1.0, -0.2); st["droop"] = lerp(0.9, 0.0, smooth(ramp(t, T_GLOW, T_GLOW + 0.4)))
        if T_HTURN + 0.2 <= t < T_HTURN + 0.35: st["blink"] = 1.0
        if t >= T_TAKE:
            hx, hy = st["x"], st["yf"] - 345 * st["s"]
            u = smooth(ramp(t, T_TAKE, T_TAKE + 0.25))
            mouth = (hx - 20, hy + 70)
            if t < T_BITE - 0.15:
                st["larm"] = (lerp(hx - 110, hx - 230, u), lerp(hy + 230, hy + 90, u))
            else:
                v = smooth(ramp(t, T_BITE - 0.15, T_BITE))
                st["larm"] = (lerp(hx - 230, mouth[0] - 40, v), lerp(hy + 90, mouth[1] + 80, v))
            if T_BITE <= t < T_CHEW1:
                st["mouth_open"] = 0.5 + 0.5 * math.sin((t - T_BITE) * 24)
        if t >= T_GLOW:
            st["glow"] = smooth(ramp(t, T_GLOW, T_GLOW + 0.3)) * (0.85 + 0.15 * math.sin(t * 5)); st["smile"] = 1.0
            st["larm"] = None if t > T_CHEW1 + 0.2 else st["larm"]
        return st
    if m in ("date", "giant", "pour"):
        st.update(x=GXD, yf=FLOOR_Y, s=1.45, look=(-1.0, -0.4), droop=0.0, glow=0.85 + 0.15 * math.sin(t * 5), smile=1.0)
        # lights the candle: leans in so the left antenna tip meets the wick
        k = smooth(ramp(t, T_LEAN0, T_LEAN1)) * (1 - smooth(ramp(t, T_UNLEAN, T_UNLEAN + 0.35)))
        st["lean"] = -LEAN_A * k
        if T_STRIKE1 - 0.1 <= t < T_LEAN0: st["look"] = (-1.0, 0.3)
        if T_NIBBLE - 0.3 <= t:
            hx, hy = st["x"], st["yf"] - 345 * st["s"]
            if t < T_NIBBLE + 0.5:
                st["larm"] = (lerp(hx - 110, TBX + 230, smooth(ramp(t, T_NIBBLE - 0.3, T_NIBBLE))), FLOOR_Y - 420)
                if T_NIBBLE <= t < T_NIBBLE + 0.4: st["mouth_open"] = 0.6
        if t >= T_TWIST: st["twist"] = smooth(ramp(t, T_TWIST, T_TWIST + 0.4)) * (1 - smooth(ramp(t, MW0, MW0 + 0.3)))
        if COW0 + 0.2 <= t < COW1 + 0.2:
            u = ramp(t, COW0, COW1); st["look"] = (lerp(-1, 1, u), -1.0)
        if MW0 <= t < T_GRAB - 0.3:
            st["look"] = (-1.0, -0.6 if t > FLOAT0 else 0.0); st["mouth_open"] = 0.0
        if T_GRAB - 0.3 <= t < T_REEL1 + 0.05:
            hand = HAND[0] or his_hand_world(t)
            st["reach"] = hand; st["look"] = (-1.0, -1.0)
        if t >= HOP0:
            KX, KY = HXD + 185, FLOOR_Y - 360
            if t < HOP_K:
                u = ramp(t, HOP0, HOP_K)
                st["x"] = lerp(GXD, KX, smooth(u)); st["yf"] = lerp(FLOOR_Y, KY, u) - 520 * math.sin(math.pi * u)
            elif t < HOP_K + 0.2:
                st["x"], st["yf"] = KX, KY
            else:
                u = ramp(t, HOP_K + 0.2, HOP1, "inn")
                st["x"] = lerp(KX, HXD + 300, u); st["yf"] = lerp(KY, FLOOR_Y, u)
            if HOP_K - 0.15 <= t < HOP_K + 0.3: st["look"] = (-1.0, 0.0); st["blink"] = 1.0 if t >= HOP_K - 0.02 else 0.0
        if t >= ST1_0:
            st["look"] = (-0.6 if t < T_OPEN1 else -0.9, -0.9 if t < T_DROP1 else 0.4)
        if t >= T_SHADOW + 0.3: st["look"] = (0.0, -1.0)
        return st
    if m == "pile":
        _u = (900 - 60) / 1400.0
        st.update(x=HXD + 900, yf=FLOOR_Y + 40 - PILE_H * (1 - _u * _u) ** 0.7 + 30, s=1.45, look=(-1.0, -1.0), droop=0.0, glow=0.9 + 0.1 * math.sin(t * 5), smile=1.0)
        return st
    if m == "top":
        st.update(x=HXA + 380, yf=FLOOR_Y + 10, s=1.3, look=(-0.6, 0.0), droop=0.0, glow=0.9 + 0.1 * math.sin(t * 5), smile=1.0)
        if t >= T_ASK + 6.9: st["look"] = (-0.2, 0.0)
        return st
    return None

def _lean_for_wick():
    """find the lean angle that puts her left antenna tip on the wick."""
    best = (1e9, 0.0)
    for i in range(400):
        a = i * 0.004
        tip = antenna_tips(GXD, FLOOR_Y, 1.45, -a)[0]
        d = math.hypot(tip[0] - CANDLE[0], tip[1] - (CANDLE[1] - 10))
        if d < best[0]: best = (d, a)
    return best[1]
LEAN_A = _lean_for_wick()

def draw_her(cr, t):
    st = her_state(t)
    if st is None: return
    x, yf, s = st.pop("x"), st.pop("yf"), st.pop("s")
    alien(cr, x, yf, s, **st)

# ---------------------------------------------------------------- him: the moonwalk / float
def mw_offset(t):
    """(dx, dy) of his body during the moonwalk + float + reel back."""
    if t < MW0: return 0.0, 0.0
    if t < FLOAT0:
        u = (t - MW0)
        return -260 * u, -60 * abs(math.sin(u * math.pi / 0.55))
    if t < T_GRAB:
        u = t - FLOAT0
        return -260 * (FLOAT0 - MW0) - 120 * u, -60 - 330 * u - 40 * u * u
    if t < T_REEL1:
        x0 = -260 * (FLOAT0 - MW0) - 120 * (T_GRAB - FLOAT0)
        y0 = -60 - 330 * (T_GRAB - FLOAT0) - 40 * (T_GRAB - FLOAT0) ** 2
        u = smooth(ramp(t, T_GRAB + 0.05, T_REEL1))
        return lerp(x0, 0.0, u), lerp(y0, 0.0, u)
    return 0.0, 0.0

def his_hand_world(t):
    dx, dy = mw_offset(t)
    return (HXD + 230 + dx, FLOOR_Y - 840 + dy)

# ---------------------------------------------------------------- the babies he's holding, the storks
def held_babies(t):
    n = 0
    if t >= T_DROP1: n = 1
    if t >= T_DROP2: n = 2
    if t >= T_DROP3: n = 4
    return n

def stork_path(t, t0, x_end, y_end, t_in, t_out=None):
    if t < t_in:
        u = smooth(ramp(t, t0, t_in)); return lerp(x_end - 1800, x_end, u), lerp(y_end - 500, y_end, u)
    if t_out is None or t < t_out: return x_end, y_end + 20 * math.sin(t * 4)
    u = ramp(t, t_out, t_out + 0.8, "inn"); return lerp(x_end, x_end + 2000, u), lerp(y_end, y_end - 900, u)

def storks(cr, t):
    if mode(t) != "date": return
    if ST1_0 <= t < ST1_OUT + 0.8:
        x, y = stork_path(t, ST1_0, HXD - 520, FLOOR_Y - 1000, ST1_IN, ST1_OUT)
        clip = 0.0
        if ST1_IN <= t < T_DROP1: clip = 1.0 + ramp(t, T_SIGN0, T_SIGN1)
        space_stork(cr, x, y, 0.75, t, facing=1, bundle=t < T_DROP1, clip=clip)
    if ST2_0 <= t < T_DROP2 + 1.0:
        x, y = stork_path(t, ST2_0, HXD - 300, FLOOR_Y - 1150, T_DROP2 - 0.1, T_DROP2 + 0.05)
        space_stork(cr, x, y, 0.7, t, facing=1, bundle=t < T_DROP2, sid=49900)
    if ST3_0 <= t < T_DROP3 + 1.0:
        x, y = stork_path(t, ST3_0, HXD - 200, FLOOR_Y - 1250, T_DROP3 - 0.1, T_DROP3 + 0.05)
        space_stork(cr, x, y, 0.7, t, facing=1, bundle=t < T_DROP3, sid=49950)
        if t < T_DROP3:
            x2, y2 = x - 260, y + 140
            space_stork(cr, x2, y2, 0.6, t + 0.3, facing=1, bundle=True, sid=50000)

def shadow(cr, t):
    if t >= T_SHADOW and mode(t) in ("date", "giant", "pour"):
        k = smooth(ramp(t, T_SHADOW, T_SHADOW + 0.5))
        cr.set_source_rgba(0.0, 0.0, 0.05, 0.35 * k); cr.paint()

# ---------------------------------------------------------------- the giant stork
def giant_scene(cr, t):
    moon_world(cr, t)
    x, y = TBX - 700, FLOOR_Y - 2900 + 40 * math.sin(t * 2)
    s = 5.0
    O.draw_stork(cr, x, y, s=s, t=t, flap=math.sin(t * 3), facing=1, mode="fly", bundle=False, sid=50100)
    bx, by = O.stork_bundle_pt(x, y, s, 1)
    open_ = smooth(ramp(t, T_KNOT, T_KNOT + 0.3))
    kx, ky = bx, by - 165 * s
    sketch_line(cr, [(kx, ky), (bx - 60 * s, by - 60 * s)], 40, sid=50160, amp=0.2)
    sketch_line(cr, [(kx, ky), (bx + 60 * s * (1 - open_), by - 60 * s - 200 * open_)], 40, sid=50161, amp=0.2)
    sk_ell(cr, bx, by + 100 * open_, 120 * s, (95 - 20 * open_) * s, 8, sid=50162, fill=(1, 1, 1))
    draw_text(cr, "DELIVERY", bx, by + 30 + 100 * open_, 120, color=(40, 80, 160))
    rr = random.Random(9)
    for i in range(int(14 * open_)):   # first babies peeking out of the bag
        baby(cr, bx - 300 + rr.uniform(0, 600), by - 200 + rr.uniform(-40, 60) + 100 * open_, s=1.6, sid=50200 + i * 12,
             look=(0, 1), blink=1.0 if (i + int(t * 3)) % 7 == 0 else 0.0)

# ---------------------------------------------------------------- the pour + the pile
def pile_h(t):
    if t < POUR0: return 0.0
    return 1300 * smooth(ramp(t, POUR0 + 0.2, POUR1))

def pour_stream(cr, t, x):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    k = 1 - ramp(t, POUR1 - 0.2, POUR1 + 0.2)
    if k <= 0: return
    rr = random.Random(21)
    w = 900
    for i in range(110):
        q = ((t * 1.7 + rr.random()) % 1.0)
        bx = x + rr.uniform(-w / 2, w / 2) * (0.6 + 0.4 * q)
        by = lerp(vy0 - 200, FLOOR_Y - pile_h(t) + 50, q)
        if rr.random() > k: continue
        baby(cr, bx, by, s=1.25, ang=rr.uniform(-1, 1) + t * rr.uniform(-2, 2), sid=50400 + (i % 30) * 12, look=(0, 1))

def mound(cr, t, x, top_y, base_y, width, seed=1, sid=51000, draw_fill=True):
    """a mound of baby aliens: dome from top_y (at x) to base_y with half-width at the base."""
    if top_y >= base_y - 5: return
    h = base_y - top_y
    pts = []
    for i in range(41):
        u = -1 + 2 * i / 40
        pts.append((x + width * u, base_y - h * (1 - u * u) ** 0.7))
    if draw_fill:
        sk_poly(cr, pts, 6, sid=sid, fill=GREEN_D, amp=0.3)
    rr = random.Random(seed)
    rows = max(2, int(h / 110))
    items = []
    for r in range(rows + 1):
        yy = top_y + 60 + r * (h / max(1, rows))
        hw = width * math.sqrt(max(0.0, 1 - max(0.0, (base_y - yy) / h) ** (1 / 0.7)))
        n = max(1, int(2 * hw / 115))
        for j in range(n):
            bx = x - hw + (j + 0.5) * (2 * hw / n) + rr.uniform(-20, 20)
            items.append((yy + rr.uniform(-15, 15), bx, rr.uniform(-0.4, 0.4), rr.randint(0, 99)))
    items.sort()
    for yy, bx, a, k in items:
        if yy > base_y + 40: continue
        bl = 1.0 if (k + int(t * 2.3)) % 11 == 0 else 0.0
        baby(cr, bx, yy, s=1.05, ang=a, sid=sid + 10 + (k % 25) * 12, look=((k % 3) - 1, -0.3), blink=bl,
             curl_k=0.5 * math.sin(t * 4 + k))

HXA = HXD                                # him for the ask (on top of the pile)

def pile_scene(cr, t):
    moon_world(cr, t)

def top_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    ex, ey, eR = view_earth(cr)
    moon_sky(cr, t, vx0, vy0, vx1, vy1, ex, ey, eR)
    moon_ground(cr, t, vx0 - 400, vx1 + 400, vy1, yb=FLOOR_Y + 700, hy=FLOOR_Y - 1700)
    mound(cr, t, HXA + 100, FLOOR_Y - 10, FLOOR_Y + 1400, 1500, seed=4, sid=52000)

# ================================================================ hooks
def hook_pre(t, p):
    m = mode(t)
    if m == "moon" and WALK0 <= t < WALK1 + 0.1: pass
    if m == "date" and T_KNIFE + 2.1 <= t < T_PLATE:   # carries the knife; at T_CUT he crouches to cut the ground
        pass
    if m in ("date", "giant", "pour") and held_babies(t) > 0:
        p["lhand"] = (HXD - 70, FLOOR_Y - 420); p["rhand"] = (HXD + 60, FLOOR_Y - 420)
        p["lelb"] = (HXD - 140, FLOOR_Y - 520); p["relb"] = (HXD + 120, FLOOR_Y - 520)
        p["lhand_t"] = p["rhand_t"] = "mitt"
        if T_SIGN0 <= t < T_SIGN1: pass
    if m == "date" and T_SIGN0 - 0.15 <= t < T_SIGN1 + 0.1:   # signs the clipboard (the stork's to his left)
        p["lhand"] = (HXD - 430 + 40 * math.sin(t * 30), FLOOR_Y - 910 + 15 * math.sin(t * 23))
        p["lelb"] = (HXD - 200, FLOOR_Y - 820); p["lhand_t"] = "grip"
    if m == "date" and T_BOING <= t < T_BOING + 0.6:
        pass
    if m == "pile" and T_BOING <= t < T_BOING + 0.7:
        p["curl"] = p.get("curl", 0.0) + 1.3 * math.sin((t - T_BOING) * 22) * (1 - ramp(t, T_BOING, T_BOING + 0.7))
    if m == "date" and HOP_K <= t < HOP_K + 0.9:
        p["curl"] = p.get("curl", 0.0) + 1.6 * (1 - ramp(t, HOP_K + 0.4, HOP_K + 0.9)) * (0.8 + 0.2 * math.sin((t - HOP_K) * 30))
    return p

def hook_post(t, p):
    m = mode(t)
    if m == "tip":
        dx, dy, ang = jump_off(t)
        if dx or dy:
            cx, cy = p["hip"]
            c, s_ = math.cos(ang), math.sin(ang)
            for k in L.JOINTS:
                ox, oy = p[k][0] - cx, p[k][1] - cy
                p[k] = (cx + ox * c - oy * s_ + dx, cy + ox * s_ + oy * c + dy)
            p["nowalk"] = 1.0
    if m == "drift":
        a = spin_ang(t)
        bob = 25 * math.sin(t * 1.6) * (1 - pulse_win(t, T_EXT - 0.2, T_EXT + 2.6))
        cx, cy = p["hip"]
        cy -= 0
        c, s_ = math.cos(a), math.sin(a)
        for k in L.JOINTS:
            ox, oy = p[k][0] - cx, p[k][1] - cy
            p[k] = (cx + ox * c - oy * s_, cy + ox * s_ + oy * c + bob)
        p["nowalk"] = 1.0
    if m == "crash":
        # head-first in the dust: flipped about the hip and sunk so he's buried to the waist; legs kick
        cx, cy = p["hip"]
        for k in L.JOINTS:
            ox, oy = p[k][0] - cx, p[k][1] - cy
            p[k] = (cx - ox, cy - oy + 230)
        for f, ph in (("lfoot", 0.0), ("rfoot", 1.7)):
            x, y = p[f]; p[f] = (x + 50 * math.sin(t * 13 + ph), y + 30 * math.cos(t * 11 + ph))
        p["nowalk"] = 1.0
    if m == "date":
        dx, dy = mw_offset(t)
        if dx or dy:
            for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
            p["nowalk"] = 1.0
        if MW0 <= t < FLOAT0:   # the moonwalk: one foot flat, the other on its toe, swapping
            ph = ((t - MW0) / 0.55) % 1.0
            sw = 1 if ph < 0.5 else -1
            lf, rf = p["lfoot"], p["rfoot"]
            p["lfoot"] = (lf[0] + 40 * sw, lf[1] - (30 if sw > 0 else 0)); p["rfoot"] = (rf[0] - 40 * sw, rf[1] - (30 if sw < 0 else 0))
            p["tiptoe"] = 0.5
    if m == "pour":
        h = pile_h(t)
        sink = max(0.0, h - 700)   # he's buried as it rises over him (the mound covers his body)
        for k in L.JOINTS: p[k] = (p[k][0], p[k][1] - 0.0)
    if m == "pile":
        # only his head pokes out of the top of the mound
        rise = back_out(ramp(t, T_POPUP, T_POPUP + 0.3))
        target = FLOOR_Y + 40 - PILE_H + 150 - 250 * rise
        sh = target - p["head"][1]
        for k in L.JOINTS: p[k] = (p[k][0], p[k][1] + sh)
        p["nowalk"] = 1.0
    return p

def back_out(u, k=1.7):
    u = max(0.0, min(1.0, u)); u -= 1
    return u * u * ((k + 1) * u + k) + 1

PILE_H = 1900.0      # the mound's height in the wide shot

# ================================================================ props
HAND = [None]
def props_main(cr, t, p, ly):
    m = mode(t)
    HAND[0] = p["rhand"]
    if m == "tip":
        return
    if m == "drift" and ly == "front":
        if t >= T_EXT + 2.1:
            hx, hy = p["rhand"]
            if t >= T_AIM:
                ang = -0.6
                lx, ly_ = p["lhand"]
                extinguisher(cr, lx + 40, ly_ - 20, 0.8, ang=ang)
                nx, ny = nozzle_pt(lx + 40, ly_ - 20, 0.8, ang)
                spray(cr, nx, ny, t, smooth(ramp(t, T_SPRAY, T_SPRAY + 0.15)))
                if T_SPRAY <= t < T_SPRAY + 0.35:
                    L.burst_lines(cr, nx, ny, (t - T_SPRAY) / 0.35, r0=40, r1=140, n=8, sid=53000)
    if m == "crash" and ly == "front":
        vx0, vy0, vx1, vy1 = O._visible(cr)
        # the ground in front of him (buries his head and chest) + a dust rim
        cr.rectangle(vx0 - 200, FLOOR_Y, vx1 - vx0 + 400, vy1 - FLOOR_Y + 400); cr.set_source_rgb(0.74, 0.74, 0.76); cr.fill()
        sketch_line(cr, [(vx0 - 200, FLOOR_Y), (vx1 + 200, FLOOR_Y)], 7, sid=49301, amp=0.3)
        sk_poly(cr, [(CRASH_X - 330, FLOOR_Y + 10), (CRASH_X - 150, FLOOR_Y - 90), (CRASH_X + 150, FLOOR_Y - 90),
                     (CRASH_X + 330, FLOOR_Y + 10)], 5, sid=53010, fill=(0.66, 0.66, 0.68), amp=0.4)
        u = ramp(t, CUT_CRASH, CUT_CRASH + 1.0)
        if u < 1:
            for j in range(9):
                a = math.pi * (0.05 + 0.9 * j / 8)
                r = (150 + 650 * smooth(u)) * (0.7 + 0.5 * hsh(j, 3))
                O.draw_smoke_puff(cr, CRASH_X - r * math.cos(a), FLOOR_Y - 40 - 0.9 * r * math.sin(a), (110 + 160 * u) * (0.7 + 0.6 * hsh(j, 4)),
                                  alpha=0.75 * (1 - u), dark=-0.2)
        draw_text(cr, "THUD.", CRASH_X + 420, FLOOR_Y - 820, 110, color=(235, 235, 235), alpha=1 - ramp(t, CUT_CRASH + 0.5, CUT_CRASH + 0.9))
    if m == "moon":
        if ly == "back":
            draw_her(cr, t)
            if T_STANDC <= t < T_STANDC + 0.8:   # dust settling
                u = ramp(t, T_STANDC, T_STANDC + 0.8)
                for j in range(4):
                    O.draw_smoke_puff(cr, CRASH_X - 300 + 200 * j, FLOOR_Y - 40 - 40 * u, 70, alpha=0.5 * (1 - u), dark=-0.2)
        if ly == "front":
            if T_FROST <= t < T_FROST + 0.4:
                hx, hy = p["rhand"]; L.burst_lines(cr, hx, hy - 220, (t - T_FROST) / 0.4, r0=50, r1=120, n=8, sid=53020)
            if T_TAKE <= t < T_CHEW1:   # the rose in her hand
                st = her_state(t)
                hx, hy = st["larm"] if st["larm"] else (st["x"], st["yf"])
                if t < T_BITE:
                    frosted_rose(cr, hx, hy + 20, 0.9, t, p, frost=1.0)
                elif t < T_BITE + 0.4:   # crunch: icy bits
                    u = ramp(t, T_BITE, T_BITE + 0.4)
                    for j in range(7):
                        a = j * 0.9
                        bx_, by_ = hx + 30 + 120 * u * math.cos(a), hy - 140 + 120 * u * math.sin(a) + 200 * u * u
                        sk_poly(cr, [(bx_, by_), (bx_ + 18, by_ + 6), (bx_ + 6, by_ + 18)], 2, sid=53030 + j,
                                fill=(0.9, 0.5, 0.6) if j % 2 else (0.85, 0.95, 1.0))
            if T_BITE <= t < T_BITE + 0.3:
                st = her_state(t); hx, hy = st["x"], st["yf"] - 345 * st["s"]
                draw_text(cr, "CRUNCH.", hx - 60, hy - 360, 90, color=(235, 235, 235), alpha=1 - ramp(t, T_BITE, T_BITE + 0.3))
    if m in ("date", "giant"):
        if ly == "back":
            draw_her(cr, t)
        if ly == "front":
            # the match
            if CUT_DATE - FR <= t < T_STARE1 + 0.3:
                hx, hy = p["rhand"]
                sp = 0.0
                for ts in (T_STRIKE1, T_STRIKE2):
                    if ts <= t < ts + 0.45: sp = ramp(t, ts, ts + 0.45)
                match_stick(cr, hx - 10, hy + 30, t, sp)
                for ts in (T_STRIKE1, T_STRIKE2):
                    if ts + 0.2 <= t < ts + 0.6:
                        O.draw_smoke_puff(cr, hx + 20, hy - 140 - 120 * ramp(t, ts + 0.2, ts + 0.6), 26, alpha=0.6, dark=0.1)
            if T_LIT <= t < T_LIT + 0.3:
                L.burst_lines(cr, CANDLE[0], CANDLE[1] - 40, (t - T_LIT) / 0.3, r0=40, r1=110, n=8, sid=53040)
            if T_CUT <= t < T_PLATE:   # the wedge comes up out of the ground on the knife
                if t >= T_LIFT:
                    hx, hy = p["rhand"]; wedge(cr, hx + 10, hy - 120, 0.6)
                if T_CUT <= t < T_CUT + 0.3:
                    L.burst_lines(cr, CUT_X, FLOOR_Y + 30, (t - T_CUT) / 0.3, r0=40, r1=120, n=8, sid=53050)
            if HOP_K <= t < HOP_K + 0.5:
                hx, hy = p["head"]
                draw_text(cr, "MWAH.", hx + 60, hy - 280, 90, color=(255, 140, 190), alpha=1 - ramp(t, HOP_K + 0.2, HOP_K + 0.5))
            storks(cr, t)
            # the babies in his arms
            n = held_babies(t)
            if n:
                lx, ly_ = p["lhand"]; rx, ry = p["rhand"]
                cx, cy = (lx + rx) / 2, (ly_ + ry) / 2 - 60
                for i in range(n):
                    ox_, oy_ = [(0, 0), (-60, -110), (70, -130), (0, -230)][i]
                    bl = 1.0 if (i == 0 and T_OPEN1 + 0.6 <= t < T_OPEN1 + 0.75) else 0.0
                    opened = i > 0 or t >= T_OPEN1
                    baby(cr, cx + ox_, cy + oy_, s=0.95, sid=53100 + i * 12, bundle=True, blink=bl,
                         look=(-0.5, -0.4) if i == 0 else (0.3, 0.2)) if opened else \
                        sk_ell(cr, cx, cy + 60, 95 * 0.55 * 1.4, 75 * 0.55 * 1.4, 5, sid=53099, fill=(1, 1, 1))
            if T_DROP1 <= t < T_DROP1 + 0.3:
                L.burst_lines(cr, p["lhand"][0] + 60, p["lhand"][1] - 80, (t - T_DROP1) / 0.3, r0=60, r1=140, n=8, sid=53060)
    if m == "pour" and ly == "back":
        draw_her(cr, t)
    if m == "pour" and ly == "front":
        h = pile_h(t)
        pour_stream(cr, t, HXD + 60)
        mound(cr, t, HXD + 60, FLOOR_Y - h, FLOOR_Y + 40, 420 + 0.75 * h, seed=2, sid=54000)
    if m == "pile":
        if ly == "front":
            mound(cr, t, HXD + 60, FLOOR_Y - PILE_H, FLOOR_Y + 40, 1400, seed=3, sid=55000)
            draw_her(cr, t)
            # the climber: one baby crawls up to his curl and boings it
            hx, hy = p["head"]
            u = smooth(ramp(t, T_CLIMB0, T_CLIMB1))
            bx, by = lerp(hx + 260, hx + 70, u), lerp(hy + 150, hy - 120, u)
            baby(cr, bx, by, s=1.05, ang=lerp(0.4, -0.2, u), sid=55900, look=(-1, -1), curl_k=0.0)
            if T_BOING <= t < T_BOING + 0.3:
                L.burst_lines(cr, hx, hy - 160, (t - T_BOING) / 0.3, r0=40, r1=110, n=7, sid=55950)
            if T_POPUP <= t < T_POPUP + 0.3:
                L.burst_lines(cr, hx, hy - 30, (t - T_POPUP) / 0.3, r0=120, r1=220, n=9, sid=55960)
    if m == "top":
        if ly == "back":
            draw_her(cr, t)
            rr = random.Random(12)
            for i, (dx, dy) in enumerate(((-420, -40), (-300, 30), (520, 40), (640, -20), (-560, 60))):
                baby(cr, HXA + dx, FLOOR_Y + dy - 40, s=1.05, sid=56000 + i * 12, look=(0.0, -0.5),
                     blink=1.0 if (i + int(t * 2)) % 9 == 0 else 0.0, curl_k=0.5 * math.sin(t * 3 + i))

def world(cr, t):
    m = mode(t)
    if m == "tip": tip_scene(cr, t)
    elif m == "drift": drift_world(cr, t)
    elif m in ("crash", "moon", "date", "pour", "pile"): moon_world(cr, t)
    elif m == "giant": giant_scene(cr, t)
    elif m == "top": top_world(cr, t)

def overlay_shadow(cr, t):
    shadow(cr, t)

# ================================================================ scene
HB = TIPX
S = M.Scene(start_body="stand", start_face="deadpan", x0=HB - 540)
S.auto_blinks = True
S.floor = False
S.card("cr1ms0n_h0rnet", "Go to the moon, date an alien and have children", "0", t0=0.3)
CAM_A = cam(HB + 60, 0.50, fs=1500)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)
S.background(world)
S.prop(props_main)
S.overlays.insert(0, overlay_shadow)

# ---------------------------------------------------------------- A: the end of the antenna
S.read_card(T_READ, react="deadpan", lines=2)
S.set(T_LOOKM, "stand", "deadpan", dur=0.12, look=(1.0, -1.0), lid=0.25)
S.set(T_HEADM, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -1.0), lid=0.2, tilt=-0.1)
S.camera(T_LOOKM, *cam(HB + 200, 0.48, fs=1480), 0.9)
S.set(T_CROUCH, "crouch", "deadpan", dur=0.3, turn=0.5, look=(1.0, -1.0), lid=0.35)
S.set(T_JUMP, "fly", "deadpan", dur=0.12, ease="snap", turn=0.5, look=(1.0, -1.0), lid=0.35, nowalk=1.0)
S.sfx(T_JUMP, "boing", 0.08); S.sfx(T_JUMP + 0.05, "whoosh", 0.05, dur=0.6)

# ---------------------------------------------------------------- B: the drift
CAM_B = (DX, 484.0, 0.55)
S.cut(CUT_DRIFT - FR, cam=CAM_B, x=DX - 540)
S.x = DX - 540
S.set(CUT_DRIFT - FR, "float", "deadpan", dur=0.0, lid=0.35, look=(0.6, -0.3))
S.camera(CUT_DRIFT, DX, 520.0, 0.58, 3.0, "linear")
S.sfx(CUT_DRIFT, "whine", 0.012, dur=2.5)
S.set(SPIN0 + 1.2, "float", "dead_stare", dur=0.4, look=(0.0, 0.0))
S.set(OFF0 + 0.2, "float", "deadpan", dur=0.3, look=(-0.6, 0.2), lid=0.3)
S.set(OFF0 + 0.7, "float", "holding_it", dur=0.3, look=(-1.0, 0.6), lid=0.1)
hb = OFF0 + 0.4; gap = 0.45
while hb < T_SPRAY:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.11, "thud", 0.035); hb += gap; gap = max(0.3, gap * 0.95)
S.t = T_EXT
S.set(T_EXT - 0.2, "stand", "deadpan", dur=0.25, lid=0.35, nowalk=1.0)
deadpan_pull(S, T_EXT, "ext", lambda cr, x, y, s, t, p: extinguisher(cr, x, y - 20, 0.8 * s) if t < T_AIM else None, (0, 0), held=True)
S.set(T_AIM, "aim_l", "holding_it", dur=0.25, turn=-0.6, look=(-1.0, 0.3), lid=0.1, nowalk=1.0)
S.sfx(T_SPRAY, "whoosh", 0.12, dur=1.6); S.sfx(T_SPRAY, "wind", 0.06, dur=1.5)
S.set(T_SPRAY + 0.25, "aim_l", "deadpan", dur=0.3, turn=-0.6, look=(1.0, 0.4), lid=0.4, nowalk=1.0)
S.camera(T_SPRAY, DX, 560.0, 0.62, 1.4)

# ---------------------------------------------------------------- C: the moon - crash
CAM_C = cam(CRASH_X + 40, 0.62, fs=1450)
S.cut(CUT_CRASH - FR, cam=CAM_C, x=CRASH_X - 540)
S.x = CRASH_X - 540
S.set(CUT_CRASH - FR, "stand", "deadpan", dur=0.0, nowalk=1.0)
S.sfx(CUT_CRASH, "thud", 0.30); S.sfx(CUT_CRASH + 0.02, "poof", 0.15); S.shake(CUT_CRASH, 0.4, 16)
S.set(T_STANDC - FR, "stand", "deadpan", dur=0.0, lid=0.4, look=(0.0, 0.0))
S.cut(T_STANDC - FR, cam=cam(CRASH_X + 250, 0.50, fs=1500))
S.sfx(T_STANDC + 0.1, "pat", 0.04); S.sfx(T_STANDC + 0.3, "pat", 0.04)
S.set(T_GOLF, "stand", "deadpan", dur=0.25, turn=0.4, look=(0.8, 0.9), lid=0.35)
S.set(T_GOLF + 0.25, "stand", "deadpan", dur=0.3, turn=0.4, look=(0.8, 0.9), lid=0.4, tilt=0.06)
S.set(T_SEEHER, "stand", "deadpan", dur=0.15, turn=0.4, look=(1.0, 0.1), lid=0.2)
S.set(T_SEEHER + 0.25, "stand", "deadpan", dur=0.3, turn=0.8, look=(1.0, 0.1), lid=0.15)
S.camera(T_SEEHER, *cam(CRASH_X + 560, 0.48, fs=1500), 0.9)
S.set(T_LOOKUS, "stand", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0))
S.t = T_ROSE
deadpan_pull(S, T_ROSE, "rose", lambda cr, x, y, s, t, p: frosted_rose(cr, x, y, 1.0 * s, t, p,
             frost=smooth(ramp(t, T_FROST, T_FROST + 0.3))) if t < T_TAKE else None, (0, 0), held=True)
S.sfx(T_FROST, "twinkle", 0.03); S.sfx(T_FROST + 0.05, "tick", 0.03)
S.set(T_FROST + 0.2, "hold_up", "deadpan", dur=0.25, look=(0.6, -0.4), lid=0.4)
S.set(T_FROST + 0.6, "hold_up", "dead_stare", dur=0.25, look=(0.0, 0.0))
S.walk_to(WALK0, ROCK_X - 330 - 540, dur=WALK1 - WALK0)
S.camera(WALK0, *cam(ROCK_X - 200, 0.52, fs=1500), 0.9)
S.set(T_OFFER, "offer", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.1), lid=0.35)
S.set(T_TAKE + 0.2, "stand", "deadpan", dur=0.35, turn=0.6, look=(1.0, 0.1), lid=0.35)
S.sfx(T_BITE, "chomp", 0.10); S.sfx(T_BITE + 0.25, "chomp", 0.06); S.sfx(T_BITE + 0.5, "chomp", 0.05)
S.sfx(T_GLOW, "twinkle", 0.03)
S.set(T_GLOW + 0.2, "stand", "dead_stare", dur=0.3, turn=0.4, look=(1.0, 0.0))

# ---------------------------------------------------------------- D: the date
CAM_D = cam(TBX - 40, 0.50, fs=1500)
S.cut(CUT_DATE - FR, cam=CAM_D, x=HXD - 540)
S.x = HXD - 540
S.set(CUT_DATE - FR, "match", "deadpan", dur=0.0, turn=0.6, look=(0.8, 0.0), lid=0.35)
for ts in (T_STRIKE1, T_STRIKE2):
    S.set(ts - 0.15, "match", "deadpan", dur=0.12, turn=0.6, look=(0.6, -0.4), lid=0.35)
    S.sfx(ts, "skid", 0.05); S.sfx(ts + 0.3, "poof", 0.02)
S.set(T_STARE1, "stand", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0))
S.set(T_LEAN0, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, -0.2), lid=0.35)
S.sfx(T_LIT, "whoosh", 0.03, dur=0.3); S.sfx(T_LIT + 0.05, "twinkle", 0.025)
S.set(T_LIT + 0.3, "stand", "dead_stare", dur=0.25, turn=0.3, look=(0.7, -0.3))
S.t = T_KNIFE
deadpan_pull(S, T_KNIFE, "knife", lambda cr, x, y, s, t, p: knife(cr, x, y - 10, 0.6 * s, ang=0.2) if t < T_PLATE else None,
             (0, 0), held=True)
S.set(T_CUT - 0.25, "cut_down", "deadpan", dur=0.25, turn=0.5, look=(0.6, 1.0), lid=0.4)
S.sfx(T_CUT, "tok", 0.08); S.sfx(T_CUT + 0.15, "skid", 0.04, dur=0.3)
S.set(T_LIFT, "hold_up", "deadpan", dur=0.3, turn=0.5, look=(0.7, -0.2), lid=0.4)
S.set(T_LIFT + 0.25, "hold_up", "dead_stare", dur=0.2, turn=0.2, look=(0.0, 0.0))
S.set(T_PLATE - 0.15, "offer", "deadpan", dur=0.2, turn=0.5, look=(0.8, 0.3), lid=0.35)
S.sfx(T_PLATE, "tok", 0.05)
S.set(T_PLATE + 0.25, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.1), lid=0.35)
S.sfx(T_NIBBLE, "chomp", 0.05)
S.sfx(T_TWIST + 0.1, "twinkle", 0.02)
# the cow
S.set(COW0 + 0.2, "stand", "deadpan", dur=0.3, turn=0.0, look=(-1.0, -1.0), lid=0.2)
S.set(COW0 + 0.8, "stand", "deadpan", dur=0.5, turn=0.0, look=(1.0, -1.0), lid=0.2)
S.set(COW1 + 0.1, "stand", "dead_stare", dur=0.25, look=(0.0, 0.0))
S.sfx(COW0 + 0.6, "boop", 0.02); S.sfx(COW0 + 0.7, "slide_down", 0.02, dur=0.5)
S.camera(COW0, *cam(TBX - 40, 0.44, fs=1450), 1.0)
# the moonwalk -> floats off
S.set(MW0, "stand", "deadpan", dur=0.2, turn=0.7, look=(1.0, 0.0), lid=0.4)
for k in range(3): S.sfx(MW0 + 0.1 + 0.55 * k, "skid", 0.025, dur=0.3)
S.set(FLOAT0 + 0.3, "flail", "holding_it", dur=0.4, turn=0.3, look=(0.0, 1.0), lid=0.0, eyescale=1.1, nowalk=1.0)
S.camera(FLOAT0, *cam(TBX - 450, 0.40, fs=1500), 1.0)
hb = FLOAT0 + 0.3; gap = 0.4
while hb < T_GRAB:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.11, "thud", 0.035); hb += gap
S.sfx(T_GRAB, "tok", 0.07); S.sfx(T_GRAB + 0.05, "slide_down", 0.04, dur=0.45)
S.set(T_GRAB + 0.1, "reach_up", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.0), lid=0.3, nowalk=1.0)
S.set(T_REEL1, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.2), lid=0.35)
S.sfx(T_REEL1, "thud", 0.06)
S.camera(T_REEL1, *cam(HXD + 200, 0.50, fs=1500), 0.6)
# the kiss
S.sfx(HOP0, "boing", 0.04)
S.sfx(HOP_K, "pop", 0.06); S.sfx(HOP_K + 0.05, "spring", 0.05)
S.set(HOP_K + 0.05, "stand", "deadpan", dur=0.1, ease="snap", turn=0.3, look=(1.0, -0.3), lid=0.0, eyescale=1.08)
S.set(T_SMILE, "stand", "deadpan", dur=0.4, turn=0.0, look=(0.0, 0.0), lid=0.3, mouth="auto", smile=0.18)
S.set(ST1_0 + 0.2, "stand", "deadpan", dur=0.3, turn=-0.3, look=(-1.0, -0.6), lid=0.35)
S.camera(ST1_0, *cam(HXD - 100, 0.48, fs=1500), 0.6)
for k in range(3): S.sfx(ST1_0 + 0.1 + 0.18 * k, "boop", 0.02)
S.sfx(T_SIGN0, "scribble", 0.04, dur=0.45)
S.set(T_DROP1 - 0.15, "cradle", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.7), lid=0.35)
S.sfx(T_DROP1, "pat", 0.05)
S.sfx(T_OPEN1, "wah", 0.03)
S.set(T_LITTLE, "cradle", "deadpan", dur=0.4, look=(0.0, 0.8), lid=0.4, mouth="auto", smile=0.15)
S.sfx(ST2_0, "boop", 0.02); S.sfx(ST2_0 + 0.15, "boop", 0.02); S.sfx(T_DROP2, "pat", 0.05)
S.set(T_DROP2 + 0.1, "cradle", "dead_stare", dur=0.2, look=(0.0, 0.0))
S.sfx(ST3_0, "boop", 0.025); S.sfx(ST3_0 + 0.12, "boop", 0.025); S.sfx(T_DROP3, "pat", 0.06)
S.sfx(T_DROP3 + 0.1, "wah", 0.025)
S.set(T_DROP3 + 0.1, "cradle", "dead_stare", dur=0.2, look=(0.0, 0.0), lid=0.2)
S.set(T_SHADOW + 0.1, "cradle", "deadpan", dur=0.12, look=(0.0, -1.0), lid=0.1)
S.set(T_LOOKUP, "cradle", "deadpan", dur=0.3, look=(0.0, -1.0), lid=0.05, tilt=-0.12)
hb = T_SHADOW + 0.1; gap = 0.4
while hb < CUT_POUR:
    S.sfx(hb, "thud", 0.06); S.sfx(hb + 0.11, "thud", 0.04); hb += gap; gap = max(0.26, gap * 0.9)
# the giant stork
S.cut(CUT_GIANT - FR, cam=(TBX - 100, FLOOR_Y - 2300, 0.21))
S.camera(CUT_GIANT, TBX - 100, FLOOR_Y - 2250, 0.22, CUT_POUR - CUT_GIANT, "linear")
S.sfx(CUT_GIANT, "whoosh", 0.06, dur=1.0)
S.sfx(T_KNOT, "pop", 0.08)
# the pour
S.cut(CUT_POUR - FR, cam=cam(HXD + 60, 0.40, fs=1600))
S.set(CUT_POUR - FR, "cradle", "deadpan", dur=0.0, look=(0.0, -1.0), lid=0.05, tilt=-0.12)
for k in range(12): S.sfx(POUR0 + 0.13 * k, "pat", 0.05)
for k in range(5): S.sfx(POUR0 + 0.2 + 0.3 * k, "wah", 0.018)
S.sfx(POUR0, "whoosh", 0.08, dur=1.4)
S.camera(POUR0, *cam(HXD + 60, 0.30, fs=1650), POUR1 - POUR0)
# the pile
S.cut(CUT_PILE - FR, cam=(HXD + 250, FLOOR_Y - 1500, 0.30))
S.set(CUT_PILE - FR, "stand", "deadpan", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(T_POPUP, "pop", 0.10)
S.set(T_POPUP + 0.3, "stand", "dead_stare", dur=0.2, look=(0.0, 0.0))
S.set(T_CLIMB0, "stand", "deadpan", dur=0.3, look=(1.0, 0.4), lid=0.35)
S.sfx(T_BOING, "boing", 0.07)
S.set(T_BOING + 0.1, "stand", "deadpan", dur=0.15, look=(0.3, -1.0), lid=0.2)
S.set(T_LOOKUS2, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.camera(T_POPUP + 0.2, HXD + 200, FLOOR_Y - PILE_H - 80, 0.60, 1.1)

# ---------------------------------------------------------------- the ask (on top of the pile, on the moon)
S.cut(CUT_TOP - FR, cam=cam(HXA + 60, 0.48, fs=1480), x=HXA - 540)
S.x = HXA - 540
S.set(CUT_TOP - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HXA + 50, 0.53, fs=1480), 3.0)
S.blink(7.0, 18.3, 27.8, 31.9, 46.2)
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
        S.render("day048.mp4")

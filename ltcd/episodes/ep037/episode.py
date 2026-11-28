"""Day 37: TikTok @hellllpppppp: "give it a fade". See BEATS.md.
At Jezero a flyer slaps onto his helmet: FRESH FADES - MARS'S ONLY BARBER. He rides Jerry through a dust devil to a lonely barbershop
dome. The BARBER-BOT scans his head: HAIR COUNT: 1. He pulls a HAIR GROWTH bottle (USE 1 DROP) and pours the whole thing on his head:
a giant afro fills the shop and bursts out the door. Six clipper arms, faster and faster; the hair out the door buries Jerry; the
line-up; Jerry sneezes (near miss); done. Mirror reveal: a crisp skin fade (a little Jerry shaved in the back). Small real smile.
Photo on the FRESH CUTS wall. $25 - he pays with a potato. Outside, a dust devil takes the whole fade. One curl. The ask.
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
from ltcd import ramp, lerp, pulse, FLOOR_Y
from ink import smooth, sketch_line, draw_text

_RF = L.render_frame
_spec = importlib.util.spec_from_file_location("ep036_episode", os.path.join(HERE, "..", "ep036", "episode.py"))
E36 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E36)
L.render_frame = _RF
E35, E34, E33, E32 = E36.E35, E36.E34, E36.E33, E36.E32

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
RS = E33.RS
cam = E33.cam
rex_world = E33.rex_world
helmet = E33.helmet
HR = C.HEAD_R

# ================================================================ places
JZ = E36.JZ                       # him at Jezero (day 36 ask)
REX_A = JZ - 1450.0               # Jerry at Jezero, facing right
ROV_J = E36.ROV_J
DD = REX_A + 3300.0               # the dust devil (border)
EXT = 15400000.0                  # the barbershop outside
SHOP_X = EXT + 900.0              # the dome (door at its centre)
POLE_X = SHOP_X - 1350.0
REX_E = SHOP_X - 2250.0           # Jerry outside the shop (near foot), facing right
HX_E = SHOP_X - 650.0             # him outside (the ask)
INT = 15800000.0                  # inside the shop
HX_I = INT - 500.0                # him standing inside
RB1 = INT + 230.0                 # the robot next to him (standing part)
CH = INT + 900.0                  # the barber chair
RB2 = CH + 640.0                  # the robot next to the chair
SEAT_Y = FLOOR_Y - 520.0
CEIL = FLOOR_Y - 2350.0
CHART_X = INT - 980.0             # LOW MID HIGH SKIN
WALL_X = CH - 450.0               # FRESH CUTS

# ================================================================ timeline
T_READ = 0.3
T_FLY0, T_SLAP = 1.25, 1.8
CUT_FLYER = 2.4
CUT_RIDE = 3.6; T_BOLT = 3.75
CUT_EXT = 5.6; T_STOPE = 6.4
CUT_IN = 7.2; T_ROBIN0, T_ROBIN1 = 7.3, 7.9; T_CHARTPT = 8.0; T_HEPT = 8.45; T_REV = 8.9
T_SCAN0, T_SCAN1 = 9.0, 9.5; T_COUNT = 9.5
CUT_CURL = 10.6; T_HOVER = 10.75; T_SPUT = 11.2; T_BOING = 11.45
CUT_MED = 11.9; T_SCREENUS = 12.0
T_PULL = 12.5; POP_B = T_PULL + 2.1
T_READB = POP_B + 0.2
CUT_LABEL = 15.1
CUT_POUR = 15.9; T_POUR0, T_POUR1 = 16.1, 17.0; T_TOSS = 17.15
T_TWITCH = 17.8; T_RUMBLE = 18.0
T_FOOMP = 18.9; T_FRO1 = 19.4
CUT_OUT1 = 20.4
CUT_CHAIR = 21.8; T_CAPE = 21.85; T_ARMS0, T_ARMS1 = 22.1, 22.6
T_CUT1, T_CUT2 = 22.8, 23.5; T_FRENZY0 = 24.0
CUT_OUT2 = 26.0
CUT_IN2 = 27.4; T_POOF = 28.5; T_STOP = 29.0
T_LINE0 = 29.2
CUT_OUT3 = 30.3; T_INHALE = 30.4; T_ACHOO = 30.95
CUT_IN3 = 31.4; T_SLIDE = 31.7; T_STEADY = 32.4; T_TIK = 32.7
T_BLOW = 33.0; T_DUST = 33.45; T_CAPEOFF = 33.95
T_SPIN0, T_SPIN1 = 34.4, 35.0
T_CHECKL, T_CHECKR, T_CHECK0 = 35.6, 36.05, 36.5
T_HMIRROR = 36.8
CUT_BACK = 37.2
CUT_SMILE = 38.4; T_SMILE0, T_SMILE1 = 38.6, 39.2
T_PHOTO = 39.5; T_PIN0, T_PIN1 = 39.9, 40.3
CUT_PAY = 40.6; T_BILL = 40.7; T_PULLP = 41.0; POP_P = T_PULLP + 2.1
T_GIVE = 43.3; T_TAKE = 43.7; T_OK = 44.0
CUT_EXIT = 44.5; T_WALK1 = 45.1; T_SNIFF = 45.2
T_DEV0, T_DEV1 = 45.6, 46.9; T_STRIP = 46.05; T_CURLUP = 46.55
T_LOOKUS = 47.0
CUT_ASK = 47.6
T_ASK = 47.75; HOLD = 9.5

def fro_R(t):
    """the afro radius (world px)."""
    if t < T_FOOMP: return 0.0
    if t < T_FRO1:
        u = ramp(t, T_FOOMP, T_FRO1, "linear")
        return 1750 * (1 - (1 - u) ** 3) + 160 * math.sin(math.pi * u)
    if t < T_CUT1: return 1750.0
    if t < T_FRENZY0:
        return 1750 - 90 * smooth(ramp(t, T_CUT1, T_CUT1 + 0.3)) - 90 * smooth(ramp(t, T_CUT2, T_CUT2 + 0.3))
    u = ramp(t, T_FRENZY0, T_POOF, "linear")
    return lerp(1570, 175, 1 - (1 - u) ** 1.6)
def has_fro(t): return T_FOOMP <= t < T_POOF + 0.15
def has_fade(t): return (T_POOF + 0.15 <= t) and not (t >= T_STRIP + 0.5)
def fade_k(t):
    if t >= T_STRIP: return 1 - ramp(t, T_STRIP, T_STRIP + 0.45, "linear")
    return 1.0
def seated(t): return CUT_CHAIR - FR <= t < CUT_PAY - FR
def cape_on(t): return T_CAPE <= t < T_CAPEOFF

# ================================================================ sounds made for this episode
SR = 44100
BUZZ_WAV = os.path.join(HERE, "clippers.wav")
SNEEZE_WAV = os.path.join(HERE, "sneeze.wav")
def make_buzz():
    dur = 1.0; tt = np.arange(int(dur * SR)) / SR
    s = np.sign(np.sin(2 * np.pi * 118 * tt)) * 0.35 + np.sin(2 * np.pi * 236 * tt) * 0.4 + np.sin(2 * np.pi * 354 * tt) * 0.2
    s = np.convolve(s, np.ones(6) / 6, mode="same")
    s *= np.clip(tt / 0.03, 0, 1) * np.clip((dur - tt) / 0.03, 0, 1)
    E35._write_wav(BUZZ_WAV, s / (np.abs(s).max() + 1e-9) * 0.8)
def make_sneeze():
    dur = 0.9; tt = np.arange(int(dur * SR)) / SR
    rng = np.random.default_rng(37)
    ah = np.sin(np.cumsum(180 + 120 * tt / 0.55) / SR * 2 * np.pi) * np.clip(tt / 0.4, 0, 1) * (tt < 0.55) * 0.35
    nz = rng.standard_normal(len(tt)); nz = np.convolve(nz, np.ones(4) / 4, mode="same")
    choo = nz * np.exp(-np.clip(tt - 0.58, 0, None) / 0.09) * (tt >= 0.58) * 1.2
    s = ah + choo
    E35._write_wav(SNEEZE_WAV, s / (np.abs(s).max() + 1e-9) * 0.9)
if not os.path.exists(BUZZ_WAV): make_buzz()
if not os.path.exists(SNEEZE_WAV): make_sneeze()

# ================================================================ hair
HAIR = (0.17, 0.12, 0.10)
HAIR_L = (0.30, 0.22, 0.18)

def afro(cr, cx, cy, R, sid=38000, ceil=None):
    """a big bumpy afro centred (cx, cy)."""
    if R < 5: return
    n = 22
    rr = random.Random(sid)
    pts = []
    for i in range(n * 3 + 1):
        a = 2 * math.pi * i / (n * 3)
        bump = 1 + 0.06 * math.sin(a * n) + 0.02 * math.sin(a * 7 + 1)
        pts.append((cx + R * bump * math.cos(a), cy + R * bump * math.sin(a)))
    if ceil is not None:
        cr.save(); cr.rectangle(cx - 3 * R, ceil, 6 * R, 6 * R); cr.clip()
    sk_poly(cr, pts, max(5, min(10, R * 0.02)), sid=sid, fill=HAIR)
    for k in range(int(10 + 30 * min(1.0, R / 800))):
        a = rr.uniform(0, 2 * math.pi); d = math.sqrt(rr.uniform(0.02, 0.85)) * R
        x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        r = max(8, R * 0.06)
        cr.arc(x, y, r, rr.uniform(0, 3), rr.uniform(3.5, 6)); cr.set_source_rgba(*HAIR_L, 0.9); cr.set_line_width(max(3, R * 0.008)); cr.stroke()
    if ceil is not None: cr.restore()

def draw_afro_on(cr, p, t):
    hx, hy = p["head"]
    R = fro_R(t)
    if R < 5: return
    cy = hy - 0.62 * R + 0.25 * HR
    cr.save()
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    cr.rectangle(hx - 6000, hy - 6000, 12000, 12000)
    cr.save(); cr.translate(hx, hy + 18); cr.scale(HR * 0.84, HR * 0.80); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.clip()
    cr.set_fill_rule(cairo.FILL_RULE_WINDING)
    afro(cr, hx, cy, R, ceil=CEIL if R > 600 else None)
    cr.restore()

def fade_hair(cr, hx, hy, k=1.0, turn=0.0, rough=0.0, back=False, s=1.0):
    """his fresh skin fade (a flat-top with faded sides) drawn over his head (centre hx, hy). k 0..1 fades it out."""
    if k <= 0.01: return
    R = HR * s
    ox = -12 * turn * s
    yl = hy - (0.15 if back else 0.50) * R          # the line-up / where the fade starts
    ytop = hy - R - 40 * s
    cr.save()
    cr.push_group()
    # the solid top: a flat-top block
    w = 0.80 * R
    cr.save()
    cr.arc(hx, hy, R - 2 * s, 0, 2 * math.pi); cr.rectangle(hx + ox - w, ytop - 10 * s, 2 * w, hy - R + 30 * s - ytop); cr.clip()
    rc = 36 * s
    x0, x1 = hx + ox - (1.1 * R if back else w), hx + ox + (1.1 * R if back else w)
    cr.new_path()
    cr.move_to(x0, yl); cr.line_to(x0, ytop + rc); cr.curve_to(x0, ytop, x0, ytop, x0 + rc, ytop)
    cr.line_to(x1 - rc, ytop); cr.curve_to(x1, ytop, x1, ytop, x1, ytop + rc); cr.line_to(x1, yl); cr.close_path()
    cr.set_source_rgb(*HAIR); cr.fill()
    cr.restore()
    # the faded sides: bands that thin out
    cr.save(); cr.arc(hx, hy, R - 3 * s, 0, 2 * math.pi); cr.clip()
    nb = 9; bh = (0.55 if back else 0.46) * R / nb
    for i in range(nb):
        a_ = 0.88 * (1 - i / nb) ** 1.3
        y = yl + i * bh
        if back:
            cr.rectangle(hx - 1.2 * R, y, 2.4 * R, bh + 1)
        else:
            cr.rectangle(hx + ox - 1.2 * R, y, 0.62 * R, bh + 1); cr.rectangle(hx + ox + 0.58 * R, y, 0.62 * R, bh + 1)
        cr.set_source_rgba(*HAIR, a_); cr.fill()
    cr.restore()
    # outline of the top
    if back: x0, x1 = hx + ox - w, hx + ox + w
    cr.save()
    if back: cr.rectangle(0, 0, 0, 0); cr.clip(); cr.arc(hx, hy, R + 60 * s, 0, 2 * math.pi); cr.clip()
    cr.new_path(); cr.move_to(x0, hy - 0.62 * R if not back else yl); cr.line_to(x0, ytop + rc); cr.curve_to(x0, ytop, x0, ytop, x0 + rc, ytop)
    cr.line_to(x1 - rc, ytop); cr.curve_to(x1, ytop, x1, ytop, x1, ytop + rc); cr.line_to(x1, hy - 0.62 * R if not back else yl)
    cr.set_source_rgb(*INKC); cr.set_line_width(6 * s); cr.set_line_join(1); cr.stroke()
    cr.restore()
    if not back:
        sketch_line(cr, [(hx + ox - 0.60 * R, yl + 3 * s), (hx + ox + 0.60 * R, yl + 3 * s)], 5 * s, sid=38102, amp=0.05)
        cr.save(); cr.translate(hx + ox - 4 * s, ytop + 6 * s); cr.scale(s, s); cr.rotate(turn * 0.15)
        cr.move_to(0, 0); cr.curve_to(-14, -50, 44, -70, 40, -38)
        cr.curve_to(37, -18, 12, -22, 16, -40); cr.curve_to(19, -52, 30, -48, 28, -40)
        cr.set_source_rgb(*INKC); cr.set_line_width(6.5); cr.set_line_cap(1); cr.stroke(); cr.restore()
    cr.pop_group_to_source(); cr.paint_with_alpha(k)
    cr.restore()

def jerry_design(cr, x, y, s=1.0):
    """a tiny Jerry shaved into the back of the fade."""
    d = dict(O.DINO); d.update(x=0.0, s=1.0, smile=0.6, look=(-0.6, 0.2))
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.translate(0, -FLOOR_Y + 450)
    O.draw_dino(cr, d, 0.0)
    cr.restore()

# ================================================================ things
def flyer(cr, x, y, w, ang=0.0, sid=38200, full=True):
    """the paper flyer, centre (x, y), width w (height 1.3 w)."""
    h = 1.3 * w
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -w / 2, -h / 2, w / 2, h / 2, max(3, w * 0.012), sid=sid, fill=(0.98, 0.97, 0.90))
    if full:
        s = w / 600.0
        draw_text(cr, "FRESH FADES", 0, -h / 2 + 95 * s, int(76 * s), color=(200, 30, 30))
        # a barber pole
        barber_pole(cr, -150 * s, -h / 2 + 470 * s, 70 * s, 300 * s, 0.0, sid=sid + 5)
        draw_text(cr, "MARS'S ONLY", 70 * s, -h / 2 + 250 * s, int(46 * s))
        draw_text(cr, "BARBER", 70 * s, -h / 2 + 320 * s, int(60 * s))
        draw_text(cr, "WALK-INS", 80 * s, -h / 2 + 440 * s, int(42 * s), color=(40, 90, 170))
        draw_text(cr, "WELCOME", 80 * s, -h / 2 + 500 * s, int(42 * s), color=(40, 90, 170))
        draw_text(cr, "1 MILE  -->", 0, h / 2 - 90 * s, int(64 * s))
    else:
        for k in range(5):
            sketch_line(cr, [(-w * 0.35, -h * 0.35 + k * h * 0.15), (w * 0.35, -h * 0.35 + k * h * 0.15)], max(2, w * 0.02), sid=sid + 10 + k, amp=0.2)
    cr.restore()

def barber_pole(cr, x, y, r, h, t, sid=38300):
    """a spinning barber pole: glass cylinder centre x, from y-h/2 to y+h/2, radius r."""
    y0, y1 = y - h / 2, y + h / 2
    cr.save(); cr.rectangle(x - r, y0, 2 * r, h); cr.clip()
    cr.rectangle(x - r, y0, 2 * r, h); cr.set_source_rgb(0.98, 0.98, 0.97); cr.fill()
    pitch = r * 2.2
    off = (t * r * 2.4) % (2 * pitch)
    k = -2
    while y0 + k * pitch - off < y1 + 2 * pitch:
        yy = y0 + k * pitch - off
        col = (0.85, 0.15, 0.15) if k % 2 == 0 else (0.20, 0.35, 0.75)
        cr.move_to(x - r, yy); cr.line_to(x + r, yy - r * 1.2); cr.line_to(x + r, yy - r * 1.2 + pitch * 0.45); cr.line_to(x - r, yy + pitch * 0.45)
        cr.close_path(); cr.set_source_rgb(*col); cr.fill()
        k += 1
    cr.rectangle(x + r * 0.3, y0, r * 0.25, h); cr.set_source_rgba(1, 1, 1, 0.45); cr.fill()
    cr.restore()
    sk_rect(cr, x - r, y0, x + r, y1, max(3, r * 0.08), sid=sid, fill=None)
    for yy, d in ((y0, -1), (y1, 1)):
        sk_rect(cr, x - r * 1.25, yy - r * 0.18, x + r * 1.25, yy + r * 0.18, max(3, r * 0.07), sid=sid + 1 + (d > 0), fill=(0.75, 0.75, 0.78))
    sk_circ(cr, x, y0 - r * 0.6, r * 0.55, max(3, r * 0.07), sid=sid + 3, fill=(0.95, 0.95, 0.97))

def bottle(cr, x, y, s=1.0, ang=0.0, full=1.0, sid=38400, label=True):
    """the HAIR GROWTH bottle; (x, y) centre."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -55, -80, 55, 110, 5, sid=sid, fill=(0.55, 0.80, 0.55))
    if full > 0.02:
        cr.rectangle(-50, 105 - 180 * full, 100, 180 * full); cr.set_source_rgba(0.30, 0.60, 0.30, 0.6); cr.fill()
    sk_rect(cr, -22, -125, 22, -80, 4, sid=sid + 1, fill=(0.55, 0.80, 0.55))
    sk_rect(cr, -28, -150, 28, -122, 4, sid=sid + 2, fill=(0.2, 0.2, 0.25))
    if label:
        sk_rect(cr, -48, -40, 48, 70, 3, sid=sid + 3, fill=(0.98, 0.97, 0.92))
        draw_text(cr, "HAIR", 0, -10, 28)
        draw_text(cr, "GROWTH", 0, 22, 22)
        draw_text(cr, "1 DROP", 0, 52, 16, color=(200, 30, 30))
    cr.restore()

def clippers(cr, x, y, ang=0.0, s=1.0, on=False, t=0.0, sid=38500, trimmer=False):
    """hair clippers held at (x, y); blade end points along ang."""
    jit = 2.5 * math.sin(t * 90) if on else 0.0
    cr.save(); cr.translate(x + jit, y); cr.rotate(ang); cr.scale(s, s)
    L_ = 70 if trimmer else 120
    sk_rect(cr, -30, -26, L_, 26, 4, sid=sid, fill=(0.25, 0.25, 0.30) if not trimmer else (0.85, 0.85, 0.88))
    sk_rect(cr, L_, -32, L_ + 22, 32, 3, sid=sid + 1, fill=(0.80, 0.80, 0.84))
    for k in range(6):
        cr.move_to(L_ + 22, -28 + k * 11); cr.line_to(L_ + 32, -28 + k * 11)
    cr.set_source_rgb(*INKC); cr.set_line_width(3); cr.stroke()
    cr.restore()

ROB_BODY = (0.80, 0.82, 0.86)
def robot(cr, x, t, screen="eyes", look=(0.0, 0.0), arms=(), steam=0.0, shake=0.0, text="", lean=0.0, sid=38600):
    """the BARBER-BOT: one wheel, a tall body, a screen head. arms: list of (hand_xy, tool, ang, on)."""
    sx = x + shake * 8 * math.sin(t * 70)
    yb = FLOOR_Y
    cr.save(); cr.translate(sx, yb); cr.rotate(lean); cr.translate(-sx, -yb)
    sk_circ(cr, sx, yb - 70, 70, 6, sid=sid, fill=(0.3, 0.3, 0.35))
    sk_rect(cr, sx - 30, yb - 520, sx + 30, yb - 120, 5, sid=sid + 1, fill=(0.6, 0.6, 0.65))
    sk_rect(cr, sx - 170, yb - 1120, sx + 170, yb - 500, 7, sid=sid + 2, fill=ROB_BODY)
    sk_rect(cr, sx - 120, yb - 980, sx + 120, yb - 820, 4, sid=sid + 3, fill=(0.95, 0.95, 0.97))
    draw_text(cr, "BARBER", sx, yb - 930, 44, color=(200, 30, 30))
    draw_text(cr, "BOT", sx, yb - 872, 44, color=(40, 90, 170))
    for k in range(3):
        cr.arc(sx - 70 + 70 * k, yb - 700, 16, 0, 2 * math.pi)
        cr.set_source_rgb(*((0.9, 0.3, 0.3), (0.95, 0.85, 0.3), (0.4, 0.8, 0.4))[k]); cr.fill()
    sk_rect(cr, sx - 22, yb - 1180, sx + 22, yb - 1120, 4, sid=sid + 4, fill=(0.6, 0.6, 0.65))
    # head / screen
    hx, hy = sx, yb - 1340
    sk_rect(cr, hx - 200, hy - 160, hx + 200, hy + 160, 7, sid=sid + 5, fill=ROB_BODY)
    sk_rect(cr, hx - 165, hy - 125, hx + 165, hy + 125, 4, sid=sid + 6, fill=(0.10, 0.16, 0.14))
    G = (0.45, 1.0, 0.55)
    ex, ey = look[0] * 30, look[1] * 20
    cr.set_source_rgb(*G); cr.set_line_width(14); cr.set_line_cap(1)
    if screen == "eyes":
        for d in (-1, 1):
            cr.arc(hx + d * 70 + ex, hy - 10 + ey, 26, 0, 2 * math.pi); cr.fill()
    elif screen == "flat":
        for d in (-1, 1):
            cr.move_to(hx + d * 70 - 34 + ex, hy - 10 + ey); cr.line_to(hx + d * 70 + 34 + ex, hy - 10 + ey); cr.stroke()
    elif screen == "angry":
        for d in (-1, 1):
            cr.move_to(hx + d * 100 + ex, hy - 45 + ey); cr.line_to(hx + d * 45 + ex, hy - 10 + ey); cr.line_to(hx + d * 100 + ex, hy + 25 + ey); cr.stroke()
    elif screen == "wide":
        for d in (-1, 1):
            cr.arc(hx + d * 70 + ex, hy - 10 + ey, 40, 0, 2 * math.pi); cr.stroke()
            cr.arc(hx + d * 70 + ex, hy - 10 + ey, 12, 0, 2 * math.pi); cr.fill()
    elif screen == "text":
        lines = text.split("|")
        for i, ln in enumerate(lines):
            draw_text(cr, ln, hx, hy - 20 * (len(lines) - 1) + 50 * i - 8, 54 if len(ln) < 8 else 40, color=(115, 255, 140))
    # antenna
    sketch_line(cr, [(hx + 120, hy - 160), (hx + 150, hy - 250)], 5, sid=sid + 7, amp=0.2)
    cr.arc(hx + 150, hy - 262, 14, 0, 2 * math.pi); cr.set_source_rgb(0.95, 0.3, 0.3); cr.fill()
    cr.restore()
    # arms (drawn outside the lean for simplicity)
    shoulders = [(sx - 170, yb - 1060), (sx + 170, yb - 1060), (sx - 170, yb - 900), (sx + 170, yb - 900), (sx - 170, yb - 740), (sx + 170, yb - 740)]
    for i, a in enumerate(arms):
        (hx_, hy_), tool, ang, on = a
        shx, shy = shoulders[i % len(shoulders)]
        mx, my = (shx + hx_) / 2, (shy + hy_) / 2 + 60
        sketch_line(cr, [(shx, shy), (mx, my), (hx_, hy_)], 12, sid=sid + 20 + i, amp=0.15, color=(0.45, 0.45, 0.5))
        sk_circ(cr, shx, shy, 18, 4, sid=sid + 30 + i, fill=(0.6, 0.6, 0.65))
        if tool == "clip": clippers(cr, hx_, hy_, ang, 1.0, on, t, sid=sid + 40 + 3 * i)
        elif tool == "trim": clippers(cr, hx_, hy_, ang, 0.8, on, t, sid=sid + 40 + 3 * i, trimmer=True)
        elif tool == "duster":
            cr.save(); cr.translate(hx_, hy_); cr.rotate(ang)
            sk_rect(cr, -10, -12, 70, 12, 3, sid=sid + 60, fill=(0.6, 0.4, 0.25))
            sk_ell(cr, 115, 0, 55, 34, 3, sid=sid + 61, fill=(0.95, 0.92, 0.85))
            cr.restore()
        elif tool == "mirror":
            sketch_line(cr, [(hx_, hy_), (hx_, hy_ - 90)], 14, sid=sid + 62, amp=0.1, color=(0.3, 0.3, 0.35))
            sk_ell(cr, hx_, hy_ - 200, 95, 120, 6, sid=sid + 63, fill=(0.82, 0.92, 0.98))
            cr.arc(hx_ - 30, hy_ - 240, 30, 3.4, 4.6); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(8); cr.stroke()
        elif tool == "phone":
            sk_rect(cr, hx_ - 55, hy_ - 100, hx_ + 55, hy_ + 10, 4, sid=sid + 64, fill=(0.15, 0.15, 0.18))
        elif tool == "potato":
            E34.potato(cr, hx_, hy_ - 30, 55, ang=0.3, sid=38690)
        sk_circ(cr, hx_, hy_, 16, 4, sid=sid + 70 + i, fill=(0.6, 0.6, 0.65))
    if steam > 0.01:
        for k in range(3):
            q = ((t * 1.3 + k / 3) % 1.0)
            O.draw_smoke_puff(cr, sx - 120 + 120 * k + 40 * math.sin(t * 3 + k), yb - 1520 - 300 * q, 50 + 60 * q, alpha=0.7 * steam * (1 - q), dark=0.0)

def chair(cr, x, sid=38700):
    """the barber chair: chrome pedestal, red seat + back, footrest."""
    sk_ell(cr, x, FLOOR_Y - 10, 230, 30, 5, sid=sid, fill=(0.75, 0.75, 0.80))
    sk_rect(cr, x - 40, SEAT_Y + 60, x + 40, FLOOR_Y - 20, 5, sid=sid + 1, fill=(0.80, 0.80, 0.85))
    sk_rect(cr, x - 210, SEAT_Y - 470, x + 210, SEAT_Y - 10, 7, sid=sid + 2, fill=(0.70, 0.13, 0.13))       # back
    sk_rect(cr, x - 160, SEAT_Y - 560, x + 160, SEAT_Y - 470, 5, sid=sid + 3, fill=(0.70, 0.13, 0.13))      # headrest
    sk_rect(cr, x - 240, SEAT_Y - 20, x + 240, SEAT_Y + 70, 7, sid=sid + 4, fill=(0.72, 0.15, 0.15))        # seat
    for d in (-1, 1):
        sk_rect(cr, x + d * 240 - 40, SEAT_Y - 170, x + d * 240 + 40, SEAT_Y - 130, 4, sid=sid + 5 + (d > 0), fill=(0.80, 0.80, 0.85))
        sketch_line(cr, [(x + d * 240, SEAT_Y - 130), (x + d * 240, SEAT_Y - 20)], 8, sid=sid + 7 + (d > 0), amp=0.1, color=(0.6, 0.6, 0.65))
    sk_rect(cr, x - 150, FLOOR_Y - 140, x + 150, FLOOR_Y - 110, 4, sid=sid + 9, fill=(0.80, 0.80, 0.85))   # footrest
    sketch_line(cr, [(x, SEAT_Y + 70), (x, FLOOR_Y - 125)], 8, sid=sid + 10, amp=0.1, color=(0.6, 0.6, 0.65))

def cape(cr, p, t, hair_on=0.0):
    nx, ny = p["neck"]
    hx_, hy_ = p["hip"]
    pts = [(nx - 70, ny - 5), (nx + 70, ny - 5), (hx_ + 330, hy_ + 170), (hx_ - 330, hy_ + 170)]
    sk_poly(cr, pts, 6, sid=38750, fill=(0.62, 0.78, 0.92))
    for k in range(4):
        u = (k + 1) / 5
        sketch_line(cr, [(lerp(nx - 70, hx_ - 330, 1.0) * 0 + lerp(nx - 60, hx_ - 300, 1) * 0 + lerp(nx - 50 + 25 * k, hx_ - 280 + 140 * k, 0.35), lerp(ny, hy_ + 170, 0.35)),
                         (lerp(nx - 50 + 25 * k, hx_ - 280 + 140 * k, 1.0), hy_ + 160)], 3, sid=38751 + k, amp=0.3, alpha=0.5)
    sk_rect(cr, nx - 80, ny - 18, nx + 80, ny + 14, 4, sid=38756, fill=(0.95, 0.95, 0.97))
    if hair_on > 0.01:
        rr = random.Random(3750)
        for k in range(int(40 * hair_on)):
            x = rr.uniform(-1, 1); y = rr.uniform(0.05, 1)
            px = lerp(nx, hx_, y) + x * lerp(70, 330, y); py = lerp(ny, hy_ + 170, y)
            cr.arc(px, py, rr.uniform(6, 14), 0, 2 * math.pi); cr.set_source_rgb(*HAIR); cr.fill()

def chart(cr, x, y, sid=38800):
    sk_rect(cr, x - 330, y - 260, x + 330, y + 260, 6, sid=sid, fill=(0.97, 0.96, 0.92))
    draw_text(cr, "FADES", x, y - 200, 50, color=(200, 30, 30))
    for i, (nm, lv) in enumerate((("LOW", 0.75), ("MID", 0.55), ("HIGH", 0.35), ("SKIN", 0.15))):
        cx = x - 240 + 160 * i; cy = y - 20
        sk_circ(cr, cx, cy, 55, 4, sid=sid + 1 + i, fill=(0.98, 0.98, 0.98))
        cr.save(); cr.arc(cx, cy, 53, 0, 2 * math.pi); cr.clip()
        cr.rectangle(cx - 60, cy - 70, 120, 40); cr.set_source_rgb(*HAIR); cr.fill()
        for k in range(12):
            yy = cy - 30 + k * 6
            a = max(0.0, 1 - (k * 6) / (110 * lv))
            if a > 0:
                for d in (-1, 1):
                    cr.rectangle(cx + d * 40 - 10, yy, 20, 6); cr.set_source_rgba(*HAIR, a); cr.fill()
        cr.restore()
        draw_text(cr, nm, cx, cy + 105, 34)
    draw_text(cr, "$25", x, y + 210, 44)

def fresh_wall(cr, x, y, t, sid=38850):
    sk_rect(cr, x - 330, y - 300, x + 330, y + 300, 6, sid=sid, fill=(0.55, 0.40, 0.28))
    draw_text(cr, "FRESH CUTS", x, y - 240, 52, color=(250, 245, 230))
    # photo 1: an alien with a fade
    def ph(px, py, kind, s_):
        sk_rect(cr, px - 95, py - 110, px + 95, py + 110, 4, sid=sid + 1 + s_, fill=(0.98, 0.98, 0.96))
        sk_rect(cr, px - 80, py - 95, px + 80, py + 60, 3, sid=sid + 4 + s_, fill=(0.85, 0.90, 0.95))
        cr.save(); cr.rectangle(px - 80, py - 95, 160, 155); cr.clip()
        if kind == "alien":
            sk_ell(cr, px, py, 55, 60, 3, sid=sid + 7, fill=E36.GREEN)
            cr.rectangle(px - 55, py - 62, 110, 26); cr.set_source_rgb(*HAIR); cr.fill()
            for d in (-1, 1):
                cr.save(); cr.translate(px + d * 24, py + 4); cr.rotate(d * 0.5); cr.scale(18, 10); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
                cr.set_source_rgb(0.05, 0.05, 0.05); cr.fill()
        elif kind == "rover":
            sk_rect(cr, px - 60, py - 10, px + 60, py + 40, 3, sid=sid + 8, fill=(0.85, 0.85, 0.85))
            cr.rectangle(px - 60, py - 30, 120, 20); cr.set_source_rgb(*HAIR); cr.fill()
            for d in (-1, 1): sk_circ(cr, px + d * 40, py + 50, 14, 3, sid=sid + 9, fill=(0.3, 0.3, 0.3))
        elif kind == "him":
            sk_circ(cr, px, py + 10, 52, 3, sid=sid + 10, fill=(0.98, 0.98, 0.98))
            fade_hair(cr, px, py + 10, 1.0, s=0.44)
            for d in (-1, 1):
                cr.arc(px + d * 18, py + 14, 7, 0, 2 * math.pi); cr.set_source_rgb(0.05, 0.05, 0.05); cr.fill()
        cr.restore()
    ph(x - 170, y - 40, "alien", 0)
    ph(x + 170, y - 40, "rover", 1)
    if t >= T_PIN1: ph(x, y + 170, "him", 2)

def photo_fly(cr, t):
    if not (T_PIN0 <= t < T_PIN1): return
    u = smooth(ramp(t, T_PIN0, T_PIN1))
    px, py = lerp(RB2 - 200, WALL_X, u), lerp(FLOOR_Y - 1300, FLOOR_Y - 1760 + 170, u) - 200 * math.sin(math.pi * u)
    cr.save(); cr.translate(px, py); cr.rotate(1.5 * (1 - u))
    sk_rect(cr, -95, -110, 95, 110, 4, sid=38870, fill=(0.98, 0.98, 0.96)); cr.restore()

# ================================================================ worlds
def draw_inside(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    a, b = vx0 - 200, vx1 + 200
    cr.rectangle(a, CEIL - 3000, b - a, 3000); cr.set_source_rgb(0.85, 0.86, 0.88); cr.fill()
    cr.rectangle(a, CEIL, b - a, FLOOR_Y - CEIL); cr.set_source_rgb(0.93, 0.90, 0.80); cr.fill()
    # curved dome ribs
    for k in range(-8, 9):
        x = INT + k * 520
        if a - 100 < x < b + 100:
            sketch_line(cr, [(x, CEIL), (x, FLOOR_Y)], 4, sid=38900 + (k % 7), alpha=0.25)
    cr.rectangle(a, CEIL - 40, b - a, 40); cr.set_source_rgb(0.70, 0.71, 0.75); cr.fill()
    sketch_line(cr, [(a, CEIL), (b, CEIL)], 6, sid=38910, amp=0.3)
    cr.rectangle(a, FLOOR_Y - 260, b - a, 260); cr.set_source_rgb(0.60, 0.80, 0.78); cr.fill()      # wainscot
    sketch_line(cr, [(a, FLOOR_Y - 260), (b, FLOOR_Y - 260)], 5, sid=38911, amp=0.3)
    # checker floor
    cr.rectangle(a, FLOOR_Y, b - a, 2000); cr.set_source_rgb(0.97, 0.97, 0.95); cr.fill()
    tile = 150
    for r in range(8):
        y = FLOOR_Y + r * tile
        i0 = int((a - INT) // tile) - 1
        for i in range(i0, i0 + int((b - a) / tile) + 3):
            if (i + r) % 2 == 0:
                cr.rectangle(INT + i * tile, y, tile, tile)
    cr.set_source_rgb(0.18, 0.18, 0.20); cr.fill()
    sketch_line(cr, [(a, FLOOR_Y), (b, FLOOR_Y)], 6, sid=38912, amp=0.3)
    # the door (left) + helmet hook
    dx = INT - 1500
    sk_rect(cr, dx - 220, FLOOR_Y - 780, dx + 220, FLOOR_Y, 6, sid=38920, fill=(0.65, 0.66, 0.70))
    sk_circ(cr, dx, FLOOR_Y - 560, 90, 5, sid=38921, fill=(0.85, 0.55, 0.40))
    hkx = INT - 1060
    sketch_line(cr, [(hkx, FLOOR_Y - 1080), (hkx, FLOOR_Y - 1000), (hkx + 30, FLOOR_Y - 990)], 7, sid=38922, amp=0.1)
    if CUT_IN - FR <= t < CUT_EXIT - FR:
        helmet(cr, hkx, FLOOR_Y - 820, 175, sid=33000)
    chart(cr, CHART_X, FLOOR_Y - 1450)
    fresh_wall(cr, WALL_X, FLOOR_Y - 1760, t)
    # a big round window (right)
    wx = CH + 1400
    sk_circ(cr, wx, FLOOR_Y - 1350, 260, 7, sid=38930, fill=(0.88, 0.58, 0.42))
    cr.save(); cr.arc(wx, FLOOR_Y - 1350, 255, 0, 2 * math.pi); cr.clip()
    cr.rectangle(wx - 300, FLOOR_Y - 1300, 600, 400); cr.set_source_rgb(0.75, 0.43, 0.28); cr.fill()
    cr.restore()
    sketch_line(cr, [(wx - 255, FLOOR_Y - 1350), (wx + 255, FLOOR_Y - 1350)], 5, sid=38931, amp=0.1)
    # little OPEN sign + AIR ON gauge
    sk_rect(cr, INT - 1250, FLOOR_Y - 1180, INT - 1050 + 20, FLOOR_Y - 1090, 4, sid=38932, fill=(0.2, 0.2, 0.25))
    draw_text(cr, "AIR: ON", INT - 1140, FLOOR_Y - 1135, 34, color=(115, 255, 140))
    chair(cr, CH)
    # the clippings pile
    h = pile_h(t)
    if h > 2:
        rr = random.Random(3790)
        for k in range(26):
            x = CH - 900 + k * 72 + rr.uniform(-20, 20)
            hh = 0.45 * h * (1 - abs((x - CH) / 1000) ** 2) * rr.uniform(0.7, 1.1)
            if hh > 4: sk_ell(cr, x, FLOOR_Y + 20, 70, hh, 3, sid=38940 + k % 9, fill=HAIR)
    # the bottle on the floor
    if t >= T_TOSS + 0.45 and not seated(t):
        bottle(cr, HX_I - 380, FLOOR_Y - 45, 0.6, ang=1.57, full=0.0, label=True, sid=38410)
    elif seated(t) and t >= T_TOSS:
        bottle(cr, CH - 1250, FLOOR_Y - 45, 0.6, ang=1.57, full=0.0, sid=38410)

def pile_h(t):
    if t < T_CUT1: return 0.0
    return 260 * smooth(ramp(t, T_CUT1, T_POOF + 0.3)) + 20

def draw_shop_ext(cr, t, hair_burst=0.0):
    a, b = E34.mars_sky_ground(cr, EXT, seed=37)
    HOR = E34.HOR
    sk_poly(cr, [(EXT - 7000, HOR), (EXT - 4500, HOR - 260), (EXT - 2500, HOR - 140), (EXT + 1500, HOR - 300), (EXT + 4000, HOR - 120),
                 (EXT + 7500, HOR)], 5, sid=37010, fill=(0.80, 0.52, 0.38))
    cr.rectangle(a, HOR, b - a, FLOOR_Y - HOR + 1); cr.set_source_rgb(0.80, 0.46, 0.30); cr.fill()
    cr.rectangle(a, FLOOR_Y, b - a, 1600); cr.set_source_rgb(0.72, 0.38, 0.24); cr.fill()
    rr = random.Random(371)
    for k in range(30):
        x = EXT - 5200 + k * 400 + rr.uniform(-80, 80); y = FLOOR_Y + rr.uniform(80, 500)
        if a < x < b:
            sk_poly(cr, [(x - 70, y), (x - 40, y - 50), (x + 30, y - 60), (x + 80, y)], 4, sid=34740 + k % 9, fill=(0.56, 0.30, 0.20))
    # the dome
    pts = [(SHOP_X + 1150 * math.cos(math.pi * i / 30), FLOOR_Y - 1000 * math.sin(math.pi * i / 30)) for i in range(31)]
    sk_poly(cr, pts, 8, sid=37020, fill=(0.90, 0.90, 0.92))
    for k in (-2, -1, 1, 2):
        xx = SHOP_X + k * 420
        hh = 1000 * math.sqrt(max(0, 1 - (k * 420 / 1150) ** 2))
        sketch_line(cr, [(xx, FLOOR_Y), (xx, FLOOR_Y - hh)], 4, sid=37021 + k, alpha=0.35)
    # door
    sk_rect(cr, SHOP_X - 190, FLOOR_Y - 620, SHOP_X + 190, FLOOR_Y, 6, sid=37030, fill=(0.35, 0.36, 0.40))
    sk_rect(cr, SHOP_X - 150, FLOOR_Y - 470, SHOP_X + 150, FLOOR_Y - 330, 4, sid=37031, fill=(0.97, 0.96, 0.92))
    draw_text(cr, "WALK-INS", SHOP_X, FLOOR_Y - 430, 34, color=(40, 90, 170))
    draw_text(cr, "WELCOME", SHOP_X, FLOOR_Y - 375, 34, color=(40, 90, 170))
    for d in (-1, 1):
        sk_circ(cr, SHOP_X + d * 640, FLOOR_Y - 520, 130, 6, sid=37032 + (d > 0), fill=(0.95, 0.85, 0.55))
    # sign
    sk_rect(cr, SHOP_X - 360, FLOOR_Y - 900, SHOP_X + 360, FLOOR_Y - 700, 6, sid=37035, fill=(0.97, 0.96, 0.92))
    draw_text(cr, "FADES", SHOP_X, FLOOR_Y - 800, 110, color=(200, 30, 30))
    # the giant barber pole
    tilt = 0.18 * smooth(ramp(t, CUT_OUT1 + 0.4, CUT_OUT1 + 0.8)) if t >= CUT_OUT1 else 0.0
    cr.save(); cr.translate(POLE_X, FLOOR_Y); cr.rotate(-tilt); cr.translate(-POLE_X, -FLOOR_Y)
    sk_rect(cr, POLE_X - 20, FLOOR_Y - 260, POLE_X + 20, FLOOR_Y, 5, sid=37040, fill=(0.6, 0.6, 0.65))
    barber_pole(cr, POLE_X, FLOOR_Y - 900, 130, 1200, t, sid=37041)
    cr.restore()
    # the far sign
    x = SHOP_X + 1750
    for d in (-200, 200):
        sketch_line(cr, [(x + d, FLOOR_Y), (x + d, FLOOR_Y - 520)], 9, sid=37050 + (d > 0), amp=0.2, color=(0.5, 0.5, 0.55))
    sk_rect(cr, x - 320, FLOOR_Y - 860, x + 320, FLOOR_Y - 500, 6, sid=37052, fill=(0.95, 0.95, 0.93))
    draw_text(cr, "LAST BARBER", x, FLOOR_Y - 780, 54)
    draw_text(cr, "FOR", x, FLOOR_Y - 700, 40)
    draw_text(cr, "140,000,000 MILES", x, FLOOR_Y - 600, 44, color=(200, 40, 40))
    sketch_line(cr, [(a, FLOOR_Y), (b, FLOOR_Y)], 6, sid=34770, amp=0.3)
    # hair left on the ground after the sneeze
    if t >= T_ACHOO:
        rr2 = random.Random(3760)
        for k in range(16):
            x = REX_E - 1300 + k * 170 + rr2.uniform(-40, 40)
            sk_ell(cr, x, FLOOR_Y + 10 + rr2.uniform(0, 160), rr2.uniform(50, 110), rr2.uniform(20, 45), 3, sid=38960 + k % 9, fill=HAIR)

def hair_burst(cr, t):
    """hair bursting out of the door and the windows."""
    if CUT_OUT1 - FR <= t < CUT_OUT1 + 1.6:
        u = smooth(ramp(t, CUT_OUT1 + 0.1, CUT_OUT1 + 0.7))
        afro(cr, SHOP_X, FLOOR_Y - 300, 120 + 380 * u, sid=38010)
        for d in (-1, 1):
            afro(cr, SHOP_X + d * 640 + d * 120 * u, FLOOR_Y - 520, 80 + 260 * u, sid=38011 + (d > 0))
        afro(cr, SHOP_X, FLOOR_Y - 1000, 60 + 300 * u, sid=38013)
    if CUT_OUT2 - FR <= t < CUT_IN2:
        afro(cr, SHOP_X, FLOOR_Y - 300, 420, sid=38010)
        for d in (-1, 1): afro(cr, SHOP_X + d * 700, FLOOR_Y - 520, 300, sid=38011 + (d > 0))
        # the snowblower stream: clumps arcing out of the door onto Jerry
        rr = random.Random(int(t * 30))
        for k in range(26):
            q = ((t - CUT_OUT2) * 1.8 + k / 26) % 1.0
            x = lerp(SHOP_X - 250, REX_E - 50, q) + rr.uniform(-60, 60)
            y = FLOOR_Y - 400 - 1100 * math.sin(math.pi * q) + q * 300 + rr.uniform(-60, 60)
            sk_circ(cr, x, y, 60 + 30 * math.sin(k), 3, sid=38020 + k % 7, fill=HAIR)
    if CUT_OUT3 - FR <= t < CUT_IN3:
        afro(cr, SHOP_X, FLOOR_Y - 300, 300, sid=38010)

def jerry_mound(cr, t):
    """the hair mound over Jerry (its head + helmet poke out); the sneeze blows it off."""
    if t < CUT_OUT2 + 0.3 or t >= T_ACHOO + 0.6: return
    if t < CUT_IN2: k = smooth(ramp(t, CUT_OUT2 + 0.3, CUT_IN2 - 0.1))
    else: k = 1.0
    if t >= T_INHALE and t < T_ACHOO: k *= 1 + 0.12 * ramp(t, T_INHALE, T_ACHOO)
    if t >= T_ACHOO:
        u = ramp(t, T_ACHOO, T_ACHOO + 0.6, "linear")
        rr = random.Random(3770)
        for j in range(18):
            a = rr.uniform(math.pi * 1.05, math.pi * 1.95); sp = rr.uniform(900, 2200)
            x = REX_E - 150 + math.cos(a) * sp * u; y = FLOOR_Y - 500 + math.sin(a) * sp * u + 1800 * u * u
            sk_circ(cr, x, y, 70 * (1 - 0.4 * u), 3, sid=38030 + j % 7, fill=HAIR)
        return
    W, H = 900 * k, 760 * k
    afro_hump(cr, REX_E - 120, W, H)

def afro_hump(cr, x, W, H):
    if W < 5: return
    pts = []
    for i in range(41):
        a = math.pi * i / 40
        bump = 1 + 0.05 * math.sin(a * 22)
        pts.append((x + W * bump * math.cos(a), FLOOR_Y + 20 - H * bump * math.sin(a)))
    sk_poly(cr, pts, 6, sid=38050, fill=HAIR)

# ================================================================ Jerry
def rex(t):
    st = dict(O.DINO); st.update(s=RS, look=(0.8, 0.5), smile=0.5, lid=0.0, mouth=0.0, arms=0.0, walk=0.0)
    X, lift, pitch, face = REX_A, 0.0, 0.0, 1
    if t < CUT_RIDE - FR:
        if t >= T_SLAP + 0.1: st["look"] = (1.0, 0.3); st["smile"] = 0.3
        return X, lift, pitch, face, st
    if t < CUT_EXT - FR:
        st["look"] = (1.0, 0.0)
        u = max(0.0, t - T_BOLT)
        X = REX_A - 200 + 700 * u + 900 * u * u
        if t >= T_BOLT:
            st["walk"] = u * 16.0; pitch = 0.10 + 0.05 * math.sin(u * 16); lift = 40 * abs(math.sin(u * 8)); st["mouth"] = 0.2
        return X, lift, pitch, face, st
    if t < CUT_IN - FR:
        u = ramp(t, CUT_EXT, T_STOPE)
        X = lerp(REX_E - 1600, REX_E, 1 - (1 - u) ** 2)
        st["walk"] = 0.0 if u > 0.55 else (t - CUT_EXT) * 16
        pitch = 0.22 * math.sin(math.pi * u); st["look"] = (1.0, -0.2)
        return X, lift, pitch, face, st
    X = REX_E
    if CUT_OUT1 - FR <= t < CUT_CHAIR:
        k = smooth(ramp(t, CUT_OUT1 + 0.25, CUT_OUT1 + 0.5))
        X = REX_E - 220 * k; lift = 120 * math.sin(math.pi * ramp(t, CUT_OUT1 + 0.25, CUT_OUT1 + 0.7))
        st.update(look=(1.0, -0.3), pupil=0.5, worry=0.7, smile=0.0, sweat=1.0 if k > 0.5 else 0.0)
    if CUT_OUT2 - FR <= t < CUT_IN2:
        X = REX_E - 220
        st.update(look=(1.0, -0.6), pupil=0.6, worry=0.6, smile=0.0)
        if t >= CUT_OUT2 + 0.9: st.update(look=(0.2, 0.3), lid=0.45, worry=0.0)
    if CUT_OUT3 - FR <= t < CUT_IN3:
        X = REX_E - 220
        st.update(look=(0.2, -0.5), lid=0.5, smile=0.0)
        if t < T_ACHOO:
            q = ramp(t, T_INHALE, T_ACHOO)
            pitch = -0.12 * q; st["mouth"] = 0.5 * q; st["lid"] = 0.5 + 0.4 * q
        else:
            q = ramp(t, T_ACHOO, T_ACHOO + 0.35)
            pitch = 0.25 * math.sin(math.pi * q); st["mouth"] = 0.8 * (1 - q); st["eyes"] = "closed" if q < 0.6 else "normal"
            st["lid"] = 0.2
    if t >= CUT_EXIT - FR:
        X = REX_E - 220
        st.update(look=(1.0, 0.4), smile=0.5)
        if T_SNIFF <= t < T_DEV0:
            k = smooth(ramp(t, T_SNIFF, T_SNIFF + 0.3)); pitch = 0.20 * k; X = REX_E - 220 + 150 * k
        if T_DEV0 <= t < T_DEV1 + 0.3:
            st.update(look=(1.0, -0.4), pupil=0.6, worry=0.5, smile=0.0)
        if t >= T_DEV1 + 0.3:
            st.update(look=(1.0, 0.3), smile=0.3)
    return X, lift, pitch, face, st

def seat(t):
    X, lift, pitch, face, st = rex(t)
    x, y = rex_world(X, lift, pitch, face, 215, 615)
    return (x, y - O._walkbob(st))

def rex_head_c(t):
    X, lift, pitch, face, st = rex(t)
    x, y = rex_world(X, lift, pitch, face, -235, 930)
    return x, y - O._walkbob(st)

def outside(t):
    return (t < CUT_IN - FR or CUT_OUT1 - FR <= t < CUT_CHAIR - FR or CUT_OUT2 - FR <= t < CUT_IN2 - FR
            or CUT_OUT3 - FR <= t < CUT_IN3 - FR or t >= CUT_EXIT - FR)

def draw_rex(cr, t):
    if not outside(t) or CUT_FLYER - FR <= t < CUT_RIDE - FR: return
    X, lift, pitch, face, st = rex(t)
    blink = 0.0
    for b in (1.0, 6.9, 21.0, 26.9, 45.0, 50.0, 55.0):
        if b <= t < b + 0.16: blink = math.sin(math.pi * (t - b) / 0.16)
    sw = st.pop("sweat", 0.0)
    cr.save(); cr.translate(0, -lift)
    O.draw_trex(cr, X, st, t, face=face, pitch=pitch, blink=blink)
    cr.restore()
    x, y = rex_world(X, lift, pitch, face, 215, 600)
    E32.draw_saddle(cr, x, y + 10 - O._walkbob(st), pitch * face + 0.08 * face, 1.0, sid=33510, stirrups=False)
    tx, ty = rex_world(X, lift, pitch, face, *E34.TAG_LH)
    E34.name_tag(cr, tx, ty - O._walkbob(st), 1.1, ang=(-0.12 + pitch * face) * (1 if face == -1 else -1), sid=36010)
    jerry_mound(cr, t)
    hx, hy = rex_head_c(t)
    helmet(cr, hx, hy, 300, sid=33020)
    if sw > 0.5:
        for k in range(2):
            q = ((t * 1.6 + k * 0.5) % 1.0)
            cr.save(); cr.translate(hx - 120 + 240 * k, hy - 120 + 120 * q); cr.scale(14, 22)
            cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(0.55, 0.8, 1.0, 1 - q); cr.fill()

# ================================================================ Jezero leftovers
def jezero_props(cr, t):
    E36.dish(cr, E36.DISH_X, 1.25)
    E36.magnifier(cr, E36.GLASS_REST[0] + 60, E36.GLASS_REST[1] - 50, 80, ang=3.1)
    E36.strip(cr, E36.STRIP_REST[0], E36.STRIP_REST[1], 700, circ=1.0, wow=1.0, s=0.42, ang=1.5)
    E36.nil_sign(cr, E36.SIGN_X, FLOOR_Y + 30, 0.0)
    cr.save(); cr.translate(ROV_J, 0); cr.scale(-1, 1); cr.translate(-ROV_J, 0)
    E34.draw_rover(cr, ROV_J, t, moving=False, arm=0.0, tag=False, dusty=0.7)
    cr.restore()

# ================================================================ the robot's state
def robot_state(t):
    """returns (x, kwargs) or None."""
    if t < CUT_IN - FR or outside(t) or CUT_CURL - FR <= t < CUT_MED - FR or CUT_LABEL - FR <= t < CUT_POUR - FR: return None
    if CUT_BACK - FR <= t < CUT_SMILE - FR: return None
    if not seated(t) and t < CUT_PAY - FR:
        x = lerp(INT + 1300, RB1, smooth(ramp(t, T_ROBIN0, T_ROBIN1)))
        kw = dict(screen="eyes", look=(-1.0, 0.2), arms=[])
        hx, hy = HX_I + 540 - 540, FLOOR_Y - 840
        rest = [((x - 230, FLOOR_Y - 760), "none", 0, False), ((x + 230, FLOOR_Y - 760), "clip", -1.6, False)]
        arms = list(rest)
        if T_CHARTPT <= t < T_REV:
            k = smooth(ramp(t, T_CHARTPT, T_CHARTPT + 0.3))
            arms[0] = ((lerp(x - 230, CHART_X + 360, k), lerp(FLOOR_Y - 760, FLOOR_Y - 1450, k)), "none", 0, False)
            kw["look"] = (-1.0, -0.6)
            if t >= T_HEPT + 0.2: kw["look"] = (-1.0, 0.3)
        if t >= T_REV:
            k = smooth(ramp(t, T_REV, T_REV + 0.3))
            on = T_REV + 0.1 <= t < T_SCAN0
            arms[1] = ((lerp(x + 230, x - 80, k), lerp(FLOOR_Y - 760, FLOOR_Y - 1080, k)), "clip", lerp(-1.6, 3.4, k), on)
        if T_SCAN0 <= t:
            kw["look"] = (-1.0, 0.6)
        if T_COUNT <= t < CUT_MED:
            kw["screen"] = "text"; kw["text"] = "HAIR|COUNT: 1"
        if t >= CUT_MED - FR:
            kw["screen"] = "flat"; kw["look"] = (0.0, 0.0)
            if t >= T_PULL + 0.6: kw["look"] = (-1.0, 0.4)
            if T_POUR0 <= t < T_FOOMP: kw["screen"] = "wide"; kw["look"] = (-1.0, -0.2)
        if t >= T_FOOMP:
            k = smooth(ramp(t, T_FOOMP, T_FOOMP + 0.25))
            x = lerp(x, INT + 1250, k)
            kw["screen"] = "wide"; kw["look"] = (-1.0, -0.5); kw["lean"] = 0.12 * k
            arms = [((x - 200, FLOOR_Y - 1300), "none", 0, False), ((x + 200, FLOOR_Y - 1300), "clip", -1.6, False)]
        kw["arms"] = arms
        return x, kw
    if seated(t):
        x = RB2
        kw = dict(screen="angry", look=(-1.0, 0.3), arms=[])
        p = PCACHE.get("p")
        hx, hy = (CH, SEAT_Y - 520) if p is None else p["head"]
        if t < T_ARMS0:
            kw["arms"] = [((x - 230, FLOOR_Y - 760), "none", 0, False), ((x + 230, FLOOR_Y - 760), "clip", -1.6, False)]
            return x, kw
        if t < T_STOP:
            n = 6
            ku = smooth(ramp(t, T_ARMS0, T_ARMS1))
            R = fro_R(t); cy = hy - 0.62 * R + 0.25 * HR
            sp = 0.0
            if t >= T_FRENZY0: sp = 6 + 10 * ramp(t, T_FRENZY0, T_POOF)
            arms = []
            for i in range(n):
                base = -0.2 - 0.5 * i
                wig = 0.35 * math.sin(t * (2 + sp) + i * 1.7)
                if T_CUT1 <= t < T_FRENZY0:
                    wig = 0.25 * math.sin((t - T_CUT1) * 4 + i)
                a = base + wig
                rr_ = max(R * 0.95, 260)
                tx, ty = hx + rr_ * math.cos(a), cy + rr_ * math.sin(a)
                ty = max(ty, CEIL + 100)
                tx = min(tx, x + 60)
                rest = ((x + (-1) ** i * 250, FLOOR_Y - 700 - 120 * i), "clip", -1.6, False)
                hx_ = lerp(rest[0][0], tx, ku); hy_ = lerp(rest[0][1], ty, ku)
                arms.append(((hx_, hy_), "clip", a + math.pi, ku > 0.9 and t >= T_CUT1 - 0.1))
            kw["arms"] = arms
            if t >= T_FRENZY0 + 2.5:
                kw["steam"] = ramp(t, T_FRENZY0 + 2.5, T_FRENZY0 + 3.2); kw["shake"] = ramp(t, T_FRENZY0 + 2.5, T_POOF)
            return x, kw
        # the line-up and the finish
        kw["screen"] = "angry"
        tr = ((hx + 30, hy - 0.30 * HR - 40), "trim", 3.6, False)
        if T_LINE0 <= t < T_TIK + 0.2:
            k = smooth(ramp(t, T_LINE0, T_LINE0 + 0.5))
            trem = 6 * math.sin(t * 50) * (1 - ramp(t, T_STEADY, T_STEADY + 0.2)) if t < T_STEADY + 0.2 else 0
            jolt = 0.0
            if CUT_IN3 - FR <= t < T_SLIDE + 0.5: jolt = 25 * math.exp(-(t - CUT_IN3) * 6) * math.sin((t - CUT_IN3) * 60)
            tx = lerp(x - 250, hx + 160, k) + trem + jolt
            ty = lerp(FLOOR_Y - 900, hy - 0.30 * HR - 30, k) + trem * 0.5
            if t >= T_TIK - 0.1: tx -= 60 * ramp(t, T_TIK - 0.1, T_TIK)
            kw["arms"] = [((tx, ty), "trim", 3.3, t >= T_LINE0 + 0.5 and not (T_SLIDE - 0.3 <= t < T_STEADY)), ((x + 230, FLOOR_Y - 760), "none", 0, False)]
            kw["screen"] = "wide" if CUT_IN3 - FR <= t < T_STEADY else "angry"
            return x, kw
        if t < T_DUST:
            kw["arms"] = [((hx + 260, hy - 60), "trim", 3.3, False), ((x + 230, FLOOR_Y - 760), "none", 0, False)]
            kw["screen"] = "flat"
            return x, kw
        if t < T_CAPEOFF:
            ph = (t - T_DUST) * 18
            kw["arms"] = [((hx + 150 + 30 * math.sin(ph), hy + 150 + 30 * math.cos(ph)), "duster", 3.5, False), ((x + 230, FLOOR_Y - 760), "none", 0, False)]
            kw["screen"] = "eyes"; kw["look"] = (-1.0, 0.5)
            return x, kw
        if t < T_HMIRROR:
            kw["screen"] = "eyes"; kw["look"] = (-1.0, 0.3)
            kw["arms"] = [((x - 230, FLOOR_Y - 760), "none", 0, False), ((x + 230, FLOOR_Y - 760), "none", 0, False)]
            if T_CAPEOFF <= t < T_SPIN1:
                kw["arms"][0] = ((x - 300, FLOOR_Y - 600 - 100 * math.sin(math.pi * ramp(t, T_CAPEOFF, T_SPIN1))), "none", 0, False)
            return x, kw
        if t < T_PHOTO:
            k = smooth(ramp(t, T_HMIRROR, T_HMIRROR + 0.3))
            kw["screen"] = "eyes"; kw["look"] = (-1.0, 0.3)
            kw["arms"] = [((lerp(x - 230, hx + 210, k), lerp(FLOOR_Y - 760, hy + 180, k)), "mirror", 0, False), ((x + 230, FLOOR_Y - 760), "none", 0, False)]
            return x, kw
        kw["screen"] = "eyes"; kw["look"] = (-1.0, 0.0)
        kw["arms"] = [((x - 250, FLOOR_Y - 1250), "phone", 0, False), ((x + 230, FLOOR_Y - 760), "none", 0, False)]
        if t >= T_PIN0: kw["arms"][0] = ((x - 260, FLOOR_Y - 900), "none", 0, False)
        return x, kw
    # paying (standing again next to the chair)
    x = RB1
    kw = dict(screen="text", text="$25", look=(-1.0, 0.3))
    kw["arms"] = [((x - 230, FLOOR_Y - 760), "none", 0, False), ((x + 230, FLOOR_Y - 760), "none", 0, False)]
    if t >= T_TAKE:
        k = smooth(ramp(t, T_TAKE - 0.3, T_TAKE))
        kw["arms"][0] = ((lerp(x - 230, x - 200, k), lerp(FLOOR_Y - 760, FLOOR_Y - 1000, k)), "potato", 0, False)
        kw["screen"] = "flat"
    if t >= T_OK: kw["screen"] = "text"; kw["text"] = "...OK"
    return x, kw

PCACHE = {}

# ================================================================ clumps flying off
def clumps(cr, t, p):
    if not (T_CUT1 <= t < T_STOP + 0.6): return
    hx, hy = p["head"]
    evts = []
    for tc in (T_CUT1, T_CUT2):
        evts.append((tc, 0))
    tt = T_FRENZY0; i = 0
    while tt < T_POOF:
        evts.append((tt, i)); i += 1
        tt += max(0.035, 0.22 - 0.05 * (tt - T_FRENZY0))
    for (t0, i) in evts:
        d = t - t0
        if 0 <= d < 1.1:
            rr = random.Random(int(t0 * 1000))
            R = fro_R(t0); cy = hy - 0.62 * R + 0.25 * HR
            a = rr.uniform(-math.pi * 0.95, -math.pi * 0.05)
            x0, y0 = hx + R * 0.9 * math.cos(a), cy + R * 0.9 * math.sin(a)
            vx = rr.uniform(-700, 700)
            y = y0 + 300 * d + 2600 * d * d
            if y > FLOOR_Y + 40: continue
            sk_circ(cr, x0 + vx * d, y, rr.uniform(40, 80), 3, sid=38070 + i % 7, fill=HAIR)

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("chair", lknee=(470, 1225), lfoot=(475, 1360), rknee=(610, 1225), rfoot=(605, 1360), lelb=(470, 990), lhand=(500, 1130),
   relb=(610, 990), rhand=(580, 1130), nowalk=1.0, feet_lag=0.6)
P_("chair_arms", lknee=(470, 1225), lfoot=(475, 1360), rknee=(610, 1225), rfoot=(605, 1360), lelb=(450, 1000), lhand=(420, 1110),
   relb=(630, 1000), rhand=(660, 1110), nowalk=1.0, feet_lag=0.6)
P_("point_chart", lelb=(420, 860), lhand=(300, 780), lhand_t="point", relb=(620, 960), rhand=(630, 1060))
P_("bottle_read", lelb=(470, 960), lhand=(470, 1080), relb=(650, 900), rhand=(620, 780), rhand_t="grip")
P_("pour", lelb=(470, 960), lhand=(470, 1080), relb=(660, 640), rhand=(590, 470), rhand_t="grip", rhand_front=1.0)
P_("give", lelb=(470, 960), lhand=(470, 1080), relb=(680, 900), rhand=(790, 860), rhand_t="grip")
P_("helmet_hold", lelb=(450, 980), lhand=(500, 1080), relb=(630, 980), rhand=(580, 1080), lhand_t="grip", rhand_t="grip")
P_("flyer_hold", lelb=(450, 900), lhand=(470, 800), relb=(630, 900), rhand=(610, 800), lhand_t="grip", rhand_t="grip")

# ================================================================ scene (him)
deadpan_pull = E35.deadpan_pull

S = M.Scene(start_body="stand", start_face="deadpan", x0=JZ - 540)
S.auto_blinks = True
S.floor = False
S.card("hellllpppppp", "give it a fade", "0", t0=0.3)
CAM_A = cam(JZ - 300, 0.50, fs=1660)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A

# ---------------------------------------------------------------- A: Jezero
S.read_card(T_READ, react="deadpan", lines=1)
S.sfx(T_FLY0, "wind", 0.05, dur=0.9); S.sfx(T_FLY0 + 0.1, "flip", 0.04)
S.sfx(T_SLAP, "splat", 0.06); S.sfx(T_SLAP, "tap", 0.05)
S.set(T_SLAP + 0.03, "stand", "dead_stare", dur=0.08, ease="snap", look=(0.0, 0.0), lean=-0.05, lid=0.1)
S.set(T_SLAP + 0.3, "flyer_hold", "dead_stare", dur=0.3, look=(0.0, 0.0), lean=0.0, lid=0.35)

# insert: the flyer
S.cut(CUT_FLYER - FR, cam=(JZ, FLOOR_Y - 600, 1.0))
S.set(CUT_FLYER - FR, "flyer_hold", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.35)
S.sfx(CUT_FLYER + 0.1, "flip", 0.04)

# the ride
S.cut(CUT_RIDE - FR, cam=cam(REX_A, 0.42, fs=1680), x=JZ - 540)
S.set(CUT_RIDE - FR, "ride", "deadpan", dur=0.0, turn=0.9, look=(1.0, 0.0))
S.sfx(T_BOLT, E32.ROAR_WAV, 0.08); S.sfx(T_BOLT + 0.1, "whoosh", 0.08)
S.set(T_BOLT + 0.05, "ride", "deadpan", dur=0.12, ease="snap", turn=0.9, look=(1.0, 0.0), lean=-0.2, curl_up=1.0)
S.set(T_BOLT + 0.5, "ride", "dead_stare", dur=0.3, turn=0.9, look=(1.0, 0.0), lean=-0.05)
for k in range(5): S.sfx(T_BOLT + 0.2 + 0.3 * k, "thud", 0.07)
S.sfx(CUT_EXT - 0.7, "wind", 0.08, dur=1.2)

# ---------------------------------------------------------------- B: the barbershop
CAM_E = cam(SHOP_X - 900, 0.30, fs=1700)
S.cut(CUT_EXT - FR, cam=CAM_E, x=JZ - 540)
S.set(CUT_EXT - FR, "ride", "deadpan", dur=0.0, turn=0.9, look=(1.0, 0.0), lean=-0.05)
S.sfx(CUT_EXT + 0.1, "skid", 0.12, dur=0.7)
S.set(CUT_EXT + 0.4, "ride", "dead_stare", dur=0.15, turn=0.9, look=(1.0, 0.0), lean=0.25)
S.set(T_STOPE, "ride", "dead_stare", dur=0.4, turn=0.7, look=(1.0, -0.3), lid=0.2)
S.camera(T_STOPE - 0.3, *cam(SHOP_X - 850, 0.29, fs=1710), 1.0)

# ---------------------------------------------------------------- C: inside
CAM_I = cam(INT - 200, 0.50, fs=1690)
S.cut(CUT_IN - FR, cam=CAM_I, x=HX_I - 540)
S.set(CUT_IN - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.0))
S.sfx(T_ROBIN0, "whine", 0.02, dur=0.6); S.sfx(T_ROBIN1, "boop", 0.04); S.sfx(T_ROBIN1 + 0.12, "boop", 0.04)
S.set(T_CHARTPT + 0.2, "stand", "dead_stare", dur=0.3, turn=-0.5, look=(-1.0, -0.6), lid=0.3)
S.set(T_HEPT, "point_chart", "dead_stare", dur=0.35, turn=-0.5, look=(-1.0, -0.5), lid=0.35)
S.sfx(T_HEPT + 0.3, "tap", 0.04)
S.set(T_REV - 0.1, "stand", "dead_stare", dur=0.3, turn=0.5, look=(1.0, -0.3), lid=0.35)
S.sfx(T_REV + 0.1, BUZZ_WAV, 0.05)
S.sfx(T_SCAN0, E36.SCAN_WAV, 0.04)
S.sfx(T_COUNT, "boop", 0.04)
S.set(T_SCAN0 + 0.2, "stand", "dead_stare", dur=0.3, turn=0.3, look=(0.6, -1.0), lid=0.3)
S.camera(CUT_IN, *cam(INT - 150, 0.54, fs=1680), 2.5)

# close: the one curl
S.cut(CUT_CURL - FR, cam=(HX_I, FLOOR_Y - 900, 1.25))
S.set(CUT_CURL - FR, "stand", "dead_stare", dur=0.0, turn=0.0, look=(0.0, -1.0), lid=0.3)
S.sfx(T_HOVER, BUZZ_WAV, 0.05); S.sfx(T_SPUT, "slide_down", 0.025, dur=0.4)
S.sfx(T_BOING, "boing", 0.04)

# two-shot: he solves it
CAM_M = cam(INT - 200, 0.58, fs=1660)
S.cut(CUT_MED - FR, cam=CAM_M)
S.set(CUT_MED - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.x = HX_I - 540
deadpan_pull(S, T_PULL, "bottle", lambda cr, x, y, s, t, p: bottle_drawer(cr, t, p), (0, 0), held=True)
S.set(T_READB, "bottle_read", "dead_stare", dur=0.35, turn=0.3, look=(0.6, -0.7), lid=0.3)

# insert: the label
S.cut(CUT_LABEL - FR, cam=(HX_I, FLOOR_Y - 900, 1.0))
S.set(CUT_LABEL - FR, "bottle_read", "dead_stare", dur=0.0, turn=0.3, look=(0.6, -0.7), lid=0.3)

# pour the whole thing
S.cut(CUT_POUR - FR, cam=CAM_M)
S.set(CUT_POUR - FR, "bottle_read", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.set(T_POUR0 - 0.05, "pour", "dead_stare", dur=0.25, look=(0.0, 0.0), lid=0.5)
for k in range(4): S.sfx(T_POUR0 + 0.1 + 0.2 * k, "blub", 0.05)
S.set(T_TOSS, "stand", "dead_stare", dur=0.25, look=(0.0, 0.0), lid=0.45)
S.sfx(T_TOSS + 0.45, "clack", 0.05)
S.set(T_TWITCH, "stand", "dead_stare", dur=0.1, ease="snap", look=(0.0, -1.0), lid=0.3, curl=0.4)
S.set(T_TWITCH + 0.15, "stand", "dead_stare", dur=0.1, look=(0.0, -1.0), lid=0.3, curl=-0.2)
S.sfx(T_TWITCH, "boing", 0.025)
S.sfx(T_RUMBLE, "kaboom", 0.08, dur=1.0); S.shake(T_RUMBLE, 0.9, 4)
hb = T_RUMBLE; gap = 0.42
while hb < T_FOOMP - 0.1:
    S.sfx(hb, "thud", 0.07); S.sfx(hb + 0.12, "thud", 0.045); hb += gap; gap = max(0.22, gap * 0.8)
S.set(T_RUMBLE + 0.2, "stand", "dead_stare", dur=0.5, look=(0.0, -1.0), lid=0.1, eyescale=1.06, curl=0.0)
S.camera(T_RUMBLE, *cam(INT - 300, 0.66, fs=1650), T_FOOMP - T_RUMBLE, "linear")
S.sfx(T_FOOMP, "poof", 0.3); S.sfx(T_FOOMP, "kaboom", 0.25, dur=1.6); S.shake(T_FOOMP, 0.7, 16)
S.set(T_FOOMP + 0.02, "stand", "dead_stare", dur=0.06, ease="snap", look=(0.0, 0.0), lid=0.1, eyescale=1.1)
S.set(T_FOOMP + 0.6, "stand", "dead_stare", dur=0.4, look=(0.0, 0.0), lid=0.45)
S.cut(T_FOOMP - FR, cam=cam(HX_I + 250, 0.36, fs=1710))
S.blink(19.9)

# outside: hair bursts out
S.cut(CUT_OUT1 - FR, cam=cam(SHOP_X - 900, 0.27, fs=1720))
S.sfx(CUT_OUT1 + 0.1, "poof", 0.15); S.sfx(CUT_OUT1 + 0.3, E32.ROAR_WAV, 0.04)

# ---------------------------------------------------------------- D: the chair
CAM_C = cam(CH + 250, 0.34, fs=1720)
S.cut(CUT_CHAIR - FR, cam=CAM_C, x=CH - 540)
S.set(CUT_CHAIR - FR, "chair", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.45)
S.sfx(T_CAPE, "whoosh", 0.06, dur=0.3); S.sfx(T_CAPE + 0.1, "flip", 0.05)
for i in range(6): S.sfx(T_ARMS0 + 0.08 * i, "clack", 0.03)
S.sfx(T_ARMS1, BUZZ_WAV, 0.06)
S.sfx(T_CUT1, BUZZ_WAV, 0.06); S.sfx(T_CUT1 + 0.3, "thud", 0.05)
S.sfx(T_CUT2, BUZZ_WAV, 0.06); S.sfx(T_CUT2 + 0.3, "thud", 0.05)
tb = T_FRENZY0
while tb < T_POOF:
    S.sfx(tb, BUZZ_WAV, 0.05); tb += 0.9
S.camera(T_FRENZY0, *cam(CH + 250, 0.40, fs=1700), CUT_OUT2 - T_FRENZY0, "linear")

# outside: the snowblower
S.cut(CUT_OUT2 - FR, cam=cam(SHOP_X - 1100, 0.30, fs=1720))
S.sfx(CUT_OUT2, "wind", 0.06, dur=1.4); S.sfx(CUT_OUT2 + 0.1, BUZZ_WAV, 0.03)

# inside: faster, then stop
S.cut(CUT_IN2 - FR, cam=cam(CH + 200, 0.44, fs=1700), x=CH - 540)
S.set(CUT_IN2 - FR, "chair", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.45)
tb = CUT_IN2
while tb < T_POOF:
    S.sfx(tb, BUZZ_WAV, 0.06); tb += 0.5
S.sfx(T_FRENZY0 + 2.6, "whine", 0.02, dur=1.6)
S.sfx(T_POOF, "poof", 0.12)
S.camera(CUT_IN2, *cam(CH + 160, 0.52, fs=1680), T_STOP - CUT_IN2, "linear")
S.set(T_STOP + 0.1, "chair", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.4)
S.cut(T_STOP - FR, cam=cam(CH + 120, 0.72, fs=1600))
hb = T_LINE0 + 0.3; gap = 0.5
while hb < CUT_OUT3:
    S.sfx(hb, "thud", 0.06); S.sfx(hb + 0.12, "thud", 0.04); hb += gap
S.sfx(T_LINE0 + 0.5, BUZZ_WAV, 0.02)
S.set(T_LINE0 + 0.4, "chair", "dead_stare", dur=0.4, look=(0.5, -0.7), lid=0.3)

# outside: the sneeze
S.cut(CUT_OUT3 - FR, cam=cam(REX_E - 100, 0.36, fs=1700))
S.sfx(T_INHALE, SNEEZE_WAV, 0.14)
S.sfx(T_ACHOO, "poof", 0.15); S.shake(T_ACHOO, 0.4, 14)

# inside: near miss
S.cut(CUT_IN3 - FR, cam=cam(CH + 120, 0.80, fs=1580))
S.set(CUT_IN3 - FR, "chair", "dead_stare", dur=0.0, look=(0.5, -0.7), lid=0.3)
S.shake(CUT_IN3, 0.3, 10)
S.set(T_SLIDE, "chair", "dead_stare", dur=0.5, look=(1.0, -0.9), lid=0.15, eyescale=1.06, twitch=1.0)
S.sfx(T_SLIDE + 0.2, "thud", 0.07); S.sfx(T_SLIDE + 0.32, "thud", 0.05)
S.set(T_STEADY + 0.1, "chair", "dead_stare", dur=0.3, look=(1.0, -0.9), lid=0.3, twitch=0.0)
S.sfx(T_TIK, "tick", 0.08)
S.set(T_TIK + 0.2, "chair", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.4)
S.sfx(T_BLOW, "whoosh", 0.04, dur=0.3)
S.sfx(T_DUST, "pat", 0.04); S.sfx(T_DUST + 0.2, "pat", 0.04)
S.sfx(T_CAPEOFF, "flip", 0.07); S.sfx(T_CAPEOFF, "whoosh", 0.06)
S.cut(T_BLOW - FR, cam=cam(CH + 200, 0.52, fs=1670))
S.set(T_BLOW - FR, "chair", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(T_SPIN0, "whoosh", 0.08, dur=0.6); S.sfx(T_SPIN0 + 0.1, "squeak", 0.03)
S.sfx(T_SPIN1 + 0.05, "ding", 0.05)
S.set(T_CHECKL, "chair", "dead_stare", dur=0.35, turn=-0.6, look=(-1.0, 0.0), lid=0.3)
S.set(T_CHECKR, "chair", "dead_stare", dur=0.4, turn=0.6, look=(1.0, 0.0), lid=0.3)
S.set(T_CHECK0, "chair", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.camera(T_SPIN1, *cam(CH + 120, 0.64, fs=1620), 2.0)

# insert: the back
S.cut(CUT_BACK - FR, cam=(CH, SEAT_Y - 520, 1.3))
S.sfx(CUT_BACK + 0.1, "ding", 0.03)

# the smile + the photo
S.cut(CUT_SMILE - FR, cam=cam(CH + 60, 0.62, fs=1630))
S.set(CUT_SMILE - FR, "chair", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.35)
S.set(T_SMILE0, "chair", "deadpan", dur=T_SMILE1 - T_SMILE0, look=(0.0, 0.0), lid=0.25, smile=0.55, brow=0.3)
S.sfx(T_PHOTO, "clack", 0.05); S.flash(T_PHOTO, 0.4)
S.sfx(T_PIN1, "tap", 0.06)
S.camera(T_PHOTO - 0.1, *cam(CH - 150, 0.46, fs=1680), 0.8)
S.set(T_PHOTO + 0.1, "chair", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.6), lid=0.25, smile=0.45, brow=0.2)

# ---------------------------------------------------------------- E: the bill
S.cut(CUT_PAY - FR, cam=cam(INT - 150, 0.50, fs=1670), x=HX_I - 540)
S.set(CUT_PAY - FR, "stand", "dead_stare", dur=0.0, turn=0.5, look=(1.0, -0.4), lid=0.35)
S.sfx(T_BILL, "boop", 0.04)
deadpan_pull(S, T_PULLP, "potato", lambda cr, x, y, s, t, p: potato_drawer(cr, t, p), (0, 0), held=True)
S.set(T_GIVE - 0.2, "give", "dead_stare", dur=0.35, turn=0.5, look=(1.0, -0.4), lid=0.4)
S.set(T_TAKE + 0.1, "stand", "dead_stare", dur=0.3, turn=0.5, look=(1.0, -0.6), lid=0.4)
S.sfx(T_OK, "boop", 0.04)

# ---------------------------------------------------------------- F: outside, the dust devil
CAM_X = cam(HX_E - 350, 0.40, fs=1690)
S.cut(CUT_EXIT - FR, cam=CAM_X, x=SHOP_X - 540)
S.set(CUT_EXIT - FR, "helmet_hold", "deadpan", dur=0.0, look=(-1.0, 0.0), turn=-0.5, smile=0.45, lid=0.25)
S.walk_to(CUT_EXIT, HX_E - 540, dur=T_WALK1 - CUT_EXIT)
S.set(T_WALK1, "helmet_hold", "deadpan", dur=0.3, look=(0.0, 0.0), turn=0.0, smile=0.45, lid=0.25)
S.sfx(T_DEV0 - 0.2, "wind", 0.10, dur=1.8); S.sfx(T_STRIP, "whoosh", 0.10, dur=0.6)
S.set(T_DEV0 + 0.2, "helmet_hold", "dead_stare", dur=0.2, look=(-1.0, 0.0), turn=-0.6, smile=0.2, lid=0.1, eyescale=1.06)
S.set(T_DEV1 - 0.1, "helmet_hold", "dead_stare", dur=0.3, look=(0.0, -1.0), turn=0.0, smile=0.0, lid=0.2)
S.sfx(T_CURLUP, "boing", 0.04)
S.set(T_CURLUP, "helmet_hold", "dead_stare", dur=0.08, ease="snap", look=(0.0, -1.0), lid=0.2, curl_up=1.0)
S.set(T_LOOKUS, "helmet_hold", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.45, curl_up=0.0)
S.camera(CUT_EXIT, *cam(HX_E - 250, 0.46, fs=1675), 1.0)

# ---------------------------------------------------------------- the ask (outside the barbershop)
S.cut(CUT_ASK - FR, cam=cam(HX_E - 200, 0.48, fs=1665), x=HX_E - 540)
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.x = HX_E - 540
S.the_ask(T_ASK, hold=HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HX_E - 150, 0.53, fs=1655), 5.0)
T_END = S.t
S.blink(5.0, 13.1, 24.9, 37.9, 44.8, 50.0)

# camera follow during the ride
_ck = []
t_ = T_BOLT
while t_ < CUT_EXT - FR:
    X, lift, pitch, face, st = rex(t_)
    _ck.append((t_, cam(X + 350, 0.42, fs=1680), 0.1, "linear")); t_ += 0.1
S.camkeys += _ck
S.camkeys.sort(key=lambda k: k[0])

# ---------------------------------------------------------------- held things
def bottle_drawer(cr, t, p):
    if t >= T_TOSS: return
    hx, hy = p["rhand"]
    if CUT_LABEL - FR <= t < CUT_POUR - FR: return
    if T_POUR0 - 0.1 <= t:
        u = ramp(t, T_POUR0 - 0.1, T_POUR0 + 0.15)
        full = 1 - ramp(t, T_POUR0, T_POUR1, "linear")
        bottle(cr, hx, hy - 40 - 70 * u, 0.9, ang=lerp(0.0, math.pi * 0.92, u), full=full, sid=38400)
        if T_POUR0 + 0.1 <= t < T_POUR1:
            hd = p["head"]
            sketch_line(cr, [(hx + 10, hy + 70), (hd[0] + 5, hd[1] - HR - 10)], 14, sid=38420, amp=0.3, color=(0.35, 0.65, 0.35))
            for k in range(3):
                q = ((t * 3 + k / 3) % 1.0)
                cr.arc(hd[0] - 80 + 80 * k, hd[1] - HR + 40 * q, 10, 0, 2 * math.pi); cr.set_source_rgba(0.35, 0.65, 0.35, 1 - q); cr.fill()
        return
    bottle(cr, hx, hy - 40, 0.9, ang=0.0, sid=38400)

def potato_drawer(cr, t, p):
    if t >= T_TAKE - 0.05: return
    hx, hy = p["rhand"]
    E34.potato(cr, hx + 10, hy - 50, 60, ang=0.3, sid=38680)

def toss_bottle(cr, t):
    if not (T_TOSS <= t < T_TOSS + 0.45): return
    u = ramp(t, T_TOSS, T_TOSS + 0.45, "linear")
    bottle(cr, lerp(HX_I + 120, HX_I - 380, u), lerp(FLOOR_Y - 1000, FLOOR_Y - 45, u * u) - 400 * math.sin(math.pi * u), 0.6,
           ang=u * 7, full=0.0, sid=38410)

# ---------------------------------------------------------------- hooks
RIDING = ((CUT_RIDE - FR, CUT_IN - FR),)
def riding(t): return any(a <= t < b for a, b in RIDING)

def spin_turn(t):
    if T_SPIN0 <= t < T_SPIN1:
        u = ramp(t, T_SPIN0, T_SPIN1, "linear")
        return u
    return None

def hook_main(t, p):
    if riding(t):
        sx, sy = seat(t)
        hx, hy = p["hip"]
        dx, dy = sx - hx, sy - 30 - hy
        for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
    if seated(t):
        hx, hy = p["hip"]
        dx, dy = CH - hx, SEAT_Y - 30 - hy
        for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
        u = spin_turn(t)
        if u is not None:
            a = 2 * math.pi * u
            p["turn"] = 1.4 * math.sin(a)
            p["back"] = 1.0 if math.cos(a) < -0.2 else 0.0
            sq = abs(math.cos(a))
            for k in ("lelb", "lhand", "relb", "rhand", "lknee", "lfoot", "rknee", "rfoot"):
                p[k] = (CH + (p[k][0] - CH) * max(0.35, sq), p[k][1])
        if has_fro(t) or has_fade(t):
            p["hair"] = "bald"
    if CUT_FLYER - FR <= t < CUT_RIDE - FR or CUT_LABEL - FR <= t < CUT_POUR - FR or CUT_BACK - FR <= t < CUT_SMILE - FR:
        p["show"] = 0.0
    if not seated(t) and (has_fro(t) or has_fade(t)):
        p["hair"] = "bald"
    if CUT_CURL - FR <= t < CUT_MED - FR and t >= T_BOING:
        p["curl"] = 0.5 * math.sin((t - T_BOING) * 22) * math.exp(-(t - T_BOING) * 4)
    PCACHE["p"] = dict(p)
    return p
S.hook(hook_main)

# ---------------------------------------------------------------- draw
def insert_flyer(cr, t):
    k = smooth(ramp(t, CUT_FLYER, CUT_FLYER + 0.2))
    x, y = JZ, FLOOR_Y - 560 + 40 * (1 - k)
    flyer(cr, x, y, 560, ang=-0.03)
    for d in (-1, 1):
        C.draw_hand(cr, (x + d * 300, y + 120), (x + d * 420, y + 260), "grip", d, sid=455 + (d > 0))

def insert_label(cr, t):
    k = smooth(ramp(t, CUT_LABEL, CUT_LABEL + 0.2))
    x, y = HX_I, FLOOR_Y - 880
    bottle(cr, x, y + 40 * (1 - k), 3.2, label=False, sid=38430)
    sk_rect(cr, x - 150, y - 130, x + 150, y + 220, 4, sid=38431, fill=(0.98, 0.97, 0.92))
    draw_text(cr, "HAIR", x, y - 70, 70)
    draw_text(cr, "GROWTH", x, y + 10, 56)
    draw_text(cr, "USE", x, y + 90, 46, color=(200, 30, 30))
    draw_text(cr, "1 DROP", x, y + 160, 62, color=(200, 30, 30))
    C.draw_hand(cr, (x + 210, y + 120), (x + 330, y + 260), "grip", 1, sid=457)

def insert_back(cr, t):
    """the back of his head in the hand mirror."""
    x, y = CH, SEAT_Y - 520
    cr.rectangle(x - 2000, y - 2000, 4000, 4000); cr.set_source_rgb(0.93, 0.90, 0.80); cr.fill()
    sk_ell(cr, x, y, 470, 560, 10, sid=38980, fill=(0.82, 0.92, 0.98))
    cr.save(); cr.translate(x, y - 20); cr.scale(2.6, 2.6)
    sketch_line(cr, [(0, HR), (0, HR + 120)], 9, sid=38981, amp=0.3)
    C.sketch_circle(cr, 0, 0, HR, 8, sid=3, fill=(0.98, 0.98, 0.97))
    fade_hair(cr, 0, 0, 1.0, back=True)
    jerry_design(cr, -10, -0.50 * HR, 0.085)
    cr.restore()
    cr.arc(x - 200, y - 260, 120, 3.4, 4.5); cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(14); cr.stroke()
    sketch_line(cr, [(x, y + 560), (x, y + 900)], 30, sid=38982, amp=0.1, color=(0.3, 0.3, 0.35))
    if t >= CUT_BACK + 0.4:
        L.burst_lines(cr, x + 380, y - 440, ramp(t, CUT_BACK + 0.4, CUT_BACK + 0.8), r0=30, r1=80, n=6, sid=24)

def props_back(cr, t, p, ly):
    if ly != "back": return
    if t < CUT_EXT - FR:
        if t < CUT_RIDE - FR and not (CUT_FLYER - FR <= t): jezero_props(cr, t)
        draw_rex(cr, t); return
    if outside(t):
        if CUT_OUT1 - FR <= t < CUT_IN3 - FR: hair_burst(cr, t)
        draw_rex(cr, t); return
    rs = robot_state(t)
    if rs:
        x, kw = rs
        if not seated(t) or t < T_FOOMP or True:
            pass
S.prop(props_back)

def world(cr, t):
    if t < CUT_EXT - FR:
        if CUT_FLYER - FR <= t < CUT_RIDE - FR:
            vx0, vy0, vx1, vy1 = O._visible(cr)
            cr.rectangle(vx0 - 50, vy0 - 50, vx1 - vx0 + 100, vy1 - vy0 + 100); cr.set_source_rgb(0.80, 0.52, 0.36); cr.fill()
            return
        E36.draw_jezero(cr, 60.0); return
    if outside(t):
        draw_shop_ext(cr, t); return
    if CUT_LABEL - FR <= t < CUT_POUR - FR:
        vx0, vy0, vx1, vy1 = O._visible(cr)
        cr.rectangle(vx0 - 50, vy0 - 50, vx1 - vx0 + 100, vy1 - vy0 + 100); cr.set_source_rgb(0.93, 0.90, 0.80); cr.fill()
        return
    draw_inside(cr, t)
S.background(world)

def draw_my_helmet(cr, t, p):
    if p.get("show", 1.0) < 0.5: return
    if CUT_IN - FR <= t < CUT_EXIT - FR: return
    hx, hy = p["head"]
    if CUT_EXIT - FR <= t < CUT_ASK - FR:
        lh, rh = p["lhand"], p["rhand"]
        helmet(cr, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 - 60, 175, sid=33000)
        return
    helmet(cr, hx + 6, hy - 10, 175, sid=33000)

def props_front(cr, t, p, ly):
    if ly != "front": return
    # his hair
    if p.get("show", 1.0) > 0.5:
        hx, hy = p["head"]
        if has_fade(t) and not (cape_on(t) and False):
            if p.get("back", 0.0) > 0.5: fade_hair(cr, hx, hy, fade_k(t), back=True)
            else: fade_hair(cr, hx, hy, fade_k(t), turn=p.get("turn", 0.0))
    # inside: the robot in front of the scene props
    if not outside(t) and p.get("show", 1.0) > 0.5 or (CUT_CURL - FR <= t < CUT_MED - FR):
        pass
    if seated(t) and cape_on(t):
        cape(cr, p, t, hair_on=ramp(t, T_CUT1, T_POOF))
    if has_fro(t) and p.get("show", 1.0) > 0.5 and not outside(t):
        draw_afro_on(cr, p, t)
    rs = robot_state(t)
    if rs:
        x, kw = rs
        robot(cr, x, t, **kw)
    if seated(t): clumps(cr, t, p)
    if T_POOF <= t < T_POOF + 0.7 and seated(t):
        q = ramp(t, T_POOF, T_POOF + 0.7)
        hx, hy = p["head"]
        for j in range(7):
            a = 2 * math.pi * j / 7
            O.draw_smoke_puff(cr, hx + math.cos(a) * 180 * (0.5 + q), hy - 60 + math.sin(a) * 150 * (0.5 + q), 160, alpha=0.95 * (1 - q), dark=0.6)
    if T_CAPEOFF <= t < T_CAPEOFF + 0.6:
        q = ramp(t, T_CAPEOFF, T_CAPEOFF + 0.6)
        for j in range(5):
            O.draw_smoke_puff(cr, CH - 300 + 150 * j, SEAT_Y + 50 - 200 * q, 90 + 80 * q, alpha=0.7 * (1 - q), dark=0.55)
        cr.save(); cr.translate(CH + 500 * q, SEAT_Y - 200 * q); cr.rotate(1.2 * q)
        sk_poly(cr, [(-150, -200), (150, -200), (330, 200), (-330, 200)], 5, sid=38750, fill=(0.62, 0.78, 0.92))
        cr.restore()
    if CUT_CURL - FR <= t < CUT_MED - FR:
        # the clippers hover over the single curl
        hx, hy = p["head"]
        k = smooth(ramp(t, T_HOVER - 0.2, T_HOVER + 0.2))
        on = T_HOVER <= t < T_SPUT + 0.3
        clippers(cr, lerp(hx + 700, hx + 150, k), hy - HR - 90 + (20 * ramp(t, T_SPUT, T_SPUT + 0.4)), 3.3, 1.6, on, t)
        sketch_line(cr, [(lerp(hx + 700, hx + 150, k) + 60, hy - HR - 110), (hx + 900, hy - HR - 400)], 18, sid=38990, amp=0.1, color=(0.45, 0.45, 0.5))
        if T_COUNT <= t:
            pass
    if T_SCAN0 <= t < T_SCAN1 and not outside(t):
        hx, hy = p["head"]
        rs2 = robot_state(t)
        if rs2:
            x = rs2[0]
            u = ramp(t, T_SCAN0, T_SCAN1, "linear")
            yy = lerp(hy - HR - 40, hy - HR * 0.2, 0.5 + 0.5 * math.sin(u * 6.28 * 1.5))
            cr.move_to(x - 120, FLOOR_Y - 1340); cr.line_to(hx - HR - 20, yy); cr.line_to(hx + HR + 20, yy); cr.close_path()
            cr.set_source_rgba(0.5, 1.0, 0.55, 0.25); cr.fill()
            cr.rectangle(hx - HR - 20, yy - 5, 2 * HR + 40, 10); cr.set_source_rgba(0.4, 1.0, 0.45, 0.8); cr.fill()
    if T_SPIN1 <= t < T_SPIN1 + 0.45 and p.get('show', 1.0) > 0.5:
        hx, hy = p['head']
        L.burst_lines(cr, hx, hy - 40, ramp(t, T_SPIN1, T_SPIN1 + 0.45), r0=200, r1=300, n=10, sid=25)
    toss_bottle(cr, t)
    photo_fly(cr, t)
    if CUT_FLYER - FR <= t < CUT_RIDE - FR: insert_flyer(cr, t)
    if CUT_LABEL - FR <= t < CUT_POUR - FR: insert_label(cr, t)
    if CUT_BACK - FR <= t < CUT_SMILE - FR: insert_back(cr, t)
    # the flyer on the wind -> on his helmet -> in his hands
    if T_FLY0 <= t < CUT_FLYER - FR:
        hx, hy = p["head"]
        if t < T_SLAP:
            u = ramp(t, T_FLY0, T_SLAP, "linear")
            flyer(cr, lerp(JZ - 1300, hx, u), lerp(FLOOR_Y - 700, hy, u) - 200 * math.sin(math.pi * u), 220, ang=6 * u, full=False)
        elif t < T_SLAP + 0.3:
            flyer(cr, hx + 10, hy + 10, 230, ang=0.05, full=False)
        else:
            lh, rh = p["lhand"], p["rhand"]
            flyer(cr, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 + 60, 200, ang=0.0, full=False)
    draw_my_helmet(cr, t, p)
    # the ride: dust devil + wipe
    if CUT_RIDE - FR <= t < CUT_EXT - FR:
        if t >= CUT_EXT - 1.1: E35.draw_dust_devil(cr, t, DD)
        if t >= CUT_EXT - 0.35:
            vx0, vy0, vx1, vy1 = O._visible(cr)
            cr.rectangle(vx0 - 100, vy0 - 100, vx1 - vx0 + 200, vy1 - vy0 + 200)
            cr.set_source_rgba(0.80, 0.55, 0.40, ramp(t, CUT_EXT - 0.35, CUT_EXT - 0.05)); cr.fill()
    if CUT_EXT - FR <= t < CUT_EXT + 0.5:
        k = 1 - ramp(t, CUT_EXT, CUT_EXT + 0.5)
        for j in range(6):
            O.draw_smoke_puff(cr, REX_E - 1700 + 200 * math.sin(j), FLOOR_Y - 300 - 300 * j, 400, alpha=0.9 * k, dark=0.15)
    # the final dust devil
    if T_DEV0 <= t < T_DEV1:
        u = ramp(t, T_DEV0, T_DEV1, "linear")
        E35.draw_dust_devil(cr, t, lerp(HX_E - 1600, HX_E + 1900, u))
    if T_STRIP <= t < T_STRIP + 1.2:
        q = ramp(t, T_STRIP, T_STRIP + 1.2, "linear")
        hx, hy = p["head"]
        rr = random.Random(3800)
        for j in range(14):
            a = rr.uniform(0, 6.28) + q * 9
            rad = 60 + 500 * q
            sk_circ(cr, hx + 900 * q + rad * math.cos(a), hy - 150 - 1600 * q * q + rad * 0.4 * math.sin(a), 26 * (1 - 0.5 * q), 2,
                    sid=38075 + j % 5, fill=HAIR)
S.prop(props_front)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END)
    else:
        S.render("day037.mp4")

"""Day 56: TikTok @parrothaircut: "He gets a blond wig". See BEATS.md.
FLORIDA beach (day 55, the gator in the cap): he reads the card, rolls his eyes up to his one curl, runs out right. CUT: the
wig shop SNATCHED WIGS (door bell). Tiny blond bob from the wall: perched, the curl pokes out. Tossed. A BEEHIVE from his hip:
three heads tall, it sways, it crashes. A spotlight: THE ONE under a glass dome. He wears it - long flowing blond hair. The
poster says BLONDES HAVE MORE FUN; he isn't. A box fan from his hip: LOW = slow-mo shampoo-ad flow, a tiny smile. MED, HIGH,
HURRICANE: every wig flies, the poster tears, the door bangs open, he's blown off his feet toward the door gripping his wig.
The fan blows up. Every wig rains down on him: one GIANT blond MEGA-WIG. The torn poster: MORE FUN. A real smile. The broken
fan's last puff lifts the mega-wig off and out the door (snatched); his curl springs back. The ask in the shop.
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
_POSES0 = dict(L.POSES)
_spec = importlib.util.spec_from_file_location("ep055_episode", os.path.join(HERE, "..", "ep055", "episode.py"))
E55 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E55)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E55.cam
back_out = E55.back_out
deadpan_pull = E55.deadpan_pull
HEAD_R = 118

def P_(name, **kw): L.POSES[name] = kw
P_("clamp", lelb=(398, 720), lhand=(450, 548), relb=(682, 720), rhand=(630, 548), lhand_t="grip", rhand_t="grip")
P_("hold_up", lelb=(430, 640), lhand=(470, 470), relb=(650, 640), rhand=(610, 470), lhand_t="grip", rhand_t="grip")
P_("press", relb=(650, 1000), rhand=(760, 1120), rhand_t="mitt")
P_("arms_in", lelb=(492, 930), lhand=(498, 1060), relb=(588, 930), rhand=(582, 1060))

# ================================================================ places
FL_AX = E55.G_BEACH + 1080.0          # where day 55 left him (the Florida beach ask spot)
TF55 = E55.T_END                      # Florida frozen as on day 55
WX = 340000000.0                      # SNATCHED WIGS (the shop)
DOOR_X = WX - 1750.0
POSTER_X = WX - 1150.0
PED_X = WX - 660.0                    # the pedestal with THE ONE
TRY_X = WX + 300.0                    # where he tries the wall wigs
ONE_X = WX - 430.0                    # where he stands for THE ONE + the fan
FAN_X = ONE_X + 360.0
DRIFT_X = WX - 1230.0                 # where the hurricane drags him to (near the door)
BEE_FLOOR_X = TRY_X + 620.0           # the fallen beehive
BOB_FLOOR_X = TRY_X - 380.0           # the tossed bob
DOME_FLOOR_X = ONE_X + 170.0
COLS = [WX + 20 + 240 * j for j in range(5)]
BOARDS = [FLOOR_Y - 330, FLOOR_Y - 650, FLOOR_Y - 970]
BOB_SLOT = (1, 2)                     # (row, col) of the small blond bob

# ================================================================ timeline
T_READ = 0.3
T_CURL = 2.0
T_LR = 2.9; RUN0 = 3.1; RUN_D = 0.8
CUT_SHOP = 3.95; SKID_D = 0.75
T_WALL = 5.2
T_REACH = 5.9; T_GRAB = 6.25
CUT_BOB = 6.6
D1 = 0.4                                  # extra hold on the tiny bob
T_TOSS = 8.2 + D1
PULL_B = 8.6 + D1; POP_B = PULL_B + 2.1
CUT_BEE = 11.3 + D1; T_TIP = 12.55 + D1; T_CRASH = 13.1 + D1
T_SPOT = 14.4 + D1; T_LOOKL = 14.6 + D1
RUN2 = 15.25 + D1; RUN2_D = 0.5
CUT_DOME = 15.9 + D1; T_DOMEDOWN = 16.25 + D1
CUT_ON = 16.7 + D1
D2 = D1 + 0.3                             # a longer first look at the wig
T_POSTER = 17.8 + D2; T_NOFUN = 18.5 + D2
PULL_F = 19.2 + D2; POP_F = PULL_F + 2.1
T_LOW = 21.9 + D2; T_FLIP0 = 22.4 + D2
D3 = D2 + 1.0                             # slower slow-mo
T_SMILE = 24.0 + D3 - 0.3
T_MED = 25.0 + D3; T_HIGH = 25.6 + D3; T_HURR = 26.2 + D3
T_PEEL0 = 26.4 + D3; T_PEEL1 = 28.6 + D3
T_RIP = 26.8 + D3; T_DOOR = 27.2 + D3
T_CLAMP = 26.5 + D3
T_SLIDE0 = 27.0 + D3
T_BEEPASS = 28.8 + D3
D4 = D3 + 0.8                             # a longer hang in the air
T_AIR = 29.6 + D3 + 0.3
T_SMOKE = 30.6 + D4; T_BOOM = 31.9 + D4
CUT_DROP = 32.2 + D4; T_WHUMP = 32.75 + D4
D5 = D4 + 0.6                             # a longer hold under the mega-wig
T_STAND = 34.4 + D5; T_STARE = 35.1 + D5
T_POST2 = 35.5 + D5; T_SMILE2 = 36.2 + D5
T_FLIPM = 37.0 + D5
T_PUFF = 38.4 + D5; T_LIFT = 38.7 + D5; T_GONE = 40.3 + D5
T_WATCH = 39.1 + D5; T_FLICK = 39.7 + D5; T_BACK = 40.3 + D5
CUT_ASK = 40.6 + D5
T_ASK = CUT_ASK + 0.15; ASK_HOLD = 10.0
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    return "fl" if t < CUT_SHOP - FR else "shop"

# ================================================================ colours
BLOND = (0.98, 0.85, 0.40); BLOND_D = (0.80, 0.60, 0.20); BLOND_L = (1.0, 0.94, 0.62)
WIGC = [(0.98, 0.85, 0.40), (0.35, 0.22, 0.14), (0.10, 0.10, 0.12), (0.85, 0.30, 0.18), (0.98, 0.55, 0.75),
        (0.40, 0.65, 0.95), (0.95, 0.95, 0.92), (0.55, 0.35, 0.70), (0.98, 0.80, 0.30), (0.60, 0.40, 0.22),
        (0.20, 0.75, 0.55), (0.98, 0.85, 0.40), (0.90, 0.20, 0.30), (0.98, 0.90, 0.55), (0.30, 0.30, 0.32)]
WIGC[BOB_SLOT[0] * 5 + BOB_SLOT[1]] = BLOND
WALL = (0.99, 0.88, 0.90); WALL_D = (0.93, 0.74, 0.80)
FOAM = (0.97, 0.97, 0.95)

def darker(c, k=0.75): return (c[0] * k, c[1] * k, c[2] * k)

# ================================================================ hair drawing helpers
def strands(cr, pts_fn, n, color, w=3, sid=0, alpha=0.8):
    for k in range(n):
        sketch_line(cr, pts_fn(k / max(1, n - 1)), w, sid=sid + k, amp=0.2, color=color, alpha=alpha)

def wig_blob(cr, x, y, r, col, ang=0.0, sid=0, long=1.0):
    """a loose wig flying through the air: a puffy dome with hanging locks."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    pts = []
    for k in range(13):
        a = math.pi + math.pi * k / 12
        pts.append((r * math.cos(a), r * 0.8 * math.sin(a)))
    pts += [(r * 1.05, r * 0.9 * long), (r * 0.6, r * 1.1 * long), (0, r * 0.7), (-r * 0.6, r * 1.1 * long), (-r * 1.05, r * 0.9 * long)]
    sk_poly(cr, pts, 4, sid=sid, fill=col, amp=0.5)
    for k in range(4):
        xx = -r * 0.6 + r * 0.4 * k
        sketch_line(cr, [(xx, -r * 0.6), (xx + r * 0.1, 0), (xx, r * 0.8 * long)], 3, sid=sid + 1 + k, amp=0.3, color=darker(col, 0.7), alpha=0.8)
    cr.restore()

def foam_head(cr, x, yb, bald=True, sid=0, ang=0.0):
    """a white foam mannequin head on a little stand, bottom at yb."""
    cr.save(); cr.translate(x, yb); cr.rotate(ang)
    sk_rect(cr, -18, -40, 18, 0, 3, sid=sid, fill=FOAM)
    sk_ell(cr, 0, -100, 52, 66, 4, sid=sid + 1, fill=FOAM)
    sketch_line(cr, [(14, -112), (24, -96), (14, -88)], 2, sid=sid + 2, amp=0.1, alpha=0.4)
    cr.restore()

def head_wig(cr, x, yb, col, sid=0):
    """a wig sitting on a foam head (head bottom at yb)."""
    cy = yb - 112
    pts = [(x - 66, cy + 70), (x - 70, cy - 10)]
    for k in range(11):
        a = math.pi + math.pi * k / 10
        pts.append((x + 64 * math.cos(a), cy - 8 + 62 * math.sin(a)))
    pts += [(x + 70, cy - 10), (x + 66, cy + 70), (x + 48, cy + 74), (x + 44, cy - 6), (x - 44, cy - 6), (x - 48, cy + 74)]
    sk_poly(cr, pts, 4, sid=sid, fill=col, amp=0.5)
    for k in range(3):
        xx = x - 30 + 30 * k
        sketch_line(cr, [(xx, cy - 58), (xx - 6, cy - 20)], 3, sid=sid + 1 + k, amp=0.2, color=darker(col, 0.7), alpha=0.8)

# ---------------------------------------------------------------- his wigs (relative to his head centre, rotated by tilt)
def long_wig_back(cr, wind, t, sid=80000):
    """the long flowing hair mass behind his head and shoulders. wind 0..1 streams it to the left (the fan is on the right)."""
    def tf(dx, dy):
        k = max(0.0, dy + 150) / 450
        fl = math.sin(t * (6 + 10 * wind) + dy * 0.02) * (8 + 30 * wind) * k
        return (dx - wind * (dy + 180) * 1.25 - wind * 40 + fl * 0.6, dy - wind * (dy + 60) * 0.82 + fl)
    raw = [(-HEAD_R - 6, -40), (-HEAD_R - 30, 80), (-HEAD_R - 40, 220), (-HEAD_R - 20, 300), (-60, 320), (0, 300), (60, 320),
           (HEAD_R + 20, 300), (HEAD_R + 40, 220), (HEAD_R + 30, 80), (HEAD_R + 6, -40)]
    for k in range(9):
        a = -0.15 - (math.pi - 0.3) * k / 8
        raw.append((HEAD_R * 1.08 * math.cos(a), HEAD_R * 1.08 * math.sin(a)))
    pts = [tf(*q) for q in raw]
    sk_poly(cr, pts, 5, sid=sid, fill=BLOND, amp=0.4)
    for k in range(7):
        x0 = -HEAD_R + 40 * k
        sketch_line(cr, [tf(x0 * 0.9, 20), tf(x0, 160), tf(x0 * 1.05, 290)], 3, sid=sid + 10 + k, amp=0.3, color=BLOND_D, alpha=0.8)

def long_wig_front(cr, wind, t, sid=80100):
    """the top of the wig + side locks framing his face (outside the face circle)."""
    def tf(dx, dy):
        k = max(0.0, dy + 120) / 400
        fl = math.sin(t * (6 + 10 * wind) + dy * 0.03 + dx * 0.01) * (6 + 26 * wind) * k
        return (dx - wind * max(0.0, dy + 120) * 1.3 + fl * 0.5, dy - wind * max(0.0, dy + 40) * 0.8 + fl)
    # the top dome (covers the top of his head down to the brow line)
    top = []
    for k in range(15):
        a = math.pi * 1.06 + (math.pi * 0.88) * k / 14
        top.append((HEAD_R * 1.1 * math.cos(a), HEAD_R * 1.1 * math.sin(a) - 4))
    top += [(HEAD_R * 0.92, -40), (HEAD_R * 0.55, -62), (HEAD_R * 0.05, -55), (-HEAD_R * 0.45, -66), (-HEAD_R * 0.92, -40)]
    sk_poly(cr, [tf(*q) for q in top], 5, sid=sid, fill=BLOND, amp=0.4)
    for k in range(5):
        x0 = -70 + 35 * k
        sketch_line(cr, [tf(x0 * 0.6, -HEAD_R + 6), tf(x0, -80)], 3, sid=sid + 5 + k, amp=0.2, color=BLOND_D, alpha=0.8)
    # the side locks
    for side in (-1, 1):
        lk = [(side * (HEAD_R - 6), -50), (side * (HEAD_R + 34), -30), (side * (HEAD_R + 44), 120), (side * (HEAD_R + 30), 230),
              (side * (HEAD_R + 4), 236), (side * (HEAD_R + 6), 100), (side * (HEAD_R - 14), 20)]
        sk_poly(cr, [tf(*q) for q in lk], 4, sid=sid + 20 + (side > 0), fill=BLOND, amp=0.4)
        sketch_line(cr, [tf(side * (HEAD_R + 12), -10), tf(side * (HEAD_R + 22), 120), tf(side * (HEAD_R + 16), 220)], 3,
                    sid=sid + 22 + (side > 0), amp=0.2, color=BLOND_D, alpha=0.8)

def tiny_wig(cr, sid=80200):
    """the small bob perched on top of his head (the curl pokes out through it - drawn on top)."""
    pts = []
    for k in range(11):
        a = math.pi + math.pi * k / 10
        pts.append((62 * math.cos(a), -HEAD_R - 4 + 40 * math.sin(a)))
    pts += [(66, -HEAD_R + 18), (50, -HEAD_R + 24), (0, -HEAD_R + 12), (-50, -HEAD_R + 24), (-66, -HEAD_R + 18)]
    sk_poly(cr, pts, 4, sid=sid, fill=BLOND, amp=0.4)
    for k in range(3):
        x0 = -30 + 30 * k
        sketch_line(cr, [(x0 * 0.6, -HEAD_R - 40), (x0, -HEAD_R + 8)], 3, sid=sid + 1 + k, amp=0.2, color=BLOND_D, alpha=0.8)

def curl(cr, rot, sid=80250):
    cr.save(); cr.translate(-4, -HEAD_R - 26); cr.rotate(rot)
    cr.move_to(0, 0); cr.curve_to(-14, -50, 44, -70, 40, -38)
    cr.curve_to(37, -18, 12, -22, 16, -40); cr.curve_to(19, -52, 30, -48, 28, -40)
    cr.set_source_rgb(*INKC); cr.set_line_width(6.5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.restore()

def beehive(cr, sway, sid=80300):
    """a towering beehive: stacked puffs from the top of his head, rotated by sway about the head top."""
    cr.save(); cr.translate(0, -HEAD_R + 30); cr.rotate(sway)
    H = 620
    pts = [(-HEAD_R * 1.05, 10), (-HEAD_R * 1.12, -60)]
    for k in range(9):
        y = -90 - (H - 120) * k / 8
        w = HEAD_R * (1.1 - 0.35 * (k / 8) ** 1.6) + 10 * math.sin(k * 1.9)
        pts.append((-w, y))
    for k in range(13):
        a = math.pi + math.pi * k / 12
        pts.append((HEAD_R * 0.75 * math.cos(a), -H + 60 + 80 * math.sin(a)))
    for k in range(9):
        y = -90 - (H - 120) * (8 - k) / 8
        w = HEAD_R * (1.1 - 0.35 * ((8 - k) / 8) ** 1.6) + 10 * math.sin(k * 2.3)
        pts.append((w, y))
    pts += [(HEAD_R * 1.12, -60), (HEAD_R * 1.05, 10), (0, -30)]
    sk_poly(cr, pts, 5, sid=sid, fill=BLOND, amp=0.4)
    for k in range(6):   # swirl lines
        y = -120 - 80 * k
        w = HEAD_R * (0.9 - 0.06 * k)
        cr.save(); cr.translate(0, y); cr.scale(1.0, 0.28); cr.arc(0, 0, w, 0.15 * math.pi, 0.85 * math.pi); cr.restore()
        cr.set_source_rgba(*BLOND_D, 0.85); cr.set_line_width(4); cr.stroke()
    # a pink bow
    sk_poly(cr, [(40, -H + 120), (95, -H + 85), (95, -H + 155)], 3, sid=sid + 20, fill=(0.98, 0.50, 0.68))
    sk_poly(cr, [(40, -H + 120), (-15, -H + 85), (-15, -H + 155)], 3, sid=sid + 21, fill=(0.98, 0.50, 0.68))
    sk_circ(cr, 40, -H + 120, 14, 3, sid=sid + 22, fill=(0.98, 0.50, 0.68))
    cr.restore()

def mega_wig(cr, sq=0.0, sway=0.0, t=0.0, sid=80400, front=True):
    """the GIANT wig made of every wig in the shop. Bottom edge just above his eyes; sides drape past his shoulders."""
    cr.save(); cr.translate(0, -40); cr.rotate(sway); cr.scale(1 + 0.12 * sq, 1 - 0.12 * sq)
    R = 470
    if not front:   # the back drape (behind his body)
        pts = [(-R * 0.95, -80), (-R * 1.02, 300), (-R * 0.9, 640), (-R * 0.5, 700), (0, 660), (R * 0.5, 700), (R * 0.9, 640),
               (R * 1.02, 300), (R * 0.95, -80)]
        sk_poly(cr, pts, 5, sid=sid + 50, fill=(0.93, 0.76, 0.34), amp=0.6)
        for k in range(8):
            x0 = -R * 0.85 + R * 0.24 * k
            sketch_line(cr, [(x0, 0), (x0 * 1.04, 320), (x0 * 0.98, 640)], 4, sid=sid + 60 + k, amp=0.3, color=darker(BLOND_D, 0.75), alpha=0.8)
        cr.restore(); return
    pts = []
    for k in range(25):
        a = math.pi + math.pi * k / 24
        bump = 26 * math.sin(k * 2.1) + 18 * math.sin(k * 3.7)
        pts.append(((R + bump) * math.cos(a), (R * 1.35 + bump) * math.sin(a)))
    pts += [(R * 1.02, 40), (R * 0.95, 240), (R * 0.78, 300), (HEAD_R + 30, 120), (HEAD_R + 6, 20), (HEAD_R * 0.6, 0), (0, 8),
            (-HEAD_R * 0.6, 0), (-HEAD_R - 6, 20), (-HEAD_R - 30, 120), (-R * 0.78, 300), (-R * 0.95, 240), (-R * 1.02, 40)]
    sk_poly(cr, pts, 6, sid=sid, fill=BLOND, amp=0.6)
    rr = random.Random(5)
    for k in range(14):   # curls + odd strands from all the other wigs
        x = rr.uniform(-R * 0.75, R * 0.75); y = rr.uniform(-R * 1.15, -60)
        if (x / R) ** 2 + (y / (R * 1.35)) ** 2 > 0.7: continue
        col = BLOND_D if k % 3 else WIGC[(k * 4) % 15]
        cr.save(); cr.translate(x, y); cr.scale(1.0, 0.6)
        cr.arc(0, 0, 34 + 10 * (k % 3), 0.1, 1.7 * math.pi); cr.restore()
        cr.set_source_rgba(*col, 0.9); cr.set_line_width(5); cr.stroke()
    for k in range(9):
        x0 = -R * 0.8 + R * 0.2 * k
        sketch_line(cr, [(x0 * 0.5, -R * 1.2), (x0, -R * 0.4), (x0 * 1.05, 30)], 3, sid=sid + 30 + k, amp=0.3, color=BLOND_D, alpha=0.7)
    # a pink bow on top (the beehive's)
    sk_poly(cr, [(120, -R * 1.28), (190, -R * 1.36), (190, -R * 1.2)], 3, sid=sid + 45, fill=(0.98, 0.50, 0.68))
    sk_poly(cr, [(120, -R * 1.28), (50, -R * 1.36), (50, -R * 1.2)], 3, sid=sid + 46, fill=(0.98, 0.50, 0.68))
    cr.restore()

# ================================================================ the fan
def fan_setting(t):
    if t < T_LOW: return None
    if t < T_MED: return "LOW"
    if t < T_HIGH: return "MED"
    if t < T_HURR: return "HIGH"
    return "HURRICANE"

def fan_speed(t):
    if t < T_LOW: return 0.0
    if t < T_BOOM: return {"LOW": 1.0, "MED": 2.2, "HIGH": 3.6, "HURRICANE": 7.0}[fan_setting(t)]
    return 0.0

FAN_ANG = [0.0, -1.0]
def fan_angle(t):
    # integrate speed cheaply (piecewise)
    segs = [(T_LOW, T_MED, 1.0), (T_MED, T_HIGH, 2.2), (T_HIGH, T_HURR, 3.6), (T_HURR, T_BOOM, 7.0)]
    a = 0.0
    for t0, t1, v in segs:
        if t > t0: a += (min(t, t1) - t0) * v * 2 * math.pi
    if t > T_PUFF: a += 2 * math.pi * 0.35 * smooth(ramp(t, T_PUFF, T_PUFF + 0.4))
    return a

def draw_fan(cr, t, x, broken=False, sid=81000):
    """a big box fan on a stand facing left (toward him). Bottom at the floor."""
    yb = FLOOR_Y
    cy = yb - 430
    # stand
    sk_rect(cr, x - 20, cy + 150, x + 20, yb - 40, 4, sid=sid, fill=(0.75, 0.75, 0.78) if not broken else (0.3, 0.3, 0.3))
    sk_ell(cr, x, yb - 22, 140, 24, 4, sid=sid + 1, fill=(0.75, 0.75, 0.78) if not broken else (0.3, 0.3, 0.3))
    # the base label (setting)
    s = fan_setting(t)
    sk_rect(cr, x - 150, yb - 250, x + 150, yb - 150, 5, sid=sid + 2, fill=(0.12, 0.12, 0.14))
    if broken:
        draw_text(cr, "ERR", x, yb - 200, 56, color=(120, 120, 120))
    elif s:
        hot = s == "HURRICANE"
        flick = hot and int(t * 8) % 2 == 0
        draw_text(cr, s, x, yb - 200, 64 if not hot else 50, color=(255, 70, 50) if hot else (120, 255, 140), alpha=1.0 if not flick else 0.6)
    else:
        draw_text(cr, "OFF", x, yb - 200, 56, color=(140, 140, 140))
    # the cage (seen 3/4 from the left)
    rx, ry = 120, 190
    sh = 3 * math.sin(t * 90) * (1.0 if T_HURR <= t < T_BOOM else 0.0)
    cr.save(); cr.translate(x + sh, cy)
    body = (0.85, 0.88, 0.92) if not broken else (0.22, 0.22, 0.22)
    sk_ell(cr, 0, 0, rx + 26, ry + 26, 6, sid=sid + 5, fill=body)
    sk_ell(cr, 0, 0, rx, ry, 4, sid=sid + 6, fill=(0.96, 0.97, 0.98) if not broken else (0.35, 0.35, 0.35))
    a0 = fan_angle(t)
    spd = fan_speed(t)
    if spd > 3.0:   # a blur disc
        cr.save(); cr.scale(rx / ry, 1.0); cr.arc(0, 0, ry - 12, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(0.55, 0.75, 0.95, 0.55); cr.fill()
    nb = 2 if broken else 3
    for k in range(nb):
        a = a0 + 2 * math.pi * k / 3
        if broken and k == 1: a = 1.9
        px, py = math.cos(a), math.sin(a)
        bl = [(0, 0), (rx * 0.9 * math.cos(a - 0.35), ry * 0.9 * math.sin(a - 0.35)), (rx * 0.95 * px, ry * 0.95 * py),
              (rx * 0.9 * math.cos(a + 0.2), ry * 0.9 * math.sin(a + 0.2))]
        sk_poly(cr, bl, 3, sid=sid + 10 + k, fill=(0.45, 0.68, 0.95) if not broken else (0.15, 0.15, 0.15), alpha=0.9 if spd <= 3.0 else 0.35)
    sk_circ(cr, 0, 0, 26, 3, sid=sid + 15, fill=(0.6, 0.6, 0.65) if not broken else (0.2, 0.2, 0.2))
    for k in range(5):   # grille
        cr.save(); cr.scale(rx / ry, 1.0); cr.arc(0, 0, ry * (0.25 + 0.18 * k), 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(0.3, 0.3, 0.35, 0.35 if not broken else 0.6); cr.set_line_width(2.5); cr.stroke()
    if broken:   # a bent grille wire + soot streaks
        sketch_line(cr, [(-60, -150), (-120, -230), (-90, -300)], 4, sid=sid + 30, amp=0.3)
        sketch_line(cr, [(40, 120), (110, 200)], 4, sid=sid + 31, amp=0.3)
    cr.restore()
    # wind lines streaming left from the fan
    if spd > 0.1:
        n = int(3 + spd * 1.6)
        for k in range(n):
            ph = (t * (0.8 + spd * 0.4) + k / n) % 1.0
            y = cy - 260 + 520 * ((k * 0.37) % 1.0)
            x0 = x - 160 - ph * (900 + 260 * spd)
            ln = 120 + 40 * spd
            a = (1 - ph) * min(1.0, ph * 5)
            sketch_line(cr, [(x0, y), (x0 - ln * 0.5, y - 10 * math.sin(k + t * 4)), (x0 - ln, y)], 4, sid=sid + 40 + k % 20, amp=0.3,
                        color=(0.45, 0.65, 0.90), alpha=0.8 * a)
    if T_SMOKE <= t < T_BOOM:
        q = ramp(t, T_SMOKE, T_BOOM)
        for j in range(3):
            ph = (t * 1.3 + j / 3) % 1.0
            O.draw_smoke_puff(cr, x + 40 * math.sin(j + t * 3), cy - 230 - 300 * ph, 40 + 60 * ph * q, alpha=0.8 * (1 - ph), dark=0.35)
    if broken and t >= T_BOOM:
        q = (t - T_BOOM) % 2.0 / 2.0
        O.draw_smoke_puff(cr, x + 10, cy - 240 - 250 * q, 30 + 40 * q, alpha=0.5 * (1 - q), dark=0.4)
        if T_PUFF <= t < T_PUFF + 0.6:   # the last feeble puff
            u = ramp(t, T_PUFF, T_PUFF + 0.6)
            sketch_line(cr, [(x - 170 - 200 * u, cy - 20), (x - 230 - 200 * u, cy - 30), (x - 290 - 200 * u, cy - 20)], 4, sid=sid + 70,
                        amp=0.2, color=(0.45, 0.65, 0.90), alpha=0.9 * (1 - u))

# ================================================================ the shop
def shop(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    # wall + ceiling
    cr.rectangle(vx0 - 10, vy0 - 10, vx1 - vx0 + 20, FLOOR_Y - vy0 + 10); cr.set_source_rgb(*WALL); cr.fill()
    ceil = FLOOR_Y - 1780
    if vy0 < ceil:
        cr.rectangle(vx0 - 10, vy0 - 10, vx1 - vx0 + 20, ceil - vy0 + 10); cr.set_source_rgb(0.94, 0.92, 0.90); cr.fill()
        sketch_line(cr, [(vx0 - 10, ceil), (vx1 + 10, ceil)], 5, sid=82000, amp=0.2)
    # vertical wallpaper stripes
    k0 = int((vx0 - WX) // 180) - 1
    for k in range(k0, k0 + int((vx1 - vx0) // 180) + 3):
        x = WX + 180 * k
        cr.rectangle(x, ceil, 60, FLOOR_Y - 260 - ceil); cr.set_source_rgba(*WALL_D, 0.35); cr.fill()
    # wainscot
    cr.rectangle(vx0 - 10, FLOOR_Y - 260, vx1 - vx0 + 20, 260); cr.set_source_rgb(0.86, 0.62, 0.70); cr.fill()
    sketch_line(cr, [(vx0 - 10, FLOOR_Y - 260), (vx1 + 10, FLOOR_Y - 260)], 5, sid=82001, amp=0.2)
    # floor: checker tiles
    cr.rectangle(vx0 - 10, FLOOR_Y, vx1 - vx0 + 20, vy1 - FLOOR_Y + 10); cr.set_source_rgb(0.97, 0.97, 0.96); cr.fill()
    tw = 160
    for row in range(4):
        y0 = FLOOR_Y + row * 110
        k0 = int((vx0 - WX) // tw) - 1
        for k in range(k0, k0 + int((vx1 - vx0) // tw) + 3):
            if (k + row) % 2 == 0:
                cr.rectangle(WX + k * tw + row * 30, y0, tw, 110); cr.set_source_rgb(0.20, 0.20, 0.24); cr.fill()
    sketch_line(cr, [(vx0 - 10, FLOOR_Y), (vx1 + 10, FLOOR_Y)], 6, sid=82002, amp=0.2)
    # the door (left)
    if vx0 - 600 < DOOR_X < vx1 + 600: door(cr, t)
    # the neon sign SNATCHED (over the door area)
    if vx0 - 900 < DOOR_X + 450 < vx1 + 900: neon(cr, t)
    if vx0 - 500 < POSTER_X < vx1 + 500: poster(cr, t)
    # the wig wall
    if vx0 - 1400 < WX + 500 < vx1 + 1400: wig_wall(cr, t)
    if vx0 - 500 < PED_X < vx1 + 500: pedestal(cr, t)

def door(cr, t, sid=82100):
    x = DOOR_X; top = FLOOR_Y - 1150
    sk_rect(cr, x - 260, top - 30, x + 260, FLOOR_Y, 6, sid=sid, fill=(0.95, 0.95, 0.95))       # frame
    sk_rect(cr, x - 230, top, x + 230, FLOOR_Y, 4, sid=sid + 1, fill=(0.62, 0.86, 0.95))         # outside (bright)
    for k in range(3):   # a hint of street outside
        sk_rect(cr, x - 210 + 150 * k, FLOOR_Y - 420 - 120 * (k % 2), x - 90 + 150 * k, FLOOR_Y, 3, sid=sid + 2 + k, fill=(0.80, 0.88, 0.92), alpha=0.8)
    op = smooth(ramp(t, T_DOOR, T_DOOR + 0.18)) if t >= T_DOOR else 0.0
    if op < 0.98:
        w = 460 * (1 - op) + 40 * op
        sk_rect(cr, x - 230, top, x - 230 + w, FLOOR_Y, 5, sid=sid + 6, fill=(0.75, 0.90, 0.97), alpha=0.85)
        if w > 200:
            sk_rect(cr, x - 230 + w * 0.5 - 90, top + 300, x - 230 + w * 0.5 + 90, top + 400, 3, sid=sid + 7, fill=(1, 1, 1))
            draw_text(cr, "OPEN", x - 230 + w * 0.5, top + 352, 52, color=(220, 60, 60))
    else:
        sk_rect(cr, x - 260, top, x - 200, FLOOR_Y, 5, sid=sid + 8, fill=(0.75, 0.90, 0.97), alpha=0.85)
    # the bell over the door
    sw = 0.0
    if CUT_SHOP <= t < CUT_SHOP + 1.0: sw = 0.5 * math.sin((t - CUT_SHOP) * 22) * (1 - ramp(t, CUT_SHOP, CUT_SHOP + 1.0))
    if T_DOOR <= t < T_BOOM: sw = 0.6 * math.sin(t * 30)
    cr.save(); cr.translate(x + 150, top - 30); cr.rotate(sw)
    sketch_line(cr, [(0, 0), (0, 40)], 3, sid=sid + 10, amp=0.1)
    sk_poly(cr, [(-26, 90), (-18, 50), (0, 38), (18, 50), (26, 90)], 3, sid=sid + 11, fill=(0.95, 0.78, 0.25))
    cr.restore()

def neon(cr, t, sid=82200):
    x, y = DOOR_X + 520, FLOOR_Y - 1560
    sk_rect(cr, x - 430, y - 110, x + 430, y + 110, 6, sid=sid, fill=(0.16, 0.10, 0.18))
    on = True
    if T_FLICK <= t < T_FLICK + 0.6: on = int((t - T_FLICK) * 14) % 3 != 0
    col = (255, 80, 170) if on else (110, 60, 90)
    if on:
        cr.save(); cr.translate(x, y); cr.scale(1.0, 0.3); cr.arc(0, 0, 420, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(1.0, 0.4, 0.75, 0.12); cr.fill()
    draw_text(cr, "SNATCHED", x, y - 18, 130, color=col)
    draw_text(cr, "WIGS", x, y + 72, 52, color=(255, 230, 120) if on else (120, 110, 80))

def poster(cr, t, sid=82300):
    x, top = POSTER_X, FLOOR_Y - 1180
    w, h = 520, 700
    if t < T_RIP:
        sk_rect(cr, x - w / 2, top, x + w / 2, top + h, 5, sid=sid, fill=(1.0, 0.97, 0.86))
        # a blonde silhouette doodle
        sk_circ(cr, x, top + 260, 70, 4, sid=sid + 1, fill=(1, 1, 1))
        sk_poly(cr, [(x - 85, top + 250), (x - 90, top + 360), (x - 40, top + 340), (x - 55, top + 230), (x, top + 185), (x + 55, top + 230),
                     (x + 40, top + 340), (x + 90, top + 360), (x + 85, top + 250), (x, top + 170)], 3, sid=sid + 2, fill=BLOND)
        draw_text(cr, "BLONDES HAVE", x, top + 90, 62, color=(200, 60, 120))
    else:   # top half torn off: a jagged edge
        jag = [(x - w / 2, top + 440)]
        for k in range(9):
            jag.append((x - w / 2 + w * (k + 0.5) / 9, top + 420 + (30 if k % 2 else -10)))
        jag += [(x + w / 2, top + 440), (x + w / 2, top + h), (x - w / 2, top + h)]
        sk_poly(cr, jag, 5, sid=sid + 5, fill=(1.0, 0.97, 0.86))
    draw_text(cr, "MORE FUN", x, top + 560, 92, color=(200, 60, 120))
    # the torn top flying away
    if T_RIP <= t < T_RIP + 1.6:
        u = t - T_RIP
        cr.save(); cr.translate(x - 900 * u - 300 * u * u, top + 200 - 260 * u); cr.rotate(-u * 5)
        sk_rect(cr, -w / 2, -220, w / 2, 220, 4, sid=sid + 8, fill=(1.0, 0.97, 0.86))
        draw_text(cr, "BLONDES HAVE", 0, -110, 62, color=(200, 60, 120))
        cr.restore()

def wall_wig_state(i, t):
    """None = still on its head; else (x, y, ang, r) flying."""
    row, col = divmod(i, 5)
    if (row, col) == BOB_SLOT: return "gone"
    tp = T_PEEL0 + (T_PEEL1 - T_PEEL0) * ((i * 7) % 15) / 14
    if t < tp: return None
    return ("fly", tp)

def wig_wall(cr, t, sid=82400):
    x0, x1 = WX - 140, WX + 1140
    sk_rect(cr, x0, FLOOR_Y - 1300, x1, FLOOR_Y - 10, 6, sid=sid, fill=(0.96, 0.80, 0.86))
    draw_text(cr, "TRY BEFORE YOU BUY", (x0 + x1) / 2, FLOOR_Y - 1240, 56, color=(150, 50, 100))
    for r, by in enumerate(BOARDS):
        sk_rect(cr, x0 + 20, by, x1 - 20, by + 30, 4, sid=sid + 1 + r, fill=(0.95, 0.95, 0.96))
        for c, cx in enumerate(COLS):
            i = r * 5 + c
            foam_head(cr, cx, by, sid=sid + 10 + i * 3)
            st = wall_wig_state(i, t)
            if st is None and not ((r, c) == BOB_SLOT):
                head_wig(cr, cx, by, WIGC[i], sid=sid + 60 + i * 5)
            if (r, c) == BOB_SLOT and t < T_GRAB:
                head_wig(cr, cx, by, WIGC[i], sid=sid + 60 + i * 5)

def pedestal(cr, t, sid=82600):
    x = PED_X
    top = FLOOR_Y - 420
    sk_rect(cr, x - 110, top, x + 110, FLOOR_Y, 5, sid=sid, fill=(0.98, 0.98, 0.98))
    sk_rect(cr, x - 140, top - 30, x + 140, top, 5, sid=sid + 1, fill=(0.98, 0.98, 0.98))
    sk_rect(cr, x - 90, top + 120, x + 90, top + 200, 3, sid=sid + 2, fill=(0.95, 0.80, 0.35))
    draw_text(cr, "THE ONE", x, top + 160, 40, color=(80, 50, 20))
    foam_head(cr, x, top - 30, sid=sid + 5)
    if t < CUT_ON - FR:
        # the long wig on the foam head
        cy = top - 30 - 112
        pts = [(x - 70, cy - 10)]
        for k in range(11):
            a = math.pi + math.pi * k / 10
            pts.append((x + 66 * math.cos(a), cy - 8 + 64 * math.sin(a)))
        pts += [(x + 70, cy - 10), (x + 78, cy + 120), (x + 50, cy + 150), (x + 44, cy - 6), (x - 44, cy - 6), (x - 50, cy + 150), (x - 78, cy + 120)]
        sk_poly(cr, pts, 4, sid=sid + 8, fill=BLOND, amp=0.4)
    if t < T_DOMEDOWN:   # the glass dome (until he lifts it)
        if t < CUT_DOME - FR:
            dome(cr, x, top - 30)
    if T_SPOT <= t < T_HURR:
        a = min(1.0, (t - T_SPOT) / 0.08)
        cr.move_to(x - 40, FLOOR_Y - 1780); cr.line_to(x + 40, FLOOR_Y - 1780); cr.line_to(x + 260, top - 20); cr.line_to(x - 260, top - 20)
        cr.close_path(); cr.set_source_rgba(1.0, 0.97, 0.75, 0.35 * a); cr.fill()
        sk_rect(cr, x - 60, FLOOR_Y - 1800, x + 60, FLOOR_Y - 1730, 4, sid=sid + 12, fill=(0.3, 0.3, 0.32))

def dome(cr, x, yb, ang=0.0, sid=82650):
    cr.save(); cr.translate(x, yb); cr.rotate(ang)
    cr.move_to(-120, 0); cr.line_to(-120, -260); cr.curve_to(-120, -400, 120, -400, 120, -260); cr.line_to(120, 0); cr.close_path()
    cr.set_source_rgba(0.80, 0.92, 1.0, 0.35); cr.fill_preserve()
    cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
    sketch_line(cr, [(-80, -280), (-80, -60)], 6, sid=sid, amp=0.1, color=(1, 1, 1), alpha=0.8)
    cr.restore()

# ================================================================ flying wigs (the hurricane swirl)
ORB = [0.0, 0.0]
def his_centre(t):
    """the world point the swirl orbits (roughly his chest) - updated from the pose each frame."""
    return ORB[0], ORB[1]

def flyers(t):
    """list of (x, y, ang, r, col, id) for every wig in the air."""
    out = []
    if not (T_PEEL0 <= t < T_WHUMP + 0.05): return out
    cx, cy = his_centre(t)
    items = []
    for i in range(15):
        st = wall_wig_state(i, t)
        if isinstance(st, tuple):
            r_, c_ = divmod(i, 5)
            items.append((i, st[1], (COLS[c_], BOARDS[r_] - 112), WIGC[i], 70))
    if t >= T_PEEL0 + 0.5: items.append((15, T_PEEL0 + 0.5, (BOB_FLOOR_X, FLOOR_Y - 40), BLOND, 60))
    if t >= T_BEEPASS: items.append((16, T_BEEPASS, (BEE_FLOOR_X, FLOOR_Y - 120), BLOND, 120))
    for (i, t0, (x0, y0), col, r) in items:
        u = t - t0
        ph = i * 0.9 + u * 3.2
        ox = cx + 420 * math.cos(ph) - 260 * (0.5 + 0.5 * math.sin(i))
        oy = cy - 200 + 260 * math.sin(ph * 0.9 + i) - 120 * (i % 3)
        k = smooth(min(1.0, u / 0.9))
        x, y = lerp(x0, ox, k), lerp(y0, oy, k)
        if t >= T_BOOM:   # they fall onto his head
            q = ramp(t, T_BOOM, T_WHUMP, "inn")
            hx, hy = ORB_HEAD[0], ORB_HEAD[1]
            x, y = lerp(x, hx + (i - 8) * 30, q), lerp(y - 600 * (1 - q), hy - 120, q)
        out.append((x, y, u * (4 + i % 5) * (1 if i % 2 else -1), r, col, i))
    return out
ORB_HEAD = [0.0, 0.0]

# ================================================================ props
def props_main(cr, t, p, ly):
    m = mode(t)
    hx, hy = p["head"]; tl = p.get("tilt", 0.0)
    if m == "fl":
        gx = E55.G_BEACH
        if ly == "back":
            lift = 0.0
            if t >= RUN0: lift = 1.0 - smooth(ramp(t, RUN0, RUN0 + 0.4))
            E55.gator(cr, gx, FLOOR_Y, face=1, flop=1.0, lid=0.5 if t < RUN0 else 0.1, look=1.0 if t >= RUN0 else 0.0,
                      smile=0.0)
            hx2, hy2 = E55.gator_head_top(gx, FLOOR_Y, face=1, flop=1.0)
            E55.cap(cr, hx2, hy2 + 4, s=1.0, ang=0.1)
        return
    ORB[0], ORB[1] = p["neck"]
    ORB_HEAD[0], ORB_HEAD[1] = hx, hy
    if ly == "back":
        # things on the floor
        if T_TOSS + 0.45 <= t < T_PEEL0 + 0.5:
            wig_blob(cr, BOB_FLOOR_X, FLOOR_Y - 34, 50, BLOND, ang=0.3, sid=83000, long=0.5)
        if T_CRASH <= t < T_BEEPASS:
            cr.save(); cr.translate(BEE_FLOOR_X, FLOOR_Y - 110); cr.rotate(math.pi / 2)
            beehive(cr, 0.0, sid=83100)
            cr.restore()
        if T_DOMEDOWN <= t < T_BEEPASS:
            dome(cr, DOME_FLOOR_X, FLOOR_Y)
        # his long wig (back mass)
        if CUT_ON - FR <= t < CUT_DROP - FR:
            cr.save(); cr.translate(hx, hy); cr.rotate(tl)
            long_wig_back(cr, hair_wind(t), t)
            cr.restore()
        if T_WHUMP <= t < T_LIFT:
            cr.save(); cr.translate(hx, hy); cr.rotate(tl)
            mega_wig(cr, sq=mega_sq(t), sway=mega_sway(t), t=t, front=False)
            cr.restore()
        # the fan stands behind his arm line
        if POP_F <= t:
            draw_fan(cr, t, FAN_X, broken=t >= T_BOOM)
    if ly == "front":
        # his wigs
        if CUT_BOB - FR <= t < T_TOSS:
            cr.save(); cr.translate(hx, hy); cr.rotate(tl)
            tiny_wig(cr)
            rot = 0.0
            if t < CUT_BOB + 0.8: rot = 0.5 * math.sin((t - CUT_BOB) * 24) * (1 - ramp(t, CUT_BOB, CUT_BOB + 0.8))
            curl(cr, rot)
            cr.restore()
        if T_REACH <= t < CUT_BOB - FR and t >= T_GRAB:   # the bob in his hand
            rx, ry = p["rhand"]
            wig_blob(cr, rx, ry - 40, 48, BLOND, sid=83200, long=0.5)
        if T_TOSS <= t < T_TOSS + 0.45:                    # tossed over his shoulder
            u = ramp(t, T_TOSS, T_TOSS + 0.45)
            x0, y0 = hx, hy - 120
            wig_blob(cr, lerp(x0, BOB_FLOOR_X, u), lerp(y0, FLOOR_Y - 34, u) - 260 * math.sin(math.pi * u), 50, BLOND, ang=u * 6, sid=83300, long=0.5)
        if POP_B <= t < CUT_BEE - FR:                      # the beehive held up in his hand
            rx, ry = p["rhand"]
            cr.save(); cr.translate(rx, ry + 100); cr.scale(0.55, 0.55)
            beehive(cr, 0.15, sid=83400)
            cr.restore()
        if CUT_BEE - FR <= t < T_CRASH:
            cr.save(); cr.translate(hx, hy); cr.rotate(tl)
            beehive(cr, bee_sway(t))
            cr.restore()
        if T_CRASH <= t < T_CRASH + 0.7:
            q = ramp(t, T_CRASH, T_CRASH + 0.7)
            for j in range(5):
                O.draw_smoke_puff(cr, BEE_FLOOR_X - 400 + 200 * j, FLOOR_Y - 40 - 120 * q, 60 + 90 * q, alpha=0.8 * (1 - q))
        if CUT_DOME - FR <= t < T_DOMEDOWN:                # the dome held up
            lx, ly_ = p["lhand"]; rx, ry = p["rhand"]
            dome(cr, (lx + rx) / 2, (ly_ + ry) / 2 + 40)
        if CUT_ON - FR <= t < CUT_DROP - FR:
            cr.save(); cr.translate(hx, hy); cr.rotate(tl)
            long_wig_front(cr, hair_wind(t), t)
            cr.restore()
            L.draw_grips(cr, p)
        # flying things
        if T_BEEPASS <= t < T_BEEPASS + 1.0:               # the dome blows past and out
            u = t - T_BEEPASS
            dome(cr, DOME_FLOOR_X - 2400 * u, FLOOR_Y - 200 - 300 * u, ang=-u * 6)
        for (x, y, ang, r, col, i) in flyers(t):
            if i == 16:
                cr.save(); cr.translate(x, y); cr.rotate(ang * 0.5); cr.scale(0.5, 0.5); beehive(cr, 0.0, sid=83500); cr.restore()
            else:
                wig_blob(cr, x, y, r, col, ang=ang, sid=83600 + 10 * i)
        if t >= T_WHUMP and t < T_LIFT:
            cr.save(); cr.translate(hx, hy); cr.rotate(tl)
            mega_wig(cr, sq=mega_sq(t), sway=mega_sway(t), t=t)
            cr.restore()
        if T_LIFT <= t < T_GONE + 0.5:                     # it floats off, out the door
            u = ramp(t, T_LIFT, T_GONE, "inn")
            x = lerp(MEGA_AT[0], DOOR_X - 900, u); y = MEGA_AT[1] - 220 * smooth(ramp(t, T_LIFT, T_LIFT + 0.6)) - 60 * math.sin(u * 6)
            cr.save(); cr.translate(x, y); cr.rotate(0.15 * math.sin(t * 3))
            mega_wig(cr, front=False); mega_wig(cr)
            cr.restore()
        if T_WHUMP <= t < T_WHUMP + 0.9:
            q = ramp(t, T_WHUMP, T_WHUMP + 0.9)
            for j in range(6):
                O.draw_smoke_puff(cr, hx - 600 + 240 * j, FLOOR_Y - 60 - 160 * q, 70 + 100 * q, alpha=0.8 * (1 - q))
        if T_BOOM <= t < T_BOOM + 1.2:
            q = ramp(t, T_BOOM, T_BOOM + 1.2)
            L.draw_poof(cr, FAN_X, FLOOR_Y - 430, q, r=300, sid=83900)

MEGA_AT = [0.0, 0.0]

def hair_wind(t):
    if t < T_LOW + 0.2: return 0.0
    if t < T_MED: return 0.35 * smooth(ramp(t, T_LOW + 0.2, T_LOW + 1.0)) + 0.05 * math.sin(t * 2.2)
    if t < T_HIGH: return 0.55
    if t < T_HURR: return 0.75
    if t < T_BOOM: return 0.95 + 0.05 * math.sin(t * 30)
    return 0.95 * (1 - ramp(t, T_BOOM, T_BOOM + 0.3))

def bee_sway(t):
    if t < CUT_BEE + 0.3: return 0.0
    if t < T_TIP:
        u = t - CUT_BEE - 0.3
        return (0.05 + 0.10 * u) * math.sin(u * 4.5)
    u = ramp(t, T_TIP, T_CRASH, "inn")
    return lerp(0.12, 1.6, u)

def mega_sq(t):
    if t < T_WHUMP + 0.5: return 1.0 - ramp(t, T_WHUMP, T_WHUMP + 0.5)
    return 0.0

def mega_sway(t):
    if T_FLIPM <= t < T_FLIPM + 1.3:
        u = t - T_FLIPM
        return 0.35 * math.sin(u * 5.5) * (1 - u / 1.3)
    return 0.0

# ================================================================ body hooks
def rot_joints(p, ang, piv):
    c, s = math.cos(ang), math.sin(ang)
    for k in L.JOINTS:
        x, y = p[k][0] - piv[0], p[k][1] - piv[1]
        p[k] = (piv[0] + x * c - y * s, piv[1] + x * s + y * c)
    p["tilt"] = p.get("tilt", 0.0) + ang

def shift(p, dx, dy):
    for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
    p["nowalk"] = 1.0

def hook_pre(t, p):
    # the curl boing (Florida) / spring back at the end
    if T_CURL <= t < T_CURL + 0.9:
        p["curl"] = 0.6 * math.sin((t - T_CURL) * 20) * (1 - ramp(t, T_CURL, T_CURL + 0.9))
    if T_LIFT + 0.1 <= t < T_LIFT + 1.0:
        p["curl"] = 0.7 * math.sin((t - T_LIFT - 0.1) * 20) * (1 - ramp(t, T_LIFT + 0.1, T_LIFT + 1.0))
    # wearing a wig: hide the curl under it (the tiny bob draws its own curl on top)
    if mode(t) == "shop" and ((CUT_BOB - FR <= t < T_TOSS) or (CUT_BEE - FR <= t < T_CRASH) or (CUT_ON - FR <= t < T_LIFT)):
        p["hair"] = "bald"
    return p

def hook_post(t, p):
    if mode(t) != "shop": return p
    # reach up for the bob
    if T_REACH <= t < CUT_BOB - FR:
        tgt = (COLS[BOB_SLOT[1]] - 10, BOARDS[BOB_SLOT[0]] - 120)
        u = smooth(ramp(t, T_REACH, T_GRAB))
        back = smooth(ramp(t, T_GRAB + 0.05, CUT_BOB - 0.05))
        tx, ty = lerp(tgt, (p["rhand"][0] + 40, p["rhand"][1] - 300), back)
        p["rhand"] = lerp(p["rhand"], (tx, ty), u)
        p["relb"] = lerp(p["relb"], ((p["neck"][0] + tx) / 2 + 40, (p["neck"][1] + ty) / 2 + 60), u)
        p["rhand_t"] = "grip"
    # balancing the beehive: lean against the sway
    if CUT_BEE - FR <= t < T_CRASH:
        a = -0.5 * bee_sway(t) if t < T_TIP else -0.25 * smooth(ramp(t, T_TIP, T_CRASH))
        rot_joints(p, a, ((p["lfoot"][0] + p["rfoot"][0]) / 2, FLOOR_Y))
    # the hurricane: lean into it (top to the right), feet sliding, then off the floor
    if T_CLAMP <= t < CUT_DROP - FR:
        piv = ((p["lfoot"][0] + p["rfoot"][0]) / 2, FLOOR_Y)
        if t < T_AIR:
            a = 0.32 * smooth(ramp(t, T_CLAMP, T_CLAMP + 0.6)) + 0.03 * math.sin(t * 23)
            rot_joints(p, a, piv)
            p["nowalk"] = 1.0
        else:
            u = smooth(ramp(t, T_AIR, T_AIR + 0.5))
            hx, hy = p["head"]
            rot_joints(p, 0.32 + (1.25 - 0.32) * u + 0.12 * math.sin(t * 17), (hx, hy))
            shift(p, 0, -160 * u + 20 * math.sin(t * 9))
    # sitting under the mega wig: squashed down at the whump
    if T_WHUMP <= t < T_WHUMP + 0.5:
        k = 1 - ramp(t, T_WHUMP, T_WHUMP + 0.5)
        for j in ("head", "neck"):
            p[j] = (p[j][0], p[j][1] + 50 * k)
    if T_FLIPM <= t < T_FLIPM + 1.3:
        a = 0.8 * mega_sway(t)
        rot_joints(p, a, ((p["lfoot"][0] + p["rfoot"][0]) / 2, FLOOR_Y))
    if t < T_LIFT:
        MEGA_AT[0], MEGA_AT[1] = p["head"]
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=FL_AX - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He gets a blond wig", "0", t0=0.3)
CAM_A = cam(FL_AX - 260, 0.50, fs=1560)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)

def world(cr, t):
    if mode(t) == "fl": E55.florida(cr, TF55)
    else: shop(cr, t)
S.background(world)
S.prop(props_main)

# ---------------------------------------------------------------- A: FLORIDA (the beach)
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_CURL, "stand", "deadpan", dur=0.3, look=(0.05, -1.0), lid=0.15)
S.sfx(T_CURL + 0.05, "boing", 0.05)
S.set(T_CURL + 0.75, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_LR, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, FL_AX + 1500 - 540, RUN_D)
S.camera(RUN0, *cam(FL_AX + 400, 0.50, fs=1560), RUN_D, "linear")
S.sfx(RUN0, "whoosh", 0.03, dur=0.4)

# ---------------------------------------------------------------- B: SNATCHED WIGS
S.cut(CUT_SHOP - FR, cam=cam(TRY_X - 500, 0.56, fs=1660), x=TRY_X - 1300 - 540)
S.set(CUT_SHOP - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35, run=1.0)
S.sfx(CUT_SHOP, "ding", 0.06)
S.xkeys.append((CUT_SHOP, TRY_X - 540, SKID_D, "out")); S.x = TRY_X - 540
S.set(CUT_SHOP + SKID_D * 0.4, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.35, run=0.0, lean=-0.15)
S.sfx(CUT_SHOP + SKID_D * 0.35, "skid", 0.05)
S.set(CUT_SHOP + SKID_D + 0.05, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35, lean=0.0)
S.camera(CUT_SHOP, *cam(TRY_X + 120, 0.58, fs=1660), SKID_D + 0.2, "out")
# the wall
S.set(T_WALL, "stand", "deadpan", dur=0.35, turn=0.5, look=(1.0, -0.4), lid=0.3)
S.camera(T_WALL, *cam(TRY_X + 230, 0.62, fs=1640), 0.7)
S.set(T_WALL + 0.45, "stand", "deadpan", dur=0.3, turn=0.5, look=(0.8, -0.7), lid=0.3)
S.set(T_REACH, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.6), lid=0.3)
S.sfx(T_GRAB, "pat", 0.04)
# the tiny bob is on
S.cut(CUT_BOB - FR, cam=cam(TRY_X + 30, 0.78, fs=1360))
S.set(CUT_BOB - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), turn=0.0)
S.sfx(CUT_BOB + 0.05, "boing", 0.05)
S.set(CUT_BOB + 0.5, "stand", "deadpan", dur=0.3, look=(0.0, -1.0), lid=0.15)
S.set(CUT_BOB + 1.0, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_TOSS - 0.2, "point_up", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.4)
S.set(T_TOSS + 0.15, "stand", "deadpan", dur=0.3, look=(-0.6, 0.2), lid=0.4)
S.sfx(T_TOSS + 0.45, "pat", 0.03)
S.camera(T_TOSS, *cam(TRY_X + 80, 0.6, fs=1460), 0.4)
# the beehive
deadpan_pull(S, PULL_B, "bee_dummy", lambda cr, x, y, s, t, p: None, (0, 0), held=True, narrow_w=60)
S.sfx(POP_B + 0.05, "boing", 0.04)
S.cut(CUT_BEE - FR, cam=cam(TRY_X + 120, 0.48, fs=1680))
S.set(CUT_BEE - FR, "stand", "deadpan", dur=0.0, look=(0.0, -0.8), lid=0.2, turn=0.0)
S.set(CUT_BEE + 0.4, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_TIP - 0.4, "stand", "deadpan", dur=0.2, look=(0.6, -0.9), lid=0.1, sweat=0.6)
S.sfx(CUT_BEE + 0.5, "squeak", 0.02); S.sfx(CUT_BEE + 1.0, "squeak", 0.025)
S.sfx(T_TIP, "whoosh", 0.04, dur=0.5)
S.sfx(T_CRASH, "kaboom", 0.14); S.shake(T_CRASH, 0.5, 14)
S.set(T_CRASH + 0.25, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.6), lid=0.4)
S.set(T_CRASH + 0.9, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.camera(T_CRASH, *cam(TRY_X + 300, 0.54, fs=1660), 0.5)
# the spotlight: THE ONE
S.sfx(T_SPOT, "clack", 0.07)
S.camera(T_SPOT, *cam(PED_X + 560, 0.54, fs=1660), 0.5)
S.set(T_LOOKL, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.2), lid=0.2)
S.run_to(RUN2, ONE_X - 540, RUN2_D)
S.sfx(RUN2, "whoosh", 0.03, dur=0.3)
S.cut(CUT_DOME - FR, cam=cam(ONE_X - 120, 0.64, fs=1620))
S.set(CUT_DOME - FR, "hold_up", "deadpan", dur=0.0, turn=-0.4, look=(-0.5, -0.8), lid=0.3)
S.set(T_DOMEDOWN, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.3, 0.4), lid=0.3)
S.sfx(T_DOMEDOWN + 0.05, "clack", 0.05)
# it's on
S.cut(CUT_ON - FR, cam=cam(ONE_X + 10, 0.80, fs=1380))
S.set(CUT_ON - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), turn=0.0)
S.sfx(CUT_ON + 0.05, "twinkle", 0.03)
S.set(T_POSTER, "stand", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, -0.3), lid=0.3)
S.camera(T_POSTER, *cam(ONE_X - 420, 0.60, fs=1620), 0.5)
S.set(T_NOFUN, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.camera(T_NOFUN, *cam(ONE_X + 10, 0.80, fs=1380), 0.5)
# the fan
S.set(PULL_F - 0.3, "stand", "deadpan", dur=0.25, look=(0.0, 0.0), lid=0.45)
S.camera(PULL_F, *cam(ONE_X + 170, 0.64, fs=1620), 0.6)
deadpan_pull(S, PULL_F, "fan_dummy", lambda cr, x, y, s, t, p: None, (FAN_X, FLOOR_Y), held=False, narrow_w=70)
S.sfx(POP_F + 0.1, "clack", 0.06)
S.set(T_LOW - 0.35, "press", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.6), lid=0.4)
S.sfx(T_LOW, "tick", 0.06); S.sfx(T_LOW + 0.1, "wind", 0.03, dur=3.0)
S.set(T_LOW + 0.3, "stand", "dead_stare", dur=0.5, turn=0.0, look=(0.0, 0.0))
# slow-mo shampoo ad: a slow head turn into the wind and back (the hair flip)
S.camera(T_FLIP0, *cam(ONE_X + 10, 0.86, fs=1340), 2.4)
S.set(T_FLIP0 + 0.1, "stand", "deadpan", dur=0.9, turn=0.6, look=(0.8, -0.1), lid=0.35, tilt=-0.12)
S.set(T_FLIP0 + 1.2, "stand", "deadpan", dur=0.9, turn=-0.3, look=(-0.3, 0.0), lid=0.35, tilt=0.14)
S.set(T_SMILE, "stand", "deadpan", dur=0.6, turn=0.0, look=(0.0, 0.0), lid=0.25, smile=0.35, tilt=0.0)
# MORE: MED / HIGH / HURRICANE
S.set(T_MED - 0.3, "press", "deadpan", dur=0.2, turn=0.5, look=(1.0, 0.6), lid=0.3, smile=0.2)
S.camera(T_MED - 0.3, *cam(ONE_X + 200, 0.64, fs=1620), 0.4)
for tt in (T_MED, T_HIGH, T_HURR): S.sfx(tt, "tick", 0.07)
S.sfx(T_MED + 0.05, "wind", 0.05, dur=0.7); S.sfx(T_HIGH + 0.05, "wind", 0.07, dur=0.7)
S.sfx(T_HURR + 0.05, "wind", 0.11, dur=T_BOOM - T_HURR)
S.set(T_HURR + 0.05, "press", "deadpan", dur=0.12, ease="snap", turn=0.5, look=(1.0, 0.6), lid=0.0, eyescale=1.05)
S.camera(T_HURR, *cam(ONE_X - 250, 0.56, fs=1680), 0.6)
S.shake(T_HURR, T_BOOM - T_HURR, 6)
S.set(T_CLAMP, "clamp", "deadpan", dur=0.25, turn=0.3, look=(1.0, 0.0), lid=0.0, sweat=0.8)
S.sfx(T_RIP, "flip", 0.06); S.sfx(T_DOOR, "bonk", 0.06); S.sfx(T_DOOR + 0.05, "ding", 0.04)
for k in range(9): S.sfx(T_SLIDE0 + 0.5 * k - 0.04 * k * k, "thud", 0.05 + 0.006 * k)       # heartbeat, speeding up
S.xkeys.append((T_SLIDE0, ONE_X - 540, 0.0, "linear"))
S.xkeys.append((T_SLIDE0 + 0.01, DRIFT_X - 540, T_BOOM - T_SLIDE0 - 0.01, "inn")); S.x = DRIFT_X - 540
S.camera(T_SLIDE0, *cam(DRIFT_X + 40, 0.54, fs=1700), T_BOOM - T_SLIDE0, "smooth")
S.set(T_AIR, "clamp", "deadpan", dur=0.3, turn=0.3, look=(1.0, -0.2), lid=0.0, sweat=1.0, twitch=0.5)
S.sfx(T_BEEPASS, "whoosh", 0.05, dur=0.4); S.sfx(T_BEEPASS + 0.1, "whoosh", 0.04, dur=0.4)
S.sfx(T_SMOKE, "simmer", 0.04, dur=T_BOOM - T_SMOKE); S.sfx(T_SMOKE + 0.6, "buzzer", 0.02)
S.sfx(T_BOOM, "kaboom", 0.5); S.flash(T_BOOM, 0.4); S.shake(T_BOOM, 0.8, 20)
# ---------------------------------------------------------------- C: the drop + the MEGA-WIG
S.cut(CUT_DROP - FR, cam=cam(DRIFT_X + 120, 0.48, fs=1700))
S.set(CUT_DROP - FR, "sit_floor", "deadpan", dur=0.0, look=(0.0, -0.9), lid=0.0, turn=0.0)
S.sfx(CUT_DROP + 0.02, "thud", 0.10)
S.sfx(T_WHUMP, "kaboom", 0.16); S.shake(T_WHUMP, 0.5, 16); S.sfx(T_WHUMP + 0.02, "thud", 0.12)
S.set(T_WHUMP + 0.1, "sit_floor", "dead_stare", dur=0.1, ease="snap", look=(0.0, 0.0), lid=0.35)
S.set(T_WHUMP + 0.9, "sit_floor", "dead_stare", dur=0.3, look=(-0.4, 0.0), lid=0.35)
S.set(T_WHUMP + 1.3, "sit_floor", "dead_stare", dur=0.3, look=(0.4, 0.0), lid=0.35)
S.stand(T_STAND - 0.7, face="dead_stare")
S.camera(T_STAND - 0.5, *cam(DRIFT_X + 60, 0.50, fs=1690), 0.6)
S.set(T_STARE, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.set(T_POST2, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -0.2), lid=0.3)
S.set(T_SMILE2 - 0.1, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.3)
S.set(T_SMILE2 + 0.3, "stand", "deadpan", dur=0.9, look=(0.0, 0.0), lid=0.15, smile=0.7)
S.set(T_FLIPM - 0.1, "stand", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.15, smile=0.6, tilt=0.2)
S.sfx(T_FLIPM + 0.05, "whoosh", 0.04, dur=0.4)
S.set(T_FLIPM + 0.5, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.0, smile=0.0, sweat=0.4, eyescale=1.05)
S.set(T_FLIPM + 1.3, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
# the last puff: snatched
S.camera(T_PUFF - 0.3, *cam(DRIFT_X + 160, 0.50, fs=1690), 0.4)
S.sfx(T_PUFF, "whoosh", 0.025, dur=0.3)
S.sfx(T_LIFT, "slide_up", 0.03); S.sfx(T_LIFT + 0.12, "boing", 0.05)
S.set(T_LIFT + 0.15, "stand", "deadpan", dur=0.3, look=(0.0, -1.0), lid=0.1)
S.set(T_WATCH, "stand", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, -0.3), lid=0.3)
S.camera(T_WATCH, *cam(DRIFT_X - 200, 0.50, fs=1690), 0.9)
S.sfx(T_FLICK, "tick", 0.04); S.sfx(T_FLICK + 0.2, "tick", 0.03)
S.set(T_BACK, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# ---------------------------------------------------------------- the ask (in the shop, by the torn MORE FUN poster)
AX = DRIFT_X
S.cut(CUT_ASK - FR, cam=cam(AX - 180, 0.56, fs=1640), x=AX - 540)
S.x = AX - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(AX - 160, 0.62, fs=1610), 3.0)
S.blink(4.6, 9.2, 15.0, 20.5, 34.6)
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
        S.render("day056.mp4")

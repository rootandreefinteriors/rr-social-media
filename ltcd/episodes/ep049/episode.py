"""Day 49: IG @cr1ms0n_h0rnet: "Name one of them: bub". See BEATS.md.
On top of the baby pile on the moon he reads the card. Hundreds of identical babies. One hops up and boings his curl - that's
the one. He slides down the right side of the pile on his butt into THE LUNAR OFFICE OF NAMES: ticket 999,999, NOW SERVING
001, an empty room. He waits; the counter accelerates, the Earth spins in the porthole. 999,998 - the three-eyed clerk
reaches for the CLOSED sign - DING 999,999. A 4,000-page form, taller than him. A pen from the hip; he writes faster and
faster, pages flying into a tower behind him; the pen catches fire, he blows it out. The last page: NAME OF BABY: B U B.
The clerk raises a giant stamp: THUNK, APPROVED. The office shakes, the 4,000-page tower falls on him. His head pops out.
HELLO MY NAME IS BUB on the baby; the baby says "BUB." His curl springs, a tiny smile. DING: NEXT - the airlock is packed
with babies holding tickets. The ask in the office.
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
_spec = importlib.util.spec_from_file_location("ep048_episode", os.path.join(HERE, "..", "ep048", "episode.py"))
E48 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E48)
L.render_frame = _RF; L.sign_front = _SF
_spec = importlib.util.spec_from_file_location("ep034_episode", os.path.join(HERE, "..", "ep034", "episode.py"))
E34 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E34)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
_lw = E48._lw
hsh = E48.hsh
deadpan_pull = E48.deadpan_pull
baby = E48.baby
name_tag = E34.name_tag
cam = E48.cam
GREEN = E48.GREEN

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("sit_chair", head=(540, 700), neck=(540, 826), hip=(540, 1170), lknee=(470, 1185), rknee=(610, 1185),
   lfoot=(455, FLOOR_Y), rfoot=(625, FLOOR_Y), lelb=(470, 1050), lhand=(500, 1160), relb=(610, 1050), rhand=(580, 1160),
   lhand_t="mitt", rhand_t="mitt", nowalk=1.0)
P_("tick_reach", relb=(650, 930), rhand=(780, 880), rhand_t="grip")
P_("write", relb=(650, 1010), rhand=(735, 975), rhand_t="grip", lelb=(590, 1040), lhand=(700, 990), lhand_t="mitt")
P_("hand_over", relb=(680, 990), rhand=(800, 975), rhand_t="flat")

# ================================================================ places
HXA = E48.HXA                       # top of the baby pile (day 48)
OX = 210000000.0                    # the Lunar Office of Names
HT = OX - 400.0                     # him at the ticket machine
CHAIR_X = [OX + 120.0, OX + 280.0, OX + 440.0, OX + 600.0]
HS = CHAIR_X[1]                     # his chair
HC = OX + 640.0                     # him at the counter
CNT0, CNT1 = OX + 800.0, OX + 2000.0
CTOP = FLOOR_Y - 500.0
CLX = OX + 1450.0                   # the clerk
CLOSED_X = OX + 1740.0
STACK_X = OX + 1150.0
BABY_C = (OX + 930.0, CTOP - 112)   # the baby on the counter (head centre)
TOWER_X = OX + 330.0
DOOR_X = OX - 1060.0
PORT = (OX + 330.0, FLOOR_Y - 1180.0, 170.0)
CLOCK = (OX - 560.0, FLOOR_Y - 1250.0, 95.0)
DISP = (OX + 700.0, FLOOR_Y - 1430.0)
HASK = OX + 420.0

# ================================================================ timeline
T_READ = 0.3
T_DOWN = 2.3; T_HOP = 2.75; T_BOING0 = 3.05; T_SCOOP = 3.5
T_SIT = 4.0; SLIDE0, SLIDE1 = 4.3, 5.05
CUT_OFF = 5.05; SLIN1 = 6.0; T_HEADPOP = 6.0; T_STAND = 6.25
T_REACH = 6.75; T_RIP = 7.05; T_SHOW = 7.25
T_EYES = 7.95; T_DISP = 8.25; T_CHAIRS = 8.85; T_US1 = 9.35
CUT_SIT = 9.75
ACC0, ACC1 = 11.0, 15.5
T_BLINK1 = 12.6
CUT_CLERK = 16.0; T_998 = 16.35; T_DING = 17.0
CUT_COUNTER = 17.7
T_EYE3 = 17.95; T_FORM = 18.9; T_LOOKUP = 19.25; T_US2 = 20.55
T_PEN = 21.1                          # POP at +2.1
W0 = 23.75; W_FAST = 26.0; T_SMOKE = 28.6; T_FIRE = 30.2; T_BLOW = 31.0; W1 = 33.3
T_SWAY = 33.4
CUT_INS1 = 33.9; CUT_BACK1 = 34.6; T_LOOKB = 34.75; T_BBLINK = 35.3
CUT_INS2 = 35.9; LET = (36.05, 36.55, 37.05); T_DOT = 37.5
CUT_BACK2 = 37.8; T_READP = 38.05; T_RAISE = 38.7; T_SLAM = 40.5; T_SHOWP = 40.75
T_WOB = 40.9; T_TURN = 41.2; T_FALL0 = 41.8; T_FALL1 = 42.2
T_POP = 43.4
T_STICK0, T_STICK = 43.85, 44.25; T_BLOOK = 44.7; T_BUB = 45.15; T_CURL = 45.8; T_SMILE = 46.2
T_NEXT = 46.85; T_DOOR0, T_DOOR1 = 47.0, 47.6; T_LOOKD = 47.25; T_US3 = 47.95
CUT_ASK = 48.4
T_ASK = 48.6; ASK_HOLD = 5.6
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    if t < CUT_OFF - FR: return "top"
    if t < CUT_SIT - FR: return "enter"
    if t < CUT_CLERK - FR: return "wait"
    if t < CUT_COUNTER - FR: return "clerk"
    if t < CUT_ASK - FR: return "counter"
    return "ask"

def insert_on(t):
    return (CUT_INS1 - FR <= t < CUT_BACK1 - FR) or (CUT_INS2 - FR <= t < CUT_BACK2 - FR)

# ================================================================ the counter numbers
def serving(t):
    if t < CUT_SIT + 0.6: return 1
    if t < ACC0:
        return 1 + int((t - CUT_SIT - 0.6) / 0.35)
    if t < ACC1:
        u = ramp(t, ACC0, ACC1, "linear")
        n0 = 1 + int((ACC0 - CUT_SIT - 0.6) / 0.35)
        return int(n0 + (999995 - n0) * (u ** 3.2))
    if t < 15.9: return 999996
    if t < T_998: return 999997
    if t < T_DING: return 999998
    return 999999

def fmt(n): return "{:,}".format(n).replace(",", ",")

def spin_phase(t):
    """the Earth/clock spin phase (turns)."""
    if t < ACC0: return t * 0.02
    if t < ACC1: return ACC0 * 0.02 + 0.02 * (t - ACC0) + 8.0 * ramp(t, ACC0, ACC1, "linear") ** 3
    return ACC0 * 0.02 + 0.02 * (ACC1 - ACC0) + 8.0 + 0.02 * (t - ACC1)

# ================================================================ pages
def _page_times():
    ts, t, dt = [], W0 + 0.7, 0.95
    while t < W1:
        ts.append(t); t += dt; dt = max(0.065, dt * (0.8 if t < W_FAST else 0.86))
    return ts
PAGES = _page_times()
NPAGE = len(PAGES)
TOWER_H = 1150.0
STACK_H = 860.0

def pages_done(t):
    n = 0
    for pt in PAGES:
        if pt + 0.45 <= t: n += 1
    return n

def stack_h(t):
    if t < T_FORM: return 0.0
    n = sum(1 for pt in PAGES if pt <= t)
    return max(14.0, STACK_H * (1 - n / NPAGE))

def tower_h(t):
    return TOWER_H * pages_done(t) / NPAGE

# ================================================================ drawing: small things
SHEET = (0.99, 0.99, 0.97)

def sheet(cr, x, y, w, h, ang=0.0, sid=60000, lines=True):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -w / 2, -h / 2, w / 2, h / 2, 3, sid=sid, fill=SHEET)
    if lines:
        for j in range(4):
            yy = -h / 2 + h * (0.25 + 0.17 * j)
            cr.move_to(-w * 0.35, yy); cr.line_to(w * 0.35, yy)
        cr.set_line_width(2.5); cr.set_source_rgba(0.5, 0.5, 0.6, 0.6); cr.stroke()
    cr.restore()

def pen(cr, x, y, ang=-0.5, burn=0.0, t=0.0, smoke=0.0, sid=60100):
    """a ballpoint in his fist at (x, y); tip down-right."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -10, -110, 10, 40, 3, sid=sid, fill=(0.25, 0.35, 0.85) if burn < 0.5 else (0.2, 0.2, 0.22))
    sk_poly(cr, [(-10, 40), (10, 40), (0, 72)], 3, sid=sid + 1, fill=(0.9, 0.9, 0.9))
    cr.restore()
    top = (x + 110 * math.sin(ang), y - 110 * math.cos(ang))
    if smoke > 0.01:
        for j in range(4):
            q = (t * 1.6 + j / 4) % 1.0
            O.draw_smoke_puff(cr, top[0] - 20 + 40 * math.sin(j * 2 + t * 3), top[1] - 260 * q, 18 + 40 * q,
                              alpha=0.55 * smoke * (1 - q), dark=0.25)
    if burn > 0.01:
        f = 1 + 0.15 * math.sin(t * 23) + 0.1 * math.sin(t * 37)
        sk_poly(cr, [(top[0] - 22 * burn, top[1]), (top[0] - 8, top[1] - 70 * burn * f), (top[0] + 4, top[1] - 36 * burn),
                     (top[0] + 14, top[1] - 90 * burn * f), (top[0] + 22 * burn, top[1])], 3, sid=sid + 2, fill=(1.0, 0.6, 0.15))
        sk_poly(cr, [(top[0] - 10 * burn, top[1]), (top[0] + 2, top[1] - 40 * burn * f), (top[0] + 12 * burn, top[1])], 2,
                sid=sid + 3, fill=(1.0, 0.92, 0.4))

def ticket(cr, x, y, s=1.0, text="999,999", ang=0.0, sid=60200):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -150, -65, 150, 65, 4, sid=sid, fill=(1.0, 0.97, 0.80))
    for j in range(7):
        cr.new_sub_path(); cr.arc(-150, -60 + 20 * j, 6, -math.pi / 2, math.pi / 2); cr.new_sub_path(); cr.arc(150, -60 + 20 * j, 6, math.pi / 2, 3 * math.pi / 2)
    cr.set_source_rgb(*E48.INKC); cr.set_line_width(2); cr.stroke()
    draw_text(cr, "No.", -100, -30, 30, color=(120, 60, 40))
    draw_text(cr, text, 10, 12, 74, color=(190, 30, 30))
    cr.restore()

def clerk_alien(cr, x, t, larm=None, rarm=None, eyes=(0.0, 0.0, 0.0), look=(0.0, 0.0), sid=60300, mouth=0.0):
    """the three-eyed clerk behind the counter (only the top half shows over it). arm targets in world coords."""
    yb = CTOP + 40
    col = (0.70, 0.62, 0.86)
    sk_ell(cr, x, yb - 170, 150, 230, 5, sid=sid, fill=col)
    # a tie
    sk_poly(cr, [(x - 18, yb - 360), (x + 18, yb - 360), (x + 26, yb - 180), (x, yb - 140), (x - 26, yb - 180)], 3, sid=sid + 1,
            fill=(0.30, 0.35, 0.60))
    hx, hy = x, yb - 540
    for k, (sh, tgt, dflt) in enumerate((((x - 120, yb - 330), larm, (x - 190, CTOP - 10)), ((x + 120, yb - 330), rarm, (x + 190, CTOP - 10)))):
        b = tgt if tgt is not None else dflt
        m = ((sh[0] + b[0]) / 2 + (-30 if k == 0 else 30), (sh[1] + b[1]) / 2 + 30)
        sketch_line(cr, [sh, m, b], 12, sid=sid + 2 + k, amp=0.2)
        sk_circ(cr, b[0], b[1], 24, 4, sid=sid + 4 + k, fill=col)
    sk_ell(cr, hx, hy, 175, 150, 5, sid=sid + 6, fill=col)
    for d in (-1, 1):   # little ear-fins
        sk_poly(cr, [(hx + d * 165, hy - 20), (hx + d * 230, hy - 80), (hx + d * 175, hy + 30)], 4, sid=sid + 7 + (d > 0), fill=col)
    for i, ex in enumerate((-80, 0, 80)):
        cx, cy = hx + ex, hy - 30 - (14 if i == 1 else 0)
        sk_circ(cr, cx, cy, 34, 4, sid=sid + 10 + i, fill=(1, 1, 1))
        cr.arc(cx + look[0] * 12, cy + look[1] * 10, 14, 0, 2 * math.pi); cr.set_source_rgb(0.05, 0.05, 0.06); cr.fill()
        lid = 0.55 + 0.45 * eyes[i]   # bored half-lids
        cr.save(); cr.arc(cx, cy, 33, 0, 2 * math.pi); cr.clip()
        cr.rectangle(cx - 40, cy - 40, 80, 80 * lid); cr.set_source_rgb(*col); cr.fill(); cr.restore()
        cr.move_to(cx - 33, cy - 33 + 66 * lid); cr.line_to(cx + 33, cy - 33 + 66 * lid)
        cr.set_line_width(4); cr.set_source_rgb(*E48.INKC); cr.stroke()
    if mouth > 0.05:
        sk_ell(cr, hx, hy + 75, 22, 14 * mouth, 3, sid=sid + 20, fill=(0.25, 0.1, 0.15))
    else:
        sketch_line(cr, [(hx - 30, hy + 80), (hx + 30, hy + 76)], 4, sid=sid + 20, amp=0.1)

def big_stamp(cr, x, y, s=2.0):
    O.draw_stamp(cr, x, y, s)

def closed_sign(cr, x, sid=60400):
    sketch_line(cr, [(x, CTOP), (x - 60, CTOP - 150)], 5, sid=sid, amp=0.1)
    sketch_line(cr, [(x, CTOP), (x + 60, CTOP - 150)], 5, sid=sid + 1, amp=0.1)
    sk_rect(cr, x - 120, CTOP - 260, x + 120, CTOP - 120, 4, sid=sid + 2, fill=(0.95, 0.30, 0.30))
    draw_text(cr, "CLOSED", x, CTOP - 190, 54, color=(255, 255, 255))

def display(cr, t, sid=60500):
    x, y = DISP
    sk_rect(cr, x - 330, y - 150, x + 330, y + 150, 6, sid=sid, fill=(0.12, 0.12, 0.14))
    draw_text(cr, "NOW SERVING", x, y - 95, 50, color=(230, 230, 230))
    if t >= T_NEXT:
        draw_text(cr, "NEXT", x, y + 40, 150, color=(255, 70, 60))
    else:
        draw_text(cr, fmt(serving(t)), x, y + 40, 128 if serving(t) >= 1000 else 150, color=(255, 70, 60))
    if T_DING <= t < T_DING + 0.4 or T_NEXT <= t < T_NEXT + 0.4:
        t0 = T_DING if t < T_NEXT else T_NEXT
        L.burst_lines(cr, x, y, (t - t0) / 0.4, r0=360, r1=470, n=10, sid=sid + 5)

def earth_small(cr, x, y, r, ph):
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgb(0.30, 0.55, 0.88); cr.fill()
    cr.save(); cr.arc(x, y, r, 0, 2 * math.pi); cr.clip()
    for k in range(5):
        a = ((ph + k * 0.21) % 1.0)
        cx = x - r * 1.3 + 2.6 * r * a
        cy = y + r * (0.6 * math.sin(k * 2.3))
        cr.save(); cr.translate(cx, cy); cr.scale(1.5, 0.9); cr.arc(0, 0, r * (0.18 + 0.06 * (k % 3)), 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.35, 0.68, 0.35, 0.9); cr.fill()
    sh = (ph * 3) % 2.0 - 1.0     # day/night: a shadow sweeping across
    cr.arc(x + sh * 2.2 * r, y, r * 1.2, 0, 2 * math.pi); cr.set_source_rgba(0.0, 0.02, 0.08, 0.6); cr.fill()
    cr.restore()
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_line_width(4); cr.set_source_rgb(*E48.INKC); cr.stroke()

def porthole(cr, t, sid=60600):
    x, y, R = PORT
    cr.arc(x, y, R, 0, 2 * math.pi); cr.set_source_rgb(0.02, 0.02, 0.06); cr.fill()
    rr = random.Random(4)
    for i in range(30):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0, R * 0.95)
        cr.rectangle(x + d * math.cos(a), y + d * math.sin(a), 5, 5)
    cr.set_source_rgba(1, 1, 0.9, 0.9); cr.fill()
    earth_small(cr, x + 20, y + 10, R * 0.45, spin_phase(t))
    sk_circ(cr, x, y, R, 14, sid=sid, fill=None, color=(0.55, 0.57, 0.62))
    sk_circ(cr, x, y, R + 22, 5, sid=sid + 1, fill=None)
    for j in range(8):
        a = j * math.pi / 4
        cr.new_sub_path(); cr.arc(x + (R + 11) * math.cos(a), y + (R + 11) * math.sin(a), 6, 0, 2 * math.pi)
    cr.set_source_rgb(0.4, 0.4, 0.45); cr.fill()

def wall_clock(cr, t, sid=60700):
    x, y, R = CLOCK
    sk_circ(cr, x, y, R, 6, sid=sid, fill=(1, 1, 1))
    for j in range(12):
        a = j * math.pi / 6
        sketch_line(cr, [(x + 0.8 * R * math.cos(a), y + 0.8 * R * math.sin(a)), (x + 0.92 * R * math.cos(a), y + 0.92 * R * math.sin(a))],
                    3, sid=sid + 1 + j, amp=0.05)
    ph = spin_phase(t) * 12
    for L_, a, w in ((0.55, ph * 2 * math.pi / 12 - math.pi / 2, 7), (0.8, ph * 2 * math.pi - math.pi / 2, 5)):
        sketch_line(cr, [(x, y), (x + L_ * R * math.cos(a), y + L_ * R * math.sin(a))], w, sid=sid + 20 + w, amp=0.05)

def machine(cr, t, sid=60800):
    x0, x1 = OX - 140, OX + 60
    sketch_line(cr, [((x0 + x1) / 2, FLOOR_Y), ((x0 + x1) / 2, FLOOR_Y - 500)], 14, sid=sid, amp=0.05)
    sk_ell(cr, (x0 + x1) / 2, FLOOR_Y, 90, 16, 4, sid=sid + 1, fill=(0.55, 0.55, 0.6))
    sk_rect(cr, x0, FLOOR_Y - 780, x1, FLOOR_Y - 500, 5, sid=sid + 2, fill=(0.88, 0.22, 0.22))
    draw_text(cr, "TAKE A", (x0 + x1) / 2, FLOOR_Y - 720, 40, color=(255, 255, 255))
    draw_text(cr, "NUMBER", (x0 + x1) / 2, FLOOR_Y - 675, 40, color=(255, 255, 255))
    if t < T_RIP:
        sk_rect(cr, x0 - 60, FLOOR_Y - 625, x0 + 4, FLOOR_Y - 575, 3, sid=sid + 3, fill=(1.0, 0.97, 0.80))
    else:
        sk_rect(cr, x0 - 14, FLOOR_Y - 625, x0 + 4, FLOOR_Y - 575, 3, sid=sid + 3, fill=(1.0, 0.97, 0.80))

def chairs(cr, t, sid=60900):
    for i, cx in enumerate(CHAIR_X):
        sk_rect(cr, cx - 75, FLOOR_Y - 640, cx + 75, FLOOR_Y - 330, 4, sid=sid + i * 5, fill=(0.35, 0.55, 0.75))
        sk_rect(cr, cx - 80, FLOOR_Y - 340, cx + 80, FLOOR_Y - 290, 4, sid=sid + i * 5 + 1, fill=(0.35, 0.55, 0.75))
        for d in (-1, 1):
            sketch_line(cr, [(cx + d * 65, FLOOR_Y - 290), (cx + d * 70, FLOOR_Y)], 6, sid=sid + i * 5 + 2 + (d > 0), amp=0.05)

def door(cr, t, sid=61000):
    """the airlock door on the left wall; slides open for the button (babies with tickets packed in the doorway)."""
    x = DOOR_X; w = 420; h = 1080
    op = smooth(ramp(t, T_DOOR0, T_DOOR1)) if t < CUT_ASK - FR else 0.0
    if mode(t) == "enter" and t < CUT_OFF + 0.9:
        op = 1.0 - smooth(ramp(t, CUT_OFF + 0.5, CUT_OFF + 0.9))
    sk_rect(cr, x - w / 2 - 50, FLOOR_Y - h - 50, x + w / 2 + 50, FLOOR_Y, 6, sid=sid, fill=(0.60, 0.62, 0.68))
    cr.rectangle(x - w / 2, FLOOR_Y - h, w, h); cr.set_source_rgb(0.02, 0.02, 0.06); cr.fill()
    cr.rectangle(x - w / 2, FLOOR_Y - 160, w, 160); cr.set_source_rgb(0.72, 0.72, 0.74); cr.fill()
    if op > 0.01 and t >= T_DOOR0 - 0.1 and t < CUT_ASK - FR:
        rr = random.Random(31)
        for row in range(6):
            for c in range(3):
                bx = x - 130 + 130 * c + rr.uniform(-15, 15); by = FLOOR_Y - 120 - 170 * row + rr.uniform(-10, 10)
                bl = 1.0 if (row * 3 + c + int(t * 3)) % 8 == 0 else 0.0
                baby(cr, bx, by - 40, s=0.95, sid=61100 + (row * 3 + c) * 12, look=(1.0, 0.0), blink=bl,
                     curl_k=0.4 * math.sin(t * 4 + row + c))
                ticket(cr, bx + 30, by + 30, s=0.28, text="1,000,000" if (row + c) % 2 else "1,000,001", ang=-0.2, sid=61400 + row * 3 + c)
    pw = w / 2 * (1 - op)
    if pw > 2:
        for d in (-1, 1):
            xa = x - w / 2 if d < 0 else x + w / 2 - pw
            sk_rect(cr, xa, FLOOR_Y - h, xa + pw, FLOOR_Y, 4, sid=sid + 2 + (d > 0), fill=(0.82, 0.83, 0.87))
            sketch_line(cr, [(xa + pw * 0.5, FLOOR_Y - h + 80), (xa + pw * 0.5, FLOOR_Y - 80)], 3, sid=sid + 4 + (d > 0), amp=0.1, alpha=0.4)
    draw_text(cr, "AIRLOCK", x, FLOOR_Y - h - 90, 44, color=(60, 60, 70))

def office_room(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 200, vy0 - 200, vx1 - vx0 + 400, FLOOR_Y - vy0 + 200); cr.set_source_rgb(0.92, 0.92, 0.94); cr.fill()
    ceil = FLOOR_Y - 1700
    cr.rectangle(vx0 - 200, vy0 - 200, vx1 - vx0 + 400, ceil - vy0 + 200); cr.set_source_rgb(0.80, 0.81, 0.85); cr.fill()
    sketch_line(cr, [(vx0 - 200, ceil), (vx1 + 200, ceil)], 5, sid=62000, amp=0.3)
    k0 = int(math.floor((vx0 - OX) / 420.0)) - 1; k1 = int(math.ceil((vx1 - OX) / 420.0)) + 1
    for k in range(k0, k1 + 1):     # wall panels + ceiling lights
        xx = OX + k * 420.0
        sketch_line(cr, [(xx, ceil), (xx, FLOOR_Y)], 3, sid=62010 + k % 13, amp=0.2, alpha=0.35)
        if k % 2 == 0:
            sk_rect(cr, xx + 90, ceil - 40, xx + 330, ceil - 10, 3, sid=62030 + k % 7, fill=(1.0, 1.0, 0.92))
    cr.rectangle(vx0 - 200, FLOOR_Y - 140, vx1 - vx0 + 400, 140); cr.set_source_rgb(0.78, 0.79, 0.83); cr.fill()
    cr.rectangle(vx0 - 200, FLOOR_Y, vx1 - vx0 + 400, vy1 - FLOOR_Y + 400); cr.set_source_rgb(0.80, 0.80, 0.83); cr.fill()
    for k in range(k0 * 2, k1 * 2 + 2):   # floor tiles
        xx = OX + k * 210.0
        sketch_line(cr, [(xx, FLOOR_Y), (xx - 300, vy1 + 200)], 2.5, sid=62050 + k % 11, amp=0.2, alpha=0.3)
    sketch_line(cr, [(vx0 - 200, FLOOR_Y), (vx1 + 200, FLOOR_Y)], 6, sid=62001, amp=0.3)
    # the sign
    sk_rect(cr, OX - 820, FLOOR_Y - 1560, OX - 120, FLOOR_Y - 1400, 5, sid=62100, fill=(0.20, 0.30, 0.55))
    draw_text(cr, "LUNAR OFFICE", OX - 470, FLOOR_Y - 1510, 60, color=(255, 255, 255))
    draw_text(cr, "OF NAMES", OX - 470, FLOOR_Y - 1445, 60, color=(255, 255, 255))
    door(cr, t)
    wall_clock(cr, t)
    porthole(cr, t)
    display(cr, t)
    machine(cr, t)
    chairs(cr, t)
    if t >= CUT_ASK - FR:   # the babies have taken the waiting chairs (tickets in hand)
        for i, cx in enumerate(CHAIR_X):
            if i == 1 and False: continue
            bl = 1.0 if (i + int(t * 2.2)) % 9 == 0 else 0.0
            baby(cr, cx, FLOOR_Y - 455, s=1.0, sid=62200 + i * 12, look=(0.3, 0.0), blink=bl, curl_k=0.4 * math.sin(t * 3 + i))
            ticket(cr, cx + 40, FLOOR_Y - 370, s=0.3, text=fmt(1000000 + i), ang=-0.15, sid=62300 + i)

def clerk_state(t):
    st = dict(larm=None, rarm=None, eyes=(0.0, 0.0, 0.0), look=(-0.8, 0.2), mouth=0.0)
    if mode(t) == "clerk":
        st["look"] = (1.0, 0.3)
        # the hand creeps toward CLOSED, stops at the DING, retracts
        u = smooth(ramp(t, CUT_CLERK + 0.15, T_DING - 0.05)) * (1 - smooth(ramp(t, T_DING + 0.2, T_DING + 0.6)))
        st["rarm"] = (lerp(CLX + 190, CLOSED_X - 10, u), lerp(CTOP - 10, CTOP - 330, min(1.0, u * 2.5)))
        if t >= T_DING: st["look"] = (-0.6, -1.0)
    if mode(t) == "counter":
        for i, te in enumerate((T_EYE3, T_EYE3 + 0.15, T_EYE3 + 0.3)):
            if te <= t < te + 0.14:
                e = list(st["eyes"]); e[i] = 1.0; st["eyes"] = tuple(e)
        if T_FORM - 0.5 <= t < T_FORM + 0.2:   # heaves the form up from under the counter
            u = smooth(ramp(t, T_FORM - 0.5, T_FORM - 0.1))
            st["larm"] = (lerp(CLX - 190, STACK_X + 90, u), CTOP - 10 - 40 * math.sin(math.pi * u))
            st["rarm"] = (lerp(CLX + 190, STACK_X + 150, u), CTOP - 10)
        if W0 <= t < W1:
            st["look"] = (-1.0, 0.1 + 0.1 * math.sin(t * 5))
        if T_READP <= t < T_RAISE:
            st["look"] = (-0.4 + 0.6 * ((t - T_READP) * 2.2 % 1.0), 0.8)
            st["larm"] = (CLX - 120, CTOP - 120)
        if T_RAISE <= t < T_FALL0 + 1.0:
            if t < T_SLAM - 0.12:
                u = smooth(ramp(t, T_RAISE, T_RAISE + 0.6))
                st["rarm"] = (lerp(CLX + 190, CLX + 40, u), lerp(CTOP - 10, CTOP - 1050, u) + 10 * math.sin(t * 9) * u)
                st["look"] = (0.0, -1.0) if t < T_RAISE + 1.0 else (-0.5, 0.8)
            elif t < T_SLAM:
                u = ramp(t, T_SLAM - 0.12, T_SLAM, "inn")
                st["rarm"] = (lerp(CLX + 40, CLX - 260, u), lerp(CTOP - 1050, CTOP - 230, u))
            elif t < T_SHOWP:
                st["rarm"] = (CLX - 260, CTOP - 230)
            else:   # holds the APPROVED page up for us
                u = smooth(ramp(t, T_SHOWP, T_SHOWP + 0.25))
                st["rarm"] = (lerp(CLX - 260, CLX + 300, u), lerp(CTOP - 230, CTOP - 560, u))
                st["look"] = (0.0, 0.0)
        if T_FALL0 - 0.2 <= t < T_POP:
            st["look"] = (-1.0, 0.6); st["eyes"] = (0.0, 0.0, 0.0)
        if T_STICK0 <= t < T_STICK + 0.4:
            u = smooth(ramp(t, T_STICK0, T_STICK))
            st["larm"] = (lerp(CLX - 190, BABY_C[0] + 10, u), lerp(CTOP - 10, BABY_C[1] + 70, u))
        if T_NEXT <= t:
            st["look"] = (-1.0, 0.0)
    if mode(t) == "ask":
        st["look"] = (-1.0, 0.2) if t < T_ASK + 6.9 else (0.0, 0.0)
        if (int(t * 10) % 41) == 0: st["eyes"] = (1.0, 1.0, 1.0)
    return st

def counter_front(cr, t, sid=62500):
    sk_rect(cr, CNT0, CTOP, CNT1, FLOOR_Y, 6, sid=sid, fill=(0.62, 0.66, 0.74))
    sk_rect(cr, CNT0 - 20, CTOP - 24, CNT1 + 20, CTOP + 10, 5, sid=sid + 1, fill=(0.85, 0.86, 0.9))
    draw_text(cr, "NAMES", (CNT0 + CNT1) / 2 + 150, CTOP + 200, 80, color=(255, 255, 255))

def stack(cr, t, sid=62600):
    h = stack_h(t)
    if h <= 0: return
    x = STACK_X; w = 280
    yb = CTOP - 24
    if t < T_FORM + 0.08:   # dropping in
        pass
    sk_rect(cr, x - w / 2, yb - h, x + w / 2, yb, 5, sid=sid, fill=SHEET)
    n = int(h / 22)
    for j in range(1, n):
        yy = yb - h * j / n
        cr.move_to(x - w / 2 + 6, yy); cr.line_to(x + w / 2 - 6, yy)
    cr.set_line_width(1.6); cr.set_source_rgba(0.45, 0.45, 0.5, 0.5); cr.stroke()
    if h > 300:
        sk_rect(cr, x - w / 2 - 6, yb - h + 30, x + w / 2 + 6, yb - h + 270, 4, sid=sid + 1, fill=(1.0, 0.95, 0.70))
        draw_text(cr, "FORM 7-B", x, yb - h + 75, 48, color=(40, 40, 60))
        draw_text(cr, "TO NAME", x, yb - h + 130, 44, color=(40, 40, 60))
        draw_text(cr, "A BABY", x, yb - h + 175, 44, color=(40, 40, 60))
        draw_text(cr, "4,000 PAGES", x, yb - h + 235, 40, color=(190, 30, 30))

def tower(cr, t, sid=62700, ang=0.0):
    h = tower_h(t)
    if t >= T_FALL0: h = TOWER_H
    if h < 6: return
    x = TOWER_X; w = 260
    cr.save(); cr.translate(x, FLOOR_Y); cr.rotate(ang)
    sway = 0.0
    if t >= T_SWAY and t < T_FALL0:
        sway = 0.015 * math.sin(t * 5) + (0.05 * math.sin((t - T_WOB) * 9) * (1 if t >= T_WOB else 0))
    cr.rotate(sway)
    n = max(1, int(h / 26))
    for j in range(n):
        yy = -h * (j + 1) / n
        off = 10 * math.sin(j * 1.7) + 6 * math.sin(j * 0.6)
        sk_rect(cr, -w / 2 + off, yy, w / 2 + off, yy + h / n, 2, sid=sid + j % 40, fill=SHEET, amp=0.2)
    cr.restore()

def counter_world(cr, t):
    office_room(cr, t)
    if not (T_FALL0 <= t < T_POP + 30) or mode(t) not in ("counter", "ask"):
        tower(cr, t)
    st = clerk_state(t)
    clerk_alien(cr, CLX, t, **st)
    counter_front(cr, t)
    if t < T_FORM or mode(t) in ("clerk", "wait", "enter"):
        closed_sign(cr, CLOSED_X)
    else:
        closed_sign(cr, CLOSED_X)
    if mode(t) in ("counter",) and t >= T_FORM - 0.05:
        if t < T_FORM:
            pass
        else:
            stack(cr, t)
    if mode(t) in ("counter", "ask"):
        ticket(cr, CNT0 + 120, CTOP - 30, s=0.4, ang=0.05, sid=62800)
    # the stamp in the clerk's hand
    if mode(t) == "counter" and T_RAISE <= t < T_SHOWP:
        hx, hy = st["rarm"]
        big_stamp(cr, hx, hy + 60, 2.2)
    if mode(t) == "counter" and T_SLAM <= t < T_SLAM + 0.35:
        L.burst_lines(cr, CLX - 260, CTOP - 40, (t - T_SLAM) / 0.35, r0=160, r1=320, n=12, sid=62850)
    if mode(t) == "counter" and t >= T_SHOWP:   # the approved page (held up, then kept on the counter)
        if t < T_FALL0 + 1.0:
            hx, hy = st["rarm"]; page_approved(cr, hx + 60, hy - 120, 1.0)
        else:
            page_approved(cr, CLX + 330, CTOP - 170, 0.7)
    if mode(t) == "ask":
        page_approved(cr, CLX + 300, CTOP - 170, 0.7)

def page_approved(cr, x, y, s=1.0, k=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    sk_rect(cr, -130, -170, 130, 170, 4, sid=62900, fill=SHEET)
    draw_text(cr, "NAME:", -40, -100, 40, color=(40, 40, 60))
    draw_text(cr, "BUB", 10, -30, 90, color=(30, 50, 170))
    cr.save(); cr.rotate(-0.25)
    sk_rect(cr, -120, 20, 120, 110, 5, sid=62901, fill=None, color=(0.85, 0.12, 0.12))
    draw_text(cr, "APPROVED", 0, 65, 46, color=(210, 30, 30))
    cr.restore(); cr.restore()

# ================================================================ the opening (top of the pile, day 48)
SURF_X0 = HXA + 100.0
def pile_y(x):
    u = max(-1.0, min(1.0, (x - SURF_X0) / 1500.0))
    return FLOOR_Y + 1400 - 1410 * (1 - u * u) ** 0.7

def slide_off(t):
    if t < SLIDE0: return 0.0, 0.0, 0.0
    u = ramp(t, SLIDE0, SLIDE1, "linear") ** 1.8
    dx = 1600 * u
    x = HXA + dx
    y = pile_y(x) - pile_y(HXA)
    if x > SURF_X0 + 1500: y += 0
    e = 6.0
    slope = (pile_y(x + e) - pile_y(x - e)) / (2 * e)
    return dx, y, math.atan(slope) * 0.8

def top_scene(cr, t):
    E48.top_world(cr, t)

def chosen_baby_pos(t, p):
    """the baby that boings his curl: hops up from the pile next to him, then he holds it."""
    if t < T_HOP:
        return (HXA + 280, FLOOR_Y - 20), 0.0
    if t < T_BOING0:
        u = ramp(t, T_HOP, T_BOING0)
        hx, hy = p["head"]
        return (lerp(HXA + 280, hx + 150, u), lerp(FLOOR_Y - 20, hy - 120, u) - 180 * math.sin(math.pi * u)), 0.3 * u
    if t < T_SCOOP:
        u = ramp(t, T_BOING0, T_SCOOP)
        hx, hy = p["head"]
        return (lerp(hx + 150, hx + 120, u), lerp(hy - 120, hy + 260, u * u)), 0.3
    lx, ly = p["lhand"]; rx, ry = p["rhand"]
    return ((lx + rx) / 2, (ly + ry) / 2 - 70), 0.0

# ================================================================ hooks
HAND = [None]
def hook_pre(t, p):
    m = mode(t)
    if m == "top" and T_SCOOP <= t < T_SIT:
        p["lhand"] = (p["hip"][0] - 70, p["hip"][1] - 140); p["rhand"] = (p["hip"][0] + 60, p["hip"][1] - 140)
        p["lelb"] = (p["hip"][0] - 140, p["hip"][1] - 230); p["relb"] = (p["hip"][0] + 120, p["hip"][1] - 230)
        p["lhand_t"] = p["rhand_t"] = "mitt"
    if m == "top" and T_BOING0 <= t < T_BOING0 + 0.7:
        p["curl"] = p.get("curl", 0.0) + 1.3 * math.sin((t - T_BOING0) * 22) * (1 - ramp(t, T_BOING0, T_BOING0 + 0.7))
    if m == "enter" and T_HEADPOP <= t < T_HEADPOP + 0.6:
        p["curl"] = p.get("curl", 0.0) + 1.0 * math.sin((t - T_HEADPOP) * 22) * (1 - ramp(t, T_HEADPOP, T_HEADPOP + 0.6))
    if m == "counter" and W0 <= t < W1:   # scribbling: faster and bigger as it speeds up
        sp = 0.4 + 1.6 * ramp(t, W0, W_FAST + 3.0)
        x, y = p["rhand"]
        p["rhand"] = (x + 26 * sp * math.sin(t * 20 * sp), y + 9 * sp * math.sin(t * 31 * sp))
        if t >= T_BLOW - 0.15 and t < T_BLOW + 0.4:
            p["open"] = 0.5
    if m == "counter" and T_CURL <= t < T_CURL + 0.9:
        p["curl"] = p.get("curl", 0.0) + 1.6 * (1 - ramp(t, T_CURL + 0.4, T_CURL + 0.9)) * (0.8 + 0.2 * math.sin((t - T_CURL) * 30))
    return p

def hook_post(t, p):
    m = mode(t)
    if m == "top":
        dx, dy, ang = slide_off(t)
        if dx or dy:
            cx, cy = p["hip"]
            c, s_ = math.cos(ang), math.sin(ang)
            for k in L.JOINTS:
                ox, oy = p[k][0] - cx, p[k][1] - cy
                p[k] = (cx + ox * c - oy * s_ + dx, cy + ox * s_ + oy * c + dy)
            p["nowalk"] = 1.0
    if m == "counter" and T_FALL1 <= t:
        if t < T_POP:
            sh = 0.0
        else:
            rise = E48.back_out(ramp(t, T_POP, T_POP + 0.3))
            sh = -300.0 * rise
        for k in L.JOINTS: p[k] = (p[k][0], p[k][1] + sh)
        p["nowalk"] = 1.0
    HAND[0] = p["rhand"]
    return p

# ================================================================ props
def drift(cr, t, x, h, w, sid=63000):
    """the paper drift (an avalanche of sheets) - dome of paper, sheets on its surface."""
    if h <= 5: return
    pts = []
    for i in range(31):
        u = -1 + 2 * i / 30
        pts.append((x + w * u, FLOOR_Y + 30 - h * (1 - u * u) ** 0.8))
    sk_poly(cr, pts, 5, sid=sid, fill=SHEET, amp=0.3)
    rr = random.Random(7)
    for j in range(46):
        u = rr.uniform(-0.95, 0.95)
        yy = FLOOR_Y + 30 - h * (1 - u * u) ** 0.8 + rr.uniform(10, 0.9 * h * (1 - u * u) ** 0.8)
        sheet(cr, x + w * u, yy, 150, 110, ang=rr.uniform(-0.8, 0.8), sid=sid + 1 + j % 30, lines=j % 2 == 0)

def drift_h(t):
    if t < T_FALL1: return 0.0
    return 1100 * smooth(ramp(t, T_FALL1, T_FALL1 + 0.25))

def props_main(cr, t, p, ly):
    m = mode(t)
    if m == "top":
        if ly == "back":
            st = dict(x=HXA - 330, yf=FLOOR_Y + 10, s=1.3, look=(0.6, 0.0), glow=0.9 + 0.1 * math.sin(t * 5), smile=1.0)
            larm = None
            if t >= SLIDE0 + 0.2:
                st["look"] = (1.0, 0.5)
                hx, hy = st["x"], st["yf"] - 345 * 1.3
                larm = None
                st["reach"] = (hx + 150 + 40 * math.sin(t * 12), hy - 160)    # waves him off
            E48.alien(cr, st["x"], st["yf"], st["s"], look=st["look"], glow=st["glow"], smile=1.0, larm=larm, reach=st.get("reach"))
            for i, (dx, dy) in enumerate(((-560, -10), (-160, 30), (640, -20), (480, 60), (820, 80), (-760, 120))):
                baby(cr, HXA + dx, FLOOR_Y + dy - 40, s=1.05, sid=56000 + i * 12, look=(0.0, -0.5),
                     blink=1.0 if (i + int(t * 2)) % 9 == 0 else 0.0, curl_k=0.5 * math.sin(t * 3 + i))
        if ly == "front":
            (bx, by), ang = chosen_baby_pos(t, p)
            baby(cr, bx, by, s=1.0, ang=ang, sid=63100, look=(-0.6, -0.4) if t < T_SCOOP else (0.0, -0.6), curl_k=0.0,
                 blink=1.0 if T_SCOOP + 0.8 <= t < T_SCOOP + 0.95 else 0.0)
            if T_BOING0 <= t < T_BOING0 + 0.3:
                hx, hy = p["head"]
                L.burst_lines(cr, hx, hy - 160, (t - T_BOING0) / 0.3, r0=40, r1=110, n=7, sid=63150)
        return
    if m == "enter":
        if ly == "front":
            if t < T_HEADPOP:
                lx, ly_ = p["lhand"]; rx, ry = p["rhand"]
                baby(cr, (lx + rx) / 2, (ly_ + ry) / 2 - 80, s=1.0, sid=63100, look=(0.6, 0.0))
            else:
                hx, hy = p["head"]
                u = E48.back_out(ramp(t, T_HEADPOP, T_HEADPOP + 0.3))
                baby(cr, hx, lerp(hy + 300, hy - 230, u), s=1.0, sid=63100, look=(0.0, 0.3 if t > T_SHOW else -0.3),
                     blink=1.0 if T_US1 + 0.2 <= t < T_US1 + 0.35 else 0.0)
            if t < SLIN1 + 0.1:   # a skid of dust off his butt
                k = 1 - ramp(t, SLIN1 - 0.2, SLIN1 + 0.1)
                for j in range(3):
                    O.draw_smoke_puff(cr, p["hip"][0] - 160 - 90 * j, FLOOR_Y - 30 - 20 * j, 50 + 10 * j, alpha=0.4 * k, dark=-0.2)
            if T_RIP <= t:
                hx, hy = p["rhand"]
                ticket(cr, hx + 30, hy - 80, s=0.9 if t >= T_SHOW else 0.5, ang=-0.08)
            if T_RIP <= t < T_RIP + 0.3:
                L.burst_lines(cr, OX - 160, FLOOR_Y - 600, (t - T_RIP) / 0.3, r0=40, r1=110, n=7, sid=63160)
        return
    if m == "wait":
        if ly == "front":
            hx, hy = p["head"]
            k = ramp(t, ACC0, ACC1)
            bl = 1.0 if (T_BLINK1 + 0.5 <= t < T_BLINK1 + 0.85) else 0.0
            baby(cr, hx, hy - 230 + 8 * k, s=1.0, sid=63100, look=(0.5, -0.3) if t < ACC0 else (0.0, 0.0), blink=bl)
            if t >= CUT_SIT + 0.05:
                rx, ry = p["rhand"]; ticket(cr, rx + 20, ry - 30, s=0.4, ang=0.3)
        return
    if m in ("counter", "ask"):
        if ly == "back":
            # Bub on the counter
            bx, by = BABY_C
            lk = (-1.0, 0.0)
            if W0 <= t < W1:
                lk = (-1.0 if int(t * (3 + 6 * ramp(t, W0, W1))) % 2 else -0.3, -0.6)
            if T_LOOKB <= t < CUT_INS2: lk = (-1.0, 0.2)
            if T_RAISE <= t < T_SLAM: lk = (0.4, -1.0)
            if T_FALL0 <= t < T_BLOOK: lk = (-1.0, 0.4)
            if T_BLOOK <= t < T_BUB - 0.1: lk = (0.0, 1.0)
            if T_BUB - 0.1 <= t: lk = (-1.0, 0.2)
            if T_NEXT + 0.3 <= t and m == "counter": lk = (-1.0, -0.2)
            if m == "ask": lk = (-0.6, 0.0)
            bl = 1.0 if (T_BBLINK + 0.2 <= t < T_BBLINK + 0.5) else 0.0
            baby(cr, bx, by, s=1.0, sid=63100, look=lk, blink=bl, curl_k=0.3 * math.sin(t * 3))
            if t >= T_STICK:
                name_tag(cr, bx, by + 80, s=0.36, ang=0.05, text="BUB")
            if T_STICK <= t < T_STICK + 0.3:
                L.burst_lines(cr, bx, by + 80, (t - T_STICK) / 0.3, r0=50, r1=120, n=8, sid=63170)
            if T_BUB <= t < T_BUB + 1.3 and m == "counter":
                k = E48.back_out(ramp(t, T_BUB, T_BUB + 0.25))
                O.draw_bubble(cr, bx - 60, by - 330, 340 * k + 1, 200 * k + 1, (bx - 10, by - 70), text="BUB." if k > 0.6 else None)
        if ly == "front" and m == "counter":
            # the pen
            if T_PEN + 2.1 <= t < T_FALL1:
                hx, hy = p["rhand"]
                smoke = ramp(t, T_SMOKE, T_SMOKE + 0.5) * (1 - ramp(t, T_BLOW + 0.6, T_BLOW + 1.4))
                burn = smooth(ramp(t, T_FIRE, T_FIRE + 0.2)) * (1 - smooth(ramp(t, T_BLOW, T_BLOW + 0.25)))
                pen(cr, hx + 6, hy - 10, ang=0.45 if t >= W0 else -0.3, burn=burn, t=t, smoke=smoke)
                if T_BLOW <= t < T_BLOW + 0.4:
                    O.draw_smoke_puff(cr, hx - 40 + 120 * ramp(t, T_BLOW, T_BLOW + 0.4), hy - 200, 30, alpha=0.6, dark=-0.3)
            # the page in front of him
            if W0 - 0.3 <= t < CUT_BACK2 + 0.3:
                sheet(cr, HC + 230, CTOP - 20, 220, 40, ang=0.0, sid=63200, lines=False)
            # flying pages (stack -> him -> tower)
            for i, pt in enumerate(PAGES):
                if pt - 0.25 <= t < pt + 0.45:
                    if t < pt:
                        u = ramp(t, pt - 0.25, pt)
                        x = lerp(STACK_X, HC + 230, u); y = lerp(CTOP - stack_h(t) - 30, CTOP - 40, u) - 120 * math.sin(math.pi * u)
                        sheet(cr, x, y, 200, 60, ang=0.3 * u, sid=63300 + i % 20, lines=False)
                    else:
                        u = ramp(t, pt, pt + 0.45)
                        x = lerp(HC + 200, TOWER_X, u)
                        y = lerp(CTOP - 60, FLOOR_Y - tower_h(t) - 30, u) - 520 * math.sin(math.pi * u)
                        sheet(cr, x, y, 220, 170, ang=4 * u + i, sid=63300 + i % 20)
            # the tower falls on him
            if T_FALL0 <= t < T_FALL1:
                ang = 1.5 * ramp(t, T_FALL0, T_FALL1, "inn")
                tower(cr, t, ang=ang)
            if T_FALL1 - 0.05 <= t:
                drift(cr, t, HC - 200, drift_h(t), 560)
                if t < T_FALL1 + 1.2:
                    u = ramp(t, T_FALL1, T_FALL1 + 1.2)
                    rr = random.Random(11)
                    for j in range(26):
                        a = rr.uniform(-2.6, -0.5); sp = rr.uniform(500, 1300)
                        sheet(cr, HC - 60 + math.cos(a) * sp * u, FLOOR_Y - 500 + math.sin(a) * sp * u + 900 * u * u,
                              150, 110, ang=rr.uniform(-3, 3) + 5 * u, sid=63400 + j)
                if T_POP <= t:   # a page on his head
                    hx, hy = p["head"]
                    sheet(cr, hx + 10, hy - 120, 170, 50, ang=-0.15, sid=63500, lines=False)
                if T_POP <= t < T_POP + 0.3:
                    hx, hy = p["head"]; L.burst_lines(cr, hx, hy - 30, (t - T_POP) / 0.3, r0=120, r1=220, n=9, sid=63510)
            if T_FALL1 <= t < T_FALL1 + 0.4:
                draw_text(cr, "FWUMP.", HC + 380, FLOOR_Y - 1150, 120, color=(60, 60, 70), alpha=1 - ramp(t, T_FALL1 + 0.1, T_FALL1 + 0.4))
            if T_SLAM <= t < T_SLAM + 0.45:
                draw_text(cr, "THUNK.", CLX - 330, CTOP - 520, 130, color=(200, 30, 30), alpha=1 - ramp(t, T_SLAM + 0.15, T_SLAM + 0.45))
        if ly == "front" and m == "ask":
            drift(cr, t, HC - 60 - 1100, 300, 500, sid=63600)
            rr = random.Random(5)
            for j in range(14):
                sheet(cr, HASK - 700 + 1300 * rr.random(), FLOOR_Y + 30 + 120 * rr.random(), 150, 50, ang=rr.uniform(-0.3, 0.3),
                      sid=63700 + j, lines=False)

def world(cr, t):
    m = mode(t)
    if m == "top": top_scene(cr, t)
    else: counter_world(cr, t)

# ---------------------------------------------------------------- the insert (the last page, full screen)
def insert_overlay(cr, t):
    if not insert_on(t): return
    cr.set_source_rgb(0.25, 0.26, 0.30); cr.paint()
    cr.save(); cr.translate(540, 1080); cr.rotate(-0.03)
    sk_rect(cr, -470, -700, 470, 760, 6, sid=64000, fill=SHEET)
    draw_text(cr, "FORM 7-B  -  PAGE 4,000 OF 4,000", 0, -560, 40, color=(90, 90, 110))
    for j in range(4):
        sketch_line(cr, [(-380, -470 + 60 * j), (380, -470 + 60 * j)], 3, sid=64010 + j, amp=0.2, alpha=0.3)
    draw_text(cr, "NAME OF BABY:", -40, -260, 86, color=(30, 30, 50))
    sketch_line(cr, [(-380, 300), (400, 300)], 5, sid=64020, amp=0.2)
    # the letters
    xs = (-230, -20, 190)
    tip = (-340, 120)
    if t >= CUT_INS2 - FR:
        for i, (lt, x) in enumerate(zip("BUB", xs)):
            if t >= LET[i]:
                k = ramp(t, LET[i], LET[i] + 0.35)
                cr.save(); cr.rectangle(x - 110, -100, 220 * k, 400); cr.clip()
                draw_text(cr, lt, x, 150, 300, color=(30, 50, 170)); cr.restore()
        if t >= T_DOT: draw_text(cr, ".", 330, 170, 300, color=(30, 50, 170))
        tip = (-330, 120)
        for i, x in enumerate(xs):
            if t >= LET[i]:
                k = ramp(t, LET[i], LET[i] + 0.35)
                tip = (x - 90 + 180 * k + 20 * math.sin(t * 40), 200 + 110 * math.sin(k * math.pi * 3))
        if t >= T_DOT: tip = (330, 250)
    else:
        tip = (-250 + 20 * math.sin(t * 3), 180 + 15 * math.sin(t * 2.3))   # hovers
    # the pen + his mitten
    px, py = tip
    cr.save(); cr.translate(px, py); cr.rotate(0.6)
    sk_rect(cr, -26, -380, 26, -40, 5, sid=64030, fill=(0.2, 0.2, 0.22))
    sk_poly(cr, [(-26, -40), (26, -40), (0, 10)], 4, sid=64031, fill=(0.9, 0.9, 0.9))
    cr.restore()
    hx, hy = px + 300 * math.sin(0.6), py - 300 * math.cos(0.6)
    sketch_line(cr, [(hx + 60, hy - 30), (hx + 700, hy + 120)], 10, sid=64041, amp=0.2)
    sk_ell(cr, hx, hy, 95, 75, 6, sid=64040, fill=(1, 1, 1))
    cr.restore()

def overlay_shake_dim(cr, t):
    insert_overlay(cr, t)

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=HXA - 540)
S.auto_blinks = True
S.floor = False
S.card("cr1ms0n_h0rnet", "Name one of them: bub", "0", t0=0.3)
CAM_A = cam(HXA + 60, 0.50, fs=1480)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)
S.background(world)
S.prop(props_main)
S.overlays.insert(0, overlay_shake_dim)

# ---------------------------------------------------------------- A: top of the pile
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_DOWN, "stand", "deadpan", dur=0.25, look=(0.3, 1.0), lid=0.3)
S.set(T_DOWN + 0.25, "stand", "deadpan", dur=0.3, look=(-0.6, 1.0), lid=0.3)
S.camera(T_DOWN, *cam(HXA + 160, 0.56, fs=1500), 0.8)
S.set(T_HOP, "stand", "deadpan", dur=0.2, turn=0.4, look=(1.0, 0.6), lid=0.25)
S.sfx(T_HOP, "boop", 0.03)
S.sfx(T_BOING0, "boing", 0.07)
S.set(T_BOING0 + 0.1, "stand", "deadpan", dur=0.15, look=(0.3, -1.0), lid=0.2)
S.set(T_SCOOP - 0.2, "stand", "deadpan", dur=0.3, turn=0.3, look=(0.4, 0.6), lid=0.35)
S.sfx(T_SCOOP, "pat", 0.05)
S.set(T_SIT, "sit_floor", "deadpan", dur=0.3, look=(1.0, 0.3), lid=0.35, nowalk=1.0)
S.sfx(T_SIT + 0.25, "thud", 0.05)
S.sfx(SLIDE0, "slide_down", 0.05, dur=0.8); S.sfx(SLIDE0, "whoosh", 0.05, dur=0.7)
S.camera(SLIDE0, *cam(HXA + 700, 0.50, fs=1250), SLIDE1 - SLIDE0, "inn")

# ---------------------------------------------------------------- B: the Lunar Office of Names - slides in
CAM_B = cam(OX - 620, 0.56, fs=1520)
S.cut(CUT_OFF - FR, cam=CAM_B, x=OX - 1500 - 540)
S.x = OX - 1500 - 540
S.set(CUT_OFF - FR, "sit_floor", "deadpan", dur=0.0, look=(1.0, 0.0), lid=0.35, nowalk=1.0)
S.xkeys.append((CUT_OFF, HT - 540, SLIN1 - CUT_OFF, "out")); S.x = HT - 540
S.sfx(CUT_OFF, "skid", 0.06, dur=0.9)
S.sfx(CUT_OFF + 0.55, "whoosh", 0.03, dur=0.3)
S.sfx(T_HEADPOP, "boing", 0.05)
S.set(T_HEADPOP + 0.05, "sit_floor", "dead_stare", dur=0.2, look=(0.0, 0.0), nowalk=1.0)
S.set(T_STAND, "crouch", "deadpan", dur=0.25, lid=0.35)
S.set(T_STAND + 0.3, "stand", "deadpan", dur=0.25, turn=0.4, look=(1.0, 0.2), lid=0.35)
S.set(T_REACH, "tick_reach", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.4), lid=0.4)
S.sfx(T_RIP, "tok", 0.05); S.sfx(T_RIP + 0.02, "skid", 0.03, dur=0.15)
S.set(T_SHOW - 0.05, "hold_up", "deadpan", dur=0.25, turn=0.2, look=(0.5, -0.3), lid=0.4)
S.camera(T_SHOW, *cam(HT + 80, 0.80, fs=1560), 0.5)
S.set(T_EYES, "hold_up", "deadpan", dur=0.12, turn=0.2, look=(1.0, -1.0), lid=0.2)
S.camera(T_DISP - 0.1, *cam(OX + 330, 0.47, fs=1540), 0.7)
S.set(T_DISP, "hold_up", "deadpan", dur=0.3, turn=0.6, look=(1.0, -1.0), lid=0.15, tilt=-0.08)
S.set(T_CHAIRS, "hold_up", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.3), lid=0.3)
S.set(T_US1, "hold_up", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# ---------------------------------------------------------------- C: waiting in the chair
S.cut(CUT_SIT - FR, cam=cam(HS + 250, 0.55, fs=1520), x=HS - 540)
S.x = HS - 540
S.set(CUT_SIT - FR, "sit_chair", "deadpan", dur=0.0, look=(0.6, -0.8), lid=0.35, nowalk=1.0)
for k in range(4): S.sfx(CUT_SIT + 0.6 + 0.35 * k, "ding", 0.015)
S.set(ACC0 - 0.3, "sit_chair", "deadpan", dur=0.4, look=(0.0, 0.0), lid=0.4, nowalk=1.0)
S.camera(ACC0, *cam(HS + 380, 0.45, fs=1540), 0.6)
S.camera(ACC0 + 0.6, *cam(HS + 340, 0.52, fs=1540), ACC1 - ACC0 - 0.6, "linear")
S.set(ACC0 + 1.0, "sit_chair", "deadpan", dur=3.0, look=(0.0, 0.0), lid=0.55, lean=0.08, nowalk=1.0)
S.set(T_BLINK1, "sit_chair", "deadpan", dur=0.6, look=(0.0, 0.0), lid=0.95, lean=0.08, nowalk=1.0)
S.set(T_BLINK1 + 0.9, "sit_chair", "deadpan", dur=0.5, look=(0.0, 0.0), lid=0.55, lean=0.1, nowalk=1.0)
tt = ACC0
while tt < ACC1:     # the counter ticking, faster and faster
    S.sfx(tt, "tick", 0.025); tt += max(0.05, 0.35 * (1 - ramp(tt, ACC0, ACC1)) ** 2)
S.sfx(ACC1, "ding", 0.03)
S.set(ACC1, "sit_chair", "deadpan", dur=0.2, look=(1.0, -0.9), lid=0.1, lean=0.0, nowalk=1.0)
S.sfx(15.9, "ding", 0.03)

# ---------------------------------------------------------------- D: the clerk's hand + the CLOSED sign
S.cut(CUT_CLERK - FR, cam=cam(OX + 1220, 0.52, fs=1560))
hb = CUT_CLERK + 0.05; gap = 0.36
while hb < T_DING:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.11, "thud", 0.035); hb += gap; gap = max(0.24, gap * 0.9)
S.sfx(T_998, "ding", 0.03)
S.sfx(T_DING, "ding", 0.10)

# ---------------------------------------------------------------- E: the counter
CAM_E = cam(OX + 980, 0.52, fs=1500)
S.cut(CUT_COUNTER - FR, cam=CAM_E, x=HC - 540)
S.x = HC - 540
S.set(CUT_COUNTER - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, -0.2), lid=0.35)
S.sfx(T_EYE3, "blink", 0.03); S.sfx(T_EYE3 + 0.15, "blink", 0.03); S.sfx(T_EYE3 + 0.3, "blink", 0.03)
S.sfx(T_FORM, "thud", 0.30); S.shake(T_FORM, 0.35, 12)
S.set(T_LOOKUP, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -1.0), lid=0.1, tilt=-0.1)
S.camera(T_LOOKUP, *cam(OX + 980, 0.46, fs=1440), 0.6)
S.set(T_US2, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.camera(T_US2, *CAM_E, 0.5)
S.t = T_PEN
deadpan_pull(S, T_PEN, "pen0", lambda cr, x, y, s, t, p: pen(cr, x, y - 20, ang=-0.3) if t < T_PEN + 2.1 + 0.05 else None, (0, 0),
             held=True)
S.set(W0 - 0.3, "write", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.9), lid=0.4)
S.sfx(W0, "scribble", 0.04, dur=1.0)
for i, pt in enumerate(PAGES):
    if i < 14 or i % 3 == 0: S.sfx(pt, "flip", 0.03 if i < 8 else 0.02)
S.sfx(W0 + 1.0, "scribble", 0.04, dur=W1 - W0 - 1.0)
S.set(W_FAST, "write", "deadpan", dur=0.6, turn=0.6, look=(1.0, 0.9), lid=0.25, lean=0.05)
S.camera(W_FAST, *cam(OX + 900, 0.50, fs=1520), W1 - W_FAST, "linear")
S.sfx(T_FIRE, "whoosh", 0.03, dur=0.3)
S.set(T_BLOW - 0.2, "write", "deadpan", dur=0.15, turn=0.4, look=(1.0, -0.6), lid=0.3, lean=0.05)
S.sfx(T_BLOW, "poof", 0.04)
S.set(T_BLOW + 0.4, "write", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.9), lid=0.25, lean=0.05)
S.set(W1, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.8), lid=0.35)
hb = W1 + 0.05; gap = 0.42
while hb < CUT_INS1 + 0.7:
    S.sfx(hb, "thud", 0.045); S.sfx(hb + 0.11, "thud", 0.03); hb += gap
# insert 1 (overlay) / back: looks at the baby
S.set(CUT_BACK1 - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.8), lid=0.35)
S.cut(CUT_BACK1 - FR, cam=cam(OX + 800, 0.70, fs=1560))
S.set(T_LOOKB, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.2), lid=0.3)
S.set(T_BBLINK, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.2), lid=0.95)
S.set(T_BBLINK + 0.3, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.2), lid=0.3)
S.cut(CUT_INS2 - FR)
for x in LET: S.sfx(x, "scribble", 0.05, dur=0.35)
S.sfx(T_DOT, "tok", 0.05)
# back: hands it over, the stamp
S.cut(CUT_BACK2 - FR, cam=CAM_E)
S.set(CUT_BACK2 - FR, "hand_over", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.3), lid=0.35)
S.sfx(CUT_BACK2 + 0.05, "skid", 0.03, dur=0.2)
S.set(T_READP + 0.2, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.1), lid=0.35)
S.sfx(T_RAISE, "whoosh", 0.03, dur=0.5)
S.set(T_RAISE + 0.4, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -1.0), lid=0.1, tilt=-0.08)
S.camera(T_RAISE, *cam(OX + 1050, 0.44, fs=1420), 1.6)
hb = T_RAISE + 0.6; gap = 0.4
while hb < T_SLAM - 0.1:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.11, "thud", 0.035); hb += gap; gap = max(0.25, gap * 0.88)
S.sfx(T_SLAM, "thud", 0.45); S.sfx(T_SLAM + 0.02, "bonk", 0.06); S.shake(T_SLAM, 0.6, 22)
S.set(T_SLAM + 0.05, "stand", "deadpan", dur=0.1, ease="snap", turn=0.6, look=(1.0, 0.0), lid=0.0, eyescale=1.08)
S.camera(T_SLAM, *cam(OX + 900, 0.46, fs=1480), 0.4)
S.sfx(T_WOB, "skid", 0.02, dur=0.6)
S.set(T_TURN, "stand", "deadpan", dur=0.5, turn=-0.5, look=(-1.0, -0.8), lid=0.3)
S.sfx(T_FALL0, "whoosh", 0.08, dur=0.5)
S.sfx(T_FALL1, "thud", 0.25); S.sfx(T_FALL1 + 0.02, "poof", 0.12); S.shake(T_FALL1, 0.4, 14)
for k in range(8): S.sfx(T_FALL1 + 0.1 + 0.11 * k, "flip", 0.02)
S.set(T_FALL1, "stand", "deadpan", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(T_POP, "pop", 0.08)
S.set(T_POP + 0.3, "stand", "dead_stare", dur=0.2, look=(0.0, 0.0))
S.camera(T_POP - 0.2, *cam(OX + 820, 0.58, fs=1560), 0.6)
S.set(T_STICK0, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.1), lid=0.35)
S.sfx(T_STICK, "pat", 0.06)
S.sfx(T_BUB, "boop", 0.04); S.sfx(T_BUB + 0.12, "boop", 0.03)
S.set(T_BUB + 0.2, "stand", "deadpan", dur=0.15, turn=0.5, look=(1.0, -0.1), lid=0.0, eyescale=1.06)
S.sfx(T_CURL, "spring", 0.05)
S.set(T_SMILE, "stand", "deadpan", dur=0.4, turn=0.3, look=(0.6, 0.0), lid=0.25, mouth="auto", smile=0.18)
S.sfx(T_NEXT, "ding", 0.08)
S.camera(T_NEXT + 0.1, *cam(OX + 80, 0.36, fs=1540), 1.0)
S.sfx(T_DOOR0, "whoosh", 0.04, dur=0.6)
for k in range(5): S.sfx(T_DOOR0 + 0.4 + 0.15 * k, "boop", 0.015)
S.set(T_LOOKD, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.0), lid=0.3)
S.set(T_US3, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# ---------------------------------------------------------------- the ask (in the office)
S.cut(CUT_ASK - FR, cam=cam(HASK + 170, 0.48, fs=1480), x=HASK - 540)
S.x = HASK - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HASK + 160, 0.53, fs=1480), 3.0)
S.blink(8.0, 19.0, 27.4, 50.2)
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
        S.render("day049.mp4")

"""Day 58: Instagram @ariuk.0313: "Do leg". See BEATS.md.
IRON PIT (day 57): he reads the card, looks at his stick legs (they knock), runs out right past the NEVER SKIP LEG DAY poster.
CUT: THE STEPS - a city plaza, a 72 STEPS plaque, a bronze fists-up statue. The camera whips up the staircase: it goes into the
clouds. Three shaking steps. Then the climb, faster and faster to a blur (a pigeon, HALFWAY, a plane, the clouds). The top: hands on
knees, then arms up at sunrise. He turns to go down: jelly legs, they fold, he tumbles down the whole thing, slides across the plaza
and bonks the statue. DING: the elevator. The pigeon walks out. The ask at the bottom of the steps.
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
_spec = importlib.util.spec_from_file_location("ep057_episode", os.path.join(HERE, "..", "ep057", "episode.py"))
E57 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E57)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E57.cam
rot_joints, shift = E57.rot_joints, E57.shift

def P_(name, **kw): L.POSES[name] = kw
P_("victory", lelb=(425, 700), lhand=(385, 520), relb=(655, 700), rhand=(695, 520), lhand_t="fist", rhand_t="fist")
P_("knees", head=(650, 900), neck=(615, 1000), hip=(520, 1200), lelb=(600, 1150), lhand=(540, 1300), relb=(660, 1150),
   rhand=(610, 1300), lknee=(530, 1330), rknee=(615, 1330), lhand_t="mitt", rhand_t="mitt", tilt=0.45)

# ================================================================ places
GX = E57.GX
GYM_X = E57.LAND_X                    # where day 57 left him (by the cracked mirror)
TF57 = E57.T_END
SX = 420000000.0                      # THE STEPS: x of the first riser
SR, RS = 140.0, 80.0                  # step run / rise
NST = 130                             # steps (the plaque says 72)
TOPY = FLOOR_Y - NST * RS             # the top landing
TOPX = SX + NST * SR                  # where the landing starts
STATUE_X = SX - 1500
PLAQUE_X = SX - 560
EX = SX - 2600                        # the elevator
BOT_X = SX - 230                      # where he stops at the bottom
HALF_N = 65
PIGEON_N = 9                          # the step the pigeon sits on
MUSEUM_X = TOPX + 900
PG_TOP = (TOPX + 420, TOPY - 330)     # the pigeon on the top balustrade post

def step_top(x):
    """floor y at world x on the stairs."""
    if x < SX: return FLOOR_Y
    n = min(NST, int((x - SX) // SR) + 1)
    return FLOOR_Y - n * RS
def elev_c(x):
    return max(0.0, min(NST * RS, (x - SX + SR * 0.5) / SR * RS))
def camE(x, z, fs=1640, ey=0.0):
    return (x, FLOOR_Y - ey - (fs - 960) / z, z)

# ================================================================ timeline
T_READ = 0.3
T_LEGS = 2.0
T_LR = 3.0; RUN0 = 3.2; RUN_D = 1.6
CUT_ST = 4.9; SKID_D = 0.7
T_PLAQ = 5.8; T_UP = 6.3
WHIP0 = 6.5; WHIP1 = 8.1
CUT_BACK = 8.6
STEP_T = (9.4, 10.0, 10.6)
T_LOOKBK = 11.2; T_FRONT = 11.8
CUT_CLIMB = 12.6; CLIMB1 = 23.4; N0 = 3
CUT_TOP = 23.6
T_STRAIGHT = 25.0; T_VIC = 25.5; T_VIC1 = 27.2
T_TURN = 27.4; TILT0 = 27.7; CUT_JELLY = 28.6
T_STEPDN = 30.8; T_TUMBLE = 31.2; CUT_BOT = 37.4
SLIDE_D = 0.8
T_DING = 38.9; T_DOORS = 39.15; T_PGOUT = 39.4
T_LOOKEL = 40.5; T_LOOKUS = 41.1
T_STAND = 41.8
CUT_ASK = 44.0
T_ASK = CUT_ASK + 0.15; ASK_HOLD = 10.0
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    return "gym" if t < CUT_ST - FR else "steps"

# ================================================================ the climb + the tumble
def climb_n(t):
    u = ramp(t, CUT_CLIMB, CLIMB1, "linear")
    a = 0.14
    return N0 + (NST + 2 - N0) * (a * u + (1 - a) * u ** 3)
def climb_x(t):    # hip world x
    return SX + (climb_n(t) - 0.5) * SR

TUM_X0 = TOPX - SR * 1.5
def tumble_x(t):
    u = ramp(t, T_TUMBLE, CUT_BOT - 0.05, "linear")
    return TUM_X0 - (TUM_X0 - (SX - 60)) * (0.22 * u + 0.78 * u * u)
BALL_R = 270.0
def tumble_center(t):
    x = tumble_x(t)
    d = TUM_X0 - x
    hop = 150 * abs(math.sin(math.pi * d / (2 * SR))) * (1.0 - 0.5 * ramp(t, CUT_BOT - 1.5, CUT_BOT))
    return x, step_top(x + 40) - BALL_R - hop, d

# ================================================================ colours
SKY_LO = (0.97, 0.90, 0.80); SKY_MID = (0.62, 0.80, 0.97); SKY_HI = (0.99, 0.78, 0.52); SKY_TOP = (0.45, 0.62, 0.90)
STONE = (0.90, 0.87, 0.80); STONE_D = (0.80, 0.76, 0.68)
BRONZE = (0.62, 0.42, 0.22)
PAVE = (0.86, 0.84, 0.80)

def sky_col(alt):
    if alt < 2500: return SKY_LO
    if alt < 6000: return lerp(SKY_LO, SKY_MID, ramp(alt, 2500, 6000))
    if alt < 10300: return lerp(SKY_MID, SKY_HI, ramp(alt, 7000, 10300))
    return lerp(SKY_HI, SKY_TOP, ramp(alt, 10300, 13500))

# ================================================================ drawers
def pigeon(cr, x, y, s=1.0, facing=1, flap=None, bob=0.0, sid=0):
    """a grey city pigeon; (x, y) = its feet on the ground. flap=None standing, else -1..1 wings (flying)."""
    cr.save(); cr.translate(x, y); cr.scale(s * facing, s)
    if flap is None:
        for k in (-1, 1):
            sketch_line(cr, [(k * 14, -38), (k * 16, 0), (k * 16 + 14, 0)], 4, sid=sid + k + 1, amp=0.1, color=(0.85, 0.35, 0.35))
    else:
        for side in (-1, 1):
            tip = (-20 + 30 * side, -60 - 120 * math.sin(0.5 + flap * 0.9) * (1 if side > 0 else 0.8))
            sk_poly(cr, [(-40, -70), (tip[0] - 50, tip[1]), (tip[0] + 40, tip[1] + 10), (30, -70)], 4, sid=sid + 5 + (side > 0),
                    fill=(0.55, 0.57, 0.62) if side < 0 else (0.68, 0.70, 0.75), amp=0.3)
    sk_ell(cr, 0, -75, 62, 40, 5, sid=sid + 10, fill=(0.68, 0.70, 0.75))
    sk_poly(cr, [(-50, -80), (-105, -95), (-100, -60)], 4, sid=sid + 11, fill=(0.40, 0.42, 0.47), amp=0.2)
    if flap is None:
        sk_ell(cr, -6, -80, 40, 24, 4, sid=sid + 12, fill=(0.58, 0.60, 0.66))
    hy = -128 + bob
    sk_circ(cr, 48, hy, 28, 5, sid=sid + 13, fill=(0.55, 0.57, 0.63))
    sketch_line(cr, [(30, hy + 26), (40, -95)], 9, sid=sid + 14, amp=0.1, color=(0.45, 0.70, 0.55))
    sketch_line(cr, [(42, hy + 30), (52, -98)], 6, sid=sid + 15, amp=0.1, color=(0.62, 0.45, 0.70))
    sk_poly(cr, [(72, hy - 4), (98, hy + 4), (72, hy + 10)], 3, sid=sid + 16, fill=(0.35, 0.33, 0.33), amp=0.1)
    sk_circ(cr, 56, hy - 6, 7, 2, sid=sid + 17, fill=(0.98, 0.55, 0.15))
    cr.arc(57, hy - 6, 3, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    cr.restore()

def statue(cr):
    x = STATUE_X
    sk_rect(cr, x - 260, FLOOR_Y - 420, x + 260, FLOOR_Y, 6, sid=95000, fill=STONE_D)
    sk_rect(cr, x - 300, FLOOR_Y - 460, x + 300, FLOOR_Y - 410, 6, sid=95001, fill=STONE)
    b = FLOOR_Y - 460
    # a bronze stick figure, fists up
    hip, neck, head = (x, b - 330), (x, b - 640), (x, b - 760)
    for a, c in (((x - 30, b), (x - 50, b - 160)), ((x - 50, b - 160), hip), ((x + 30, b), (x + 60, b - 160)), ((x + 60, b - 160), hip),
                 (hip, neck), (neck, (x - 110, b - 790)), ((x - 110, b - 790), (x - 140, b - 960)), (neck, (x + 110, b - 790)),
                 ((x + 110, b - 790), (x + 140, b - 960))):
        sketch_line(cr, [a, c], 26, sid=95010 + int(a[1]) % 97, amp=0.1, color=INKC)
        sketch_line(cr, [a, c], 16, sid=95010 + int(a[1]) % 97, amp=0.1, color=BRONZE)
    for fx in (x - 140, x + 140):
        sk_circ(cr, fx, b - 975, 34, 5, sid=95030 + int(fx) % 7, fill=BRONZE)
    sk_circ(cr, head[0], head[1], 105, 6, sid=95040, fill=BRONZE)
    sketch_line(cr, [(x - 30, head[1] - 20), (x - 30, head[1] + 10)], 6, sid=95041, amp=0.1, color=(0.35, 0.22, 0.10))
    sketch_line(cr, [(x + 30, head[1] - 20), (x + 30, head[1] + 10)], 6, sid=95042, amp=0.1, color=(0.35, 0.22, 0.10))
    sketch_line(cr, [(x, head[1] - 105), (x + 20, head[1] - 150), (x - 10, head[1] - 170)], 8, sid=95043, amp=0.2, color=BRONZE)

def plaque(cr):
    x = PLAQUE_X
    sk_rect(cr, x - 12, FLOOR_Y - 380, x + 12, FLOOR_Y, 4, sid=95100, fill=(0.3, 0.3, 0.32))
    sk_rect(cr, x - 170, FLOOR_Y - 560, x + 170, FLOOR_Y - 360, 5, sid=95101, fill=(0.20, 0.35, 0.25))
    draw_text(cr, "THE STEPS", x, FLOOR_Y - 505, 42, color=(240, 235, 210))
    draw_text(cr, "72 STEPS", x, FLOOR_Y - 420, 64, color=(255, 250, 230))

def elevator(cr, t, vy0):
    x = EX
    # glass shaft up into the sky
    sk_rect(cr, x - 230, vy0 - 50, x + 230, FLOOR_Y, 6, sid=95200, fill=(0.80, 0.90, 0.95))
    for k in range(int((FLOOR_Y - vy0) // 400) + 2):
        y = FLOOR_Y - 400 * k
        sketch_line(cr, [(x - 230, y), (x + 230, y)], 4, sid=95210 + k % 9, amp=0.2)
    sketch_line(cr, [(x - 150, vy0 - 50), (x + 60, FLOOR_Y - 600)], 10, sid=95220, amp=0.1, color=(1, 1, 1), alpha=0.6)
    # the car + doors at the bottom
    top = FLOOR_Y - 640
    sk_rect(cr, x - 200, top, x + 200, FLOOR_Y, 6, sid=95230, fill=(0.62, 0.64, 0.68))
    o = smooth(ramp(t, T_DOORS, T_DOORS + 0.45)) if t >= T_DOORS else 0.0
    sk_rect(cr, x - 170, top + 30, x + 170, FLOOR_Y, 4, sid=95231, fill=(0.95, 0.93, 0.85))
    w = 170 * (1 - o)
    if w > 2:
        sk_rect(cr, x - 170, top + 30, x - 170 + w, FLOOR_Y, 4, sid=95232, fill=(0.75, 0.77, 0.80))
        sk_rect(cr, x + 170 - w, top + 30, x + 170, FLOOR_Y, 4, sid=95233, fill=(0.75, 0.77, 0.80))
    sk_rect(cr, x - 200, top - 120, x + 200, top - 20, 5, sid=95234, fill=(0.15, 0.15, 0.18))
    draw_text(cr, "ELEVATOR", x, top - 70, 56, color=(255, 220, 90))
    # call panel
    sk_rect(cr, x + 240, FLOOR_Y - 700, x + 310, FLOOR_Y - 560, 4, sid=95235, fill=(0.85, 0.85, 0.88))
    lit = t >= T_DING - 0.6
    sk_circ(cr, x + 275, FLOOR_Y - 660, 16, 3, sid=95236, fill=(1.0, 0.85, 0.3) if lit else (0.95, 0.95, 0.95))
    sk_circ(cr, x + 275, FLOOR_Y - 600, 16, 3, sid=95237, fill=(0.95, 0.95, 0.95))

def city(cr, vx0, vx1):
    rr = random.Random(5)
    k0 = int((vx0 - SX) // 420) - 1
    for k in range(k0, k0 + int((vx1 - vx0) // 420) + 3):
        r2 = random.Random(k * 7919 + 3)
        bx = SX + 420 * k
        h = r2.uniform(900, 2100); w = r2.uniform(300, 400)
        col = (0.82 + r2.uniform(-0.04, 0.04),) * 3
        sk_rect(cr, bx, FLOOR_Y - 260 - h, bx + w, FLOOR_Y - 250, 4, sid=95300 + k % 50, fill=(col[0], col[0] + 0.01, col[0] + 0.03), alpha=0.8)
        for j in range(int(h // 160)):
            for i in range(int(w // 110)):
                cr.rectangle(bx + 40 + 110 * i, FLOOR_Y - 250 - h + 60 + 160 * j, 50, 70)
        cr.set_source_rgba(0.6, 0.66, 0.75, 0.5); cr.fill()
    # trees + a low wall behind the plaza
    cr.rectangle(vx0, FLOOR_Y - 260, vx1 - vx0, 260); cr.set_source_rgb(0.70, 0.82, 0.62); cr.fill()
    for k in range(int((vx0 - SX) // 300) - 1, int((vx1 - SX) // 300) + 2):
        tx = SX + 300 * k + 60
        sk_circ(cr, tx, FLOOR_Y - 330, 120, 4, sid=95400 + k % 30, fill=(0.50, 0.70, 0.45))

def stairs(cr, vx0, vy0, vx1, vy1):
    """the stone staircase (side view), handrail, HALFWAY sign, the landing + museum on top."""
    xa = max(SX, vx0 - SR); xb = min(TOPX, vx1 + SR)
    if xa < xb:
        n0 = int((xa - SX) // SR); n1 = int((xb - SX) // SR) + 1
        pts = [(SX + n0 * SR, FLOOR_Y - n0 * RS)]
        for n in range(n0, n1):
            x0 = SX + n * SR
            pts += [(x0, FLOOR_Y - (n + 1) * RS), (x0 + SR, FLOOR_Y - (n + 1) * RS)]
        xe = pts[-1][0]
        bot = max(vy1 + 20, FLOOR_Y) if True else FLOOR_Y
        bot = min(bot, FLOOR_Y)
        poly = pts + [(xe, bot), (pts[0][0], bot)]
        cr.move_to(*poly[0])
        for p in poly[1:]: cr.line_to(*p)
        cr.close_path(); cr.set_source_rgb(*STONE); cr.fill()
        # stone courses on the side
        for k in range(int((FLOOR_Y - max(vy0, TOPY)) // 320) + 1):
            y = FLOOR_Y - 320 * k
            if y < vy0 - 10 or y > vy1 + 10: continue
            xl = SX + (FLOOR_Y - y) / RS * SR
            cr.move_to(max(xl, pts[0][0]), y); cr.line_to(xe, y)
        cr.set_source_rgba(*STONE_D, 1.0); cr.set_line_width(4); cr.stroke()
        # the step edges (ink)
        cr.move_to(*pts[0])
        for p in pts[1:]: cr.line_to(*p)
        cr.set_source_rgb(*INKC); cr.set_line_width(6); cr.stroke()
        for n in range(n0, n1):
            x0 = SX + n * SR
            cr.move_to(x0 + 6, FLOOR_Y - (n + 1) * RS + 12); cr.line_to(x0 + SR - 6, FLOOR_Y - (n + 1) * RS + 12)
        cr.set_source_rgba(*STONE_D, 1.0); cr.set_line_width(5); cr.stroke()
        # the handrail (behind him), posts every 6 steps
        hr = 330
        cr.move_to(xa, FLOOR_Y - elev_c(xa) - hr); cr.line_to(xb, FLOOR_Y - elev_c(xb) - hr)
        cr.set_source_rgb(0.30, 0.30, 0.33); cr.set_line_width(14); cr.stroke()
        for n in range(n0 - n0 % 6, n1 + 6, 6):
            if n < 0 or n > NST: continue
            px = SX + n * SR + SR / 2
            cr.move_to(px, FLOOR_Y - (n + 1) * RS); cr.line_to(px, FLOOR_Y - elev_c(px) - hr)
        cr.set_source_rgb(0.30, 0.30, 0.33); cr.set_line_width(9); cr.stroke()
        # HALFWAY
        hx = SX + HALF_N * SR + SR / 2
        if vx0 - 400 < hx < vx1 + 400:
            hy = FLOOR_Y - elev_c(hx) - hr
            sk_rect(cr, hx - 300, hy - 260, hx + 300, hy - 40, 6, sid=95500, fill=(1.0, 0.92, 0.35))
            draw_text(cr, "HALFWAY", hx, hy - 150, 100, color=(30, 30, 30))
            sketch_line(cr, [(hx, hy - 40), (hx, hy)], 8, sid=95501, amp=0.1)
    # the top landing + the museum (runs off to the right)
    if vx1 > TOPX - 200:
        cr.rectangle(TOPX, TOPY, max(vx1, TOPX) - TOPX + 50, max(vy1, TOPY) - TOPY + 60); cr.set_source_rgb(*STONE); cr.fill()
        sketch_line(cr, [(TOPX, TOPY), (max(vx1, TOPX) + 50, TOPY)], 6, sid=95600, amp=0.2)
        # balustrade post at the top of the stairs (the pigeon's perch)
        px, py = PG_TOP
        sk_rect(cr, px - 45, py, px + 45, TOPY, 5, sid=95601, fill=STONE_D)
        sk_rect(cr, px - 60, py - 20, px + 60, py + 10, 5, sid=95602, fill=STONE)
        mx = MUSEUM_X
        sk_rect(cr, mx - 150, TOPY - 1700, max(vx1, mx) + 3000, TOPY - 1500, 6, sid=95610, fill=STONE)
        sk_poly(cr, [(mx - 220, TOPY - 1700), (mx + 1300, TOPY - 2200), (mx + 2800, TOPY - 1700)], 6, sid=95611, fill=STONE)
        draw_text(cr, "MUSEUM", mx + 1300, TOPY - 1820, 110, color=(90, 80, 60))
        for k in range(9):
            cx = mx + 360 * k
            sk_rect(cr, cx - 60, TOPY - 1500, cx + 60, TOPY - 60, 5, sid=95620 + k, fill=(0.95, 0.93, 0.88))
            for j in (-30, 0, 30):
                cr.move_to(cx + j, TOPY - 1480); cr.line_to(cx + j, TOPY - 80)
            cr.set_source_rgba(*STONE_D, 1.0); cr.set_line_width(3); cr.stroke()
        sk_rect(cr, mx - 150, TOPY - 60, max(vx1, mx) + 3000, TOPY, 5, sid=95630, fill=STONE_D)

def sky(cr, vx0, vy0, vx1, vy1, t):
    bh = 160
    y = vy0 - 20
    while y < vy1 + 20:
        alt = FLOOR_Y - y
        cr.rectangle(vx0 - 20, y, vx1 - vx0 + 40, bh + 2); cr.set_source_rgb(*sky_col(alt)); cr.fill()
        y += bh
    # the sun at the top (sunrise)
    sx, sy = TOPX + 300, TOPY - 900
    if vx0 - 1500 < sx < vx1 + 1500 and vy0 - 1500 < sy < vy1 + 1500:
        for k in range(16):
            a = 2 * math.pi * k / 16 + t * 0.05
            sketch_line(cr, [(sx + 520 * math.cos(a), sy + 520 * math.sin(a)), (sx + 760 * math.cos(a), sy + 760 * math.sin(a))],
                        14, sid=95700 + k, amp=0.1, color=(1.0, 0.70, 0.30), alpha=0.8)
        sk_circ(cr, sx, sy, 440, 7, sid=95720, fill=(1.0, 0.86, 0.40))
    # stars way up
    # the cloud sea (behind)
    for k in range(-6, 60):
        cx = SX + 600 * k + 180 * math.sin(k * 1.7)
        cy = FLOOR_Y - 8600 - 260 * math.sin(k * 2.3)
        if vx0 - 700 < cx < vx1 + 700 and vy0 - 500 < cy < vy1 + 500:
            O.draw_cloud(cr, cx, cy, s=2.6)
    # a few lone clouds lower down
    for k in range(-3, 30):
        cx = SX + 1500 * k + 400 * math.sin(k)
        cy = FLOOR_Y - 3200 - 1500 * (k % 3)
        if vx0 - 600 < cx < vx1 + 600 and vy0 - 400 < cy < vy1 + 400:
            O.draw_cloud(cr, cx, cy, s=1.6)

def plane_x(t):
    return climb_x(T_PLANE) + 2600 - 2400 * (t - T_PLANE)
T_PLANE = 0.0

def steps_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    sky(cr, vx0, vy0, vx1, vy1, t)
    if vy1 > FLOOR_Y - 2600 and vx0 < SX + 6000:
        city(cr, vx0, min(vx1, SX + 6000))
    # plane (background, during the climb)
    if T_PLANE - 1.5 < t < T_PLANE + 2.5 and mode(t) == "steps":
        O.draw_plane(cr, plane_x(t), FLOOR_Y - 7400, ang=0.0, t=t, part="back", s=0.45)
        O.draw_plane(cr, plane_x(t), FLOOR_Y - 7400, ang=0.0, t=t, part="front", s=0.45)
    # plaza paving
    if vy1 > FLOOR_Y - 50:
        cr.rectangle(vx0 - 10, FLOOR_Y, vx1 - vx0 + 20, vy1 - FLOOR_Y + 20); cr.set_source_rgb(*PAVE); cr.fill()
        k0 = int((vx0 - SX) // 260) - 1
        for k in range(k0, k0 + int((vx1 - vx0) // 260) + 3):
            x = SX + 260 * k
            cr.move_to(x, FLOOR_Y); cr.line_to(x - 140, vy1 + 20)
        for y in (FLOOR_Y + 130, FLOOR_Y + 300):
            cr.move_to(vx0 - 10, y); cr.line_to(vx1 + 10, y)
        cr.set_source_rgba(0.72, 0.70, 0.66, 1.0); cr.set_line_width(3); cr.stroke()
        sketch_line(cr, [(vx0 - 10, FLOOR_Y), (min(vx1, SX) + 10, FLOOR_Y)], 6, sid=95800, amp=0.2)
    if vx0 - 600 < EX < vx1 + 600 and vy1 > FLOOR_Y - 3000: elevator(cr, t, vy0)
    if vx0 - 600 < STATUE_X < vx1 + 600 and vy1 > FLOOR_Y - 2000: statue(cr)
    if vx0 - 300 < PLAQUE_X < vx1 + 300 and vy1 > FLOOR_Y - 1000: plaque(cr)
    stairs(cr, vx0, vy0, vx1, vy1)

# ================================================================ props
def pigeon_state(t):
    """(x, y, facing, flap or None, bob) or None."""
    if mode(t) != "steps": return None
    if t < CUT_TOP - FR:
        px = SX + (PIGEON_N - 0.5) * SR
        py = FLOOR_Y - PIGEON_N * RS
        if t < T_PGFLY: return (px, py, -1, None, 6 * math.sin(t * 5))
        u = (t - T_PGFLY)
        if u > 1.6: return None
        return (px + 900 * u, py - 1100 * u - 300 * u * u, 1, math.sin(t * 30), 0.0)
    if t < T_PGOUT - 0.05:
        if t < CUT_BOT - FR:
            return (PG_TOP[0], PG_TOP[1] - 20, -1, None, 8 * math.sin(t * 4) if t > T_VIC else 0.0)
        return None   # riding the elevator
    u = ramp(t, T_PGOUT, T_PGOUT + 1.3, "linear")
    return (EX + 500 * u, FLOOR_Y, 1, None, 10 * math.sin(t * 14) * (1 - ramp(t, T_PGOUT + 1.3, T_PGOUT + 1.5)))
T_PGFLY = 0.0

SWEAT = []
def props_main(cr, t, p, ly):
    if mode(t) == "gym":
        return
    if ly == "back":
        st = pigeon_state(t)
        if st and not (T_PGOUT - 0.05 <= t):
            x, y, f, fl, bob = st
            pigeon(cr, x, y, s=1.2, facing=f, flap=fl, bob=bob, sid=96000)
        # skid dust on arrival
        if CUT_ST <= t < CUT_ST + SKID_D + 0.4:
            q = ramp(t, CUT_ST, CUT_ST + SKID_D + 0.4)
            for j in range(3):
                O.draw_smoke_puff(cr, p["lfoot"][0] - 120 - 90 * j, FLOOR_Y - 30 - 40 * q, 30 + 40 * q, alpha=0.6 * (1 - q))
        # tumble trail
        if T_TUMBLE <= t < CUT_BOT:
            for k in range(1, 10):
                tt = t - 0.035 * k
                if tt < T_TUMBLE: break
                x, y, _ = tumble_center(tt)
                O.draw_smoke_puff(cr, x, y + 120, 40 + 8 * k, alpha=0.5 * (1 - k / 10) * ramp(t, T_TUMBLE + 1.0, T_TUMBLE + 2.5))
        return
    # front: the pigeon walking out of the elevator stays in front of the doors
    st = pigeon_state(t)
    if st and T_PGOUT - 0.05 <= t:
        x, y, f, fl, bob = st
        pigeon(cr, x, y, s=1.2, facing=f, flap=fl, bob=bob, sid=96000)
    # clouds he passes through (front) on the way up and down
    for k in range(-4, 40):
        cx = SX + 420 * k + 120 * math.sin(k * 1.3)
        cy = FLOOR_Y - 8350 - 220 * math.sin(k * 3.1)
        vx0, vy0, vx1, vy1 = O._visible(cr)
        if vx0 - 600 < cx < vx1 + 600 and vy0 - 400 < cy < vy1 + 400 and (CUT_CLIMB <= t < CUT_TOP or T_TUMBLE <= t < CUT_BOT or WHIP0 <= t < CUT_BACK):
            O.draw_cloud(cr, cx, cy, s=2.2, alpha=0.92)
    # speed lines in the fast part of the climb
    if CUT_CLIMB + 6.5 <= t < CLIMB1:
        k_ = ramp(t, CUT_CLIMB + 6.5, CLIMB1 - 1.0)
        hx, hy = p["hip"]
        for j in range(5):
            yy = hy - 500 + 170 * j
            sketch_line(cr, [(hx - 260 - 80 * j % 3, yy + 140), (hx - 260 - 500 * k_ - 80 * (j % 3), yy + 140 + 0.57 * 500 * k_)], 4,
                        sid=96100 + j, amp=0.1, alpha=0.6 * k_)
    # landing dust (top) + slide dust (bottom)
    if CUT_BOT <= t < CUT_BOT + SLIDE_D + 0.6:
        q = ramp(t, CUT_BOT, CUT_BOT + SLIDE_D + 0.6)
        hx = p["hip"][0]
        for j in range(4):
            O.draw_smoke_puff(cr, hx + 150 + 110 * j, FLOOR_Y - 30 - 60 * q, 35 + 50 * q, alpha=0.7 * (1 - q))
    if CUT_BOT + SLIDE_D - 0.05 <= t < CUT_BOT + SLIDE_D + 0.7:
        q = ramp(t, CUT_BOT + SLIDE_D - 0.05, CUT_BOT + SLIDE_D + 0.7)
        hx, hy = p["head"]
        for j in range(6):
            a = 2 * math.pi * j / 6 + 0.3
            r = 150 + 90 * q
            sk_star = O.draw_star
            sk_star(cr, hx + r * math.cos(a), hy - 160 + 0.4 * r * math.sin(a), 26, ang=t * 4, alpha=1 - q)

# ================================================================ body hooks
def jelly(p, k, t):
    """rubbery legs: knees swing sideways, hips sag."""
    for kn, s, ph in (("lknee", -1, 0.0), ("rknee", 1, 1.3)):
        p[kn] = (p[kn][0] + s * (10 + 70 * k) * math.sin(t * (8 + 8 * k) * 2 * math.pi / 3 + ph) - s * 25 * k, p[kn][1] + 15 * k)
    dy = 30 * k + 12 * k * math.sin(t * 9)
    for j in ("head", "neck", "hip", "lelb", "relb", "lhand", "rhand"):
        p[j] = (p[j][0], p[j][1] + dy)

def hook_post(t, p):
    if mode(t) == "gym":
        if T_LEGS + 0.3 <= t < T_LR:
            jelly(p, 0.35 * math.sin(math.pi * ramp(t, T_LEGS + 0.3, T_LR)), t)
        return p
    # the tumble: a rolling ball bouncing down the steps
    if T_TUMBLE <= t < CUT_BOT - FR:
        cx, cy, d = tumble_center(t)
        bx, by = 540.0, 1010.0          # cannonball centre in pose space (before offset)
        hx, hy = p["hip"]
        # centre of the curled body ~ between head and hip
        mx = (p["head"][0] + p["hip"][0]) / 2; my = (p["head"][1] + p["hip"][1]) / 2 + 40
        shift(p, cx - mx, cy - my)
        rot_joints(p, -d / BALL_R, (cx, cy))
        return p
    # on the stairs: lift the body to the steps (feet on their own step)
    hx = p["hip"][0]
    if hx > SX - 200:
        e = elev_c(hx)
        for j in ("head", "neck", "hip", "lelb", "relb", "lhand", "rhand"):
            p[j] = (p[j][0], p[j][1] - e)
        for side in ("l", "r"):
            fx = p[side + "foot"][0]
            fe = FLOOR_Y - step_top(fx)
            p[side + "foot"] = (fx, p[side + "foot"][1] - fe)
            kx, ky = p[side + "knee"]
            p[side + "knee"] = (kx, ky - (e + fe) / 2)
    # shaking legs on the first steps / the climb
    if STEP_T[0] <= t < CUT_CLIMB:
        jelly(p, 0.25 * ramp(t, STEP_T[0], STEP_T[2] + 0.3), t)
    if CUT_TOP <= t < T_STRAIGHT:
        jelly(p, 0.2, t)
    if CUT_JELLY - FR <= t < T_TUMBLE:
        k = ramp(t, CUT_JELLY, T_STEPDN) ** 1.3
        jelly(p, 0.25 + 0.75 * k, t)
    if T_STEPDN <= t < T_TUMBLE:
        u = ramp(t, T_STEPDN + 0.15, T_TUMBLE)
        for kn, s in (("lknee", -1), ("rknee", 1)):
            p[kn] = (p[kn][0] + s * 120 * u, p[kn][1] + 60 * u)
        for j in ("head", "neck", "hip", "lelb", "relb", "lhand", "rhand"):
            p[j] = (p[j][0] - 60 * u, p[j][1] + 200 * u * u)
    if T_STAND <= t < T_STAND + 1.6:
        k = 1.0 - ramp(t, T_STAND + 0.5, T_STAND + 1.6)
        if t >= T_STAND + 0.35: jelly(p, 0.7 * k, t)
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=GYM_X - 540)
S.auto_blinks = True
S.floor = False
S.card("ariuk.0313", "Do leg", "0", t0=0.3)
CAM_A = cam(GYM_X - 160, 0.58, fs=1640)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A

def world(cr, t):
    if mode(t) == "gym": E57.gym(cr, TF57)
    else: steps_world(cr, t)
S.background(world)
S.prop(props_main)

def gym_props(cr, t, p, ly):
    if mode(t) != "gym" or ly != "back": return
    E57.shaker(cr, E57.SHAKER_X, FLOOR_Y - 70, ang=1.45, sid=92000)
    E57.dumbbell(cr, E57.LAND_X + 140, FLOOR_Y - 20, 0, sid=92030)
    E57.bar(cr, E57.SQX, FLOOR_Y - 185, 0.75, sid=92500)
S.prop(gym_props)

# ---------------------------------------------------------------- A: IRON PIT
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_LEGS, "stand", "deadpan", dur=0.3, look=(0.0, 1.0), lid=0.3, tilt=0.08)
S.sfx(T_LEGS + 0.45, "tok", 0.03); S.sfx(T_LEGS + 0.7, "tok", 0.03)
S.set(T_LEGS + 0.8, "stand", "dead_stare", dur=0.25, look=(0.0, 0.0), tilt=0.0)
S.set(T_LR, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, GX + 4500 - 540, RUN_D)
S.camera(RUN0, *cam(GX + 4300, 0.56, fs=1640), RUN_D, "linear")
S.sfx(RUN0, "whoosh", 0.03, dur=0.5)

# ---------------------------------------------------------------- B: THE STEPS
S.cut(CUT_ST - FR, cam=cam(BOT_X - 300, 0.56, fs=1640), x=BOT_X - 1300 - 540)
S.set(CUT_ST - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35, run=1.0)
S.xkeys.append((CUT_ST, BOT_X - 540, SKID_D, "out")); S.x = BOT_X - 540
S.set(CUT_ST + SKID_D * 0.4, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.35, run=0.0, lean=-0.15)
S.sfx(CUT_ST + SKID_D * 0.3, "skid", 0.05)
S.set(CUT_ST + SKID_D + 0.05, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35, lean=0.0)
S.camera(CUT_ST, *cam(BOT_X + 20, 0.56, fs=1640), SKID_D + 0.2, "out")
# plaque
S.set(T_PLAQ, "stand", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, 0.2), lid=0.3)
S.set(T_UP, "stand", "deadpan", dur=0.3, turn=0.3, look=(0.7, -1.0), lid=0.15, tilt=-0.12)
# the whip up the stairs
S.camera(WHIP0, *camE(SX + 5000, 0.30, fs=1300, ey=2600), 0.6, "inn")
S.camera(WHIP0 + 0.6, *camE(TOPX + 500, 0.32, fs=1300, ey=NST * RS), WHIP1 - WHIP0 - 0.6, "out")
S.sfx(WHIP0, "whoosh", 0.05, dur=0.9)
S.sfx(WHIP1 - 0.3, "ding", 0.025)
# back to him
S.cut(CUT_BACK - FR, cam=cam(BOT_X - 60, 0.66, fs=1560))
S.set(CUT_BACK - FR, "stand", "dead_stare", dur=0.0, turn=0.0, look=(0.0, 0.0), tilt=0.0)
# three steps
xb = BOT_X
for k, ts in enumerate(STEP_T):
    nx = SX + (k + 0.5) * SR
    S.xkeys.append((ts, nx - 540, 0.4, "smooth"))
    S.sfx(ts + 0.35, "step", 0.06)
S.x = SX + 2.5 * SR - 540
S.set(STEP_T[0], "stand", "holding_it", dur=0.3, turn=0.5, look=(1.0, -0.4), sweat=0.3)
S.set(STEP_T[2], "stand", "holding_it", dur=0.4, turn=0.5, look=(1.0, -0.4), sweat=0.8, twitch=0.4)
S.camera(STEP_T[0], *camE(SX + 2 * SR, 0.62, fs=1560, ey=150), 1.8)
S.set(T_LOOKBK, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.8), lid=0.25, sweat=0.8)
S.set(T_FRONT, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), sweat=0.8)
S.sfx(T_FRONT + 0.1, "drip", 0.03)

# ---------------------------------------------------------------- C: the climb
S.cut(CUT_CLIMB - FR, cam=camE(climb_x(CUT_CLIMB), 0.56, fs=1600, ey=elev_c(climb_x(CUT_CLIMB))), x=climb_x(CUT_CLIMB) - 540)
S.set(CUT_CLIMB - FR, "stand", "holding_it", dur=0.0, turn=0.6, look=(1.0, -0.3), sweat=0.8)
tt = CUT_CLIMB
while tt < CLIMB1 - 1e-6:
    t2 = min(CLIMB1, tt + 0.1)
    x2 = climb_x(t2)
    S.xkeys.append((tt, x2 - 540, t2 - tt, "linear"))
    z = 0.56 - 0.10 * ramp(t2, CUT_CLIMB + 5.0, CLIMB1)
    S.camkeys.append((tt, camE(x2 + 120, z, fs=1600, ey=elev_c(x2)), t2 - tt, "linear"))
    tt = t2
S.x = climb_x(CLIMB1) - 540
S.set(CUT_CLIMB + 3.0, "stand", "holding_it", dur=1.0, turn=0.6, look=(1.0, -0.2), sweat=1.0, twitch=0.5, run=0.5)
S.set(CUT_CLIMB + 6.0, "stand", "deadpan", dur=0.8, turn=0.6, look=(1.0, 0.0), lid=0.3, sweat=1.0, run=1.0, lean=0.1)
# who / what he passes
def t_at_n(n):
    a, b = CUT_CLIMB, CLIMB1
    for _ in range(40):
        m = (a + b) / 2
        if climb_n(m) < n: a = m
        else: b = m
    return a
T_PGFLY = t_at_n(PIGEON_N - 2.5)
T_PLANE = t_at_n(92)
S.sfx(T_PGFLY + 0.05, "flip", 0.05); S.sfx(T_PGFLY + 0.3, "flip", 0.04)
S.sfx(t_at_n(HALF_N) - 0.1, "ding", 0.02)
S.sfx(T_PLANE - 1.0, "wind", 0.04, dur=2.5)
S.sfx(CUT_CLIMB + 6.5, "wind", 0.025, dur=CLIMB1 - CUT_CLIMB - 6.5)
for k in range(10):
    S.sfx(CUT_CLIMB + 0.8 + 1.05 * k - 0.03 * k * k, "thud", 0.03 + 0.004 * k)

# ---------------------------------------------------------------- D: the top
PX = TOPX + 120
S.cut(CUT_TOP - FR, cam=camE(PX + 120, 0.56, fs=1600, ey=NST * RS), x=PX - 540)
S.set(CUT_TOP - FR, "knees", "holding_it", dur=0.0, turn=0.3, look=(0.0, 0.3), sweat=1.0, breath_rate=3.0)
S.sfx(CUT_TOP + 0.02, "step", 0.08)
for k in range(4): S.sfx(CUT_TOP + 0.2 + 0.35 * k, "wind", 0.012, dur=0.25)
S.set(T_STRAIGHT, "stand", "deadpan", dur=0.5, turn=0.0, look=(0.0, 0.0), lid=0.3, sweat=0.6, breath_rate=2.0)
S.set(T_VIC, "victory", "deadpan", dur=0.35, ease="out", look=(0.0, -0.2), lid=0.25, sweat=0.4, breath_rate=1.6)
S.sfx(T_VIC + 0.2, "ding", 0.05); S.sfx(T_VIC + 0.25, "twinkle", 0.03)
S.camera(T_VIC, *camE(PX + 150, 0.42, fs=1500, ey=NST * RS), 1.6, "out")
S.set(T_VIC + 0.9, "victory", "dead_stare", dur=0.3, look=(0.0, 0.0), sweat=0.3)
S.set(T_VIC1, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.3, sweat=0.3)
S.set(T_TURN, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.9), lid=0.2)
S.camera(TILT0, *camE(TOPX - 2600, 0.36, fs=1100, ey=NST * RS - 1500), 0.8, "smooth")
S.sfx(TILT0, "whoosh", 0.03, dur=0.6)
# jelly
S.cut(CUT_JELLY - FR, cam=camE(PX - 40, 0.60, fs=1560, ey=NST * RS))
S.set(CUT_JELLY - FR, "stand", "holding_it", dur=0.0, turn=-0.3, look=(-0.6, 0.9), sweat=0.5)
S.set(CUT_JELLY + 0.6, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 1.0), lid=0.1, eyescale=1.05, sweat=0.7)
S.set(CUT_JELLY + 1.3, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0), eyescale=1.08, sweat=1.0, quiver=0.8)
S.camera(CUT_JELLY, *camE(PX - 40, 0.68, fs=1480, ey=NST * RS), T_STEPDN - CUT_JELLY, "inn")
for k in range(8): S.sfx(CUT_JELLY + 0.1 + 0.36 * k - 0.016 * k * k, "thud", 0.04 + 0.007 * k)
S.sfx(CUT_JELLY + 0.4, "boing", 0.025); S.sfx(CUT_JELLY + 1.4, "boing", 0.03)
# one step down
S.set(T_STEPDN - 0.1, "stand", "dead_stare", dur=0.2, turn=-0.6, look=(-1.0, 0.6), eyescale=1.08)
S.xkeys.append((T_STEPDN, PX - 200 - 540, 0.35, "smooth")); S.x = PX - 200 - 540
S.sfx(T_STEPDN + 0.2, "boing", 0.05)
S.set(T_TUMBLE - 0.12, "cannonball", "dead_stare", dur=0.12, look=(0.0, 0.0), eyescale=1.0, sweat=0.0)
S.camera(T_STEPDN, *camE(PX - 300, 0.56, fs=1600, ey=NST * RS), T_TUMBLE - T_STEPDN)

# ---------------------------------------------------------------- E: the tumble
tt = T_TUMBLE
while tt < CUT_BOT - FR:
    t2 = min(CUT_BOT - FR, tt + 0.1)
    cx, cy, d = tumble_center(t2)
    S.camkeys.append((tt, (cx - 120, cy - 240, 0.52), t2 - tt, "linear"))
    tt = t2
# bounce sounds
dd, last = 0.0, -1
for f in range(int((CUT_BOT - T_TUMBLE) * 30)):
    t_ = T_TUMBLE + f / 30
    _, _, d = tumble_center(t_)
    b = int(d / (2 * SR))
    if b != last and t_ - dd > 0.12:
        S.sfx(t_, "bonk", 0.035 + 0.03 * ramp(t_, T_TUMBLE, CUT_BOT)); dd = t_
    last = b
S.sfx(T_TUMBLE + 2.0, "wind", 0.04, dur=CUT_BOT - T_TUMBLE - 2.0)

# ---------------------------------------------------------------- F: the bottom
LIE_X = STATUE_X + 260 + 300 + 30     # head ~ at the plinth
S.cut(CUT_BOT - FR, cam=cam(SX - 500, 0.50, fs=1640), x=SX + 200 - 540)
S.set(CUT_BOT - FR, "lie_back", "dead_stare", dur=0.0, look=(0.0, -0.3), nowalk=1.0)
S.xkeys.append((CUT_BOT, LIE_X - 540, SLIDE_D, "out")); S.x = LIE_X - 540
S.sfx(CUT_BOT + 0.02, "thud", 0.1); S.sfx(CUT_BOT + 0.05, "skid", 0.07, dur=SLIDE_D)
S.sfx(CUT_BOT + SLIDE_D - 0.05, "bonk", 0.1); S.shake(CUT_BOT + SLIDE_D - 0.05, 0.3, 10)
S.camera(CUT_BOT, *cam(LIE_X - 20, 0.56, fs=1640), SLIDE_D + 0.2, "out")
S.set(CUT_BOT + SLIDE_D + 0.4, "lie_back", "dead_stare", dur=0.3, look=(0.0, -0.6), nowalk=1.0)
# DING
S.sfx(T_DING, "ding", 0.08)
S.camera(T_DING + 0.1, *cam(EX + 400, 0.56, fs=1640), 0.6)
S.sfx(T_DOORS, "whoosh", 0.02, dur=0.4)
for k in range(5): S.sfx(T_PGOUT + 0.1 + 0.26 * k, "tiptoe", 0.03)
S.camera(T_LOOKEL - 0.1, *cam((EX + LIE_X) / 2 + 300, 0.42, fs=1700), 0.5)
S.set(T_LOOKEL, "lie_back", "deadpan", dur=0.3, look=(-1.0, -0.3), lid=0.3, nowalk=1.0)
S.set(T_LOOKUS, "lie_back", "dead_stare", dur=0.3, look=(0.0, 0.0), nowalk=1.0)
S.camera(T_LOOKUS, *cam(LIE_X + 100, 0.62, fs=1600), 0.5)
S.set(T_STAND, "stand", "dead_stare", dur=0.5, look=(0.0, 0.0), nowalk=0.0)
S.sfx(T_STAND + 0.4, "boing", 0.03)
S.set(T_STAND + 1.7, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))

# ---------------------------------------------------------------- the ask (bottom of the steps, by the statue)
AX = SX - 230
S.cut(CUT_ASK - FR, cam=cam(AX - 160, 0.58, fs=1640), x=AX - 540)
S.x = AX - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), sweat=0.0, lean=0.0, nowalk=0.0)
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(AX - 140, 0.64, fs=1600), 3.0)
S.blink(5.2, 9.2, 22.4, 26.8, 40.2, 43.0)
S.hook(hook_post)
S.camkeys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t, "plane", T_PLANE, "pgfly", T_PGFLY, "half", t_at_n(HALF_N))
    else:
        S.render("day058.mp4")

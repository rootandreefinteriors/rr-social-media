"""Day 55: TikTok @tac_zac2010: "he goes to florida". See BEATS.md.
ROCK BOTTOM (day 53/54): he reads the card, looks right and runs out right along the cave. CUT: a sunny FLORIDA lawn - the
ground shakes and a SINKHOLE opens; he rises out of it, deadpan, and hops onto the grass. THE SUNSHINE TIMES spins in:
FLORIDA MAN CRAWLS OUT OF SINKHOLE. WELCOME TO FLORIDA. The bank sign: 98F... HUMIDITY 100%: he sweats buckets. Bubbles in
the pond behind the plastic flamingo: a GATOR surfaces, crawls out and comes right up to him. Jaws wide open... a yawn. It
flops down next to him. FLORIDA MAN MAKES EYE CONTACT WITH GATOR. Across the water: a ROCKET on its pad. He runs to the beach
(the gator waddles after), pulls a lawn chair from his hip and sits. FLORIDA MAN BRINGS LAWN CHAIR TO ROCKET LAUNCH. Countdown
T-8 (a seagull lands on his cap). LIFTOFF: the blast crosses the water and blows him, the chair and the cap clean off the
beach. The smoke clears: he's on his back on the lawn; the chair lands on him, folded. The gator (flat, unmoved) gets the cap.
FLORIDA MAN LAUNCHED BY LAUNCH. The ask on the Florida beach.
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
_spec = importlib.util.spec_from_file_location("ep053_episode", os.path.join(HERE, "..", "ep053", "episode.py"))
E53 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E53)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E53.cam
cap = E53.cap
back_out = E53.back_out
deadpan_pull = E53.deadpan_pull

def P_(name, **kw): L.POSES[name] = kw
P_("flail", lelb=(430, 820), lhand=(380, 700), relb=(650, 820), rhand=(700, 700), lhand_t="open", rhand_t="open",
   lknee=(500, 1290), rknee=(590, 1300), lfoot=(470, 1440), rfoot=(610, 1450), tiptoe=1.0)
P_("arms_in", lelb=(492, 930), lhand=(498, 1060), relb=(588, 930), rhand=(582, 1060))
P_("chair_sit", lelb=(430, 1180), lhand=(370, 1240), relb=(650, 1180), rhand=(710, 1240), lhand_t="flat", rhand_t="flat")

# ================================================================ places
HB = E53.BH - 150.0                   # where day 54 left him (ROCK BOTTOM, the ask spot)
TF = E53.T_ASK + 3.0                  # the cave frozen as on day 53/54
FX = 330000000.0                      # FLORIDA
HOLE_X = FX                           # the sinkhole (he comes up here)
LAWN_H = FX + 400.0                   # him on the lawn
WELCOME_X = FX - 1350.0
TEMP_X = FX - 480.0
FLAM_X = FX + 2450.0
POND_X = FX + 1850.0
SANDX = FX + 2700.0                   # grass -> sand (hidden behind the palm cluster)
BEACH_H = FX + 3600.0                 # his lawn chair on the beach
STAND_X = BEACH_H - 300.0             # where he stands for the pull
G_BEACH = BEACH_H + 950.0             # the gator lying on the beach (body centre)
RX = BEACH_H + 1500.0                 # the rocket, across the water
COUNT_X = BEACH_H - 700.0             # the countdown board
LAND_X = FX + 1000.0                  # where the blast drops him (on the lawn edge)
HORIZON = FLOOR_Y - 560.0
SHORE = FLOOR_Y - 300.0               # where the water meets the ground plane

# ================================================================ timeline
T_READ = 0.3
T_LR = 1.75; RUN0 = 2.05; RUN_D = 0.85
CUT_F = 3.05
T_TREM = 3.1; T_SINK = 3.7
T_RISE0 = 4.15; T_RISE1 = 5.0
T_US0 = 5.2
T_HOP = 5.65; HOP_D = 0.45
NEWS = []                              # (t0, t1, lines, doodle)
N1 = 6.45; NEWS.append((N1, N1 + 1.85, ["FLORIDA MAN", "CRAWLS OUT OF", "SINKHOLE"], "hole"))
T_SIGN = 8.45
T_TEMP = 9.75; T_HUM = 10.55
T_SWEAT = 10.95; T_CLOSE = 11.3
T_BUB = 12.75; T_EYESR = 13.0; T_EYES = 13.45
CUT_G = 14.55; G_WALK1 = 16.1
T_FACE = 16.25; T_LOOKDN = 16.4
T_JAW = 16.9; T_YAWN = 17.75; T_FLOP = 18.35
T_US1 = 18.6
N2 = 19.0; NEWS.append((N2, N2 + 1.9, ["FLORIDA MAN", "MAKES EYE CONTACT", "WITH GATOR"], "gator"))
T_REVEAL = 21.05; T_LOOKR = 21.2
RUN1 = 22.35; RUN1_D = 1.1
PULL_C = 23.75; POP_C = PULL_C + 2.1
CUT_SIT = 26.45
N3 = 26.75; NEWS.append((N3, N3 + 1.9, ["FLORIDA MAN", "BRINGS LAWN CHAIR", "TO ROCKET LAUNCH"], "chair"))
COUNT0 = 28.75; STEP = 0.85; NCOUNT = 8
T_LIFT = COUNT0 + NCOUNT * STEP      # 35.55
T_GULL0 = COUNT0 + 0.9; T_GULL1 = T_GULL0 + 0.9
T_SIDE = COUNT0 + 3.2
T_IGN = T_LIFT - 1.6
T_HIT = T_LIFT + 1.0; FLY_D = 0.75
CUT_AFTER = T_HIT + 1.25
T_CHAIR = CUT_AFTER + 0.55
T_SITUP = CUT_AFTER + 1.45; T_SKY = T_SITUP + 0.4
CUT_GATOR = T_SITUP + 1.45; T_CAPON = CUT_GATOR + 1.0
CUT_STARE = CUT_GATOR + 1.85
N4 = CUT_STARE + 1.15; NEWS.append((N4, N4 + 2.2, ["FLORIDA MAN", "LAUNCHED", "BY LAUNCH"], "launched"))
CUT_ASK = N4 + 2.35
T_ASK = CUT_ASK + 0.2; ASK_HOLD = 8.6
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    return "cave" if t < CUT_F - FR else "fl"

# ================================================================ helpers
def bands(cr, vx0, vy0, vx1, vy1, c_top, c_bot, y_top, y_bot, step=140):
    for k in range(int((vy1 - vy0) // step) + 2):
        y = vy0 + k * step
        u = min(1.0, max(0.0, (y - y_top) / (y_bot - y_top)))
        cr.rectangle(vx0 - 10, y, vx1 - vx0 + 20, step + 1); cr.set_source_rgb(*lerp(c_top, c_bot, u)); cr.fill()

GRASS = (0.56, 0.76, 0.40)
SAND = (0.96, 0.88, 0.66)
SEA = (0.22, 0.62, 0.78)

def sign_board(cr, x, top, w, h, sid, fill=(0.98, 0.95, 0.85), post=(0.55, 0.40, 0.28)):
    for d in (-1, 1):
        sk_rect(cr, x + d * w * 0.35 - 14, top + h - 20, x + d * w * 0.35 + 14, FLOOR_Y - 10, 3, sid=sid + (d > 0), fill=post)
    sk_rect(cr, x - w / 2, top, x + w / 2, top + h, 6, sid=sid + 2, fill=fill)

# ================================================================ the rocket
def rocket_y(t):
    if t < T_LIFT: return 0.0
    u = t - T_LIFT
    return -(260 * u + 900 * u * u)

def rocket(cr, t):
    x, base = RX, HORIZON + 10
    # launch tower
    tw = RX - 190
    for d in (-40, 40):
        sketch_line(cr, [(tw + d, base), (tw + d, base - 1050)], 7, sid=70000 + (d > 0), amp=0.1, color=(0.75, 0.22, 0.18))
    for k in range(10):
        y0 = base - 105 * k
        sketch_line(cr, [(tw - 40, y0), (tw + 40, y0 - 105)], 4, sid=70010 + k, amp=0.1, color=(0.75, 0.22, 0.18))
    sketch_line(cr, [(tw + 40, base - 820), (x - 45, base - 820)], 6, sid=70030, amp=0.1, color=(0.75, 0.22, 0.18))
    dy = rocket_y(t)
    if dy < -3500: return
    cr.save(); cr.translate(0, dy)
    # flame
    if t >= T_LIFT - 0.15:
        fl = 1.0 + 0.15 * math.sin(t * 60)
        L_ = 260 * fl * min(1.0, 0.4 + ramp(t, T_LIFT - 0.15, T_LIFT + 0.4))
        sk_poly(cr, [(x - 50, base - 40), (x + 50, base - 40), (x, base - 40 + L_)], 4, sid=70040, fill=(1.0, 0.62, 0.15), amp=0.4)
        sk_poly(cr, [(x - 25, base - 40), (x + 25, base - 40), (x, base - 40 + L_ * 0.6)], 2, sid=70041, fill=(1.0, 0.95, 0.55), amp=0.3)
    # boosters + body + nose
    for d in (-1, 1):
        bx = x + d * 72
        sk_rect(cr, bx - 26, base - 560, bx + 26, base - 40, 5, sid=70050 + (d > 0), fill=(0.96, 0.96, 0.94))
        sk_poly(cr, [(bx - 26, base - 560), (bx, base - 640), (bx + 26, base - 560)], 5, sid=70052 + (d > 0), fill=(0.96, 0.96, 0.94))
    sk_rect(cr, x - 46, base - 900, x + 46, base - 40, 6, sid=70060, fill=(1.0, 1.0, 1.0))
    sk_poly(cr, [(x - 46, base - 900), (x, base - 1040), (x + 46, base - 900)], 6, sid=70061, fill=(1.0, 1.0, 1.0))
    sk_rect(cr, x - 46, base - 420, x + 46, base - 380, 3, sid=70062, fill=(0.18, 0.18, 0.22))
    for d in (-1, 1):
        sk_poly(cr, [(x + d * 46, base - 140), (x + d * 100, base - 40), (x + d * 46, base - 60)], 4, sid=70063 + (d > 0), fill=(0.18, 0.18, 0.22))
    cr.restore()

def rocket_trail(cr, t):
    """the smoke column from the pad to the climbing rocket (drawn in the world, behind the water line)."""
    if t < T_LIFT: return
    base = HORIZON + 10
    top = base + rocket_y(t) - 40 + 260
    n = 14
    for k in range(n):
        y = lerp(base, top, k / (n - 1))
        r = 70 + 30 * (k % 3) + 140 * (1 - k / n) * ramp(t, T_LIFT, T_LIFT + 2.0)
        O.draw_smoke_puff(cr, RX + 30 * math.sin(k * 1.7 + t), y, r, alpha=0.95)

def ign_smoke(cr, t):
    """smoke at the pad: starts at ignition, billows when it lifts."""
    if t < T_IGN: return
    k = ramp(t, T_IGN, T_LIFT, "linear")
    base = HORIZON + 10
    for j in range(7):
        dx = (j - 3) * (90 + 260 * ramp(t, T_LIFT, T_LIFT + 1.0))
        r = 60 + 90 * k + 160 * ramp(t, T_LIFT, T_LIFT + 1.0)
        O.draw_smoke_puff(cr, RX + dx, base - 40 - 30 * (j % 2), r, alpha=0.95)

# ================================================================ the blast wall (crosses the water)
def wall_front(t):
    """x of the smoke wall's leading edge."""
    if t < T_LIFT + 0.2: return None
    u = ramp(t, T_LIFT + 0.2, T_HIT, "inn")
    return lerp(RX - 300, BEACH_H + 60, u) if t < T_HIT else BEACH_H + 60 - 3200 * (t - T_HIT)

def blast_wall(cr, t):
    xf = wall_front(t)
    if xf is None or t >= CUT_AFTER: return
    span = (RX + 400) - xf
    n = max(4, int(span // 220) + 1)
    for j in range(n):
        x = xf + j * 220
        h = 1 - j / (n + 2)
        for row in range(3):
            y = FLOOR_Y - 120 - row * 300 * (0.6 + 0.4 * h) + 30 * math.sin(j * 1.3 + t * 3)
            O.draw_smoke_puff(cr, x + 40 * math.sin(row + j), y, 170 + 70 * (row % 2), alpha=0.97)

# ================================================================ world
def flamingo(cr, x, sid=71000):
    yb = FLOOR_Y + 30
    sketch_line(cr, [(x, yb), (x, yb - 230)], 3, sid=sid, amp=0.1, color=(0.25, 0.25, 0.25))
    sketch_line(cr, [(x + 30, yb), (x + 10, yb - 230)], 3, sid=sid + 1, amp=0.1, color=(0.25, 0.25, 0.25))
    pink = (0.98, 0.50, 0.68)
    sk_ell(cr, x + 10, yb - 280, 95, 58, 4, sid=sid + 2, fill=pink)
    sketch_line(cr, [(x - 60, yb - 300), (x - 85, yb - 400), (x - 55, yb - 470)], 18, sid=sid + 3, amp=0.1, color=pink)
    sketch_line(cr, [(x - 60, yb - 300), (x - 85, yb - 400), (x - 55, yb - 470)], 3, sid=sid + 4, amp=0.1, alpha=0.5)
    sk_circ(cr, x - 55, yb - 485, 26, 4, sid=sid + 5, fill=pink)
    sk_poly(cr, [(x - 35, yb - 495), (x + 20, yb - 480), (x - 5, yb - 460), (x - 35, yb - 475)], 3, sid=sid + 6, fill=(0.12, 0.12, 0.14))
    sk_circ(cr, x - 58, yb - 490, 5, 2, sid=sid + 7, fill=(0.05, 0.05, 0.05))

def pond(cr, t, sid=71100):
    sk_ell(cr, POND_X, FLOOR_Y - 110, 520, 95, 5, sid=sid, fill=(0.30, 0.55, 0.52))
    cr.save(); cr.translate(POND_X, FLOOR_Y - 110); cr.scale(1.0, 0.18)
    for k in range(3):
        r = 120 + 120 * k + 30 * math.sin(t * 2 + k)
        cr.arc(0, 0, r, 0.2, 1.2)
        cr.new_sub_path()
    cr.restore(); cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(4); cr.stroke()
    # reeds
    for k, dx in enumerate((-560, -520, 470, 520, 560)):
        sketch_line(cr, [(POND_X + dx, FLOOR_Y - 100), (POND_X + dx + 15, FLOOR_Y - 330 - 30 * (k % 2))], 5, sid=sid + 10 + k, amp=0.2,
                    color=(0.30, 0.45, 0.20))
        sk_ell(cr, POND_X + dx + 15, FLOOR_Y - 330 - 30 * (k % 2), 12, 34, 3, sid=sid + 20 + k, fill=(0.50, 0.32, 0.18))
    # bubbles / the eyes
    if T_BUB <= t < CUT_G:
        for k in range(5):
            tt = (t - T_BUB - 0.13 * k)
            if tt < 0: continue
            q = (tt * 1.6) % 1.0
            cr.arc(POND_X - 80 + 37 * k, FLOOR_Y - 110 - 10 * q, 8 + 12 * q, 0, 2 * math.pi)
            cr.set_source_rgba(1, 1, 1, 0.8 * (1 - q)); cr.set_line_width(3); cr.stroke()
    if T_EYES <= t < CUT_G:
        u = smooth(ramp(t, T_EYES, T_EYES + 0.7))
        y = FLOOR_Y - 105 - 30 * u
        cr.save(); cr.rectangle(POND_X - 600, FLOOR_Y - 600, 1200, 490); cr.clip()
        for dx in (-140, -60):                   # eye bumps (facing left)
            sk_ell(cr, POND_X + dx, y + 20, 38, 30, 4, sid=sid + 40 + (dx > -100), fill=(0.36, 0.52, 0.30))
            sk_circ(cr, POND_X + dx, y + 8, 13, 3, sid=sid + 42 + (dx > -100), fill=(0.95, 0.85, 0.30))
            sk_ell(cr, POND_X + dx, y + 8, 3, 11, 0.1, sid=sid + 44, fill=(0.05, 0.05, 0.05), color=(0.05, 0.05, 0.05))
        sk_ell(cr, POND_X - 420, y + 26, 30, 18, 4, sid=sid + 46, fill=(0.36, 0.52, 0.30))
        cr.restore()
        cr.save(); cr.translate(POND_X - 100, FLOOR_Y - 90); cr.scale(1.0, 0.2)
        cr.arc(0, 0, 120 + 80 * u, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 1, 1, 0.4); cr.set_line_width(4); cr.stroke()

def welcome_sign(cr, sid=71200):
    x = WELCOME_X; top = FLOOR_Y - 1180; w, h = 1050, 560
    sign_board(cr, x, top, w, h, sid, fill=(0.99, 0.97, 0.90), post=(0.85, 0.85, 0.85))
    sk_circ(cr, x - w / 2 + 150, top + h / 2, 105, 5, sid=sid + 5, fill=(1.0, 0.62, 0.15))       # an orange
    sk_poly(cr, [(x - w / 2 + 150, top + h / 2 - 105), (x - w / 2 + 200, top + h / 2 - 150), (x - w / 2 + 240, top + h / 2 - 120)],
            3, sid=sid + 6, fill=(0.30, 0.60, 0.25))
    draw_text(cr, "WELCOME TO", x + 90, top + 130, 62, color=(40, 90, 120))
    draw_text(cr, "FLORIDA", x + 90, top + 270, 150, color=(230, 110, 30))
    draw_text(cr, "THE SUNSHINE STATE", x + 90, top + 430, 54, color=(40, 90, 120))

def temp_sign(cr, t, sid=71300):
    x = TEMP_X; top = FLOOR_Y - 1050
    sk_rect(cr, x - 18, top + 300, x + 18, FLOOR_Y - 10, 4, sid=sid, fill=(0.6, 0.6, 0.62))
    sk_rect(cr, x - 300, top, x + 300, top + 320, 7, sid=sid + 1, fill=(0.08, 0.08, 0.10))
    red = (255, 70, 50)
    if t < T_HUM:
        draw_text(cr, "98\u00b0F", x, top + 160, 170, color=red)
    else:
        k = back_out(ramp(t, T_HUM, T_HUM + 0.15), 1.4)
        draw_text(cr, "HUMIDITY", x, top + 100, 84, color=red, alpha=min(1.0, k))
        draw_text(cr, "100%", x, top + 225, 130 * max(0.3, k), color=red)

def palms(cr, t, xs, sid):
    for j, (x, h, bend) in enumerate(xs):
        O.draw_palm(cr, x, t, h=h, bend=bend, sid=sid + 50 * j)

def countdown_board(cr, t, sid=71400):
    x = COUNT_X; top = FLOOR_Y - 1000
    sk_rect(cr, x - 16, top + 260, x + 16, FLOOR_Y - 10, 4, sid=sid, fill=(0.6, 0.6, 0.62))
    sk_rect(cr, x - 260, top, x + 260, top + 280, 7, sid=sid + 1, fill=(0.08, 0.08, 0.10))
    amber = (255, 170, 40)
    draw_text(cr, "LAUNCH", x, top + 60, 52, color=(200, 200, 210))
    if t < COUNT0:
        draw_text(cr, "TODAY", x, top + 170, 110, color=amber)
    elif t < T_LIFT:
        n = NCOUNT - int((t - COUNT0) / STEP)
        draw_text(cr, "T-%d" % n, x, top + 175, 140, color=amber)
    else:
        if int(t * 6) % 2 == 0 or t > T_LIFT + 1.5:
            draw_text(cr, "LIFTOFF", x, top + 175, 96, color=amber)

def florida(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    bands(cr, vx0, vy0, vx1, vy1, (0.40, 0.70, 0.95), (0.80, 0.92, 0.98), HORIZON - 2500, HORIZON)
    # the sun (big, hot)
    sx, sy = FX - 250, HORIZON - 1950
    if vx0 - 600 < sx < vx1 + 600:
        cr.arc(sx, sy, 420, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.85, 0.3, 0.25); cr.fill()
        sk_circ(cr, sx, sy, 260, 6, sid=71500, fill=(1.0, 0.86, 0.30))
    for j, (cx, cy) in enumerate(((FX - 600, HORIZON - 1700), (FX + 2400, HORIZON - 1900), (FX + 4300, HORIZON - 1600), (FX + 5600, HORIZON - 2000))):
        if vx0 - 600 < cx < vx1 + 600: O.draw_cloud(cr, cx, cy, s=2.2)
    # the far shore + the launch site
    cr.rectangle(vx0 - 10, HORIZON - 30, vx1 - vx0 + 20, 40); cr.set_source_rgb(0.50, 0.62, 0.45); cr.fill()
    if vx0 - 900 < RX < vx1 + 900:
        rocket(cr, t)
        ign_smoke(cr, t)
    # the water
    cr.rectangle(vx0 - 10, HORIZON + 10, vx1 - vx0 + 20, SHORE - HORIZON); cr.set_source_rgb(*SEA); cr.fill()
    sketch_line(cr, [(vx0 - 10, HORIZON + 10), (vx1 + 10, HORIZON + 10)], 4, sid=71510, amp=0.1)
    for k in range(int((vx1 - vx0) // 260) + 2):
        wx = vx0 - (vx0 % 260) + k * 260 + 40 * math.sin(t * 1.5 + k)
        for row in range(2):
            y = HORIZON + 80 + row * 120
            sketch_line(cr, [(wx, y), (wx + 40, y - 14), (wx + 80, y)], 4, sid=71520 + (k + row) % 30, amp=0.2, color=(1, 1, 1), alpha=0.6)
    # the ground plane: grass (left) / sand (right)
    cr.rectangle(vx0 - 10, SHORE, min(vx1, SANDX) - vx0 + 20, vy1 - SHORE + 10); cr.set_source_rgb(*GRASS); cr.fill()
    if vx1 > SANDX:
        cr.rectangle(SANDX, SHORE, vx1 - SANDX + 20, vy1 - SHORE + 10); cr.set_source_rgb(*SAND); cr.fill()
    sketch_line(cr, [(vx0 - 10, SHORE), (vx1 + 10, SHORE)], 5, sid=71530, amp=0.2)
    if vx0 < SANDX - 200:   # grass tufts
        for k in range(int((min(vx1, SANDX) - vx0) // 150) + 2):
            gx = vx0 - (vx0 % 150) + k * 150
            if gx > SANDX - 60: break
            gy = FLOOR_Y + 60 + 50 * ((int(gx // 150) * 7) % 3)
            sketch_line(cr, [(gx, gy), (gx + 10, gy - 30), (gx + 20, gy)], 3, sid=71540 + k % 30, amp=0.2, color=(0.30, 0.50, 0.22))
    if vx1 > SANDX:
        for k in range(int((vx1 - max(vx0, SANDX)) // 130) + 2):
            gx = max(vx0, SANDX) - (max(vx0, SANDX) % 130) + k * 130
            gy = FLOOR_Y + 40 + 60 * ((int(gx // 130) * 5) % 3)
            cr.arc(gx, gy, 5, 0, 2 * math.pi); cr.set_source_rgba(0.6, 0.5, 0.3, 0.5); cr.fill()
    # things on the lawn
    if vx0 - 900 < WELCOME_X < vx1 + 900: welcome_sign(cr)
    if vx0 - 600 < TEMP_X < vx1 + 600: temp_sign(cr, t)
    if vx0 - 700 < POND_X < vx1 + 700: pond(cr, t)
    if vx0 - 300 < FLAM_X < vx1 + 300: flamingo(cr, FLAM_X)
    palms(cr, t, [(FX - 1900, 1250, 0.1), (FX - 2350, 1100, -0.15), (SANDX - 120, 1350, 0.2), (SANDX + 150, 1150, -0.1),
                  (BEACH_H - 1300, 1250, 0.15)], 71600)
    if vx0 - 600 < COUNT_X < vx1 + 600: countdown_board(cr, t)
    # the sinkhole
    if t >= T_SINK:
        k = back_out(ramp(t, T_SINK, T_SINK + 0.18), 1.4)
        sk_ell(cr, HOLE_X, FLOOR_Y + 20, 300 * k, 52 * k, 5, sid=71700, fill=(0.06, 0.05, 0.04))

def world(cr, t):
    if mode(t) == "cave":
        E53.bottom_world(cr, TF); E53.burst(cr, TF)
    else:
        florida(cr, t)

def hole_front(cr, t, p, ly):
    """grass in front of him while he's down in the sinkhole (hides whatever is below the rim)."""
    if ly != "front" or mode(t) != "fl" or not (CUT_F - FR <= t < T_HOP + 0.2): return
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.save()
    cr.rectangle(vx0 - 10, FLOOR_Y + 20, vx1 - vx0 + 20, vy1 - FLOOR_Y); cr.clip()
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    cr.rectangle(vx0 - 10, FLOOR_Y + 20, vx1 - vx0 + 20, vy1 - FLOOR_Y)
    if t >= T_SINK:
        cr.save(); cr.translate(HOLE_X, FLOOR_Y + 20); cr.scale(1.0, 52 / 300); cr.arc(0, 0, 300, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(*GRASS); cr.fill()
    cr.restore()
    if t < T_SINK: return
    cr.save(); cr.translate(HOLE_X, FLOOR_Y + 20); cr.scale(1.0, 52 / 300); cr.arc(0, 0, 300, 0, math.pi); cr.restore()
    cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()

# ================================================================ the gator
GREEN = (0.36, 0.52, 0.30); GREEN_D = (0.26, 0.40, 0.22); BELLY = (0.78, 0.80, 0.58)
def gator(cr, x, yb, s=1.25, face=-1, mouth=0.0, lid=0.35, walk=0.0, flop=0.0, look=0.0, smile=0.0, sid=72000):
    """a big cartoon alligator, body centre x on the ground yb. face=-1 looks left. mouth 0..1 opens the jaws (a yawn)."""
    cr.save(); cr.translate(x, yb); cr.scale(s * (-1 if face < 0 else 1), s)
    lift = 55 * (1 - flop)
    # legs (behind)
    for k, lx in enumerate((-260, -90, 90, 220)):
        ph = walk * 2 * math.pi + (0 if k % 2 == 0 else math.pi)
        dx = 28 * math.sin(ph) * (1 - flop)
        if flop > 0.5:
            sk_ell(cr, lx + 30, -12, 55, 16, 4, sid=sid + k, fill=GREEN_D)
        else:
            sk_rect(cr, lx - 24 + dx, -lift - 30, lx + 24 + dx, -4, 4, sid=sid + k, fill=GREEN_D)
            sk_ell(cr, lx + 14 + dx, -6, 36, 12, 3, sid=sid + 10 + k, fill=GREEN_D)
    cr.translate(0, -lift)
    # tail + body
    body = [(-760, -10), (-560, -40), (-380, -80), (-250, -120), (0, -135), (150, -130), (230, -110), (230, -30), (150, -8),
            (-250, -6), (-420, -10), (-600, -6)]
    sk_poly(cr, body, 5, sid=sid + 20, fill=GREEN, amp=0.3)
    sk_poly(cr, [(-250, -6), (150, -8), (200, -26), (-200, -30)], 3, sid=sid + 21, fill=BELLY, amp=0.2)
    for k in range(10):   # the bumps along the back
        bx = -640 + 80 * k
        by = -20 - 115 * min(1.0, max(0.0, (bx + 700) / 450)) if bx < -250 else -128
        sk_poly(cr, [(bx - 22, by + 6), (bx, by - 26), (bx + 22, by + 6)], 3, sid=sid + 30 + k, fill=GREEN_D)
    # lower jaw
    sk_poly(cr, [(200, -60), (580, -48), (600, -30), (560, -16), (200, -14)], 5, sid=sid + 50, fill=GREEN, amp=0.2)
    ang = -0.75 * mouth
    if mouth > 0.03:   # the inside of the mouth
        hx, hy = 215, -62
        tip = (hx + 380 * math.cos(ang), hy + 380 * math.sin(ang))
        sk_poly(cr, [(hx, hy), (tip[0], tip[1] + 10), (580, -46)], 3, sid=sid + 51, fill=(0.92, 0.50, 0.52))
        for k in range(6):   # bottom teeth
            tx = 260 + 52 * k
            sk_poly(cr, [(tx, -46), (tx + 12, -72), (tx + 24, -46)], 2, sid=sid + 52 + k, fill=(1, 1, 1))
    # upper head (rotates about the hinge)
    cr.save(); cr.translate(215, -62); cr.rotate(ang)
    up = [(-15, 0), (5, -60), (45, -82), (95, -70), (345, -22), (385, -8), (370, 8), (0, 8)]
    sk_poly(cr, up, 5, sid=sid + 60, fill=GREEN, amp=0.2)
    for k in range(7):   # top teeth peeking out
        tx = 40 + 48 * k
        sk_poly(cr, [(tx, 6), (tx + 11, 28), (tx + 22, 6)], 2, sid=sid + 61 + k, fill=(1, 1, 1))
    sk_ell(cr, 360, -18, 9, 6, 2, sid=sid + 70, fill=(0.1, 0.1, 0.1))
    # the eye (bump on top)
    sk_circ(cr, 60, -78, 30, 4, sid=sid + 71, fill=GREEN)
    sk_circ(cr, 64, -82, 19, 3, sid=sid + 72, fill=(0.96, 0.86, 0.32))
    sk_ell(cr, 64 + 6 * look, -82, 4, 14, 0.1, sid=sid + 73, fill=(0.05, 0.05, 0.05), color=(0.05, 0.05, 0.05))
    if lid > 0.02:
        cr.save(); cr.arc(64, -82, 20, 0, 2 * math.pi); cr.clip()
        cr.rectangle(30, -110, 70, 4 + 38 * lid); cr.set_source_rgb(*GREEN); cr.fill_preserve()
        cr.restore()
        sketch_line(cr, [(44, -102 + 38 * lid), (84, -102 + 38 * lid)], 3, sid=sid + 74, amp=0.1)
    if smile > 0.02:
        sketch_line(cr, [(150, 4), (210, 8 - 14 * smile), (250, 2 - 20 * smile)], 4, sid=sid + 75, amp=0.1)
    cr.restore()
    cr.restore()

def gator_head_top(x, yb, s=1.25, face=-1, flop=1.0):
    lift = 55 * (1 - flop)
    lx, ly = 215 + 64, -62 - 100 - lift
    return (x + (-1 if face < 0 else 1) * lx * s, yb + ly * s)

def gator_state(t, p):
    """(x, yb, face, kw) or None."""
    if mode(t) != "fl" or t < CUT_G - FR: return None
    if t < G_WALK1:
        u = ramp(t, CUT_G, G_WALK1, "out")
        return (lerp(POND_X - 250, LAWN_H + 1050, u), FLOOR_Y, -1, dict(walk=(t - CUT_G) * 1.6 * (1 - u * 0.5), lid=0.3))
    if t < T_REVEAL + 0.6:
        kw = dict(lid=0.35)
        if T_JAW <= t < T_YAWN + 0.5:
            kw["mouth"] = smooth(ramp(t, T_JAW, T_JAW + 0.3)) * (1 - smooth(ramp(t, T_YAWN, T_YAWN + 0.45)))
            kw["lid"] = 0.6 if t >= T_JAW + 0.3 else 0.35
        if t >= T_FLOP: kw["flop"] = smooth(ramp(t, T_FLOP, T_FLOP + 0.25)); kw["lid"] = 0.55
        if T_FACE <= t < T_JAW: kw["look"] = -1.0
        return (LAWN_H + 1050, FLOOR_Y, -1, kw)
    if t < CUT_SIT - FR:   # waddles after him to the beach (fast)
        u = ramp(t, RUN1 + 0.2, RUN1 + 1.7, "linear")
        x = lerp(LAWN_H + 1050, G_BEACH, u)
        return (x, FLOOR_Y, 1, dict(walk=(t - RUN1) * 3.2 if 0 < u < 1 else 0.0, lid=0.35, flop=0.0 if 0 < u < 1 else 0.0))
    kw = dict(flop=1.0, lid=0.55)
    if T_SIDE <= t < T_SIDE + 1.6:
        kw["look"] = -1.0; kw["lid"] = 0.2
    if t >= T_CAPON: kw["smile"] = smooth(ramp(t, T_CAPON + 0.3, T_CAPON + 0.7)); kw["lid"] = 0.5
    return (G_BEACH, FLOOR_Y, 1, kw)

# ================================================================ the lawn chair
WEB = [(0.20, 0.62, 0.45), (1.0, 1.0, 1.0)]
def chair_back(cr, x, sid=73000):
    """a folding aluminium lawn chair, front view, seat at FLOOR_Y - 150 (back layer: back + seat)."""
    yb = FLOOR_Y
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 190, yb - 150), (x + d * 170, yb - 640)], 7, sid=sid + (d > 0), amp=0.1, color=(0.70, 0.72, 0.76))
    for k in range(6):   # webbing (vertical straps)
        x0 = x - 175 + k * 58
        sk_rect(cr, x0, yb - 630, x0 + 54, yb - 170, 3, sid=sid + 10 + k, fill=WEB[k % 2], amp=0.4)
    for k in range(4):   # horizontal straps
        y0 = yb - 600 + k * 110
        sk_rect(cr, x - 180, y0, x + 180, y0 + 40, 2, sid=sid + 20 + k, fill=WEB[(k + 1) % 2], amp=0.4, alpha=0.95)
    sk_rect(cr, x - 200, yb - 190, x + 200, yb - 135, 4, sid=sid + 30, fill=WEB[0])

def chair_front(cr, x, sid=73100):
    yb = FLOOR_Y
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 210, yb - 300), (x + d * 210, yb - 150), (x + d * 240, yb)], 7, sid=sid + (d > 0), amp=0.1,
                    color=(0.70, 0.72, 0.76))
        sketch_line(cr, [(x + d * 250, yb - 300), (x + d * 170, yb - 300)], 12, sid=sid + 2 + (d > 0), amp=0.1, color=(0.85, 0.85, 0.88))
    sketch_line(cr, [(x - 230, yb - 20), (x + 230, yb - 20)], 6, sid=sid + 5, amp=0.1, color=(0.70, 0.72, 0.76))

def chair_folded(cr, x, y, ang, sid=73200):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -260, -60, 260, 60, 6, sid=sid, fill=(0.80, 0.82, 0.86))
    for k in range(8):
        x0 = -240 + k * 60
        sk_rect(cr, x0, -50, x0 + 56, 50, 2, sid=sid + 1 + k, fill=WEB[k % 2], amp=0.4)
    cr.restore()

def chair_open_small(cr, x, y, ang, sid=73300):
    """the chair tumbling through the air (simple)."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -150, -220, 150, 120, 5, sid=sid, fill=WEB[0])
    for k in range(5):
        x0 = -130 + k * 55
        sk_rect(cr, x0, -200, x0 + 26, 100, 2, sid=sid + 1 + k, fill=WEB[1], amp=0.4)
    for d in (-1, 1):
        sketch_line(cr, [(d * 150, 120), (d * 190, 260)], 7, sid=sid + 8 + (d > 0), amp=0.1, color=(0.70, 0.72, 0.76))
    cr.restore()

# ================================================================ the seagull + the cap
def gull_pos(t, p):
    if not (T_GULL0 <= t < T_LIFT + 0.8): return None
    hx, hy = p["head"]
    perch = (hx + 6, hy - 205)
    if t < T_GULL1:
        u = ramp(t, T_GULL0, T_GULL1, "out")
        return (lerp(perch[0] + 900, perch[0], u), lerp(perch[1] - 600, perch[1], u) - 120 * math.sin(math.pi * u), 1.0 - u, -1)
    if t < T_LIFT + 0.05:
        return (perch[0], perch[1], 0.0, -1)
    u = ramp(t, T_LIFT + 0.05, T_LIFT + 0.8, "inn")
    return (lerp(perch[0], perch[0] - 1300, u), lerp(perch[1], perch[1] - 900, u), math.sin(t * 40), -1)

def cap_flight(t):
    """the cap after the blast: (x, y, ang) in world, or None."""
    if t < T_HIT: return None
    if t < CUT_AFTER:
        u = t - T_HIT
        return ("fly", u)
    return None

# ================================================================ props
CAP_HIT = [None]
def props_main(cr, t, p, ly):
    m = mode(t)
    hx, hy = p["head"]
    if m == "cave":
        if ly == "front": cap(cr, hx, hy - 112, s=1.2, ang=p.get("tilt", 0.0) - 0.08)
        return
    gs = gator_state(t, p)
    seated = CUT_SIT - FR <= t < T_HIT
    if ly == "back":
        if t < CUT_AFTER: blast_wall_back(cr, t)
        if gs and gs[0] > p["hip"][0] + 200: gator(cr, gs[0], gs[1], face=gs[2], **gs[3])
        if POP_C <= t < CUT_SIT - FR:      # the chair, standing open next to him
            chair_back(cr, BEACH_H); chair_front(cr, BEACH_H)
        if seated: chair_back(cr, BEACH_H)
    if ly == "front":
        if seated: chair_front(cr, BEACH_H)
        if gs and gs[0] <= p["hip"][0] + 200: gator(cr, gs[0], gs[1], face=gs[2], **gs[3])
        # his cap
        if t < T_HIT:
            cap(cr, hx, hy - 112, s=1.2, ang=p.get("tilt", 0.0) - 0.08)
            CAP_HIT[0] = (hx, hy - 112)
        elif t < CUT_AFTER:
            u = t - T_HIT
            cx, cy = CAP_HIT[0] if CAP_HIT[0] else (hx, hy - 112)
            cap(cr, cx - 1500 * u, cy - 1300 * u + 400 * u * u, s=1.2, ang=-u * 9)
        if CUT_GATOR - FR <= t and gs:
            hx2, hy2 = gator_head_top(gs[0], gs[1], face=gs[2], flop=gs[3].get("flop", 0.0))
            if t < T_CAPON:
                u = ramp(t, CUT_GATOR, T_CAPON, "linear")
                cap(cr, hx2 + 260 * math.sin(u * 7) * (1 - u), lerp(hy2 - 1400, hy2 + 4, u), s=1.0, ang=0.4 * math.sin(u * 9) * (1 - u))
            else:
                cap(cr, hx2, hy2 + 4, s=1.0, ang=0.1)
        g = gull_pos(t, p)
        if g:
            O.draw_seagull(cr, g[0], g[1], s=1.0, flap=g[2], facing=g[3])
        # the chair in the blast / folded on him
        if T_HIT <= t < CUT_AFTER:
            u = t - T_HIT
            chair_open_small(cr, BEACH_H - 1700 * u, FLOOR_Y - 400 - 900 * u + 500 * u * u, -u * 7)
        if CUT_AFTER - FR <= t < T_SITUP - FR:
            if t >= T_CHAIR - 0.35:
                u = ramp(t, T_CHAIR - 0.35, T_CHAIR, "inn")
                chair_folded(cr, LAND_X + 40, lerp(FLOOR_Y - 1500, FLOOR_Y - 120, u), lerp(-1.2, -0.12, u))
        if T_SITUP - FR <= t < CUT_GATOR - FR:
            chair_folded(cr, p["hip"][0] + 10, FLOOR_Y - 150, -0.08)
        if t >= CUT_AFTER - FR and t < CUT_GATOR and m == "fl":
            for j in range(4):   # left-over smoke wisps
                q = ramp(t, CUT_AFTER, CUT_AFTER + 2.0)
                O.draw_smoke_puff(cr, LAND_X - 600 + 400 * j, FLOOR_Y - 120 - 200 * q, 120 + 60 * q, alpha=0.7 * (1 - q))
        if T_SINK <= t < T_SINK + 0.8:
            q = ramp(t, T_SINK, T_SINK + 0.8)
            for j in range(5):
                O.draw_smoke_puff(cr, HOLE_X - 320 + 160 * j, FLOOR_Y - 40 - 160 * q, 80 + 120 * q, alpha=0.8 * (1 - q), dark=-0.1)
        if T_HOP + HOP_D <= t < T_HOP + HOP_D + 0.5:
            q = ramp(t, T_HOP + HOP_D, T_HOP + HOP_D + 0.5)
            for j in range(3):
                O.draw_smoke_puff(cr, LAWN_H - 150 + 150 * j, FLOOR_Y - 30 - 60 * q, 50 + 50 * q, alpha=0.6 * (1 - q))

def blast_wall_back(cr, t):
    blast_wall(cr, t)
    rocket_trail(cr, t)

# ================================================================ the newspaper (screen space, under the card)
def doodle(cr, kind, w, h):
    """a tiny ink 'photo' in a w x h box at the origin (top-left)."""
    cx, cy = w / 2, h / 2
    def stick(x, y, s=1.0, ang=0.0):
        cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
        sk_circ(cr, 0, -60, 26, 3, sid=74000, fill=(1, 1, 1))
        sketch_line(cr, [(0, -86), (8, -104), (-4, -112)], 3, sid=74001, amp=0.2)
        sketch_line(cr, [(0, -34), (0, 20)], 4, sid=74002, amp=0.2)
        sketch_line(cr, [(-26, -10), (0, -24), (26, -10)], 3, sid=74003, amp=0.2)
        sketch_line(cr, [(-18, 56), (0, 20), (18, 56)], 3, sid=74004, amp=0.2)
        cr.restore()
    if kind == "hole":
        sk_ell(cr, cx, h - 40, 110, 22, 3, sid=74010, fill=(0.1, 0.1, 0.1))
        stick(cx, h - 70, 0.9)
        cr.rectangle(0, h - 40, w, 40); cr.set_source_rgb(0.75, 0.75, 0.72); cr.fill()
        sk_ell(cr, cx, h - 40, 110, 22, 3, sid=74011, fill=None)
    elif kind == "gator":
        stick(cx - 70, h - 66, 0.9)
        sk_poly(cr, [(cx - 20, h - 22), (cx + 130, h - 40), (cx + 130, h - 10), (cx - 20, h - 8)], 3, sid=74020, fill=(0.55, 0.55, 0.52))
        sk_circ(cr, cx + 40, h - 44, 10, 2, sid=74021, fill=(0.55, 0.55, 0.52))
    elif kind == "chair":
        sk_rect(cr, cx - 120, h - 110, cx - 40, h - 20, 3, sid=74030, fill=(0.8, 0.8, 0.8))
        stick(cx - 80, h - 70, 0.8)
        sk_rect(cr, cx + 70, h - 170, cx + 90, h - 20, 3, sid=74031, fill=(0.95, 0.95, 0.95))
        sk_poly(cr, [(cx + 70, h - 170), (cx + 80, h - 195), (cx + 90, h - 170)], 3, sid=74032, fill=(0.95, 0.95, 0.95))
    elif kind == "launched":
        for j in range(4):
            sk_circ(cr, 40 + 60 * j, h - 30 - 10 * (j % 2), 34, 2, sid=74040 + j, fill=(0.85, 0.85, 0.85))
        stick(cx + 40, cy - 10, 0.85, ang=-1.0)
        for j in range(3):
            sketch_line(cr, [(cx + 120 + 20 * j, cy - 40 + 25 * j), (cx + 190 + 20 * j, cy - 40 + 25 * j)], 3, sid=74050 + j, amp=0.2)

def newspaper_ov(cr, t):
    if mode(t) != "fl": return
    for (t0, t1, lines, kind) in NEWS:
        if not (t0 <= t < t1): continue
        u = ramp(t, t0, t0 + 0.45, "out")
        ang = (1 - u) * 4 * math.pi - 0.06
        sc = 0.08 + 0.92 * u
        out = ramp(t, t1 - 0.3, t1, "inn")
        W_, H_ = 860, 700
        cr.save(); cr.translate(540, 1080 + 1500 * out); cr.rotate(ang); cr.scale(sc, sc)
        cr.translate(-W_ / 2, -H_ / 2)
        cr.rectangle(14, 18, W_, H_); cr.set_source_rgba(0, 0, 0, 0.25); cr.fill()
        sk_rect(cr, 0, 0, W_, H_, 5, sid=75000, fill=(0.96, 0.95, 0.90))
        draw_text(cr, "THE SUNSHINE TIMES", W_ / 2, 50, 48, color=(40, 40, 46))
        sketch_line(cr, [(30, 90), (W_ - 30, 90)], 4, sid=75001, amp=0.1)
        sketch_line(cr, [(30, 100), (W_ - 30, 100)], 2, sid=75002, amp=0.1)
        y = 165
        for j, ln in enumerate(lines):
            draw_text(cr, ln, W_ / 2, y + 88 * j, 80 if len(ln) <= 13 else 66, color=(15, 15, 18))
        py = y + 88 * len(lines) - 10
        cr.save(); cr.translate(40, py)
        pw, ph = 380, H_ - py - 40
        sk_rect(cr, 0, 0, pw, ph, 4, sid=75003, fill=(0.78, 0.78, 0.75))
        cr.rectangle(0, 0, pw, ph); cr.clip(); doodle(cr, kind, pw, ph)
        cr.restore()
        for k in range(int((H_ - py - 50) // 34)):
            yy = py + 14 + 34 * k
            sketch_line(cr, [(450, yy), (W_ - 40 - 30 * ((k * 3) % 2), yy)], 7, sid=75010 + k, amp=0.1, color=(0.6, 0.6, 0.6))
        cr.restore()

def sky_trail_ov(cr, t):
    """sitting up on the lawn: the rocket is a dot at the top of a long smoke trail (screen space)."""
    if not (T_SKY - 0.2 <= t < CUT_GATOR - FR): return
    u = ramp(t, T_SKY - 0.2, CUT_GATOR, "linear")
    pts = [(lerp(1000, 640, k / 12) + 60 * math.sin(k * 0.5), lerp(1250, 470 - 60 * u, k / 12)) for k in range(13)]
    for k, (x, y) in enumerate(pts):
        O.draw_smoke_puff(cr, x, y, 46 - 2 * k, alpha=0.9)
    x, y = pts[-1]
    cr.arc(x - 6, y - 30, 7, 0, 2 * math.pi); cr.set_source_rgb(0.1, 0.1, 0.1); cr.fill()
    cr.arc(x - 6, y - 18, 6, 0, 2 * math.pi); cr.set_source_rgb(1.0, 0.6, 0.15); cr.fill()

def smoke_ov(cr, t):
    """the blast fills the screen white, then clears after the cut."""
    if mode(t) != "fl": return
    a = 0.0
    if T_HIT - 0.15 <= t < CUT_AFTER: a = ramp(t, T_HIT + 0.05, T_HIT + 0.4)
    elif CUT_AFTER <= t < CUT_AFTER + 0.7: a = 1.0 - ramp(t, CUT_AFTER, CUT_AFTER + 0.7, "out")
    if a > 0.001:
        cr.set_source_rgba(0.97, 0.97, 0.96, a); cr.paint()
        rr = random.Random(int(t * 10))
        for j in range(8):
            if a > 0.6: O.draw_smoke_puff(cr, 100 + 130 * j + 30 * math.sin(t * 5 + j), 500 + 200 * (j % 4) + 400 * ((j * 3) % 2), 220, alpha=a)

# ================================================================ his body hooks
def shift(p, dx, dy):
    for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
    p["nowalk"] = 1.0

def hook_pre(t, p):
    if mode(t) == "fl":
        if T_SWEAT <= t < T_HIT:
            k = ramp(t, T_SWEAT, T_SWEAT + 1.2)
            p["sweat"] = max(p.get("sweat", 0.0), 1.0 * k)
    return p

SEAT_DY = -150.0
def hook_post(t, p):
    if mode(t) != "fl": return p
    if CUT_F - FR <= t < T_RISE1:
        u = smooth(ramp(t, T_RISE0, T_RISE1))
        shift(p, 0, 1150 * (1 - u))
    if T_RISE1 <= t < T_HOP + HOP_D:
        u = ramp(t, T_HOP, T_HOP + HOP_D)
        shift(p, 0, -200 * math.sin(math.pi * u))
    if CUT_SIT - FR <= t < T_HIT:
        for k in ("head", "neck", "hip", "lelb", "relb", "lhand", "rhand"):
            p[k] = (p[k][0], p[k][1] + SEAT_DY)
        for k in ("lknee", "rknee"):
            p[k] = (p[k][0], p[k][1] + SEAT_DY * 0.35)
        p["nowalk"] = 1.0
    if T_HIT <= t < CUT_AFTER:
        u = t - T_HIT
        shift(p, -1700 * min(u, FLY_D) / FLY_D * 0 - 1600 * u, SEAT_DY - 900 * u + 700 * u * u)
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=HB - 540)
S.auto_blinks = True
S.floor = False
S.card("tac_zac2010", "he goes to florida", "0", t0=0.3)
CAM_A = cam(HB + 260, 0.50, fs=1520)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)
S.background(world)
S.prop(props_main)
S.prop(hole_front)
S.overlays.insert(0, smoke_ov)
S.overlays.insert(1, newspaper_ov)
S.overlays.insert(0, sky_trail_ov)

# ---------------------------------------------------------------- A: ROCK BOTTOM
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_LR, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, HB + 1500 - 540, RUN_D)
S.camera(RUN0, *cam(HB + 1200, 0.50, fs=1520), RUN_D, "linear")
S.sfx(RUN0, "whoosh", 0.03, dur=0.4)

# ---------------------------------------------------------------- B: FLORIDA (the lawn)
CAM_L = cam(HOLE_X + 150, 0.46, fs=1580)
S.cut(CUT_F - FR, cam=CAM_L, x=HOLE_X - 540)
S.set(CUT_F - FR, "arms_in", "deadpan", dur=0.0, look=(0.0, -0.4), lid=0.35, nowalk=1.0)
S.sfx(T_TREM, "thud", 0.06); S.sfx(T_TREM + 0.3, "thud", 0.06); S.shake(T_TREM, 0.6, 6)
S.sfx(T_SINK, "kaboom", 0.12); S.shake(T_SINK, 0.4, 12)
S.sfx(T_RISE0, "slide_up", 0.04)
S.set(T_RISE1 - 0.1, "arms_in", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.4, nowalk=1.0)
S.set(T_US0, "stand", "dead_stare", dur=0.35, look=(0.0, 0.0), nowalk=1.0)
S.xkeys.append((T_HOP, LAWN_H - 540, HOP_D, "smooth")); S.x = LAWN_H - 540
S.set(T_HOP - 0.1, "crouch", "deadpan", dur=0.12, look=(0.6, 0.3), lid=0.4, nowalk=1.0)
S.set(T_HOP + 0.05, "jump_tuck", "deadpan", dur=0.12, look=(0.6, 0.3), lid=0.4, nowalk=1.0)
S.set(T_HOP + HOP_D - 0.05, "crouch", "deadpan", dur=0.08, ease="snap", lid=0.4, nowalk=1.0)
S.sfx(T_HOP + HOP_D, "thud", 0.07)
S.set(T_HOP + HOP_D + 0.2, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.4)
S.camera(T_HOP, *cam(LAWN_H + 80, 0.50, fs=1560), 0.6)
for (t0, t1, lines, kind) in NEWS:
    S.sfx(t0, "whoosh", 0.05, dur=0.45); S.sfx(t0 + 0.45, "pat", 0.06); S.sfx(t1 - 0.3, "whoosh", 0.03, dur=0.3)
# the welcome sign
S.camera(T_SIGN, *cam(WELCOME_X + 800, 0.40, fs=1600), 0.6)
S.set(T_SIGN, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.5), lid=0.3)
S.set(T_SIGN + 0.9, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
# the heat
S.camera(T_TEMP, *cam(TEMP_X + 380, 0.50, fs=1580), 0.55)
S.set(T_TEMP, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.6), lid=0.3)
S.sfx(T_HUM, "ding", 0.05)
S.set(T_SWEAT, "stand", "resigned", dur=0.6, turn=0.0, look=(0.0, 0.0), lid=0.55)
S.camera(T_CLOSE, *cam(LAWN_H + 20, 0.80, fs=1330), 1.3)
S.set(T_CLOSE + 0.6, "stand", "resigned", dur=0.8, look=(0.0, 0.0), lid=0.62, lean=0.0, stretch=-0.08, quiver=0.2)
for k in range(4): S.sfx(T_SWEAT + 0.4 + 0.35 * k, "drip", 0.03)
S.sfx(T_SWEAT, "simmer", 0.025, dur=1.4)
# the pond
S.sfx(T_BUB, "blub", 0.05); S.sfx(T_BUB + 0.35, "blub", 0.04)
S.camera(T_BUB - 0.05, *cam(LAWN_H + 900, 0.40, fs=1620), 0.6)
S.set(T_EYESR, "stand", "resigned", dur=0.4, turn=0.4, look=(1.0, 0.1), lid=0.5, stretch=-0.08)
S.camera(T_EYES - 0.1, *cam(POND_X - 200, 0.70, fs=1440), 0.6)
# CUT: the gator is out, coming straight at him
S.cut(CUT_G - FR, cam=cam(LAWN_H + 520, 0.42, fs=1600))
S.set(CUT_G - FR, "stand", "resigned", dur=0.0, turn=0.5, look=(1.0, 0.3), lid=0.45, stretch=-0.08)
for k in range(4): S.sfx(CUT_G + 0.1 + 0.42 * k, "thud", 0.05 + 0.012 * k)
S.camera(CUT_G + 0.2, *cam(LAWN_H + 420, 0.48, fs=1580), 1.4)
S.cut(T_FACE - FR, cam=cam(LAWN_H + 380, 0.62, fs=1500))
S.set(T_FACE - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.6), lid=0.4, stretch=-0.04)
S.set(T_LOOKDN, "stand", "deadpan", dur=0.3, turn=0.5, look=(0.9, 0.9), lid=0.3)
S.sfx(T_JAW, "squeak", 0.03)
S.set(T_JAW + 0.3, "stand", "deadpan", dur=0.25, turn=0.4, look=(0.9, 0.8), lid=0.1, eyescale=1.05, sweat=1.0)
S.set(T_JAW + 0.6, "stand", "dead_stare", dur=0.25, turn=0.0, look=(0.0, 0.0), sweat=1.0, twitch=0.6)
S.sfx(T_YAWN - 0.25, "whine", 0.015, dur=0.5)
S.sfx(T_FLOP + 0.1, "thud", 0.06)
S.set(T_FLOP, "stand", "deadpan", dur=0.3, turn=0.4, look=(0.9, 0.9), lid=0.4)
S.set(T_US1, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
# the rocket across the water
S.camera(T_REVEAL, *cam(RX - 600, 0.34, fs=1650), 0.55)
S.set(T_LOOKR, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, -0.3), lid=0.3)
S.sfx(T_REVEAL, "whoosh", 0.03, dur=0.3)
S.cut(RUN1 - 0.15 - FR, cam=cam(LAWN_H + 300, 0.42, fs=1600))
S.set(RUN1 - 0.15 - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN1, STAND_X - 540, RUN1_D)
S.camera(RUN1, *cam(STAND_X + 300, 0.42, fs=1600), RUN1_D + 0.3, "smooth")
S.sfx(RUN1, "whoosh", 0.03, dur=0.4)
# ---------------------------------------------------------------- C: the beach
S.set(RUN1 + RUN1_D + 0.3, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.cut(PULL_C - 0.2 - FR, cam=cam(STAND_X + 220, 0.55, fs=1530))
S.set(PULL_C - 0.2 - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
deadpan_pull(S, PULL_C, "chair", lambda cr, x, y, s, t, p: None, (BEACH_H, FLOOR_Y), held=False, narrow_w=40)
S.sfx(POP_C + 0.1, "clack", 0.05)
CAM_SIT = cam(BEACH_H + 420, 0.42, fs=1600)
S.cut(CUT_SIT - FR, cam=CAM_SIT, x=BEACH_H - 540)
S.set(CUT_SIT - FR, "sit_floor", "deadpan", dur=0.0, look=(0.6, -0.2), turn=0.3, lid=0.35, nowalk=1.0, **dict(L.POSES["chair_sit"]))
S.sfx(CUT_SIT, "squeak", 0.03)
# the countdown
for k in range(NCOUNT): S.sfx(COUNT0 + k * STEP, "tick", 0.05)
S.camera(COUNT0, *cam(BEACH_H + 750, 0.42, fs=1620), 0.6)
S.sfx(T_GULL1, "pat", 0.03)
S.set(T_GULL1 + 0.2, "sit_floor", "deadpan", dur=0.3, look=(0.0, -0.9), turn=0.0, lid=0.3, nowalk=1.0, **dict(L.POSES["chair_sit"]))
S.set(T_GULL1 + 0.9, "sit_floor", "dead_stare", dur=0.3, look=(0.0, 0.0), nowalk=1.0, **dict(L.POSES["chair_sit"]))
S.camera(T_GULL1 + 0.3, *cam(BEACH_H + 120, 0.62, fs=1480), 0.4)
S.set(T_SIDE, "sit_floor", "deadpan", dur=0.25, look=(1.0, 0.4), turn=0.3, lid=0.3, nowalk=1.0, **dict(L.POSES["chair_sit"]))
S.camera(T_SIDE, *cam(BEACH_H + 300, 0.52, fs=1530), 0.4)
S.set(T_SIDE + 1.6, "sit_floor", "deadpan", dur=0.25, look=(0.6, -0.2), turn=0.3, lid=0.35, nowalk=1.0, **dict(L.POSES["chair_sit"]))
S.camera(T_IGN - 0.2, *cam(BEACH_H + 800, 0.40, fs=1640), 0.6)
S.sfx(T_IGN, "wind", 0.06, dur=1.8)
S.camera(T_IGN + 0.6, *cam(BEACH_H + 760, 0.42, fs=1630), 1.0, "linear")
S.set(T_LIFT - 0.4, "sit_floor", "deadpan", dur=0.3, look=(0.9, -0.4), turn=0.4, lid=0.25, nowalk=1.0, **dict(L.POSES["chair_sit"]))
S.sfx(T_LIFT, "kaboom", 0.5); S.shake(T_LIFT, 1.2, 14); S.flash(T_LIFT, 0.3)
S.sfx(T_LIFT + 0.05, "wind", 0.10, dur=1.6)
S.sfx(T_LIFT + 0.1, "whoosh", 0.04, dur=0.5)
S.set(T_HIT - 0.25, "sit_floor", "deadpan", dur=0.2, look=(1.0, 0.0), turn=0.4, lid=0.0, eyescale=1.05, nowalk=1.0, **dict(L.POSES["chair_sit"]))
S.set(T_HIT, "flail", "deadpan", dur=0.1, ease="snap", look=(0.6, 0.0), lid=0.3, nowalk=1.0)
S.sfx(T_HIT, "kaboom", 0.25); S.shake(T_HIT, 0.8, 22); S.sfx(T_HIT + 0.05, "whoosh", 0.08, dur=0.7)
S.camera(T_HIT, *cam(BEACH_H - 1000, 0.40, fs=1500), 0.6, "out")
# ---------------------------------------------------------------- D: after the blast
S.cut(CUT_AFTER - FR, cam=cam(LAND_X + 150, 0.48, fs=1560), x=LAND_X - 540)
S.set(CUT_AFTER - FR, "lie_back", "deadpan", dur=0.0, look=(0.6, -1.0), lid=0.5, nowalk=1.0)
S.sfx(CUT_AFTER, "thud", 0.12); S.shake(CUT_AFTER, 0.3, 10)
S.sfx(T_CHAIR, "clack", 0.10); S.sfx(T_CHAIR + 0.04, "bonk", 0.05)
S.set(T_CHAIR + 0.05, "lie_back", "dead_stare", dur=0.1, ease="snap", look=(0.6, -1.0), lid=0.6, nowalk=1.0)
S.cut(T_SITUP - FR, cam=cam(LAND_X + 40, 0.62, fs=1470))
S.set(T_SITUP - FR, "sit_floor", "deadpan", dur=0.0, look=(0.0, 0.0), lid=0.45)
S.set(T_SKY, "sit_floor", "deadpan", dur=0.4, look=(0.5, -1.0), lid=0.25, tilt=-0.08)
S.set(T_SKY + 0.75, "sit_floor", "dead_stare", dur=0.3, look=(0.0, 0.0))
# the gator got the cap
S.cut(CUT_GATOR - FR, cam=cam(G_BEACH + 150, 0.56, fs=1520))
S.sfx(CUT_GATOR + 0.2, "whine", 0.012, dur=0.6)
S.sfx(T_CAPON, "pat", 0.05)
S.cut(CUT_STARE - FR, cam=cam(LAND_X + 40, 0.66, fs=1450))
S.set(CUT_STARE - FR, "sit_floor", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.set(CUT_STARE + 0.4, "sit_floor", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.45)
S.set(CUT_STARE + 1.0, "sit_floor", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)

# ---------------------------------------------------------------- the ask (the Florida beach, next to the gator)
AX = G_BEACH + 1250 * 0.6 + 330
S.cut(CUT_ASK - FR, cam=cam(AX - 220, 0.48, fs=1560), x=AX - 540)
S.x = AX - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(AX - 200, 0.52, fs=1540), 3.0)
S.blink(4.0, 9.0, 13.9, 24.0, 33.0)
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
        S.render("day055.mp4")

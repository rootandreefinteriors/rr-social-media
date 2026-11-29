"""Day 38: TikTok @gage_monster: "Make a poop". See BEATS.md.
Outside the barbershop his belly gurgles; the door sign flips to NO PUBLIC RESTROOM. He rides Jerry through a dust devil to a dead
MARS POTATO FARM with the LAST TOILET FOR 140,000,000 MILES. OCCUPIED. He waits, knocks (knock back), potty dance. FLUSH: an alien
walks out reading MARS DAILY. He goes in: empty roll; he pulls a giant roll from his hip; the strain builds... plop. The FERTILIZER
tank goes FULL, the whole farm sprouts and pops potatoes, a giant potato lifts the potty into the sky; it tips, he tumbles out onto a
pile of potatoes. Jerry eats the giant potato; Jerry's belly gurgles; it looks at the tiny potty: VACANT. The ask at the farm.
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
_spec = importlib.util.spec_from_file_location("ep037_episode", os.path.join(HERE, "..", "ep037", "episode.py"))
E37 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E37)
L.render_frame = _RF
E36, E35, E34, E33, E32 = E37.E36, E37.E35, E37.E34, E37.E33, E37.E32

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
RS = E33.RS
cam = E33.cam
rex_world = E33.rex_world
helmet = E33.helmet
HR = C.HEAD_R
potato = E34.potato

# ================================================================ places
SHOP_X = E37.SHOP_X
HX_E = E37.HX_E                    # him outside the barbershop (day 37 ask)
REX_S = E37.REX_E - 220.0          # Jerry outside the barbershop
DD = REX_S + 3300.0                # the dust devil (border)
FARM = 16200000.0                  # THE POTATO FARM
POT_X = FARM                       # the porta-potty
TANK_X = FARM + 950.0              # the FERTILIZER tank
GAUGE = (TANK_X, FLOOR_Y - 520.0)
REX_F = FARM - 1650.0              # Jerry at the farm (near foot), facing right
HX_W = FARM - 480.0                # him waiting at the door
HX_L = FARM + 1700.0               # where he lands (and the ask)
POT_LAND = FARM + 2650.0           # where the potty lands
SIGNF_X = FARM - 2700.0            # SOL 1 sign
STALL = 16600000.0                 # inside the stall
SEAT_H = FLOOR_Y - 250.0           # his hip on the toilet
PW, PH = 290.0, 1250.0             # potty half-width, height
GP_R = 800.0                       # the giant potato

# ================================================================ timeline
T_READ = 0.3
T_GURGLE = 1.6; T_SIGN = 2.05; T_SLIDER = 2.6
CUT_RIDE = 3.1; T_BOLT = 3.25
CUT_FARM = 5.1; T_STOPF = 5.9
CUT_RUN = 6.6; T_RUN1 = 7.0
T_RATTLE = 7.1
CUT_OCC = 7.75
CUT_WAIT = 8.55
T_KNOCK = 9.6; T_KNOCKBACK = 10.3
T_SWEAT = 11.0; T_SNIFF0 = 11.2; T_RECOIL = 11.9
T_DANCE0 = 12.6; T_STAREUS = 13.3; T_DANCE1 = 14.0
T_FLUSH = 14.15; T_DOOR0 = 14.55; T_DOOR1 = 14.85
T_AOUT1 = 15.1; T_AWALK0 = 15.8; T_AWALK1 = 17.4
T_IN0 = 16.15; T_IN1 = 16.65; T_HIDE = 16.7; T_SLAM = 16.85
CUT_OUTQ = 17.15
CUT_STALL = 18.15; T_TPLOOK = 18.45; T_FLICK = 18.85; T_STAREUS2 = 19.45
T_PULL = 20.2; POP_TP = T_PULL + 2.1
T_STRAIN0 = 22.8
CUT_SHAKE = 25.3
CUT_CLOSE = 26.8
T_SILENT = 28.2; T_PLOP = 28.85; T_RELIEF0, T_RELIEF1 = 29.0, 29.6
CUT_PIPE = 29.9; T_BULGE0, T_BULGE1 = 30.0, 30.5
CUT_GAUGE = 30.55; T_NEEDLE0, T_NEEDLE1 = 30.65, 31.15
CUT_FARMW = 31.45; T_GROW0 = 31.6; T_POP0 = 32.4
T_BULGEG = 33.5; T_RISE0, T_RISE1 = 33.85, 35.45
CUT_TILT = 35.65
CUT_FALL = 36.45; T_TIP0, T_TIP1 = 36.95, 37.25; T_OUT = 37.25; T_LAND = 38.75; T_PLAND = 38.45
T_ROLL1 = 40.6
T_DROP0, T_TONK = 39.75, 40.0
CUT_EAT = 40.55; T_CH = (41.05, 41.55, 42.05)
CUT_BUTTON = 42.5; T_JGURGLE = 42.7; T_JLOOK = 43.15; T_VACANT = 43.65; T_JLOOKHIM = 44.15; T_HELOOK = 44.45
CUT_VAC, CUT_VACB = 43.5, 44.05
CUT_ASK = 45.05
T_ASK = 45.2; HOLD = 10.0

# shots
def in_stall(t):
    return (CUT_STALL - FR <= t < CUT_SHAKE - FR or CUT_CLOSE - FR <= t < CUT_PIPE - FR or CUT_TILT - FR <= t < CUT_FALL - FR)
def inside_potty(t):
    """he's in the potty (hidden in outside shots)."""
    return T_HIDE <= t < T_OUT
def riding(t): return CUT_RIDE - FR <= t < CUT_RUN - FR
def at_shop(t): return t < CUT_RIDE - FR
def on_ride(t): return CUT_RIDE - FR <= t < CUT_FARM - FR
def ins_occ(t): return CUT_OCC - FR <= t < CUT_WAIT - FR
def ins_gauge(t): return CUT_GAUGE - FR <= t < CUT_FARMW - FR
def ins_vac(t): return CUT_VAC - FR <= t < CUT_VACB - FR

# ================================================================ things
BLUE = (0.33, 0.55, 0.82)
BLUE_D = (0.25, 0.43, 0.68)

def occupied(t):
    if t < T_FLUSH + 0.3: return True
    if t < T_SLAM: return False
    return t < T_VACANT

def potty_door(t):
    """0 closed .. 1 wide open."""
    if T_DOOR0 <= t < T_SLAM:
        if t < T_HIDE: return smooth(ramp(t, T_DOOR0, T_DOOR1))
        return 1 - ramp(t, T_HIDE, T_SLAM, "linear")
    if T_OUT - 0.08 <= t < T_PLAND:
        return smooth(ramp(t, T_OUT - 0.08, T_OUT + 0.1))
    if T_PLAND <= t < T_PLAND + 0.12:
        return 1 - ramp(t, T_PLAND, T_PLAND + 0.12, "linear")
    return 0.0

def potty(cr, x, yb, t, ang=0.0, door=0.0, occ=True, bulge=0.0, shake=0.0, sid=39000, sign=True):
    """the porta-potty, base centre (x, yb)."""
    jx = shake * 10 * math.sin(t * 61) ; jy = shake * 5 * math.sin(t * 47)
    cr.save(); cr.translate(x + jx, yb + jy); cr.rotate(ang)
    W, H = PW, PH
    # body (bulges outward when b > 0)
    pts = []
    for i in range(13):
        v = i / 12; y = -v * H
        pts.append((-W - bulge * 90 * math.sin(math.pi * v), y))
    for i in range(13):
        v = 1 - i / 12; y = -v * H
        pts.append((W + bulge * 90 * math.sin(math.pi * v), y))
    sk_poly(cr, pts, 7, sid=sid, fill=BLUE)
    # roof
    cr.save(); cr.translate(0, -H); cr.scale(W + 30, 110); cr.arc(0, 0, 1, math.pi, 2 * math.pi); cr.restore()
    cr.set_source_rgb(0.93, 0.94, 0.96); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(6); cr.stroke()
    sk_rect(cr, -W - 30, -H - 12, W + 30, -H + 20, 5, sid=sid + 1, fill=(0.93, 0.94, 0.96))
    # vent on the side
    for k in range(4):
        sketch_line(cr, [(-W + 30, -H + 70 + 22 * k), (-W + 110, -H + 70 + 22 * k)], 4, sid=sid + 2 + k, amp=0.1)
    # doorway / door
    dx0, dx1, dy0, dy1 = -W + 50, W - 50, -H + 120, -25
    if door > 0.02:
        cr.rectangle(dx0, dy0, dx1 - dx0, dy1 - dy0); cr.set_source_rgb(0.12, 0.12, 0.16); cr.fill()
        a = door * math.pi * 0.55
        w = dx1 - dx0
        xr = dx0 + w * math.cos(a)
        sk = 50 * math.sin(a)
        sk_poly(cr, [(dx0, dy0), (xr, dy0 - sk), (xr, dy1 + sk), (dx0, dy1)], 5, sid=sid + 8, fill=BLUE_D)
    else:
        sk_rect(cr, dx0, dy0, dx1, dy1, 5, sid=sid + 8, fill=(0.38, 0.60, 0.86))
        # the slider
        sk_rect(cr, W - 200, -770, W - 60, -700, 4, sid=sid + 9, fill=(0.95, 0.95, 0.95))
        if occ:
            cr.rectangle(W - 194, -764, 128, 58); cr.set_source_rgb(0.85, 0.15, 0.15); cr.fill()
            draw_text(cr, "OCCUPIED", W - 130, -735, 19, color=(255, 255, 255))
        else:
            cr.rectangle(W - 194, -764, 128, 58); cr.set_source_rgb(0.20, 0.65, 0.30); cr.fill()
            draw_text(cr, "VACANT", W - 130, -735, 22, color=(255, 255, 255))
        sk_rect(cr, W - 100, -660, W - 75, -540, 4, sid=sid + 10, fill=(0.75, 0.75, 0.78))       # handle
        # duct tape patch
        cr.save(); cr.translate(-W + 140, -260)
        for r_ in (0.6, -0.6):
            cr.save(); cr.rotate(r_); cr.rectangle(-75, -16, 150, 32); cr.set_source_rgb(0.72, 0.72, 0.74); cr.fill_preserve()
            cr.set_source_rgb(*INKC); cr.set_line_width(3); cr.stroke(); cr.restore()
        cr.restore()
        # a moon on the door
        cr.arc(0, -H + 260, 46, 0, 2 * math.pi); cr.set_source_rgb(0.98, 0.95, 0.70); cr.fill()
        cr.arc(20, -H + 248, 40, 0, 2 * math.pi); cr.set_source_rgb(0.38, 0.60, 0.86); cr.fill()
    # the sign on the roof
    if sign:
        for d in (-1, 1):
            sketch_line(cr, [(d * 200, -H - 100), (d * 200, -H - 150)], 8, sid=sid + 12 + (d > 0), amp=0.1, color=(0.5, 0.5, 0.55))
        sk_rect(cr, -440, -H - 420, 440, -H - 140, 6, sid=sid + 14, fill=(0.97, 0.96, 0.92))
        draw_text(cr, "LAST TOILET", 0, -H - 345, 70)
        draw_text(cr, "FOR 140,000,000 MILES", 0, -H - 225, 48, color=(200, 40, 40))
    cr.restore()

def tank(cr, x, t, needle=0.0, full=0.0, shake=0.0, sid=39100):
    jx = shake * 8 * math.sin(t * 57)
    x = x + jx
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 160, FLOOR_Y), (x + d * 180, FLOOR_Y - 200)], 10, sid=sid + (d > 0), amp=0.1, color=(0.45, 0.45, 0.5))
    sk_rect(cr, x - 250, FLOOR_Y - 900, x + 250, FLOOR_Y - 190, 7, sid=sid + 2, fill=(0.88, 0.88, 0.86))
    cr.save(); cr.translate(x, FLOOR_Y - 900); cr.scale(250, 60); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(0.92, 0.92, 0.90); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    sk_rect(cr, x - 210, FLOOR_Y - 820, x + 210, FLOOR_Y - 700, 4, sid=sid + 3, fill=(0.55, 0.40, 0.25))
    draw_text(cr, "FERTILIZER", x, FLOOR_Y - 760, 46, color=(250, 245, 230))
    gauge(cr, GAUGE[0] + jx, GAUGE[1], 120, needle, sid=sid + 10)

def gauge(cr, x, y, r, needle, sid=39150, crack=0.0):
    sk_circ(cr, x, y, r, max(4, r * 0.05), sid=sid, fill=(0.98, 0.98, 0.96))
    for i in range(7):
        a = math.pi * (1.15 + 0.7 * i / 6)
        sketch_line(cr, [(x + 0.72 * r * math.cos(a), y + 0.72 * r * math.sin(a)), (x + 0.88 * r * math.cos(a), y + 0.88 * r * math.sin(a))],
                    max(2, r * 0.03), sid=sid + 1 + i, amp=0.05)
    cr.save(); cr.arc(x, y, 0.84 * r, math.pi * 1.62, math.pi * 1.85); cr.set_source_rgba(0.85, 0.2, 0.2, 0.7); cr.set_line_width(r * 0.1); cr.stroke(); cr.restore()
    draw_text(cr, "EMPTY", x - 0.48 * r, y + 0.30 * r, int(r * 0.2))
    draw_text(cr, "FULL", x + 0.50 * r, y + 0.30 * r, int(r * 0.2), color=(200, 30, 30))
    a = math.pi * (1.15 + 0.7 * needle)
    cr.move_to(x, y); cr.line_to(x + 0.8 * r * math.cos(a), y + 0.8 * r * math.sin(a))
    cr.set_source_rgb(0.85, 0.15, 0.15); cr.set_line_width(max(3, r * 0.05)); cr.set_line_cap(1); cr.stroke()
    cr.arc(x, y, r * 0.08, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    if crack > 0.01:
        sketch_line(cr, [(x + 0.2 * r, y - 0.7 * r), (x + 0.05 * r, y - 0.3 * r), (x + 0.3 * r, y - 0.1 * r), (x + 0.1 * r, y + 0.3 * r)],
                    max(2, r * 0.025), sid=sid + 20, amp=0.1)

def needle_v(t):
    if t < T_NEEDLE0:
        if CUT_SHAKE <= t < CUT_CLOSE: return 0.02 * math.sin(t * 40)
        return 0.0
    if t < T_NEEDLE1: return 1.05 * smooth(ramp(t, T_NEEDLE0, T_NEEDLE1))
    return 1.05 + 0.08 * math.sin((t - T_NEEDLE1) * 30) * math.exp(-(t - T_NEEDLE1) * 3)

def pipe(cr, t):
    x0, x1 = POT_X + PW - 20, TANK_X - 250
    y = FLOOR_Y - 60
    sk_rect(cr, x0, y - 26, x1, y + 26, 5, sid=39200, fill=(0.62, 0.62, 0.66))
    if T_BULGE0 <= t < T_BULGE1:
        u = smooth(ramp(t, T_BULGE0, T_BULGE1))
        bx = lerp(x0 + 30, x1 - 30, u)
        sk_ell(cr, bx, y, 70, 52, 5, sid=39201, fill=(0.62, 0.62, 0.66))

def tp_roll(cr, x, y, r=110, w=170, ang=0.0, sid=39300, tube=False, spin=0.0):
    """a toilet roll seen from the side, centre (x, y)."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    if tube:
        sk_rect(cr, -w / 2, -r * 0.35, w / 2, r * 0.35, 3, sid=sid, fill=(0.72, 0.55, 0.36))
        cr.save(); cr.translate(w / 2, 0); cr.scale(r * 0.14, r * 0.35); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.45, 0.32, 0.18); cr.fill()
        for k in range(2):
            xx = -w / 2 + ((spin * 90 + k * w / 2) % w)
            sketch_line(cr, [(xx, -r * 0.33), (xx + 12, r * 0.33)], 3, sid=sid + 3 + k, amp=0.05, alpha=0.6)
        cr.restore(); return
    sk_rect(cr, -w / 2, -r, w / 2, r, 5, sid=sid, fill=(0.98, 0.98, 0.97))
    cr.save(); cr.translate(w / 2, 0); cr.scale(r * 0.3, r); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(0.99, 0.99, 0.99); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    cr.save(); cr.translate(w / 2, 0); cr.scale(r * 0.1, r * 0.33); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(0.72, 0.55, 0.36); cr.fill()
    for k in range(3):
        sketch_line(cr, [(-w / 2 + 20 + k * 50, -r + 10), (-w / 2 + 20 + k * 50, r - 10)], 2, sid=sid + 5 + k, amp=0.05, alpha=0.35)
    cr.restore()

def newspaper(cr, x, y, s=1.0, ang=0.0, sid=39350):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -110, -80, 110, 80, 4, sid=sid, fill=(0.95, 0.94, 0.90))
    draw_text(cr, "MARS DAILY", 0, -50, 26)
    for k in range(4):
        sketch_line(cr, [(-95, -15 + 20 * k), (95, -15 + 20 * k)], 3, sid=sid + 1 + k, amp=0.2, alpha=0.6)
    cr.restore()

def stink(cr, x, y, t, a=1.0, w=1.0, sid=39400):
    """wavy green stink lines rising."""
    if a < 0.02: return
    for k in range(3):
        q = ((t * 0.9 + k / 3) % 1.0)
        xx = x + (k - 1) * 70 * w
        pts = [(xx + 30 * math.sin(j * 1.3 + t * 6 + k), y - 320 * q - 30 * j) for j in range(9)]
        sketch_line(cr, pts, 13, sid=sid + k, amp=0.2, color=(0.40, 0.62, 0.18), alpha=a * (1 - q))

# ================================================================ the farm
def row_xs():
    return [FARM + k * 250 for k in range(-26, 30)]
RXS = row_xs()
def wave_t(x): return T_GROW0 + abs(x - TANK_X) / 4200.0
def pop_t(x):
    rr = random.Random(int(x) % 9973)
    return T_POP0 + abs(x - TANK_X) / 3000.0 + rr.uniform(0, 0.35)

def plant(cr, x, y, h, sid):
    if h < 5: return
    sketch_line(cr, [(x, y), (x + 6, y - h * 0.5), (x - 4, y - h)], 6, sid=sid, amp=0.1, color=(0.25, 0.55, 0.22))
    for k, (dx, hy, s_) in enumerate(((-1, 0.45, 1.0), (1, 0.65, 1.0), (-1, 0.9, 0.8), (1, 1.0, 0.7))):
        lx, ly = x + dx * 42 * h / 200, y - hy * h
        sk_ell(cr, lx, ly, 40 * s_ * h / 200, 20 * s_ * h / 200, 3, sid=sid + 1 + k, fill=(0.45, 0.75, 0.35))

def farm_field(cr, t, a, b):
    """the rows: dirt humps, dead twigs -> green plants -> potatoes."""
    rr = random.Random(381)
    for i, x in enumerate(RXS):
        if not (a - 300 < x < b + 300): continue
        if abs(x - POT_X) < 380 or abs(x - TANK_X) < 320: continue
        sk_ell(cr, x, FLOOR_Y + 8, 105, 34, 4, sid=39500 + i % 9, fill=(0.58, 0.32, 0.20))
        tw = wave_t(x)
        if t < tw:
            sketch_line(cr, [(x, FLOOR_Y - 20), (x + 10, FLOOR_Y - 90), (x + 30, FLOOR_Y - 110)], 4, sid=39520 + i % 7, amp=0.2, color=(0.42, 0.30, 0.20))
        else:
            u = ramp(t, tw, tw + 0.35)
            h = 230 * (1 - (1 - u) ** 3) + 40 * math.sin(math.pi * u)
            plant(cr, x, FLOOR_Y - 20, h, 39540 + (i % 6) * 6)

def farm_potatoes(cr, t, a, b):
    """potatoes popped out of every row: hop up, land next to the row."""
    for i, x in enumerate(RXS):
        if not (a - 600 < x < b + 600): continue
        if abs(x - POT_X) < 380 or abs(x - TANK_X) < 320: continue
        tp = pop_t(x)
        if t < tp: continue
        rr = random.Random(i * 7 + 3)
        for j in range(3):
            t0 = tp + 0.12 * j
            if t < t0: continue
            d = min(1.0, (t - t0) / 0.75)
            vx = rr.uniform(-220, 300)
            hgt = rr.uniform(700, 1500)
            px = x + vx * d
            py = FLOOR_Y - 30 - hgt * 4 * d * (1 - d) + 40 * j + rr.uniform(0, 60) * d
            potato(cr, px, py, rr.uniform(70, 100), ang=rr.uniform(-0.5, 0.5) + 6 * d * (1 - d), sid=39600 + (i + j) % 9)

def pile(cr, t, front=False):
    """the potato pile he lands on."""
    if t < T_POP0 + 0.6: return
    k = smooth(ramp(t, T_POP0 + 0.6, T_POP0 + 1.4))
    rr = random.Random(3838)
    n = 16
    for j in range(n):
        x = HX_L - 420 + 840 * j / (n - 1) + rr.uniform(-30, 30)
        y = FLOOR_Y + (10 if front else -40) - rr.uniform(0, 120) * (1 - abs(j / (n - 1) - 0.5) * 1.6) * k
        if front and j % 3 != 0: continue
        potato(cr, x, y + (1 - k) * 200, rr.uniform(55, 75), ang=rr.uniform(-0.6, 0.6), sid=39650 + j % 9)

def giant_r(t):
    """giant potato radius (0 before it exists)."""
    if t < T_RISE0: return 0.0
    if t < T_CH[0]: return GP_R
    r = GP_R
    for k, tc in enumerate(T_CH):
        if t >= tc: r -= GP_R / 3 * smooth(ramp(t, tc, tc + 0.15))
    return max(0.0, r)

def giant_y(t):
    """giant potato centre y."""
    if t < T_RISE0: return FLOOR_Y + GP_R
    u = smooth(ramp(t, T_RISE0, T_RISE1))
    return lerp(FLOOR_Y + 0.9 * GP_R, FLOOR_Y - 0.9 * GP_R + 10, u)

def giant(cr, t):
    r = giant_r(t)
    if r < 5: return
    if t < T_CH[0]:
        y = giant_y(t)
        cr.save(); cr.rectangle(POT_X - 3000, y - 3000, 6000, FLOOR_Y + 5 - (y - 3000)); cr.clip()
        potato(cr, POT_X, y, GP_R, ang=0.0, sid=39700)
        cr.restore()
        if T_RISE0 <= t < T_RISE1 + 0.3:
            k = 1 - ramp(t, T_RISE1, T_RISE1 + 0.3)
            for j in range(7):
                O.draw_smoke_puff(cr, POT_X - 1100 + 370 * j, FLOOR_Y - 60 - 40 * math.sin(j + t * 5), 180, alpha=0.85 * k, dark=0.25)
    else:
        potato(cr, POT_X, FLOOR_Y - 0.9 * r + 10, r, ang=0.0, sid=39700)

def potty_pose(t):
    """(x, yb, ang, door, shake, bulge) of the potty."""
    door = potty_door(t)
    shake, bulge = 0.0, 0.0
    if CUT_SHAKE - FR <= t < CUT_CLOSE:
        u = ramp(t, CUT_SHAKE, CUT_CLOSE)
        shake = 0.4 + 0.9 * u; bulge = 0.25 + 0.6 * u
    if T_RISE0 <= t < T_TIP0:
        yb = giant_y(t) - 0.9 * GP_R + 10
        if t < T_RISE1 + 0.1:
            return POT_X, yb, 0.0, door, 0.5, 0.0
        sw = 0.08 * math.sin((t - T_RISE1) * 7) * ramp(t, T_RISE1, T_RISE1 + 0.4)
        return POT_X, yb, sw, door, 0.0, 0.0
    if T_TIP0 <= t < T_PLAND:
        top = FLOOR_Y - 1.8 * GP_R + 20
        if t < T_TIP1:
            u = ramp(t, T_TIP0, T_TIP1)
            ang = 0.6 * u * u
            # rotate about the right base corner
            cx, cy = POT_X + PW, top
            bx = cx + (-PW) * math.cos(ang); by = cy + (-PW) * math.sin(ang)
            return bx, by, ang, door, 0.0, 0.0
        u = ramp(t, T_TIP1, T_PLAND, "linear")
        cx0 = POT_X + PW - PW * math.cos(0.6); cy0 = top - PW * math.sin(0.6)
        x = lerp(cx0, POT_LAND, u)
        y = lerp(cy0, FLOOR_Y, u * u) - 500 * math.sin(math.pi * u) * (1 - u)
        ang = lerp(0.6, 2 * math.pi, u)
        return x, y, ang, door, 0.0, 0.0
    if t >= T_PLAND:
        sq = 0.0
        return POT_LAND, FLOOR_Y, 0.0, door, 0.6 * max(0.0, 1 - (t - T_PLAND) / 0.4) if t < T_PLAND + 0.4 else 0.0, 0.0
    return POT_X, FLOOR_Y, 0.0, door, shake, bulge

def draw_farm(cr, t):
    a, b = E34.mars_sky_ground(cr, FARM, seed=38)
    HOR = E34.HOR
    sk_poly(cr, [(FARM - 9000, HOR), (FARM - 6000, HOR - 220), (FARM - 3000, HOR - 120), (FARM + 500, HOR - 320), (FARM + 4000, HOR - 150),
                 (FARM + 9000, HOR)], 5, sid=38010, fill=(0.80, 0.52, 0.38))
    cr.rectangle(a, HOR, b - a, FLOOR_Y - HOR + 1); cr.set_source_rgb(0.80, 0.46, 0.30); cr.fill()
    cr.rectangle(a, FLOOR_Y, b - a, 2600); cr.set_source_rgb(0.72, 0.38, 0.24); cr.fill()
    # far rows (stripes on the ground)
    for k in range(4):
        y = FLOOR_Y + 120 + 150 * k
        sketch_line(cr, [(a, y), (b, y)], 5, sid=38020 + k, amp=0.3, color=(0.55, 0.28, 0.17), alpha=0.7)
        if t >= T_GROW0:
            rr = random.Random(380 + k)
            x0 = a - (a - FARM) % 330 + k * 60
            x = x0
            while x < b:
                tw = wave_t(x) + 0.1 * k
                if t >= tw:
                    u = ramp(t, tw, tw + 0.3)
                    plant(cr, x, y, (110 + 40 * k) * (1 - (1 - u) ** 3), 39560 + (int(x / 330) % 6) * 6)
                x += 330
    sketch_line(cr, [(a, FLOOR_Y), (b, FLOOR_Y)], 6, sid=38030, amp=0.3)
    # the SOL 1 sign
    x = SIGNF_X
    sketch_line(cr, [(x, FLOOR_Y), (x, FLOOR_Y - 700)], 12, sid=38031, amp=0.1, color=(0.55, 0.40, 0.25))
    sk_rect(cr, x - 420, FLOOR_Y - 1150, x + 420, FLOOR_Y - 650, 6, sid=38032, fill=(0.95, 0.93, 0.86))
    draw_text(cr, "MARS POTATO FARM", x, FLOOR_Y - 1070, 58)
    draw_text(cr, "SOL 1:", x - 220, FLOOR_Y - 940, 50, color=(40, 40, 120))
    draw_text(cr, "NEED", x + 110, FLOOR_Y - 940, 50, color=(40, 40, 120))
    draw_text(cr, "FERTILIZER", x, FLOOR_Y - 840, 66, color=(40, 40, 120))
    sketch_line(cr, [(x - 260, FLOOR_Y - 790), (x + 260, FLOOR_Y - 790)], 5, sid=38033, amp=0.2, color=(0.16, 0.16, 0.47))
    farm_field(cr, t, a, b)
    pile(cr, t)
    pipe(cr, t)
    tank(cr, TANK_X, t, needle=needle_v(t), shake=ramp(t, T_NEEDLE1, T_NEEDLE1 + 0.3) * (1 - ramp(t, T_POP0, T_POP0 + 0.5)))
    if not (T_TIP0 <= t < T_PLAND):
        pass
    giant(cr, t)
    farm_potatoes(cr, t, a, b)
    # TP trail on the ground after the landing
    if t >= T_LAND:
        rx = roll_x(t)
        sk_rect(cr, HX_L + 60, FLOOR_Y + 20, max(HX_L + 61, rx), FLOOR_Y + 50, 3, sid=39310, fill=(0.98, 0.98, 0.97))

# ================================================================ Jerry
def rex(t):
    st = dict(O.DINO); st.update(s=RS, look=(0.8, 0.5), smile=0.5, lid=0.0, mouth=0.0, arms=0.0, walk=0.0)
    X, lift, pitch, face = REX_S, 0.0, 0.0, 1
    if at_shop(t):
        return X, lift, pitch, face, st
    if on_ride(t):
        st["look"] = (1.0, 0.0)
        u = max(0.0, t - T_BOLT)
        X = REX_S - 200 + 700 * u + 900 * u * u
        if t >= T_BOLT:
            st["walk"] = u * 16.0; pitch = 0.10 + 0.05 * math.sin(u * 16); lift = 40 * abs(math.sin(u * 8)); st["mouth"] = 0.2
        return X, lift, pitch, face, st
    if t < CUT_RUN - FR:
        u = ramp(t, CUT_FARM, T_STOPF)
        X = lerp(REX_F - 1600, REX_F, 1 - (1 - u) ** 2)
        st["walk"] = 0.0 if u > 0.55 else (t - CUT_FARM) * 16
        pitch = 0.22 * math.sin(math.pi * u); st["look"] = (1.0, -0.2)
        return X, lift, pitch, face, st
    X = REX_F
    st.update(look=(1.0, 0.4), smile=0.3)
    if T_SNIFF0 <= t < T_RECOIL:
        k = smooth(ramp(t, T_SNIFF0, T_SNIFF0 + 0.4)); pitch = 0.18 * k; X = REX_F + 200 * k
        st.update(look=(1.0, 0.0), smile=0.2, lid=0.3 * k)
    if T_RECOIL <= t < T_FLUSH:
        k = 1 - smooth(ramp(t, T_RECOIL, T_RECOIL + 0.25))
        X = REX_F + 200 * k - 120 * (1 - k); pitch = -0.12 * (1 - k) + 0.18 * k
        st.update(look=(1.0, 0.0), smile=0.0, worry=0.8, lid=0.35, mouth=0.3)
        st["sweat"] = 1.0
    if T_FLUSH <= t < CUT_STALL:
        X = REX_F - 120
        st.update(look=(1.0, -0.1), smile=0.0, worry=0.5, lid=0.2)
    if CUT_STALL <= t < T_GROW0:
        X = REX_F - 120
        st.update(look=(1.0, -0.3), pupil=0.6, worry=0.6, smile=0.0)
        if CUT_SHAKE <= t < CUT_CLOSE:
            k = smooth(ramp(t, CUT_SHAKE + 0.3, CUT_SHAKE + 0.8)); X = REX_F - 120 - 250 * k
            st["sweat"] = 1.0
        if t >= CUT_CLOSE: X = REX_F - 370
    if t >= T_GROW0:
        X = REX_F - 370
        st.update(look=(0.4, 0.6), pupil=1.0, smile=0.9, mouth=0.4, worry=0.0, lid=0.0)
        if t >= T_BULGEG:
            k = smooth(ramp(t, T_BULGEG, T_RISE0 + 0.4))
            X = REX_F - 370 - 300 * k
            st.update(look=(1.0, -0.8), mouth=0.6, smile=0.6)
        if t >= CUT_FALL:
            X = REX_F - 670; st.update(look=(1.0, -0.6), mouth=0.3, smile=0.3)
    if t >= CUT_EAT - FR:
        # stomps to the giant potato and eats it
        Xe = POT_X - GP_R * 1.25 - 330
        k = smooth(ramp(t, CUT_EAT, T_CH[0] - 0.1))
        X = lerp(REX_F - 670, Xe, k)
        st["walk"] = (t - CUT_EAT) * 12 if k < 0.98 else 0.0
        st.update(look=(1.0, 0.5), smile=0.8, mouth=0.0, lid=0.0)
        for tc in T_CH:
            if tc - 0.2 <= t < tc + 0.3:
                q = ramp(t, tc - 0.2, tc + 0.3)
                pitch = 0.22 * math.sin(math.pi * q); st["mouth"] = 0.9 if q < 0.45 else 0.0
                X += 120 * math.sin(math.pi * q)
        # steps in as it shrinks
        X += (GP_R - giant_r(t)) * 1.25 * 0.85 if t >= T_CH[0] else 0.0
        if t >= T_CH[2] + 0.35:
            st.update(smile=0.9, lid=0.3, mouth=0.0)
    if t >= T_JGURGLE:
        Xg = POT_X - 330 - 100
        X = Xg
        st.update(look=(1.0, 0.3), smile=0.0, lid=0.0, mouth=0.0)
        if t >= T_JGURGLE + 0.1:
            k = ramp(t, T_JGURGLE + 0.1, T_JGURGLE + 0.3)
            st.update(pupil=0.55, worry=0.8 * k, look=(0.0, 0.9))
            st["sweat"] = 1.0
        if t >= T_JLOOK:
            st.update(look=(1.0, 0.2), pupil=0.55, worry=0.9)
        if t >= T_JLOOKHIM:
            st.update(look=(1.0, 0.6), pupil=0.6, worry=0.9)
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
    return not in_stall(t) and not ins_occ(t) and not ins_gauge(t) and not ins_vac(t)

def draw_rex(cr, t):
    if not outside(t): return
    X, lift, pitch, face, st = rex(t)
    blink = 0.0
    for b in (1.0, 6.9, 9.2, 21.0, 34.5, 44.6, 47.0, 52.0, 57.0):
        if b <= t < b + 0.16: blink = math.sin(math.pi * (t - b) / 0.16)
    sw = st.pop("sweat", 0.0)
    cr.save(); cr.translate(0, -lift)
    O.draw_trex(cr, X, st, t, face=face, pitch=pitch, blink=blink)
    cr.restore()
    x, y = rex_world(X, lift, pitch, face, 215, 600)
    E32.draw_saddle(cr, x, y + 10 - O._walkbob(st), pitch * face + 0.08 * face, 1.0, sid=33510, stirrups=False)
    tx, ty = rex_world(X, lift, pitch, face, *E34.TAG_LH)
    E34.name_tag(cr, tx, ty - O._walkbob(st), 1.1, ang=(-0.12 + pitch * face) * (1 if face == -1 else -1), sid=36010)
    hx, hy = rex_head_c(t)
    helmet(cr, hx, hy, 300, sid=33020)
    if sw > 0.5:
        for k in range(2):
            q = ((t * 1.6 + k * 0.5) % 1.0)
            cr.save(); cr.translate(hx - 120 + 240 * k, hy - 120 + 120 * q); cr.scale(14, 22)
            cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(0.55, 0.8, 1.0, 1 - q); cr.fill()
    # belly gurgle squiggles
    if T_JGURGLE <= t < T_JGURGLE + 0.9:
        bx, by = rex_world(X, lift, pitch, face, 60, 560)
        q = ramp(t, T_JGURGLE, T_JGURGLE + 0.9)
        for k in range(3):
            pts = [(bx - 140 + 90 * k + 18 * math.sin(j + t * 20), by - 40 * j) for j in range(5)]
            sketch_line(cr, pts, 6, sid=39800 + k, amp=0.2, alpha=1 - q)

# ================================================================ the alien
def alien_state(t):
    """(x, look, newspaper_up) or None."""
    if not outside(t): return None
    if t < T_DOOR0 + 0.05 or t >= T_AWALK1: return None
    if t < T_AOUT1:
        u = smooth(ramp(t, T_DOOR0 + 0.05, T_AOUT1))
        return POT_X + 10 - 40 * u, (0.0, 0.0), True, 0.0
    if t < T_AWALK0:
        return POT_X - 30, (-1.0, 0.0) if t > T_AOUT1 + 0.25 else (0.0, 0.0), True, 0.0
    u = ramp(t, T_AWALK0, T_AWALK1, "linear")
    return POT_X - 30 - 1900 * u, (-1.0, 0.1), False, (t - T_AWALK0) * 14

def draw_alien(cr, t):
    s_ = alien_state(t)
    if s_ is None: return
    x, look, up, ph = s_
    bob = 14 * abs(math.sin(ph)) if ph else 0.0
    if up:
        k = smooth(ramp(t, T_AOUT1, T_AOUT1 + 0.25))
        ry = lerp(FLOOR_Y - 330 * 1.25, FLOOR_Y - 150 * 1.25, k)
        E36.alien(cr, x, FLOOR_Y, 1.25, look=look, reach=(x + 60, ry), sid=39850, bob=bob)
        newspaper(cr, x + 40, ry - 30, lerp(1.1, 0.8, k), ang=-0.05)
    else:
        E36.alien(cr, x, FLOOR_Y, 1.25, look=look, sid=39850, bob=bob)
        newspaper(cr, x - 90, FLOOR_Y - 150 * 1.25 - bob, 0.6, ang=1.4)

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("hold", lknee=(528, 1300), lfoot=(522, 1478), rknee=(552, 1300), rfoot=(560, 1478), lelb=(470, 980), lhand=(520, 1050),
   relb=(610, 980), rhand=(560, 1050), lfoot_dir=-0.3, rfoot_dir=0.3)
P_("hold_x", lknee=(560, 1300), lfoot=(570, 1478), rknee=(520, 1300), rfoot=(510, 1478), lelb=(470, 980), lhand=(520, 1050),
   relb=(610, 980), rhand=(560, 1050), lfoot_dir=-0.3, rfoot_dir=0.3)
P_("knock", relb=(680, 860), rhand=(760, 760), rhand_t="fist", lelb=(470, 980), lhand=(520, 1050))
P_("knock_in", relb=(700, 870), rhand=(800, 775), rhand_t="fist", lelb=(470, 980), lhand=(520, 1050))
P_("handle", relb=(690, 900), rhand=(790, 860), rhand_t="grip", lelb=(470, 980), lhand=(500, 1080))
P_("seat", lelb=(470, 990), lhand=(500, 1110), relb=(610, 990), rhand=(580, 1110), nowalk=1.0, feet_lag=0.6)
P_("seat_flick", lelb=(420, 980), lhand=(330, 1010), lhand_t="point", relb=(610, 990), rhand=(580, 1110), nowalk=1.0, feet_lag=0.6)
P_("seat_roll", lelb=(450, 990), lhand=(500, 1080), relb=(630, 990), rhand=(590, 1080), lhand_t="grip", rhand_t="grip", nowalk=1.0, feet_lag=0.6)
P_("seat_strain", lelb=(440, 980), lhand=(495, 1075), relb=(640, 980), rhand=(595, 1075), lhand_t="fist", rhand_t="fist", nowalk=1.0, feet_lag=0.6)

# ================================================================ scene (him)
deadpan_pull = E35.deadpan_pull

S = M.Scene(start_body="stand", start_face="deadpan", x0=HX_E - 540)
S.auto_blinks = True
S.floor = False
S.card("gage_monster", "Make a poop", "1", t0=0.3)
CAM_A = cam(HX_E + 150, 0.50, fs=1660)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A

# ---------------------------------------------------------------- A: the barbershop
S.read_card(T_READ, react="deadpan", lines=1)
for k in range(3): S.sfx(T_GURGLE + 0.13 * k, "blub", 0.05 - 0.01 * k)
S.set(T_GURGLE + 0.25, "stand", "dead_stare", dur=0.3, look=(0.0, 1.0), lid=0.35)
S.sfx(T_SIGN, "flip", 0.06); S.sfx(T_SIGN + 0.3, "tap", 0.04)
S.set(T_SIGN - 0.1, "stand", "dead_stare", dur=0.3, turn=0.4, look=(1.0, 0.1), lid=0.35)
S.set(T_SLIDER + 0.1, "stand", "dead_stare", dur=0.25, turn=0.6, look=(1.0, -0.1), lid=0.15)
S.camera(T_READ, *cam(HX_E + 250, 0.52, fs=1655), 2.6)

# the ride
S.cut(CUT_RIDE - FR, cam=cam(REX_S, 0.42, fs=1680), x=HX_E - 540)
S.set(CUT_RIDE - FR, "ride", "deadpan", dur=0.0, turn=0.9, look=(1.0, 0.0))
S.sfx(T_BOLT, E32.ROAR_WAV, 0.07); S.sfx(T_BOLT + 0.1, "whoosh", 0.08)
S.set(T_BOLT + 0.05, "ride", "deadpan", dur=0.12, ease="snap", turn=0.9, look=(1.0, 0.0), lean=-0.2, curl_up=1.0)
S.set(T_BOLT + 0.5, "ride", "holding_it", dur=0.3, turn=0.9, look=(1.0, 0.0), lean=-0.05)
for k in range(5): S.sfx(T_BOLT + 0.2 + 0.3 * k, "thud", 0.07)
S.sfx(CUT_FARM - 0.7, "wind", 0.08, dur=1.2)

# ---------------------------------------------------------------- B: the farm
CAM_F = cam(FARM - 1250, 0.30, fs=1730)
S.cut(CUT_FARM - FR, cam=CAM_F, x=HX_E - 540)
S.set(CUT_FARM - FR, "ride", "holding_it", dur=0.0, turn=0.9, look=(1.0, 0.0), lean=-0.05)
S.sfx(CUT_FARM + 0.1, "skid", 0.12, dur=0.7)
S.set(CUT_FARM + 0.4, "ride", "holding_it", dur=0.15, turn=0.9, look=(1.0, 0.0), lean=0.25)
S.set(T_STOPF, "ride", "dead_stare", dur=0.3, turn=0.8, look=(1.0, -0.6), lid=0.2)
S.camera(T_STOPF - 0.3, *cam(FARM - 1150, 0.29, fs=1735), 1.0)

# run to the door
CAM_W = cam(FARM - 520, 0.48, fs=1665)
S.cut(CUT_RUN - FR, cam=CAM_W, x=FARM - 1100 - 540)
S.set(CUT_RUN - FR, "stand", "holding_it", dur=0.0, turn=0.6, look=(1.0, 0.0))
S.run_to(CUT_RUN, HX_W - 540, dur=T_RUN1 - CUT_RUN)
S.set(T_RUN1, "handle", "holding_it", dur=0.12, turn=0.6, look=(1.0, -0.2))
S.sfx(T_RATTLE, "clack", 0.05); S.sfx(T_RATTLE + 0.15, "clack", 0.05); S.sfx(T_RATTLE + 0.3, "clack", 0.04)
S.set(T_RATTLE + 0.45, "handle", "dead_stare", dur=0.12, ease="snap", turn=0.6, look=(1.0, -0.3), lid=0.1, eyescale=1.05)

# insert: OCCUPIED
S.cut(CUT_OCC - FR, cam=(POT_X + PW - 130, FLOOR_Y - 735, 2.4))
S.sfx(CUT_OCC + 0.15, "thud", 0.06); S.sfx(CUT_OCC + 0.27, "thud", 0.04)

# waiting
CAM_Q = cam(FARM - 650, 0.44, fs=1675)
S.cut(CUT_WAIT - FR, cam=CAM_Q, x=HX_W - 540)
S.set(CUT_WAIT - FR, "hold", "holding_it", dur=0.0, turn=0.3, look=(0.0, 0.0), lid=0.25)
hb = CUT_WAIT + 0.2; gap = 0.75
while hb < T_FLUSH - 0.15:
    S.sfx(hb, "thud", 0.055); S.sfx(hb + 0.13, "thud", 0.035); hb += gap; gap = max(0.32, gap * 0.93)
S.set(T_KNOCK - 0.2, "knock", "holding_it", dur=0.15, turn=0.6, look=(1.0, -0.2))
for k in range(2):
    S.set(T_KNOCK + 0.2 * k, "knock_in", "holding_it", dur=0.06, ease="snap", turn=0.6, look=(1.0, -0.2))
    S.set(T_KNOCK + 0.2 * k + 0.08, "knock", "holding_it", dur=0.08, turn=0.6, look=(1.0, -0.2))
    S.sfx(T_KNOCK + 0.2 * k, "tok", 0.08)
for k in range(2): S.sfx(T_KNOCKBACK + 0.2 * k, "tok", 0.06)
S.set(T_KNOCKBACK + 0.05, "knock", "dead_stare", dur=0.1, ease="snap", turn=0.6, look=(1.0, -0.3), lid=0.05, eyescale=1.06)
S.set(T_SWEAT, "hold_x", "holding_it", dur=0.35, turn=0.2, look=(0.0, 0.0), lid=0.25, sweat=0.7, quiver=1.0)
S.sfx(T_SNIFF0 + 0.3, "slurp", 0.03)
S.sfx(T_RECOIL, "boing", 0.03)
S.set(T_DANCE0, "hold", "holding_it", dur=0.15, turn=0.0, look=(0.0, 0.0), lid=0.2, sweat=1.0, quiver=1.2, twitch=0.6)
S.set(T_STAREUS, "hold_x", "dead_stare", dur=0.2, look=(0.0, 0.0), lid=0.35, sweat=1.0, quiver=1.0)
S.camera(CUT_WAIT, *cam(FARM - 560, 0.52, fs=1660), T_FLUSH - CUT_WAIT, "linear")
# the flush + the alien
S.sfx(T_FLUSH, "sploosh", 0.10); S.sfx(T_FLUSH + 0.1, "whoosh", 0.06, dur=0.6)
S.set(T_FLUSH + 0.1, "hold", "dead_stare", dur=0.12, ease="snap", turn=0.6, look=(1.0, -0.4), lid=0.0, eyescale=1.06, sweat=0.6)
S.sfx(T_DOOR0, "squeak", 0.05)
S.set(T_AOUT1 + 0.1, "hold", "dead_stare", dur=0.3, turn=0.5, look=(1.0, 0.4), lid=0.35, sweat=0.4)
S.set(T_AWALK0 + 0.2, "hold", "dead_stare", dur=0.3, turn=-0.2, look=(-1.0, 0.4), lid=0.4, sweat=0.3)
S.walk_to(T_IN0, POT_X - 540, dur=T_IN1 - T_IN0)
S.sfx(T_SLAM, "clack", 0.08); S.sfx(T_SLAM, "thud", 0.08); S.shake(T_SLAM, 0.25, 6)
S.camera(T_FLUSH, *cam(FARM - 520, 0.43, fs=1670), 0.6)

# outside: quiet
S.cut(CUT_OUTQ - FR, cam=cam(FARM - 650, 0.29, fs=1720))
S.sfx(CUT_OUTQ + 0.1, "wind", 0.04, dur=0.9)

# ---------------------------------------------------------------- C: the stall
CAM_S = cam(STALL, 0.74, fs=1620)
S.cut(CUT_STALL - FR, cam=CAM_S, x=STALL - 540)
S.set(CUT_STALL - FR, "seat", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.set(T_TPLOOK, "seat", "dead_stare", dur=0.3, turn=-0.4, look=(-1.0, 0.2), lid=0.3)
S.set(T_FLICK - 0.2, "seat_flick", "dead_stare", dur=0.2, turn=-0.4, look=(-1.0, 0.2), lid=0.3)
S.sfx(T_FLICK, "tap", 0.04); S.sfx(T_FLICK + 0.05, "squeak", 0.03)
S.set(T_FLICK + 0.25, "seat", "dead_stare", dur=0.3, turn=-0.4, look=(-1.0, 0.2), lid=0.35)
S.set(T_STAREUS2, "seat", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.x = STALL - 540
deadpan_pull(S, T_PULL, "roll", lambda cr, x, y, s, t, p: roll_drawer(cr, t, p), (0, 0), held=True)
S.set(POP_TP + 0.25, "seat_roll", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.4)
# the strain
S.set(T_STRAIN0, "seat_strain", "holding_it", dur=0.4, look=(0.0, 0.0), lid=0.3, quiver=0.5)
S.set(T_STRAIN0 + 0.45, "seat_strain", "holding_it", dur=CUT_SHAKE - T_STRAIN0 - 0.45, ease="linear", look=(0.0, 0.0), lid=0.45,
      quiver=1.2, heat_fill=0.55, sweat=0.6, twitch=0.3, breath_rate=1.6)
S.camera(T_STRAIN0, *cam(STALL, 0.84, fs=1560), CUT_SHAKE - T_STRAIN0, "linear")
hb = T_STRAIN0 + 0.3; gap = 0.6
while hb < T_SILENT - 0.1:
    S.sfx(hb, "thud", 0.06); S.sfx(hb + 0.12, "thud", 0.04); hb += gap; gap = max(0.24, gap * 0.92)
S.sfx(T_STRAIN0 + 0.6, "whine", 0.015, dur=T_SILENT - T_STRAIN0 - 0.6)
# outside: shaking
S.cut(CUT_SHAKE - FR, cam=cam(FARM - 450, 0.36, fs=1710))
S.sfx(CUT_SHAKE + 0.05, "kaboom", 0.06, dur=1.4)
S.set(CUT_SHAKE, "seat_strain", "holding_it", dur=0.3, look=(0.0, 0.0), lid=0.5, quiver=1.4, heat_fill=0.75, sweat=0.9, twitch=0.6, breath_rate=1.8)
# inside: close
S.cut(CUT_CLOSE - FR, cam=cam(STALL, 0.95, fs=1460))
S.set(CUT_CLOSE - FR, "seat_strain", "holding_it", dur=0.0, look=(0.0, 0.0), lid=0.5, quiver=1.4, heat_fill=0.75, sweat=0.9, twitch=0.6,
      breath_rate=1.8)
S.set(CUT_CLOSE + 0.1, "seat_strain", "holding_it", dur=T_SILENT - CUT_CLOSE - 0.1, ease="linear", look=(0.0, 0.0), lid=0.62,
      quiver=1.7, heat_fill=1.0, sweat=1.0, twitch=1.0, eyescale=0.95, breath_rate=2.0)
S.shake(CUT_CLOSE, T_SILENT - CUT_CLOSE, 4)
S.set(T_SILENT, "seat_roll", "dead_stare", dur=0.15, ease="snap", look=(0.0, 0.0), lid=0.1, eyescale=1.06, heat_fill=1.0, sweat=0.8,
      quiver=0.0, twitch=0.0)
S.sfx(T_PLOP, "drip", 0.07); S.sfx(T_PLOP + 0.02, "blub", 0.03)
S.set(T_RELIEF0, "seat_roll", "deadpan", dur=T_RELIEF1 - T_RELIEF0, look=(0.0, 0.0), lid=0.55, smile=0.42, brow=0.25, heat_fill=0.0,
      sweat=0.0, breath_rate=0.7)
S.camera(T_SILENT, *cam(STALL, 1.0, fs=1440), 1.6, "linear")

# ---------------------------------------------------------------- D: the farm erupts
S.cut(CUT_PIPE - FR, cam=cam(FARM + 450, 0.40, fs=1700))
for k in range(4): S.sfx(T_BULGE0 + 0.12 * k, "blub", 0.05)
S.cut(CUT_GAUGE - FR, cam=(GAUGE[0], GAUGE[1] + 10, 2.4))
for k in range(5): S.sfx(T_NEEDLE0 + 0.1 * k, "tick", 0.04)
S.sfx(T_NEEDLE1, "ding", 0.07)
S.cut(CUT_FARMW - FR, cam=cam(FARM - 450, 0.29, fs=1740))
S.sfx(T_NEEDLE1 + 0.35, "kaboom", 0.08, dur=1.0)
for k in range(10): S.sfx(T_GROW0 + 0.09 * k, "pop", 0.03)
for k in range(14): S.sfx(T_POP0 + 0.1 * k, "pop", 0.04 if k % 2 else 0.03)
S.sfx(T_BULGEG, "kaboom", 0.15, dur=2.0); S.shake(T_BULGEG, T_RISE1 - T_BULGEG + 0.2, 8)
S.camera(T_BULGEG, *cam(FARM - 150, 0.255, fs=1760), T_RISE1 - T_BULGEG + 0.2)
S.sfx(T_RISE1, "thud", 0.1)
# inside: it tilts
S.cut(CUT_TILT - FR, cam=CAM_S, x=STALL - 540)
S.set(CUT_TILT - FR, "seat_roll", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.set(CUT_TILT + 0.2, "seat_roll", "dead_stare", dur=0.25, look=(0.0, 1.0), lid=0.2)
S.set(CUT_TILT + 0.55, "seat_roll", "dead_stare", dur=0.2, look=(0.0, 0.0), lid=0.45)
S.shake(CUT_TILT, 0.8, 10); S.sfx(CUT_TILT + 0.05, "squeak", 0.04)
# the fall
S.cut(CUT_FALL - FR, cam=cam(FARM + 900, 0.265, fs=1760), x=FARM - 540)
S.sfx(T_TIP0, "squeak", 0.05); S.sfx(T_OUT, "whoosh", 0.08, dur=1.2)
S.cut(T_OUT - FR, x=FARM - 540)
S.cut(T_LAND - FR)
S.set(T_OUT - 0.1, "cannonball", "dead_stare", dur=0.1, look=(0.0, 0.0), lid=0.1, eyescale=1.05)
S.sfx(T_LAND, "thud", 0.14); S.shake(T_LAND, 0.4, 14)
S.set(T_LAND - FR, "sit_floor", "dead_stare", dur=0.08, ease="snap", look=(0.0, 0.0), lid=0.1)
S.set(T_LAND + 0.3, "sit_floor", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.45)
S.sfx(T_PLAND, "kaboom", 0.12, dur=0.6); S.sfx(T_PLAND, "clack", 0.08); S.shake(T_PLAND, 0.3, 10)
S.sfx(T_PLAND + 0.15, "clack", 0.05)
S.camera(T_LAND + 0.25, *cam(HX_L + 350, 0.42, fs=1690), 0.7)
S.sfx(T_TONK, "tok", 0.08)
S.set(T_TONK + 0.02, "sit_floor", "dead_stare", dur=0.06, ease="snap", look=(0.0, 0.0), lid=0.0, eyescale=1.04)
S.set(T_TONK + 0.3, "sit_floor", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.5)

# ---------------------------------------------------------------- E: Jerry eats
S.cut(CUT_EAT - FR, cam=cam(FARM - 650, 0.30, fs=1720))
for k in range(3): S.sfx(CUT_EAT + 0.05 + 0.2 * k, "thud", 0.06)
for tc in T_CH: S.sfx(tc, "chomp", 0.10)
S.sfx(T_CH[2] + 0.35, "gulp", 0.06)

# ---------------------------------------------------------------- F: the button
S.cut(CUT_BUTTON - FR, cam=cam(FARM + 1250, 0.30, fs=1730))
for k in range(4): S.sfx(T_JGURGLE + 0.14 * k, "blub", 0.07 - 0.01 * k)
S.sfx(T_JGURGLE, "kaboom", 0.04, dur=0.6)
S.sfx(T_VACANT, "clack", 0.05); S.sfx(T_VACANT + 0.05, "ding", 0.05)
S.cut(CUT_VAC - FR, cam=(POT_X + PW - 130, FLOOR_Y - 735, 2.4))
S.cut(CUT_VACB - FR, cam=cam(FARM + 1250, 0.30, fs=1730))
S.camera(CUT_VACB, *cam(FARM + 1350, 0.33, fs=1725), 1.0)
S.set(T_JLOOKHIM + 0.1, "sit_floor", "dead_stare", dur=0.3, turn=-0.5, look=(-1.0, 0.0), lid=0.4)
S.set(T_HELOOK, "sit_floor", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)

# ---------------------------------------------------------------- the ask (at the potato farm)
S.cut(CUT_ASK - FR, cam=cam(HX_L + 200, 0.48, fs=1665), x=HX_L - 540)
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.x = HX_L - 540
S.the_ask(T_ASK, hold=HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HX_L + 120, 0.52, fs=1655), 5.0)
T_END = S.t
S.blink(5.0, 9.0, 12.2, 19.0, 33.0, 40.4, 47.0)

# camera follow during the ride
_ck = []
t_ = T_BOLT
while t_ < CUT_FARM - FR:
    X, lift, pitch, face, st = rex(t_)
    _ck.append((t_, cam(X + 350, 0.42, fs=1680), 0.1, "linear")); t_ += 0.1
S.camkeys += _ck
S.camkeys.sort(key=lambda k: k[0])

# ---------------------------------------------------------------- held things
def roll_drawer(cr, t, p):
    if t >= T_LAND: return
    if not in_stall(t) and not (T_OUT <= t < T_LAND): return
    lh, rh = p["lhand"], p["rhand"]
    if t < POP_TP + 0.25:
        hx, hy = rh
        tp_roll(cr, hx + 10, hy - 100, 150, 210, ang=0.1)
    else:
        tp_roll(cr, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 - 60, 150, 210)

# ---------------------------------------------------------------- the fall path
def fall_pos(t):
    """hip (x, y) + spin during the tumble."""
    top = FLOOR_Y - 1.8 * GP_R + 20
    x0, y0 = POT_X + PW + 80, top - 500
    u = ramp(t, T_OUT, T_LAND, "linear")
    x = lerp(x0, HX_L, u)
    y = lerp(y0, FLOOR_Y - 70, u) - 1500 * 4 * u * (1 - u)
    ang = 4 * math.pi * smooth(u)
    return x, y, ang

def roll_x(t):
    if t < T_LAND: return HX_L + 60
    u = ramp(t, T_LAND, T_ROLL1, "linear")
    return HX_L + 120 + 3200 * u

# ---------------------------------------------------------------- hooks
def place(p, x, y):
    hx, hy = p["hip"]
    dx, dy = x - hx, y - hy
    for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)

def seated_legs(p):
    hx, hy = p["hip"]
    p["lknee"] = (hx - 70, hy + 107); p["lfoot"] = (hx - 65, hy + 242)
    p["rknee"] = (hx + 70, hy + 107); p["rfoot"] = (hx + 65, hy + 242)

def hook_main(t, p):
    if riding(t):
        sx, sy = seat(t)
        place(p, sx, sy - 30)
    if in_stall(t):
        place(p, STALL, SEAT_H)
        seated_legs(p)
        p["nowalk"] = 1.0
    if ins_occ(t) or ins_gauge(t) or ins_vac(t):
        p["show"] = 0.0
    if outside(t) and inside_potty(t):
        p["show"] = 0.0
    if T_DANCE0 <= t < T_DANCE1 and outside(t):
        ph = (t - T_DANCE0) * 14
        b = abs(math.sin(ph)) * 26
        for k in L.JOINTS:
            if k not in ("lfoot", "rfoot"): p[k] = (p[k][0], p[k][1] - b)
        side = math.sin(ph * 0.5)
        p["lknee"] = (p["lknee"][0] + 25 * side, p["lknee"][1]); p["rknee"] = (p["rknee"][0] + 25 * side, p["rknee"][1])
    if T_OUT <= t < T_LAND and outside(t):
        x, y, ang = fall_pos(t)
        hx, hy = p["hip"]
        c, s_ = math.cos(ang), math.sin(ang)
        for k in L.JOINTS:
            dx, dy = p[k][0] - hx, p[k][1] - hy
            p[k] = (x + dx * c - dy * s_, y + dx * s_ + dy * c)
        p["nowalk"] = 1.0
    if t >= T_LAND and t < CUT_ASK - FR and outside(t):
        hx, hy = p["hip"]
        fy = max(p["lfoot"][1], p["rfoot"][1])
        place(p, HX_L, hy + (FLOOR_Y - 40 - fy))
        p["nowalk"] = 1.0
    PCACHE["p"] = dict(p)
    return p
PCACHE = {}
S.hook(hook_main)

# ---------------------------------------------------------------- the stall
def draw_stall(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    a, b = vx0 - 200, vx1 + 200
    bul = 0.0
    if CUT_STALL <= t < CUT_SHAKE: bul = 0.5 * ramp(t, T_STRAIN0 + 0.5, CUT_SHAKE)
    if CUT_CLOSE - FR <= t < T_SILENT: bul = 0.5 + 0.5 * ramp(t, CUT_CLOSE, T_SILENT)
    if T_SILENT <= t < T_PLOP + 0.3: bul = 1.0 * (1 - ramp(t, T_SILENT, T_SILENT + 0.15))
    wob = bul * 8 * math.sin(t * 35)
    cr.rectangle(a, vy0 - 200, b - a, vy1 - vy0 + 400); cr.set_source_rgb(0.30, 0.50, 0.76); cr.fill()
    # back wall
    wl, wr = STALL - 640 - 90 * bul + wob, STALL + 640 + 90 * bul - wob
    top = FLOOR_Y - 1800
    sk_rect(cr, wl, top, wr, FLOOR_Y, 6, sid=39900, fill=(0.40, 0.62, 0.88))
    for k in range(1, 6):
        x = lerp(wl, wr, k / 6)
        sketch_line(cr, [(x, top + 30), (x, FLOOR_Y - 30)], 3, sid=39901 + k, amp=0.1, alpha=0.25)
    # side walls (perspective)
    for d, xw in ((-1, wl), (1, wr)):
        sk_poly(cr, [(xw, top), (xw + d * 900, top - 400), (xw + d * 900, FLOOR_Y + 500), (xw, FLOOR_Y)], 6, sid=39910 + (d > 0), fill=(0.33, 0.53, 0.79))
    # floor
    sk_poly(cr, [(wl, FLOOR_Y), (wr, FLOOR_Y), (wr + 900, FLOOR_Y + 500), (wl - 900, FLOOR_Y + 500)], 5, sid=39912, fill=(0.28, 0.40, 0.58))
    # vent strip at the top + a little moon window
    cr.arc(STALL, top + 170, 70, 0, 2 * math.pi); cr.set_source_rgb(0.95, 0.75, 0.55); cr.fill()
    cr.arc(STALL + 28, top + 155, 62, 0, 2 * math.pi); cr.set_source_rgb(0.40, 0.62, 0.88); cr.fill()
    # a scrawl on the wall
    draw_text(cr, "SOL 1", STALL + 420, FLOOR_Y - 1000, 52, color=(30, 30, 60), rot=-0.08)
    for k in range(5):
        sketch_line(cr, [(STALL + 330 + 30 * k, FLOOR_Y - 920), (STALL + 330 + 30 * k, FLOOR_Y - 840)], 4, sid=39920 + k, amp=0.1)
    sketch_line(cr, [(STALL + 315, FLOOR_Y - 850), (STALL + 480, FLOOR_Y - 910)], 4, sid=39926, amp=0.1)
    # the TP holder (left wall) + the empty tube
    hx_, hy_ = STALL - 500, FLOOR_Y - 520
    sk_rect(cr, hx_ - 100, hy_ - 70, hx_ + 100, hy_ - 50, 4, sid=39930, fill=(0.80, 0.80, 0.84))
    sketch_line(cr, [(hx_ - 90, hy_ - 55), (hx_ - 90, hy_)], 6, sid=39931, amp=0.05, color=(0.6, 0.6, 0.65))
    sketch_line(cr, [(hx_ + 90, hy_ - 55), (hx_ + 90, hy_)], 6, sid=39932, amp=0.05, color=(0.6, 0.6, 0.65))
    spin = 0.0
    if t >= T_FLICK: spin = 6 * (1 - math.exp(-(t - T_FLICK) * 1.5)) / 1.5
    tp_roll(cr, hx_, hy_, 90, 170, tube=True, spin=spin)
    # the toilet (behind him)
    tx = STALL
    sk_rect(cr, tx - 200, FLOOR_Y - 820, tx + 200, FLOOR_Y - 440, 6, sid=39940, fill=(0.97, 0.97, 0.98))      # tank
    sk_rect(cr, tx - 230, FLOOR_Y - 860, tx + 230, FLOOR_Y - 810, 5, sid=39941, fill=(0.97, 0.97, 0.98))
    sk_rect(cr, tx + 120, FLOOR_Y - 780, tx + 180, FLOOR_Y - 760, 3, sid=39942, fill=(0.75, 0.75, 0.78))    # flush lever
    sk_ell(cr, tx, SEAT_H + 25, 270, 60, 6, sid=39943, fill=(0.97, 0.97, 0.98))                                # seat
    sk_poly(cr, [(tx - 230, SEAT_H + 40), (tx + 230, SEAT_H + 40), (tx + 150, FLOOR_Y), (tx - 150, FLOOR_Y)], 6, sid=39944, fill=(0.97, 0.97, 0.98))

# ---------------------------------------------------------------- draw
def props_back(cr, t, p, ly):
    if ly != "back": return
    if outside(t):
        if not (on_ride(t) and False):
            pass
        if at_shop(t) or on_ride(t) or t >= CUT_FARM - FR:
            draw_rex(cr, t)
S.prop(props_back)

def shop_sign(cr, t):
    """NO PUBLIC RESTROOM flips over WALK-INS WELCOME on the barbershop door."""
    x, y = SHOP_X, FLOOR_Y - 400
    u = ramp(t, T_SIGN, T_SIGN + 0.3)
    if u <= 0: return
    sy = abs(math.cos(math.pi * u))
    cr.save(); cr.translate(x, y); cr.scale(1.35, 1.35 * max(0.02, sy))
    sk_rect(cr, -170, -85, 170, 85, 5, sid=39960, fill=(0.97, 0.96, 0.92) if u >= 0.5 else (0.75, 0.75, 0.78))
    if u >= 0.5:
        draw_text(cr, "NO PUBLIC", 0, -35, 40, color=(200, 30, 30))
        draw_text(cr, "RESTROOM", 0, 25, 40, color=(200, 30, 30))
    cr.restore()

def world(cr, t):
    if at_shop(t):
        E37.draw_shop_ext(cr, 60.0 + t)
        shop_sign(cr, t)
        return
    if on_ride(t):
        E37.draw_shop_ext(cr, 60.0 + t)
        shop_sign(cr, 10.0)
        return
    if ins_occ(t) or ins_vac(t):
        vx0, vy0, vx1, vy1 = O._visible(cr)
        cr.rectangle(vx0 - 50, vy0 - 50, vx1 - vx0 + 100, vy1 - vy0 + 100); cr.set_source_rgb(0.38, 0.60, 0.86); cr.fill()
        potty(cr, POT_X, FLOOR_Y, t, occ=occupied(t), sign=False)
        return
    if ins_gauge(t):
        vx0, vy0, vx1, vy1 = O._visible(cr)
        cr.rectangle(vx0 - 50, vy0 - 50, vx1 - vx0 + 100, vy1 - vy0 + 100); cr.set_source_rgb(0.88, 0.88, 0.86); cr.fill()
        sk_rect(cr, TANK_X - 250, FLOOR_Y - 900, TANK_X + 250, FLOOR_Y - 190, 7, sid=39102, fill=(0.88, 0.88, 0.86))
        gauge(cr, GAUGE[0], GAUGE[1], 120, needle_v(t), sid=39110, crack=1.0 if t >= T_NEEDLE1 + 0.12 else 0.0)
        return
    if in_stall(t):
        draw_stall(cr, t); return
    draw_farm(cr, t)
    x, yb, ang, door, shake, bulge = potty_pose(t)
    potty(cr, x, yb, t, ang=ang, door=door, occ=occupied(t), bulge=bulge, shake=shake)
    if CUT_SHAKE - FR <= t < CUT_CLOSE:
        stink(cr, POT_X - PW + 70, FLOOR_Y - PH - 30, t, a=0.8)
S.background(world)

def draw_my_helmet(cr, t, p):
    if p.get("show", 1.0) < 0.5: return
    hx, hy = p["head"]
    helmet(cr, hx + 6, hy - 10, 175, sid=33000)

def props_front(cr, t, p, ly):
    if ly != "front": return
    draw_my_helmet(cr, t, p)
    if outside(t):
        draw_alien(cr, t)
        # stink: from the vent while Jerry sniffs, out of the door after the flush
        if T_SNIFF0 <= t < T_FLUSH:
            stink(cr, POT_X - PW + 70, FLOOR_Y - PH - 30, t, a=ramp(t, T_SNIFF0, T_SNIFF0 + 0.3))
        if T_DOOR0 <= t < T_IN1 + 0.4:
            a = 1 - ramp(t, T_AWALK0 + 0.3, T_IN1 + 0.4)
            stink(cr, POT_X, FLOOR_Y - 900, t, a=a, w=2.2, sid=39410)
            if t < T_DOOR0 + 0.6:
                q = ramp(t, T_DOOR0, T_DOOR0 + 0.6)
                for j in range(4):
                    O.draw_smoke_puff(cr, POT_X - 200 + 130 * j, FLOOR_Y - 700 - 200 * q, 120 + 80 * q, alpha=0.5 * (1 - q), dark=0.0)
        # the fall: the TP streamer
        if T_OUT <= t < T_LAND:
            pts = []
            for k in range(14):
                tt = max(T_OUT, t - 0.05 * k)
                x, y, _ = fall_pos(tt)
                pts.append((x, y - 60))
            sketch_line(cr, pts, 34, sid=39320, amp=0.05, color=(0.98, 0.98, 0.97))
            sketch_line(cr, pts, 6, sid=39321, amp=0.05, alpha=0.5)
        if t >= T_LAND and t < CUT_ASK - FR:
            # the streamer draped over him + the roll rolling away
            hx, hy = p["head"]
            sketch_line(cr, [(hx - 120, hy - 200), (hx - 60, hy - 120), (hx - 150, hy + 80), (hx - 220, FLOOR_Y - 20)], 30, sid=39322, amp=0.1,
                        color=(0.98, 0.98, 0.97))
            sketch_line(cr, [(hx - 120, hy - 200), (hx - 60, hy - 120), (hx - 150, hy + 80), (hx - 220, FLOOR_Y - 20)], 5, sid=39323, amp=0.1, alpha=0.5)
            rx = roll_x(t)
            if rx < HX_L + 3300:
                tp_roll(cr, rx, FLOOR_Y - 80 * (1 - ramp(t, T_LAND, T_LAND + 0.5)) * 0 - 60, 60 * (1 - 0.5 * ramp(t, T_LAND, T_ROLL1)), 100,
                        ang=(rx - HX_L) / 60.0)
            pile(cr, t, front=True)
        # the potato that drops on his helmet
        if T_DROP0 <= t < T_TONK + 0.6:
            hx, hy = p["head"]
            if t < T_TONK:
                u = ramp(t, T_DROP0, T_TONK)
                potato(cr, hx + 10, lerp(hy - 1400, hy - 230, u * u), 55, ang=3 * u, sid=39690)
            else:
                u = ramp(t, T_TONK, T_TONK + 0.6, "linear")
                potato(cr, hx + 10 + 380 * u, hy - 230 - 300 * 4 * u * (1 - u) + 500 * u * u, 55, ang=3 + 6 * u, sid=39690)
                if u < 0.4: L.burst_lines(cr, hx + 10, hy - 180, u / 0.4, r0=40, r1=110, n=6, sid=26)
    if CUT_STALL - FR <= t < CUT_STALL + 0.1:
        pass
    if on_ride(t):
        if t >= CUT_FARM - 1.1: E35.draw_dust_devil(cr, t, DD)
        if t >= CUT_FARM - 0.35:
            vx0, vy0, vx1, vy1 = O._visible(cr)
            cr.rectangle(vx0 - 100, vy0 - 100, vx1 - vx0 + 200, vy1 - vy0 + 200)
            cr.set_source_rgba(0.80, 0.55, 0.40, ramp(t, CUT_FARM - 0.35, CUT_FARM - 0.05)); cr.fill()
    if CUT_FARM - FR <= t < CUT_FARM + 0.5:
        k = 1 - ramp(t, CUT_FARM, CUT_FARM + 0.5)
        for j in range(6):
            O.draw_smoke_puff(cr, REX_F - 1700 + 200 * math.sin(j), FLOOR_Y - 300 - 300 * j, 400, alpha=0.9 * k, dark=0.15)
    if T_FLICK <= t < T_FLICK + 0.35 and in_stall(t):
        L.burst_lines(cr, STALL - 500, FLOOR_Y - 520, ramp(t, T_FLICK, T_FLICK + 0.35), r0=60, r1=130, n=6, sid=27)
    if T_PLOP <= t < T_PLOP + 0.5 and in_stall(t):
        draw_text(cr, "plop.", STALL + 330, SEAT_H + 60, 80, alpha=1 - ramp(t, T_PLOP + 0.3, T_PLOP + 0.5))
    if ins_occ(t):
        pass
S.prop(props_front)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END)
    else:
        S.render("day038.mp4")

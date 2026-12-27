"""Day 66: TikTok @ffiftypeople: "he gets a girlfriend and gets a 9-5 job". See BEATS.md.
THE TOWN SQUARE (day 64/65): he reads the card, tosses the Santa hat onto the friend's beanie, runs out RIGHT; a city bus
wipes the screen. THE CITY, 8:58 AM: the 9 TO 5 INC. tower. SHE walks by, a gust takes her sheet, he catches it, hands touch,
his curl BOINGs. She taps NOW HIRING and goes in; he rips the poster off and follows. The BOSS stamps HIRED; he literally
PUNCHES IN. Their desks side by side: a rose, a two-straw milkshake (the boss takes it), paper-plane notes as the clock spins,
DINNER AT 5? - YES. The boss drops a TPS REPORTS tower at 4:59: hyper-speed paper tornado (the comb-over flies), DONE at 5:00.
He PUNCHES OUT (the clock flies off the wall). Sunset bench, coffees, her head on his shoulder. SATURDAY? - she crumples it.
The ask on the sidewalk.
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
from ltcd import ramp, lerp, FLOOR_Y, Track
from ink import smooth, sketch_line, draw_text, back_out

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep064_episode", os.path.join(HERE, "..", "ep064", "episode.py"))
E64 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E64)
L.render_frame = _RF; L.sign_front = _SF
E63 = E64.E63
NPC = E63.NPC

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
RED = (0.84, 0.16, 0.18); GOLD = (1.0, 0.84, 0.35); PAPERC = (0.98, 0.98, 0.96); NOTEC = (1.0, 0.93, 0.45)
HAIR_HER = (0.55, 0.24, 0.12); DRESS_HER = (0.22, 0.40, 0.62)

def cam(x, z, fs=1560, up=0.0):
    return (x, FLOOR_Y - up - (fs - 960) / z, z)

# ================================================================ places
TS = E64.TS
AX0 = E64.AX                       # where he stood in the square (TS - 200)
TE0 = E64.CUT_ASK + 0.3            # the friend + kid frozen as in the day-64 ask
def te(t): return TE0 + t
ST = 980000000.0                   # THE CITY: the sidewalk outside the tower
DOOR_X = ST + 760
CLOCK_X = ST - 1000
BENCH_X = ST - 520
OF = 990000000.0                   # the office inside (open plan)
PC_X = OF - 1500                   # the PUNCH IN clock on the wall
DIV_X = OF + 300                   # the divider between the two desks
HER_X = OF + 600                   # her body at her desk
D_TOP = FLOOR_Y - 300              # desk top front edge
BAND = 40
WCLK = (OF + 300, FLOOR_Y - 1560)  # the big wall clock
DIV_TOP = FLOOR_Y - 520            # divider cap height

# ================================================================ timeline
T_READ = 0.3
HAT_OFF = 1.45; HAT_TOSS = 1.9; HAT_LAND = 2.4
T_LOOKR = 2.55; RUN0 = 2.75; RUN_D = 0.9
BUS0 = 3.05; BUS1 = 4.15; CUT1 = 3.6
# street, morning
SKID = CUT1
HER_IN0 = 4.05; HER_IN1 = 5.65
GUST = 4.7; CATCH = 5.45
OFFER = 5.95; HANDOFF = 6.35
T_SPARK = 6.45; T_SMILE = 6.9; BOING1 = 7.0; T_US1 = 7.45
HER_POINT = 7.9; HER_GO0 = 8.25; HER_GO1 = 8.95
T_POSTER = 8.5; RIP_WALK = 8.85; RIP = 9.2
CUT2 = 9.6
# office: hire + punch in
T_HAND = 9.85; BOSS_LOOK = 10.2; STAMP_UP = 10.55; STAMP = 10.9; CARD_GIVE = 11.3; CARD_GOT = 11.55
T_LOOKPC = 11.8; WIND = 12.05; PUNCH = 12.35; BOSS_BROW = 12.65
CUT3 = 13.1
# desks
GLANCE = 13.4; HER_WAVE = 13.6; HIS_WAVE = 13.95
BOSS1_0 = 14.5; BOSS1_1 = 16.6; SNAP1 = 14.75
ROSE0 = 16.45; ROSE_POP = 17.45; ROSE_PASS = 17.7; ROSE_HAND = 18.05; SNIFF = 18.3; CUP = 18.85
SHAKE0 = 19.25; SHAKE_POP = 20.25; SHAKE_SET = 20.5; SIP0 = 20.8; SIP1 = 22.3
BOSS2_0 = 21.3; BOSS2_AT = 22.1; FREEZE = 22.15; SQUINT = 22.5; LEANBACK = 23.0
BOSS_LOOKSHAKE = 23.4; BOSS_TAKE = 23.7; BOSS_SIP = 24.0; BOSS2_GO = 24.55; BOSS2_OUT = 25.6
PLANES0 = 25.2; PLANES1 = 29.0
NOTE_UP = 29.3; NOTE_DOWN = 30.5; YES_UP = 30.65; BOING2 = 31.15; T_US2 = 31.45
BOSS3_0 = 31.1; BOSS3_AT = 31.9; DROP = 32.05; BOSS3_GO = 32.35; BOSS3_STOP = 33.3
LOOK_STACK = 32.55; LOOK_CLK = 33.0; LOOK_HER = 33.45; LOOK_US = 33.85
KNUCK = 34.25
TORN0 = 34.85; TORN1 = 38.0; TOUP_OFF = 35.6
RAIN1 = 38.45; TOUP_ON = 38.35; DING5 = 38.7
CUT4 = 39.15
PUNCH2 = 39.55; HER_ARM = 40.3; LINK = 40.7; WALK_OUT = 40.85
CUT5 = 41.75
LEAN_IN = 42.15; T_SMILE2 = 42.6; STICKY0 = 43.3; STICKY_ON = 43.85; PEEL = 44.25; CRUMPLE = 44.55; FLICK = 44.85; T_US3 = 45.05
CUT_ASK = 45.6
T_ASK = 45.75; ASK_HOLD = 9.0
T_END = T_ASK + 6.9 + ASK_HOLD

def in_ts(t): return t < CUT1 - FR
def in_street(t): return CUT1 - FR <= t < CUT2 - FR
def in_office(t): return CUT2 - FR <= t < CUT5 - FR
def in_dusk(t): return t >= CUT5 - FR
def in_desks(t): return CUT3 - FR <= t < CUT4 - FR

# ================================================================ helpers
def _vis(cr):
    x0, y0 = cr.device_to_user(0, 0); x1, y1 = cr.device_to_user(L.W, L.H)
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def clock_hm(t):
    """office time (hours as float) for the big wall clock."""
    if t < PUNCH: return 8.99
    if t < BOSS1_0: return 9.0
    if t < ROSE0: return lerp(9.0, 10.25, ramp(t, BOSS1_0, ROSE0))
    if t < SHAKE0: return lerp(10.25, 11.9, ramp(t, ROSE0, SHAKE0))
    if t < PLANES0: return lerp(11.9, 12.5, ramp(t, SHAKE0, PLANES0))
    if t < PLANES1:
        u = ramp(t, PLANES0, PLANES1, "linear")
        return lerp(12.5, 16.966, u * u * (3 - 2 * u))
    if t < DROP: return 16.966 + 0.0166 * ramp(t, PLANES1, DROP)   # 4:58 -> 4:59
    if t < DING5: return 16.9833 + 0.0167 * (ramp(t, DROP, DING5, "linear") ** 3)
    return 17.0 + (t - DING5) / 3600.0

def secs(t):
    """the second hand during the countdown."""
    if DROP <= t < DING5:
        u = ramp(t, DROP, DING5, "linear")
        return math.floor(60 * u ** 1.6)
    return None

def hm_text(h):
    hh = int(h); mm = int(round((h - hh) * 60)) % 60
    if round((h - hh) * 60) >= 60: hh += 1
    hh12 = hh if hh <= 12 else hh - 12
    return "%d:%02d" % (hh12, mm)

def day_warm(t):
    """0 morning light .. 1 late afternoon (window tint)."""
    return ramp(clock_hm(t), 13.0, 17.0)

# ================================================================ props
def draw_hat_world(cr, x, y, ang=0.0, s=1.0):
    """the Santa hat, (x, y) = the brim centre."""
    R = C.HEAD_R
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_poly(cr, [(-R * 0.95, 0), (R * 0.1, -R * 1.35), (R * 0.95, -R * 1.25), (R * 0.95, 0)], 6, sid=66001, fill=RED)
    sk_rect(cr, -R * 1.08, -R * 0.12, R * 1.08, R * 0.28, 6, sid=66002, fill=(0.98, 0.98, 0.98))
    sk_circ(cr, R * 1.0, -R * 1.13, R * 0.22, 5, sid=66003, fill=(0.98, 0.98, 0.98))
    cr.restore()

def folders(cr, x, y, n=4, s=1.0):
    cols = [(0.95, 0.78, 0.35), (0.55, 0.75, 0.90), (0.95, 0.60, 0.55), (0.70, 0.85, 0.55)]
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for k in range(n):
        sk_rect(cr, -120 + 4 * (k % 2), -30 - 26 * k, 120 + 4 * (k % 2), -4 - 26 * k, 4, sid=66010 + k, fill=cols[k % 4])
    cr.restore()

def sheet(cr, x, y, w=150, h=200, ang=0.0, sid=66020, alpha=1.0, text=None, fs=30):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -w / 2, -h / 2, w / 2, h / 2, 4, sid=sid, fill=PAPERC, alpha=alpha)
    if text:
        draw_text(cr, text, 0, -h / 2 + 34, fs, color=(40, 40, 50), alpha=alpha)
    for k in range(4):
        yy = -h / 2 + (70 if text else 30) + k * (h - (90 if text else 50)) / 4
        cr.move_to(-w / 2 + 18, yy); cr.line_to(w / 2 - 18 - 20 * (k % 2), yy)
    cr.set_source_rgba(0.65, 0.65, 0.7, alpha); cr.set_line_width(3); cr.stroke()
    cr.restore()

def sticky(cr, x, y, lines, size=260, ang=0.0, sid=66030, fs=62, col=NOTEC):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -size / 2, -size / 2, size / 2, size / 2, 5, sid=sid, fill=col)
    cr.rectangle(-size / 2 + 3, -size / 2 + 3, size - 6, 26); cr.set_source_rgba(0.95, 0.80, 0.20, 1.0); cr.fill()
    n = len(lines)
    for k, ln in enumerate(lines):
        draw_text(cr, ln, 0, 14 + (k - (n - 1) / 2) * fs * 1.05, fs, color=(30, 30, 40))
    cr.restore()

def poster_hiring(cr, x, y, ang=0.0, s=1.0, hired=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -150, -190, 150, 190, 5, sid=66040, fill=(0.99, 0.97, 0.88))
    draw_text(cr, "NOW", 0, -120, 64, color=(30, 60, 140))
    draw_text(cr, "HIRING", 0, -50, 64, color=(30, 60, 140))
    draw_text(cr, "9 TO 5", 0, 40, 54, color=(30, 30, 40))
    draw_text(cr, "APPLY INSIDE", 0, 120, 30, color=(30, 30, 40))
    if hired > 0.01:
        k = min(1.0, hired)
        sc = 1.7 - 0.7 * k
        cr.save(); cr.rotate(-0.25); cr.scale(sc, sc)
        cr.rectangle(-125, -48, 250, 96); cr.set_source_rgba(0.85, 0.12, 0.15, 1.0); cr.set_line_width(10); cr.stroke()
        draw_text(cr, "HIRED", 0, 0, 80, color=(215, 35, 40))
        cr.restore()
    cr.restore()

def time_card(cr, x, y, ang=0.0, s=1.0, stamped=False):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -48, -90, 48, 90, 3, sid=66050, fill=(0.95, 0.90, 0.75))
    for k in range(5):
        cr.move_to(-36, -50 + 26 * k); cr.line_to(36, -50 + 26 * k)
    cr.set_source_rgba(0.5, 0.45, 0.35, 1.0); cr.set_line_width(2); cr.stroke()
    if stamped: draw_text(cr, "9:00", 0, -70, 24, color=(200, 30, 30))
    cr.restore()

def rose(cr, x, y, ang=0.0, s=0.8):
    O.draw_rose(cr, x, y, s=s, ang=ang, sid=66060)

def milkshake(cr, x, yb, s=1.0, level=1.0, sid=66070):
    """a tall glass with pink shake, cream and two bendy straws leaning out left + right; (x, yb) bottom."""
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    for d, c in ((-1, (0.95, 0.35, 0.40)), (1, (0.35, 0.65, 0.95))):
        sketch_line(cr, [(d * 12, -120), (d * 30, -260), (d * 110, -330)], 12, sid=sid + (d > 0), amp=0.1, color=INKC)
        sketch_line(cr, [(d * 12, -120), (d * 30, -260), (d * 110, -330)], 7, sid=sid + 2 + (d > 0), amp=0.1, color=c)
    sk_poly(cr, [(-62, -230), (62, -230), (42, 0), (-42, 0)], 5, sid=sid + 4, fill=(0.92, 0.96, 1.0))
    if level > 0.02:
        top = lerp(-10, -200, level)
        sk_poly(cr, [(-58 + 20 * (top + 230) / 230 * 0, top), (58, top), (42, -6), (-42, -6)], 3, sid=sid + 5, fill=(0.98, 0.70, 0.78), amp=0.3)
        sk_ell(cr, 0, top - 10, 62, 34, 4, sid=sid + 6, fill=(0.99, 0.99, 0.97))
        sk_circ(cr, 10, top - 44, 16, 3, sid=sid + 7, fill=(0.85, 0.10, 0.15))
    cr.restore()

def plane(cr, x, y, ang=0.0, s=1.0, sid=66080):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_poly(cr, [(70, 0), (-60, -38), (-35, 0), (-60, 30)], 4, sid=sid, fill=PAPERC)
    sketch_line(cr, [(70, 0), (-35, 0)], 3, sid=sid + 1, amp=0.1)
    cr.restore()

def coffee(cr, x, y, s=1.0, sid=66090):
    """a paper coffee cup, (x, y) = where the hand grips it."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    sk_poly(cr, [(-42, -70), (42, -70), (32, 60), (-32, 60)], 4, sid=sid, fill=(0.98, 0.97, 0.94))
    cr.rectangle(-38, -20, 76, 34); cr.set_source_rgb(0.55, 0.38, 0.24); cr.fill()
    sk_rect(cr, -48, -88, 48, -68, 4, sid=sid + 1, fill=(0.25, 0.22, 0.20))
    cr.restore()

def stack_tps(cr, x, ybot, h, w=300, sid=66100, label=True):
    if h < 2: return
    rr = random.Random(sid)
    sk_rect(cr, x - w / 2, ybot - h, x + w / 2, ybot, 5, sid=sid, fill=PAPERC)
    y = ybot - 12
    cr.save()
    while y > ybot - h + 6:
        dx = rr.uniform(-7, 7)
        cr.move_to(x - w / 2 + 4 + dx, y); cr.line_to(x + w / 2 - 4 + dx, y)
        y -= 13
    cr.set_source_rgba(0.72, 0.72, 0.75, 1.0); cr.set_line_width(2); cr.stroke(); cr.restore()
    if label and h > 300:
        sk_rect(cr, x - w / 2 - 20, ybot - h * 0.55 - 70, x + w / 2 + 20, ybot - h * 0.55 + 70, 5, sid=sid + 1, fill=(1.0, 1.0, 1.0))
        draw_text(cr, "TPS", x, ybot - h * 0.55 - 30, 54, color=(200, 30, 30))
        draw_text(cr, "REPORTS", x, ybot - h * 0.55 + 30, 46, color=(200, 30, 30))

# ================================================================ THE CITY (sidewalk)
SKY_AM = [(0.74, 0.87, 0.98), (0.66, 0.82, 0.97), (0.58, 0.76, 0.95), (0.50, 0.70, 0.93)]
SKY_PM = [(0.99, 0.72, 0.45), (0.98, 0.60, 0.45), (0.86, 0.48, 0.52), (0.60, 0.40, 0.58)]

def city_world(cr, t, dusk=False, poster=True, door=0.0):
    vx0, vy0, vx1, vy1 = _vis(cr)
    a, b = vx0 - 50, vx1 + 50
    sky = SKY_PM if dusk else SKY_AM
    y = FLOOR_Y - 600; k = 0
    while y > vy0 - 700:
        cr.rectangle(a, y - 700, b - a, 701); cr.set_source_rgb(*sky[min(len(sky) - 1, k)]); cr.fill()
        y -= 700; k += 1
    if dusk:
        cr.arc(ST - 2200, FLOOR_Y - 900, 260, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.85, 0.5, 0.9); cr.fill()
    # far buildings
    far = (0.62, 0.70, 0.82) if not dusk else (0.55, 0.38, 0.50)
    for i in range(int((a - ST) // 520) - 1, int((b - ST) // 520) + 2):
        bx = ST + i * 520; hh = 1100 + 300 * ((i * 7) % 4)
        cr.rectangle(bx, FLOOR_Y - hh, 440, hh); cr.set_source_rgb(*far); cr.fill()
        for r in range(int(hh // 170) - 1):
            for c in range(3):
                cr.rectangle(bx + 50 + c * 130, FLOOR_Y - hh + 80 + r * 170, 70, 90)
        cr.set_source_rgba(1.0, 0.92, 0.6, 0.55) if dusk else cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()
    # the tower: glass panels
    tx0, tx1 = ST - 150, ST + 1700
    if b > tx0 and a < tx1:
        glass = (0.60, 0.78, 0.90) if not dusk else (0.90, 0.62, 0.52)
        cr.rectangle(tx0, vy0 - 50, tx1 - tx0, FLOOR_Y - vy0 + 50); cr.set_source_rgb(*glass); cr.fill()
        for c in range(0, 10):
            cr.move_to(tx0 + c * 185, vy0 - 50); cr.line_to(tx0 + c * 185, FLOOR_Y)
        yy = FLOOR_Y - 220
        while yy > vy0 - 60:
            cr.move_to(tx0, yy); cr.line_to(tx1, yy); yy -= 260
        cr.set_source_rgba(0.25, 0.32, 0.40, 0.8); cr.set_line_width(8); cr.stroke()
        for c in range(0, 9):                       # reflections
            cr.move_to(tx0 + c * 185 + 30, FLOOR_Y - 900 - 120 * (c % 3)); cr.line_to(tx0 + c * 185 + 110, FLOOR_Y - 1050 - 120 * (c % 3))
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(14); cr.stroke()
        sk_rect(cr, tx0, vy0 - 50, tx1, FLOOR_Y, 8, sid=66200, fill=None)
        # sign over the door
        sk_rect(cr, DOOR_X - 380, FLOOR_Y - 1200, DOOR_X + 380, FLOOR_Y - 1020, 6, sid=66201, fill=(0.15, 0.18, 0.24))
        draw_text(cr, "9 TO 5 INC.", DOOR_X, FLOOR_Y - 1110, 92, color=(250, 235, 170))
        # the door (double glass)
        dw = 220
        sk_rect(cr, DOOR_X - dw - 20, FLOOR_Y - 840, DOOR_X + dw + 20, FLOOR_Y, 7, sid=66202, fill=(0.25, 0.30, 0.36))
        op = door
        for d in (-1, 1):
            x0 = DOOR_X + d * dw * op
            sk_rect(cr, min(x0, x0 + d * dw), FLOOR_Y - 820, max(x0, x0 + d * dw), FLOOR_Y - 4, 5, sid=66203 + (d > 0),
                    fill=(0.78, 0.90, 0.97) if not dusk else (0.95, 0.75, 0.62))
            sketch_line(cr, [(x0 + d * 30, FLOOR_Y - 480), (x0 + d * 30, FLOOR_Y - 340)], 10, sid=66205 + (d > 0), amp=0.1)
        if poster:
            poster_hiring(cr, DOOR_X - dw / 2, FLOOR_Y - 520, s=0.62, ang=-0.03)
    # sidewalk + curb + road
    cr.rectangle(a, FLOOR_Y, b - a, 300); cr.set_source_rgb(0.80, 0.80, 0.78); cr.fill()
    for i in range(int((a - ST) // 400) - 1, int((b - ST) // 400) + 2):
        cr.move_to(ST + i * 400, FLOOR_Y); cr.line_to(ST + i * 400 - 120, FLOOR_Y + 300)
    cr.set_source_rgba(0.6, 0.6, 0.6, 1.0); cr.set_line_width(4); cr.stroke()
    cr.rectangle(a, FLOOR_Y + 300, b - a, 40); cr.set_source_rgb(0.62, 0.62, 0.60); cr.fill()
    cr.rectangle(a, FLOOR_Y + 340, b - a, max(600, vy1 - FLOOR_Y)); cr.set_source_rgb(0.30, 0.31, 0.34); cr.fill()
    sketch_line(cr, [(a, FLOOR_Y), (b, FLOOR_Y)], 5, sid=66210, amp=0.3)
    # street clock + bench + a lamp
    hm = (17.0 + 1 / 60) if dusk else (8.0 + 58 / 60)
    O.draw_street_clock(cr, CLOCK_X, hour=hm, minute=(hm % 1) * 60)
    O.draw_bench(cr, BENCH_X, w=760)

# ================================================================ THE OFFICE
WALL = (0.86, 0.91, 0.89); WALL_D = (0.62, 0.70, 0.68); CARPET = (0.30, 0.40, 0.46)
DESKC = (0.92, 0.92, 0.90); DESK_D = (0.70, 0.72, 0.74)

def office_world(cr, t):
    vx0, vy0, vx1, vy1 = _vis(cr)
    a, b = vx0 - 50, vx1 + 50
    cr.rectangle(a, vy0 - 50, b - a, FLOOR_Y - vy0 + 50); cr.set_source_rgb(*WALL); cr.fill()
    # window band with the skyline (tint shifts over the day)
    w = day_warm(t)
    wy0, wy1 = FLOOR_Y - 1400, FLOOR_Y - 520
    sky = lerp((0.70, 0.86, 0.98), (0.99, 0.75, 0.50), w)
    for i in range(int((a - OF) // 900) - 1, int((b - OF) // 900) + 2):
        wx = OF + i * 900 - 1500
        if wx + 800 > PC_X - 1750 and wx < PC_X + 900: continue     # the wall with the punch clock
        cr.rectangle(wx, wy0, 800, wy1 - wy0); cr.set_source_rgb(*sky); cr.fill()
        rr = random.Random(i * 13 + 7)
        for k in range(6):
            bw = rr.uniform(90, 150); bh = rr.uniform(250, 700); bx = wx + k * 135
            cr.rectangle(bx, wy1 - bh, bw, bh); cr.set_source_rgb(*lerp((0.55, 0.65, 0.78), (0.60, 0.42, 0.50), w)); cr.fill()
        sk_rect(cr, wx, wy0, wx + 800, wy1, 7, sid=66300 + i % 7, fill=None)
        sketch_line(cr, [(wx + 400, wy0), (wx + 400, wy1)], 6, sid=66310 + i % 5, amp=0.2)
    # skirting, carpet
    cr.rectangle(a, FLOOR_Y - 40, b - a, 40); cr.set_source_rgb(*WALL_D); cr.fill()
    cr.rectangle(a, FLOOR_Y, b - a, max(600, vy1 - FLOOR_Y + 40)); cr.set_source_rgb(*CARPET); cr.fill()
    sketch_line(cr, [(a, FLOOR_Y), (b, FLOOR_Y)], 6, sid=66320, amp=0.2)
    # the big wall clock (on a column over the divider)
    sk_rect(cr, WCLK[0] - 200, FLOOR_Y - 1900, WCLK[0] + 200, FLOOR_Y - 40, 6, sid=66330, fill=lerp(WALL, WALL_D, 0.35))
    cr.save(); cr.translate(*WCLK); cr.scale(1.45, 1.45); cr.translate(-WCLK[0], -WCLK[1])
    h = clock_hm(t)
    O.draw_wall_clock(cr, WCLK[0], WCLK[1], hour=h, minute=(h % 1) * 60, sid=66340)
    s_ = secs(t)
    if s_ is not None:
        aa = s_ * math.pi / 30
        sketch_line(cr, [(WCLK[0] - 20 * math.sin(aa), WCLK[1] + 20 * math.cos(aa)), (WCLK[0] + 92 * math.sin(aa), WCLK[1] - 92 * math.cos(aa))],
                    4, sid=66360, amp=0.05, color=RED)
    if PLANES0 + 1.0 < t < PLANES1 - 0.6:
        kk = ramp(t, PLANES0 + 1.0, PLANES0 + 2.0) * (1 - ramp(t, PLANES1 - 1.4, PLANES1 - 0.6))
        cr.arc(WCLK[0], WCLK[1], 80, 0, 2 * math.pi); cr.set_source_rgba(0.1, 0.1, 0.12, 0.15 * kk); cr.fill()
    cr.restore()
    # door + punch clock area
    sk_rect(cr, PC_X - 1600, FLOOR_Y - 900, PC_X - 1200, FLOOR_Y, 7, sid=66370, fill=(0.62, 0.48, 0.34))
    sk_circ(cr, PC_X - 1240, FLOOR_Y - 450, 16, 3, sid=66371, fill=GOLD)
    draw_text(cr, "EXIT", PC_X - 1400, FLOOR_Y - 960, 50, color=(200, 40, 40))
    # water cooler + a plant
    wx = PC_X - 1000
    sk_rect(cr, wx - 90, FLOOR_Y - 560, wx + 90, FLOOR_Y, 6, sid=66372, fill=(0.85, 0.86, 0.88))
    sk_rect(cr, wx - 75, FLOOR_Y - 900, wx + 75, FLOOR_Y - 560, 6, sid=66373, fill=(0.62, 0.82, 0.96))
    sk_rect(cr, wx - 30, FLOOR_Y - 470, wx + 30, FLOOR_Y - 430, 3, sid=66374, fill=(0.3, 0.5, 0.9))
    pxp = PC_X + 950
    sk_rect(cr, pxp - 90, FLOOR_Y - 260, pxp + 90, FLOOR_Y, 6, sid=66375, fill=(0.75, 0.45, 0.30))
    for k in range(7):
        a_ = -1.2 + k * 0.4
        sk_ell(cr, pxp + 150 * math.sin(a_), FLOOR_Y - 330 - 150 * math.cos(a_), 45, 110, 4, sid=66376 + k, fill=(0.30, 0.60, 0.32))
    # motivational poster
    px, py = PC_X + 520, FLOOR_Y - 1050
    sk_rect(cr, px - 160, py - 210, px + 160, py + 210, 6, sid=66380, fill=(0.20, 0.22, 0.28))
    sk_rect(cr, px - 135, py - 185, px + 135, py + 95, 4, sid=66381, fill=(0.55, 0.70, 0.85))
    sk_poly(cr, [(px - 135, py + 95), (px - 40, py - 80), (px + 20, py + 10), (px + 70, py - 40), (px + 135, py + 95)], 4, sid=66382, fill=(0.85, 0.88, 0.92))
    draw_text(cr, "MONDAYS.", px, py + 150, 42, color=(240, 240, 240))

def punch_clock(cr, t):
    """the PUNCH IN clock on the wall; flies off the wall at PUNCH2."""
    x, y = PC_X, FLOOR_Y - 770
    if t >= PUNCH2 + 0.05:
        u = t - PUNCH2 - 0.05
        if u > 0.9:
            # the bare wall + 4 screw holes + a spring dangling
            for d in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                cr.arc(x + d[0] * 120, y + d[1] * 150, 8, 0, 2 * math.pi); cr.set_source_rgb(0.3, 0.3, 0.3); cr.fill()
            return
        x += 2600 * u; y -= 500 * u - 700 * u * u
        cr.save(); cr.translate(x, y); cr.rotate(6 * u); cr.translate(-x, -y)
    sk_rect(cr, x - 160, y - 200, x + 160, y + 200, 6, sid=66400, fill=(0.72, 0.74, 0.76))
    sk_rect(cr, x - 120, y - 170, x + 120, y - 70, 4, sid=66401, fill=(0.12, 0.16, 0.14))
    txt = "9:00" if t >= PUNCH else "8:59"
    if t >= DING5: txt = "5:00"
    draw_text(cr, txt, x, y - 120, 60, color=(150, 255, 150))
    draw_text(cr, "PUNCH IN", x, y - 20, 38, color=(40, 40, 50))
    sk_rect(cr, x - 70, y + 30, x + 70, y + 60, 3, sid=66402, fill=(0.2, 0.2, 0.22))
    for d in (-1, 1):
        sk_circ(cr, x + d * 110, y + 150, 14, 3, sid=66403 + (d > 0), fill=(0.5, 0.5, 0.52))
    if PUNCH <= t < PUNCH + 0.4:
        L.burst_lines(cr, x, y, (t - PUNCH) / 0.4, r0=190, r1=300, n=12, sid=11)
    if t >= PUNCH2 + 0.05:
        # springs flying out the back
        for k in range(3):
            sketch_line(cr, [(x - 120, y - 60 + 60 * k)] + [(x - 140 - 25 * j, y - 60 + 60 * k + (14 if j % 2 else -14)) for j in range(8)], 5, sid=66410 + k, amp=0.1)
        cr.restore()
    # the card rack
    if t < PUNCH2:
        rx = x + 230
        sk_rect(cr, rx - 50, y - 160, rx + 50, y + 160, 4, sid=66420, fill=(0.55, 0.56, 0.58))
        for k in range(4): time_card(cr, rx, y - 110 + 75 * k, s=0.45)

def desk(cr, x0, x1, sid):
    sk_rect(cr, x0, D_TOP - BAND, x1, D_TOP, 5, sid=sid, fill=DESKC)
    sk_rect(cr, x0 + 10, D_TOP, x1 - 10, FLOOR_Y - 8, 6, sid=sid + 1, fill=DESK_D)

def monitor_back(cr, x, sid):
    """a monitor seen from behind-ish, beside the sitter."""
    sk_rect(cr, x - 20, D_TOP - BAND - 120, x + 20, D_TOP - BAND, 4, sid=sid, fill=(0.30, 0.30, 0.33))
    sk_poly(cr, [(x - 150, D_TOP - BAND - 420), (x + 150, D_TOP - BAND - 400), (x + 150, D_TOP - BAND - 120), (x - 150, D_TOP - BAND - 110)],
            6, sid=sid + 1, fill=(0.24, 0.25, 0.28))

def divider(cr):
    sk_rect(cr, DIV_X - 40, DIV_TOP, DIV_X + 40, FLOOR_Y, 6, sid=66500, fill=(0.50, 0.58, 0.66))
    sk_rect(cr, DIV_X - 52, DIV_TOP - 22, DIV_X + 52, DIV_TOP + 8, 5, sid=66501, fill=(0.38, 0.42, 0.48))

def his_desk_front(cr, t):
    desk(cr, OF - 540, OF + 250, 66510)
    sk_rect(cr, OF - 130, D_TOP - BAND - 6, OF + 130, D_TOP - BAND + 12, 3, sid=66512, fill=(0.25, 0.25, 0.28))   # keyboard
    sk_rect(cr, OF - 110, D_TOP + 60, OF + 110, D_TOP + 150, 4, sid=66513, fill=(0.95, 0.85, 0.45))
    draw_text(cr, "?", OF, D_TOP + 106, 66, color=(60, 40, 20))
    # OUT tray
    sk_rect(cr, OF + 90, D_TOP - BAND - 20, OF + 240, D_TOP - BAND + 4, 3, sid=66514, fill=(0.30, 0.30, 0.34))
    draw_text(cr, "OUT", OF + 165, D_TOP + 40, 30, color=(80, 80, 90))

def her_desk(cr, t):
    desk(cr, HER_X - 250, HER_X + 420, 66520)
    sk_rect(cr, HER_X - 130, D_TOP - BAND - 6, HER_X + 130, D_TOP - BAND + 12, 3, sid=66522, fill=(0.25, 0.25, 0.28))
    # pencil cup (+ the rose once it's there)
    cx = HER_X + 300
    if t >= CUP:
        rose(cr, cx - 6, D_TOP - BAND - 170, ang=0.12, s=0.7)
    sk_rect(cr, cx - 40, D_TOP - BAND - 110, cx + 40, D_TOP - BAND, 4, sid=66523, fill=(0.45, 0.65, 0.85))
    for k in range(3):
        sketch_line(cr, [(cx - 20 + 18 * k, D_TOP - BAND - 110), (cx - 26 + 22 * k, D_TOP - BAND - 170)], 6, sid=66524 + k, amp=0.1,
                    color=(0.9, 0.75, 0.2) if k != 1 else (0.2, 0.2, 0.2))

# ================================================================ HER (NPC drawn with the mom rig)
L.POSES["sit_desk"] = dict(E63.SIT, lelb=(450, 1080), lhand=(490, 1130), relb=(630, 1080), rhand=(590, 1130), lhand_t="mitt", rhand_t="mitt")
L.POSES["carry_folders"] = dict(lelb=(470, 985), lhand=(500, 1010), relb=(610, 985), rhand=(580, 1010), lhand_t="grip", rhand_t="grip")
L.POSES["sit_cup"] = dict(E63.SIT, lelb=(470, 1070), lhand=(500, 1000), relb=(610, 1070), rhand=(580, 1000), lhand_t="grip", rhand_t="grip")

HER_ST0 = ST + 1800; HER_ST1 = ST + 260
SH = NPC(HER_ST0, "carry_folders", "neutral", s=1.0, turn=-0.6, look=(-1.0, 0.0), smile=0.2)
SH.move(HER_IN0, HER_ST1, HER_IN1 - HER_IN0, ease="out")
SH.key(GUST + 0.05, "carry_folders", "surprised", dur=0.15, turn=-0.6, look=(-1.0, -0.6), eyescale=1.15)
SH.key(CATCH + 0.2, "carry_folders", "surprised", dur=0.3, turn=-0.6, look=(-1.0, -0.3))
SH.key(OFFER + 0.15, "carry_folders", "neutral", dur=0.3, turn=-0.7, look=(-1.0, -0.1), smile=0.2,
       lelb=(420, 940), lhand=(320, 920), lhand_t="grip")
SH.key(HANDOFF + 0.1, "carry_folders", "neutral", dur=0.3, turn=-0.7, look=(-1.0, -0.15), smile=0.3)
SH.key(T_SMILE, "carry_folders", "happy", dur=0.4, turn=-0.7, look=(-1.0, -0.15), smile=0.7, eyes="normal")
SH.key(HER_POINT, "carry_folders", "happy", dur=0.3, turn=0.6, look=(1.0, -0.2), smile=0.6, eyes="normal",
       relb=(680, 880), rhand=(780, 820), rhand_t="point")
SH.key(HER_GO0, "carry_folders", "happy", dur=0.25, turn=0.7, look=(1.0, 0.0), smile=0.5, eyes="normal")
SH.move(HER_GO0, DOOR_X + 60, HER_GO1 - HER_GO0, ease="smooth")
# office: at her desk
SH.move(CUT3 - FR, HER_X, 0.001, walk=False)
SH.key(CUT3 - FR, "sit_desk", "neutral", dur=0.0, turn=0.0, look=(0.0, 0.3), smile=0.2)
SH.key(GLANCE, "sit_desk", "neutral", dur=0.3, turn=-0.6, look=(-1.0, 0.0), smile=0.3, lean=-0.06)
SH.key(HER_WAVE, "sit_desk", "happy", dur=0.25, turn=-0.6, look=(-1.0, 0.0), smile=0.5, eyes="normal", lean=-0.06,
       lelb=(430, 900), lhand=(410, 780), lhand_t="open")
SH.key(HER_WAVE + 0.65, "sit_desk", "happy", dur=0.3, turn=-0.6, look=(-1.0, 0.0), smile=0.5, eyes="normal", lean=-0.04)
SH.key(SNAP1, "sit_desk", "neutral", dur=0.12, ease="snap", turn=0.0, look=(0.6, 0.2), smile=0.0, lid=0.2)
SH.key(BOSS1_1 - 0.2, "sit_desk", "neutral", dur=0.3, turn=-0.3, look=(-0.6, 0.2), smile=0.2)
SH.key(ROSE_PASS + 0.1, "sit_desk", "surprised", dur=0.25, turn=-0.6, look=(-1.0, -0.3), smile=0.3, eyescale=1.1,
       lelb=(430, 950), lhand=(330, 860), lhand_t="grip")
SH.key(SNIFF, "sit_desk", "happy", dur=0.3, turn=-0.3, look=(0.0, 0.0), smile=0.7, eyes="closed", tilt=-0.1,
       lelb=(470, 950), lhand=(520, 820), lhand_t="grip")
SH.key(CUP - 0.2, "sit_desk", "happy", dur=0.3, turn=0.4, look=(1.0, 0.4), smile=0.6, eyes="normal",
       relb=(660, 1020), rhand=(780, 1050), rhand_t="grip")
SH.key(CUP + 0.3, "sit_desk", "happy", dur=0.3, turn=-0.4, look=(-1.0, 0.0), smile=0.5, eyes="normal")
SH.key(SHAKE_SET + 0.1, "sit_desk", "surprised", dur=0.3, turn=-0.5, look=(-1.0, -0.2), smile=0.4, eyescale=1.1)
SH.key(SIP0, "sit_desk", "happy", dur=0.35, turn=-0.7, look=(-1.0, 0.0), smile=0.0, eyes="normal", mouth="o", open=0.2,
       head=(380, 800), neck=(450, 900), tilt=-0.2)
SH.key(FREEZE + 0.1, "sit_desk", "neutral", dur=0.2, turn=-0.7, look=(-1.0, -0.7), smile=0.0, mouth="o", open=0.2,
       head=(380, 800), neck=(450, 900), tilt=-0.2, eyescale=1.15)
SH.key(LEANBACK, "sit_desk", "neutral", dur=0.7, turn=0.0, look=(0.6, 0.2), smile=0.0, lid=0.2)
SH.key(BOSS_SIP + 0.2, "sit_desk", "neutral", dur=0.3, turn=0.0, look=(-0.5, -0.4), smile=0.0, lid=0.25)
SH.key(BOSS2_OUT - 0.4, "sit_desk", "happy", dur=0.3, turn=-0.5, look=(-1.0, 0.0), smile=0.4, eyes="normal")
SH.key(NOTE_UP + 0.3, "sit_desk", "neutral", dur=0.3, turn=-0.6, look=(-1.0, -0.2), smile=0.3)
SH.key(YES_UP, "sit_desk", "happy", dur=0.25, ease="back", turn=-0.5, look=(-1.0, 0.0), smile=0.8, eyes="normal",
       lelb=(440, 880), lhand=(420, 760), lhand_t="grip")
SH.key(YES_UP + 1.0, "sit_desk", "happy", dur=0.3, turn=-0.5, look=(-1.0, 0.0), smile=0.6, eyes="normal")
SH.key(DROP + 0.1, "sit_desk", "shocked", dur=0.12, ease="snap", turn=-0.5, look=(-1.0, -0.6), eyescale=1.2)
SH.key(LOOK_HER, "sit_desk", "worried", dur=0.3, turn=-0.6, look=(-1.0, 0.0))
SH.key(TORN0 + 0.2, "sit_desk", "shocked", dur=0.2, turn=-0.5, look=(-1.0, -0.5), eyescale=1.2)
SH.key(RAIN1, "sit_desk", "happy", dur=0.3, turn=-0.5, look=(-1.0, 0.0), smile=0.7, eyes="normal")
SH.key(DING5 + 0.1, "stand", "happy", dur=0.35, ease="back", turn=-0.5, look=(-1.0, 0.0), smile=0.7, eyes="normal")
# punch-out area
HER_PO = PC_X - 700
SH.move(CUT4 - FR, PC_X - 1700, 0.001, walk=False)
SH.key(CUT4 - FR, "stand", "happy", dur=0.0, turn=0.6, look=(1.0, 0.0), smile=0.6, eyes="normal")
SH.move(PUNCH2 + 0.2, HER_PO, HER_ARM - PUNCH2 - 0.2, ease="out")
SH.key(PUNCH2 + 0.1, "stand", "surprised", dur=0.2, turn=0.6, look=(1.0, -0.2), eyescale=1.15)
SH.key(HER_ARM, "stand", "happy", dur=0.3, turn=0.6, look=(1.0, 0.0), smile=0.7, eyes="normal",
       relb=(640, 980), rhand=(700, 1040), rhand_t="open")
SH.key(LINK, "stand", "happy", dur=0.25, turn=0.4, look=(1.0, 0.0), smile=0.7, eyes="normal",
       relb=(650, 960), rhand=(750, 1000), rhand_t="grip")
SH.key(WALK_OUT, "stand", "happy", dur=0.25, turn=-0.5, look=(-1.0, 0.0), smile=0.7, eyes="normal",
       relb=(650, 960), rhand=(750, 1000), rhand_t="grip")
SH.move(WALK_OUT, PC_X - 1270, CUT5 - WALK_OUT, ease="inn")
# sunset bench
HER_B = BENCH_X + 140
SH.move(CUT5 - FR, HER_B, 0.001, walk=False)
SH.key(CUT5 - FR, "sit_cup", "happy", dur=0.0, turn=-0.3, look=(-0.6, 0.0), smile=0.5, eyes="normal")
SH.key(LEAN_IN, "sit_cup", "happy", dur=0.6, turn=-0.3, look=(-0.4, 0.2), smile=0.6, eyes="closed",
       head=(395, 790), neck=(450, 890), tilt=-0.35)
SH.key(PEEL - 0.15, "sit_cup", "neutral", dur=0.25, turn=-0.6, look=(-1.0, -0.4), smile=0.1, eyes="normal",
       head=(430, 760), neck=(480, 880), tilt=-0.15, lelb=(380, 880), lhand=(330, 730), lhand_t="grip")
SH.key(CRUMPLE, "sit_cup", "neutral", dur=0.2, turn=-0.4, look=(-0.4, 0.2), smile=0.0, lid=0.3,
       head=(470, 760), neck=(500, 880), tilt=-0.05, lelb=(440, 960), lhand=(450, 900), lhand_t="fist")
SH.key(FLICK, "sit_cup", "neutral", dur=0.15, ease="snap", turn=0.4, look=(0.8, -0.4), smile=0.1, lid=0.3,
       lelb=(420, 880), lhand=(330, 790), lhand_t="open")
SH.key(FLICK + 0.4, "sit_cup", "happy", dur=0.4, turn=-0.3, look=(-0.6, 0.0), smile=0.6, eyes="normal",
       head=(395, 790), neck=(450, 890), tilt=-0.35)
SH.key(CUT_ASK - FR, "sit_cup", "happy", dur=0.0, turn=0.5, look=(1.0, -0.2), smile=0.6, eyes="normal")
SH.blinks = [5.0, 8.0, 15.2, 19.8, 26.0, 28.6, 33.9, 40.0, 47.0, 51.5, 56.0, 60.0]
SH.done()

def her_visible(t):
    if t < HER_IN0: return False
    if in_street(t): return t < HER_GO1
    if CUT2 - FR <= t < CUT3 - FR: return False
    return True

def draw_her(cr, t):
    if not her_visible(t): return
    p, x = SH.pose_at(t)
    O.draw_mom(cr, t, p, SH.blink(t), s=0.92, hair=HAIR_HER, dress=DRESS_HER, bun=False)
    fx = (p["lfoot"][0] + p["rfoot"][0]) / 2
    def sc(pt): return (fx + (pt[0] - fx) * 0.92, FLOOR_Y + (pt[1] - FLOOR_Y) * 0.92)
    lh, rh = sc(p["lhand"]), sc(p["rhand"])
    if in_street(t):
        folders(cr, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 + 40, n=4, s=0.9)
        if t >= HANDOFF:
            sheet(cr, (lh[0] + rh[0]) / 2 + 4, (lh[1] + rh[1]) / 2 - 75, w=200, h=40, ang=0.02, sid=66021) if False else None
    if in_desks(t):
        if ROSE_HAND <= t < CUP:
            rose(cr, lh[0], lh[1], ang=0.3 if t < SNIFF else -0.5, s=0.7)
        if YES_UP <= t < YES_UP + 2.2 and t < DROP:
            sticky(cr, lh[0] - 10, lh[1] - 120, ["YES"], size=230, fs=86, sid=66031)
    if in_dusk(t):
        if t < CUT_ASK - FR or True:
            coffee(cr, rh[0], rh[1], s=0.9, sid=66095)
        if PEEL <= t < CRUMPLE:
            sticky(cr, lh[0], lh[1] - 40, ["SATURDAY?"], size=200, fs=36, sid=66032, ang=0.2)
        if CRUMPLE <= t < FLICK:
            sk_circ(cr, lh[0], lh[1] - 20, 34, 4, sid=66033, fill=NOTEC)
    L.draw_grips(cr, dict(p, lhand=lh, rhand=rh, lelb=sc(p["lelb"]), relb=sc(p["relb"]), neck=sc(p["neck"]), hip=sc(p["hip"])))

def flick_ball(cr, t):
    if FLICK <= t < FLICK + 0.7:
        u = (t - FLICK) / 0.7
        x0, y0 = HER_B - 250, FLOOR_Y - 760
        x = x0 - 1400 * u; y = y0 - 600 * u + 900 * u * u
        sk_circ(cr, x, y, 30, 4, sid=66034, fill=NOTEC)

# ================================================================ THE BOSS
L.POSES["carry_stack"] = dict(lelb=(430, 660), lhand=(440, 500), relb=(650, 660), rhand=(640, 500), lhand_t="open", rhand_t="open")
L.POSES["stamp_up"] = dict(relb=(650, 700), rhand=(660, 560), rhand_t="grip")
L.POSES["stamp_down"] = dict(relb=(700, 900), rhand=(800, 930), rhand_t="grip")
BO = NPC(PC_X - 760, "stand", "deadpan", s=1.1, turn=0.5, look=(1.0, 0.0), lid=0.45, smile=-0.1)
BO.key(T_HAND + 0.15, "stand", "skeptical", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.5)
BO.key(BOSS_LOOK, "stand", "skeptical", dur=0.3, turn=0.5, look=(0.8, 0.7), lid=0.5, tilt=0.06)
BO.key(STAMP_UP, "stamp_up", "skeptical", dur=0.25, turn=0.5, look=(0.8, 0.6), lid=0.5)
BO.key(STAMP - 0.08, "stamp_down", "skeptical", dur=0.08, ease="snap", turn=0.5, look=(0.8, 0.6), lid=0.5)
BO.key(STAMP + 0.25, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.5,
       relb=(680, 900), rhand=(790, 900), rhand_t="grip")
BO.key(CARD_GOT + 0.1, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.5)
BO.key(BOSS_BROW, "stand", "skeptical", dur=0.25, turn=0.6, look=(1.0, -0.2), lid=0.55, brow=0.3)
# desks: walk 1 (behind them)
BO.move(CUT3 - FR, OF - 1300, 0.001, walk=False)
BO.key(CUT3 - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.3), lid=0.5)
BO.move(BOSS1_0, OF + 1900, BOSS1_1 - BOSS1_0)
BO.key(BOSS1_0 + 0.9, "stand", "skeptical", dur=0.3, turn=0.2, look=(0.0, 0.6), lid=0.55)
BO.key(BOSS1_1 - 0.5, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.5)
# walk 2: stops behind them, takes the shake
BO.move(BOSS2_0 - FR, OF - 1300, 0.001, walk=False)
BO.move(BOSS2_0, DIV_X - 40, BOSS2_AT - BOSS2_0, ease="out")
BO.key(BOSS2_AT, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.6), lid=0.5)
BO.key(SQUINT, "stand", "skeptical", dur=0.3, turn=0.0, look=(-0.6, 0.7), lid=0.7)
BO.key(SQUINT + 0.5, "stand", "skeptical", dur=0.3, turn=0.0, look=(0.6, 0.7), lid=0.7)
BO.key(BOSS_LOOKSHAKE, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.9), lid=0.5)
BO.key(BOSS_TAKE, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.8), lid=0.5,
       relb=(620, 960), rhand=(560, 1040), rhand_t="grip")
BO.key(BOSS_SIP, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.5, mouth="o", open=0.2,
       relb=(640, 900), rhand=(580, 830), rhand_t="grip")
BO.key(BOSS2_GO, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.5,
       relb=(640, 900), rhand=(620, 830), rhand_t="grip")
BO.move(BOSS2_GO, OF + 1900, BOSS2_OUT - BOSS2_GO)
# walk 3: the stack
BO.move(BOSS3_0 - FR, OF - 1100, 0.001, walk=False)
BO.key(BOSS3_0 - FR, "carry_stack", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.5)
BO.move(BOSS3_0, OF - 440, BOSS3_AT - BOSS3_0, ease="out")
BO.key(DROP - 0.1, "carry_stack", "deadpan", dur=0.1, turn=0.0, look=(0.0, 0.7), lid=0.5)
BO.key(DROP + 0.05, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.7), lid=0.5)
BO.key(BOSS3_GO, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.5)
BO.move(BOSS3_GO, OF + 1150, BOSS3_STOP - BOSS3_GO)
BO.key(BOSS3_STOP, "arms_crossed", "smug", dur=0.3, turn=-0.5, look=(-1.0, 0.3), lid=0.4)
BO.key(TORN0 + 0.3, "arms_crossed", "shocked", dur=0.15, turn=-0.5, look=(-1.0, -0.2), eyescale=1.2)
BO.key(TOUP_OFF, "stand", "shocked", dur=0.2, turn=-0.3, look=(-0.6, -0.9), eyescale=1.25,
       lelb=(440, 700), lhand=(470, 560), relb=(640, 700), rhand=(610, 560), lhand_t="open", rhand_t="open")
BO.key(TOUP_ON + 0.1, "stand", "dead_stare", dur=0.3, turn=-0.5, look=(-1.0, 0.0), lid=0.3)
BO.blinks = [10.0, 15.5, 22.9, 33.6, 39.0]
BO.done()

def boss_visible(t):
    if CUT2 - FR <= t < CUT3 - FR: return True
    if in_desks(t):
        if t < BOSS1_0 or BOSS1_1 <= t < BOSS2_0 or BOSS2_OUT <= t < BOSS3_0: return False
        return True
    return False

def toupee_state(t):
    """None = on his head; else (x, y, ang) in world while it flies."""
    if TOUP_OFF <= t < TOUP_ON:
        u = (t - TOUP_OFF)
        ang = u * 9
        cx, cy = OF - 330, D_TOP - 800
        r = 280 + 60 * math.sin(u * 3)
        return (cx + r * math.cos(u * 6.5), cy - 200 * math.sin(u * 2.0) + 120 * math.sin(u * 6.5), ang)
    return None

def draw_boss(cr, t):
    if not boss_visible(t): return
    def extra(c, tt, p):
        hx, hy = p["head"]; R = C.HEAD_R; tn = p.get("turn", 0.0)
        nk, hp = p["neck"], p["hip"]
        # shirt + tie
        sk_poly(c, [(nk[0] - 18, nk[1] + 6), (nk[0] + 18, nk[1] + 6), (nk[0] + 10, nk[1] + 30), (nk[0] - 10, nk[1] + 30)], 3, sid=66600, fill=RED)
        sk_poly(c, [(nk[0] - 10, nk[1] + 30), (nk[0] + 10, nk[1] + 30), (nk[0] + 26, nk[1] + 200), (nk[0], nk[1] + 235), (nk[0] - 26, nk[1] + 200)],
                3, sid=66601, fill=RED)
        # moustache
        c.save(); c.translate(hx + tn * R * 0.3, hy); c.rotate(p.get("tilt", 0.0))
        sk_poly(c, [(-50, 36), (0, 26), (50, 36), (40, 52), (0, 44), (-40, 52)], 3, sid=66602, fill=(0.30, 0.20, 0.12))
        c.restore()
        st = toupee_state(tt)
        backwards = tt >= TOUP_ON
        if st is None:
            c.save(); c.translate(hx, hy); c.rotate(p.get("tilt", 0.0) + (math.pi if backwards else 0) * 0)
            if backwards:
                sk_poly(c, [(R * 0.8, -R * 0.62), (R * 0.2, -R * 1.05), (-R * 0.5, -R * 0.98), (-R * 0.9, -R * 0.55), (-R * 1.15, -R * 0.2)],
                        4, sid=66603, fill=(0.30, 0.20, 0.12))
            else:
                sk_poly(c, [(-R * 0.8, -R * 0.62), (-R * 0.2, -R * 1.05), (R * 0.5, -R * 0.98), (R * 0.9, -R * 0.55), (R * 1.15, -R * 0.2)],
                        4, sid=66603, fill=(0.30, 0.20, 0.12))
            c.restore()
        # carried things
        if BOSS3_0 - FR <= tt < DROP:
            lh, rh = p["lhand"], p["rhand"]
            stack_tps(c, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 + 20, 700 / 1.1, w=300 / 1.1, sid=66110)
        if BOSS_TAKE + 0.1 <= tt < BOSS2_OUT:
            rh = p["rhand"]
            milkshake(c, rh[0], rh[1] + 90, s=0.75 / 1.1, level=lerp(1.0, 0.1, ramp(tt, BOSS_SIP, BOSS_SIP + 0.5)))
        if CUT2 - FR <= tt < CUT3 - FR and STAMP_UP - 0.1 <= tt < CARD_GIVE:
            rh = p["rhand"]
            sk_rect(c, rh[0] - 25, rh[1] - 70, rh[0] + 25, rh[1] - 10, 3, sid=66604, fill=(0.45, 0.30, 0.20))
            sk_rect(c, rh[0] - 50, rh[1] - 10, rh[0] + 50, rh[1] + 20, 3, sid=66605, fill=(0.80, 0.15, 0.18))
        if CARD_GIVE <= tt < CARD_GOT:
            rh = p["rhand"]; time_card(c, rh[0] + 20, rh[1] - 40, s=0.8 / 1.1)
        if CUT2 - FR <= tt < CUT3 - FR and tt >= CARD_GOT:
            # the stamped poster on the boss's clipboard? -> he keeps it, under his arm
            lh = p["lhand"]; poster_hiring(c, lh[0] + 10, lh[1] - 60, s=0.45 / 1.1, ang=0.1, hired=ramp(tt, STAMP, STAMP + 0.12) + 0.01)
    BO.draw(cr, t, extra)
    st = toupee_state(t)
    if st is not None:
        x, y, a = st
        cr.save(); cr.translate(x, y); cr.rotate(a)
        R = C.HEAD_R * 1.1
        sk_poly(cr, [(-R * 0.8, 0.3 * R), (-R * 0.2, -0.13 * R), (R * 0.5, -0.06 * R), (R * 0.9, 0.37 * R), (R * 1.15, 0.72 * R)],
                4, sid=66603, fill=(0.30, 0.20, 0.12))
        cr.restore()

# ================================================================ HIM
def P_(name, **kw): L.POSES[name] = kw
P_("hat_off", relb=(650, 690), rhand=(590, 520), rhand_t="grip")
P_("toss_l", lelb=(400, 760), lhand=(300, 640), lhand_t="open", relb=(640, 900), rhand=(700, 1000))
P_("catch_up", relb=(660, 740), rhand=(720, 600), rhand_t="grip")
P_("offer_r", relb=(690, 900), rhand=(810, 890), rhand_t="grip")
P_("offer_l", lelb=(400, 900), lhand=(270, 880), lhand_t="grip")
P_("hold_poster", relb=(620, 960), rhand=(640, 1010), rhand_t="grip")
P_("rip", relb=(690, 820), rhand=(780, 780), rhand_t="grip")
P_("hold_card", lelb=(450, 960), lhand=(430, 1010), lhand_t="grip")
P_("windup", relb=(690, 860), rhand=(760, 940), rhand_t="fist", lean=0.06)
P_("punch_l", lelb=(400, 820), lhand=(240, 800), lhand_t="fist", lean=-0.08)
P_("punch_r", relb=(700, 790), rhand=(860, 730), rhand_t="fist", lean=0.06)
P_("windup_l", lelb=(390, 860), lhand=(320, 940), lhand_t="fist", lean=-0.06)
P_("sit_desk", **L.POSES["sit_desk"])
P_("sit_wave", **dict(L.POSES["sit_desk"], relb=(650, 900), rhand=(680, 780), rhand_t="open"))
P_("sit_pass", **dict(L.POSES["sit_desk"], relb=(680, 900), rhand=(800, 820), rhand_t="grip"))
P_("sit_note", **dict(L.POSES["sit_desk"], relb=(660, 880), rhand=(700, 760), rhand_t="grip"))
P_("sit_knuck", **dict(L.POSES["sit_desk"], lelb=(460, 1000), lhand=(530, 960), relb=(620, 1000), rhand=(550, 960), lhand_t="fist", rhand_t="fist"))
P_("arm_link", lelb=(430, 980), lhand=(350, 1000), lhand_t="grip")
P_("sit_cup", **L.POSES["sit_cup"])
P_("sit_bench_r", **dict(E63.SIT, relb=(615, 1075), rhand=(600, 1010), rhand_t="grip", lelb=(465, 1075), lhand=(462, 1200)))

S = M.Scene(start_body="stand", start_face="deadpan", x0=AX0 - 540)
S.auto_blinks = True
S.floor = False
S.card("ffiftypeople", "he gets a girlfriend and gets a 9-5 job 👀👀", "0", t0=0.3)
CAM0 = cam(TS - 330, 0.58)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0

def world(cr, t):
    if in_ts(t):
        E64.ts_world(cr, te(t)); E64.snowflakes(cr, te(t), density=0.9)
    elif in_street(t):
        city_world(cr, t, poster=t < RIP, door=smooth(ramp(t, HER_GO0 + 0.3, HER_GO1 - 0.1)) * (1 - smooth(ramp(t, HER_GO1, HER_GO1 + 0.3))) +
                   smooth(ramp(t, RIP + 0.1, RIP + 0.35)))
    elif in_office(t):
        office_world(cr, t)
    else:
        city_world(cr, t, dusk=True, poster=False)
S.background(world)

def seated_dig(t0, hold_pose, dur=1.0, look=(0.4, -0.2), **kw):
    S.set(t0, "sit_desk", "deadpan", dur=0.3, look=(0.35, 0.9), tilt=0.05, **kw)
    def hk(tt, p):
        if t0 + 0.2 <= tt < t0 + dur - 0.05:
            hip = p["hip"]
            POCK = (hip[0] + 60, hip[1] - 30)
            u = ramp(tt, t0 + 0.2, t0 + 0.45)
            dig = ramp(tt, t0 + 0.45, t0 + 0.55) * (1 - ramp(tt, t0 + dur - 0.25, t0 + dur - 0.15))
            p["rhand"] = lerp(p["rhand"], (POCK[0] + 14 * math.sin(tt * 24) * dig, POCK[1] + 6 * math.sin(tt * 31) * dig), u)
        return p
    S.hook(hk)
    S.sfx(t0 + 0.45, "rummage", 0.04, dur=dur - 0.6)
    S.set(t0 + dur - 0.05, hold_pose, "deadpan", dur=0.2, ease="back", look=look, **kw)
    S.sfx(t0 + dur, "pop", 0.06)
    return t0 + dur

def burst_at(t0, getpt, r0=80, r1=150):
    def pr(cr, tt, p, ly):
        if ly == "front" and t0 <= tt < t0 + 0.35:
            x, y = getpt(tt, p)
            L.burst_lines(cr, x, y, (tt - t0) / 0.4, r0=r0, r1=r1, n=10, sid=9)
    S.prop(pr)

# ---------------------------------------------------------------- A: the square
S.read_card(T_READ, react="deadpan", lines=2, dur=1.0, face="deadpan")
S.set(HAT_OFF, "hat_off", "deadpan", dur=0.3, look=(0.0, -0.7), lid=0.35)
S.set(HAT_TOSS - 0.15, "toss_l", "deadpan", dur=0.18, ease="back", turn=-0.5, look=(-1.0, -0.2), lid=0.35)
S.sfx(HAT_TOSS, "whoosh", 0.04); S.sfx(HAT_LAND, "pat", 0.05)
S.set(HAT_LAND + 0.05, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.0), lid=0.35)
S.set(T_LOOKR, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, -0.1), lid=0.3)
S.camera(RUN0, *cam(TS + 500, 0.55), 0.9, "smooth")
S.run_to(RUN0, TS + 1500 - 540, RUN_D)
S.sfx(BUS0 + 0.1, "whoosh", 0.10, dur=1.0); S.sfx(BUS0 + 0.25, "wind", 0.05, dur=0.8)

def hat_prop(cr, t, p, ly):
    if ly != "front" or not in_ts(t): return
    if t < HAT_TOSS:
        if t < HAT_OFF + 0.25:
            E64.draw_hat(cr, p, t)
        else:
            hx, hy = p["rhand"]; draw_hat_world(cr, hx, hy + 30, ang=0.2, s=0.95)
def hat_flight(cr, t, p, ly):
    if ly != "back" or not in_ts(t) or t < HAT_TOSS: return
    fp, fx = E64.FD.pose_at(te(t))
    head = fp["head"]
    dst = (head[0], head[1] - C.HEAD_R * 0.55 - 60)
    if t < HAT_LAND:
        u = ramp(t, HAT_TOSS, HAT_LAND, "linear")
        src = (AX0 + 40, FLOOR_Y - 900)
        x = lerp(src[0], dst[0], u); y = lerp(src[1], dst[1], u) - 380 * math.sin(math.pi * u)
        draw_hat_world(cr, x, y, ang=-6 * u, s=0.95)
S.prop(hat_prop); S.prop(hat_flight)

def ts_others(cr, t, p, ly):
    if ly != "back" or not in_ts(t): return
    E64.land_prop(cr, te(t), p, "back")
    E64.draw_sack_world(cr, te(t))
    E64.draw_kids(cr, te(t))
    E64.draw_friend(cr, te(t))
    if t >= HAT_LAND:
        fp, fx = E64.FD.pose_at(te(t))
        E64.draw_hat(cr, dict(head=(fp["head"][0], fp["head"][1] - 50), tilt=0.1), t)
S.prop(ts_others)

def bus_ov(cr, t):
    if not (BUS0 <= t < BUS1): return
    u = ramp(t, BUS0, BUS1, "linear")
    xl = lerp(L.W + 50, -2650, u)
    top, bot = 110, 1920
    cr.save()
    sk_rect(cr, xl, top, xl + 2600, bot - 120, 8, sid=66700, fill=(0.95, 0.72, 0.18))
    cr.rectangle(xl + 10, top + 60, 2580, 110); cr.set_source_rgb(0.85, 0.25, 0.20); cr.fill()
    for row in range(2):
        for k in range(8):
            wx = xl + 120 + k * 310; wy = top + 240 + row * 560
            sk_rect(cr, wx, wy, wx + 230, wy + 380, 5, sid=66710 + k + row * 8, fill=(0.70, 0.86, 0.96))
    cr.rectangle(xl + 10, bot - 420, 2580, 70); cr.set_source_rgb(0.20, 0.22, 0.26); cr.fill()
    for wx in (xl + 420, xl + 2150):
        cr.arc(wx, bot - 120, 150, 0, 2 * math.pi); cr.set_source_rgb(0.12, 0.12, 0.14); cr.fill()
        cr.arc(wx, bot - 120, 60, 0, 2 * math.pi); cr.set_source_rgb(0.6, 0.6, 0.62); cr.fill()
    draw_text(cr, "CITY BUS", xl + 1300, top + 115, 70, color=(255, 255, 255))
    # speed lines
    for k in range(6):
        yy = top + 200 + k * 260
        cr.move_to(xl + 2620, yy); cr.line_to(xl + 2620 + 500, yy)
    cr.set_source_rgba(0.1, 0.1, 0.12, 0.5); cr.set_line_width(8); cr.stroke()
    cr.restore()

# ---------------------------------------------------------------- B: the street (morning)
HX_ST = ST - 120
CAM_ST = cam(ST + 230, 0.8)
S.cut(CUT1 - FR, cam=CAM_ST, x=ST - 900 - 540)
S.set(CUT1 - FR, "stand", "deadpan", dur=0.0, run=1.0, turn=0.5, look=(1.0, 0.0), lean=0.1)
S.xkeys.append((CUT1, HX_ST - 540, 0.5, "out")); S.x = HX_ST - 540
S.set(CUT1 + 0.35, "stand", "deadpan", dur=0.15, run=0.0, nowalk=1.0, lean=-0.1, turn=0.4, look=(1.0, 0.0))
S.sfx(CUT1 + 0.3, "skid", 0.05, dur=0.35)
S.set(CUT1 + 0.6, "stand", "deadpan", dur=0.3, ease="back", turn=0.3, look=(1.0, -0.4), lid=0.3)
S.set(HER_IN0 + 0.3, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.3)
S.sfx(GUST, "wind", 0.05, dur=0.8)
S.set(GUST + 0.2, "stand", "deadpan", dur=0.25, turn=0.4, look=(0.6, -0.8), lid=0.2)
S.set(CATCH - 0.2, "catch_up", "deadpan", dur=0.2, ease="back", turn=0.3, look=(0.5, -0.8), lid=0.2)
S.sfx(CATCH, "flip", 0.05)
S.set(CATCH + 0.25, "catch_up", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.1), lid=0.3)
S.set(OFFER, "offer_r", "deadpan", dur=0.35, turn=0.6, look=(1.0, -0.15), lid=0.3)
S.sfx(HANDOFF, "tap", 0.02)
S.set(T_SPARK, "stand", "deadpan", dur=0.4, turn=0.6, look=(1.0, -0.15), lid=0.15, eyescale=1.08)
S.set(BOING1, "stand", "deadpan", dur=0.1, ease="snap", turn=0.6, look=(1.0, -0.15), lid=0.1, eyescale=1.1, curl_up=1.0, smile=0.15)
S.sfx(BOING1, "boing", 0.06)
S.set(BOING1 + 0.4, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, -0.15), lid=0.15, smile=0.15)
S.set(T_US1, "stand", "deadpan", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.3, smile=0.15)
S.set(HER_POINT + 0.25, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.3)
S.set(T_POSTER, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.2), lid=0.35)
S.camera(T_POSTER, *cam(ST + 450, 0.8), 0.8, "smooth")
S.walk_to(RIP_WALK, DOOR_X - 380 - 540, 0.35)
S.set(RIP - 0.12, "rip", "deadpan", dur=0.12, ease="snap", turn=0.6, look=(1.0, 0.0), lid=0.35)
S.sfx(RIP, "flip", 0.07)
S.set(RIP + 0.15, "hold_poster", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.35)

def street_prop(cr, t, p, ly):
    if not in_street(t): return
    if ly == "back":
        draw_her(cr, t)
        return
    # the sheet: lifts off her folders, flutters to him, he holds it, hands it back
    if GUST <= t < HANDOFF:
        if t < CATCH:
            q, x = SH.pose_at(GUST)
            src = (x, FLOOR_Y - 590)
            dst = p["rhand"]
            u = ramp(t, GUST, CATCH, "linear")
            sx = lerp(src[0], dst[0], u) + 90 * math.sin(u * 9); sy = lerp(src[1], dst[1] - 60, u) - 260 * math.sin(math.pi * u)
            sheet(cr, sx, sy, w=150, h=190, ang=0.8 * math.sin(u * 11), sid=66025)
        else:
            hx, hy = p["rhand"]; sheet(cr, hx + 10, hy - 70, w=150, h=190, ang=0.05, sid=66025)
    if RIP <= t:
        hx, hy = p["rhand"]
        poster_hiring(cr, hx, hy - 140, s=0.55, ang=0.1)
    E63.draw_tag(cr, p, written=1.0)
S.prop(street_prop)

# ---------------------------------------------------------------- C: the office - hired, punch in
HX_PC = PC_X - 330
S.cut(CUT2 - FR, cam=cam(PC_X - 420, 0.72), x=HX_PC - 540)
S.set(CUT2 - FR, "hold_poster", "deadpan", dur=0.0, turn=-0.5, look=(-1.0, 0.0), lid=0.35, nowalk=0.0)
S.set(T_HAND, "offer_l", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.35)
S.set(STAMP, "offer_l", "deadpan", dur=0.05, ease="snap", turn=-0.6, look=(-1.0, 0.1), lid=0.2, eyescale=1.08)
S.sfx(STAMP, "thud", 0.12); S.shake(STAMP, 0.25, 7)
S.set(STAMP + 0.25, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.35)
S.set(CARD_GOT - 0.1, "hold_card", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, 0.3), lid=0.35)
S.set(T_LOOKPC, "hold_card", "deadpan", dur=0.3, turn=0.5, look=(0.9, -0.4), lid=0.35)
S.set(WIND, "windup", "deadpan", dur=0.25, turn=0.5, look=(0.9, -0.3), lid=0.3,
      lelb=(450, 960), lhand=(430, 1010), lhand_t="grip")
S.set(PUNCH - 0.07, "punch_r", "deadpan", dur=0.07, ease="snap", turn=0.6, look=(1.0, -0.3), lid=0.3)
S.sfx(PUNCH, "clack", 0.10); S.sfx(PUNCH + 0.05, "ding", 0.04); S.shake(PUNCH, 0.25, 9)
S.set(PUNCH + 0.4, "stand", "deadpan", dur=0.3, turn=-0.2, look=(0.0, 0.0), lid=0.35)
S.camera(T_LOOKPC, *cam(PC_X - 200, 0.8), 0.6, "smooth")

def hire_prop(cr, t, p, ly):
    if not (CUT2 - FR <= t < CUT3 - FR): return
    if ly == "back":
        punch_clock(cr, t)
        draw_boss(cr, t)
        return
    if t < STAMP:
        hx, hy = p["lhand"] if t >= T_HAND + 0.1 else p["rhand"]
        poster_hiring(cr, hx - (40 if t >= T_HAND + 0.1 else 0), hy - 140, s=0.55, ang=-0.05 if t >= T_HAND else 0.1,
                      hired=0.0)
    elif t < CARD_GOT:
        hx, hy = p["lhand"]
        poster_hiring(cr, hx - 40, hy - 140, s=0.55, ang=-0.05, hired=ramp(t, STAMP, STAMP + 0.12) + 0.01)
    if CARD_GOT <= t < PUNCH:
        hx, hy = p["lhand"]; time_card(cr, hx, hy - 60, s=0.8)
    if PUNCH <= t < PUNCH + 0.7:
        u = ramp(t, PUNCH, PUNCH + 0.4, "out")
        time_card(cr, PC_X, FLOOR_Y - 970 - 200 * u, s=0.8, stamped=True, ang=0.4 * u)
    E63.draw_tag(cr, p, written=1.0)
S.prop(hire_prop)

# ---------------------------------------------------------------- C2: the desks
CAM_DESK = cam(OF + 300, 0.68, up=-60)
S.cut(CUT3 - FR, cam=CAM_DESK, x=OF - 540)
S.set(CUT3 - FR, "sit_desk", "deadpan", dur=0.0, turn=0.0, look=(-0.3, 0.3), lid=0.35, nowalk=1.0)
S.set(GLANCE + 0.1, "sit_desk", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.3, lean=0.05)
S.set(HIS_WAVE, "sit_wave", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.3, lean=0.05)
S.set(HIS_WAVE + 0.5, "sit_desk", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.3, smile=0.1)
S.set(SNAP1, "sit_desk", "deadpan", dur=0.12, ease="snap", turn=-0.2, look=(-0.6, 0.3), lid=0.35)
S.sfx(SNAP1, "tok", 0.04)
S.set(BOSS1_1 - 0.2, "sit_desk", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35)
# rose
ROSE_DONE = seated_dig(ROSE0, "sit_note", dur=1.0, look=(0.5, -0.5))
burst_at(ROSE_POP, lambda tt, p: (p["rhand"][0], p["rhand"][1] - 80))
S.set(ROSE_PASS, "sit_pass", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.2), lid=0.3, lean=0.06)
S.set(ROSE_HAND + 0.15, "sit_desk", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.3)
S.set(SNIFF + 0.2, "sit_desk", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.25, smile=0.12)
S.camera(ROSE0 - 0.2, *cam(OF + 260, 0.8, up=-120), 0.8, "smooth")
# milkshake
seated_dig(SHAKE0, "sit_note", dur=1.0, look=(0.5, -0.5))
burst_at(SHAKE_POP, lambda tt, p: (p["rhand"][0], p["rhand"][1] - 100))
S.set(SHAKE_SET - 0.15, "sit_pass", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.0), lid=0.35)
S.sfx(SHAKE_SET, "tok", 0.04)
S.set(SIP0, "sit_desk", "deadpan", dur=0.35, turn=0.7, look=(1.0, 0.0), lid=0.3, mouth="o", open=0.2,
      head=(700, 800), neck=(630, 900), tilt=0.2)
S.sfx(SIP0 + 0.3, "slurp", 0.05, dur=1.2)
S.set(FREEZE, "sit_desk", "deadpan", dur=0.15, turn=0.7, look=(-1.0, -0.7), lid=0.1, eyescale=1.12, mouth="o", open=0.2,
      head=(700, 800), neck=(630, 900), tilt=0.2)
S.sfx(FREEZE, "tok", 0.03)
S.set(LEANBACK, "sit_desk", "deadpan", dur=0.7, turn=0.0, look=(-0.6, 0.3), lid=0.35)
S.set(BOSS_SIP + 0.2, "sit_desk", "deadpan", dur=0.3, turn=0.0, look=(0.5, -0.5), lid=0.35)
S.sfx(BOSS_SIP + 0.05, "slurp", 0.05, dur=0.6)
S.set(BOSS2_OUT - 0.5, "sit_desk", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.camera(SHAKE0 + 1.0, *cam(OF + 300, 0.74, up=-80), 1.0, "smooth")
# paper planes
S.camera(PLANES0, *cam(OF + 300, 0.62, up=0), 1.0, "smooth")
# DINNER AT 5?
S.set(NOTE_UP, "sit_note", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.set(NOTE_DOWN - 0.2, "sit_pass", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.set(YES_UP + 0.3, "sit_desk", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.2), lid=0.2, eyescale=1.06)
S.set(BOING2, "sit_desk", "deadpan", dur=0.1, ease="snap", turn=0.6, look=(1.0, -0.2), lid=0.1, eyescale=1.1, curl_up=1.0, smile=0.15)
S.sfx(BOING2, "boing", 0.06)
S.set(T_US2, "sit_desk", "deadpan", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.3, smile=0.15)
S.camera(NOTE_UP - 0.3, *cam(OF + 300, 0.86, up=-160), 0.8, "smooth")
# the stack
S.camera(BOSS3_0, *cam(OF + 250, 0.6, up=60), 0.8, "smooth")
S.sfx(DROP, "thud", 0.22); S.shake(DROP, 0.4, 14)
S.set(DROP + 0.05, "sit_desk", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(-0.4, -0.9), lid=0.0, eyescale=1.15)
S.set(LOOK_STACK, "sit_desk", "deadpan", dur=0.5, turn=-0.3, look=(-0.4, -1.0), lid=0.3, tilt=-0.08)
S.set(LOOK_CLK, "sit_desk", "deadpan", dur=0.35, turn=0.3, look=(0.4, -1.0), lid=0.3)
S.set(LOOK_HER, "sit_desk", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.set(LOOK_US, "sit_desk", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35)
for k in range(int((DING5 - DROP) * 1.0)):
    pass
S.set(KNUCK, "sit_knuck", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.3)
for k in range(3): S.sfx(KNUCK + 0.15 + 0.15 * k, "tok", 0.05)
S.set(TORN0, "sit_desk", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.2), lid=0.05, eyescale=1.1, brow=-0.2)
S.sfx(TORN0, "wind", 0.10, dur=TORN1 - TORN0); S.sfx(TORN0 + 0.1, "whoosh", 0.08, dur=1.2); S.sfx(TORN1 - 1.4, "whoosh", 0.08, dur=1.2)
S.shake(TORN0 + 0.3, TORN1 - TORN0 - 0.3, 6)
S.camera(TORN0 - 0.2, *cam(OF + 180, 0.5, up=200), 0.6, "smooth")
S.set(TORN1, "sit_desk", "deadpan", dur=0.3, turn=0.0, look=(0.0, -0.8), lid=0.3, sweat=0.5)
S.set(RAIN1, "sit_desk", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35, sweat=0.2)
S.sfx(DING5, "ding", 0.06)
S.camera(TORN1, *cam(OF + 300, 0.66, up=-40), 0.6, "smooth")
S.set(DING5 + 0.15, "sit_desk", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.3), lid=0.3)

# typing
def typing_level(t):
    lv = 0.0
    for a, b, k in ((CUT3 - FR, GLANCE, 0.5), (SNAP1, BOSS1_1 - 0.2, 1.0), (LEANBACK + 0.6, BOSS_LOOKSHAKE, 1.0),
                    (BOSS2_OUT - 0.5, PLANES0, 0.5), (PLANES0, PLANES1, 1.0), (TORN0, TORN1, 1.0)):
        if a <= t < b: lv = k
    return lv
def type_speed(t):
    if TORN0 <= t < TORN1: return 60.0
    if PLANES0 <= t < PLANES1: return 14 + 18 * ramp(t, PLANES0, PLANES1 - 1.0)
    if SNAP1 <= t < BOSS1_1: return 16.0
    return 9.0
def typing_hook(t, p):
    if not in_desks(t): return p
    lv = typing_level(t)
    if lv <= 0: return p
    if PLANES0 <= t < PLANES1:
        # one hand types, the other throws a plane now and then
        pass
    sp = type_speed(t)
    hip = p["hip"]
    for side, ph in (("l", 0.0), ("r", math.pi)):
        k = side + "hand"
        base = (OF - 70 if side == "l" else OF + 70, D_TOP - BAND - 22)
        bx = base[0] + (14 if sp > 40 else 6) * math.sin(t * sp * 0.5 + ph)
        by = base[1] - (12 if sp < 40 else 30) * max(0.0, math.sin(t * sp + ph))
        p[k] = lerp(p[k], (bx, by), lv)
        p[k + "_t"] = "mitt"
    if TORN0 <= t < TORN1:
        p["look"] = (0.15 * math.sin(t * 40), 0.3)
    return p
S.hook(typing_hook)
for k in range(int((BOSS1_1 - SNAP1) / 0.12)):
    if k % 2 == 0: S.sfx(SNAP1 + 0.1 + k * 0.12, "clack", 0.015)

def plane_flights(t):
    """list of (x, y, ang, text) for paper planes going back and forth over the divider."""
    out = []
    if not (PLANES0 <= t < PLANES1 + 0.6): return out
    # launch times accelerate
    ts = []; tt = PLANES0 + 0.1; gap = 0.85
    while tt < PLANES1:
        ts.append(tt); tt += gap; gap = max(0.14, gap * 0.8)
    TXT = ["HI", ":)", "?", "LOL", "HI", ":)"]
    for i, t0 in enumerate(ts):
        d = 0.55 if i < 6 else 0.35
        if t0 <= t < t0 + d:
            u = (t - t0) / d
            a, b = (OF + 120, D_TOP - 420), (HER_X - 80, D_TOP - 420)
            if i % 2: a, b = b, a
            x = lerp(a[0], b[0], u); y = lerp(a[1], b[1], u) - 260 * math.sin(math.pi * u)
            ang = (0 if b[0] > a[0] else math.pi) + (-0.5 + u) * (1 if b[0] > a[0] else -1) * 0.8
            out.append((x, y, ang, TXT[i] if i < len(TXT) else None, i))
    return out
for i in range(30):
    pass

def tornado_sheets(cr, t):
    if not (TORN0 <= t < RAIN1): return
    N = 46
    cx = OF - 330
    grow = ramp(t, TORN0, TORN0 + 0.8)
    for i in range(N):
        f = i / N
        if t < TORN1:
            ang = t * (9 + 3 * f) + i * 2.4
            y = D_TOP - 60 - f * 1500 * grow
            r = (60 + 380 * f) * grow
            x = cx + r * math.cos(ang); z = math.sin(ang)
            sheet(cr, x, y, w=120, h=150, ang=ang * 0.7, sid=66800 + i % 9, alpha=0.75 + 0.25 * z)
        else:
            # rain down into the OUT tray
            u = ramp(t, TORN1 + f * 0.25, TORN1 + 0.2 + f * 0.25, "inn")
            if u >= 1: continue
            ang0 = TORN1 * (9 + 3 * f) + i * 2.4
            x0 = cx + (60 + 380 * f) * math.cos(ang0); y0 = D_TOP - 60 - f * 1500
            x = lerp(x0, OF + 165, u); y = lerp(y0, D_TOP - BAND - 30, u)
            sheet(cr, x, y, w=120, h=150, ang=ang0 * 0.7 * (1 - u), sid=66800 + i % 9)
    if t < TORN1:
        # speed lines around the funnel
        for k in range(10):
            a = t * 14 + k * 0.63
            r = 220 + 120 * math.sin(k)
            yy = D_TOP - 300 - k * 120
            cr.arc(cx, yy, r, a, a + 1.2)
            cr.set_source_rgba(0.1, 0.1, 0.12, 0.45); cr.set_line_width(7); cr.stroke()

def stack_h(t):
    if t < DROP: return 0.0
    if t < TORN0 + 0.3: return 700.0
    if t < TORN1: return 700.0 * (1 - ramp(t, TORN0 + 0.3, TORN1 - 0.4))
    return 0.0
def out_h(t):
    if t < TORN1: return 0.0
    return 90 * ramp(t, TORN1, RAIN1) + 2

def desks_prop(cr, t, p, ly):
    if not in_desks(t): return
    if ly == "back":
        draw_boss(cr, t)
        divider(cr)
        monitor_back(cr, HER_X + 520 - 120, 66530)
        draw_her(cr, t)
        her_desk(cr, t)
        # the shake on the divider (between pulls)
        if SHAKE_SET <= t < BOSS_TAKE + 0.1:
            milkshake(cr, DIV_X, DIV_TOP - 20, s=0.75)
        return
    monitor_back(cr, OF - 300, 66540)
    his_desk_front(cr, t)
    # stack + out tray
    h = stack_h(t)
    if h > 0:
        if t < DROP + 0.12:
            k = ramp(t, DROP - 0.05, DROP + 0.12, "inn")
        stack_tps(cr, OF - 340, D_TOP - BAND, h, w=300, sid=66110)
    oh = out_h(t)
    if oh > 2:
        stack_tps(cr, OF + 165, D_TOP - BAND - 10, oh, w=140, sid=66120, label=False)
        if t >= RAIN1:
            cr.save(); cr.translate(OF + 165, D_TOP - BAND - 10 - oh / 2); cr.rotate(-0.2)
            cr.rectangle(-75, -26, 150, 52); cr.set_source_rgba(0.85, 0.12, 0.15, 1.0); cr.set_line_width(6); cr.stroke()
            draw_text(cr, "DONE", 0, 0, 40, color=(215, 35, 40)); cr.restore()
    # things in his hand
    if ROSE_POP <= t < ROSE_HAND:
        hx, hy = p["rhand"]; rose(cr, hx, hy - 10, ang=0.4, s=0.7)
    if SHAKE_POP <= t < SHAKE_SET:
        hx, hy = p["rhand"]; milkshake(cr, hx, hy + 60, s=0.7)
    if NOTE_UP <= t < NOTE_DOWN + 0.4:
        hx, hy = p["rhand"]
        if t < NOTE_DOWN:
            sticky(cr, hx + 20, hy - 210, ["DINNER", "AT 5?"], size=260, fs=58, sid=66035)
        else:
            u = ramp(t, NOTE_DOWN, NOTE_DOWN + 0.4)
            sticky(cr, lerp(hx + 20, DIV_X, u), lerp(hy - 210, DIV_TOP + 130, u), ["DINNER", "AT 5?"], size=lerp(260, 190, u), fs=lerp(58, 42, u), sid=66035, ang=0.05 * u)
    if NOTE_DOWN + 0.4 <= t < DROP:
        sticky(cr, DIV_X, DIV_TOP + 130, ["DINNER", "AT 5?"], size=190, fs=42, sid=66035, ang=0.05)
    for (x, y, a, txt, i) in plane_flights(t):
        plane(cr, x, y, a, s=1.1, sid=66080 + i % 5)
        if txt:
            draw_text(cr, txt, x, y - 70, 40, color=(30, 30, 40))
    tornado_sheets(cr, t)
    # hyper-speed blur on his arms
    if TORN0 + 0.2 <= t < TORN1 - 0.1:
        for side in ("lhand", "rhand"):
            hx, hy = p[side]
            for k in range(4):
                cr.move_to(hx - 50, hy - 40 - 20 * k); cr.line_to(hx + 50, hy - 40 - 20 * k)
            cr.set_source_rgba(0.1, 0.1, 0.12, 0.4); cr.set_line_width(5); cr.stroke()
    E63.draw_tag(cr, p, written=1.0)
    draw_bracelet(cr, p)
S.prop(desks_prop)

def draw_bracelet(cr, p):
    el, hd = p["relb"], p["rhand"]
    x, y = lerp(el, hd, 0.8); ang = math.atan2(hd[1] - el[1], hd[0] - el[0])
    E63.draw_bracelet(cr, x, y, ang=ang + math.pi / 2, s=0.8)

for k in range(int((DING5 - DROP) / 0.5)):
    S.sfx(DROP + 0.6 + k * 0.5, "tick", 0.05)
for k in range(4):
    S.sfx(LOOK_STACK + k * 0.55, "thud", 0.04)
for i, (t0) in enumerate([PLANES0 + 0.1 + sum(0.85 * 0.8 ** j for j in range(n)) for n in range(8)]):
    S.sfx(t0, "whoosh", 0.03, dur=0.3)

# ---------------------------------------------------------------- C3: punch out
HX_PO = PC_X - 330
S.cut(CUT4 - FR, cam=cam(PC_X - 350, 0.66), x=HX_PO - 540)
S.set(CUT4 - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(0.9, -0.3), lid=0.3, nowalk=0.0)
S.set(CUT4 + 0.05, "windup", "deadpan", dur=0.25, turn=0.5, look=(0.9, -0.3), lid=0.3)
S.set(PUNCH2 - 0.07, "punch_r", "deadpan", dur=0.07, ease="snap", turn=0.6, look=(1.0, -0.3), lid=0.3)
S.sfx(PUNCH2, "clack", 0.12); S.sfx(PUNCH2 + 0.05, "spring", 0.07); S.shake(PUNCH2, 0.35, 12)
S.sfx(PUNCH2 + 0.85, "thud", 0.08)
S.set(PUNCH2 + 0.35, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.2), lid=0.3)
S.set(HER_ARM - 0.1, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.3)
S.set(LINK - 0.15, "arm_link", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, 0.0), lid=0.2, smile=0.15)
S.camera(PUNCH2 + 0.3, *cam(PC_X - 600, 0.66), 0.8, "smooth")
S.set(WALK_OUT, "arm_link", "deadpan", dur=0.2, turn=-0.5, look=(-1.0, 0.0), lid=0.3, smile=0.15)
S.xkeys.append((WALK_OUT, PC_X - 900 - 540, CUT5 - WALK_OUT, "inn")); S.x = PC_X - 900 - 540

def po_prop(cr, t, p, ly):
    if not (CUT4 - FR <= t < CUT5 - FR): return
    if ly == "back":
        punch_clock(cr, t)
        draw_her(cr, t)
        return
    E63.draw_tag(cr, p, written=1.0)
    draw_bracelet(cr, p)
S.prop(po_prop)

# ---------------------------------------------------------------- D: sunset bench
HX_B = BENCH_X - 150
S.cut(CUT5 - FR, cam=cam(BENCH_X, 0.78, up=-80), x=HX_B - 540)
S.set(CUT5 - FR, "sit_bench_r", "deadpan", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.35, nowalk=1.0)
S.set(LEAN_IN + 0.3, "sit_bench_r", "deadpan", dur=0.4, turn=0.4, look=(0.8, 0.4), lid=0.35)
S.set(T_SMILE2, "sit_bench_r", "happy", dur=0.6, turn=0.0, look=(0.0, 0.0), lid=0.2, smile=0.45, eyes="normal")
S.set(STICKY0 + 0.1, "sit_bench_r", "deadpan", dur=0.3, turn=0.0, look=(0.0, -0.9), lid=0.3, smile=0.3)
S.sfx(STICKY_ON, "pat", 0.04)
S.set(STICKY_ON + 0.05, "sit_bench_r", "deadpan", dur=0.15, turn=0.0, look=(0.0, 0.0), lid=0.35, smile=0.0)
S.set(FLICK + 0.1, "sit_bench_r", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.3, smile=0.2)
S.set(T_US3, "sit_bench_r", "happy", dur=0.4, turn=0.0, look=(0.0, 0.0), lid=0.2, smile=0.4, eyes="normal")
S.sfx(CRUMPLE, "flip", 0.04); S.sfx(FLICK, "whoosh", 0.03)

def dusk_prop(cr, t, p, ly):
    if not in_dusk(t): return
    if ly == "back":
        draw_her(cr, t)
        flick_ball(cr, t)
        return
    if t < CUT_ASK - FR:
        hx, hy = p["rhand"]; coffee(cr, hx, hy, s=0.9)
        # the sticky: floats down from the tower, onto his forehead
        if STICKY0 <= t < PEEL:
            hx, hy = p["head"]
            if t < STICKY_ON:
                u = ramp(t, STICKY0, STICKY_ON, "linear")
                x = hx + 140 * math.sin(u * 8) * (1 - u); y = lerp(hy - 1200, hy - 40, u)
                sticky(cr, x, y, ["SATURDAY?"], size=220, fs=40, sid=66032, ang=0.4 * math.sin(u * 9))
            else:
                sticky(cr, hx, hy - 30, ["SATURDAY?"], size=220, fs=40, sid=66032, ang=-0.05)
    E63.draw_tag(cr, p, written=1.0)
    draw_bracelet(cr, p)
S.prop(dusk_prop)

# ---------------------------------------------------------------- the ask (sunset sidewalk)
AX = ST + 140
S.cut(CUT_ASK - FR, cam=cam(ST - 110, 0.8), x=AX - 540)
S.set(CUT_ASK - FR, "stand", "deadpan", dur=0.0, nowalk=0.0, smile=0.2)
S.x = AX - 540
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False, keep=dict(smile=0.15))
S.camera(T_ASK + 6.9, *cam(ST - 60, 0.88), 2.0)

S.overlays.insert(0, bus_ov)
S.blink(1.3, 5.2, 9.9, 15.0, 19.0, 27.0, 36.5, 42.0, 49.0, 55.0)
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build(T_END)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day066.mp4", T_END)

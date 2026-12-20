"""Day 59: TikTok @parrothaircut: "He gets a job". See BEATS.md.
THE STEPS (day 58): he reads the card, runs out right. CUT: the OFFICE. A boss chair spins round: the pigeon (tiny tie) took the
elevator again. It pecks his application: HIRED. His cubicle: he pulls a stamp from his hip, stamps one paper; the tube pours a
paper tower bigger than him; he stamps faster and faster while the clock spins 9 -> 5; the last stamp lands on 5:00 (DING).
A sticky note: SATURDAY? He slumps on the OUT tower, it wobbles and buries him. His head pops out of the paper mountain; the
pigeon lands and drops SUNDAY?. The ask beside the mountain.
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
_spec = importlib.util.spec_from_file_location("ep058_episode", os.path.join(HERE, "..", "ep058", "episode.py"))
E58 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E58)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E58.cam
shift = E58.shift
TF58 = E58.T_END
SX, SR, RS = E58.SX, E58.SR, E58.RS
AX58 = SX - 230                       # where day 58 left him (bottom of the steps)

# ================================================================ places
OX = 430000000.0                      # THE OFFICE
IV_X = OX - 2000                      # interview corner: where he stops
DESK_IV = IV_X + 560                  # the boss desk (front-on)
CHAIR_X = DESK_IV + 60
COPIER_X = IV_X - 700
CUB_X = OX + 3000                     # his cubicle: his body centre
D_TOP = FLOOR_Y - 300                 # desk top line (front edge)
BAND = 44                             # desk surface depth
PAPER_Y = D_TOP - 18                  # where a sheet lies on the desk
IN_X = CUB_X - 330
OUT_X = CUB_X + 330
SH_X = CUB_X + 70                     # the sheet being stamped
TUBE_Y = -520                         # the tube mouth
CLOCK = (CUB_X + 20, 330)
POSTER = (CUB_X - 540, 300)
ASK_X = CUB_X + 1150

# ================================================================ timeline
T_READ = 0.3
T_TURN = 1.9; RUN0 = 2.1; RUN_D = 1.15
CUT_IV = 3.3; SKID_D = 0.7
T_CHAIR = 4.2; SPIN0 = 4.5; SPIN1 = 5.3
T_LOOKPG = 5.7; T_LOOKUS = 6.2
T_HOP = 6.7; T_PECK = 7.1
T_LOOKH = 7.6; T_US2 = 8.1
CUT_CUB = 8.6
T_PULL = 9.2
T_DUMP = 12.9; POUR0 = 13.8; POUR1 = 20.0
T_FAST0 = 14.3
T_TICK0 = 28.0; T_FIVE = 30.0
T_NOTE = 31.2; T_NOTE1 = 32.1
CUT_INS1 = 32.5; CUT_BACK1 = 33.9
T_SLUMP = 34.0; WOB0 = 34.8; T_FALL = 36.6; T_BURST = 36.9
CUT_MTN = 37.7; T_HEAD = 38.8
T_PGIN = 40.2; T_PGLAND = 41.0; T_DROP = 41.3
CUT_INS2 = 41.8; CUT_BACK2 = 43.0
CUT_ASK = 43.8
T_ASK = CUT_ASK + 0.15; ASK_HOLD = 10.5
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    if t < CUT_IV - FR: return "steps"
    if t < CUT_CUB - FR: return "iv"
    return "cub"

# ================================================================ the stamping schedule
STAMPS = [11.9]
_t, _k = T_FAST0, 0
while True:
    dt = max(0.085, 0.72 * 0.90 ** _k)
    if _t + dt > T_FIVE - 0.25: break
    _t += dt; _k += 1; STAMPS.append(_t)
STAMPS.append(T_FIVE)
N_ST = len(STAMPS)

def n_stamped(t):
    n = 0
    for s in STAMPS:
        if s <= t: n += 1
    return n

def hand_lift(t):
    """0 = stamp down on the sheet, 1 = full lift. Before the first stamp: raised."""
    if t < STAMPS[0] - 0.45: return 1.0
    if t < STAMPS[0]: return 1.0 - smooth(ramp(t, STAMPS[0] - 0.45, STAMPS[0]))
    for i in range(N_ST - 1):
        a, b = STAMPS[i], STAMPS[i + 1]
        if a <= t < b:
            g = b - a
            if i == 0:   # the slow first one: lift and hold up, then come down at the next
                u = ramp(t, a + 0.15, a + 0.6)
                return smooth(u) * (1 - smooth(ramp(t, b - 0.45, b)))
            u = (t - a) / g
            return math.sin(math.pi * u) ** 0.8 * min(1.0, 0.35 + g / 0.6)
    return 0.0 if t < STAMPS[-1] + 0.35 else 0.0

# ================================================================ clock
def clock_time(t):
    """(hour, minute, second)."""
    if t < POUR0: return 9.0, 0.0, 0.0
    if t < T_TICK0:
        u = ramp(t, POUR0, T_TICK0, "linear")
        m = (7 * 60 + 58) * (u ** 1.6)
        return 9 + m // 60, m % 60, 0.0
    if t < T_FIVE:
        s = 120 * ramp(t, T_TICK0, T_FIVE, "linear")
        s = math.floor(s / 4) * 4 if t < T_FIVE - 1.2 else math.floor(s)
        return 16.0, 58 + s // 60, s % 60
    m = 1.0 if t > CUT_MTN else 0.0
    return 17.0, m, 0.0

# ================================================================ piles
IN_MAX = (PAPER_Y + 10) - (TUBE_Y + 30)
def in_h(t):
    if t < T_DUMP: return 0.0 if t >= STAMPS[0] else 14.0
    if t < POUR0: return 70.0
    if t < POUR1:
        return 70 + (IN_MAX - 70) * smooth(ramp(t, POUR0, POUR1))
    if t < T_FIVE:
        u = ramp(t, POUR1, T_FIVE - 0.05, "linear")
        return max(0.0, IN_MAX * (1 - u) ** 1.25)
    return 0.0
OUT_MAX = 1060.0
def out_h(t):
    n = n_stamped(t)
    return min(OUT_MAX, 10 + OUT_MAX * (n / N_ST) ** 0.9) if n else 0.0

def out_ang(t):
    """the OUT tower's tilt (rad, + = leans right/away, - = toward him)."""
    if t < T_SLUMP + 0.5: return 0.0
    if t < T_FALL:
        k = ramp(t, WOB0, T_FALL) ** 1.4
        return (0.015 + 0.10 * k) * math.sin((t - WOB0) * 2 * math.pi * (1.1 + 0.9 * k))
    return -0.9 * smooth(ramp(t, T_FALL, T_BURST))

# ================================================================ colours
WALL = (0.93, 0.90, 0.82); WALL_D = (0.84, 0.80, 0.72)
CARPET = (0.58, 0.60, 0.64)
PANEL = (0.62, 0.68, 0.76); PANEL_D = (0.50, 0.56, 0.64)
DESKC = (0.80, 0.72, 0.58); DESK_D = (0.66, 0.58, 0.45)
PAPERC = (0.99, 0.99, 0.97)
NOTEC = (1.0, 0.92, 0.35)
RED = (0.85, 0.18, 0.18)

# ================================================================ drawers
def pigeon(cr, x, y, s=1.2, facing=1, flap=None, bob=0.0, sid=97000, tie=True):
    E58.pigeon(cr, x, y, s=s, facing=facing, flap=flap, bob=bob, sid=sid)
    if tie:
        cr.save(); cr.translate(x, y); cr.scale(s * facing, s)
        sk_poly(cr, [(36, -104), (50, -104), (46, -92), (40, -92)], 2, sid=sid + 40, fill=RED, amp=0.05)
        sk_poly(cr, [(40, -92), (46, -92), (52, -58), (43, -48), (35, -58)], 2, sid=sid + 41, fill=RED, amp=0.05)
        cr.restore()

def sheet_stack(cr, x, ybot, h, w=230, sid=0, ang=0.0, piv=None):
    if h < 2: return
    cr.save()
    if ang:
        px, py = piv if piv else (x, ybot)
        cr.translate(px, py); cr.rotate(ang); cr.translate(-px, -py)
    rr = random.Random(sid)
    sk_rect(cr, x - w / 2, ybot - h, x + w / 2, ybot, 5, sid=sid, fill=PAPERC)
    y = ybot - 14
    while y > ybot - h + 4:
        dx = rr.uniform(-6, 6)
        cr.move_to(x - w / 2 + 4 + dx, y); cr.line_to(x + w / 2 - 4 + dx, y)
        y -= 14
    cr.set_source_rgba(0.72, 0.72, 0.75, 1.0); cr.set_line_width(2); cr.stroke()
    cr.restore()

def sheet(cr, x, y, w=150, h=200, ang=0.0, sid=0, mark=None, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -w / 2, -h / 2, w / 2, h / 2, 4, sid=sid, fill=PAPERC, alpha=alpha)
    for k in range(4):
        yy = -h / 2 + 30 + k * (h - 50) / 4
        cr.move_to(-w / 2 + 18, yy); cr.line_to(w / 2 - 18 - 20 * (k % 2), yy)
    cr.set_source_rgba(0.65, 0.65, 0.7, alpha); cr.set_line_width(3); cr.stroke()
    cr.restore()

def sticky(cr, x, y, text, size=200, ang=0.0, sid=0, fs=40):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -size / 2, -size / 2, size / 2, size / 2, 4, sid=sid, fill=NOTEC)
    cr.rectangle(-size / 2, -size / 2, size, 26); cr.set_source_rgba(0.95, 0.80, 0.20, 1.0); cr.fill()
    draw_text(cr, text, 0, 10, fs, color=(30, 30, 40))
    cr.restore()

def clock(cr, t):
    h, m, s = clock_time(t)
    x, y = CLOCK
    O.draw_wall_clock(cr, x, y, hour=h, minute=m, sid=97100)
    if T_TICK0 - 0.5 <= t < CUT_INS1:
        a = s * math.pi / 30
        sketch_line(cr, [(x - 20 * math.sin(a), y + 20 * math.cos(a)), (x + 92 * math.sin(a), y - 92 * math.cos(a))], 4,
                    sid=97130, amp=0.05, color=RED)
    # fast hands: blur
    if POUR0 + 3 < t < T_TICK0 - 0.3:
        k = ramp(t, POUR0 + 3, POUR0 + 6) * (1 - ramp(t, T_TICK0 - 1.2, T_TICK0 - 0.3))
        cr.arc(x, y, 80, 0, 2 * math.pi); cr.set_source_rgba(0.1, 0.1, 0.12, 0.12 * k); cr.fill()

def poster(cr):
    cr.save(); cr.translate(*POSTER); cr.scale(0.72, 0.72); cr.translate(-POSTER[0], -POSTER[1])
    x, y = POSTER
    sk_rect(cr, x - 170, y - 230, x + 170, y + 230, 6, sid=97200, fill=(0.55, 0.75, 0.92))
    sk_rect(cr, x - 150, y - 210, x + 150, y + 130, 4, sid=97201, fill=(0.70, 0.86, 0.97))
    # the branch + a kitten hanging on with both paws
    sketch_line(cr, [(x - 150, y - 150), (x - 20, y - 140), (x + 150, y - 158)], 14, sid=97202, amp=0.2, color=(0.45, 0.30, 0.18))
    for d in (-1, 1):
        sketch_line(cr, [(x + 26 * d, y - 60), (x + 34 * d, y - 140)], 14, sid=97203 + (d > 0), amp=0.1, color=(0.98, 0.70, 0.35))
        sk_circ(cr, x + 34 * d, y - 142, 13, 3, sid=97205 + (d > 0), fill=(0.98, 0.70, 0.35))
    sk_ell(cr, x, y + 30, 45, 70, 4, sid=97207, fill=(0.98, 0.70, 0.35))
    sk_circ(cr, x, y - 50, 48, 4, sid=97208, fill=(0.98, 0.70, 0.35))
    for d in (-1, 1):
        sk_poly(cr, [(x + 18 * d, y - 88), (x + 40 * d, y - 112), (x + 42 * d, y - 76)], 3, sid=97209 + (d > 0), fill=(0.98, 0.70, 0.35), amp=0.1)
        sk_circ(cr, x + 17 * d, y - 54, 8, 2, sid=97211 + (d > 0), fill=INKC)
    sketch_line(cr, [(x - 6, y - 34), (x, y - 30), (x + 6, y - 34)], 3, sid=97213, amp=0.05)
    draw_text(cr, "HANG IN", x, y + 165, 44, color=(30, 30, 60))
    draw_text(cr, "THERE", x, y + 210, 44, color=(30, 30, 60))
    cr.restore()

def office_room(cr, vx0, vy0, vx1, vy1):
    cr.rectangle(vx0 - 20, vy0 - 20, vx1 - vx0 + 40, FLOOR_Y - vy0 + 20); cr.set_source_rgb(*WALL); cr.fill()
    # ceiling strip lights
    for k in range(int((vx0 - OX) // 900) - 1, int((vx1 - OX) // 900) + 2):
        x = OX + 900 * k
        sk_rect(cr, x - 260, -1300, x + 260, -1250, 4, sid=97300 + k % 17, fill=(1.0, 1.0, 0.95))
    cr.rectangle(vx0 - 20, -1250, vx1 - vx0 + 40, 6); cr.set_source_rgb(*WALL_D); cr.fill()
    # skirting + carpet
    cr.rectangle(vx0 - 20, FLOOR_Y - 40, vx1 - vx0 + 40, 40); cr.set_source_rgb(*WALL_D); cr.fill()
    cr.rectangle(vx0 - 20, FLOOR_Y, vx1 - vx0 + 40, vy1 - FLOOR_Y + 40); cr.set_source_rgb(*CARPET); cr.fill()
    rr = random.Random(int(vx0) % 1000)
    for k in range(int((vx0 - OX) // 90), int((vx1 - OX) // 90) + 2):
        x = OX + 90 * k
        cr.rectangle(x, FLOOR_Y + 30 + 40 * (k % 4), 6, 4)
    cr.set_source_rgba(0.48, 0.50, 0.54, 1.0); cr.fill()
    sketch_line(cr, [(vx0 - 20, FLOOR_Y), (vx1 + 20, FLOOR_Y)], 6, sid=97320, amp=0.2)

def copier(cr, t):
    x = COPIER_X
    sk_rect(cr, x - 230, FLOOR_Y - 640, x + 230, FLOOR_Y, 6, sid=97400, fill=(0.88, 0.88, 0.86))
    sk_rect(cr, x - 250, FLOOR_Y - 700, x + 250, FLOOR_Y - 630, 5, sid=97401, fill=(0.78, 0.78, 0.76))
    for k in range(3):
        sketch_line(cr, [(x - 190, FLOOR_Y - 470 + 140 * k), (x + 190, FLOOR_Y - 470 + 140 * k)], 4, sid=97402 + k, amp=0.1)
    sk_rect(cr, x - 170, FLOOR_Y - 600, x + 170, FLOOR_Y - 510, 4, sid=97410, fill=(0.18, 0.22, 0.20))
    on = int(t * 2.2) % 2 == 0
    if on: draw_text(cr, "PC LOAD LETTER", x, FLOOR_Y - 555, 36, color=(150, 255, 150))
    sk_circ(cr, x + 200, FLOOR_Y - 555, 14, 3, sid=97411, fill=(1.0, 0.3, 0.2) if on else (0.5, 0.2, 0.2))

def boss_chair(cr, t, pg_on_chair):
    a = math.pi * smooth(ramp(t, SPIN0, SPIN1)) if t >= SPIN0 else 0.0
    w = abs(math.cos(a))
    x = CHAIR_X; seat = FLOOR_Y - 420
    # base + wheels (don't spin)
    sketch_line(cr, [(x, seat + 30), (x, FLOOR_Y - 60)], 16, sid=97500, amp=0.1, color=(0.2, 0.2, 0.22))
    for d in (-1, 0, 1):
        sketch_line(cr, [(x, FLOOR_Y - 60), (x + 150 * d, FLOOR_Y - 26)], 12, sid=97501 + d, amp=0.1, color=(0.2, 0.2, 0.22))
        sk_circ(cr, x + 150 * d, FLOOR_Y - 18, 18, 3, sid=97505 + d, fill=(0.15, 0.15, 0.17))
    cr.save(); cr.translate(x, 0); cr.scale(max(0.06, w), 1)
    if a < math.pi / 2:
        sk_rect(cr, -230, seat - 640, 230, seat + 40, 7, sid=97510, fill=(0.14, 0.14, 0.16))
        for k in range(4):
            cr.move_to(-180, seat - 520 + 150 * k); cr.line_to(180, seat - 520 + 150 * k)
        cr.set_source_rgba(0.28, 0.28, 0.32, 1.0); cr.set_line_width(5); cr.stroke()
    else:
        sk_rect(cr, -230, seat - 640, 230, seat - 20, 7, sid=97511, fill=(0.20, 0.20, 0.23))
        sk_rect(cr, -190, seat - 600, 190, seat - 40, 5, sid=97512, fill=(0.28, 0.28, 0.32))
        sk_rect(cr, -250, seat - 30, 250, seat + 40, 6, sid=97513, fill=(0.16, 0.16, 0.18))
        for d in (-1, 1):
            sk_rect(cr, d * 250 - 30, seat - 200, d * 250 + 30, seat - 10, 5, sid=97514 + (d > 0), fill=(0.16, 0.16, 0.18))
    cr.restore()
    if pg_on_chair and a >= math.pi / 2:
        cr.save(); cr.translate(x, 0); cr.scale(w, 1); cr.translate(-x, 0)
        pigeon(cr, x - 20, seat - 30, s=1.3, facing=-1, bob=4 * math.sin(t * 4))
        cr.restore()

def boss_desk(cr, t):
    x = DESK_IV
    sk_rect(cr, x - 380, D_TOP - BAND, x + 380, D_TOP, 5, sid=97600, fill=DESKC)
    sk_rect(cr, x - 380, D_TOP, x + 380, FLOOR_Y - 10, 6, sid=97601, fill=DESK_D)
    sk_rect(cr, x - 160, D_TOP + 60, x + 160, D_TOP + 150, 4, sid=97602, fill=(0.95, 0.85, 0.45))
    draw_text(cr, "THE BOSS", x, D_TOP + 108, 44, color=(60, 40, 20))
    # his application, upright in a holder
    ax, ay = x - 240, D_TOP - BAND / 2
    sk_rect(cr, ax - 150, ay - 340, ax + 150, ay, 5, sid=97610, fill=PAPERC)
    draw_text(cr, "APPLICATION", ax, ay - 290, 30, color=(40, 40, 50))
    for k in range(5):
        cr.move_to(ax - 95, ay - 240 + 40 * k); cr.line_to(ax + 95 - 30 * (k % 2), ay - 240 + 40 * k)
    cr.set_source_rgba(0.6, 0.6, 0.65, 1.0); cr.set_line_width(3); cr.stroke()
    sk_rect(cr, ax - 140, ay - 50, ax + 140, ay + 4, 4, sid=97611, fill=(0.35, 0.35, 0.38))
    if t >= T_PECK:
        k = ramp(t, T_PECK, T_PECK + 0.12)
        sc = (1.6 - 0.6 * k) * 0.95
        cr.save(); cr.translate(ax, ay - 170); cr.rotate(-0.25); cr.scale(sc, sc)
        cr.rectangle(-115, -45, 230, 90); cr.set_source_rgba(*RED, 1.0); cr.set_line_width(9); cr.stroke()
        draw_text(cr, "HIRED", 0, 0, 74, color=(215, 45, 45))
        cr.restore()

def pigeon_iv(t):
    """(x, y, facing, flap, bob) for the pigeon after it leaves the chair (interview)."""
    if t < T_HOP: return None
    ax = DESK_IV - 240 + 150
    x0, y0 = CHAIR_X - 20, FLOOR_Y - 450
    x1, y1 = DESK_IV + 40, D_TOP - BAND / 2
    u = ramp(t, T_HOP, T_HOP + 0.35, "linear")
    x = lerp(x0, x1, u); y = lerp(y0, y1, u) - 160 * math.sin(math.pi * u)
    fl = math.sin(t * 30) if u < 1 else None
    bob = 0.0
    if T_PECK - 0.15 <= t < T_PECK + 0.25:
        bob = 40 * math.sin(math.pi * ramp(t, T_PECK - 0.15, T_PECK + 0.25))
    return (x, y, -1, fl, bob)

def cubicle(cr, t, show_desk_back=True):
    x = CUB_X
    # partition walls behind him
    sk_rect(cr, x - 1100, FLOOR_Y - 900, x + 1100, FLOOR_Y, 6, sid=97700, fill=PANEL)
    for k in range(-3, 4):
        cr.move_to(x + 320 * k, FLOOR_Y - 880); cr.line_to(x + 320 * k, FLOOR_Y - 20)
    cr.set_source_rgba(*PANEL_D, 1.0); cr.set_line_width(4); cr.stroke()
    sk_rect(cr, x - 1110, FLOOR_Y - 930, x + 1110, FLOOR_Y - 890, 5, sid=97701, fill=(0.45, 0.48, 0.55))
    # the tube from the ceiling
    tx = IN_X
    sk_rect(cr, tx - 70, -1300, tx + 70, TUBE_Y, 6, sid=97710, fill=(0.80, 0.90, 0.95), alpha=0.9)
    sk_rect(cr, tx - 95, TUBE_Y - 40, tx + 95, TUBE_Y + 10, 5, sid=97711, fill=(0.55, 0.58, 0.62))

def desk_front(cr, t):
    x = CUB_X
    sk_rect(cr, x - 560, D_TOP - BAND, x + 560, D_TOP, 5, sid=97800, fill=DESKC)
    sk_rect(cr, x - 560, D_TOP, x + 560, FLOOR_Y - 8, 6, sid=97801, fill=DESK_D)
    sk_rect(cr, x - 190, D_TOP + 70, x + 190, D_TOP + 170, 4, sid=97802, fill=(0.95, 0.85, 0.45))
    draw_text(cr, "NEW GUY", x, D_TOP + 122, 56, color=(60, 40, 20))
    # trays
    for tx_, lab in ((IN_X, "IN"), (OUT_X, "OUT")):
        sk_rect(cr, tx_ - 140, PAPER_Y - 6, tx_ + 140, PAPER_Y + 22, 4, sid=97810 + (tx_ > x), fill=(0.30, 0.30, 0.34))
        draw_text(cr, lab, tx_, PAPER_Y + 70, 34, color=(250, 245, 230))

def falling_sheets(cr, t, x, y_top, y_bot, rate=6.0, n=6, sid=0, alpha=1.0):
    """a stream of sheets falling from y_top to y_bot."""
    d = y_bot - y_top
    if d < 40: return
    for k in range(n):
        ph = (t * rate / n + k / n) % 1.0
        y = y_top + d * ph
        rr = random.Random(sid + k)
        xx = x + 40 * math.sin(t * 6 + k * 2) * ph + rr.uniform(-30, 30)
        sheet(cr, xx, y, 130, 30 + 30 * abs(math.sin(t * 9 + k)), ang=0.4 * math.sin(t * 7 + k), sid=sid + k, alpha=alpha)

def mountain_pts():
    x = CUB_X
    pts = []
    for k in range(41):
        u = k / 40
        xx = x - 1150 + 2300 * u
        y = FLOOR_Y - 20 - 760 * math.sin(math.pi * u) ** 0.8 - 25 * math.sin(k * 2.7)
        pts.append((xx, y))
    return pts

def mountain_y(xx):
    pts = mountain_pts()
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        if a <= xx <= b: return lerp(ya, yb, (xx - a) / (b - a))
    return FLOOR_Y

def paper_mountain(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 20, FLOOR_Y, vx1 - vx0 + 40, vy1 - FLOOR_Y + 40); cr.set_source_rgb(*CARPET); cr.fill()
    pts = mountain_pts()
    cr.move_to(pts[0][0], FLOOR_Y + 30)
    for p in pts: cr.line_to(*p)
    cr.line_to(pts[-1][0], FLOOR_Y + 30); cr.close_path()
    cr.set_source_rgb(*PAPERC); cr.fill()
    rr = random.Random(77)
    for k in range(70):
        u = rr.random(); xx = CUB_X - 1100 + 2200 * u
        top = mountain_y(xx)
        y = rr.uniform(top + 30, FLOOR_Y)
        sheet(cr, xx, y, 120, 60, ang=rr.uniform(-0.6, 0.6), sid=97900 + k)
    sketch_line(cr, pts, 6, sid=97990, amp=0.3)

# ================================================================ world
def world(cr, t):
    m = mode(t)
    if m == "steps":
        E58.steps_world(cr, TF58)
        return
    vx0, vy0, vx1, vy1 = O._visible(cr)
    office_room(cr, vx0, vy0, vx1, vy1)
    if m == "iv":
        copier(cr, t)
    else:
        clock(cr, t)
        poster(cr)
        cubicle(cr, t)

# ================================================================ props
FLY = []
def _init_fly():
    rr = random.Random(5)
    for k in range(70):
        FLY.append((rr.uniform(-1, 1), rr.uniform(0, 1), rr.uniform(-1700, 1700), rr.uniform(-2600, -600), rr.uniform(-4, 4), k))
_init_fly()

def props_main(cr, t, p, ly):
    m = mode(t)
    if m == "steps": return
    if m == "iv":
        if ly != "back": return
        boss_chair(cr, t, pg_on_chair=t < T_HOP)
        boss_desk(cr, t)
        st = pigeon_iv(t)
        if st:
            x, y, f, fl, bob = st
            pigeon(cr, x, y, s=1.3, facing=f, flap=fl, bob=bob)
        if CUT_IV <= t < CUT_IV + SKID_D + 0.4:
            q = ramp(t, CUT_IV, CUT_IV + SKID_D + 0.4)
            for j in range(3):
                O.draw_smoke_puff(cr, p["lfoot"][0] - 120 - 90 * j, FLOOR_Y - 30 - 40 * q, 30 + 40 * q, alpha=0.6 * (1 - q))
        if T_PECK <= t < T_PECK + 0.4:
            q = ramp(t, T_PECK, T_PECK + 0.4)
            L.burst_lines(cr, DESK_IV - 240, D_TOP - 200, q, r0=150, r1=260, n=10, sid=11)
        return
    buried = t >= CUT_MTN - FR
    if ly == "back":
        if not buried:
            # the IN pile + the pour
            h = in_h(t)
            if t < STAMPS[0] + 0.2 and t < T_DUMP:
                sheet_stack(cr, IN_X, PAPER_Y, 14, sid=98000)
            else:
                sheet_stack(cr, IN_X, PAPER_Y, h, sid=98000)
            if POUR0 <= t < POUR1 + 0.3:
                top = PAPER_Y - h
                falling_sheets(cr, t, IN_X, TUBE_Y + 20, top, rate=14, n=7, sid=98100,
                               alpha=1.0 - ramp(t, POUR1, POUR1 + 0.3))
            if T_DUMP <= t < POUR0:
                u = ramp(t, T_DUMP - 0.35, T_DUMP, "linear")
                if t < T_DUMP + 0.02: pass
            if T_DUMP - 0.35 <= t < T_DUMP:
                u = ramp(t, T_DUMP - 0.35, T_DUMP, "linear")
                sheet_stack(cr, IN_X, lerp(TUBE_Y + 70, PAPER_Y, u * u), 70, sid=98000)
        return
    # ---------------- front layer
    if not buried:
        desk_front(cr, t)
        # the OUT tower
        ho = out_h(t)
        if t < T_BURST:
            sheet_stack(cr, OUT_X, PAPER_Y, ho, sid=98200, ang=out_ang(t),
                        piv=(OUT_X - 115 if out_ang(t) < 0 else OUT_X + 115 if out_ang(t) > 0 else OUT_X, PAPER_Y))
        # mug
        O.draw_mug(cr, CUB_X + 520, PAPER_Y + 8, s=1.2)
        if POUR0 + 2 < t < T_FIVE:
            for j in range(3):
                yy = PAPER_Y - 130 - 60 * ((t * 1.3 + j / 3) % 1)
                sketch_line(cr, [(CUB_X + 510 + 10 * j, yy), (CUB_X + 525 + 10 * j + 12 * math.sin(t * 5 + j), yy - 40)], 4,
                            sid=98300 + j, amp=0.2, color=(0.6, 0.6, 0.6), alpha=0.6)
        # the sheet being stamped
        n = n_stamped(t)
        if STAMPS[0] - 1.5 <= t and n < N_ST or (n == N_ST and t < T_FIVE + 0.6):
            if n < N_ST or t < T_FIVE + 0.6:
                last = STAMPS[n - 1] if n else -1
                marked = n > 0 and (t - last) < 0.6 * (STAMPS[n] - last if n < N_ST else 1.0) and t >= last
                sx = SH_X
                if n == N_ST: marked = True
                cr.save(); cr.translate(sx, PAPER_Y); cr.scale(1, 0.28)
                sk_rect(cr, -110, -80, 110, 80, 4, sid=98400, fill=PAPERC)
                if marked:
                    cr.arc(0, 0, 55, 0, 2 * math.pi); cr.set_source_rgba(*RED, 0.9); cr.set_line_width(14); cr.stroke()
                cr.restore()
        # the stamp in his hand (from the pop until the avalanche)
        if T_STAMP_POP <= t < T_BURST:
            hx, hy = p["rhand"]
            if t >= T_FALL - 0.1 and t >= T_SLUMP:
                pass
            lift = hand_lift(t)
            fast = T_FAST0 + 4 < t < T_FIVE - 0.5
            if fast:
                for g in (1, 2):
                    tt = t - g * 0.03
                    O.draw_stamp(cr, hx, PAPER_Y - 160 * hand_lift(tt) + 0 * g, s=1.0) if False else None
            if t < T_FIVE + 0.4:
                O.draw_stamp(cr, hx, hy + 100, s=1.0)
            else:
                O.draw_stamp(cr, SH_X + 30, PAPER_Y + 4, s=1.0)
            L.draw_hand(cr, (hx, hy), (hx + 40, hy - 80), "mitt", 1, sid=451) if t < T_FIVE + 0.4 else None
        # speed lines while stamping fast
        if T_FAST0 + 5 < t < T_FIVE - 0.4:
            k = ramp(t, T_FAST0 + 5, T_FAST0 + 8) * (1 - ramp(t, T_FIVE - 1.5, T_FIVE - 0.4))
            for j in range(4):
                xx = SH_X - 120 + 80 * j
                sketch_line(cr, [(xx, PAPER_Y - 330), (xx, PAPER_Y - 110)], 4, sid=98500 + j, amp=0.1, alpha=0.6 * k)
        # stamp-time poof of paper at each stamp
        n = n_stamped(t)
        if n and t - STAMPS[n - 1] < 0.15 and t < T_FIVE + 0.2:
            q = (t - STAMPS[n - 1]) / 0.15
            for j in range(2):
                O.draw_smoke_puff(cr, SH_X - 90 + 180 * j, PAPER_Y - 10, 18 + 20 * q, alpha=0.5 * (1 - q))
        # the sticky note
        if T_NOTE <= t:
            u = ramp(t, T_NOTE, T_NOTE1, "linear")
            x0, y0 = IN_X, TUBE_Y + 60
            x1, y1 = CUB_X + 300, D_TOP + 120
            x = lerp(x0, x1, u) + 120 * math.sin(u * 9) * (1 - u)
            y = lerp(y0, y1, u)
            ang = 0.5 * math.sin(u * 11) * (1 - u) + 0.08 * u
            sticky(cr, x, y, "SATURDAY?", size=200, ang=ang, sid=98600, fs=27)
        # the avalanche
        if T_BURST <= t:
            q = ramp(t, T_BURST, CUT_MTN, "linear")
            for (a, b, dx, dy, spin, k) in FLY:
                x = OUT_X - 200 + dx * (0.3 + q) * a * 0 + dx * q
                y = PAPER_Y - 1000 * b + dy * q + 2600 * q * q
                sheet(cr, x, y, 170, 120, ang=spin * q + k, sid=98700 + k)
            cr.save(); cr.identity_matrix()
            cr.set_source_rgba(1, 1, 1, 0.85 * math.sin(math.pi * min(1, q * 1.3))); cr.paint()
            cr.restore()
        return
    # buried
    paper_mountain(cr, t)
    if CUT_MTN <= t < CUT_MTN + 1.4:
        q = ramp(t, CUT_MTN, CUT_MTN + 1.4, "linear")
        for k in range(8):
            rr = random.Random(k)
            x = CUB_X + rr.uniform(-900, 900) + 60 * math.sin(t * 3 + k)
            y = rr.uniform(-900, -200) + 1300 * q
            if y < mountain_y(x) - 40:
                sheet(cr, x, y, 130, 60, ang=0.6 * math.sin(t * 4 + k), sid=98800 + k)
    if CUT_MTN <= t < T_ASK:
        st = pigeon_mtn(t)
        if st:
            x, y, f, fl, bob = st
            pigeon(cr, x, y, s=1.3, facing=f, flap=fl, bob=bob)
        if t >= T_DROP:
            u = ramp(t, T_DROP, T_DROP + 0.4, "linear")
            nx = lerp(NOTE2[0] + 60, NOTE2[0], u); ny = lerp(NOTE2[1] - 160, NOTE2[1], u)
            sticky(cr, nx, ny, "SUNDAY?", size=170, ang=-0.06 * u, sid=98900, fs=40)
    else:
        # the ask: the pigeon on the mountain, the SUNDAY? note stuck on it
        sticky(cr, NOTE2[0], NOTE2[1], "SUNDAY?", size=170, ang=-0.06, sid=98900, fs=40)
        pigeon(cr, PG_LAND[0], mountain_y(PG_LAND[0]) + 10, s=1.3, facing=1, bob=4 * math.sin(t * 3))

PG_LAND = (CUB_X + 300, 0)
NOTE2 = (CUB_X + 140, 900)
def pigeon_mtn(t):
    if t < T_PGIN: return None
    lx = PG_LAND[0]; ly = mountain_y(lx) + 10
    if t < T_PGLAND:
        u = ramp(t, T_PGIN, T_PGLAND)
        return (lerp(lx + 1100, lx, u), lerp(ly - 900, ly, u) - 0 * u, -1, math.sin(t * 30), 0.0)
    bob = 0.0
    if T_DROP - 0.2 <= t < T_DROP + 0.2:
        bob = 30 * math.sin(math.pi * ramp(t, T_DROP - 0.2, T_DROP + 0.2))
    else:
        bob = 4 * math.sin(t * 4)
    return (lx, ly, -1, None, bob)

T_STAMP_POP = T_PULL + 2.1

# ================================================================ body hook
def hook_post(t, p):
    m = mode(t)
    if m == "steps":
        hx = p["hip"][0]
        if hx > SX - 200:
            e = E58.elev_c(hx)
            for j in ("head", "neck", "hip", "lelb", "relb", "lhand", "rhand"):
                p[j] = (p[j][0], p[j][1] - e)
            for side in ("l", "r"):
                fx = p[side + "foot"][0]
                fe = FLOOR_Y - E58.step_top(fx)
                p[side + "foot"] = (fx, p[side + "foot"][1] - fe)
                kx, ky = p[side + "knee"]
                p[side + "knee"] = (kx, ky - (e + fe) / 2)
        return p
    if m != "cub": return p
    if t < CUT_MTN - FR:
        # stamping arm
        if T_STAMP_POP + 0.25 <= t < T_FIVE + 0.4:
            k = ramp(t, T_STAMP_POP + 0.25, STAMPS[0] - 0.6)
            lift = hand_lift(t)
            down = (SH_X, PAPER_Y - 100)
            tgt = (SH_X + 10, down[1] - 190 * lift)
            p["rhand"] = lerp(p["rhand"], tgt, k)
            p["relb"] = lerp(p["relb"], (SH_X + 70, tgt[1] - 60 + 0.4 * (down[1] - tgt[1]) - 40), k)
            p["rhand_t"] = "none"
            # left hand on the desk edge
            p["lhand"] = lerp(p["lhand"], (CUB_X - 110, PAPER_Y - 40), k)
            p["lelb"] = lerp(p["lelb"], (CUB_X - 150, PAPER_Y - 190), k)
            # the whole body jolts a little with each fast stamp
            if T_FAST0 < t < T_FIVE:
                jj = (1 - lift) * 6 * ramp(t, T_FAST0, T_FAST0 + 4)
                for j in ("head", "neck"):
                    p[j] = (p[j][0], p[j][1] + jj)
        elif T_FIVE + 0.4 <= t < T_SLUMP:
            k = ramp(t, T_FIVE + 0.4, T_FIVE + 0.9)
            p["rhand"] = lerp((SH_X + 10, PAPER_Y - 100), p["rhand"], k)
        return p
    # buried: only his head out of the mountain
    if t < T_ASK - FR:
        top = mountain_y(CUB_X)
        out = 0.0 if t < T_HEAD else smooth(ramp(t, T_HEAD, T_HEAD + 0.18))
        hide = (top + 200) - p["head"][1]          # head fully under the paper
        show = (top - 95) - p["head"][1]           # head out down to the chin
        dy = lerp(hide, show, out) + (-30 * math.sin(math.pi * ramp(t, T_HEAD + 0.1, T_HEAD + 0.4)) if t >= T_HEAD else 0.0)
        shift(p, 0, dy)
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=AX58 - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He gets a job", "1", t0=0.3)
CAM_A = cam(AX58 - 160, 0.58, fs=1640)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.background(world)
S.prop(props_main)

# ---------------------------------------------------------------- A: THE STEPS
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_TURN, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.35)
RUN_X = SX + 6 * SR
S.run_to(RUN0, RUN_X - 540, RUN_D)
S.camera(RUN0, *E58.camE(RUN_X - 100, 0.56, fs=1640, ey=E58.elev_c(RUN_X) * 0.7), RUN_D, "inn")
S.sfx(RUN0, "whoosh", 0.03, dur=0.5)

# ---------------------------------------------------------------- B: the interview
S.cut(CUT_IV - FR, cam=cam(IV_X + 100, 0.64, fs=1560), x=IV_X - 1200 - 540)
S.set(CUT_IV - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35, run=1.0)
S.xkeys.append((CUT_IV, IV_X - 540, SKID_D, "out")); S.x = IV_X - 540
S.set(CUT_IV + SKID_D * 0.4, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.35, run=0.0, lean=-0.15)
S.sfx(CUT_IV + SKID_D * 0.3, "skid", 0.05)
S.set(CUT_IV + SKID_D + 0.05, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35, lean=0.0)
S.camera(CUT_IV, *cam(IV_X + 260, 0.64, fs=1560), SKID_D + 0.3, "out")
S.set(T_CHAIR, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.3)
S.sfx(SPIN0 + 0.05, "squeak", 0.04); S.sfx(SPIN0 + 0.45, "squeak", 0.035)
S.camera(SPIN0, *cam(IV_X + 330, 0.70, fs=1520), SPIN1 - SPIN0 + 0.3, "inn")
S.set(T_LOOKPG, "stand", "dead_stare", dur=0.25, turn=0.5, look=(1.0, 0.1))
S.set(T_LOOKUS, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.sfx(T_HOP + 0.05, "flip", 0.04); S.sfx(T_HOP + 0.2, "flip", 0.035)
S.sfx(T_PECK, "thud", 0.12); S.shake(T_PECK, 0.25, 8)
S.set(T_LOOKH, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.3), lid=0.3)
S.set(T_US2, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# ---------------------------------------------------------------- C: the cubicle
CAM_C = cam(CUB_X, 0.72, fs=1500)
S.cut(CUT_CUB - FR, cam=CAM_C, x=CUB_X - 540)
S.set(CUT_CUB - FR, "stand", "deadpan", dur=0.0, turn=0.0, look=(-0.6, 0.6), lid=0.3)
S.set(CUT_CUB + 0.3, "stand", "deadpan", dur=0.3, look=(-0.6, 0.6), lid=0.3)
S.pocket_pull(T_PULL, "stamp", lambda cr, x, y, s, t, p: None, (CUB_X + 180, PAPER_Y), narrow_w=0, held=True)
S.set(T_STAMP_POP + 0.3, "stand", "deadpan", dur=0.3, look=(0.3, 0.7), lid=0.3)
S.sfx(STAMPS[0], "thud", 0.12)
S.set(STAMPS[0] + 0.5, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
# the dump
S.sfx(T_DUMP - 0.4, "whoosh", 0.03, dur=0.35); S.sfx(T_DUMP, "thud", 0.14); S.shake(T_DUMP, 0.25, 7)
S.set(T_DUMP + 0.4, "stand", "deadpan", dur=0.25, look=(-0.8, 0.3), lid=0.3)
S.set(POUR0 + 0.2, "stand", "deadpan", dur=0.6, look=(-0.6, -1.0), lid=0.15, tilt=-0.05)
S.sfx(POUR0, "whoosh", 0.04, dur=POUR1 - POUR0)
S.camera(POUR0, *cam(CUB_X - 80, 0.50, fs=1650), 1.6, "smooth")
S.set(T_FAST0 - 0.2, "stand", "deadpan", dur=0.3, look=(0.2, 0.8), lid=0.35, sweat=0.2)
S.set(T_FAST0 + 5, "stand", "holding_it", dur=1.5, look=(0.2, 0.7), sweat=0.7, twitch=0.3)
S.set(T_FAST0 + 10, "stand", "holding_it", dur=1.5, look=(0.1, 0.6), sweat=1.0, twitch=0.6, breath_rate=2.5)
S.camera(T_FAST0 + 3, *cam(CUB_X - 20, 0.60, fs=1580), 9.0, "smooth")
for s in STAMPS[1:-1]:
    S.sfx(s, "thud", 0.05 if s < T_FAST0 + 5 else 0.03)
S.sfx(T_FAST0 + 6, "wind", 0.02, dur=T_TICK0 - T_FAST0 - 6)
# countdown
S.camera(T_TICK0 - 0.4, *cam(CUB_X + 100, 0.62, fs=1560), 1.0, "smooth")
for k in range(8):
    S.sfx(T_TICK0 + 0.25 * k, "tick", 0.05)
for k in range(5):
    S.sfx(T_TICK0 + 0.3 + 0.38 * k, "thud", 0.03 + 0.006 * k)
S.set(T_TICK0, "stand", "holding_it", dur=0.3, look=(-0.9, -0.8), sweat=1.0, quiver=0.6, eyescale=1.05)
S.set(T_FIVE - 0.9, "stand", "holding_it", dur=0.2, look=(0.1, 0.8), sweat=1.0, quiver=0.8)
S.sfx(T_FIVE, "thud", 0.1); S.sfx(T_FIVE + 0.05, "ding", 0.08)
S.set(T_FIVE + 0.4, "stand", "deadpan", dur=0.5, look=(0.0, 0.0), lid=0.4, sweat=0.6, breath_rate=1.5)
S.camera(T_FIVE + 0.2, *cam(CUB_X, 0.70, fs=1500), 0.8, "out")
# the note
S.sfx(T_NOTE - 0.1, "pop", 0.03)
S.sfx(T_NOTE + 0.2, "flip", 0.025); S.sfx(T_NOTE + 0.6, "flip", 0.02)
S.set(T_NOTE + 0.1, "stand", "deadpan", dur=0.3, look=(-0.8, -0.9), lid=0.25, sweat=0.3)
S.set(T_NOTE1 - 0.2, "stand", "deadpan", dur=0.4, look=(0.5, 0.9), lid=0.3, sweat=0.2)
S.sfx(T_NOTE1, "pat", 0.05)
# insert: SATURDAY?
S.cut(CUT_INS1 - FR, cam=(CUB_X + 390, D_TOP + 230, 1.7))
S.camera(CUT_INS1, CUB_X + 380, D_TOP + 220, 1.85, CUT_BACK1 - CUT_INS1, "linear")
S.cut(CUT_BACK1 - FR, cam=cam(CUB_X + 80, 0.68, fs=1520))
S.set(CUT_BACK1 - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), sweat=0.0)
S.set(T_SLUMP, "stand", "resigned", dur=0.8, ease="smooth", look=(0.0, 0.2), lean=0.14, tilt=0.2, lid=0.5)
S.sfx(T_SLUMP + 0.75, "pat", 0.05)
for k in range(6):
    S.sfx(WOB0 + 0.32 * k - 0.012 * k * k, "squeak", 0.012 + 0.004 * k)
S.set(WOB0 + 0.6, "stand", "resigned", dur=0.4, look=(0.5, -1.0), lean=0.14, tilt=0.2, lid=0.2)
S.set(T_FALL - 0.4, "stand", "dead_stare", dur=0.2, look=(0.5, -1.0), lean=0.14, tilt=0.15, eyescale=1.08)
S.camera(WOB0, *cam(CUB_X + 120, 0.56, fs=1640), T_FALL - WOB0, "smooth")
S.sfx(T_FALL, "whoosh", 0.06, dur=0.8); S.sfx(T_BURST, "kaboom", 0.25, dur=1.6); S.shake(T_BURST, 0.8, 18)
for k in range(5): S.sfx(T_BURST + 0.1 + 0.12 * k, "flip", 0.03)

# ---------------------------------------------------------------- D: the paper mountain
S.cut(CUT_MTN - FR, cam=cam(CUB_X, 0.52, fs=1700))
S.set(CUT_MTN - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), lean=0.0, tilt=0.0, nowalk=1.0)
for k in range(4): S.sfx(CUT_MTN + 0.1 + 0.3 * k, "flip", 0.025)
S.sfx(T_HEAD, "pop", 0.12)
S.camera(T_HEAD - 0.2, *cam(CUB_X + 60, 0.62, fs=1980), 0.8, "out")
S.set(T_HEAD + 0.5, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0), nowalk=1.0)
S.sfx(T_PGIN, "flip", 0.04); S.sfx(T_PGIN + 0.25, "flip", 0.04); S.sfx(T_PGIN + 0.5, "flip", 0.035)
S.set(T_PGIN + 0.4, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, -0.3), lid=0.3, nowalk=1.0)
S.set(T_PGLAND + 0.1, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.0), lid=0.3, nowalk=1.0)
S.sfx(T_DROP + 0.4, "pat", 0.05)
S.set(T_DROP + 0.2, "stand", "deadpan", dur=0.25, turn=0.2, look=(0.4, 1.0), lid=0.2, nowalk=1.0)
# insert: SUNDAY?
S.cut(CUT_INS2 - FR, cam=(NOTE2[0] + 20, NOTE2[1] + 220, 1.45))
S.camera(CUT_INS2, NOTE2[0] + 20, NOTE2[1] + 210, 1.55, CUT_BACK2 - CUT_INS2, "linear")
S.cut(CUT_BACK2 - FR, cam=cam(CUB_X + 120, 0.66, fs=1980))
S.set(CUT_BACK2 - FR, "stand", "dead_stare", dur=0.0, turn=0.0, look=(0.0, 0.0), nowalk=1.0)

# ---------------------------------------------------------------- the ask (beside the paper mountain)
S.cut(CUT_ASK - FR, cam=cam(ASK_X - 300, 0.58, fs=1640), x=ASK_X - 540)
S.x = ASK_X - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), sweat=0.0, lean=0.0, tilt=0.0, nowalk=0.0)
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(ASK_X - 260, 0.62, fs=1600), 3.0)
S.blink(4.0, 8.4, 12.7, 22.0, 31.0, 39.6, 43.4)
S.hook(hook_post)
S.camkeys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t, "stamps", N_ST)
    else:
        S.render("day059.mp4")

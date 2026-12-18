"""Day 57: TikTok @parrothaircut: "He goes to the gym". See BEATS.md.
SNATCHED WIGS (day 56): he reads the card, flexes his stick arm (nothing), runs out right. CUT: the gym IRON PIT. The pink 1 LB
dumbbell drags his arm down; one shaking curl; CLANG. The squat rack: 500. A giant protein shaker MASS from his hip, chugged.
A bicep pops. Montage by acceleration: he grows huge (the legs stay sticks). Mirror flex: the mirror cracks. Chalk clap. He
presses 500 overhead, the bar bends. NEVER SKIP LEG DAY: his stick legs shake and fold, the bar slams the floor, a leak:
PFFFT, he rockets round the gym like a let-go balloon and lands a plain stick. The 1 LB is still too heavy. The ask in the gym.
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
_spec = importlib.util.spec_from_file_location("ep056_episode", os.path.join(HERE, "..", "ep056", "episode.py"))
E56 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E56)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E56.cam
deadpan_pull = E56.deadpan_pull
HEAD_R = 118

def P_(name, **kw): L.POSES[name] = kw
P_("flex1", relb=(720, 810), rhand=(720, 640), rhand_t="fist")
P_("curl_l", lelb=(402, 955), lhand=(482, 1096), lhand_t="fist", relb=(612, 980), rhand=(622, 1150), rhand_t="grip")
P_("dbl_bi", lelb=(370, 800), lhand=(385, 625), relb=(710, 800), rhand=(695, 625), lhand_t="fist", rhand_t="fist")
P_("bar_rack", lelb=(400, 960), lhand=(380, 800), relb=(680, 960), rhand=(700, 800), lhand_t="grip", rhand_t="grip")
P_("bar_up", lelb=(350, 650), lhand=(380, 460), relb=(730, 650), rhand=(700, 460), lhand_t="grip", rhand_t="grip")
P_("clap_hi", lelb=(440, 900), lhand=(530, 820), relb=(640, 900), rhand=(550, 820), lhand_t="flat", rhand_t="flat")
P_("hold_db", relb=(612, 980), rhand=(622, 1150), rhand_t="grip")
P_("chug", relb=(680, 760), rhand=(640, 600), rhand_t="grip")

# ================================================================ places
SHOP_AX = E56.DRIFT_X                 # where day 56 left him (the wig shop ask spot)
TF56 = E56.T_END                      # the shop frozen as on day 56
GX = 350000000.0                      # IRON PIT (the gym)
STAND_X = GX                          # by the mirror: the 1 LB, the shake, the montage
MIR0, MIR1 = GX - 950, GX + 110       # the mirror wall
RACK0, RACK1 = GX + 160, GX + 1570    # the dumbbell rack
DBS = [("1", GX + 250, 0), ("5", GX + 420, 1), ("10", GX + 620, 2), ("25", GX + 850, 3), ("50", GX + 1110, 4), ("100", GX + 1400, 5)]
RACK_TOP = FLOOR_Y - 400
CHALK_X = GX + 2050
SQX = GX + 2700                       # the squat rack
LEGDAY_X = SQX + 780
BAR_Y0 = 800                          # bar on the J-hooks
LAND_X = GX - 60                     # where he lands after the flight (in front of the cracked mirror)
DB_FLOOR1 = GX + 150                  # the 1 LB after the first drop
DB_FLOOR2 = STAND_X + 140              # the 1 LB after the montage (at his feet when he lands)
SHAKER_X = GX - 640                   # the tossed shaker on the floor
CRACK1 = GX + 160

# ================================================================ timeline
T_READ = 0.3
T_ARM = 2.0
T_LR = 2.9; RUN0 = 3.1; RUN_D = 0.8
CUT_GYM = 3.95; SKID_D = 0.75
T_RACK = 5.0
T_REACH = 5.9; T_GRAB = 6.25
T_SAG = 6.5
T_CURL0 = 7.4; T_CURL1 = 9.2
T_DROP = 9.6
T_LOOKBAR = 10.4; T_BACK = 11.3
PULL_S = 11.9; POP_S = PULL_S + 2.1
T_SHAKE = 14.4; T_SHAKE1 = 15.2
T_CHUG = 15.4; T_CHUG1 = 17.0
T_TOSS = 17.2; T_TOSSL = 17.65
T_NOTHING = 17.7
T_GURGLE = 18.7
CUT_MONT = 19.9; MONT0 = 20.1; MONT1 = 27.0
T_TURN = 27.9; T_FLEX = 28.3; T_CRACK = 28.7; T_FRONT = 29.4
CUT_CHALK = 30.4; T_CLAP = 30.85
CUT_UNDER = 31.7; T_LIFT0 = 32.0; T_OVER = 32.9
T_WOB0 = 33.9; T_FOLD = 36.4; T_FALL = 36.85; T_SLAM = 37.15
T_HISS = 37.7; T_LAUNCH = 38.9
CUT_LAND = 41.7
T_STAND = 42.9; T_LOOKDB = 43.3
CUT_BTN = 43.8; T_DROP2 = 45.6
CUT_ASK = 46.1
T_ASK = CUT_ASK + 0.15; ASK_HOLD = 10.0
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    return "shop" if t < CUT_GYM - FR else "gym"

# ================================================================ colours
WALLC = (0.86, 0.87, 0.88); WALL_L = (0.78, 0.79, 0.81)
MAT = (0.16, 0.16, 0.18)
PINK = (0.98, 0.55, 0.75)
IRON = (0.22, 0.22, 0.25)
SHAKE_C = (0.30, 0.55, 0.95)
CHALK = (0.98, 0.98, 0.98)

# ================================================================ props
def dumbbell(cr, x, y, k, ang=0.0, sid=0):
    """a dumbbell centred at x,y. k = 0 (pink 1 LB) .. 5 (100)."""
    w = (90 + 22 * k) * 1.5
    hw, hh = (22 + 5 * k) * 1.5, (32 + 12 * k) * 1.5
    col = PINK if k == 0 else IRON
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sketch_line(cr, [(-w / 2, 0), (w / 2, 0)], 8 + k, sid=sid, amp=0.1, color=(0.45, 0.45, 0.48) if k else (0.85, 0.40, 0.60))
    for s in (-1, 1):
        cx = s * (w / 2 - hw / 2)
        sk_rect(cr, cx - hw / 2, -hh / 2, cx + hw / 2, hh / 2, 4, sid=sid + 1 + (s > 0), fill=col)
    cr.restore()

def db_label(k): return DBS[k][0]

def shaker(cr, x, y, ang=0.0, sid=0, s=1.0):
    """the giant protein shaker MASS, grip point at x,y; cap toward local -y."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -70, -150, 70, 160, 5, sid=sid, fill=SHAKE_C)
    sk_rect(cr, -78, -205, 78, -150, 5, sid=sid + 1, fill=(0.12, 0.12, 0.14))
    sk_rect(cr, -22, -235, 22, -205, 4, sid=sid + 2, fill=(0.12, 0.12, 0.14))
    sk_rect(cr, -58, -60, 58, 60, 3, sid=sid + 3, fill=(1, 1, 1))
    draw_text(cr, "MASS", 0, -4, 44, color=(30, 30, 40))
    for k in range(3):
        sketch_line(cr, [(-70, 80 + 25 * k), (70, 80 + 25 * k)], 2, sid=sid + 5 + k, amp=0.1, alpha=0.35)
    cr.restore()

def bar(cr, bx, by, bend, sid=0, sunk=0.0):
    """the barbell with two 500 plates. bend sags the ends (0..1)."""
    def yy(dx): return by + bend * 150 * (abs(dx) / 600) ** 2
    pts = [(bx + dx, yy(dx)) for dx in range(-600, 601, 40)]
    sketch_line(cr, pts, 12, sid=sid, amp=0.1, color=(0.55, 0.55, 0.58))
    sketch_line(cr, pts, 4, sid=sid + 1, amp=0.1, color=(0.25, 0.25, 0.28))
    for s in (-1, 1):
        dx = s * 470
        x, y = bx + dx, yy(dx)
        slope = bend * 150 * 2 * (abs(dx) / 600) / 600 * s
        cr.save(); cr.translate(x, y); cr.rotate(math.atan(slope))
        for j, (ox, r) in enumerate(((-34, 215), (34, 215))):
            sk_rect(cr, ox - 26, -r, ox + 26, r, 6, sid=sid + 3 + (s > 0) + 20 * j, fill=(0.12, 0.12, 0.14))
            sketch_line(cr, [(ox, -r + 30), (ox, r - 30)], 3, sid=sid + 5 + (s > 0) + 20 * j, amp=0.1, color=(0.4, 0.4, 0.42))
        cr.restore()
        # the 500 on a side tag so it reads
        sk_rect(cr, x - 78 + s * 70, y - 290, x + 78 + s * 70, y - 220, 4, sid=sid + 8 + (s > 0), fill=(0.98, 0.85, 0.25))
        draw_text(cr, "500", x + s * 70, y - 255, 52, color=(30, 30, 30))

def crack(cr, x, y, r, sid=0, n=7):
    rr = random.Random(sid)
    for k in range(n):
        a = math.pi + math.pi * (k + rr.uniform(0.1, 0.9)) / n
        pts = [(x, y)]
        cx, cy = x, y
        for j in range(3):
            cx += r / 3 * math.cos(a + rr.uniform(-0.4, 0.4)) * 1.6; cy += r / 3 * abs(math.sin(a)) * -0.15 + rr.uniform(4, 16)
            pts.append((cx, cy))
        sketch_line(cr, pts, 4, sid=sid + k, amp=0.3, color=(0.75, 0.75, 0.78))

def mirror_crack(cr, x, y, sid=0):
    rr = random.Random(7)
    for k in range(11):
        a = 2 * math.pi * k / 11 + rr.uniform(-0.2, 0.2)
        L_ = rr.uniform(220, 430)
        pts = [(x, y), (x + L_ * 0.5 * math.cos(a + 0.15), y + L_ * 0.5 * math.sin(a + 0.15)), (x + L_ * math.cos(a), y + L_ * math.sin(a))]
        sketch_line(cr, pts, 4, sid=sid + k, amp=0.3)
    for r in (70, 150):
        pts = [(x + r * math.cos(2 * math.pi * k / 9), y + r * math.sin(2 * math.pi * k / 9)) for k in range(10)]
        sketch_line(cr, pts, 3, sid=sid + 20 + r, amp=0.4, alpha=0.8)

# ================================================================ the gym
def gym(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 10, vy0 - 10, vx1 - vx0 + 20, FLOOR_Y - vy0 + 10); cr.set_source_rgb(*WALLC); cr.fill()
    # cinder blocks
    bh, bw = 110, 260
    r0 = int((FLOOR_Y - vy0) // bh) + 1
    for r in range(0, r0 + 1):
        y = FLOOR_Y - 120 - bh * r
        if y < vy0 - bh: break
        cr.move_to(vx0 - 10, y); cr.line_to(vx1 + 10, y)
        off = (bw / 2) * (r % 2)
        k0 = int((vx0 - GX - off) // bw) - 1
        for k in range(k0, k0 + int((vx1 - vx0) // bw) + 3):
            x = GX + off + k * bw
            cr.move_to(x, y); cr.line_to(x, y - bh)
    cr.set_source_rgba(*WALL_L, 1.0); cr.set_line_width(4); cr.stroke()
    # a red stripe
    cr.rectangle(vx0 - 10, FLOOR_Y - 560, vx1 - vx0 + 20, 50); cr.set_source_rgb(0.85, 0.20, 0.20); cr.fill()
    # floor: black rubber mats
    cr.rectangle(vx0 - 10, FLOOR_Y, vx1 - vx0 + 20, vy1 - FLOOR_Y + 10); cr.set_source_rgb(*MAT); cr.fill()
    k0 = int((vx0 - GX) // 300) - 1
    for k in range(k0, k0 + int((vx1 - vx0) // 300) + 3):
        x = GX + 300 * k
        cr.move_to(x, FLOOR_Y); cr.line_to(x - 120, vy1 + 10)
    for y in (FLOOR_Y + 120, FLOOR_Y + 280):
        cr.move_to(vx0 - 10, y); cr.line_to(vx1 + 10, y)
    cr.set_source_rgba(0.35, 0.35, 0.38, 1.0); cr.set_line_width(3); cr.stroke()
    sketch_line(cr, [(vx0 - 10, FLOOR_Y), (vx1 + 10, FLOOR_Y)], 6, sid=90002, amp=0.2)
    # the banner
    if vx0 - 900 < GX + 1250 < vx1 + 900:
        bx, by = GX + 1250, FLOOR_Y - 1480
        sk_rect(cr, bx - 560, by - 90, bx + 560, by + 90, 6, sid=90010, fill=(0.12, 0.12, 0.14))
        draw_text(cr, "NO PAIN NO GAIN", bx, by, 92, color=(235, 60, 50))
    if vx0 - 1200 < (MIR0 + MIR1) / 2 < vx1 + 1200: mirror(cr, t)
    if vx0 - 1200 < (RACK0 + RACK1) / 2 < vx1 + 1200: db_rack(cr, t)
    if vx0 - 400 < CHALK_X < vx1 + 400: chalk_bowl(cr, t)
    if vx0 - 900 < SQX < vx1 + 900: squat_rack(cr, t)
    if vx0 - 500 < LEGDAY_X < vx1 + 500: legday(cr, t)
    # floor cracks
    if t >= T_DROP + 0.1 and vx0 - 300 < CRACK1 < vx1 + 300: crack(cr, CRACK1, FLOOR_Y + 8, 160, sid=90100, n=5)
    if t >= T_SLAM and vx0 - 900 < SQX < vx1 + 900:
        crack(cr, SQX - 470, FLOOR_Y + 8, 420, sid=90200, n=8); crack(cr, SQX + 470, FLOOR_Y + 8, 420, sid=90300, n=8)
        crack(cr, SQX, FLOOR_Y + 8, 300, sid=90400, n=6)

def mirror(cr, t, sid=90500):
    top, bot = FLOOR_Y - 1250, FLOOR_Y - 160
    sk_rect(cr, MIR0 - 26, top - 26, MIR1 + 26, bot + 26, 6, sid=sid, fill=(0.75, 0.76, 0.80))
    sk_rect(cr, MIR0, top, MIR1, bot, 4, sid=sid + 1, fill=(0.80, 0.90, 0.96))
    for k in range(3):
        x = MIR0 + 140 + 330 * k
        sketch_line(cr, [(x, bot - 60), (x + 260, top + 120)], 16, sid=sid + 2 + k, amp=0.1, color=(1, 1, 1), alpha=0.6)
    if t >= T_CRACK:
        mirror_crack(cr, STAND_X - 330, FLOOR_Y - 820, sid=sid + 10)

def db_rack(cr, t, sid=90600):
    top = RACK_TOP
    sk_rect(cr, RACK0, top, RACK1, top + 40, 5, sid=sid, fill=(0.30, 0.30, 0.33))
    for x in (RACK0 + 30, RACK1 - 30):
        sk_rect(cr, x - 18, top + 40, x + 18, FLOOR_Y, 4, sid=sid + 1 + (x > GX + 600), fill=(0.30, 0.30, 0.33))
    sk_rect(cr, RACK0 + 10, FLOOR_Y - 140, RACK1 - 10, FLOOR_Y - 110, 4, sid=sid + 3, fill=(0.30, 0.30, 0.33))
    for k, (lab, x, kk) in enumerate(DBS):
        hh = (32 + 12 * kk) * 1.5
        if not (k == 0 and t >= T_GRAB):
            dumbbell(cr, x, top - hh / 2 - 2, kk, sid=sid + 10 + 5 * k)
        sk_rect(cr, x - 40, top + 4, x + 40, top + 36, 2, sid=sid + 50 + k, fill=(1, 1, 1))
        draw_text(cr, lab, x, top + 20, 30, color=(30, 30, 30))
    # signs
    cx = (RACK0 + RACK1) / 2
    sk_rect(cr, cx - 380, FLOOR_Y - 1130, cx + 380, FLOOR_Y - 960, 5, sid=sid + 60, fill=(1.0, 0.95, 0.30))
    draw_text(cr, "DO YOU EVEN LIFT?", cx, FLOOR_Y - 1045, 64, color=(20, 20, 20))
    sk_rect(cr, cx - 230, FLOOR_Y - 820, cx + 230, FLOOR_Y - 720, 4, sid=sid + 61, fill=(1, 1, 1))
    draw_text(cr, "RE-RACK YOUR WEIGHTS", cx, FLOOR_Y - 770, 34, color=(200, 40, 40))

def chalk_bowl(cr, t, sid=90700):
    x = CHALK_X
    sk_rect(cr, x - 20, FLOOR_Y - 520, x + 20, FLOOR_Y, 4, sid=sid, fill=(0.30, 0.30, 0.33))
    sk_ell(cr, x, FLOOR_Y - 10, 90, 18, 4, sid=sid + 1, fill=(0.30, 0.30, 0.33))
    cr.move_to(x - 120, FLOOR_Y - 560); cr.curve_to(x - 110, FLOOR_Y - 470, x + 110, FLOOR_Y - 470, x + 120, FLOOR_Y - 560); cr.close_path()
    cr.set_source_rgb(0.55, 0.55, 0.58); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    sk_ell(cr, x, FLOOR_Y - 560, 120, 22, 4, sid=sid + 2, fill=CHALK)
    draw_text(cr, "CHALK", x, FLOOR_Y - 600 - 30, 34, color=(60, 60, 60))

def squat_rack(cr, t, sid=90800):
    for s in (-1, 1):
        x = SQX + s * 330
        sk_rect(cr, x - 24, FLOOR_Y - 1300, x + 24, FLOOR_Y, 5, sid=sid + (s > 0), fill=(0.20, 0.20, 0.23))
        for k in range(14):
            sk_circ(cr, x, FLOOR_Y - 1240 + 85 * k, 6, 2, sid=sid + 10 + k, fill=(0.6, 0.6, 0.6))
        # J-hooks
        sk_poly(cr, [(x - s * 24, BAR_Y0 + 20), (x - s * 70, BAR_Y0 + 20), (x - s * 70, BAR_Y0 - 30), (x - s * 52, BAR_Y0 - 30),
                     (x - s * 52, BAR_Y0 + 2), (x - s * 24, BAR_Y0 + 2)], 3, sid=sid + 4 + (s > 0), fill=(0.20, 0.20, 0.23))
    sk_rect(cr, SQX - 360, FLOOR_Y - 1320, SQX + 360, FLOOR_Y - 1280, 5, sid=sid + 6, fill=(0.20, 0.20, 0.23))
    if t < CUT_UNDER - FR:
        bar(cr, SQX, BAR_Y0 - 14, 0.0, sid=sid + 20)

def legday(cr, t, sid=90900):
    x, top = LEGDAY_X, FLOOR_Y - 1180
    sk_rect(cr, x - 260, top, x + 260, top + 760, 5, sid=sid, fill=(1, 1, 1))
    draw_text(cr, "NEVER", x, top + 80, 76, color=(200, 30, 30))
    draw_text(cr, "SKIP", x, top + 170, 76, color=(200, 30, 30))
    draw_text(cr, "LEG DAY", x, top + 265, 76, color=(200, 30, 30))
    # a doodle: huge torso on stick legs
    cx, cy = x, top + 520
    sk_poly(cr, [(cx - 120, cy - 120), (cx + 120, cy - 120), (cx + 50, cy + 60), (cx - 50, cy + 60)], 4, sid=sid + 1, fill=(1, 1, 1))
    sk_circ(cr, cx, cy - 165, 40, 4, sid=sid + 2, fill=(1, 1, 1))
    sk_ell(cr, cx - 150, cy - 90, 50, 70, 4, sid=sid + 3, fill=(1, 1, 1)); sk_ell(cr, cx + 150, cy - 90, 50, 70, 4, sid=sid + 4, fill=(1, 1, 1))
    sketch_line(cr, [(cx - 20, cy + 60), (cx - 24, cy + 210)], 3, sid=sid + 5, amp=0.1)
    sketch_line(cr, [(cx + 20, cy + 60), (cx + 24, cy + 210)], 3, sid=sid + 6, amp=0.1)

# ================================================================ muscles
def muscle(t):
    if t < T_GURGLE: return 0.0
    if t < CUT_MONT:
        return 0.12 * E56.back_out(ramp(t, T_GURGLE, T_GURGLE + 0.25), 2.0)
    if t < MONT1:
        u = ramp(t, MONT0, MONT1 - 0.3)
        return 0.12 + 0.88 * (u ** 1.8)
    if t < T_LAUNCH: return 1.0 - (0.03 * ramp(t, T_HISS, T_LAUNCH) if t >= T_HISS else 0.0)
    if t < CUT_LAND:
        u = ramp(t, T_LAUNCH, CUT_LAND - 0.35)
        return max(0.0, 0.97 * (1 - u) + 0.05 * math.sin(t * 30) * (1 - u))
    return 0.0

def sausage(cr, a, b, r0, rm, r1, sid=0):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1.0
    ux, uy = dx / d, dy / d; nx, ny = -uy, ux
    left, right = [], []
    N = 10
    for k in range(N + 1):
        s = k / N
        w = lerp(r0, r1, s) + (rm - (r0 + r1) / 2) * math.sin(math.pi * s) ** 1.2
        px, py = a[0] + dx * s, a[1] + dy * s
        left.append((px + nx * w, py + ny * w)); right.append((px - nx * w, py - ny * w))
    # round caps
    capb = [(b[0] + r1 * math.cos(math.atan2(uy, ux) + math.pi / 2 - math.pi * k / 6), b[1] + r1 * math.sin(math.atan2(uy, ux) + math.pi / 2 - math.pi * k / 6)) for k in range(7)]
    capa = [(a[0] + r0 * math.cos(math.atan2(-uy, -ux) + math.pi / 2 - math.pi * k / 6), a[1] + r0 * math.sin(math.atan2(-uy, -ux) + math.pi / 2 - math.pi * k / 6)) for k in range(7)]
    pts = left + capb + right[::-1] + capa
    sk_poly(cr, pts, 7, sid=sid, fill=(1, 1, 1), amp=0.4)

def draw_buff(cr, p, m, t):
    """his pumped-up arms, shoulders and chest (the legs stay sticks). Drawn in front of the body."""
    nk, hip = p["neck"], p["hip"]
    ux, uy = nk[0] - hip[0], nk[1] - hip[1]
    Lb = math.hypot(ux, uy) or 1.0
    ux, uy = ux / Lb, uy / Lb; vx, vy = -uy, ux        # u = up the spine, v = to screen right (when upright)
    vx, vy = -vx, -vy
    def at(x, y): return (hip[0] + vx * x + ux * y, hip[1] + vy * x + uy * y)
    Wsh = 24 + 175 * m; Ww = 20 + 45 * m
    back = p.get("back", 0.0) > 0.5
    chest = [at(-Ww, 0), at(-Ww * 1.15, Lb * 0.35), at(-Wsh * 0.95, Lb * 0.72), at(-Wsh, Lb * 0.86), at(-Wsh * 0.7, Lb * 0.95),
             at(-28 - 30 * m, Lb * 0.99), at(28 + 30 * m, Lb * 0.99), at(Wsh * 0.7, Lb * 0.95), at(Wsh, Lb * 0.86), at(Wsh * 0.95, Lb * 0.72),
             at(Ww * 1.15, Lb * 0.35), at(Ww, 0)]
    sk_poly(cr, chest, 8, sid=91000, fill=(1, 1, 1), amp=0.4)
    if m > 0.25:
        a = min(1.0, (m - 0.25) / 0.4)
        if not back:
            for s in (-1, 1):   # pecs
                pts = [at(s * 8, Lb * 0.86), at(s * Wsh * 0.35, Lb * 0.6), at(s * Wsh * 0.75, Lb * 0.68)]
                sketch_line(cr, pts, 5, sid=91010 + (s > 0), amp=0.3, alpha=a)
            for r in range(3):  # abs
                y = Lb * (0.42 - 0.13 * r)
                sketch_line(cr, [at(-Ww * 0.7, y), at(-6, y - 6)], 4, sid=91020 + r, amp=0.3, alpha=a * 0.8)
                sketch_line(cr, [at(6, y - 6), at(Ww * 0.7, y)], 4, sid=91030 + r, amp=0.3, alpha=a * 0.8)
            sketch_line(cr, [at(0, Lb * 0.6), at(0, Lb * 0.05)], 4, sid=91040, amp=0.3, alpha=a * 0.8)
        else:
            sketch_line(cr, [at(0, Lb * 0.95), at(0, Lb * 0.05)], 4, sid=91041, amp=0.3, alpha=a * 0.8)
            for s in (-1, 1):
                sketch_line(cr, [at(s * Wsh * 0.2, Lb * 0.85), at(s * Wsh * 0.7, Lb * 0.55), at(s * Ww, Lb * 0.15)], 4, sid=91042 + (s > 0), amp=0.3, alpha=a * 0.8)
    # arms
    for side, el, hd, ht in ((-1, "lelb", "lhand", "lhand_t"), (1, "relb", "rhand", "rhand_t")):
        corner = at(side * Wsh * 0.92, Lb * 0.84)
        E, H = p[el], p[hd]
        pump = 1.0
        sausage(cr, corner, E, 26 + 62 * m, 34 + 105 * m * pump, 18 + 30 * m, sid=91100 + (side > 0) * 10)
        sausage(cr, E, H, 18 + 30 * m, 18 + 58 * m, 14 + 18 * m, sid=91200 + (side > 0) * 10)
        sk_circ(cr, corner[0], corner[1], 22 + 62 * m, 7, sid=91300 + (side > 0), fill=(1, 1, 1))   # delt
        kind = p.get(ht, "mitt")
        if kind not in ("grip", "none"):
            L.draw_hand(cr, H, E, kind, side, sid=91400 + (side > 0), sc=1.0 + 0.5 * m)

# ================================================================ flight path (the let-go balloon)
FLY_PTS = [(0, 0), (-150, -620), (-700, -900), (-1050, -560), (-760, -320), (-520, -700), (-1100, -1000), (-1650, -620),
           (-1500, -260), (-1900, -500), (-2500, -300)]
def fly_at(u):
    n = len(FLY_PTS) - 1
    f = min(n - 1e-6, max(0.0, u) * n); i = int(f); s = f - i
    p0 = FLY_PTS[max(0, i - 1)]; p1 = FLY_PTS[i]; p2 = FLY_PTS[i + 1]; p3 = FLY_PTS[min(n, i + 2)]
    def cr_(a, b, c, d): return 0.5 * ((2 * b) + (-a + c) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (-a + 3 * b - 3 * c + d) * s ** 3)
    return (cr_(p0[0], p1[0], p2[0], p3[0]), cr_(p0[1], p1[1], p2[1], p3[1]))
def fly_u(t): return ramp(t, T_LAUNCH, CUT_LAND - 0.05, "linear")
FLY_ORIGIN = [SQX, 1450.0 + 200]

# ================================================================ props
DROPS = []
def props_main(cr, t, p, ly):
    m = mode(t)
    hx, hy = p["head"]
    if m == "shop":
        if ly == "back":
            E56.draw_fan(cr, TF56, E56.FAN_X, broken=True)
        return
    mm = muscle(t)
    if ly == "back":
        if T_TOSSL <= t:
            shaker(cr, SHAKER_X, FLOOR_Y - 70, ang=1.45, sid=92000)
        if T_DROP + 0.25 <= t < CUT_MONT - FR:
            dumbbell(cr, DB_FLOOR1, FLOOR_Y - 20, 0, sid=92010)
        if MONT1 <= t < CUT_BTN - FR:
            dumbbell(cr, DB_FLOOR2, FLOOR_Y - 20, 0, sid=92020)
        if t >= T_DROP2 + 0.25:
            dumbbell(cr, LAND_X + 140, FLOOR_Y - 20, 0, sid=92030)
        # the bar after it lands (behind his legs? no: in front - drawn in front layer)
        # the air trail behind him in flight
        if T_LAUNCH <= t < CUT_LAND:
            u = fly_u(t)
            for k in range(14):
                uu = u - 0.012 * (k + 1)
                if uu < 0: break
                fx, fy = fly_at(uu)
                a = 0.7 * (1 - k / 14)
                O.draw_smoke_puff(cr, FLY_ORIGIN[0] + fx, FLY_ORIGIN[1] + fy - 200, 30 + 4 * k, alpha=a)
        return
    # ---- front
    if mm > 0.02:
        draw_buff(cr, p, mm, t)
    # the 1 LB on the rack -> in his hand
    if T_GRAB <= t < T_DROP:
        rx, ry = p["rhand"]
        dumbbell(cr, rx, ry + 4, 0, sid=92100)
    if T_DROP <= t < T_DROP + 0.25:
        u = ramp(t, T_DROP, T_DROP + 0.25, "inn")
        dumbbell(cr, lerp(DROP_FROM[0], DB_FLOOR1, u), lerp(DROP_FROM[1], FLOOR_Y - 20, u), 0, ang=u * 0.6, sid=92100)
    if t < T_DROP: DROP_FROM[0], DROP_FROM[1] = p["rhand"]
    # the shaker
    if POP_S <= t < T_TOSS:
        rx, ry = p["rhand"]
        if T_CHUG <= t < T_CHUG1 + 0.1:
            mx, my = hx + 10, hy + 60
            ang = math.atan2(mx - rx, -(my - ry))
            shaker(cr, rx, ry, ang=ang, sid=92200)
        else:
            shaker(cr, rx, ry - 40, ang=0.08 * math.sin(t * 30) if T_SHAKE <= t < T_SHAKE1 else 0.0, sid=92200)
    if T_TOSS <= t < T_TOSSL:
        u = ramp(t, T_TOSS, T_TOSSL)
        x0, y0 = TOSS_FROM
        shaker(cr, lerp(x0, SHAKER_X, u), lerp(y0, FLOOR_Y - 70, u) - 380 * math.sin(math.pi * u), ang=u * 7.7, sid=92200)
    if t < T_TOSS: TOSS_FROM[0], TOSS_FROM[1] = p["rhand"][0], p["rhand"][1] - 40
    if T_TOSSL <= t < T_TOSSL + 0.4:
        q = ramp(t, T_TOSSL, T_TOSSL + 0.4)
        O.draw_smoke_puff(cr, SHAKER_X, FLOOR_Y - 40 - 60 * q, 40 + 50 * q, alpha=0.7 * (1 - q))
    # montage + button: the 1 LB in his hand
    if CUT_MONT - FR <= t < MONT1 or CUT_BTN - FR <= t < T_DROP2:
        rx, ry = p["rhand"]
        dumbbell(cr, rx, ry + 4, 0, sid=92300)
    if T_DROP2 <= t < T_DROP2 + 0.25:
        u = ramp(t, T_DROP2, T_DROP2 + 0.25, "inn")
        dumbbell(cr, lerp(DROP_FROM2[0], LAND_X + 140, u), lerp(DROP_FROM2[1], FLOOR_Y - 20, u), 0, ang=u * 0.6, sid=92300)
    if t < T_DROP2: DROP_FROM2[0], DROP_FROM2[1] = p["rhand"]
    # sweat flying in the montage
    if MONT0 + 2.0 <= t < MONT1:
        k_ = ramp(t, MONT0 + 2.0, MONT1 - 1.0)
        for j in range(int(2 + 6 * k_)):
            ph = (t * (1.2 + 0.2 * j) + j * 0.37) % 1.0
            a = -math.pi / 2 + (j - 3.5) * 0.45
            r = HEAD_R + 20 + 260 * ph
            x, y = hx + r * math.cos(a), hy + r * math.sin(a) + 300 * ph * ph
            sk_ell(cr, x, y, 9, 14, 3, sid=92400 + j, fill=(0.6, 0.85, 1.0), alpha=1 - ph)
    # the chalk cloud
    if T_CLAP <= t < T_CLAP + 1.3:
        q = ramp(t, T_CLAP, T_CLAP + 1.3)
        lx, ly_ = p["lhand"]; rx, ry = p["rhand"]
        cx, cy = (lx + rx) / 2, (ly_ + ry) / 2
        for j in range(7):
            a = 2 * math.pi * j / 7
            O.draw_smoke_puff(cr, cx + (60 + 220 * q) * math.cos(a), cy + (40 + 160 * q) * math.sin(a) - 80 * q, 50 + 70 * q, alpha=0.95 * (1 - q))
    # the bar
    if CUT_UNDER - FR <= t < T_FOLD:
        lx, ly_ = p["lhand"]; rx, ry = p["rhand"]
        bx, by = (lx + rx) / 2, (ly_ + ry) / 2
        BAR_AT[0], BAR_AT[1] = bx, by
        bar(cr, bx, by, bar_bend(t), sid=92500)
        L.draw_grips(cr, p)
    if T_FOLD <= t:
        if t < T_FALL: bx, by = BAR_AT[0], BAR_AT[1] + 6 * math.sin((t - T_FOLD) * 40) * (1 - ramp(t, T_FOLD, T_FALL))
        else:
            u = ramp(t, T_FALL, T_SLAM, "inn")
            bx, by = BAR_AT[0], lerp(BAR_AT[1], FLOOR_Y - 200, u)
        if t >= T_SLAM: bx, by = BAR_AT[0], FLOOR_Y - 185
        if mode(t) == "gym" and not (CUT_LAND - FR <= t):
            bar(cr, bx, by, 0.55 if t < T_SLAM else 0.75, sid=92500)
    if T_SLAM <= t < T_SLAM + 1.0:
        q = ramp(t, T_SLAM, T_SLAM + 1.0)
        for j in range(7):
            O.draw_smoke_puff(cr, BAR_AT[0] - 700 + 230 * j, FLOOR_Y - 60 - 180 * q, 70 + 110 * q, alpha=0.8 * (1 - q))
    # the leak
    if T_HISS <= t < T_LAUNCH:
        ex, ey = p["relb"]
        q = (t - T_HISS) % 0.5 / 0.5
        k_ = ramp(t, T_HISS, T_LAUNCH)
        sketch_line(cr, [(ex + 60, ey - 20), (ex + 100 + 80 * q, ey - 40 - 30 * q)], 3, sid=92600, amp=0.2, color=(0.5, 0.7, 0.95), alpha=(0.4 + 0.6 * k_) * (1 - q))
        sketch_line(cr, [(ex + 60, ey - 10), (ex + 110 + 70 * q, ey - 5)], 3, sid=92601, amp=0.2, color=(0.5, 0.7, 0.95), alpha=(0.4 + 0.6 * k_) * (1 - q))
    # landing dust
    if CUT_LAND <= t < CUT_LAND + 0.7:
        q = ramp(t, CUT_LAND, CUT_LAND + 0.7)
        for j in range(4):
            O.draw_smoke_puff(cr, LAND_X - 300 + 200 * j, FLOOR_Y - 30 - 80 * q, 40 + 60 * q, alpha=0.7 * (1 - q))

BAR_AT = [SQX, BAR_Y0]
DROP_FROM = [0.0, 0.0]; DROP_FROM2 = [0.0, 0.0]; TOSS_FROM = [0.0, 0.0]

def bar_bend(t):
    if t < T_LIFT0: return 0.0
    return 0.55 * smooth(ramp(t, T_LIFT0 + 0.2, T_OVER + 0.3))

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

def curl_hand(p, k, quiver=0.0, t=0.0):
    """right hand curling the dumbbell: k 0 = arm down, 1 = at the shoulder. Elbow held at the side."""
    nx, ny = p["neck"]
    E = (nx + 72, ny + 210)
    H = (lerp(E[0] + 12, E[0] - 34, k) + quiver * 6 * math.sin(t * 47), lerp(E[1] + 172, E[1] - 160, k) + quiver * 5 * math.sin(t * 39))
    p["relb"] = (E[0] + 6, E[1]); p["rhand"] = H; p["rhand_t"] = "grip"

def mont_phase(t):
    """curl phase (reps) through the montage: slow then faster and faster."""
    D = MONT1 - MONT0
    u = max(0.0, min(t - MONT0, D))
    f0, f1 = 0.45, 4.2
    return f0 * u + (f1 - f0) * u ** 3 / (3 * D * D)

def hook_pre(t, p):
    if mode(t) == "gym" and muscle(t) > 0.02:
        p["larm_over"] = 1.0; p["rarm_over"] = 1.0
    return p

def hook_post(t, p):
    if mode(t) != "gym": return p
    mm = muscle(t)
    # the 1 LB: reach, sag, the shaking curl
    if T_REACH <= t < T_SAG:
        tgt = (DBS[0][1], RACK_TOP - 30)
        u = smooth(ramp(t, T_REACH, T_GRAB))
        back = smooth(ramp(t, T_GRAB + 0.05, T_SAG))
        down = (p["neck"][0] + 84, p["neck"][1] + 382)
        tx, ty = lerp(tgt, down, back)
        p["rhand"] = lerp(p["rhand"], (tx, ty), u)
        p["relb"] = lerp(p["relb"], ((p["neck"][0] + tx) / 2 + 40, (p["neck"][1] + ty) / 2 + 60), u)
        p["rhand_t"] = "grip"
    if T_SAG <= t < T_DROP:
        if t < T_CURL0: k = 0.0
        elif t < T_CURL1: k = smooth(ramp(t, T_CURL0, T_CURL1)) ** 1.4
        else: k = 1.0
        curl_hand(p, k, quiver=1.0 if t < T_CURL1 + 0.3 else 0.3, t=t)
        if t < T_CURL0 + 0.3:   # dragged straight down
            p["rhand"] = (p["rhand"][0] + 20, p["rhand"][1] + 30 * smooth(ramp(t, T_SAG, T_SAG + 0.3)))
    if T_DROP <= t < T_DROP + 0.35:
        p["rhand_t"] = "mitt"
    # montage curls
    if CUT_MONT - FR <= t < MONT1 + 0.4:
        if t < MONT0: k = 0.0
        elif t < MONT1:
            ph = mont_phase(t)
            k = 0.5 - 0.5 * math.cos(2 * math.pi * ph)
        else:
            k = 0.0
        curl_hand(p, k, quiver=0.0, t=t)
        if t >= MONT1: p["rhand_t"] = "mitt"
    # the button: the 1 LB drags his arm down again
    if CUT_BTN - FR <= t < T_DROP2:
        curl_hand(p, 0.0, quiver=1.0, t=t)
        p["rhand"] = (p["rhand"][0] + 20, p["rhand"][1] + 30)
    if T_DROP2 <= t < T_DROP2 + 0.35:
        p["rhand_t"] = "mitt"
    # the shake + chug
    if T_SHAKE <= t < T_SHAKE1:
        p["rhand"] = (p["rhand"][0], p["rhand"][1] + 40 * math.sin((t - T_SHAKE) * 2 * math.pi * 5))
    if T_CHUG <= t < T_CHUG1 + 0.1:
        hx, hy = p["head"]
        p["rhand"] = (hx + 140, hy - 70); p["relb"] = (hx + 220, hy + 140); p["rhand_t"] = "grip"
    # stick legs shaking under 500
    if T_WOB0 <= t < T_FOLD:
        k = ramp(t, T_WOB0, T_FOLD) ** 1.5
        f = 9 + 12 * k
        for kn, s in (("lknee", -1), ("rknee", 1)):
            p[kn] = (p[kn][0] + s * (8 + 34 * k) * math.sin(t * f * 2 * math.pi) - s * 30 * k, p[kn][1])
        dy = 40 * k
        for j in ("head", "neck", "hip", "lelb", "relb", "lhand", "rhand"):
            p[j] = (p[j][0], p[j][1] + dy)
    # the flight
    if T_LAUNCH <= t < CUT_LAND - FR:
        u = fly_u(t)
        fx, fy = fly_at(u)
        hipx, hipy = p["hip"]
        shift(p, FLY_ORIGIN[0] + fx - hipx, FLY_ORIGIN[1] - 200 + fy - hipy)
        hx, hy = p["hip"]
        rot_joints(p, 9.0 * u + 0.4 * math.sin(t * 13), p["neck"])
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=SHOP_AX - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He goes to the gym", "0", t0=0.3)
CAM_A = cam(SHOP_AX - 180, 0.56, fs=1640)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)

def world(cr, t):
    if mode(t) == "shop": E56.shop(cr, TF56)
    else: gym(cr, t)
S.background(world)
S.prop(props_main)

# ---------------------------------------------------------------- A: the wig shop
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_ARM, "stand", "deadpan", dur=0.3, look=(0.6, 0.4), lid=0.3)
S.set(T_ARM + 0.3, "flex1", "deadpan", dur=0.3, look=(0.8, -0.2), lid=0.3)
S.sfx(T_ARM + 0.55, "squeak", 0.025)
S.set(T_ARM + 0.75, "flex1", "dead_stare", dur=0.2, look=(0.0, 0.0))
S.set(T_LR, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, SHOP_AX + 1500 - 540, RUN_D)
S.camera(RUN0, *cam(SHOP_AX + 400, 0.56, fs=1640), RUN_D, "linear")
S.sfx(RUN0, "whoosh", 0.03, dur=0.4)

# ---------------------------------------------------------------- B: IRON PIT
S.cut(CUT_GYM - FR, cam=cam(STAND_X - 300, 0.56, fs=1660), x=STAND_X - 1300 - 540)
S.set(CUT_GYM - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35, run=1.0)
S.xkeys.append((CUT_GYM, STAND_X - 540, SKID_D, "out")); S.x = STAND_X - 540
S.set(CUT_GYM + SKID_D * 0.4, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.35, run=0.0, lean=-0.15)
S.sfx(CUT_GYM + SKID_D * 0.35, "skid", 0.05)
S.set(CUT_GYM + SKID_D + 0.05, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35, lean=0.0)
S.camera(CUT_GYM, *cam(STAND_X + 150, 0.56, fs=1660), SKID_D + 0.2, "out")
# the rack
S.set(T_RACK, "stand", "deadpan", dur=0.35, turn=0.6, look=(1.0, 0.2), lid=0.3)
S.camera(T_RACK, *cam(STAND_X + 520, 0.56, fs=1660), 0.6)
S.set(T_REACH - 0.2, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.5), lid=0.3)
S.camera(T_REACH, *cam(STAND_X + 140, 0.70, fs=1500), 0.6)
S.sfx(T_GRAB, "pat", 0.04)
S.set(T_SAG, "stand", "deadpan", dur=0.2, ease="snap", turn=0.0, look=(0.6, 0.8), lid=0.3, lean=0.10)
S.sfx(T_SAG + 0.05, "thud", 0.05)
S.set(T_SAG + 0.6, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lean=0.10)
S.set(T_CURL0, "stand", "holding_it", dur=0.4, look=(0.5, 0.6), lean=0.06, sweat=0.3)
S.set(T_CURL0 + 0.9, "stand", "holding_it", dur=0.6, look=(0.4, 0.2), lean=0.03, sweat=0.9, twitch=0.6, quiver=1.0)
S.sfx(T_CURL0 + 0.2, "squeak", 0.02); S.sfx(T_CURL0 + 0.9, "squeak", 0.025); S.sfx(T_CURL1 - 0.2, "squeak", 0.03)
S.set(T_CURL1 + 0.05, "stand", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.2, sweat=0.9, lean=0.0)
S.sfx(T_DROP + 0.25, "clack", 0.09); S.sfx(T_DROP + 0.27, "thud", 0.08); S.shake(T_DROP + 0.25, 0.3, 8)
S.set(T_DROP + 0.4, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0), sweat=0.4)
# the 500
S.set(T_LOOKBAR, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.2), lid=0.2)
S.camera(T_LOOKBAR + 0.1, *cam(SQX, 0.50, fs=1640), 0.45)
S.sfx(T_LOOKBAR + 0.5, "ding", 0.03)
S.camera(T_BACK, *cam(STAND_X + 60, 0.74, fs=1450), 0.35)
S.set(T_BACK, "stand", "dead_stare", dur=0.2, turn=0.0, look=(0.0, 0.0), lid=0.25)
# the shake
S.camera(PULL_S, *cam(STAND_X + 140, 0.64, fs=1580), 0.6)
deadpan_pull(S, PULL_S, "shake_dummy", lambda cr, x, y, s, t, p: None, (0, 0), held=True, narrow_w=110)
S.set(T_SHAKE - 0.2, "hold_db", "deadpan", dur=0.2, look=(0.4, -0.3), lid=0.35)
S.sfx(T_SHAKE, "rain", 0.03, dur=0.8)
S.set(T_CHUG - 0.1, "chug", "deadpan", dur=0.25, look=(0.3, -0.6), lid=0.5, tilt=-0.15)
S.camera(T_CHUG, *cam(STAND_X + 60, 0.78, fs=1400), 0.5)
for k in range(3): S.sfx(T_CHUG + 0.35 + 0.45 * k, "gulp", 0.08)
S.set(T_TOSS - 0.1, "stand", "deadpan", dur=0.2, look=(-0.6, 0.0), lid=0.4, tilt=0.0)
S.sfx(T_TOSSL, "bonk", 0.05)
S.set(T_NOTHING, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.sfx(T_GURGLE, "blub", 0.06); S.sfx(T_GURGLE + 0.05, "boing", 0.06)
S.set(T_GURGLE + 0.25, "stand", "deadpan", dur=0.15, look=(0.8, 0.5), lid=0.1, eyescale=1.05)
S.set(T_GURGLE + 0.5, "stand", "deadpan", dur=0.3, turn=0.4, look=(0.8, 0.6), lid=0.1, tilt=0.1)
# the montage
S.cut(CUT_MONT - FR, cam=cam(STAND_X + 60, 0.74, fs=1450))
S.set(CUT_MONT - FR, "curl_l", "deadpan", dur=0.0, look=(0.0, 0.0), turn=0.0, tilt=0.0, lid=0.35)
S.set(MONT0 + 2.0, "curl_l", "holding_it", dur=1.0, look=(0.0, 0.0), sweat=0.6)
S.set(MONT0 + 4.5, "curl_l", "holding_it", dur=1.0, look=(0.0, 0.0), sweat=1.0, twitch=0.5, vein=0.6)
S.camera(MONT0, *cam(STAND_X + 40, 0.56, fs=1640), MONT1 - MONT0, "inn")
reps = []
for f in range(int((MONT1 - MONT0) * 60)):
    tt = MONT0 + f / 60
    if int(mont_phase(tt) + 0.5) > len(reps): reps.append(tt)
for k, tt in enumerate(reps): S.sfx(tt, "tick", 0.03 + 0.04 * min(1.0, k / 20))
S.sfx(MONT0 + 4.0, "wind", 0.02, dur=MONT1 - MONT0 - 4.0)
S.set(MONT1 + 0.05, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0), sweat=0.3)
S.sfx(MONT1 + 0.2, "clack", 0.05)
# mirror flex
S.set(T_TURN, "stand", "dead_stare", dur=0.3, back=1.0)
S.camera(T_TURN, *cam(STAND_X - 250, 0.50, fs=1660), 0.5)
S.set(T_FLEX, "dbl_bi", "dead_stare", dur=0.25, back=1.0)
S.sfx(T_FLEX + 0.1, "squeak", 0.03)
S.sfx(T_CRACK, "clack", 0.12); S.sfx(T_CRACK + 0.04, "splat", 0.03); S.shake(T_CRACK, 0.3, 8)
S.set(T_FRONT, "stand", "dead_stare", dur=0.35, back=0.0, look=(0.0, 0.0))
# chalk
S.cut(CUT_CHALK - FR, cam=cam(CHALK_X + 140, 0.56, fs=1640), x=CHALK_X + 220 - 540)
S.set(CUT_CHALK - FR, "stand", "deadpan", dur=0.0, look=(-0.4, 0.3), lid=0.35)
S.set(T_CLAP - 0.2, "clap_hi", "deadpan", dur=0.15, look=(0.0, 0.0), lid=0.4)
S.sfx(T_CLAP, "clap", 0.10); S.sfx(T_CLAP + 0.02, "poof", 0.06)
S.set(T_CLAP + 0.4, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
# the lift
S.cut(CUT_UNDER - FR, cam=cam(SQX, 0.50, fs=1640), x=SQX - 540)
S.set(CUT_UNDER - FR, "bar_rack", "deadpan", dur=0.0, look=(0.0, -0.3), lid=0.3)
S.set(T_LIFT0, "bar_rack", "holding_it", dur=0.2, look=(0.0, -0.5))
S.set(T_LIFT0 + 0.25, "bar_up", "deadpan", dur=T_OVER - T_LIFT0 - 0.25, ease="out", look=(0.0, 0.0), lid=0.3)
S.sfx(T_LIFT0 + 0.2, "whoosh", 0.03, dur=0.5); S.sfx(T_OVER - 0.2, "squeak", 0.04); S.sfx(T_OVER + 0.1, "spring", 0.04)
S.set(T_OVER + 0.3, "bar_up", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.camera(T_OVER, *cam(SQX + 40, 0.52, fs=1620), 0.6)
# skipped leg day
S.set(T_WOB0 + 0.2, "bar_up", "deadpan", dur=0.3, look=(0.2, 1.0), lid=0.1)
S.camera(T_WOB0 + 0.2, *cam(SQX + 360, 0.62, fs=1330), 0.7)
S.set(T_WOB0 + 1.2, "bar_up", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.3), lid=0.1, sweat=0.6)
S.set(T_WOB0 + 1.9, "bar_up", "holding_it", dur=0.5, turn=0.0, look=(0.0, 0.0), sweat=1.0, quiver=1.0, twitch=0.8, eyescale=1.08)
S.camera(T_WOB0 + 1.9, *cam(SQX + 60, 0.54, fs=1600), 0.5)
for k in range(9): S.sfx(T_WOB0 + 0.1 + 0.32 * k - 0.012 * k * k, "thud", 0.05 + 0.006 * k)
S.sfx(T_WOB0 + 0.3, "squeak", 0.02); S.sfx(T_WOB0 + 1.4, "squeak", 0.03)
S.set(T_FOLD - FR, "sit_floor", "deadpan", dur=0.15, ease="snap", look=(0.0, -1.0), lid=0.0, eyescale=1.06)
S.sfx(T_FOLD + 0.1, "thud", 0.1)
S.set(T_FOLD + 0.3, "sit_floor", "deadpan", dur=0.2, look=(0.0, -1.0), lid=0.0)
S.sfx(T_FALL, "whoosh", 0.04, dur=0.3)
S.sfx(T_SLAM, "kaboom", 0.45); S.flash(T_SLAM, 0.35); S.shake(T_SLAM, 0.8, 22)
S.set(T_SLAM + 0.1, "sit_floor", "dead_stare", dur=0.1, ease="snap", look=(0.0, 0.0), lid=0.2)
S.camera(T_SLAM, *cam(SQX + 20, 0.50, fs=1640), 0.4)
S.sfx(T_HISS, "wind", 0.015, dur=T_LAUNCH - T_HISS)
S.set(T_HISS + 0.2, "sit_floor", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.2), lid=0.2)
S.set(T_HISS + 0.8, "sit_floor", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.1, eyescale=1.05)
# PFFFT
S.sfx(T_LAUNCH, "whine", 0.07, dur=CUT_LAND - T_LAUNCH)
S.sfx(T_LAUNCH, "wind", 0.06, dur=CUT_LAND - T_LAUNCH)
S.set(T_LAUNCH, "sit_floor", "dead_stare", dur=0.1, ease="snap", look=(0.0, 0.0), lid=0.0, feet_lag=1.0)
S.camera(T_LAUNCH, *cam(SQX - 1150, 0.46, fs=1660), 0.5)
S.camera(T_LAUNCH + 1.0, *cam(SQX - 1500, 0.46, fs=1660), CUT_LAND - T_LAUNCH - 1.0, "linear")
# landing
S.cut(CUT_LAND - FR, cam=cam(LAND_X + 160, 0.60, fs=1600), x=LAND_X - 540)
S.set(CUT_LAND - FR, "sit_floor", "dead_stare", dur=0.0, look=(0.0, 0.0), lid=0.3, feet_lag=0.0)
S.sfx(CUT_LAND + 0.02, "thud", 0.12); S.shake(CUT_LAND, 0.3, 10)
S.set(CUT_LAND + 0.6, "sit_floor", "dead_stare", dur=0.3, look=(0.5, 0.5), lid=0.3)
S.set(CUT_LAND + 1.0, "sit_floor", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.3)
S.stand(T_STAND - 0.5, face="dead_stare")
S.set(T_LOOKDB, "stand", "deadpan", dur=0.3, turn=0.4, look=(0.7, 1.0), lid=0.3)
S.camera(T_LOOKDB, *cam(LAND_X + 120, 0.66, fs=1540), 0.4)
# the button
S.cut(CUT_BTN - FR, cam=cam(LAND_X + 100, 0.74, fs=1450))
S.set(CUT_BTN - FR, "hold_db", "deadpan", dur=0.0, turn=0.0, look=(0.6, 0.8), lid=0.3, lean=0.10)
S.set(CUT_BTN + 0.6, "hold_db", "dead_stare", dur=0.3, look=(0.0, 0.0), lean=0.10, sweat=0.5)
S.sfx(CUT_BTN + 0.05, "thud", 0.05)
S.sfx(T_DROP2 + 0.25, "clack", 0.08); S.sfx(T_DROP2 + 0.27, "thud", 0.06)
S.set(T_DROP2 + 0.05, "stand", "dead_stare", dur=0.25, look=(0.0, 0.0), lean=0.0, sweat=0.0)

# ---------------------------------------------------------------- the ask (in the gym, by the cracked mirror)
AX = LAND_X
S.cut(CUT_ASK - FR, cam=cam(AX - 160, 0.58, fs=1640), x=AX - 540)
S.x = AX - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0), sweat=0.0, lean=0.0)
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(AX - 140, 0.64, fs=1600), 3.0)
S.blink(4.6, 12.0, 17.9, 30.0, 43.0)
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
        S.render("day057.mp4")

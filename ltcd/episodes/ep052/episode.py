"""Day 52: IG @unique_gurl_0710: "Everyone go to earth and leave a happy life". See BEATS.md.
MOON PARK: he reads the card, looks up at the Earth, slings Bub's LAUNDRY over his shoulder and runs out right; at the edge
of the park (LOW GRAVITY - NO JUMPING) he jumps straight off the moon. Space, re-entry flames, free fall through the clouds:
he yanks the laundry bag open and a giant bedsheet catches the air. He floats down into a little town on Earth (WELCOME TO
EARTH, POP. 8,000,000,000 -> ...001), the sheet drapes over him (a ghost). A HAPPY LIFE list from the hip rolls across the
whole yard: SOLD!, a white picket fence, an instant tree, mailbox / flamingo / BBQ / gnome / lawn chair. He sits. The last box:
EVERYONE. The grown kids walk up with their laundry; a saucer beams HER down; a hug. A self-timer family photo: he slips on a
sock and slides in - FLASH - and Jerry photobombs over the roof. The ask in the front yard.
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
_spec = importlib.util.spec_from_file_location("ep051_episode", os.path.join(HERE, "..", "ep051", "episode.py"))
E51 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E51)
L.render_frame = _RF; L.sign_front = _SF
E50 = E51.E50
E48 = E51.E48

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E48.cam
alien = E48.alien
cap = E50.cap
back_out = E48.back_out
deadpan_pull = E48.deadpan_pull
kid = E51.kid
ADULT = E51.ADULT

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("carry", relb=(650, 800), rhand=(598, 668), rhand_t="grip")
P_("hang", lelb=(455, 680), lhand=(470, 520), relb=(625, 680), rhand=(610, 520), lhand_t="grip", rhand_t="grip",
   lknee=(520, 1310), rknee=(565, 1305), lfoot=(522, 1462), rfoot=(560, 1458), tiptoe=1.0)
P_("flail", lelb=(430, 820), lhand=(380, 700), relb=(650, 820), rhand=(700, 700), lhand_t="open", rhand_t="open",
   lknee=(500, 1290), rknee=(590, 1300), lfoot=(470, 1440), rfoot=(610, 1450), tiptoe=1.0)
P_("yank", lelb=(430, 820), lhand=(380, 700), lhand_t="open", relb=(640, 700), rhand=(640, 560), rhand_t="grip",
   lknee=(500, 1290), rknee=(590, 1300), lfoot=(470, 1440), rfoot=(610, 1450), tiptoe=1.0)
P_("ham_up", relb=(665, 800), rhand=(690, 660), rhand_t="grip")
P_("ham_dn", relb=(690, 990), rhand=(790, 1110), rhand_t="grip", lean=0.05)
P_("slap", relb=(680, 880), rhand=(800, 860), rhand_t="open")
P_("press", relb=(670, 1000), rhand=(780, 1060), rhand_t="poke")
P_("chair", head=(540, 840), neck=(540, 965), hip=(540, 1300), lknee=(470, 1250), rknee=(610, 1250),
   lfoot=(440, FLOOR_Y), rfoot=(640, FLOOR_Y), lelb=(450, 1120), lhand=(420, 1230), relb=(630, 1120), rhand=(660, 1230),
   lfoot_dir=-0.5, rfoot_dir=0.5)

# ================================================================ places
HXB = E51.HXB                          # where day 51 left him (MOON PARK, next to the laundry)
TF51 = E51.T_END - 1.0                 # the park as it was left
EDGE_X = HXB + 3000.0                  # the edge of the park
SPX = 290000000.0                      # space / the sky (screen-space backgrounds)
EX = 300000000.0                       # EARTH: the town
WSIGN_X = EX - 1650.0
SALE_X = EX - 800.0
LAND_X = EX - 250.0                    # him (hip x) on the lawn
HOUSE_X = EX + 700.0
TREE_X = EX + 2150.0
FENCE0, FENCE1 = EX - 1200.0, EX + 3200.0
MAILBOX_X = EX - 1100.0
FLAM_X = EX + 520.0
GNOME_X = EX + 1050.0
BBQ_X = EX + 2850.0
CHAIR_X = EX - 450.0
HXK = EX - 120.0                       # him for the arrivals
HER_X = EX + 230.0
TRIPOD_X = EX - 1350.0
KID_X = [EX + 1150.0, EX + 1550.0, EX + 1950.0, EX + 2350.0]
SLIDE_END = EX + 150.0                 # his hip after the slide (in front of everyone)
SOCK_X = EX - 650.0                    # the sock that trips him
JERRY_X = HOUSE_X + 520.0

# ================================================================ timeline
T_READ = 0.3
T_LOOKE = 2.3; T_US0 = 2.9
T_BAG = 3.3; CUT_SLING = 3.7
RUN0 = 3.9; RUN_D = 0.9
CUT_EDGE = 4.9; T_CROUCH = 5.15; T_JUMP = 5.6
CUT_SPACE = 6.4; T_LOOKD = 7.3; T_US1 = 8.2
CUT_HEAT = 9.2
CUT_SKY = 10.8; T_LOOKD2 = 11.1; T_US2 = 11.8; T_BAGLOOK = 12.3; T_YANK = 12.8; T_SHEET = 13.1; T_NOD = 14.3
CUT_EARTH = 15.0; T_TOUCH = 16.3; T_TICK = 16.5; T_GHOSTUS = 17.2
CUT_OUT = 17.9
PULL_S = 18.3; POP_S = PULL_S + 2.1; UNROLL0, UNROLL1 = POP_S + 0.15, POP_S + 1.0; T_US3 = 21.8
CUT_HOUSE = 22.3; T_SOLD = 22.7; T_US4 = 23.2
CUT_FENCE = 23.7; TAPS = (23.95, 24.35, 24.7); CASCADE0, CASCADE1 = 24.95, 25.7
CUT_TREE = 26.0; T_SEED = 26.25; T_PAT = 26.6; T_TREE = 26.9; T_TREELOOK = 27.25
CUT_YARD = 27.8; POOFS = [(28.0, "mailbox"), (28.35, "flamingo"), (28.65, "gnome"), (28.9, "bbq"), (29.1, "chair")]
CUT_CHAIR = 29.5; T_BIRD = 29.9; T_GLANCE = 30.6
CUT_LIST = 31.0; TICK0, TICK1 = 31.15, 31.75
CUT_BACK = 32.3; T_LL, T_LR, T_US5 = 32.5, 32.9, 33.3
CUT_KIDS = 33.8; KIDS_STOP = 35.0; T_BUBWAVE = 35.1; T_LOOKBAGS = 35.4; T_US6 = 35.9
T_SHADOW = 36.4; SAUCER_DOWN = 37.5; BEAM0 = 37.6; HER0, HER1 = 37.8, 38.8; BEAM1 = 39.0; SAUCER_GONE = 39.6
T_HUG = 39.1; T_MWAH = 39.5; T_SMILE = 39.9
PULL_C = 40.6; POP_C = PULL_C + 2.1
T_PRESS = 43.0; RUN2 = 43.3; T_SLIP = 43.8; FLASH = 44.5
CUT_LIVE = 47.0; T_NUZ = 47.7; T_US7 = 48.4
CUT_ASK = 49.0
T_ASK = 49.2; ASK_HOLD = 6.6
T_END = T_ASK + 6.9 + ASK_HOLD

BOUNDS = [("park", CUT_EDGE), ("edge", CUT_SPACE), ("space", CUT_HEAT), ("heat", CUT_SKY), ("sky", CUT_EARTH)]
def mode(t):
    for name, c in BOUNDS:
        if t < c - FR: return name
    return "earth"

def photo(t): return FLASH - FR <= t < CUT_LIVE - FR
def tw_(t): return min(t, FLASH) if photo(t) else t       # the photo freezes the world

# ================================================================ small props
def laundry_bag(cr, t, x, ytop, s=0.42, sid=52000, open_=0.0):
    """Bub's laundry bag, top of its neck at (x, ytop)."""
    cr.save(); cr.translate(x, ytop + 800 * s); cr.scale(s, s)
    E51.laundry(cr, t, 0, 0, chute=False, sid=sid)
    cr.restore()

def sock(cr, x, y, ang=0.0, s=1.0, col=(0.95, 0.5, 0.6), sid=52100):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_poly(cr, [(-18, -60), (18, -60), (18, 10), (60, 22), (58, 50), (-18, 46)], 3, sid=sid, fill=col)
    sketch_line(cr, [(-18, -44), (18, -44)], 3, sid=sid + 1, amp=0.1, alpha=0.6)
    cr.restore()

def shirt(cr, x, y, ang=0.0, s=1.0, col=(0.45, 0.65, 0.95), sid=52110):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_poly(cr, [(-40, -60), (-90, -30), (-70, 0), (-45, -15), (-45, 70), (45, 70), (45, -15), (70, 0), (90, -30), (40, -60),
                 (15, -45), (-15, -45)], 3, sid=sid, fill=col)
    cr.restore()

SHEET_COL = (0.97, 0.97, 1.0)
def sheet_canopy(cr, x, y, k=1.0, t=0.0, sid=52200):
    """the bedsheet as a parachute: canopy centre-bottom at (x, y); k = how open (0..1)."""
    w = lerp(120, 820, k); h = lerp(80, 430, k)
    wob = 14 * math.sin(t * 7)
    pts = [(x - w, y), (x - w * 0.95, y - h * 0.55), (x - w * 0.6, y - h * 0.95), (x, y - h - wob), (x + w * 0.6, y - h * 0.95),
           (x + w * 0.95, y - h * 0.55), (x + w, y)]
    scal = [(x + w - k2 * w * 2 / 6, y + 26 * math.sin(k2 * 1.3 + t * 9)) for k2 in range(7)]
    sk_poly(cr, pts + scal[1:-1], 6, sid=sid, fill=SHEET_COL, amp=0.3)
    for j in (-2, -1, 0, 1, 2):   # stripes
        sketch_line(cr, [(x + j * w * 0.3, y - h * (0.98 - 0.12 * abs(j))), (x + j * w * 0.38, y + 10)], 5, sid=sid + 3 + j,
                    amp=0.2, color=(0.45, 0.62, 0.92), alpha=0.8)
    return [(x - w, y), (x - w * 0.4, y + 20), (x + w * 0.4, y + 20), (x + w, y)]

def ghost(cr, x, yb, t, look=(0.0, 0.0), sid=52300):
    """him under the sheet."""
    sway = 8 * math.sin(t * 3)
    pts = [(x - 300, yb + 10), (x - 230, yb - 380), (x - 170, yb - 760), (x - 60, yb - 900), (x + 60, yb - 900), (x + 170, yb - 760),
           (x + 230, yb - 380), (x + 300, yb + 10)]
    hem = [(x + 300 - 600 * k / 8, yb + 10 + 22 * math.sin(k * 1.7 + t * 4)) for k in range(9)]
    cr.save(); cr.translate(sway, 0)
    sk_poly(cr, pts + hem[1:-1], 6, sid=sid, fill=SHEET_COL, amp=0.3)
    for j in (-2, -1, 0, 1, 2):
        sketch_line(cr, [(x + j * 90, yb - 880 + 40 * abs(j)), (x + j * 120, yb)], 5, sid=sid + 3 + j, amp=0.2,
                    color=(0.45, 0.62, 0.92), alpha=0.6)
    for d in (-1, 1):
        sk_ell(cr, x + d * 62 + 14 * look[0], yb - 690, 30, 44, 3, sid=sid + 10 + (d > 0), fill=(0.06, 0.06, 0.08))
    # his curl pokes up through the top
    sketch_line(cr, [(x, yb - 900), (x + 8, yb - 950), (x + 34, yb - 962), (x + 38, yb - 938)], 6, sid=sid + 20, amp=0.15)
    cr.restore()

def sheet_flat(cr, x, sid=52400):
    sk_poly(cr, [(x - 420, FLOOR_Y + 30), (x - 300, FLOOR_Y - 40), (x + 330, FLOOR_Y - 30), (x + 440, FLOOR_Y + 36)], 5, sid=sid,
            fill=SHEET_COL, amp=0.4)
    for j in range(4):
        sketch_line(cr, [(x - 300 + 200 * j, FLOOR_Y - 30), (x - 380 + 230 * j, FLOOR_Y + 30)], 4, sid=sid + 1 + j, amp=0.2,
                    color=(0.45, 0.62, 0.92), alpha=0.7)

def welcome_sign(cr, t, sid=52500):
    x = WSIGN_X
    for d in (-1, 1):
        sk_rect(cr, x + d * 280 - 14, FLOOR_Y - 700, x + d * 280 + 14, FLOOR_Y - 20, 3, sid=sid + (d > 0), fill=(0.55, 0.40, 0.28))
    sk_rect(cr, x - 380, FLOOR_Y - 1060, x + 380, FLOOR_Y - 640, 6, sid=sid + 2, fill=(0.30, 0.58, 0.36))
    sk_rect(cr, x - 350, FLOOR_Y - 1032, x + 350, FLOOR_Y - 668, 3, sid=sid + 3, fill=None)
    draw_text(cr, "WELCOME TO", x, FLOOR_Y - 975, 54, color=(255, 255, 255))
    draw_text(cr, "EARTH", x, FLOOR_Y - 880, 96, color=(255, 255, 255))
    k = ramp(t, T_TICK, T_TICK + 0.25)
    num = "8,000,000,000" if t < T_TICK + 0.12 else "8,000,000,001"
    cr.save(); cr.translate(x, FLOOR_Y - 730); cr.scale(1.0, 1.0 - 0.9 * math.sin(math.pi * k))
    draw_text(cr, "POP. " + num, 0, 0, 44, color=(255, 250, 200))
    cr.restore()

def sale_sign(cr, t, sid=52600):
    x = SALE_X
    sketch_line(cr, [(x - 150, FLOOR_Y), (x - 150, FLOOR_Y - 620)], 10, sid=sid, color=(0.35, 0.25, 0.18))
    sketch_line(cr, [(x - 150, FLOOR_Y - 600), (x + 170, FLOOR_Y - 600)], 10, sid=sid + 1, color=(0.35, 0.25, 0.18))
    sk_rect(cr, x - 110, FLOOR_Y - 580, x + 170, FLOOR_Y - 380, 6, sid=sid + 2, fill=(1, 1, 1))
    draw_text(cr, "FOR", x + 30, FLOOR_Y - 530, 50, color=(30, 30, 34))
    draw_text(cr, "SALE", x + 30, FLOOR_Y - 445, 60, color=(30, 30, 34))
    if t >= T_SOLD:
        k = back_out(ramp(t, T_SOLD, T_SOLD + 0.18), 1.6)
        cr.save(); cr.translate(x + 30, FLOOR_Y - 480); cr.rotate(-0.14); cr.scale(max(0.05, k), max(0.05, k))
        sk_rect(cr, -165, -55, 165, 55, 5, sid=sid + 3, fill=(0.88, 0.18, 0.20))
        draw_text(cr, "SOLD!", 0, 0, 78, color=(255, 255, 255))
        cr.restore()

def picket_t(x):
    """when the picket at x pops up."""
    if x < EX - 350: return TAPS[min(2, int((x - FENCE0) // 110))] if x < FENCE0 + 330 else CASCADE0 + (x - FENCE0 - 330) / (EX - 350 - FENCE0 - 330) * 0.15
    return CASCADE0 + 0.15 + (x - (EX - 350)) / (FENCE1 - (EX - 350)) * (CASCADE1 - CASCADE0 - 0.15)

def fence(cr, t, sid=52700):
    yb = FLOOR_Y - 30
    xs = [FENCE0 + 110 * k for k in range(int((FENCE1 - FENCE0) // 110) + 1)]
    shown = [x for x in xs if t >= picket_t(x)]
    if len(shown) >= 2:
        sketch_line(cr, [(shown[0] - 30, yb - 150), (shown[-1] + 30, yb - 150)], 8, sid=sid, color=INKC)
        sketch_line(cr, [(shown[0] - 30, yb - 70), (shown[-1] + 30, yb - 70)], 8, sid=sid + 1, color=INKC)
    for j, x in enumerate(xs):
        t0 = picket_t(x)
        if t < t0: continue
        k = back_out(ramp(t, t0, t0 + 0.15), 1.6)
        h = 250 * k
        sk_poly(cr, [(x - 30, yb), (x - 30, yb - h), (x, yb - h - 40 * k), (x + 30, yb - h), (x + 30, yb)], 4, sid=sid + 2 + j % 9,
                fill=(1, 1, 1), amp=0.3)

def mailbox(cr, x, yb, s=1.0, sid=52800):
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    sk_rect(cr, -14, -380, 14, 0, 3, sid=sid, fill=(0.55, 0.40, 0.28))
    sk_poly(cr, [(-110, -380), (-110, -480), (-80, -530), (80, -530), (110, -480), (110, -380)], 4, sid=sid + 1, fill=(0.30, 0.45, 0.80))
    sketch_line(cr, [(110, -470), (110, -560)], 5, sid=sid + 2, amp=0.1, color=(0.85, 0.2, 0.2))
    sk_rect(cr, 110, -560, 170, -520, 2, sid=sid + 3, fill=(0.9, 0.25, 0.22))
    cr.restore()

def flamingo(cr, x, yb, s=1.0, sid=52810):
    pink = (0.98, 0.52, 0.66)
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    sketch_line(cr, [(-10, 0), (-10, -250)], 5, sid=sid, amp=0.1); sketch_line(cr, [(14, 0), (14, -250)], 5, sid=sid + 1, amp=0.1)
    sk_ell(cr, 0, -300, 110, 66, 4, sid=sid + 2, fill=pink)
    sketch_line(cr, [(70, -320), (90, -420), (60, -520), (90, -560)], 16, sid=sid + 3, amp=0.1, color=pink)
    sketch_line(cr, [(70, -320), (90, -420), (60, -520), (90, -560)], 3, sid=sid + 4, amp=0.1, alpha=0.0)
    sk_circ(cr, 100, -570, 36, 4, sid=sid + 5, fill=pink)
    sk_poly(cr, [(126, -580), (176, -560), (150, -530), (128, -556)], 3, sid=sid + 6, fill=(0.15, 0.15, 0.18))
    sk_circ(cr, 104, -580, 7, 2, sid=sid + 7, fill=(0.05, 0.05, 0.05))
    cr.restore()

def gnome(cr, x, yb, s=1.0, sid=52820):
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    sk_poly(cr, [(-70, 0), (-60, -150), (60, -150), (70, 0)], 4, sid=sid, fill=(0.30, 0.50, 0.85))
    sk_poly(cr, [(-60, -160), (-40, -230), (0, -250), (40, -230), (60, -160), (0, -120)], 4, sid=sid + 1, fill=(1, 1, 1))   # beard
    sk_circ(cr, 0, -255, 34, 3, sid=sid + 2, fill=(0.98, 0.84, 0.72))
    sk_poly(cr, [(-58, -270), (0, -430), (58, -270)], 4, sid=sid + 3, fill=(0.90, 0.22, 0.22))
    sk_circ(cr, 0, -240, 9, 2, sid=sid + 4, fill=(0.95, 0.55, 0.50))
    cr.restore()

def bbq(cr, x, yb, s=1.0, t=0.0, sid=52830):
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    for d in (-1, 0, 1):
        sketch_line(cr, [(d * 70, 0), (d * 30, -260)], 6, sid=sid + d + 1, amp=0.1)
    cr.arc(0, -330, 140, 0, math.pi); cr.close_path(); cr.set_source_rgb(0.12, 0.12, 0.14); cr.fill_preserve()
    cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    sk_poly(cr, [(-150, -340), (-120, -440), (0, -470), (120, -440), (150, -340)], 4, sid=sid + 4, fill=(0.16, 0.16, 0.18))
    for k in range(3):   # a wisp of smoke
        yy = -500 - 80 * k - 40 * ((t * 1.5) % 1.0)
        cr.arc(20 * math.sin(t * 2 + k), yy, 26 + 8 * k, 0, 2 * math.pi)
        cr.set_source_rgba(0.75, 0.75, 0.78, 0.5 - 0.12 * k); cr.fill()
    cr.restore()

def lawn_chair(cr, x, yb, s=1.0, sid=52840):
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    sketch_line(cr, [(-150, 0), (110, -260)], 8, sid=sid, amp=0.1, color=(0.75, 0.75, 0.8))
    sketch_line(cr, [(150, 0), (-110, -260)], 8, sid=sid + 1, amp=0.1, color=(0.75, 0.75, 0.8))
    for k in range(4):
        sk_rect(cr, -170, -560 + k * 75, 170, -505 + k * 75, 3, sid=sid + 2 + k, fill=[(0.30, 0.75, 0.65), (1, 1, 1)][k % 2])
    for k in range(3):
        sk_rect(cr, -170, -250 + k * 60, 170, -200 + k * 60, 3, sid=sid + 8 + k, fill=[(0.30, 0.75, 0.65), (1, 1, 1)][k % 2])
    cr.restore()

def tripod_cam(cr, x, yb, s=1.0, t=0.0, sid=52850):
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    for d in (-1, 0, 1):
        sketch_line(cr, [(d * 130, 0), (0, -560)], 6, sid=sid + d + 1, amp=0.1, color=(0.25, 0.25, 0.28))
    sk_rect(cr, -110, -720, 110, -560, 5, sid=sid + 4, fill=(0.20, 0.20, 0.24))
    sk_circ(cr, 70, -640, 58, 5, sid=sid + 5, fill=(0.35, 0.40, 0.50))
    sk_circ(cr, 70, -640, 30, 3, sid=sid + 6, fill=(0.10, 0.12, 0.18))
    sk_rect(cr, -70, -760, -10, -720, 3, sid=sid + 7, fill=(0.3, 0.3, 0.34))
    on = False
    if T_PRESS <= t < FLASH:
        u = ramp(t, T_PRESS, FLASH, "linear")
        rate = lerp(2.5, 14.0, u * u)
        ph = (t - T_PRESS) * rate
        on = (ph % 1.0) < 0.5
    sk_circ(cr, -70, -660, 18, 3, sid=sid + 8, fill=(1.0, 0.15, 0.1) if on else (0.45, 0.1, 0.1))
    if on:
        cr.arc(-70, -660, 46, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.2, 0.1, 0.3); cr.fill()
    cr.restore()

def saucer_y(t):
    if t < T_SHADOW: return None
    if t < SAUCER_DOWN:
        u = ramp(t, T_SHADOW, SAUCER_DOWN)
        return lerp(FLOOR_Y - 4200, FLOOR_Y - 1900, smooth(u))
    if t < BEAM1 + 0.2: return FLOOR_Y - 1900 + 20 * math.sin(t * 3)
    if t < SAUCER_GONE: return FLOOR_Y - 1900 - 3000 * ramp(t, BEAM1 + 0.2, SAUCER_GONE, "inn")
    return None

def saucer_x(t):
    if t < BEAM1 + 0.2: return HER_X
    return HER_X + 2500 * ramp(t, BEAM1 + 0.2, SAUCER_GONE, "inn")

def saucer(cr, t, sid=52900):
    y = saucer_y(t)
    if y is None: return
    x = saucer_x(t)
    k = smooth(ramp(t, BEAM0, BEAM0 + 0.2)) * (1 - smooth(ramp(t, BEAM1, BEAM1 + 0.2)))
    if k > 0.01:
        cr.move_to(x - 120, y + 60); cr.line_to(x + 120, y + 60); cr.line_to(x + 420, FLOOR_Y + 20); cr.line_to(x - 420, FLOOR_Y + 20)
        cr.close_path(); cr.set_source_rgba(1.0, 0.97, 0.55, 0.45 * k); cr.fill()
    sk_ell(cr, x, y - 70, 200, 150, 5, sid=sid, fill=(0.70, 0.90, 0.95))
    sk_ell(cr, x, y, 520, 110, 6, sid=sid + 1, fill=(0.68, 0.70, 0.76))
    sk_ell(cr, x, y + 30, 300, 50, 4, sid=sid + 2, fill=(0.50, 0.52, 0.58))
    for j in range(6):
        lx = x - 400 + 160 * j
        on = int(t * 8 + j) % 2 == 0
        sk_circ(cr, lx, y + 10 - 20 * math.sin(math.pi * j / 5), 20, 2, sid=sid + 3 + j, fill=(1.0, 0.85, 0.3) if on else (0.6, 0.9, 0.5))

def shadow_sweep(cr, t):
    if T_SHADOW <= t < SAUCER_DOWN + 0.3:
        u = ramp(t, T_SHADOW, SAUCER_DOWN)
        cr.save(); cr.translate(HER_X, FLOOR_Y + 30); cr.scale(1.0, 0.16)
        cr.arc(0, 0, lerp(1400, 600, u), 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(0, 0, 0, 0.18 * smooth(ramp(t, T_SHADOW, T_SHADOW + 0.4))); cr.fill()

# ================================================================ backgrounds
def screen_space(cr):
    cr.save(); cr.identity_matrix()

def earth_disc(cr, ex, ey, eR, rot=0.0):
    cr.arc(ex, ey, eR * 1.08, 0, 2 * math.pi); cr.set_source_rgba(0.45, 0.70, 1.0, 0.25); cr.fill()
    cr.arc(ex, ey, eR, 0, 2 * math.pi); cr.set_source_rgb(0.30, 0.55, 0.88); cr.fill()
    cr.save(); cr.arc(ex, ey, eR, 0, 2 * math.pi); cr.clip()
    rr = random.Random(3)
    for k in range(9):
        a = rr.uniform(0, 2 * math.pi) + rot; d = rr.uniform(0.1, 0.8) * eR
        cr.new_sub_path(); cr.save(); cr.translate(ex + d * math.cos(a), ey + d * math.sin(a)); cr.scale(1.6, 0.8)
        cr.arc(0, 0, rr.uniform(0.10, 0.2) * eR, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.35, 0.68, 0.35, 0.9); cr.fill()
    rr = random.Random(9)
    for k in range(7):
        a = rr.uniform(0, 2 * math.pi) - rot * 1.3; d = rr.uniform(0.1, 0.9) * eR
        cr.new_sub_path(); cr.save(); cr.translate(ex + d * math.cos(a), ey + d * math.sin(a)); cr.scale(2.2, 0.6)
        cr.arc(0, 0, rr.uniform(0.06, 0.12) * eR, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.75); cr.fill()
    cr.restore()
    cr.arc(ex, ey, eR, 0, 2 * math.pi); cr.set_line_width(5); cr.set_source_rgb(*INKC); cr.stroke()

def stars(cr, n, seed, off_y=0.0):
    rr = random.Random(seed)
    for i in range(n):
        x = rr.uniform(0, 1080); y = (rr.uniform(0, 1920) + off_y) % 1920
        cr.rectangle(x, y, 4, 4)
    cr.set_source_rgba(1, 1, 0.92, 0.9); cr.fill()

def space_bg(cr, t):
    screen_space(cr)
    cr.set_source_rgb(0.01, 0.01, 0.05); cr.paint()
    u = ramp(t, CUT_SPACE, CUT_HEAT, "linear")
    stars(cr, 150, 52, off_y=-300 * u)
    # the moon shrinking away (top left), the Earth growing (below)
    mr = lerp(170, 60, u)
    E48.moon_disc(cr, lerp(220, 160, u), lerp(420, 260, u), mr)
    eR = lerp(520, 1500, u ** 1.4)
    earth_disc(cr, 560, lerp(1900, 1650, u) + eR * 0.6, eR, rot=0.2 * u)
    cr.restore()

def heat_bg(cr, t):
    screen_space(cr)
    u = ramp(t, CUT_HEAT, CUT_SKY, "linear")
    cr.set_source_rgb(lerp(0.22, 0.45, u), lerp(0.06, 0.20, u), lerp(0.14, 0.30, u)); cr.paint()
    for i in range(16):   # streaks rushing up
        x = (i * 173 + 37) % 1080
        y = 1920 - ((t * 3600 + i * 431) % 2600)
        sketch_line(cr, [(x, y), (x, y + 420)], 10, sid=53000 + i, amp=0.2, color=(1.0, 0.85, 0.5), alpha=0.6)
    cr.restore()

def fall_speed(t):
    """how fast the clouds go by (px/s, screen)."""
    if t < T_SHEET: return 3400.0
    return lerp(3400.0, 260.0, smooth(ramp(t, T_SHEET, T_SHEET + 0.5)))

def fall_off(t):
    # integral of fall_speed from CUT_SKY
    a = min(t, T_SHEET) - CUT_SKY
    off = 3400 * max(0.0, a)
    if t > T_SHEET:
        n = 12; d = (t - T_SHEET) / n
        off += sum(fall_speed(T_SHEET + (i + 0.5) * d) * d for i in range(n))
    return off

def sky_bg(cr, t):
    screen_space(cr)
    for k in range(12):
        cr.rectangle(0, k * 160, 1080, 161)
        cr.set_source_rgb(*lerp((0.55, 0.76, 0.97), (0.80, 0.91, 0.99), k / 11)); cr.fill()
    off = fall_off(t)
    rr = random.Random(11)
    for i in range(9):
        x = rr.uniform(60, 1020); y0 = rr.uniform(0, 3000); s = rr.uniform(1.4, 2.6)
        y = (y0 - off) % 3000 - 500
        O.draw_cloud(cr, x, y, s=s, alpha=0.95)
    v = fall_speed(t)
    if v > 1000:   # wind lines
        for i in range(10):
            x = (i * 211 + 53) % 1080; y = 1920 - ((t * 4200 + i * 377) % 2400)
            sketch_line(cr, [(x, y), (x, y + 260)], 4, sid=53100 + i, amp=0.2, color=(1, 1, 1), alpha=0.7)
    cr.restore()

def town(cr, t):
    t = tw_(t)
    O.draw_town_world(cr, t, x0=EX - 9000, x1=EX + 9000)
    vx0, vy0, vx1, vy1 = O._visible(cr)
    if t >= FLASH - FR and vx1 > JERRY_X - 1500:
        st = dict(O.DINO); st.update(s=1.8, look=(-0.7, 0.5), smile=1.0, lid=0.0, mouth=0.35, arms=0.0, walk=0.0)
        pitch = 0.0
        if photo(t) or t < CUT_LIVE: pitch = 0.0
        elif t >= T_NUZ: pitch = 0.55 * smooth(ramp(t, T_NUZ, T_NUZ + 0.5))
        O.draw_trex(cr, JERRY_X, st, t, face=-1, pitch=pitch)
    O.draw_house_front(cr, HOUSE_X, yb=FLOOR_Y - 100, t=t)
    if vx0 < WSIGN_X + 500: welcome_sign(cr, t)
    if t >= CUT_TREE - FR + (T_TREE - CUT_TREE):
        k = back_out(ramp(t, T_TREE, T_TREE + 0.3), 1.4)
        O.draw_tree(cr, TREE_X, yb=FLOOR_Y - 60, t=t, h=max(60, 1000 * k))
    fence(cr, t)
    sale_sign(cr, t)
    for t0, name in POOFS:
        if t < t0 + 0.05: continue
        k = max(0.05, back_out(ramp(t, t0 + 0.05, t0 + 0.25), 1.6))
        if name == "mailbox": mailbox(cr, MAILBOX_X, FLOOR_Y, k)
        if name == "flamingo": flamingo(cr, FLAM_X, FLOOR_Y, k)
        if name == "gnome": gnome(cr, GNOME_X, FLOOR_Y, k)
        if name == "bbq": bbq(cr, BBQ_X, FLOOR_Y, k, t)
        if name == "chair": lawn_chair(cr, CHAIR_X, FLOOR_Y, k)
    if t >= POP_C: tripod_cam(cr, TRIPOD_X, FLOOR_Y, 1.0, t)
    shadow_sweep(cr, t)

def park(cr, t):
    E51.park_world(cr, TF51)
    vx0, vy0, vx1, vy1 = O._visible(cr)
    if vx1 > EDGE_X - 700:   # LOW GRAVITY - NO JUMPING
        x = EDGE_X + 350
        sk_rect(cr, x - 14, FLOOR_Y - 700, x + 14, FLOOR_Y, 3, sid=53200, fill=(0.55, 0.40, 0.28))
        sk_rect(cr, x - 260, FLOOR_Y - 980, x + 260, FLOOR_Y - 680, 5, sid=53201, fill=(0.98, 0.95, 0.85))
        draw_text(cr, "LOW GRAVITY", x, FLOOR_Y - 905, 46, color=(60, 60, 70))
        draw_text(cr, "NO JUMPING", x, FLOOR_Y - 770, 60, color=(190, 50, 50))

def world(cr, t):
    m = mode(t)
    if m in ("park", "edge"): park(cr, t)
    elif m == "space": space_bg(cr, t)
    elif m == "heat": heat_bg(cr, t)
    elif m == "sky": sky_bg(cr, t)
    else: town(cr, t)

# ================================================================ the family
def kid_pos(i, t):
    """(x, hop) of grown kid i on Earth."""
    if t < CUT_KIDS - FR: return None
    u = ramp(t, CUT_KIDS + 0.1 * i, KIDS_STOP + 0.1 * i, "linear")
    x = lerp(KID_X[i] + 2400, KID_X[i], smooth(u) if u < 1 else 1.0)
    hop = 30 * abs(math.sin((t - CUT_KIDS) * 7 + i)) * (1 - ramp(t, KIDS_STOP + 0.1 * i - 0.1, KIDS_STOP + 0.1 * i + 0.1))
    return x, hop

def her_pos(t):
    if t < HER0: return None
    if t < HER1:
        u = smooth(ramp(t, HER0, HER1))
        return HER_X, lerp(FLOOR_Y - 1500, FLOOR_Y, u)
    return HER_X, FLOOR_Y

def draw_family(cr, t, p, ly):
    t = tw_(t)
    if mode(t) != "earth" or ly != "back": return
    neck = p["neck"]
    torso = (neck[0], neck[1] + 120)
    ph = photo(t + 0.0) or t >= FLASH
    for i in range(4):
        kp = kid_pos(i, t)
        if kp is None: continue
        x, hop = kp
        reach = (x + 70 * ADULT * 0.4, FLOOR_Y - 140 * ADULT * 0.4) if not ph else None
        look = (-0.8, 0.4)
        if i == 0 and T_BUBWAVE <= t < T_BUBWAVE + 1.0:
            reach = (x - 260, FLOOR_Y - 1000 + 60 * math.sin(t * 14))
        if ph: look = (0.0, 0.25)
        if t >= CUT_LIVE - FR and not photo(t): look = (0.6, -1.0)
        smile = 0.6 if ph else 0.35
        kid(cr, t, i, x, FLOOR_Y - hop, ADULT, False, look=look, reach=reach, cap_on=False, smile=smile)
        # their laundry: carried in, then dropped at their feet
        if t < KIDS_STOP + 0.4:
            hx, hy = reach if reach is not None else (x + 120, FLOOR_Y - 300)
            if i == 0 and T_BUBWAVE <= t: hx, hy = x + 140, FLOOR_Y - 260
            laundry_bag(cr, t, hx + 10, hy - 30 - hop, s=0.36, sid=53300 + 20 * i)
        else:
            laundry_bag(cr, t, x + 330, FLOOR_Y - 800 * 0.36, s=0.36, sid=53300 + 20 * i)
    hp = her_pos(t)
    if hp is not None:
        x, yf = hp
        reach = None; glow = 0.0; sm = 0.5
        if T_HUG <= t < CUT_ASK - FR and not ph: reach = (torso[0] + 40, torso[1])
        if T_MWAH - 0.25 <= t < T_MWAH + 0.4: glow = 1.0
        if ph: sm = 1.0; glow = 0.6
        look = (-0.9, -0.2) if t < FLASH else ((0.0, 0.2) if ph else (0.5, -1.0))
        if t >= CUT_ASK - FR: look = (-0.6, 0.0); reach = None
        alien(cr, x, yf, 1.25, look=look, reach=reach, glow=glow, smile=sm, sid=48000)
    saucer(cr, t)

def his_cap(cr, t, p):
    if mode(t) in ("earth",) and T_TOUCH - 0.02 <= t < CUT_OUT - FR: return
    hx, hy = p["head"]
    cap(cr, hx, hy - 112, s=1.2, ang=p.get("tilt", 0.0) - 0.08)

def props_main(cr, t, p, ly):
    m = mode(t)
    hx, hy = p["head"]
    if m == "park":
        if ly == "back":
            if t < CUT_SLING - FR: E51.laundry(cr, t, HXB + 560, FLOOR_Y, chute=False)
            else: laundry_bag(cr, t, p["rhand"][0] + 120, p["rhand"][1] - 40, s=0.42)
    if m == "edge" and ly == "back":
        laundry_bag(cr, t, p["rhand"][0] + 120, p["rhand"][1] - 40, s=0.42)
        if T_JUMP <= t < T_JUMP + 0.6:
            q = ramp(t, T_JUMP, T_JUMP + 0.6)
            for j in range(5):
                O.draw_smoke_puff(cr, EDGE_X - 400 + 200 * j, FLOOR_Y - 40 - 60 * q, 70 + 90 * q, alpha=0.7 * (1 - q), dark=-0.3)
    if m in ("space", "heat") and ly == "back":
        laundry_bag(cr, t, p["rhand"][0] + 120, p["rhand"][1] - 40, s=0.42)
    if m == "heat" and ly == "front":   # re-entry flames stream up off him
        cx, cy = p["head"]
        for j, dx in enumerate((-80, 0, 80, 260)):
            base = (cx + dx, cy - 120 if j < 3 else p["rhand"][1] - 300)
            pts = [base] + [(base[0] + 25 * math.sin(t * 20 + j + k), base[1] - 100 * k) for k in range(1, 5)]
            O.draw_flames(cr, pts, t, w=95 if j < 3 else 70)
    if m == "sky":
        if ly == "back" and t < T_SHEET:
            laundry_bag(cr, t, p["rhand"][0] + 60 if t < T_YANK else p["rhand"][0] + 20, p["rhand"][1] - 40, s=0.42)
        if ly == "front" and t >= T_YANK:
            if t < T_SHEET + 0.1:   # the bag bursts
                q = ramp(t, T_YANK, T_SHEET + 0.1)
                L.burst_lines(cr, p["rhand"][0], p["rhand"][1] - 150, q, r0=90, r1=260, n=10, sid=53400)
            k = back_out(ramp(t, T_SHEET, T_SHEET + 0.35), 1.3) if t >= T_SHEET else 0.0
            if k > 0:
                lh, rh = p["lhand"], p["rhand"]
                cx = (lh[0] + rh[0]) / 2
                corners = sheet_canopy(cr, cx, lh[1] - lerp(80, 620, min(1.0, k)), min(1.15, k), t)
                sketch_line(cr, [corners[0], lh], 3, sid=53410, amp=0.1); sketch_line(cr, [corners[1], lh], 3, sid=53411, amp=0.1)
                sketch_line(cr, [corners[2], rh], 3, sid=53412, amp=0.1); sketch_line(cr, [corners[3], rh], 3, sid=53413, amp=0.1)
            # the laundry flying out (it goes up past him: he's falling slower now)
            rr = random.Random(4)
            for j in range(9):
                a = rr.uniform(-2.6, -0.5); sp = rr.uniform(500, 1100)
                d = (t - T_YANK)
                x = p["rhand"][0] + math.cos(a) * sp * d + 40 * math.sin(t * 5 + j)
                y = p["rhand"][1] - 150 + math.sin(a) * sp * d + 120 * d * d
                (sock if j % 2 else shirt)(cr, x, y, ang=t * 3 + j, s=1.0,
                                           col=[(0.95, 0.5, 0.6), (0.45, 0.65, 0.95), (0.98, 0.85, 0.3)][j % 3], sid=53420 + 3 * j)
    if m == "earth":
        tt = tw_(t)
        draw_family(cr, t, p, ly)
        if ly == "back":
            if CUT_OUT - FR <= tt: sheet_flat(cr, LAND_X + 650)
            if tt >= T_TOUCH: sock(cr, SOCK_X, FLOOR_Y - 20, ang=1.3, s=1.0) if tt < T_SLIP else None
            for j, (sx, sa) in enumerate(((EX - 1050, 0.4), (EX + 1650, -1.2), (EX + 3000, 2.0))):
                if tt >= T_TOUCH + 0.3: sock(cr, sx, FLOOR_Y - 20, ang=sa, s=1.0, col=[(0.45, 0.65, 0.95), (0.98, 0.85, 0.3), (0.95, 0.5, 0.6)][j],
                                             sid=53500 + 3 * j)
            scroll(cr, tt, p)
        if ly == "front":
            if CUT_EARTH - FR <= t < T_TOUCH:   # floating down under the sheet
                lh, rh = p["lhand"], p["rhand"]
                cx = (lh[0] + rh[0]) / 2
                corners = sheet_canopy(cr, cx, lh[1] - 480, 0.95, t)
                sketch_line(cr, [corners[0], lh], 3, sid=53410, amp=0.1); sketch_line(cr, [corners[1], lh], 3, sid=53411, amp=0.1)
                sketch_line(cr, [corners[2], rh], 3, sid=53412, amp=0.1); sketch_line(cr, [corners[3], rh], 3, sid=53413, amp=0.1)
            if T_TOUCH <= t < CUT_OUT - FR:
                u = ramp(t, T_TOUCH, T_TOUCH + 0.4)
                if u < 1:   # the sheet settling over him
                    cr.save(); cr.translate(LAND_X, FLOOR_Y); cr.scale(1.0 + 1.2 * (1 - u), 0.3 + 0.7 * u); cr.translate(-LAND_X, -FLOOR_Y)
                    ghost(cr, LAND_X, FLOOR_Y, t, look=(0.0, 0.0)); cr.restore()
                else:
                    lk = (0.0, 0.0) if t < T_GHOSTUS else (0.0, 0.0)
                    ghost(cr, LAND_X, FLOOR_Y, t, look=lk)
            if T_SLIP <= t < T_SLIP + 0.35:
                L.burst_lines(cr, p["lfoot"][0], p["lfoot"][1] - 40, (t - T_SLIP) / 0.35, r0=60, r1=150, n=8, sid=53600)
            if T_MWAH <= t < T_MWAH + 0.6 and not photo(t):
                q = ramp(t, T_MWAH, T_MWAH + 0.6)
                draw_text(cr, "MWAH", hx + 40, hy - 230 - 80 * q, 130, color=(230, 80, 140))
            if T_TREE <= t < T_TREE + 0.4:
                q = ramp(t, T_TREE, T_TREE + 0.4)
                for j in range(6):
                    O.draw_smoke_puff(cr, TREE_X - 500 + 200 * j, FLOOR_Y - 60 - 60 * q, 70 + 90 * q, alpha=0.6 * (1 - q), dark=-0.3)
            for t0, name in POOFS:
                if t0 <= t < t0 + 0.35:
                    x = {"mailbox": MAILBOX_X, "flamingo": FLAM_X, "gnome": GNOME_X, "bbq": BBQ_X, "chair": CHAIR_X}[name]
                    O.draw_smoke_puff(cr, x, FLOOR_Y - 250, 160 + 200 * ramp(t, t0, t0 + 0.35), alpha=0.8 * (1 - ramp(t, t0, t0 + 0.35)), dark=-0.3)
            if CUT_FENCE - FR <= t < CASCADE0 + 0.2:   # the hammer
                pass
    if ly == "front" and not (mode(t) == "earth" and T_TOUCH - 0.02 <= t < CUT_OUT - FR):
        his_cap(cr, t, p)
    if mode(t) == "earth" and CUT_FENCE - FR <= t < CUT_TREE - FR and ly == "front":
        mx, my = p["rhand"]
        ang = math.atan2(my - p["relb"][1], mx - p["relb"][0])
        cr.save(); cr.translate(mx, my); cr.rotate(ang - math.pi / 2)
        sk_rect(cr, -10, -20, 10, 120, 3, sid=53700, fill=(0.62, 0.42, 0.24))
        sk_rect(cr, -55, 110, 55, 160, 4, sid=53701, fill=(0.35, 0.35, 0.40))
        cr.restore()
    if mode(t) == "earth" and CUT_TREE - FR <= t < T_PAT and ly == "front" and t >= T_SEED:
        q = ramp(t, T_SEED, T_SEED + 0.3)
        sk_ell(cr, p["rhand"][0] + 10, lerp(p["rhand"][1] + 30, FLOOR_Y - 10, q), 12, 16, 2, sid=53710, fill=(0.55, 0.38, 0.22))

def scroll(cr, t, p):
    """the HAPPY LIFE list: held, then unrolled across the yard."""
    if t < POP_S: return
    if t < UNROLL0:
        mx, my = p["rhand"]
        sk_rect(cr, mx - 110, my - 40, mx + 110, my + 20, 4, sid=53800, fill=(0.99, 0.97, 0.88))
        return
    u = ramp(t, UNROLL0, UNROLL1, "out")
    if t < CUT_HOUSE - FR:
        mx, my = p["rhand"]
    else:
        mx, my = LAND_X + 60, FLOOR_Y - 340
    yb = FLOOR_Y + 60
    L_ = 7000 * u
    # paper: from his hand down to the floor, then along the floor to the right
    drop = yb - my
    seg = min(L_, drop)
    pts = [(mx - 70, my), (mx + 70, my), (mx + 70, my + seg), (mx - 70, my + seg)]
    sk_poly(cr, pts, 4, sid=53801, fill=(0.99, 0.97, 0.88), amp=0.3)
    for j in range(int(seg // 60)):
        sketch_line(cr, [(mx - 50, my + 40 + 60 * j), (mx + (20 if j % 3 else 45), my + 40 + 60 * j)], 3, sid=53810 + j % 9,
                    amp=0.2, alpha=0.6)
    if L_ > drop:
        run = L_ - drop
        sk_poly(cr, [(mx - 70, yb - 30), (mx + 70 + run, yb - 30), (mx + 70 + run, yb + 50), (mx - 70, yb + 50)], 4, sid=53820,
                fill=(0.99, 0.97, 0.88), amp=0.3)
        if u < 1: sk_circ(cr, mx + 70 + run, yb + 10, 48, 4, sid=53821, fill=(0.99, 0.97, 0.88))
        for j in range(int(run // 120)):
            xx = mx + 30 + 120 * j
            sketch_line(cr, [(xx, yb - 5), (xx + 70, yb - 5)], 3, sid=53830 + j % 9, amp=0.2, alpha=0.5)
    if t < CUT_HOUSE - FR:
        sk_rect(cr, mx - 90, my - 30, mx + 90, my + 10, 4, sid=53840, fill=(0.86, 0.72, 0.50))
        cr.save(); cr.translate(mx, my + 170); cr.rotate(math.pi / 2)
        draw_text(cr, "HAPPY LIFE", 0, 0, 58, color=(40, 40, 60)); cr.restore()

# ================================================================ overlays
LIST = ["A HOUSE", "A FENCE", "A TREE", "A MAILBOX", "A FLAMINGO", "A GNOME", "A BBQ", "A CHAIR", "EVERYONE"]
def list_overlay(cr, t):
    if not (CUT_LIST - FR <= t < CUT_BACK - FR): return
    cr.set_source_rgb(0.99, 0.97, 0.88); cr.paint()
    sketch_line(cr, [(150, 0), (150, 1920)], 4, sid=54000, amp=0.2, color=(0.9, 0.4, 0.4))
    for j in range(16):
        sketch_line(cr, [(0, 330 + 110 * j), (1080, 330 + 110 * j)], 2, sid=54001 + j % 9, amp=0.3, color=(0.6, 0.75, 0.95), alpha=0.6)
    draw_text(cr, "HAPPY LIFE", 470, 420, 84, color=(40, 40, 60))
    for j, item in enumerate(LIST):
        y = 545 + 112 * j
        bx = 230
        sk_rect(cr, bx - 34, y - 34, bx + 34, y + 34, 4, sid=54020 + j, fill=(1, 1, 1))
        draw_text(cr, item, 300, y, 64, color=(40, 40, 60) if item != "EVERYONE" else (200, 50, 50), anchor="left")
        if j < len(LIST) - 1:
            tk = TICK0 + (TICK1 - TICK0) * j / (len(LIST) - 2)
            if t >= tk:
                k = ramp(t, tk, tk + 0.08)
                pts = [(bx - 26, y), (bx - 6, y + 24), (bx + 40, y - 40)]
                sketch_line(cr, pts[:2] if k < 0.5 else pts, 9, sid=54040 + j, amp=0.1, color=(0.15, 0.55, 0.25))
    # the camera creeps toward the empty box
    if t > TICK1 + 0.2 and int(t * 4) % 2 == 0:
        y = 545 + 112 * (len(LIST) - 1)
        sk_rect(cr, 230 - 48, y - 48, 230 + 48, y + 48, 6, sid=54060, fill=None)

def photo_overlay(cr, t):
    if not photo(t): return
    k = ramp(t, FLASH + 0.05, FLASH + 0.35)
    x0, y0, x1, y1 = 70, 380, 1010, 1430
    cr.rectangle(0, 0, 1080, 1920); cr.rectangle(x1, y0, x0 - x1, y1 - y0)   # outside the photo (even-odd)
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.set_source_rgba(0.12, 0.10, 0.10, 0.92 * k); cr.fill()
    cr.set_fill_rule(cairo.FILL_RULE_WINDING)
    # the white polaroid border
    if k > 0:
        b = 34; bb = 190
        cr.set_source_rgba(1, 1, 1, k)
        cr.rectangle(x0 - b, y0 - b, x1 - x0 + 2 * b, b); cr.fill()
        cr.rectangle(x0 - b, y0, b, y1 - y0); cr.fill()
        cr.rectangle(x1, y0, b, y1 - y0); cr.fill()
        cr.rectangle(x0 - b, y1, x1 - x0 + 2 * b, bb); cr.fill()
        if k > 0.9:
            draw_text(cr, "HOME", 540, y1 + 95, 92, color=(50, 50, 70))

def flash_overlay(cr, t):
    if FLASH <= t < FLASH + 0.35:
        cr.set_source_rgba(1, 1, 1, 1 - ramp(t, FLASH, FLASH + 0.35)); cr.paint()

# ================================================================ his body hooks
def xform(p, pivot, ang, dx=0.0, dy=0.0):
    cx, cy = pivot
    c, s_ = math.cos(ang), math.sin(ang)
    for k in L.JOINTS:
        ox, oy = p[k][0] - cx, p[k][1] - cy
        p[k] = (cx + ox * c - oy * s_ + dx, cy + ox * s_ + oy * c + dy)
    p["lag"] = 0.0
    p["nowalk"] = 1.0

def shift(p, dx, dy):
    for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
    p["nowalk"] = 1.0

def hook_post(t, p):
    m = mode(t)
    if m == "edge" and t >= T_JUMP:
        u = t - T_JUMP
        shift(p, 0, -(4200 * u + 600 * u * u))
    if m == "space":
        hip = p["hip"]
        ang = 0.35 * math.sin((t - CUT_SPACE) * 1.3)
        xform(p, hip, ang, 0, -380 + 30 * math.sin(t * 1.7))
    if m == "heat":
        shift(p, 10 * math.sin(t * 40), -150)
    if m == "sky":
        bob = 0 if t >= T_SHEET else 14 * math.sin(t * 30)
        dy = -380 if t < T_SHEET else lerp(-380, -150, smooth(ramp(t, T_SHEET, T_SHEET + 0.6)))
        shift(p, bob, dy + 6 * math.sin(t * 2))
    if m == "earth":
        if t < T_TOUCH:
            u = ramp(t, CUT_EARTH, T_TOUCH, "linear")
            shift(p, 0, -800 * (1 - u) + 10 * math.sin(t * 2))
        if T_TOUCH <= t < CUT_OUT - FR:
            p["show"] = 0.0
        if CUT_CHAIR - FR <= t < CUT_LIST:
            pass
    if m == "earth" and T_SLIP <= t < CUT_LIVE - FR:
        u = ramp(t, T_SLIP, FLASH, "out") if t < FLASH else 1.0
        tt = min(t, FLASH)
        hop = 120 * math.sin(math.pi * ramp(tt, T_SLIP, T_SLIP + 0.3)) if tt < T_SLIP + 0.3 else 0.0
        shift(p, 0, -hop)
    return p

def hook_pre(t, p):
    m = mode(t)
    if m == "sky" and T_SHEET <= t < T_SHEET + 0.6:
        p["curl"] = p.get("curl", 0.0) + 1.2 * math.sin((t - T_SHEET) * 20) * (1 - ramp(t, T_SHEET, T_SHEET + 0.6))
    if m in ("space",):
        p["curl"] = p.get("curl", 0.0) + 0.5 * math.sin(t * 2)
    if m in ("heat",) or (m == "sky" and t < T_SHEET):
        p["curl"] = p.get("curl", 0.0) - 1.1 + 0.2 * math.sin(t * 40)
    if m == "earth" and T_TREE <= t < T_TREE + 0.8:
        p["curl"] = p.get("curl", 0.0) - 1.3 * (1 - ramp(t, T_TREE + 0.3, T_TREE + 0.8))
    if m == "earth" and T_MWAH <= t < T_MWAH + 0.6:
        p["curl"] = p.get("curl", 0.0) + 1.3 * math.sin((t - T_MWAH) * 22) * (1 - ramp(t, T_MWAH, T_MWAH + 0.6))
    if m == "earth" and CUT_CHAIR - FR <= t < CUT_BACK + 1.5 and t < CUT_KIDS - FR:
        pass
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=HXB - 540)
S.auto_blinks = True
S.floor = False
S.card("unique_gurl_0710", "Everyone go to earth and leave a happy life", "0", t0=0.3)
CAM_A = cam(HXB + 220, 0.56, fs=1520)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_pre)
S.background(world)
S.prop(props_main)
S.overlays.insert(0, photo_overlay)
S.overlays.insert(0, list_overlay)
S.overlays.insert(0, flash_overlay)

# ---------------------------------------------------------------- A: MOON PARK
S.read_card(T_READ, react="deadpan", lines=2)
S.set(T_LOOKE, "stand", "deadpan", dur=0.25, turn=-0.1, look=(-1.0, -1.0), lid=0.25)
S.set(T_LOOKE + 0.3, "stand", "deadpan", dur=0.35, turn=-0.35, look=(-1.0, -1.0), lid=0.2, tilt=0.08)
S.set(T_US0, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.set(T_BAG, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.4), lid=0.35)
S.cut(CUT_SLING - FR, cam=cam(HXB + 200, 0.56, fs=1520))
S.set(CUT_SLING - FR, "carry", "deadpan", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.sfx(CUT_SLING, "pat", 0.05)
S.set(RUN0 - 0.05, "carry", "deadpan", dur=0.1, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, HXB + 1500 - 540, RUN_D)
S.camera(RUN0, *cam(HXB + 1300, 0.56, fs=1520), RUN_D, "linear")
S.sfx(RUN0, "whoosh", 0.03, dur=0.4)

# ---------------------------------------------------------------- B: the edge of the park: jump
S.cut(CUT_EDGE - FR, cam=cam(EDGE_X + 120, 0.52, fs=1520), x=EDGE_X - 540)
S.set(CUT_EDGE - FR, "carry", "deadpan", dur=0.0, turn=0.3, look=(0.8, -0.6), lid=0.3)
S.set(T_CROUCH, "crouch", "deadpan", dur=0.3, turn=0.0, look=(0.0, -1.0), lid=0.3, relb=(650, 900), rhand=(600, 780), rhand_t="grip")
S.sfx(T_JUMP, "boing", 0.08); S.sfx(T_JUMP, "whoosh", 0.06, dur=0.6)
S.set(T_JUMP - FR, "carry", "deadpan", dur=0.06, ease="snap", look=(0.0, -1.0), lid=0.3, stretch=0.3, nowalk=1.0)
S.shake(T_JUMP, 0.3, 8)

# ---------------------------------------------------------------- C: space
S.cut(CUT_SPACE - FR, cam=cam(SPX, 0.62, fs=1560), x=SPX - 540)
S.set(CUT_SPACE - FR, "carry", "deadpan", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.35, nowalk=1.0, lfoot=(470, 1440), lknee=(500, 1290), tiptoe=1.0)
S.set(T_LOOKD, "carry", "deadpan", dur=0.4, look=(0.0, 1.0), lid=0.2, nowalk=1.0, lfoot=(470, 1440), lknee=(500, 1290), tiptoe=1.0)
S.set(T_US1, "carry", "dead_stare", dur=0.3, look=(0.0, 0.0), nowalk=1.0, lfoot=(470, 1440), lknee=(500, 1290), tiptoe=1.0)
S.sfx(CUT_SPACE, "wind", 0.02, dur=2.6)

# ---------------------------------------------------------------- D: re-entry
S.cut(CUT_HEAT - FR, cam=cam(SPX, 0.66, fs=1560))
S.set(CUT_HEAT - FR, "carry", "holding_it", dur=0.0, look=(0.0, 0.0), sweat=0.6, nowalk=1.0, tiptoe=1.0)
S.set(CUT_HEAT + 0.6, "carry", "holding_it", dur=0.8, look=(0.0, 0.0), sweat=1.0, quiver=0.8, nowalk=1.0, tiptoe=1.0)
S.sfx(CUT_HEAT, "rumble", 0.12, dur=CUT_SKY - CUT_HEAT); S.shake(CUT_HEAT, CUT_SKY - CUT_HEAT, 9)
S.sfx(CUT_HEAT, "simmer", 0.04, dur=1.5)

# ---------------------------------------------------------------- E: free fall, the sheet
S.cut(CUT_SKY - FR, cam=cam(SPX, 0.62, fs=1560))
S.set(CUT_SKY - FR, "flail", "deadpan", dur=0.0, look=(0.0, 0.0), lid=0.4, nowalk=1.0)
S.sfx(CUT_SKY, "wind", 0.08, dur=T_SHEET - CUT_SKY)
S.set(T_LOOKD2, "flail", "deadpan", dur=0.3, look=(0.0, 1.0), lid=0.15, nowalk=1.0)
S.set(T_US2, "flail", "dead_stare", dur=0.3, look=(0.0, 0.0), nowalk=1.0)
S.set(T_BAGLOOK, "flail", "deadpan", dur=0.3, turn=0.3, look=(1.0, -0.6), lid=0.3, nowalk=1.0)
S.set(T_YANK - 0.15, "yank", "deadpan", dur=0.15, ease="snap", look=(0.6, -1.0), lid=0.35, nowalk=1.0)
S.sfx(T_YANK, "zip", 0.05); S.sfx(T_YANK + 0.05, "poof", 0.08)
S.sfx(T_SHEET, "whoosh", 0.10, dur=0.5); S.sfx(T_SHEET + 0.05, "thud", 0.08)
S.set(T_SHEET, "hang", "deadpan", dur=0.12, ease="snap", look=(0.0, -1.0), lid=0.6, stretch=0.25, nowalk=1.0)
S.set(T_SHEET + 0.4, "hang", "deadpan", dur=0.4, look=(0.0, -0.6), lid=0.35, nowalk=1.0)
S.set(T_NOD - 0.3, "hang", "dead_stare", dur=0.3, look=(0.0, 0.0), nowalk=1.0)
S.nod(T_NOD, 1)
S.camera(T_SHEET, *cam(SPX, 0.50, fs=1560), 0.8)

# ---------------------------------------------------------------- F: EARTH. landing
S.cut(CUT_EARTH - FR, cam=cam(LAND_X - 550, 0.42, fs=1560), x=LAND_X - 540)
S.set(CUT_EARTH - FR, "hang", "deadpan", dur=0.0, look=(-0.6, 0.6), lid=0.35, nowalk=1.0)
S.set(15.8, "hang", "deadpan", dur=0.4, look=(0.0, 1.0), lid=0.3, nowalk=1.0)
S.set(T_TOUCH - 0.05, "stand", "deadpan", dur=0.1, look=(0.0, 0.0), lid=0.35)
S.sfx(T_TOUCH, "pat", 0.05); S.sfx(T_TOUCH + 0.05, "whoosh", 0.03, dur=0.3)
S.sfx(T_TICK, "ding", 0.04)
S.camera(T_TOUCH, *cam(LAND_X - 500, 0.48, fs=1540), 1.2)
S.cut(CUT_OUT - FR, cam=cam(LAND_X + 120, 0.56, fs=1520))
S.set(CUT_OUT - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.sfx(CUT_OUT, "whoosh", 0.03, dur=0.2)

# the HAPPY LIFE list
deadpan_pull(S, PULL_S, "list", lambda cr, x, y, s, t, p: None, (0, 0), held=True, narrow_w=40)
S.sfx(UNROLL0, "slide_down", 0.03, dur=0.8); S.sfx(UNROLL0 + 0.3, "whoosh", 0.03, dur=0.6)
S.set(UNROLL0, "stand", "deadpan", dur=0.3, turn=0.2, look=(0.3, 1.0), lid=0.3, relb=(660, 930), rhand=(720, 880), rhand_t="grip")
S.set(UNROLL0 + 0.6, "stand", "deadpan", dur=0.4, turn=0.4, look=(1.0, 0.6), lid=0.3, relb=(660, 930), rhand=(720, 880), rhand_t="grip")
S.camera(UNROLL0, *cam(LAND_X + 700, 0.40, fs=1540), 0.8)
S.set(T_US3, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), relb=(660, 930), rhand=(720, 880), rhand_t="grip")

# item 1: the house
S.cut(CUT_HOUSE - FR, cam=cam(SALE_X + 250, 0.52, fs=1520), x=SALE_X - 350 - 540)
S.set(CUT_HOUSE - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, -0.3), lid=0.35)
S.set(T_SOLD - 0.15, "slap", "deadpan", dur=0.15, ease="snap", turn=0.5, look=(1.0, -0.3), lid=0.4)
S.sfx(T_SOLD, "thud", 0.08); S.shake(T_SOLD, 0.2, 6)
S.set(T_US4, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# item 2: the fence
S.cut(CUT_FENCE - FR, cam=cam(FENCE0 + 700, 0.50, fs=1520), x=FENCE0 + 250 - 540)
S.set(CUT_FENCE - FR, "ham_up", "deadpan", dur=0.0, turn=-0.4, look=(-0.8, 0.6), lid=0.4)
for tp in TAPS:
    S.set(tp - 0.12, "ham_dn", "deadpan", dur=0.12, ease="snap", turn=-0.4, look=(-0.8, 0.6), lid=0.4)
    S.set(tp + 0.12, "ham_up", "deadpan", dur=0.18, turn=-0.4, look=(-0.8, 0.6), lid=0.4)
    S.sfx(tp, "tok", 0.06)
S.camera(CASCADE0, *cam(EX + 600, 0.34, fs=1560), 0.7)
for k in range(10): S.sfx(CASCADE0 + 0.075 * k, "tok", 0.025)
S.set(CASCADE0 + 0.1, "ham_up", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.3), lid=0.3)

# item 3: the tree
S.cut(CUT_TREE - FR, cam=cam(TREE_X - 150, 0.40, fs=1560), x=TREE_X - 420 - 540)
S.set(CUT_TREE - FR, "crouch", "deadpan", dur=0.0, turn=0.4, look=(0.6, 0.8), lid=0.4)
S.set(T_PAT, "crouch", "deadpan", dur=0.12, ease="snap", turn=0.4, look=(0.6, 0.8), lid=0.4, rhand=(640, 1440), relb=(620, 1250))
S.sfx(T_PAT, "pat", 0.05)
S.set(T_TREE - 0.05, "stand", "deadpan", dur=0.1, ease="snap", turn=0.2, look=(0.4, -0.3), lid=0.7, lean=-0.06)
S.sfx(T_TREE, "kaboom", 0.08); S.sfx(T_TREE + 0.05, "whoosh", 0.06, dur=0.5); S.shake(T_TREE, 0.3, 8)
S.set(T_TREELOOK, "stand", "deadpan", dur=0.4, turn=0.3, look=(0.5, -1.0), lid=0.25)

# the yard fills up
S.cut(CUT_YARD - FR, cam=cam(EX + 600, 0.30, fs=1600), x=EX - 50 - 540)
S.set(CUT_YARD - FR, "stand", "deadpan", dur=0.0, turn=-0.4, look=(-1.0, 0.3), lid=0.4)
for j, (t0, name) in enumerate(POOFS):
    S.sfx(t0, "poof", 0.06); S.sfx(t0 + 0.05, "pop", 0.04)
    x = {"mailbox": MAILBOX_X, "flamingo": FLAM_X, "gnome": GNOME_X, "bbq": BBQ_X, "chair": CHAIR_X}[name]
    rt = x > EX - 50
    S.set(t0 + 0.02, "point_right" if rt else "point_left", "deadpan", dur=0.08, ease="snap", turn=0.6 if rt else -0.6,
          look=(1.0 if rt else -1.0, 0.3), lid=0.4)

# he sits
S.cut(CUT_CHAIR - FR, cam=cam(CHAIR_X + 350, 0.42, fs=1540), x=CHAIR_X - 540)
S.set(CUT_CHAIR - FR, "chair", "deadpan", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.camera(CUT_CHAIR, *cam(CHAIR_X + 200, 0.50, fs=1520), 1.4, "linear")
S.sfx(T_BIRD, "twinkle", 0.02); S.sfx(T_BIRD + 0.25, "twinkle", 0.015)
S.set(T_GLANCE, "chair", "deadpan", dur=0.3, turn=0.2, look=(0.6, 1.0), lid=0.3)

S.cut(CUT_LIST - FR)
for j in range(len(LIST) - 1):
    S.sfx(TICK0 + (TICK1 - TICK0) * j / (len(LIST) - 2), "tick", 0.04)
S.sfx(TICK1 + 0.3, "boop", 0.03)

S.cut(CUT_BACK - FR, cam=cam(CHAIR_X + 200, 0.50, fs=1520))
S.set(CUT_BACK - FR, "chair", "deadpan", dur=0.0, turn=0.2, look=(0.6, 1.0), lid=0.3)
S.set(T_LL, "chair", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, 0.0), lid=0.35)
S.set(T_LR, "chair", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.0), lid=0.35)
S.set(T_US5, "chair", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))

# ---------------------------------------------------------------- G: everyone
S.cut(CUT_KIDS - FR, cam=cam(EX + 1000, 0.33, fs=1600), x=HXK - 540)
S.set(CUT_KIDS - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, -0.4), lid=0.3)
for k in range(8): S.sfx(CUT_KIDS + 0.15 * k, "step", 0.03)
S.sfx(T_BUBWAVE, "boop", 0.03)
S.set(T_LOOKBAGS, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.7), lid=0.35)
S.set(T_US6, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.sfx(T_SHADOW, "whine", 0.03, dur=SAUCER_DOWN - T_SHADOW); S.sfx(BEAM0, "twinkle", 0.04); S.sfx(HER1, "pat", 0.04)
S.camera(T_SHADOW, *cam(EX + 300, 0.30, fs=1600), 0.8)
S.set(T_SHADOW + 0.3, "stand", "deadpan", dur=0.4, turn=0.2, look=(0.5, -1.0), lid=0.2)
S.set(HER1 - 0.2, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.2), lid=0.3)
S.camera(HER1, *cam(EX - 50, 0.50, fs=1520), 0.6)
S.set(T_HUG + 0.1, "stand", "deadpan", dur=0.2, ease="snap", turn=0.2, look=(1.0, -0.3), lid=0.45, stretch=-0.1)
S.sfx(T_MWAH, "pop", 0.06); S.sfx(T_MWAH + 0.05, "spring", 0.03)
S.set(T_MWAH + 0.1, "stand", "surprised", dur=0.15, look=(0.6, -0.2), eyescale=1.08)
S.set(T_SMILE, "stand", "happy", dur=0.6, turn=0.0, look=(0.0, 0.0), smile=0.55)
S.sfx(SAUCER_GONE - 0.5, "whoosh", 0.04, dur=0.5)

# the family photo
HXT = TRIPOD_X - 330
S.cut(PULL_C - 0.2 - FR, cam=cam(TRIPOD_X + 100, 0.46, fs=1520), x=HXT - 540)
S.set(PULL_C - 0.2 - FR, "stand", "happy", dur=0.0, look=(0.0, 0.0), smile=0.3)
deadpan_pull(S, PULL_C, "tripod", lambda cr, x, y, s, t, p: None, (TRIPOD_X, FLOOR_Y), held=False, narrow_w=40)
S.set(T_PRESS - 0.15, "press", "deadpan", dur=0.15, ease="snap", turn=-0.5, look=(-1.0, 0.0), lid=0.35)
S.sfx(T_PRESS, "boop", 0.05)
S.set(T_PRESS + 0.15, "stand", "deadpan", dur=0.12, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN2, SOCK_X + 30 - 540, T_SLIP - RUN2)
S.camera(RUN2, *cam(EX + 800, 0.32, fs=1600), 0.5)
tt = T_PRESS + 0.05
while tt < FLASH:
    S.sfx(tt, "blink", 0.03)
    tt += lerp(0.4, 0.07, ramp(tt, T_PRESS, FLASH) ** 2)
S.set(T_SLIP, "lie_back", "surprised", dur=0.12, ease="snap", look=(0.6, 0.0), nowalk=1.0)
S.xkeys.append((T_SLIP, SLIDE_END - 540, FLASH - T_SLIP, "out")); S.x = SLIDE_END - 540
S.sfx(T_SLIP, "squeak", 0.05); S.sfx(T_SLIP + 0.05, "skid", 0.05, dur=0.6)
S.set(FLASH - 0.12, "lie_back", "laughing", dur=0.12, ease="snap", look=(0.6, 0.0), nowalk=1.0)
S.sfx(FLASH, "clack", 0.08); S.sfx(FLASH + 0.02, "twinkle", 0.03)
S.cut(FLASH - FR, cam=cam(EX + 850, 0.40, fs=1250))
S.set(FLASH - FR, "lie_back", "laughing", dur=0.0, look=(0.6, 0.0), nowalk=1.0)

# live: Jerry
S.cut(CUT_LIVE - FR, cam=cam(EX + 900, 0.30, fs=1600))
S.set(CUT_LIVE - FR, "lie_back", "deadpan", dur=0.0, look=(0.6, -1.0), lid=0.3, nowalk=1.0)
S.sfx(CUT_LIVE + 0.2, "boing", 0.03)
S.sfx(T_NUZ + 0.4, "pat", 0.05)
S.set(T_US7, "lie_back", "happy", dur=0.4, look=(-0.6, 0.0), smile=0.5, nowalk=1.0)

# ---------------------------------------------------------------- the ask (the front yard)
AX = EX - 120
S.cut(CUT_ASK - FR, cam=cam(AX + 260, 0.50, fs=1520), x=AX - 540)
S.x = AX - 540
S.set(CUT_ASK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(AX + 240, 0.55, fs=1500), 3.0)
S.blink(8.6, 21.0, 26.0, 34.6)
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
        S.render("day052.mp4")

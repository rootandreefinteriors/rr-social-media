"""Day 68: TikTok @parrothaircut: "He 1v1 LeBron James." See BEATS.md.
THE BOULEVARD (famous people still flat on the carpet): he reads the card and runs out right.
THE COURT (night streetball court, a TACO TUESDAY truck): #23 in a headband swishes a shot over his head, it bounces into
his hands. NEXT BUCKET WINS. Steal (he keeps dribbling air), the finger spin, the chase-down block into the taco truck (a
taco comes back), dribbled around until he's dizzy. The free-throw-line takeoff in slow motion - he holds up the taco,
LeBron snatches it mid-air, the ball drops to him. A granny shot to space and back as a meteor: SWISH-KABOOM. ? WINS on
the board, the headband (too big), the rest of the taco, the burning net drops. The ask on the court.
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
from ltcd import ramp, lerp, FLOOR_Y, Track, pulse
from ink import smooth, sketch_line, draw_text, back_out

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep067_episode", os.path.join(HERE, "..", "ep067", "episode.py"))
E67 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E67)
L.render_frame = _RF; L.sign_front = _SF
E66 = E67.E66; E63 = E67.E63
NPC = E63.NPC

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
WHITE = (0.98, 0.98, 0.97); BLACK = (0.10, 0.10, 0.12)
PURPLE = (0.42, 0.18, 0.55); GOLD = (0.98, 0.80, 0.22)
CHALK = (0.95, 0.95, 0.92)
cam = E67.cam
R = C.HEAD_R
BR = 46                                   # ball radius
BFLOOR = FLOOR_Y - BR

# ================================================================ places
HX2 = E67.HX2                              # where day 67 left him on THE BOULEVARD
CT = 1200000000.0                          # THE COURT
HB = CT - 900                              # backboard x (hoop faces right)
RIM = O.hoop_rim(HB)                       # rim centre
RIMX = RIM[0] + 0                          # CT - 780
HX = CT + 100                              # him on the court (body centre)
LB0 = CT + 850                            # LeBron's first spot
BOARD = (CT - 560, FLOOR_Y - 840, CT - 60, FLOOR_Y - 520)   # the chalkboard on the fence
TRK0, TRK1 = CT + 1650, CT + 2750          # the taco truck
WIN = (CT + 1850, CT + 2250, FLOOR_Y - 900, FLOOR_Y - 640)    # its serving window
WINC = ((WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2)

# ================================================================ timeline
T_READ = 0.3; LOOKR = 1.35; RUN0 = 1.55; RUN_D = 0.9
CUT1 = 2.55; SKID = 3.0
SHOT0 = 3.2; SWISH = 4.1; BNC = 4.35; CATCH0 = 4.8
LB_TURN = 5.0; BECKON = 5.5; POINT_B = 6.1; LOOK_B = 6.3; LOOK_US1 = 6.8
DRIB0 = 7.5; DEF0 = 7.4; STEAL = 8.75; STEAL1 = 8.95; AIR1 = 9.7
SPIN0 = 9.3; PASS0 = 10.2; PASS1 = 10.6
TURN_H = 10.9; SET2 = 11.2; REL2 = 11.6; LEAP0 = 11.7; BLOCK = 12.0; LAND0 = 12.35; HIT_TRK = 12.45
TACO0 = 12.9; TACO1 = 13.6; BOUT0 = 13.2; BOUT1 = 13.9
TACO_LOOK = 13.95; LOOK_US2 = 14.5
CIRC0 = 15.1; CIRC1 = 18.2; DIZZY1 = 19.4
BACK0 = 19.5; BACK1 = 20.1; CALL = 20.2; RUNUP0 = 20.5; TAKEOFF = 21.0
SLOW0 = 21.3; SLOW1 = 22.7; LAND1 = 23.4
TACO_UP = 21.9; EYES_TACO = 22.3; GRAB = 22.7
BALL_DROP1 = 23.8
GRANNY0 = 24.8; LAUNCH = 25.3
CUT_SKY = 25.8; CUT_BACK = 28.6
WRIST = 29.3; LOOK_US3 = 29.9; WHISTLE = 30.5; DOT0 = 31.0; STOP_CHEW = 31.5
MET0 = 32.15; BOOM = 32.5; CLEAR = 34.6
JAW = 35.2; LBW0 = 35.9; CHALK0 = 36.5; CHALK1 = 37.4; LBW1 = 37.6
BAND_OFF = 38.3; BAND_ON = 38.9; SLIDE0 = 39.3; SLIDE1 = 40.1; LOOK_DOWN = 40.3; LOOK_US4 = 40.8
OFFER = 41.0; TAKE = 42.0; BITE = 42.85; NET_DROP = 43.6
CUT_ASK = 44.6
T_ASK = 44.75; ASK_HOLD = 9.6
T_END = T_ASK + 6.9 + ASK_HOLD

def in_bv(t): return t < CUT1 - FR
def in_court(t): return t >= CUT1 - FR
def in_sky(t): return CUT_SKY - FR <= t < CUT_BACK - FR

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
CR = L.POSES["crouch"]
P_("catch", lelb=(440, 980), lhand=(430, 900), relb=(640, 980), rhand=(650, 900), lhand_t="open", rhand_t="open")
P_("hold_ball", lelb=(450, 1020), lhand=(490, 955), relb=(630, 1020), rhand=(590, 955), lhand_t="open", rhand_t="open")
P_("dribble", relb=(660, 1040), rhand=(700, 1150), rhand_t="open")
P_("shoot_set", lelb=(450, 820), lhand=(500, 600), relb=(620, 830), rhand=(580, 590), lhand_t="open", rhand_t="open")
P_("shoot_rel", lelb=(470, 650), lhand=(470, 450), relb=(600, 640), rhand=(560, 420), lhand_t="open", rhand_t="open")
P_("taco_look", relb=(660, 1000), rhand=(640, 900), rhand_t="grip")
P_("taco_up", relb=(690, 690), rhand=(660, 430), rhand_t="grip")
P_("taco_hold", relb=(660, 1000), rhand=(630, 920), rhand_t="grip")
P_("taco_bite", relb=(680, 880), rhand=(600, 720), rhand_t="grip")
P_("granny_low", **{**CR, "lelb": (470, 1150), "lhand": (510, 1270), "relb": (610, 1150), "rhand": (570, 1270),
                    "lhand_t": "open", "rhand_t": "open"})
P_("granny_up", lelb=(470, 680), lhand=(500, 470), relb=(610, 680), rhand=(580, 470), lhand_t="open", rhand_t="open")
# LeBron (NPC-local coords; facing left = toward him / the hoop)
P_("lb_shoot", lelb=(460, 700), lhand=(500, 470), relb=(620, 680), rhand=(560, 440), lhand_t="open", rhand_t="open")
P_("lb_follow", lelb=(470, 760), lhand=(420, 640), relb=(500, 620), rhand=(390, 500), lhand_t="open", rhand_t="point")
P_("lb_beckon", lelb=(420, 960), lhand=(350, 880), lhand_t="open")
P_("lb_point_board", lelb=(420, 760), lhand=(330, 620), lhand_t="point")
P_("lb_defend", **{**CR, "lelb": (380, 920), "lhand": (250, 860), "relb": (700, 920), "rhand": (830, 860),
                   "lhand_t": "open", "rhand_t": "open"})
P_("lb_swipe", **{**CR, "lelb": (380, 1060), "lhand": (250, 1120), "relb": (700, 920), "rhand": (830, 860),
                  "lhand_t": "open", "rhand_t": "open"})
P_("lb_spin", relb=(660, 820), rhand=(650, 640), rhand_t="point", lelb=(450, 1000), lhand=(500, 1100))
P_("lb_pass", lelb=(430, 1000), lhand=(340, 1020), lhand_t="open")
P_("lb_hold", lelb=(450, 1020), lhand=(490, 955), relb=(630, 1020), rhand=(590, 955), lhand_t="open", rhand_t="open")
P_("lb_drib", relb=(660, 1040), rhand=(700, 1150), rhand_t="open")
P_("lb_block", lelb=(460, 620), lhand=(400, 400), relb=(640, 900), rhand=(700, 1000), lhand_t="open",
   lknee=(470, 1250), lfoot=(530, 1380), rknee=(610, 1300), rfoot=(690, 1440), nowalk=1.0)
P_("lb_fly", relb=(470, 640), rhand=(400, 470), rhand_t="open", lelb=(470, 960), lhand=(430, 1060), lhand_t="open",
   lknee=(470, 1200), lfoot=(530, 1340), rknee=(610, 1300), rfoot=(700, 1420), nowalk=1.0)
P_("lb_grab", relb=(470, 640), rhand=(400, 470), rhand_t="open", lelb=(500, 1080), lhand=(560, 1220), lhand_t="grip",
   lknee=(470, 1200), lfoot=(530, 1340), rknee=(610, 1300), rfoot=(700, 1420), nowalk=1.0)
P_("lb_eat", lelb=(450, 900), lhand=(500, 730), lhand_t="grip")
P_("lb_wrist", lelb=(450, 900), lhand=(500, 730), lhand_t="grip", relb=(650, 960), rhand=(600, 900), rhand_t="fist")
P_("lb_chalk", relb=(680, 880), rhand=(800, 860), rhand_t="grip", lelb=(450, 900), lhand=(500, 730), lhand_t="grip")
P_("lb_band", relb=(660, 640), rhand=(600, 560), rhand_t="grip", lelb=(450, 900), lhand=(500, 730), lhand_t="grip")
P_("lb_give_band", lelb=(450, 900), lhand=(500, 730), lhand_t="grip", relb=(430, 780), rhand=(330, 760), rhand_t="grip",
   lean=-0.10)
P_("lb_offer", lelb=(420, 950), lhand=(320, 900), lhand_t="grip")

# ================================================================ LeBron
LB = NPC(LB0, "lb_shoot", "deadpan", s=1.4, hair="bald", turn=-0.6, look=(-1.0, -0.6), lid=0.3)
def lk(t, body, face="deadpan", dur=0.25, ease="smooth", **kw):
    kw.setdefault("turn", -0.6); kw.setdefault("look", (-1.0, 0.0)); kw.setdefault("lid", 0.35)
    LB.key(t, body, face, dur=dur, ease=ease, **kw)
lk(SHOT0, "lb_follow", "deadpan", dur=0.12, look=(-1.0, -0.6))
lk(SWISH + 0.2, "stand", "smug", dur=0.4, look=(-1.0, 0.0), lid=0.3)
lk(LB_TURN, "stand", "smug", dur=0.3, look=(-1.0, 0.0), lid=0.3, smile=0.4)
lk(BECKON, "lb_beckon", "smug", dur=0.25, lid=0.3, smile=0.4)
lk(POINT_B, "lb_point_board", "smug", dur=0.25, ease="back", look=(-0.6, -0.8), lid=0.3, smile=0.3)
lk(POINT_B + 0.75, "stand", "smug", dur=0.3, lid=0.3, smile=0.3)
LB.move(DEF0, CT + 500, 0.5, ease="out")
lk(DEF0 + 0.45, "lb_defend", "deadpan", dur=0.25, look=(-0.8, 0.4))
lk(STEAL - 0.08, "lb_swipe", "deadpan", dur=0.08, ease="snap", look=(-0.8, 0.6))
lk(STEAL1, "lb_hold", "smug", dur=0.2, lid=0.3, smile=0.4)
LB.move(STEAL1, CT + 620, 0.3, ease="out")
lk(SPIN0, "lb_spin", "smug", dur=0.25, ease="back", look=(0.4, -0.8), lid=0.3, smile=0.5)
lk(PASS0 - 0.1, "lb_pass", "smug", dur=0.12, look=(-1.0, 0.2), lid=0.3, smile=0.4)
lk(PASS1, "stand", "smug", dur=0.3, lid=0.3)
LB.move(PASS1, CT + 700, 0.4, ease="smooth")
lk(LEAP0 - 0.25, "crouch", "deadpan", dur=0.15, look=(-1.0, -0.5))
LB.move(LEAP0, CT - 250, LAND0 - LEAP0, ease="smooth", walk=False)
lk(LEAP0, "lb_block", "deadpan", dur=0.12, ease="back", look=(-1.0, -0.7))
lk(LAND0 - 0.05, "crouch", "smug", dur=0.08, ease="snap", look=(0.8, -0.2), turn=0.6)
lk(LAND0 + 0.25, "stand", "smug", dur=0.3, look=(1.0, -0.3), turn=0.6, lid=0.3)
lk(BOUT1 - 0.25, "lb_hold", "smug", dur=0.25, look=(1.0, -0.2), turn=0.6, lid=0.3)
lk(14.3, "lb_hold", "deadpan", dur=0.15, look=(1.0, 0.2), turn=0.5, lid=0.1, eyescale=1.08)      # sees the taco
lk(14.8, "lb_hold", "smug", dur=0.25, look=(1.0, 0.0), turn=0.6, lid=0.3)
lk(CIRC0 - 0.1, "lb_drib", "smug", dur=0.2, lid=0.3, smile=0.4)
LB.walks.append((CIRC0, CIRC1, 1.0))
lk(CIRC1, "lb_drib", "smug", dur=0.2, look=(1.0, 0.0), turn=0.6, lid=0.3, smile=0.5)
LB.move(BACK0, CT + 1500, BACK1 - BACK0, ease="smooth", run=1.0)
lk(BACK1, "lb_drib", "deadpan", dur=0.2, look=(-1.0, 0.0))
lk(CALL, "point_left", "deadpan", dur=0.2, ease="back", look=(-1.0, 0.0))
lk(CALL + 0.3, "lb_drib", "deadpan", dur=0.15, look=(-1.0, 0.0))
LB.move(RUNUP0, CT + 1050, TAKEOFF - RUNUP0, ease="inn", run=1.0)
lk(TAKEOFF - 0.05, "lb_fly", "deadpan", dur=0.15, look=(-1.0, -0.2))
LB.move(TAKEOFF, CT + 700, SLOW0 - TAKEOFF, ease="linear", walk=False)
LB.move(SLOW0, CT + 50, SLOW1 - SLOW0, ease="linear", walk=False)
LB.move(SLOW1, CT - 600, LAND1 - SLOW1, ease="linear", walk=False)
lk(EYES_TACO, "lb_fly", "shocked", dur=0.12, ease="snap", look=(0.2, 1.0), eyescale=1.2, open=0.3)
lk(GRAB - 0.08, "lb_grab", "happy", dur=0.08, ease="snap", look=(0.2, 1.0), eyes="normal", smile=0.6)
lk(LAND1 - 0.05, "crouch", "happy", dur=0.08, ease="snap", eyes="closed", smile=0.6, turn=0.0)
lk(LAND1 + 0.3, "lb_eat", "happy", dur=0.3, eyes="closed", smile=0.5, turn=0.2, look=(0.0, 0.0))
LB.move(LAND1 + 0.4, CT - 280, 0.7, ease="smooth")
lk(25.4, "lb_eat", "deadpan", dur=0.25, turn=0.0, look=(0.0, -1.0), lid=0.3)                  # watches it go up
lk(CUT_BACK - FR, "lb_eat", "deadpan", dur=0.0, turn=0.0, look=(0.0, -1.0), lid=0.3)
lk(WRIST, "lb_wrist", "deadpan", dur=0.25, turn=0.2, look=(0.5, 0.8), lid=0.4)
lk(WRIST + 0.6, "lb_eat", "deadpan", dur=0.25, turn=0.0, look=(0.0, -1.0), lid=0.35)
lk(STOP_CHEW, "lb_eat", "deadpan", dur=0.15, turn=0.0, look=(-0.2, -1.0), lid=0.0, eyescale=1.1)
lk(BOOM + 0.05, "lb_eat", "shocked", dur=0.1, ease="snap", turn=-0.5, look=(-1.0, 0.0), eyescale=1.2, lean=0.08)
lk(BOOM + 0.8, "lb_eat", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.3), lid=0.2, lean=0.0)
lk(JAW, "lb_eat", "shocked", dur=0.2, turn=-0.5, look=(-1.0, 0.4), open=0.9, mouth="o", eyescale=1.1)
lk(LBW0, "lb_eat", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.3), lid=0.35)
LB.move(LBW0, CT - 640, 0.6, ease="smooth")
lk(CHALK0 - 0.1, "lb_chalk", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.6), lid=0.4)
lk(CHALK1, "lb_eat", "deadpan", dur=0.25, turn=-0.5, look=(-1.0, 0.0), lid=0.35)
LB.move(LBW1 - 0.1, CT + 440, 0.6, ease="smooth")
lk(BAND_OFF, "lb_band", "deadpan", dur=0.25, turn=-0.4, look=(-1.0, 0.2), lid=0.35)
lk(BAND_ON - 0.3, "lb_give_band", "proud", dur=0.3, turn=-0.6, look=(-1.0, 0.4), lid=0.35, smile=0.3)
lk(SLIDE0 + 0.2, "lb_eat", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.7), lid=0.4)
lk(OFFER, "lb_offer", "proud", dur=0.3, ease="back", turn=-0.6, look=(-1.0, 0.0), lid=0.35, smile=0.3)
lk(TAKE + 0.1, "arms_crossed", "smug", dur=0.35, turn=-0.4, look=(-1.0, 0.0), lid=0.3, smile=0.3)
LB.move(CUT_ASK - FR, CT + 520, 0.001, walk=False)
lk(CUT_ASK - FR, "arms_crossed", "smug", dur=0.0, turn=-0.4, look=(-1.0, 0.0), lid=0.3, smile=0.3)
LB.blinks = [1.0, 5.9, 9.9, 16.0, 19.0, 26.5, 30.2, 34.0, 37.9, 41.7, 47.0, 52.0, 57.5]
LB.K.sort(key=lambda k: k[0]); LB.X.sort(key=lambda k: k[0]); LB.done()

def circ_theta(t):
    u = ramp(t, CIRC0, CIRC1, "linear")
    return math.pi + 6 * math.pi * (u * u)
RAD = 350

def lb_lift(t, x):
    if LEAP0 <= t < LAND0:
        u = (t - LEAP0) / (LAND0 - LEAP0); return 430 * math.sin(math.pi * u)
    if TAKEOFF <= t < LAND1:
        u = (CT + 1050 - x) / 1650.0; return 570 * math.sin(math.pi * min(1.0, max(0.0, u)))
    return 0.0

def lb_state(t):
    """LeBron's pose (NPC-local scaled later), body x, lift, front?"""
    p, x = LB.pose_at(t)
    front = False
    if CIRC0 <= t < CIRC1:
        th = circ_theta(t); nx = HX + RAD * math.cos(th)
        d = nx - x
        p = dict(p)
        for j in C.JOINTS: p[j] = (p[j][0] + d, p[j][1])
        x = nx
        mv = -math.sin(th)                     # + = moving right
        p["turn"] = 0.6 if mv > 0 else -0.6; p["look"] = (1.0 if mv > 0 else -1.0, 0.1)
        front = math.sin(th) < 0
    if (LAND1 + 0.3 <= t < JAW) or (LBW0 <= t < OFFER):
        if not (STOP_CHEW <= t < BOOM + 0.8):
            p = dict(p); p["open"] = 0.15 + 0.15 * math.sin(t * 13); p["mouth"] = "o"
    return p, x, lb_lift(t, x), front

def lb_world(t, pt):
    p, x, lift, _ = lb_state(t)
    return (x + (pt[0] - x) * LB.s, FLOOR_Y + (pt[1] - FLOOR_Y) * LB.s - lift)

def beard(cr, p):
    hx, hy = p["head"]
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    cr.arc(0, 0, R - 2, 0, 2 * math.pi); cr.clip()
    cr.new_path()
    cr.arc(0, 0, R + 4, math.radians(8), math.radians(172))
    cr.arc_negative(0, R * 0.08, R * 0.80, math.radians(168), math.radians(12))
    cr.close_path(); cr.set_source_rgb(0.16, 0.12, 0.10); cr.fill()
    cr.restore()
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    cr.arc(0, 0, R, math.radians(8), math.radians(172)); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    cr.restore()

def draw_lb(cr, t, want_front):
    if not in_court(t) or in_sky(t): return
    p, x, lift, front = lb_state(t)
    if front != want_front: return
    cr.save(); cr.translate(0, -lift)
    cr.translate(x, FLOOR_Y); cr.scale(LB.s, LB.s); cr.translate(-x, -FLOOR_Y)
    q = dict(p); q["larm_over"] = q["rarm_over"] = 1.0
    if lift < 1: L.draw_shadow(cr, x, scale=0.9)
    C.draw_guy(cr, t, q, LB.blink(t))
    O.draw_jersey(cr, q, "23", col=PURPLE, trim=GOLD)
    C.draw_arm_over(cr, q, "l"); C.draw_arm_over(cr, q, "r")
    beard(cr, q)
    if t < BAND_OFF + 0.15:
        O.draw_headband(cr, q)
    L.draw_grips(cr, q)
    cr.restore()
    if lift > 1:
        cr.save(); cr.translate(x, FLOOR_Y); cr.scale(1.0 - lift / 1400, 1.0); cr.translate(-x, -FLOOR_Y)
        L.draw_shadow(cr, x, scale=0.9); cr.restore()

# ================================================================ the ball
def his_hands_mid(p): return ((p["lhand"][0] + p["rhand"][0]) / 2, (p["lhand"][1] + p["rhand"][1]) / 2 - 10)
def arc_(t, t0, t1, a, b, h):
    u = ramp(t, t0, t1, "linear")
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u) - h * 4 * u * (1 - u))
def dribble(t, t0, hand, period=0.42):
    k = ((t - t0) / period) % 1.0
    d = 1 - abs(1 - 2 * k)
    return (hand[0], lerp(hand[1] + 40, BFLOOR, d * d * (3 - 2 * d)))
def bounce_to(t, t0, t1, a, b, hmid=260):
    """a -> floor (mid) -> b."""
    tm = (t0 + t1) / 2; m = ((a[0] + b[0]) / 2, BFLOOR)
    if t < tm:
        u = ramp(t, t0, tm, "linear"); return (lerp(a[0], m[0], u), lerp(a[1], m[1], u * u))
    u = ramp(t, tm, t1, "linear"); return (lerp(m[0], b[0], u), lerp(m[1], b[1], 1 - (1 - u) ** 2))

# his pose at fixed key times (for aiming the ball); filled by a hook each frame too
_HP = {}
def lb_hand(t, side="r", up=0):
    p, x, lift, _ = lb_state(t)
    h = p["rhand" if side == "r" else "lhand"]
    return lb_world(t, (h[0], h[1] - up))

SHOT_A = None
def ball_pos(t, p):
    """the ball's centre (world) or None. p = his live pose."""
    if t < CUT1 - FR: return None
    if t < SHOT0:
        return lb_hand(t, "r", 40)
    if t < SWISH:
        a = lb_world(SHOT0, (LB.pose_at(SHOT0)[0]["rhand"][0], LB.pose_at(SHOT0)[0]["rhand"][1] - 40))
        return arc_(t, SHOT0, SWISH, a, (RIMX, RIM[1] - 10), 520)
    if t < BNC:
        u = ramp(t, SWISH, BNC, "linear"); return (RIMX + 60 * u, lerp(RIM[1] - 10, BFLOOR, u * u))
    if t < CATCH0:
        hm = his_hands_mid(p)
        return arc_(t, BNC, CATCH0, (RIMX + 60, BFLOOR), hm, 380)
    if t < DRIB0:
        return his_hands_mid(p)
    if t < STEAL:
        return dribble(t, DRIB0, (p["rhand"][0] + 10, p["rhand"][1]))
    if t < STEAL1:
        a = (p["rhand"][0] + 10, BFLOOR - 60)
        return arc_(t, STEAL, STEAL1, a, lb_hand(t, "l", 40), 60)
    if t < SPIN0 + 0.15:
        return lb_hand(t, "l", 40)
    if t < PASS0:
        return lb_hand(t, "r", 60)
    if t < PASS1:
        return bounce_to(t, PASS0, PASS1, lb_hand(PASS0, "l", 30), his_hands_mid(p))
    if t < SET2:
        return his_hands_mid(p)
    if t < REL2:
        return his_hands_mid(p)
    if t < BLOCK:
        a = his_hands_mid(p) if t < REL2 + FR else None
        a = _HP.get("rel", (HX + 20, 400))
        bp = lb_hand(BLOCK, "l", 50)
        return arc_(t, REL2, BLOCK, a, bp, 120)
    if t < HIT_TRK:
        bp = lb_hand(BLOCK, "l", 50); u = ramp(t, BLOCK, HIT_TRK, "linear")
        return (lerp(bp[0], WINC[0], u), lerp(bp[1], WINC[1], u) - 120 * 4 * u * (1 - u))
    if t < BOUT0: return None
    if t < BOUT1:
        return arc_(t, BOUT0, BOUT1, WINC, lb_hand(BOUT1, "l", 40), 300)
    if t < CIRC0 - 0.1:
        return lb_hand(t, "l", 40)
    if t < TAKEOFF - 0.1:
        return dribble(t, CIRC0 - 0.1, lb_world(t, LB.pose_at(t)[0]["rhand"]) if not (CIRC0 <= t < CIRC1) else lb_rhand_circ(t), 0.3)
    if t < GRAB + 0.05:
        return lb_hand(t, "r", 50)
    if t < BALL_DROP1:
        a = lb_hand(GRAB + 0.05, "r", 50)
        return bounce_to(t, GRAB + 0.05, BALL_DROP1, a, his_hands_mid(p))
    if t < LAUNCH:
        return his_hands_mid(p)
    if t < CUT_SKY:
        a = _HP.get("launch", (HX, 500))
        u = ramp(t, LAUNCH, CUT_SKY, "linear")
        return (a[0] - 40 * u, a[1] - 3200 * u)
    if t < DOT0: return None
    if t < BOOM:
        u = ramp(t, DOT0, BOOM, "linear") ** 2.2
        return (lerp(RIMX - 450, RIMX, u), lerp(RIM[1] - 1250, RIM[1] + 40, u))
    if t < BOOM + 0.25:
        u = ramp(t, BOOM, BOOM + 0.25, "linear"); return (RIMX, lerp(RIM[1] + 40, FLOOR_Y + 10, u))
    return (RIMX, FLOOR_Y + 10)

def lb_rhand_circ(t):
    p, x, lift, _ = lb_state(t)
    return lb_world(t, p["rhand"])

def draw_ball(cr, t, p):
    b = ball_pos(t, p)
    if b is None: return
    ang = t * 6.0
    if SPIN0 + 0.15 <= t < PASS0 - 0.1: ang = t * 30.0
    if DOT0 <= t < BOOM:
        u = ramp(t, DOT0, BOOM, "linear") ** 2.2
        r = 14 + 106 * u
        if r > 40:
            O.draw_meteor(cr, b[0], b[1], r * 1.4, t=t, trail=min(1.0, (r - 40) / 40))
            O.draw_basketball(cr, b[0], b[1], r, ang=t * 9, sid=68010)
        else:
            cr.arc(b[0], b[1], r * 2.2, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.75, 0.3, 0.45); cr.fill()
            cr.arc(b[0], b[1], r, 0, 2 * math.pi); cr.set_source_rgb(1.0, 0.85, 0.5); cr.fill()
        return
    if t >= BOOM:
        glow = 1.0 - ramp(t, BOOM + 2.0, BOOM + 8.0)
        cr.arc(b[0], b[1] - 30, 90, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.55, 0.2, 0.35 * glow); cr.fill()
        O.draw_basketball(cr, b[0], b[1] - 30, BR, ang=0.3, sid=68010)
        return
    O.draw_basketball(cr, b[0], b[1], BR, ang=ang, sid=68010)

# ================================================================ the taco
def draw_taco(cr, x, y, s=1.0, ang=0.0, bite=0.0, sid=68100):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    w = 95
    if bite > 0.01:
        cr.rectangle(-w - 20 + bite * (2 * w), -80, 2 * w + 40, 160); cr.clip()
    for k in range(6):                                                 # lettuce frills
        cr.arc(-w * 0.75 + k * w * 0.3, -18, 22, 0, 2 * math.pi)
    cr.set_source_rgb(0.40, 0.72, 0.30); cr.fill()
    for k in range(4):
        cr.arc(-w * 0.55 + k * w * 0.36, -8, 14, 0, 2 * math.pi)
    cr.set_source_rgb(0.85, 0.20, 0.15); cr.fill()
    cr.move_to(-w, -10); cr.curve_to(-w, 60, w, 60, w, -10); cr.close_path()
    cr.set_source_rgb(0.96, 0.80, 0.40); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    cr.restore()

def taco_state(t, p):
    """(x, y, bite) or None."""
    if t < TACO0 or not in_court(t) or in_sky(t): return None
    if t < TACO1:
        a = (WIN[0] + 60, WINC[1]); b = (p["rhand"][0], p["rhand"][1] - 40)
        return arc_(t, TACO0, TACO1, a, b, 260) + (0.0,)
    if t < GRAB:
        return (p["rhand"][0], p["rhand"][1] - 40, 0.0)
    if t < TAKE:
        h = lb_hand(t, "l", 30)
        bite = 0.0
        if t >= LAND1 + 0.3: bite = min(0.5, 0.18 * (1 + int((t - LAND1 - 0.3) / 0.9)))
        return (h[0], h[1], bite)
    if t < CUT_ASK - FR:
        bite = 0.5 if t < BITE else 0.72
        return (p["rhand"][0], p["rhand"][1] - 30, bite)
    return None

# ================================================================ THE COURT (world)
def chalkboard(cr, t):
    x0, y0, x1, y1 = BOARD
    sk_rect(cr, x0, y0, x1, y1, 6, sid=68200, fill=(0.16, 0.22, 0.20))
    sk_rect(cr, x0 - 10, y0 - 10, x1 + 10, y0 + 4, 3, sid=68201, fill=(0.55, 0.38, 0.22))
    cx = (x0 + x1) / 2
    draw_text(cr, "NEXT BUCKET", cx, y0 + 52, 50, color=(240, 240, 232))
    draw_text(cr, "WINS", cx, y0 + 104, 50, color=(240, 240, 232))
    sketch_line(cr, [(cx, y0 + 140), (cx, y1 - 20)], 4, sid=68202, color=CHALK)
    draw_text(cr, "KING", cx - 130, y0 + 185, 46, color=(240, 240, 232))
    draw_text(cr, "?", cx + 130, y0 + 185, 56, color=(240, 240, 232))
    u = ramp(t, CHALK0, CHALK1, "linear")
    if u > 0:
        cr.save(); cr.rectangle(cx + 20, y0 + 200, 240 * u, 120); cr.clip()
        draw_text(cr, "WINS", cx + 130, y0 + 262, 52, color=(250, 235, 120))
        cr.restore()

def taco_truck(cr, t):
    shake = 0.0
    if HIT_TRK <= t < HIT_TRK + 0.6: shake = 10 * math.sin((t - HIT_TRK) * 50) * (1 - (t - HIT_TRK) / 0.6)
    cr.save(); cr.translate(shake, 0)
    yb = FLOOR_Y - 60
    sk_rect(cr, TRK0, yb - 1050, TRK1, yb - 120, 7, sid=68300, fill=(0.96, 0.72, 0.20))
    sk_rect(cr, TRK0, yb - 1050, TRK1, yb - 980, 5, sid=68301, fill=(0.85, 0.22, 0.18))
    sk_rect(cr, WIN[0], WIN[2], WIN[1], WIN[3], 5, sid=68302, fill=(0.12, 0.10, 0.12))
    sk_poly(cr, [(WIN[0] - 30, WIN[2]), (WIN[1] + 30, WIN[2]), (WIN[1] + 60, WIN[2] - 110), (WIN[0] - 60, WIN[2] - 110)], 4,
            sid=68303, fill=(0.85, 0.22, 0.18))
    sk_rect(cr, WIN[0] - 40, WIN[3], WIN[1] + 40, WIN[3] + 30, 4, sid=68304, fill=(0.75, 0.75, 0.78))
    # roof sign
    sk_rect(cr, TRK0 + 150, yb - 1330, TRK1 - 150, yb - 1080, 6, sid=68305, fill=(0.99, 0.97, 0.90))
    draw_text(cr, "TACO", (TRK0 + TRK1) / 2, yb - 1255, 86, color=(200, 40, 40))
    draw_text(cr, "TUESDAY", (TRK0 + TRK1) / 2, yb - 1150, 70, color=(40, 120, 60))
    draw_taco(cr, TRK0 + 300, yb - 700, s=1.5, sid=68310)
    for wx in (TRK0 + 230, TRK1 - 260):
        cr.arc(wx, yb - 100, 100, 0, 2 * math.pi); cr.set_source_rgb(0.08, 0.08, 0.09); cr.fill()
        cr.arc(wx, yb - 100, 40, 0, 2 * math.pi); cr.set_source_rgb(0.7, 0.7, 0.72); cr.fill()
    if HIT_TRK <= t < HIT_TRK + 0.35:
        L.burst_lines(cr, WINC[0], WINC[1], (t - HIT_TRK) / 0.35, r0=120, r1=300, n=12, sid=68, width=8)
    cr.restore()

def streetlight(cr, x, t):
    sketch_line(cr, [(x, FLOOR_Y - 200), (x, FLOOR_Y - 1500), (x - 160, FLOOR_Y - 1560)], 12, sid=68400, amp=0.2, color=(0.3, 0.3, 0.34))
    sk_ell(cr, x - 180, FLOOR_Y - 1545, 70, 26, 4, sid=68401, fill=(1.0, 0.95, 0.7))
    cr.move_to(x - 230, FLOOR_Y - 1530); cr.line_to(x - 130, FLOOR_Y - 1530); cr.line_to(x + 150, FLOOR_Y - 200)
    cr.line_to(x - 510, FLOOR_Y - 200); cr.close_path(); cr.set_source_rgba(1.0, 0.96, 0.75, 0.10); cr.fill()

def court(cr, t):
    O.draw_court_world(cr, t, CT - 9000, CT + 9000, night=1.0, sun_u=None, moon_u=0.72)
    streetlight(cr, CT - 1500, t); streetlight(cr, CT + 1350, t)
    chalkboard(cr, t)
    taco_truck(cr, t)
    # free-throw line + key paint on the asphalt
    cr.rectangle(RIMX - 150, FLOOR_Y - 150, 1150, 270); cr.set_source_rgba(0.75, 0.25, 0.22, 0.35); cr.fill()
    sketch_line(cr, [(CT + 1050, FLOOR_Y - 150), (CT + 1010, FLOOR_Y + 120)], 7, sid=68410, amp=0.3, color=CHALK)
    if t >= BOOM:
        O.draw_crater(cr, RIMX, 1.2, t, smoke=1.0 - ramp(t, CLEAR, CLEAR + 4))

def world(cr, t):
    if in_bv(t):
        E67.boulevard(cr, 50.0 + t)
    elif in_sky(t):
        cr.set_source_rgb(0.08, 0.09, 0.2); cr.paint()
    else:
        court(cr, t)

# ================================================================ hoop
def hoop_state(t):
    bend = 0.0; shake = 0.0; sw = 0.0; sh = 0.0
    if SWISH <= t < SWISH + 0.8: sw = 1 - (t - SWISH) / 0.8
    if t >= BOOM:
        sh = 1.0; bend = 0.9; shake = 18 * (1 - ramp(t, BOOM, BOOM + 0.9)); sw = max(0.0, 1 - (t - BOOM) / 0.8)
    return bend, shake, sw, sh

def net_fire(cr, t):
    if not (BOOM + 0.6 <= t < NET_DROP): return
    rx, ry = RIM
    for k in range(5):
        fx = rx - 60 + 30 * k; h = 50 + 25 * math.sin(t * 14 + k * 1.7)
        cr.move_to(fx - 16, ry + 90); cr.curve_to(fx - 20, ry + 60, fx - 4, ry + 70 - h, fx, ry + 80 - h)
        cr.curve_to(fx + 4, ry + 70 - h, fx + 20, ry + 60, fx + 16, ry + 90); cr.close_path()
        cr.set_source_rgba(1.0, 0.55 + 0.2 * (k % 2), 0.15, 0.85); cr.fill()
    for k in range(3):
        u = ((t - BOOM) * 0.5 + k / 3) % 1.0
        O.draw_smoke_puff(cr, rx - 30 + 40 * k, ry - 40 - 400 * u, 40 + 60 * u, alpha=0.5 * (1 - u), dark=0.5)

def front_rim_only(cr, t, bend):
    rx, ry = RIM
    cr.save(); cr.translate(HB + 30, ry); cr.rotate(0.35 * bend)
    cr.save(); cr.scale(1.0, 0.24); cr.arc(O.HOOP_RIM_DX - 30, 0, 90, 0, math.pi); cr.restore()
    cr.set_source_rgb(0.9, 0.25, 0.12); cr.set_line_width(9); cr.stroke()
    cr.restore()

def fallen_net(cr, t):
    if t < NET_DROP: return
    u = ramp(t, NET_DROP, NET_DROP + 0.45, "inn")
    y = lerp(RIM[1] + 120, FLOOR_Y - 20, u)
    x = RIMX + 80
    for k in range(6):
        sketch_line(cr, [(x - 70 + 25 * k, y - 30 * (1 - u) - 10), (x - 50 + 20 * k, y + 20)], 3, sid=68500 + k, amp=0.4)
    sketch_line(cr, [(x - 75, y - 10), (x + 75, y - 10)], 3, sid=68506, amp=0.4)
    if u >= 1 and t < NET_DROP + 2.0:
        O.draw_smoke_puff(cr, x, y - 60 - 60 * (t - NET_DROP), 50, alpha=0.4 * (1 - (t - NET_DROP) / 2.0), dark=0.5)

# ================================================================ HIM
S = M.Scene(start_body="stand", start_face="deadpan", x0=HX2 - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He 1v1 LeBron James.", "0", t0=0.3)
CAM0 = cam(HX2 - 40, 0.72, up=-40)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0
S.background(world)

def keep_hp(t, p):
    if REL2 - FR <= t < REL2 + FR / 2 and "rel" not in _HP: _HP["rel"] = his_hands_mid(p)
    if LAUNCH - FR <= t < LAUNCH + FR / 2 and "launch" not in _HP: _HP["launch"] = his_hands_mid(p)
    return p
S.hook(keep_hp)

# ---------------------------------------------------------------- A: the boulevard
S.read_card(T_READ, react="deadpan", lines=1, dur=1.0, face="deadpan")
S.set(LOOKR, "stand", "deadpan", dur=0.15, look=(1.0, 0.0), lid=0.4)
S.set(LOOKR + 0.12, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.4)
S.run_to(RUN0, HX2 + 1500 - 540, RUN_D)
S.camera(RUN0 + 0.1, *cam(HX2 + 1300, 0.72, up=-40), RUN_D, "inn")
S.sfx(RUN0, "whoosh", 0.05, dur=0.6)

def bv_people(cr, t, p, ly):
    if not in_bv(t) or ly != "back": return
    E67.bv_back(cr, 50.0, p, "back")
    cr.save(); cr.translate(E67.BOOK_X + 120, FLOOR_Y); cr.rotate(math.pi / 2); cr.translate(-(E67.BOOK_X + 120), -FLOOR_Y)
    E67.book_stack(cr, E67.BOOK_X, FLOOR_Y, E67.BOOK_H1, w=240)
    cr.restore()
S.prop(bv_people)

# ---------------------------------------------------------------- B: the court
CAM_W = cam(CT - 60, 0.5)
S.cut(CUT1 - FR, cam=CAM_W, x=CT - 1500 - 540)
S.set(CUT1 - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.4, run=1.0)
S.xkeys.append((CUT1, HX - 540, SKID - CUT1, "out")); S.x = HX - 540
S.set(SKID - 0.1, run=0.0, lean=-0.12, dur=0.1, ease="snap", clear=False)
S.set(SKID + 0.15, lean=0.0, dur=0.3, ease="back", clear=False)
S.sfx(SKID - 0.15, "skid", 0.06, dur=0.35)
S.set(SHOT0 + 0.15, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.6), lid=0.3)
S.set(SHOT0 + 0.5, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, -1.0), lid=0.2, tilt=-0.05)
S.set(SHOT0 + 0.8, "stand", "deadpan", dur=0.25, turn=-0.5, look=(-1.0, -0.8), lid=0.3)
S.sfx(SHOT0, "whoosh", 0.03, dur=0.6)
S.sfx(SWISH, "whoosh", 0.04, dur=0.25)
S.sfx(BNC, "bonk", 0.04)
S.set(BNC + 0.1, "catch", "deadpan", dur=0.25, turn=-0.3, look=(-0.6, 0.3), lid=0.35)
S.set(CATCH0, "hold_ball", "deadpan", dur=0.12, ease="snap", turn=0.0, look=(0.0, 0.6), lid=0.4, tilt=0.05)
S.sfx(CATCH0, "pat", 0.06)
S.set(LB_TURN + 0.2, "hold_ball", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.4)
S.set(LOOK_B, "hold_ball", "deadpan", dur=0.3, turn=0.6, look=(0.8, -0.7), lid=0.4)
S.set(LOOK_US1, "hold_ball", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.camera(SWISH + 0.3, *cam(CT + 150, 0.55), 1.0, "smooth")
S.camera(BECKON, *cam(CT + 380, 0.6, up=-30), 1.0, "smooth")
# possession 1: dribble -> steal -> air dribble
S.set(DRIB0, "dribble", "deadpan", dur=0.25, turn=0.5, look=(0.8, 0.2), lid=0.4)
def drib_hook(t, p):
    if DRIB0 + 0.1 <= t < AIR1:
        k = ((t - DRIB0) / 0.42) % 1.0
        d = 1 - abs(1 - 2 * k)
        p["rhand"] = (p["rhand"][0], p["rhand"][1] + 50 * d)
    return p
S.hook(drib_hook)
for k in range(int((AIR1 - DRIB0) / 0.42)):
    if DRIB0 + 0.21 + k * 0.42 < STEAL: S.sfx(DRIB0 + 0.21 + k * 0.42, "pat", 0.04)
S.sfx(STEAL, "whoosh", 0.05, dur=0.25)
S.set(AIR1, "dribble", "deadpan", dur=0.25, turn=0.2, look=(0.4, 0.9), lid=0.5, tilt=0.06)
S.set(AIR1 + 0.35, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.2), lid=0.4)
S.sfx(PASS0 + 0.2, "pat", 0.04)
S.set(PASS1 - 0.15, "catch", "deadpan", dur=0.15, turn=0.5, look=(0.8, 0.4), lid=0.4)
S.set(PASS1, "hold_ball", "deadpan", dur=0.1, ease="snap", turn=0.5, look=(1.0, 0.0), lid=0.4)
S.sfx(PASS1, "pat", 0.05)
# possession 2: the shot, the block, the truck, the taco
S.set(TURN_H, "hold_ball", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.5), lid=0.35)
S.set(SET2, "shoot_set", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.7), lid=0.35)
S.set(REL2, "shoot_rel", "deadpan", dur=0.12, ease="snap", turn=-0.6, look=(-1.0, -0.8), lid=0.35)
S.sfx(REL2, "whoosh", 0.03, dur=0.3)
S.sfx(BLOCK, "clap", 0.12); S.shake(BLOCK, 0.2, 6)
S.set(BLOCK + 0.1, "shoot_rel", "deadpan", dur=0.12, ease="snap", turn=0.6, look=(1.0, -0.4), lid=0.1, eyescale=1.08)
S.sfx(HIT_TRK, "clack", 0.1); S.sfx(HIT_TRK + 0.03, "bonk", 0.06)
S.camera(BLOCK - 0.05, *cam(CT + 850, 0.42), 0.45, "out")
S.sfx(TACO0, "pop", 0.05); S.sfx(TACO1, "pat", 0.05); S.sfx(BOUT1, "pat", 0.04)
S.set(TACO1 - 0.05, "shoot_rel", "deadpan", dur=0.2, turn=0.6, look=(0.6, -0.9), lid=0.35)
S.set(TACO_LOOK, "taco_look", "deadpan", dur=0.4, turn=0.2, look=(0.4, 0.8), lid=0.45, tilt=0.05)
S.set(LOOK_US2, "taco_look", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.camera(TACO1 - 0.1, *cam(CT + 250, 0.58, up=-20), 0.8, "smooth")
# possession 3: circles -> dizzy
S.set(CIRC0, "taco_hold", "deadpan", dur=0.2, lid=0.4)
def circ_hook(t, p):
    if CIRC0 <= t < CIRC1:
        th = circ_theta(t)
        c = math.cos(th)
        sp = ramp(t, CIRC0, CIRC1)
        p["turn"] = 0.7 * c; p["look"] = (c, 0.1 + 0.2 * math.sin(th))
        p["tilt"] = 0.10 * sp * math.sin(th * 1.0)
        p["lid"] = 0.4 - 0.2 * sp
    if CIRC1 <= t < DIZZY1:
        u = (t - CIRC1)
        w = (1 - u / (DIZZY1 - CIRC1)) ** 1.2
        p["lean"] = p.get("lean", 0.0) + 0.10 * w * math.sin(u * 7)
        p["tilt"] = p.get("tilt", 0.0) + 0.12 * w * math.sin(u * 7 + 0.6)
    return p
S.hook(circ_hook)
for k in range(14):
    tt = CIRC0 + 3.1 * math.sqrt((k + 0.5) / 14)
    S.sfx(tt, "pat", 0.03)
S.set(CIRC1, "taco_hold", "dizzy", dur=0.2, lid=0.3)
S.set(DIZZY1, "taco_hold", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.45)
S.sfx(DIZZY1 - 0.05, "boop", 0.03)
S.camera(CIRC0, *cam(HX + 20, 0.66, up=-60), 0.8, "smooth")
S.camera(CIRC1, *cam(HX + 20, 0.74, up=-80), 1.2, "smooth")
# the game-winner: slow motion
S.camera(BACK0, *cam(CT + 600, 0.5), 0.8, "smooth")
S.set(CALL + 0.3, "taco_hold", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.camera(TAKEOFF - 0.3, *cam(CT + 200, 0.5), 0.6, "smooth")
S.camera(SLOW0, *cam(CT + 80, 0.54, up=60), SLOW1 - SLOW0, "smooth")
for k in range(5):
    S.sfx(TAKEOFF + 0.1 + k * 0.32, "thud", 0.07)
S.set(TAKEOFF + 0.1, "taco_hold", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.6), lid=0.25)
S.set(SLOW0 + 0.3, "taco_hold", "deadpan", dur=0.5, turn=0.2, look=(0.5, -1.0), lid=0.2)
S.set(TACO_UP, "taco_up", "deadpan", dur=0.6, turn=0.1, look=(0.2, -1.0), lid=0.3)
S.sfx(GRAB, "chomp", 0.05)
S.set(GRAB + 0.1, "taco_up", "deadpan", dur=0.25, turn=-0.4, look=(-0.8, -0.8), lid=0.3)
S.set(GRAB + 0.4, "stand", "deadpan", dur=0.3, turn=-0.3, look=(-0.4, 0.4), lid=0.35)
S.sfx(LAND1, "thud", 0.1)
S.sfx((GRAB + BALL_DROP1) / 2 + 0.02, "pat", 0.05)
S.set(BALL_DROP1 - 0.2, "catch", "deadpan", dur=0.2, turn=0.0, look=(0.0, 0.5), lid=0.4)
S.set(BALL_DROP1, "hold_ball", "deadpan", dur=0.1, ease="snap", turn=0.0, look=(0.0, 0.6), lid=0.4)
S.sfx(BALL_DROP1, "pat", 0.05)
S.camera(LAND1, *cam(CT - 120, 0.56), 0.8, "smooth")
S.set(24.2, "hold_ball", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.5), lid=0.4)
S.set(GRANNY0, "granny_low", "deadpan", dur=0.4, turn=-0.4, look=(-0.6, -0.6), lid=0.35)
S.set(LAUNCH, "granny_up", "deadpan", dur=0.12, ease="back", turn=-0.2, look=(-0.2, -1.0), lid=0.3)
S.sfx(LAUNCH, "whoosh", 0.1, dur=0.6)
S.camera(LAUNCH, *cam(CT - 100, 0.52, up=300), 0.5, "inn")

# the sky
SKY_POPS = dict(plane=(26.35, 27.15), sat=27.55)
def sky_ov(cr, t):
    if not in_sky(t): return
    u = (t - CUT_SKY) / (CUT_BACK - CUT_SKY)
    alt = u                                                      # 0 = low sky, 1 = space
    top = lerp((0.30, 0.45, 0.75), (0.02, 0.02, 0.06), min(1.0, alt * 1.3))
    bot = lerp((0.55, 0.70, 0.92), (0.06, 0.06, 0.14), min(1.0, alt * 1.3))
    for k in range(8):
        cr.rectangle(0, k * L.H / 8, L.W, L.H / 8 + 1); cr.set_source_rgb(*lerp(top, bot, k / 7)); cr.fill()
    if alt > 0.3:
        for k in range(80):
            rr = random.Random(k)
            cr.new_sub_path(); cr.arc(rr.uniform(0, L.W), rr.uniform(0, L.H) + (t - CUT_SKY) * 60 % 40, rr.uniform(2, 5), 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 0.9, min(1.0, (alt - 0.3) / 0.3)); cr.fill()
    # clouds rush down past it
    for k in range(5):
        cy = -400 + (t - CUT_SKY) * 2600 - k * 520
        if -300 < cy < L.H + 300 and u < 0.55:
            O.draw_cloud(cr, 200 + 680 * (k % 2) + 60 * k, cy, s=1.6)
    # the earth's curve at the bottom late
    if alt > 0.55:
        v = (alt - 0.55) / 0.45
        cr.arc(540, L.H + 2600 - 900 * v + 400, 2700, 0, 2 * math.pi); cr.set_source_rgb(0.25, 0.5, 0.85); cr.fill_preserve()
        cr.set_source_rgb(*INKC); cr.set_line_width(7); cr.stroke()
    # plane
    p0, p1 = SKY_POPS["plane"]
    if p0 <= t < p1:
        v = (t - p0) / (p1 - p0)
        px, py = lerp(-300, L.W + 300, v), 1000 + 300 * v
        cr.save(); cr.translate(px, py)
        sk_ell(cr, 0, 0, 240, 46, 5, sid=68600, fill=WHITE)
        sk_poly(cr, [(-40, 0), (40, 0), (-60, 150), (-120, 150)], 4, sid=68601, fill=WHITE)
        sk_poly(cr, [(-200, -10), (-170, -10), (-230, -110), (-260, -110)], 4, sid=68602, fill=WHITE)
        for k in range(6): cr.arc(-120 + 50 * k, -8, 9, 0, 2 * math.pi)
        cr.set_source_rgb(0.3, 0.45, 0.7); cr.fill()
        cr.restore()
    # the ball (screen centre-ish, wobbling upward), then turning over at the top
    bx = 540 + 30 * math.sin(t * 3); by = lerp(1300, 760, min(1.0, u * 1.4))
    if u > 0.8:
        v = (u - 0.8) / 0.2; bx += 180 * v; by += -120 * math.sin(math.pi * v) + 60 * v
    # satellite
    st = SKY_POPS["sat"]
    if st - 0.6 <= t < st + 1.2:
        v = t - st
        sx = 540 + 40 + (-500 * min(0.0, v)) + (700 * max(0.0, v)); sy = by - 90 - (300 * max(0.0, v))
        cr.save(); cr.translate(sx, sy); cr.rotate(max(0.0, v) * 7)
        sk_rect(cr, -45, -35, 45, 35, 4, sid=68610, fill=(0.85, 0.85, 0.88))
        for d in (-1, 1):
            sk_rect(cr, d * 55, -25, d * 190, 25, 4, sid=68611 + (d > 0), fill=(0.25, 0.35, 0.65))
        cr.restore()
        if st <= t < st + 0.3:
            L.burst_lines(cr, bx + 40, by - 50, (t - st) / 0.3, r0=50, r1=150, n=10, sid=61, width=6)
    # moon
    if u > 0.65:
        v = (u - 0.65) / 0.35
        sk_circ(cr, 760, lerp(-300, 420, v), 230, 6, sid=68620, fill=(0.95, 0.95, 0.88))
        for k, (dx, dy, r) in enumerate(((-70, -40, 40), (60, 50, 30), (-10, 90, 22))):
            cr.arc(760 + dx, lerp(-300, 420, v) + dy, r, 0, 2 * math.pi)
        cr.set_source_rgba(0.6, 0.6, 0.55, 0.5); cr.fill()
    O.draw_basketball(cr, bx, by, 70, ang=t * 8, sid=68010)
    # speed lines under it while it rises
    if u < 0.8:
        for k in range(5):
            x = bx - 60 + 30 * k
            cr.move_to(x, by + 90); cr.line_to(x, by + 90 + 120 + 40 * math.sin(t * 20 + k))
        cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(5); cr.stroke()
S.sfx(CUT_SKY, "whoosh", 0.06, dur=1.2)
S.sfx(SKY_POPS["plane"][0] + 0.2, "whoosh", 0.03, dur=0.6)
S.sfx(SKY_POPS["sat"], "ding", 0.06)

# back on the court: the wait
CAM_WAIT = cam(CT - 200, 0.52, up=200)
S.cut(CUT_BACK - FR, cam=CAM_WAIT)
S.set(CUT_BACK - FR, "granny_up", "deadpan", dur=0.0, turn=-0.1, look=(-0.1, -1.0), lid=0.3)
S.set(CUT_BACK + 0.2, "stand", "deadpan", dur=0.6, turn=-0.1, look=(-0.1, -1.0), lid=0.35)
S.set(LOOK_US3, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.set(WHISTLE + 0.3, "stand", "deadpan", dur=0.3, turn=-0.2, look=(-0.2, -1.0), lid=0.35)
S.sfx(WRIST, "tok", 0.03)
S.sfx(WHISTLE, "slide_down", 0.05, dur=BOOM - WHISTLE)
S.camera(CUT_BACK + 0.1, *cam(CT - 250, 0.56, up=120), 2.5, "smooth")
S.camera(DOT0, *cam(CT - 330, 0.5, up=260), 1.2, "smooth")
S.set(MET0, "stand", "deadpan", dur=0.12, ease="snap", turn=-0.6, look=(-1.0, -0.8), lid=0.05, eyescale=1.12)
S.sfx(BOOM, "kaboom", 0.5); S.sfx(BOOM + 0.05, "clack", 0.1); S.shake(BOOM, 0.9, 24)
S.flash(BOOM, 0.4, color=(1.0, 0.9, 0.6))
S.set(BOOM + 0.05, "stand", "deadpan", dur=0.1, ease="snap", turn=-0.6, look=(-1.0, 0.0), lid=0.0, eyescale=1.15, lean=0.06)
S.set(BOOM + 0.9, "stand", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, 0.4), lid=0.4, lean=0.0)
for k in range(6): S.sfx(BOOM + 0.5 + k * 0.17, "tick", 0.03)
S.camera(BOOM + 0.3, *cam(CT - 300, 0.56), 1.5, "smooth")

def boom_fx(cr, t):
    """world-space boom + smoke + shards at the hoop."""
    if t < BOOM or not in_court(t): return
    u = t - BOOM
    if u < 0.5:
        O.draw_boom(cr, RIMX, FLOOR_Y - 600, 700 * back_out(min(1.0, u / 0.2), 1.3), t, sid=68700, alpha=1 - ramp(u, 0.25, 0.5))
    O.draw_shards(cr, HB + 5, FLOOR_Y - 1330, u, n=26, sid=68710)
    if u < CLEAR - BOOM + 0.8:
        a = 1.0 - ramp(u, CLEAR - BOOM - 0.6, CLEAR - BOOM + 0.8)
        for k in range(7):
            sx = RIMX - 700 + 230 * k + 120 * u * (k - 3) / 3
            O.draw_smoke_puff(cr, sx, FLOOR_Y - 200 - 160 * u - 90 * (k % 2), 200 + 90 * u, alpha=0.85 * a, dark=0.3)

# the concession: board, headband, taco
S.set(JAW + 0.2, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.45)
S.set(CHALK0, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-0.8, -0.5), lid=0.45)
S.sfx(CHALK0, "scribble", 0.05, dur=CHALK1 - CHALK0)
S.camera(LBW0, *cam(CT - 250, 0.6, up=-40), 0.8, "smooth")
S.set(LBW1, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.4), lid=0.45)
S.camera(BAND_OFF, *cam(HX + 120, 0.72, up=-100), 0.8, "smooth")
S.set(BAND_ON + 0.1, "stand", "deadpan", dur=0.2, turn=0.0, look=(0.0, -0.3), lid=0.45)
S.set(SLIDE0 + 0.05, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.55)
S.sfx(SLIDE0, "slide_down", 0.04, dur=SLIDE1 - SLIDE0); S.sfx(SLIDE1, "pat", 0.05)
S.set(LOOK_DOWN, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 1.0), lid=0.5, tilt=0.08)
S.set(LOOK_US4, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45, tilt=0.0)
S.set(OFFER + 0.3, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.2), lid=0.45)
S.set(OFFER + 0.75, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.set(TAKE, "taco_hold", "deadpan", dur=0.3, turn=0.3, look=(0.3, 0.5), lid=0.45)
S.set(BITE - 0.3, "taco_bite", "deadpan", dur=0.3, turn=0.1, look=(0.0, 0.3), lid=0.5)
S.sfx(BITE, "chomp", 0.08)
S.set(BITE + 0.3, "taco_hold", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)
def chew_hook(t, p):
    if BITE + 0.1 <= t < CUT_ASK - FR:
        p["open"] = 0.12 + 0.12 * math.sin((t - BITE) * 12); p["mouth"] = "flat"
    return p
S.hook(chew_hook)
S.sfx(NET_DROP + 0.45, "pat", 0.04)
S.set(NET_DROP + 0.5, "taco_hold", "deadpan", dur=0.3, turn=-0.3, look=(-1.0, 0.2), lid=0.5)
S.camera(OFFER, *cam(HX + 60, 0.66, up=-60), 1.2, "smooth")

# ---------------------------------------------------------------- props
def court_back(cr, t, p, ly):
    if ly != "back" or not in_court(t) or in_sky(t): return
    bend, shake, sw, sh = hoop_state(t)
    O.draw_hoop(cr, HB, part="back", t=t, bend=bend, shake=shake, swish=sw, shatter=sh)
    fallen_net(cr, t)
    draw_lb(cr, t, False)
    band_back(cr, t, p)

def court_front(cr, t, p, ly):
    if ly != "front" or not in_court(t) or in_sky(t): return
    bend, shake, sw, sh = hoop_state(t)
    if t < NET_DROP:
        O.draw_hoop(cr, HB, part="front", t=t, bend=bend, shake=shake, swish=sw, shatter=sh)
    else:
        front_rim_only(cr, t, bend)
    net_fire(cr, t)
    draw_lb(cr, t, True)
    draw_ball(cr, t, p)
    ts = taco_state(t, p)
    if ts: draw_taco(cr, ts[0], ts[1], s=0.8, bite=ts[2])
    band_front(cr, t, p)
    boom_fx(cr, t)
    if CUT1 - FR <= t:
        E63.draw_tag(cr, p, written=1.0); E66.draw_bracelet(cr, p)
    if STEAL <= t < STEAL + 0.3:
        L.burst_lines(cr, p["rhand"][0] + 10, p["rhand"][1] + 60, (t - STEAL) / 0.3, r0=40, r1=120, n=8, sid=71, width=5)
    if BLOCK <= t < BLOCK + 0.3:
        bx, by = lb_hand(BLOCK, "l", 50)
        L.burst_lines(cr, bx, by, (t - BLOCK) / 0.3, r0=60, r1=200, n=12, sid=72, width=7)

def bv_front(cr, t, p, ly):
    if ly != "front" or not in_bv(t): return
    E63.draw_tag(cr, p, written=1.0); E66.draw_bracelet(cr, p)

# the headband on him: big ring sliding down
def band_geom(t, p):
    if t < BAND_OFF + 0.15: return None
    hx, hy = p["head"]
    if t < BAND_ON:
        h = lb_hand(t, "r", 0)
        u = ramp(t, BAND_ON - 0.35, BAND_ON)
        c = lerp((h[0], h[1] + 40), (hx, hy - R * 0.55), u)
        return (c[0], c[1], R * 1.3 * 1.25, 0.0)
    v = ramp(t, SLIDE0, SLIDE1, "inn")
    if t >= CUT_ASK - FR:
        v = 1.0; hx = p["hip"][0]
    y = lerp(hy - R * 0.55, FLOOR_Y - 14, v)
    return (hx if v < 1 else p["hip"][0], y, R * 1.3 * 1.25, v)
def band_draw(cr, g, half):
    x, y, w, v = g
    hgt = 0.22 * w if v < 0.99 else 0.26 * w
    cr.save(); cr.translate(x, y); cr.scale(1.0, hgt / w)
    a0, a1 = (math.pi, 2 * math.pi) if half == "back" else (0, math.pi)
    cr.arc(0, 0, w, a0, a1); cr.restore()
    cr.set_source_rgb(*INKC); cr.set_line_width(36); cr.stroke_preserve()
    cr.set_source_rgb(*WHITE); cr.set_line_width(26); cr.stroke()
def band_back(cr, t, p):
    g = band_geom(t, p)
    if g: band_draw(cr, g, "back")
def band_front(cr, t, p):
    g = band_geom(t, p)
    if g: band_draw(cr, g, "front")

S.prop(court_back); S.prop(court_front); S.prop(bv_front)
S.overlays.insert(0, sky_ov)

# ---------------------------------------------------------------- the ask (on the court)
S.cut(CUT_ASK - FR, cam=cam(HX - 60, 0.8), x=HX - 540)
S.set(CUT_ASK - FR, "stand", "deadpan", dur=0.0, nowalk=0.0)
S.x = HX - 540
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HX - 40, 0.86), 2.0)

S.blink(1.2, 5.8, 10.5, 14.9, 20.0, 24.5, 27.0, 30.8, 34.2, 41.3, 47.0, 53.0, 58.0)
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
        S.render("day068.mp4", T_END)

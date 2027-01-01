"""Day 70: TikTok @parrothaircut: "He tries to be become famous". See BEATS.md.
HIS GAME (the castle, the sign): he reads the card and runs out right.
THE STAGE: a TV talent show, THE BIG SHOT - three judges at a desk, three big X's on the screen, a golden buzzer.
TALENT? He juggles (faster, higher - all three land on his head): BZZT, X. He dances deadpan to a boombox: BZZT, X.
The mean judge's hand hovers over the last buzzer (heartbeat). He digs at his hip: a scarf. It keeps coming - faster
and faster - two judges get scarves on their heads, the pile climbs to his chin. The end: a tiny flag, TA-DA.
The hand hovers... slides past the red buzzer... SLAMS THE GOLDEN BUZZER. Gold confetti, standing ovation, a hundred
phones, TRENDING #1, the followers counter runs away. The crowd surfs him, tosses him, he lands on his scarf pile.
The screen: TONIGHT'S STAR: ?. The mean judge: one slow clap. The ask on the stage.
"""
import sys, os, math, random
import importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import character as C
import cairo
from ltcd import ramp, lerp, FLOOR_Y, pulse
from ink import sketch_line, draw_text, back_out

_RF = L.render_frame; _SF = L.sign_front; _DG = L.draw_guy; _SOFT = L._soften
def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", rel, "episode.py"))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    L.render_frame = _RF; L.sign_front = _SF; L.draw_guy = _DG; L._soften = _SOFT
    return m
E69 = _load("ep069_episode", "ep069")
E67 = _load("ep067_episode", "ep067")
L.render_frame = _RF; L.sign_front = _SF; L.draw_guy = _DG; L._soften = _SOFT
E63 = E69.E63; E66 = E69.E66

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
WHITE = (0.98, 0.98, 0.97)
GOLD = (1.0, 0.80, 0.22); GOLD_D = (0.80, 0.55, 0.08)
RED = (0.86, 0.14, 0.16)
R = C.HEAD_R
def cam(x, z, fs=1560, up=0.0): return (x, FLOOR_Y - up - (fs - 960) / z, z)

# ================================================================ places
G = E69.G
HX69 = E69.HXA                              # where day 69 left him (between the flagpole and the sign)
TF69 = E69.T_END - 0.5                     # his game frozen as in the day-69 ask
ST = 1400000000.0                          # THE STAGE (his X mark)
J1X, JMX, J3X = ST + 860, ST + 1220, ST + 1580     # the judges (world x)
DESK0, DESK1, DESK_TOP = ST + 680, ST + 1780, FLOOR_Y - 420
RB1, RBM, RB3 = J1X - 120, JMX - 120, J3X - 120     # red buzzers
GB = JMX + 115                             # the golden buzzer
SCR_X, SCR_W, SCR_T, SCR_B = ST + 260, 1000, FLOOR_Y - 2080, FLOOR_Y - 1380    # the big screen
BBX = ST + 380                             # the boombox on the floor
HXA = ST - 1000                            # the ask

# ================================================================ timeline
T_READ = 0.3; LOOKR = 1.35; RUN0 = 1.55; RUN_D = 0.9
CUT1 = 2.55; SKID = 3.05; SPOT = 3.3
CARD1 = (4.0, 5.5); READ1 = 4.35; LOOK_US1 = 5.0
DIG_B = 5.6; POP_B = 6.2
JUG = (6.4, 9.6); UP_T = 9.6; BONKS = (10.05, 10.25, 10.45)
BZ1 = 11.0; LOOK_J1 = 11.2; LOOK_US2 = 11.6
DIG_X = 11.9; POP_X = 12.5; PLAY = 12.75
DANCE = (12.9, 15.6); BZ2 = 15.7; FREEZE = 15.75; UNFREEZE = 16.4
HOVER0 = 16.6; HOVER1 = 17.2; HEART0 = 16.9
LOOK_H = 17.0; LOOK_US3 = 17.55
DIG_S = 17.9; POP_S = 18.5
PULL = (18.7, 26.4)
DRAPE1 = 21.6; DRAPE3 = 23.4
FLAG = 26.5; FLAG_UP = 26.75
HANG0 = 27.0; DESC0 = 28.0; DESC1 = 28.35; SLIDE0 = 28.75; SLIDE1 = 29.15; GOLDT = 29.4
LOOK_G = 29.9; LOOK_AROUND = 30.5; LOOK_US4 = 31.3
FAME = 31.6                                  # TRENDING #1 on the screen, the counter starts
REACH = 31.9
CUT_SURF = 32.5; SURF1 = 35.7; TOSS = 35.7; TOSS_TOP = 36.3
FALL0 = 37.2; LAND = 37.75
STAR_ON = 38.3
LOOK_US5 = 38.6
CLAP0 = 39.2; CLAPS = [39.5, 40.15, 40.8, 41.45]
CONF1 = 41.7; CONF_LAND = 42.9
LOOK_US6 = 43.2
CUT_ASK = 44.0
T_ASK = 44.15; ASK_HOLD = 10.0
T_END = T_ASK + 6.9 + ASK_HOLD

def in_game(t): return t < CUT1 - FR
def on_stage(t): return t >= CUT1 - FR
def surfing(t): return CUT_SURF - FR <= t < LAND
def asking(t): return t >= CUT_ASK - FR

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("juggle", lelb=(470, 1040), lhand=(470, 990), relb=(610, 1040), rhand=(610, 990), lhand_t="open", rhand_t="open")
P_("arms_up_flag", relb=(650, 820), rhand=(680, 650), rhand_t="grip")
P_("judge_rest", lelb=(455, 1000), lhand=(470, 1055), relb=(625, 1000), rhand=(610, 1055), lhand_t="open", rhand_t="open")
P_("judge_card", lelb=(430, 860), lhand=(420, 700), lhand_t="grip", relb=(625, 1000), rhand=(610, 1055), rhand_t="open")
P_("judge_hover", lelb=(445, 900), lhand=(420, 930), lhand_t="open", relb=(625, 1000), rhand=(610, 1055), rhand_t="open")
P_("judge_slam", lelb=(440, 980), lhand=(420, 1040), lhand_t="open", relb=(625, 1000), rhand=(610, 1055), rhand_t="open")
P_("judge_gold_hover", lelb=(470, 990), lhand=(470, 1055), lhand_t="open", relb=(640, 900), rhand=(655, 930), rhand_t="open")
P_("judge_gold", lelb=(470, 990), lhand=(470, 1055), lhand_t="open", relb=(640, 980), rhand=(655, 1040), rhand_t="open")
P_("judge_clap_o", lelb=(450, 930), lhand=(500, 860), relb=(630, 930), rhand=(590, 860), lhand_t="open", rhand_t="open")
P_("judge_clap_c", lelb=(455, 930), lhand=(532, 860), relb=(625, 930), rhand=(548, 860), lhand_t="open", rhand_t="open")
P_("judge_arms", **L.POSES["arms_crossed"])

# ================================================================ the judges
NPC = E63.NPC
def judge(x, face="deadpan", **kw):
    N = NPC(x, "judge_rest", face, s=1.0, hair="bald", turn=-0.6, look=(-1.0, 0.0), lid=0.4, **kw); return N

J1 = judge(J1X, smile=0.0)
J1.key(SKID + 0.3, "judge_rest", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.1), lid=0.35)
J1.key(JUG[0] + 0.5, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, -0.5), lid=0.3)
J1.key(UP_T, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, -1.0), lid=0.2)
J1.key(BONKS[0], "judge_rest", "deadpan", dur=0.2, turn=-0.6, look=(-1.0, 0.0), lid=0.5, brow=0.2)
J1.key(BZ1 - 0.25, "judge_hover", "deadpan", dur=0.2, turn=-0.6, look=(-1.0, 0.0), lid=0.5)
J1.key(BZ1 - 0.02, "judge_slam", "deadpan", dur=0.06, ease="snap", turn=-0.6, look=(-1.0, 0.0), lid=0.55)
J1.key(BZ1 + 0.5, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, 0.0), lid=0.5)
J1.key(DANCE[0] + 0.5, "judge_rest", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.2), lid=0.55, brow=0.3)
J1.key(PULL[0] + 1.0, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, -0.6), lid=0.3)
J1.key(DRAPE1 + 0.05, "judge_rest", "deadpan", dur=0.1, ease="snap", turn=-0.6, look=(-1.0, 0.0), lid=0.2)
J1.key(GOLDT + 0.3, "judge_clap_o", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.3)
J1.key(LAND + 0.5, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, -0.3), lid=0.4)
J1.blinks = [2.0, 7.5, 12.5, 19.0, 24.5, 33.0, 40.0]; J1.done()

J3 = judge(J3X)
J3.key(SKID + 0.35, "judge_rest", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.1), lid=0.35)
J3.key(JUG[0] + 0.7, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, -0.5), lid=0.3)
J3.key(BONKS[0] + 0.1, "judge_rest", "deadpan", dur=0.2, turn=-0.6, look=(-1.0, 0.0), lid=0.45)
J3.key(DANCE[0] + 0.6, "judge_rest", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.2), lid=0.5)
J3.key(BZ2 - 0.25, "judge_hover", "deadpan", dur=0.2, turn=-0.6, look=(-1.0, 0.0), lid=0.5)
J3.key(BZ2 - 0.02, "judge_slam", "deadpan", dur=0.06, ease="snap", turn=-0.6, look=(-1.0, 0.0), lid=0.55)
J3.key(BZ2 + 0.5, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, 0.0), lid=0.5)
J3.key(PULL[0] + 1.2, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, -0.6), lid=0.3)
J3.key(DRAPE3 + 0.05, "judge_rest", "deadpan", dur=0.1, ease="snap", turn=-0.6, look=(-1.0, 0.0), lid=0.2)
J3.key(GOLDT + 0.35, "judge_clap_o", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.3)
J3.key(LAND + 0.5, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, -0.3), lid=0.4)
J3.blinks = [3.1, 9.0, 14.2, 20.5, 26.0, 34.0, 41.0]; J3.done()

JM = NPC(JMX, "judge_arms", "deadpan", s=1.0, hair="bald", turn=-0.6, look=(-1.0, 0.0), lid=0.45, brow=-0.3)
JM.key(SKID + 0.4, "judge_arms", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.1), lid=0.45, brow=-0.3)
JM.key(CARD1[0], "judge_card", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, 0.0), lid=0.45, brow=-0.3)
JM.key(CARD1[1], "judge_arms", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, 0.0), lid=0.45, brow=-0.3)
JM.key(UP_T + 0.1, "judge_arms", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, -0.9), lid=0.3, brow=-0.3)
JM.key(BONKS[1], "judge_arms", "deadpan", dur=0.2, turn=-0.6, look=(-1.0, 0.0), lid=0.55, brow=-0.4)
JM.key(DANCE[0] + 0.8, "judge_arms", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.1), lid=0.6, brow=-0.45)
JM.key(HOVER0, "judge_hover", "deadpan", dur=HOVER1 - HOVER0, turn=-0.6, look=(-1.0, 0.0), lid=0.4, brow=-0.35)
JM.key(PULL[0] + 1.5, "judge_hover", "deadpan", dur=0.6, turn=-0.6, look=(-1.0, -0.4), lid=0.3, brow=-0.2)
JM.key(DRAPE1 + 0.2, "judge_hover", "deadpan", dur=0.2, turn=-0.3, look=(-0.3, 0.0), lid=0.3, brow=-0.1)
JM.key(DRAPE1 + 0.7, "judge_hover", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.4), lid=0.3, brow=-0.2)
JM.key(DRAPE3 + 0.2, "judge_hover", "deadpan", dur=0.2, turn=-0.1, look=(0.6, 0.0), lid=0.3)
JM.key(DRAPE3 + 0.7, "judge_hover", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.3), lid=0.3, brow=-0.1)
JM.key(FLAG_UP + 0.2, "judge_hover", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.2), lid=0.35, brow=0.2)
JM.key(DESC0, "judge_hover", "deadpan", dur=0.1, turn=-0.6, look=(-1.0, 0.0), lid=0.4, brow=0.0)
JM.key(DESC1, "judge_slam", "deadpan", dur=DESC1 - DESC0, turn=-0.6, look=(-1.0, 0.0), lid=0.4,
       lelb=(440, 960), lhand=(420, 1000))
JM.key(SLIDE0, "judge_gold_hover", "deadpan", dur=SLIDE1 - SLIDE0, turn=-0.6, look=(-1.0, 0.0), lid=0.35, smile=0.15)
JM.key(GOLDT - 0.03, "judge_gold", "deadpan", dur=0.06, ease="snap", turn=-0.6, look=(-1.0, 0.0), lid=0.3, smile=0.3)
JM.key(GOLDT + 0.6, "judge_rest", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, 0.0), lid=0.35, smile=0.25)
JM.key(LAND + 0.2, "judge_rest", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.3), lid=0.4, smile=0.1)
JM.key(CLAP0, "judge_clap_o", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.3), lid=0.45)
for tc in CLAPS:
    JM.key(tc - 0.12, "judge_clap_c", "deadpan", dur=0.12, ease="inn", turn=-0.6, look=(-1.0, -0.3), lid=0.45)
    JM.key(tc + 0.05, "judge_clap_o", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.3), lid=0.45)
JM.blinks = [6.0, 13.0, 22.6, 31.0, 36.0, 42.2]; JM.done()

def jm_hook(p, t):
    if HANG0 <= t < DESC0:                                  # the hovering hand trembles
        k = ramp(t, HANG0, HANG0 + 0.3)
        p["lhand"] = (p["lhand"][0] + k * 3 * math.sin(t * 47), p["lhand"][1] + k * 4 * math.sin(t * 39))
    if GOLDT <= t < GOLDT + 0.12:
        pass
    return p

def sweater(cr, q):
    E67.torso(cr, q, (0.12, 0.12, 0.14), w_top=42, w_bot=50, sid=70100)
    nk = q["neck"]
    sk_poly(cr, [(nk[0] - 26, nk[1] + 12), (nk[0], nk[1] + 70), (nk[0] + 26, nk[1] + 12)], 3, sid=70101, fill=(0.95, 0.93, 0.9))
def slick(cr, q):
    hx, hy = q["head"]
    cr.save(); cr.translate(hx, hy); cr.rotate(q.get("tilt", 0.0))
    pts = [(-R * 0.98, -R * 0.3), (-R * 0.95, -R * 0.9), (-R * 0.3, -R * 1.18), (R * 0.5, -R * 1.15), (R * 1.02, -R * 0.75),
           (R * 0.99, -R * 0.3), (R * 0.6, -R * 0.62), (-R * 0.5, -R * 0.62)]
    sk_poly(cr, pts, 5, sid=70102, fill=(0.14, 0.11, 0.10))
    cr.restore()

def draw_mean(cr, t):
    p, x = JM.pose_at(t); p = jm_hook(p, t); p = C.constrain(p)
    E67._guy_clothed(cr, t, p, JM, sweater, slick)
    L.draw_grips(cr, p)
    if CARD1[0] + 0.2 <= t < CARD1[1] + 0.2:
        lh = p["lhand"]
        sk_rect(cr, lh[0] - 190, lh[1] - 260, lh[0] + 170, lh[1] - 20, 6, sid=70110, fill=WHITE)
        draw_text(cr, "TALENT?", lh[0] - 10, lh[1] - 140, 88, color=(20, 20, 26))
    return p

def draw_side_judge(cr, t, N, kind):
    p, x = N.pose_at(t)
    E67.LOOKS[kind](cr, t, p, N)
    L.draw_grips(cr, p)
    return p

# ================================================================ HIM: lift / surf / pile
def pile_h(t):
    """height of the scarf pile around his X mark."""
    if t < PULL[0] + 0.4: return 0.0
    return 700 * ramp(t, PULL[0] + 0.4, PULL[1], "inn") ** 0.85
def pile_w(t): return 140 + 0.62 * pile_h(t)

SURF_X0, SURF_X1 = ST + 900, ST - 350
def surf_lift(t):
    """extra upward offset while he is carried / tossed / falling."""
    if CUT_SURF - FR <= t < TOSS: return 40 + 20 * math.sin((t - CUT_SURF) * 7)
    if TOSS <= t < FALL0:
        u = (t - TOSS) / (TOSS_TOP - TOSS)
        return 40 + 2660 * min(1.0, 1 - (1 - min(u, 1.0)) ** 2)
    if FALL0 <= t < LAND:
        u = ramp(t, FALL0, LAND, "inn")
        return lerp(2700, pile_h(t) - 150, u)
    return 0.0

def on_pile(t): return LAND <= t < CUT_ASK - FR

def draw_guy_w(cr, t, p, bl):
    if in_game(t):
        _DG(cr, t, p, bl); attached(cr, t, p); return
    lf = 0.0
    if surfing(t) or (TOSS <= t < LAND): lf = surf_lift(t)
    if on_pile(t): lf = pile_h(t) - 150
    cr.save(); cr.translate(0, -lf)
    if TOSS <= t < FALL0:
        fx = (p["hip"][0]); cr.translate(fx, FLOOR_Y - 700); cr.rotate(-2.5 * (t - TOSS)); cr.translate(-fx, -(FLOOR_Y - 700))
    if lf < 5 and not surfing(t):
        L.draw_shadow(cr, (p["lfoot"][0] + p["rfoot"][0]) / 2, scale=0.9)
    _DG(cr, t, p, bl)
    attached(cr, t, p)
    cr.restore()
L.draw_guy = draw_guy_w

def attached(cr, t, p):
    E63.draw_tag(cr, p, written=1.0); E66.draw_bracelet(cr, p)
    if asking(t): return
    if FLAG <= t < LAND:
        draw_flag_held(cr, t, p)

def draw_flag_held(cr, t, p):
    hx, hy = p["rhand"]
    s = back_out(min(1.0, (t - FLAG) / 0.2), 2.0) if t < FLAG + 0.2 else 1.0
    cr.save(); cr.translate(hx, hy); cr.scale(max(0.05, s), max(0.05, s))
    sketch_line(cr, [(0, 30), (0, -230)], 7, sid=70200, amp=0.2, color=(0.35, 0.25, 0.15))
    w = 6 * math.sin(t * 7)
    sk_poly(cr, [(0, -230), (190, -190 + w), (0, -140)], 5, sid=70201, fill=(0.98, 0.96, 0.9))
    draw_text(cr, "TA-DA.", 72, -186 + w * 0.5, 30, color=(200, 30, 40))
    cr.restore()

# ---------------------------------------------------------------- digging at his hip (no pocket)
HIP = (588, 1092)
DIGS = [(DIG_B, POP_B), (DIG_X, POP_X), (DIG_S, POP_S)]
def dig_hook(t, p):
    ox = p["hip"][0] - 540
    for d, pp in DIGS:
        if d <= t < pp:
            u = ramp(t, d, d + 0.2); dig = ramp(t, d + 0.2, d + 0.25) * (1 - ramp(t, pp - 0.1, pp))
            p["rhand"] = lerp(p["rhand"], (HIP[0] + ox + 14 * math.sin(t * 24) * dig, HIP[1] + 6 * math.sin(t * 31) * dig), u)
            p["rhand_t"] = "mitt"
    return p

def burst_at(cr, t, t0, x, y, r0=90, r1=170):
    if t0 <= t < t0 + 0.3: L.burst_lines(cr, x, y, (t - t0) / 0.35, r0=r0, r1=r1, n=10, sid=70)

# ---------------------------------------------------------------- juggling
def jug_phase(t):
    a, b = JUG; D = b - a
    u = min(1.0, max(0.0, (t - a) / D))
    return D * (0.75 * u + (2.1 - 0.75) * u * u / 2)
def jug_height(t): return 260 + 380 * ramp(t, JUG[0], JUG[1], "inn")
BALL_COL = [(0.90, 0.20, 0.20), (0.20, 0.55, 0.90), (0.98, 0.78, 0.15)]

def jug_hook(t, p):
    if JUG[0] - 0.3 <= t < UP_T + 0.5:
        ph = jug_phase(t) * 2
        d = 18 + 14 * ramp(t, JUG[0], JUG[1])
        if t < JUG[1]:
            p["lhand"] = (p["lhand"][0] + 10 * math.cos(ph * math.pi * 2), p["lhand"][1] + d * math.sin(ph * math.pi * 2))
            p["rhand"] = (p["rhand"][0] - 10 * math.cos(ph * math.pi * 2), p["rhand"][1] - d * math.sin(ph * math.pi * 2))
    return p

def ball_pos(t, i, p):
    """(x, y) of ball i, or None."""
    lx, ly = p["lhand"]; rx, ry = p["rhand"]
    if POP_B <= t < JUG[0]:
        return [(lx, ly - 40), (rx, ry - 40), (lx + 30, ly - 90)][i]
    if JUG[0] <= t < UP_T:
        s = (jug_phase(t) + i / 3.0) % 1.0
        H = jug_height(t)
        if s < 0.72:
            u = s / 0.72
            return (lerp(lx, rx, u), lerp(ly, ry, u) - 40 - H * 4 * u * (1 - u))
        u = (s - 0.72) / 0.28
        return (lerp(rx, lx, u), lerp(ry, ly, u) - 40 - 60 * 4 * u * (1 - u))
    return None

def falling_ball(t, i, hx, top):
    """after UP_T: each ball goes up high, comes down on his head at BONKS[i], bounces off and rolls away."""
    tb = BONKS[i]
    if t < UP_T: return None
    x0 = hx + (-60, 60, 0)[i]
    if t < tb:
        u = (t - UP_T) / (tb - UP_T)
        return (lerp(x0, hx + (i - 1) * 20, u), top - 60 - 1900 * 4 * u * (1 - u) * (1.0 if u < 0.5 else 1.0) - 0 * u)
    d = (-1, 1, -1)[i]
    u = t - tb
    if u > 1.6: return None
    x = hx + (i - 1) * 20 + d * 650 * u
    y0 = top - 50
    fl = FLOOR_Y - 50
    tl = 0.42
    if u < tl:
        k = u / tl; y = lerp(y0, fl, k) - 230 * 4 * k * (1 - k)
    else:
        k = ((u - tl) % 0.3) / 0.3; y = fl - 70 * 4 * k * (1 - k) * max(0.0, 1 - (u - tl) / 1.0)
    return (x, y)

def draw_ball(cr, x, y, i, r=36):
    sk_circ(cr, x, y, r, 5, sid=70300 + i, fill=BALL_COL[i])
    cr.arc(x - r * 0.35, y - r * 0.35, r * 0.22, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.7); cr.fill()

# ---------------------------------------------------------------- the scarf
SCARF_COLS = [(0.90, 0.18, 0.20), (0.98, 0.78, 0.15), (0.20, 0.55, 0.90), (0.35, 0.75, 0.35), (0.62, 0.28, 0.72), (0.98, 0.50, 0.15)]
def pull_phase(t):
    a, b = PULL; D = b - a
    u = min(1.0, max(0.0, (t - a) / D))
    return D * (1.0 * u + (3.4 - 1.0) * u * u / 2)        # strokes done
def stroke_u(t):
    """0 = hand at the bottom (in the pile / at the hip), 1 = at the top of a pull."""
    s = pull_phase(t) % 1.0
    return math.sin(math.pi * s) ** 1.2 if s < 1.0 else 0.0
def pulled_len(t): return 430 * pull_phase(t)

def pull_bottom(t, ox):
    top = FLOOR_Y - pile_h(t) * 0.92
    return (HIP[0] + ox, min(HIP[1], top + 10))

def pull_hook(t, p):
    ox = p["hip"][0] - 540
    if POP_S <= t < PULL[0]:
        p["rhand"] = (HIP[0] + ox + 20, HIP[1] - 30); p["rhand_t"] = "grip"
    if PULL[0] <= t < FLAG:
        b = pull_bottom(t, ox); u = stroke_u(t)
        top = (ox + 700, 640)
        p["rhand"] = lerp(b, top, u); p["relb"] = lerp((ox + 650, 1040), (ox + 650, 860), u); p["rhand_t"] = "grip"
        p["lhand"] = (ox + 470, min(1000, b[1] + 40)); p["lelb"] = (ox + 450, 930)
    if FLAG <= t < HANG0 + 1.5:
        up = ramp(t, FLAG, FLAG_UP)
        b = pull_bottom(t, ox)
        p["rhand"] = lerp(b, (ox + 690, 600), up); p["relb"] = (ox + 650, lerp(1000, 800, up)); p["rhand_t"] = "grip"
    return p

def scarf_path(cr, pts, t, sid=70400, w=30, off=0.0):
    """draw a knotted chain of scarves along a polyline, colours sliding along with `off`."""
    if len(pts) < 2: return
    seg = 150.0
    acc = off
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 0.5: continue
        n = max(1, int(ln / 12))
        for j in range(n):
            a0 = j / n; a1 = (j + 1) / n
            xa, ya = lerp(x0, x1, a0), lerp(y0, y1, a0); xb, yb = lerp(x0, x1, a1), lerp(y0, y1, a1)
            ci = int((acc + ln * a0) / seg)
            cr.move_to(xa, ya); cr.line_to(xb, yb)
            cr.set_source_rgb(*SCARF_COLS[ci % len(SCARF_COLS)]); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        acc += ln
    # ink edges
    cr.set_line_cap(cairo.LINE_CAP_BUTT)

def bez_pts(a, c, b, n=16):
    return [((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1])
            for u in (k / n for k in range(n + 1))]

def draw_pile(cr, t):
    h = pile_h(t)
    if h < 4: return
    w = pile_w(t)
    pts = []
    for k in range(41):
        u = -1 + 2 * k / 40
        bump = 1 + 0.06 * math.sin(k * 1.7 + 0.5) + 0.04 * math.sin(k * 3.1)
        y = FLOOR_Y - h * max(0.0, 1 - abs(u) ** 2.2) ** 0.6 * bump
        pts.append((ST + u * w, min(FLOOR_Y, y)))
    cr.save()
    cr.move_to(ST - w, FLOOR_Y)
    for x, y in pts: cr.line_to(x, y)
    cr.line_to(ST + w, FLOOR_Y); cr.close_path()
    cr.set_source_rgb(*SCARF_COLS[0]); cr.fill_preserve(); cr.clip()
    rr = random.Random(70)
    for k in range(int(30 + h / 8)):
        x = ST + rr.uniform(-w, w); y = FLOOR_Y - rr.uniform(0, h * 1.05)
        cr.move_to(x - 90, y); cr.curve_to(x - 40, y - 70, x + 40, y + 70, x + 90, y)
        cr.set_source_rgb(*SCARF_COLS[k % len(SCARF_COLS)]); cr.set_line_width(30); cr.stroke()
    for k in range(int(12 + h / 25)):
        x = ST + rr.uniform(-w, w); y = FLOOR_Y - rr.uniform(0, h)
        cr.arc(x, y, 14, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
    cr.restore()
    sketch_line(cr, [(ST - w, FLOOR_Y)] + pts + [(ST + w, FLOOR_Y)], 6, sid=70410, amp=0.5)

def drape(cr, t, N, t0, sid):
    """a scarf draped over a judge's head (after it lands)."""
    if t < t0: return
    p, x = N.pose_at(t)
    hx, hy = p["head"]
    u = back_out(min(1.0, (t - t0) / 0.2), 1.5)
    cr.save(); cr.translate(hx, hy - R * 0.9)
    pts = [(-R * 1.25, 0), (-R * 0.9, -R * 0.55 * u), (0, -R * 0.75 * u), (R * 0.9, -R * 0.55 * u), (R * 1.25, 0),
           (R * 1.25, R * 0.35), (R * 0.9, R * 0.12), (-R * 0.9, R * 0.12), (-R * 1.25, R * 0.35)]
    sk_poly(cr, pts, 5, sid=sid, fill=SCARF_COLS[(sid // 7) % 6])
    for d in (-1, 1):
        sk_poly(cr, [(d * R * 1.05, R * 0.2), (d * R * 1.35, R * 0.2), (d * R * 1.3, R * 1.5), (d * R * 1.0, R * 1.45)], 4, sid=sid + 1 + (d > 0),
                fill=SCARF_COLS[(sid // 7 + 2) % 6])
    cr.restore()

# ================================================================ THE STAGE
CURTAIN = (0.55, 0.06, 0.10); CURTAIN_D = (0.38, 0.03, 0.07)
WOOD = (0.62, 0.40, 0.22); WOOD_D = (0.45, 0.28, 0.14)
HALL = (0.08, 0.07, 0.12)
def vis(cr):
    x0, y0 = cr.device_to_user(0, 0); x1, y1 = cr.device_to_user(L.W, L.H)
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def screen_state(t):
    if t >= STAR_ON: return "star"
    if t >= FAME: return "fame"
    if t >= GOLDT: return "gold"
    return "xs"

def followers(t):
    if t < FAME: return 0
    u = ramp(t, FAME, STAR_ON - 0.2, "inn")
    return int(99999999 * u ** 2.2)

def draw_screen(cr, t):
    x0, x1 = SCR_X - SCR_W / 2, SCR_X + SCR_W / 2
    sk_rect(cr, x0 - 30, SCR_T - 150, x1 + 30, SCR_B + 30, 8, sid=70500, fill=(0.12, 0.12, 0.15), amp=0.4)
    # marquee strip with bulbs
    sk_rect(cr, x0 - 30, SCR_T - 150, x1 + 30, SCR_T - 20, 6, sid=70501, fill=(0.75, 0.10, 0.15), amp=0.4)
    draw_text(cr, "THE BIG SHOT", SCR_X, SCR_T - 85, 84, color=(255, 222, 90))
    for k in range(18):
        bx = x0 - 10 + k * (SCR_W + 20) / 17
        on = (int(t * 6) + k) % 2 == 0
        for by in (SCR_T - 140, SCR_T - 30):
            cr.arc(bx, by, 9, 0, 2 * math.pi); cr.set_source_rgb(*((1.0, 0.95, 0.6) if on else (0.6, 0.5, 0.3))); cr.fill()
    cr.rectangle(x0, SCR_T, SCR_W, SCR_B - SCR_T); cr.set_source_rgb(0.05, 0.06, 0.10); cr.fill()
    st = screen_state(t)
    mid = (SCR_T + SCR_B) / 2
    if st == "xs":
        for k, tb in enumerate((BZ1, BZ2, None)):
            cx = SCR_X + (k - 1) * 310
            lit = tb is not None and t >= tb
            fl = 1.0 if not lit else (0.55 + 0.45 * (int((t - tb) * 8) % 2) if t < tb + 0.6 else 1.0)
            sk_rect(cr, cx - 125, mid - 150, cx + 125, mid + 150, 5, sid=70510 + k, fill=(0.14, 0.14, 0.18), amp=0.3)
            col = (RED[0] * fl, RED[1] * fl, RED[2] * fl) if lit else (0.28, 0.28, 0.32)
            cr.move_to(cx - 85, mid - 110); cr.line_to(cx + 85, mid + 110); cr.move_to(cx + 85, mid - 110); cr.line_to(cx - 85, mid + 110)
            cr.set_source_rgb(*col); cr.set_line_width(48); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
            cr.set_line_cap(cairo.LINE_CAP_BUTT)
    elif st == "gold":
        cr.rectangle(x0, SCR_T, SCR_W, SCR_B - SCR_T); cr.set_source_rgb(*GOLD); cr.fill()
        for k in range(12):
            a = k * math.pi / 6 + t * 1.5
            cr.move_to(SCR_X, mid); cr.line_to(SCR_X + 800 * math.cos(a - 0.12), mid + 800 * math.sin(a - 0.12))
            cr.line_to(SCR_X + 800 * math.cos(a + 0.12), mid + 800 * math.sin(a + 0.12)); cr.close_path()
        cr.save(); cr.rectangle(x0, SCR_T, SCR_W, SCR_B - SCR_T); cr.clip()
        cr.set_source_rgba(1, 1, 0.85, 0.5); cr.fill(); cr.restore()
        O.draw_star(cr, SCR_X, mid - 60, 150 + 12 * math.sin(t * 9), color=(1.0, 0.98, 0.85), ang=0.0)
        draw_text(cr, "GOLDEN!", SCR_X, mid + 190, 100, color=(120, 60, 0))
    elif st == "fame":
        draw_text(cr, "TRENDING #1", SCR_X, mid - 180, 92, color=(255, 80, 110))
        draw_text(cr, "FOLLOWERS", SCR_X, mid - 50, 60, color=(230, 230, 240))
        draw_text(cr, f"{followers(t):,}", SCR_X, mid + 110, 130, color=(255, 255, 255))
    else:
        draw_text(cr, "TONIGHT'S STAR:", SCR_X, mid - 110, 88, color=(255, 222, 90))
        draw_text(cr, "?", SCR_X, mid + 120, 260, color=(255, 255, 255))
        draw_text(cr, "99,999,999 FOLLOWERS", SCR_X, mid + 280, 44, color=(200, 200, 215))
    cr.rectangle(x0, SCR_T, SCR_W, SCR_B - SCR_T); cr.set_source_rgb(*INKC); cr.set_line_width(6); cr.stroke()

def curtains(cr, vx0, vx1, vy0):
    cr.rectangle(vx0, vy0, vx1 - vx0, FLOOR_Y - vy0); cr.set_source_rgb(*CURTAIN); cr.fill()
    k0 = int(math.floor(vx0 / 160)); k1 = int(math.ceil(vx1 / 160))
    for k in range(k0, k1 + 1):
        x = k * 160
        cr.rectangle(x + 95, vy0, 40, FLOOR_Y - vy0); cr.set_source_rgb(*CURTAIN_D); cr.fill()
        cr.move_to(x, vy0); cr.line_to(x, FLOOR_Y)
    cr.set_source_rgba(0.2, 0.02, 0.05, 0.6); cr.set_line_width(4); cr.stroke()
    # the top valance
    cr.rectangle(vx0, vy0, vx1 - vx0, (FLOOR_Y - 2700) - vy0 if FLOOR_Y - 2700 > vy0 else 0); cr.set_source_rgb(*CURTAIN_D); cr.fill()

def stage_floor(cr, vx0, vx1, vy1):
    cr.rectangle(vx0, FLOOR_Y, vx1 - vx0, 150); cr.set_source_rgb(*WOOD); cr.fill()
    k0 = int(math.floor(vx0 / 240)); k1 = int(math.ceil(vx1 / 240))
    for k in range(k0, k1 + 1):
        x = k * 240
        cr.move_to(x, FLOOR_Y); cr.line_to(x - 40, FLOOR_Y + 150)
    cr.set_source_rgb(*WOOD_D); cr.set_line_width(4); cr.stroke()
    cr.rectangle(vx0, FLOOR_Y + 150, vx1 - vx0, 40); cr.set_source_rgb(0.25, 0.15, 0.08); cr.fill()
    cr.rectangle(vx0, FLOOR_Y + 190, vx1 - vx0, vy1 - FLOOR_Y - 190); cr.set_source_rgb(*HALL); cr.fill()
    sketch_line(cr, [(vx0, FLOOR_Y), (vx1, FLOOR_Y)], 6, sid=70600, amp=0.6)
    # the X mark
    for d in (-1, 1):
        cr.move_to(ST - 70, FLOOR_Y + 30 + d * 0); cr.line_to(ST + 70, FLOOR_Y + 110)
        cr.move_to(ST + 70, FLOOR_Y + 30); cr.line_to(ST - 70, FLOOR_Y + 110)
    cr.set_source_rgb(0.98, 0.92, 0.55); cr.set_line_width(16); cr.stroke()

def spotlight(cr, t):
    if t < SPOT or surfing(t) or (TOSS <= t < LAND - 0.2): return
    a = ramp(t, SPOT, SPOT + 0.1)
    x = ST if t >= LAND - 0.2 or t < CUT_SURF else ST
    top = FLOOR_Y - 3300
    cr.move_to(x - 60, top); cr.line_to(x + 60, top); cr.line_to(x + 380, FLOOR_Y + 60); cr.line_to(x - 380, FLOOR_Y + 60); cr.close_path()
    cr.set_source_rgba(1.0, 0.97, 0.80, 0.16 * a); cr.fill()
    cr.save(); cr.translate(x, FLOOR_Y + 60); cr.scale(1, 0.18); cr.arc(0, 0, 380, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1.0, 0.97, 0.80, 0.35 * a); cr.fill()

def desk_back(cr, t):
    """the judges (behind the desk)."""
    draw_side_judge(cr, t, J1, "queen")
    drape(cr, t, J1, DRAPE1 + 0.35, 70700)
    draw_mean(cr, t)
    draw_side_judge(cr, t, J3, "diva")
    drape(cr, t, J3, DRAPE3 + 0.35, 70714)

def buzzer(cr, x, t, t_hit, gold=False, sid=70800):
    press = 0.0
    if t_hit is not None and t_hit <= t < t_hit + 0.25: press = 1 - (t - t_hit) / 0.25
    r = 62 if gold else 44
    sk_rect(cr, x - r - 14, DESK_TOP - 24, x + r + 14, DESK_TOP, 4, sid=sid, fill=(0.2, 0.2, 0.24), amp=0.3)
    cr.save(); cr.translate(x, DESK_TOP - 24); cr.scale(1, 0.8 - 0.35 * press)
    cr.arc(0, 0, r, math.pi, 2 * math.pi); cr.close_path()
    col = GOLD if gold else RED
    glow = t_hit is not None and t >= t_hit
    if glow and gold: col = (1.0, 0.92, 0.5)
    cr.set_source_rgb(*col); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    cr.arc(-r * 0.35, -r * 0.5, r * 0.18, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.7); cr.fill()
    cr.restore()
    if gold:
        O.draw_star(cr, x, DESK_TOP - 24 - r * 0.45, 16, color=(1.0, 1.0, 0.9))

def desk_front(cr, t):
    sk_rect(cr, DESK0, DESK_TOP, DESK1, FLOOR_Y + 20, 7, sid=70900, fill=(0.16, 0.16, 0.20), amp=0.4)
    cr.rectangle(DESK0 + 20, DESK_TOP + 40, DESK1 - DESK0 - 40, 24); cr.set_source_rgb(*GOLD_D); cr.fill()
    for x in (J1X, JMX, J3X):
        draw_text(cr, "JUDGE", x, DESK_TOP + 170, 40, color=(200, 200, 210))
    buzzer(cr, RB1, t, BZ1, sid=70910); buzzer(cr, RBM, t, None, sid=70920); buzzer(cr, RB3, t, BZ2, sid=70930)
    buzzer(cr, GB, t, GOLDT, gold=True, sid=70940)

def boombox_on_floor(cr, t):
    if t < POP_X: return
    s = back_out(min(1.0, (t - POP_X) / 0.25), 1.8) if t < POP_X + 0.25 else 1.0
    play = 1.0 if PLAY <= t < BZ2 else 0.0
    cr.save(); cr.translate(BBX, FLOOR_Y); cr.scale(max(0.05, s), max(0.05, s)); cr.translate(-BBX, -FLOOR_Y)
    O.draw_boombox(cr, BBX, FLOOR_Y - 115, s=0.8, t=t, play=play)
    cr.restore()
    if PLAY <= t < BZ2:
        for k in range(3):
            u = ((t - PLAY) * 0.8 + k / 3) % 1.0
            O.draw_note(cr, BBX - 60 + 80 * k + 40 * math.sin(u * 6), FLOOR_Y - 300 - 380 * u, s=1.2, alpha=1 - u, double=k == 1)

def stage(cr, t):
    vx0, vy0, vx1, vy1 = vis(cr)
    curtains(cr, vx0, vx1, vy0)
    draw_screen(cr, t)
    stage_floor(cr, vx0, vx1, vy1)
    spotlight(cr, t)
    desk_back(cr, t)
    desk_front(cr, t)
    boombox_on_floor(cr, t)
    # the stuck flag after the landing
    if t >= LAND:
        fx = ST - 420
        sketch_line(cr, [(fx, FLOOR_Y), (fx + 10, FLOOR_Y - 260)], 7, sid=70210, amp=0.2, color=(0.35, 0.25, 0.15))
        sk_poly(cr, [(fx + 10, FLOOR_Y - 260), (fx + 200, FLOOR_Y - 220), (fx + 8, FLOOR_Y - 170)], 5, sid=70211, fill=(0.98, 0.96, 0.9))
        draw_text(cr, "TA-DA.", fx + 82, FLOOR_Y - 216, 30, color=(200, 30, 40))

def game(cr, t):
    vx0, vy0, vx1, vy1 = vis(cr)
    E69.vis_range = lambda tt, pad=300: (vx0 - pad, vx1 + pad, vy0 - pad, vy1 + pad)
    E69.game_world(cr, TF69)

def world(cr, t):
    if in_game(t): game(cr, t)
    else: stage(cr, t)

# ---------------------------------------------------------------- the audience (front layer)
def audience(cr, t):
    vx0, vy0, vx1, vy1 = vis(cr)
    stand = ramp(t, GOLDT + 0.2, GOLDT + 0.6) if t < CUT_ASK - FR else 0.0
    rows = ((FLOOR_Y + 330, 230, 0), (FLOOR_Y + 470, 250, 115))
    for ri, (yb, gap, off) in enumerate(rows):
        k0 = int(math.floor((vx0 - off) / gap)) - 1; k1 = int(math.ceil((vx1 - off) / gap)) + 1
        for k in range(k0, k1 + 1):
            x = k * gap + off + 30 * math.sin(k * 2.3)
            hh = random.Random(k * 31 + ri).uniform(-20, 20)
            lift = stand * (80 + 20 * math.sin(t * 9 + k)) if ri == 0 else stand * (60 + 20 * math.sin(t * 8 + k * 1.3))
            y = yb + hh - lift
            col = (0.05, 0.05, 0.09) if ri == 0 else (0.02, 0.02, 0.05)
            arms = stand > 0.3 or (REACH <= t < TOSS and ri == 0)
            if arms:
                sx = t * 0 + k
                for d in (-1, 1):
                    ax = x + d * 55; ay = y + 40
                    hx = x + d * 75 + 12 * math.sin(t * 7 + k + d); hy = y - 190 - 30 * math.sin(t * 5 + k)
                    if surfing(t) and t < TOSS and ri == 0:
                        # hands under him
                        sx_, sy_ = surf_body_pt(t, x)
                        if sx_ is not None: hx, hy = x + d * 50, sy_ + 20
                    cr.move_to(ax, ay); cr.line_to(hx, hy); cr.set_source_rgb(*col); cr.set_line_width(26); cr.stroke()
                    cr.arc(hx, hy, 22, 0, 2 * math.pi); cr.fill()
                if ri == 0 and stand > 0.3 and (k % 3 == 0):
                    px_, py_ = x + 80, y - 220
                    cr.rectangle(px_ - 20, py_ - 34, 40, 68); cr.set_source_rgb(0.2, 0.2, 0.26); cr.fill()
            cr.move_to(x - 95, y + 200); cr.curve_to(x - 95, y + 40, x + 95, y + 40, x + 95, y + 200); cr.close_path()
            cr.set_source_rgb(*col); cr.fill()
            cr.arc(x, y, 62, 0, 2 * math.pi); cr.fill()
    # phone flashes
    if GOLDT + 0.4 <= t < CUT_ASK - FR:
        rate = 14 if t < STAR_ON else 22
        slot = int(t * rate)
        for s in range(slot - 2, slot + 1):
            rr = random.Random(s)
            for m in range(3):
                fx = rr.uniform(vx0, vx1); fy = FLOOR_Y + rr.uniform(60, 240)
                u = (t * rate - s) / 3.0
                if 0 <= u < 1:
                    a = (1 - u) ** 1.5
                    cr.arc(fx, fy, 70 * (0.5 + u), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.95, 0.35 * a); cr.fill()
                    O.draw_star(cr, fx, fy, 60 * (0.6 + 0.6 * u), color=(1.0, 1.0, 1.0), ang=0.3, alpha=a)

def surf_x(t):
    return lerp(SURF_X0, SURF_X1, ramp(t, CUT_SURF, SURF1, "linear"))
def surf_body_pt(t, x):
    """where his body is above audience member at x (y), if under him."""
    bx = surf_x(t)
    if abs(x - bx) > 380: return (None, None)
    return (bx, FLOOR_Y - 25 - surf_lift(t))

def front_props(cr, t, p, ly):
    if ly == "back":
        return
    if in_game(t) or asking(t):
        if asking(t): audience(cr, t)
        return
    # juggling balls
    for i in range(3):
        bp = ball_pos(t, i, p)
        if bp: draw_ball(cr, bp[0], bp[1], i)
        fb = falling_ball(t, i, p["head"][0], p["head"][1] - R)
        if fb and fb[0] is not None: draw_ball(cr, fb[0], fb[1], i)
    burst_at(cr, t, POP_B, p["rhand"][0] - 60, p["rhand"][1] - 60)
    burst_at(cr, t, POP_X, BBX, FLOOR_Y - 120, 150, 250)
    # the scarf
    ox = p["hip"][0] - 540
    draw_pile(cr, t)
    if POP_S <= t < FLAG + 0.02:
        b = pull_bottom(t, ox)
        hx, hy = p["rhand"]
        off = -pulled_len(t)
        ptsA = [b, (hx, hy)]
        # from the hand: arcs over and down onto the pile (or out to a judge)
        tgt = None
        for td, N in ((DRAPE1, J1), (DRAPE3, J3)):
            if td <= t < td + 0.35:
                jp, jx = N.pose_at(t); u = ramp(t, td, td + 0.35, "out")
                tgt = lerp((hx + 200, hy - 100), (jp["head"][0], jp["head"][1] - R), u)
        if tgt is None:
            tgt = (ST + 0.6 * pile_w(t) + 40, FLOOR_Y - pile_h(t) * 0.5 - 10)
        ctl = ((hx + tgt[0]) / 2, min(hy, tgt[1]) - 260)
        if t >= PULL[0]:
            scarf_path(cr, bez_pts((hx, hy), ctl, tgt), t, off=off + math.hypot(hx - b[0], hy - b[1]))
        scarf_path(cr, ptsA, t, off=off)
        L.draw_grips(cr, p)
    burst_at(cr, t, POP_S, p["rhand"][0], p["rhand"][1] - 30)
    burst_at(cr, t, FLAG, p["rhand"][0] + 60, p["rhand"][1] - 150)
    # confetti
    if t >= GOLDT:
        vx0, vy0, vx1, vy1 = vis(cr)
        for k, (t0, sd) in enumerate(((GOLDT, 1), (GOLDT + 0.15, 5), (GOLDT + 1.2, 9), (FAME, 13), (STAR_ON, 17))):
            if t - t0 < 7:
                O.draw_confetti(cr, t, t0 - 0.6, vx0 - 200, vx1 + 200, vy0 - 100 + 0 * k, n=90, seed=sd)
    if t >= CONF1 - 0.2 and t < CUT_ASK:
        hx, hy = p["head"]; lf = pile_h(t) - 150 if on_pile(t) else 0
        u = ramp(t, CONF1, CONF_LAND, "linear")
        cx = hx + 10 + 60 * math.sin(u * 9) * (1 - u); cy = lerp(hy - 1600, hy - R - 14, u) - lf + (0 if u < 1 else 0)
        cr.save(); cr.translate(cx, cy); cr.rotate(0.6 * math.sin(u * 8) if u < 1 else 0.2)
        cr.rectangle(-20, -10, 40, 20); cr.set_source_rgb(*GOLD); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(3); cr.stroke()
        cr.restore()
    audience(cr, t)
    if CUT_SURF - FR <= t < TOSS + 0.3:
        draw_guy_w(cr, t, p, L.blink_amt(t))

# ================================================================ HIM
S = M.Scene(start_body="stand", start_face="deadpan", x0=HX69 - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He tries to be become famous", "0", t0=0.3)
CAM0 = cam(HX69 - 60, 0.8)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0
S.background(world)
S.hook(dig_hook); S.hook(jug_hook); S.hook(pull_hook)
S.prop(front_props)

# ---------------------------------------------------------------- A: his game
S.read_card(T_READ, react="deadpan", lines=1, dur=1.0, face="deadpan")
S.set(LOOKR, "stand", "deadpan", dur=0.15, look=(1.0, 0.0), lid=0.4)
S.set(LOOKR + 0.12, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.4)
S.run_to(RUN0, HX69 + 1500 - 540, RUN_D)
S.camera(RUN0 + 0.1, *cam(HX69 + 1300, 0.8), RUN_D, "inn")
S.sfx(RUN0, "whoosh", 0.05, dur=0.6)

# ---------------------------------------------------------------- B: the stage
S.cut(CUT1 - FR, cam=cam(ST - 250, 0.62), x=ST - 1500 - 540)
S.set(CUT1 - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.4, run=1.0)
S.xkeys.append((CUT1, ST - 540, SKID - CUT1, "out")); S.x = ST - 540
S.set(SKID - 0.1, run=0.0, lean=-0.12, dur=0.1, ease="snap", clear=False)
S.set(SKID + 0.15, lean=0.0, dur=0.3, ease="back", clear=False)
S.sfx(SKID - 0.15, "skid", 0.06, dur=0.35)
S.set(SPOT, "stand", "deadpan", dur=0.08, ease="snap", turn=0.0, look=(0.0, -0.2), lid=0.2, eyescale=1.06)
S.sfx(SPOT, "clack", 0.12); S.sfx(SPOT + 0.05, "thud", 0.08)
S.set(SPOT + 0.35, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)
CAM_W = cam(ST + 700, 0.5)
S.camera(SPOT + 0.2, *CAM_W, 0.8, "smooth")
S.set(CARD1[0] + 0.1, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.1), lid=0.4)
S.set(READ1, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.2), lid=0.3)
S.set(LOOK_US1, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)

# juggling
CAM_H = cam(ST + 160, 0.64, up=60)
S.camera(DIG_B - 0.2, *CAM_H, 0.9, "smooth")
S.set(DIG_B, "stand", "deadpan", dur=0.25, look=(0.4, 0.8), tilt=0.05, lid=0.45)
S.sfx(DIG_B + 0.15, "rummage", 0.05, dur=0.4)
S.set(POP_B, "juggle", "deadpan", dur=0.15, ease="back", look=(0.0, 0.6), lid=0.45)
S.sfx(POP_B, "pop", 0.08)
S.set(JUG[0], "juggle", "deadpan", dur=0.3, look=(0.0, -0.6), lid=0.4)
S.set(JUG[0] + 1.6, "juggle", "deadpan", dur=0.5, look=(0.0, -0.9), lid=0.35)
S.set(JUG[1] - 0.3, "juggle", "deadpan", dur=0.3, look=(0.0, -1.0), lid=0.3, sweat=0.4)
S.camera(JUG[0] + 1.0, *cam(ST + 160, 0.52, up=260), 2.4, "smooth")
for k in range(24):
    tk = JUG[0] + k * 0.0
S.set(UP_T, "juggle", "deadpan", dur=0.1, ease="snap", look=(0.0, -1.0), lid=0.2, relb=(620, 900), rhand=(640, 820), lelb=(460, 900), lhand=(440, 820))
S.set(UP_T + 0.2, "stand", "deadpan", dur=0.3, look=(0.0, -1.0), lid=0.3)
S.set(BONKS[0] - 0.15, "stand", "deadpan", dur=0.2, look=(0.0, 0.0), lid=0.5)
for k, tb in enumerate(BONKS):
    S.sfx(tb, "bonk", 0.07)
    S.set(tb, "stand", "deadpan", dur=0.05, ease="snap", look=(0.0, 0.0), lid=0.3 + 0.1 * k, squash=0.12)
    S.set(tb + 0.1, "stand", "deadpan", dur=0.1, look=(0.0, 0.0), lid=0.5 + 0.05 * k, squash=0.0)
S.camera(BONKS[2] + 0.2, *CAM_W, 0.5, "smooth")
S.sfx(BZ1, "buzzer", 0.12)
S.set(LOOK_J1, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.5)
S.set(LOOK_US2, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.55)

# dancing
S.camera(DIG_X - 0.1, *cam(ST + 250, 0.6), 0.8, "smooth")
S.set(DIG_X, "stand", "deadpan", dur=0.25, look=(0.4, 0.8), tilt=0.05, lid=0.5)
S.sfx(DIG_X + 0.15, "rummage", 0.05, dur=0.4)
S.set(POP_X - 0.05, "point_right", "deadpan", dur=0.12, look=(1.0, 0.7), lid=0.5)
S.sfx(POP_X, "pop", 0.08); S.sfx(PLAY, "tok", 0.05)
S.set(DANCE[0], "stand", "deadpan", dur=0.3, dance=1.0, look=(0.0, 0.0), lid=0.55)
S.set(DANCE[0] + 1.3, "stand", "dead_stare", dur=0.3, dance=1.0, look=(0.0, 0.0), lid=0.5)
S.set(FREEZE, "dance_b", "deadpan", dur=0.06, ease="snap", dance=0.0, look=(0.0, 0.0), lid=0.5)
S.camera(BZ2 - 0.1, *CAM_W, 0.5, "smooth")
S.sfx(BZ2, "buzzer", 0.12); S.sfx(BZ2 + 0.02, "whine", 0.05, )
S.set(FREEZE + 0.35, "dance_b", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.55, dance=0.0)
S.set(UNFREEZE, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.55)

# the hover + the scarf
S.set(LOOK_H, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, -0.1), lid=0.4)
S.set(LOOK_US3, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)
hb = HEART0; gap = 0.8
while hb < FLAG_UP + 1.3:
    g = 0.05 if hb < GOLDT else 0
    S.sfx(hb, "thud", 0.05 + 0.03 * ramp(hb, HEART0, FLAG)); S.sfx(hb + 0.16, "thud", 0.035 + 0.02 * ramp(hb, HEART0, FLAG))
    gap = max(0.42, gap * 0.97); hb += gap
S.set(DIG_S, "stand", "deadpan", dur=0.25, look=(0.4, 0.8), tilt=0.05, lid=0.45)
S.sfx(DIG_S + 0.15, "rummage", 0.05, dur=0.4)
S.sfx(POP_S, "pop", 0.06)
S.set(POP_S + 0.05, "stand", "deadpan", dur=0.2, look=(0.5, 0.7), lid=0.4)
S.set(PULL[0], "stand", "deadpan", dur=0.3, look=(0.6, -0.4), lid=0.4)
S.set(PULL[0] + 2.5, "stand", "deadpan", dur=0.6, look=(0.3, 0.0), lid=0.45)
S.set(DRAPE1 + 0.3, "stand", "deadpan", dur=0.2, turn=0.5, look=(1.0, 0.0), lid=0.5)
S.set(DRAPE1 + 0.8, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.set(DRAPE3 + 0.3, "stand", "deadpan", dur=0.2, turn=0.5, look=(1.0, 0.0), lid=0.5)
S.set(DRAPE3 + 0.8, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45, sweat=0.3)
S.set(PULL[1] - 0.6, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35, sweat=0.6)
S.camera(PULL[0], *cam(ST + 120, 0.62, up=80), 1.5, "smooth")
S.camera(DRAPE1 - 0.6, *cam(ST + 600, 0.45, up=60), 1.0, "smooth")
S.camera(DRAPE3 + 0.8, *cam(ST + 300, 0.55, up=200), 1.8, "smooth")
ts = PULL[0]
while ts < PULL[1]:
    # one soft swish per stroke (sparse: every other stroke later on)
    S.sfx(ts, "zip", 0.025)
    ph0 = pull_phase(ts); ts2 = ts
    while pull_phase(ts2) < ph0 + (1 if ts < 22 else 2) and ts2 < PULL[1]: ts2 += 0.02
    ts = ts2
S.sfx(DRAPE1 + 0.35, "pat", 0.06); S.sfx(DRAPE3 + 0.35, "pat", 0.06)
S.sfx(FLAG, "pop", 0.08)
S.set(FLAG, "stand", "deadpan", dur=0.1, ease="snap", look=(0.5, -0.6), lid=0.3, eyescale=1.05)
S.set(FLAG_UP + 0.1, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.5)
S.camera(FLAG - 0.3, *cam(ST + 560, 0.5, up=40), 0.6, "smooth")
S.set(HANG0 + 0.2, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.45)
S.camera(DESC0 - 0.3, *cam(JMX - 20, 0.75, up=-120), 0.5, "smooth")
S.set(SLIDE0, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.1), lid=0.25, eyescale=1.04)
S.sfx(DESC1, "tick", 0.04)
# GOLD
S.sfx(GOLDT, "ding", 0.14); S.sfx(GOLDT + 0.05, "kaboom", 0.35); S.sfx(GOLDT + 0.1, "twinkle", 0.12)
S.flash(GOLDT, 0.45, color=(1.0, 0.9, 0.45)); S.shake(GOLDT, 0.8, 18)
S.camera(GOLDT + 0.05, *cam(ST + 450, 0.5, up=40), 0.6, "out")
rr = random.Random(7)
for k in range(46):
    S.sfx(GOLDT + 0.3 + k * 0.09 + rr.uniform(0, 0.05), "clap", 0.03 + 0.02 * rr.random())
for k in range(20):
    S.sfx(STAR_ON + k * 0.1 + rr.uniform(0, 0.05), "clap", 0.03 + 0.02 * rr.random())
S.set(LOOK_G, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, -0.2), lid=0.2, eyescale=1.06)
S.set(LOOK_AROUND, "stand", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, 0.3), lid=0.35)
S.set(LOOK_AROUND + 0.4, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.3), lid=0.35)
S.set(LOOK_US4, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.camera(FAME - 0.2, *cam(ST + 350, 0.42, up=200), 0.8, "smooth")
S.sfx(FAME, "twinkle", 0.06)
S.set(REACH + 0.1, "stand", "deadpan", dur=0.2, turn=0.0, look=(0.0, 1.0), lid=0.3)

# the crowd surf (hard cut)
S.cut(CUT_SURF - FR, cam=cam(SURF_X0 - 100, 0.72, fs=1150), x=SURF_X0 - 540)
S.set(CUT_SURF - FR, "lie_back", "deadpan", dur=0.0, nowalk=1.0, look=(0.0, -0.5), lid=0.5)
S.xkeys.append((CUT_SURF, SURF_X1 - 540, SURF1 - CUT_SURF, "linear")); S.x = SURF_X1 - 540
S.camera(CUT_SURF, *cam(SURF_X1 - 100, 0.72, fs=1150), SURF1 - CUT_SURF, "linear")
S.set(CUT_SURF + 1.2, "lie_back", "deadpan", dur=0.3, nowalk=1.0, look=(0.5, 0.0), lid=0.55)
S.set(CUT_SURF + 2.2, "lie_back", "deadpan", dur=0.3, nowalk=1.0, look=(0.0, -0.6), lid=0.5)
S.sfx(TOSS, "whoosh", 0.08, dur=0.6)
S.set(TOSS, "cannonball", "deadpan", dur=0.15, nowalk=1.0, look=(0.0, 0.0), lid=0.4)
S.camera(TOSS + 0.1, *cam(ST - 100, 0.42, up=200), 1.0, "smooth")
S.xkeys.append((TOSS_TOP, ST - 540, FALL0 - TOSS_TOP, "smooth")); S.x = ST - 540
S.set(FALL0, "sit_floor", "deadpan", dur=0.2, nowalk=1.0, look=(0.0, 0.0), lid=0.45)
S.sfx(LAND, "poof", 0.12); S.sfx(LAND + 0.02, "thud", 0.1); S.shake(LAND, 0.3, 10)
S.set(LAND - 0.02, "sit_floor", "deadpan", dur=0.06, ease="snap", nowalk=1.0, look=(0.0, 0.0), lid=0.5, squash=0.2)
S.set(LAND + 0.15, "sit_floor", "deadpan", dur=0.2, ease="back", nowalk=1.0, look=(0.0, 0.0), lid=0.5, squash=0.0)
S.camera(LAND - 0.3, *cam(ST + 380, 0.5, up=120), 0.6, "smooth")
S.set(STAR_ON + 0.2, "sit_floor", "deadpan", dur=0.3, nowalk=1.0, turn=0.3, look=(0.6, -1.0), lid=0.3)
S.sfx(STAR_ON, "ding", 0.08)
S.set(LOOK_US5 + 0.4, "sit_floor", "deadpan", dur=0.3, nowalk=1.0, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.set(CLAP0 + 0.2, "sit_floor", "deadpan", dur=0.25, nowalk=1.0, turn=0.5, look=(1.0, 0.0), lid=0.45)
for tc in CLAPS: S.sfx(tc, "clap", 0.08)
S.camera(CLAP0, *cam(ST + 580, 0.52, up=100), 1.0, "smooth")
S.set(CLAPS[-1] + 0.3, "sit_floor", "deadpan", dur=0.3, nowalk=1.0, turn=0.0, look=(0.0, 0.0), lid=0.5)
S.set(CONF1 + 0.3, "sit_floor", "deadpan", dur=0.4, nowalk=1.0, look=(0.0, -1.0), lid=0.3)
S.camera(CONF1, *cam(ST + 60, 0.75, up=120), 1.0, "smooth")
S.sfx(CONF_LAND, "tap", 0.04)
S.set(CONF_LAND + 0.05, "sit_floor", "deadpan", dur=0.1, nowalk=1.0, look=(0.0, -1.0), lid=0.0)
S.set(LOOK_US6, "sit_floor", "deadpan", dur=0.3, nowalk=1.0, look=(0.0, 0.0), lid=0.55)

# ---------------------------------------------------------------- the ask (on the stage, beside the pile)
S.cut(CUT_ASK - FR, cam=cam(HXA - 60, 0.8), x=HXA - 540)
S.set(CUT_ASK - FR, "stand", "deadpan", dur=0.0, nowalk=0.0)
S.x = HXA - 540
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(HXA - 40, 0.86), 2.0)

def nowalk_hook(t, p):
    if surfing(t) or (TOSS <= t < CUT_ASK - FR):
        p["nowalk"] = 1.0
    return p
S.hook(nowalk_hook)

S.blink(1.2, 4.7, 8.2, 12.3, 16.2, 20.3, 24.6, 30.8, 34.0, 39.0, 43.6, 48.0, 54.0)
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

# ================================================================ boombox beat (original, soft)
SR = L.SR
def _t(d): return np.arange(int(d * SR)) / SR
def put(buf, sig, t0, g):
    i = int(t0 * SR)
    if i < 0 or i >= len(buf): return
    m = min(len(sig), len(buf) - i); buf[i:i + m] += sig[:m] * g
def kick():
    tt = _t(0.25); f = 110 * np.exp(-tt / 0.05) + 45
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.12)).astype(np.float32)
def hat():
    tt = _t(0.05); return (np.random.default_rng(2).uniform(-1, 1, len(tt)) * np.exp(-tt / 0.012)).astype(np.float32)
def bass(fq, d):
    tt = _t(d); return (np.sign(np.sin(2 * np.pi * fq * tt)) * 0.5 * np.exp(-tt / 0.18)).astype(np.float32)
def beat_audio(n):
    buf = np.zeros(n, np.float32)
    bt = 60 / 104
    t = PLAY + 0.05; k = 0
    line = [55, 55, 65.4, 49]
    while t < BZ2:
        if k % 2 == 0: put(buf, kick(), t, 0.6)
        put(buf, hat(), t + bt / 2, 0.25)
        put(buf, bass(line[(k // 2) % 4], bt * 0.9), t, 0.25)
        t += bt / 1.0; k += 1
    return buf * 0.22

def _soften_plus(x):
    return _SOFT(x) + beat_audio(len(x))
L._soften = _soften_plus

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build(T_END)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day070.mp4", T_END)

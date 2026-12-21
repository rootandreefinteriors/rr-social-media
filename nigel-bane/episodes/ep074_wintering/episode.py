"""Day 74 — "wintering" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIII wintering`).
The cricket 3/3, the cricket leaves (theme: the company you only notice when it stops). Cold night, snow outside.
The room is silent: the cricket that sings every night by the gap in the corner didn't tonight. Nigel, on his knees,
looks along the floor; finds it lying still by the gap. Down on his stomach, face close: "Come on. Little one. Warm up."
Its feelers move; it walks back into the gap. Silence. Then a chirp, from outside, through the wall. Lead: FEAR->LOVE.
THE LINE: "It sang to me every night. It never knew I was here. ...Who got you through the worst of it? ...Just by
being around. ...Do they know?"  Ending: action (his palm flat on the floor by the gap: "Thank you.").
C: "Help me find it. ...Along the floor."  T (fear->love, a creature at stake): is it alive? It moves, goes, sings outside.
Bridge: it kept him company without knowing -> whoever got you through something hard just by being around.
R: the question. Unsettling: the silent room, the still body. Implied lift: it's still singing, out there.
One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
CX = 1040
OX = 180          # where he lies by the cricket
OX0 = 0.0         # where he searches, the corner out of shot

t_help, t_along, t_theres, t_sings, t_didnt, t_cold, t_look, t_window = (T("help"), T("along"), T("there's"), T("sings"),
                                                                         T("didn't"), T("cold"), T("look"), TE("window"))
t_spot, t_moving, t_come, t_warm, t_moved, t_going, t_back, t_gapend = (T("there", 2), T("moving"), T("come"), T("warm"),
                                                                        T("moved"), T("going"), T("back"), TE("gap", 2))
t_outside, t_still, t_sang, t_who, t_just, t_do, t_thank, t_end = (T("outside"), T("still"), T("sang"), T("who"),
                                                                   T("just"), T("do"), T("thank"), TE("you", 2))

# ------------------------------------------------------------------ the cricket
CRX = 965.0                       # lying still by the gap
MOVE = t_moved - 0.9              # the feelers stir
GO0, GO1 = t_going - 0.2, t_gapend - 0.2     # it walks back into the gap
OUT_CHIRPS = [t_gapend + 1.0, t_gapend + 1.7, TE("outside") + 0.5, TE("singing") + 0.3, TE("singing") + 1.0,
              t_end + 0.5]

def cricket(t):
    """x, alpha, walk, feeler sway"""
    ant = 0.0 if t < MOVE else min(1.2, (t - MOVE) / 0.6)
    if t < GO0:
        return CRX, 1.0, 0.0, ant
    u = smooth((t - GO0) / (GO1 - GO0))
    x = CRX + (CX + 6 - CRX) * u
    a = 1.0 - smooth((x - (CX - 22)) / 26.0)          # it disappears into the gap
    return x, a, (1.0 if t < GO1 else 0.0), ant

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def under(cr, t, pose, env):
    corner(cr)

def over(cr, t, pose, env):
    x, a, w, ant = cricket(t)
    if a > 0.01:
        N.draw_cricket(cr, x, F, t, face=1, scale=2.0, alpha=a, sing=0.0, walk=w, ant=ant, sid=160)

# ------------------------------------------------------------------ poses (before OX)
KNEEL = P(STAND, head=(470, 1120), neck=(455, 1250), hip=(400, 1390), lknee=(470, 1470), lfoot=(300, 1476),
          rknee=(500, 1466), rfoot=(330, F), lelb=(420, 1340), lhand=(470, 1450),
          relb=(560, 1340), rhand=(610, 1440), tilt=0.12, look=(0.7, 0.6), swing=0.0)
KNEEL_US = P(KNEEL, look=(0.0, 0.1), tilt=0.05)
KNEEL_WIN = P(KNEEL, head=(472, 1112), look=(0.6, -0.8), tilt=0.1)
KNEEL_SEE = P(KNEEL, look=(0.95, 0.7), eyescale=1.12, tilt=0.16)
PRONE = P(head=(545, 1306), neck=(400, 1440), hip=(150, 1452),
          lelb=(300, 1420), lhand=(380, 1466), relb=(590, 1440), rhand=(635, 1468),
          lknee=(20, 1456), lfoot=(-110, 1468), rknee=(30, 1448), rfoot=(-100, 1460),
          tilt=0.10, look=(0.9, 0.45), swing=0.0)
PRONE_CLOSE = P(PRONE, head=(590, 1312), neck=(440, 1440), look=(0.95, 0.6), eyescale=1.05, tilt=0.14)
PRONE_HOPE = P(PRONE_CLOSE, eyescale=1.18)
PRONE_GAP = P(PRONE, look=(0.98, 0.45), eyescale=1.1)
PRONE_US = P(PRONE, look=(0.0, 0.1), tilt=0.04)
PRONE_SOFT = P(PRONE_US, shut=0.22)
PRONE_PALM = P(PRONE_GAP, relb=(660, 1430), rhand=(CX - OX - 60, 1470), eyescale=1.0, shut=0.15)

pose_track = Track([
    (0, KNOCK, 0),
    (t_help - 0.2, KNEEL, 1.0),                   # down on his knees: "Help me find it."
    (t_theres - 0.3, KNEEL_US, 1.0),              # "There's a cricket that lives in here."
    (t_didnt - 0.2, KNEEL, 1.0),
    (t_look - 0.2, KNEEL_WIN, 1.0),               # "Look at the window." (snow)
    (t_spot - 0.5, KNEEL_SEE, 0.7),               # "There."
    (t_spot + 0.4, P(STAND, look=(0.9, 0.7), tilt=0.1), 0.8),   # up, and over to it
    (t_moving + 0.2, PRONE, 1.4),                 # down flat beside it
    (t_come - 0.3, PRONE_CLOSE, 1.2),             # face close: "Come on. Little one. Warm up."
    (MOVE + 0.2, PRONE_HOPE, 0.6),                # "It moved."
    (t_going, PRONE_GAP, 1.0),                    # it walks into the gap
    (t_still - 0.2, P(PRONE_GAP, eyescale=1.16), 0.8),
    (t_sang - 0.3, PRONE_US, 1.2),                # to us
    (t_just - 0.2, PRONE_SOFT, 1.0),
    (t_do - 0.2, PRONE_US, 0.8),
    (t_thank - 0.9, PRONE_PALM, 1.2),             # palm flat on the floor by the gap
])

def pose_hook(t, p):
    if t_come - 0.2 < t < MOVE:                   # a tiny shiver while he waits on it
        p = dict(p); hx, hy = p["head"]; p["head"] = (hx + 0.8 * math.sin(t * 23), hy)
    return p

x_track = Track([(0, OX0, 0), (t_spot + 1.0, OX0, 0.1), (t_moving + 0.1, float(OX), t_moving - t_spot - 0.9)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (OX0 + 470, 880, 1.6), 0),
    (t_help + 0.2, (OX0 + 520, 1150, 1.5), 2.0),      # down with him
    (t_along, (330, 1300, 1.6), 2.8),                  # along the bare floor, away from the corner
    (t_theres + 1.0, (OX0 + 520, 1150, 1.6), 2.6),     # him
    (t_look - 0.2, (720, 700, 1.15), 2.4),             # up to the window: snow
    (t_spot - 1.4, (880, 1270, 1.6), 2.6),             # down to the corner: there it is
    (t_come - 0.5, (880, 1300, 2.1), 2.8),             # in close: him and the cricket
    (t_back, (930, 1260, 1.9), 2.4),                   # the gap
    (t_sang - 0.4, (OX + 620, 1260, 2.1), 3.0),        # his face for the line
    (t_thank - 1.2, (840, 1260, 1.6), 2.6),            # him and the gap
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_help, mood_vec("unease"), 1.0),
    (t_cold, mood_vec("lonely"), 1.5),
    (t_spot, mood_vec("unease"), 0.8),
    (MOVE, mood_vec("awe"), 0.8),
    (t_outside, mood_vec("warm"), 1.2),
    (t_sang, mood_vec("drifting"), 1.5),
    (t_who, mood_vec("lonely"), 1.5),
    (t_thank, mood_vec("warm"), 1.5),
])

COLD = SKY(top=(16, 22, 48), bot=(46, 54, 86), stars=0.5, clouds=0.35, cloud_v=1.5, snow=0.7, snow_pile=0.7, drone=0.0)
class Env:
    def at(self, t):
        return COLD
env_track = Env()

SFX = [(c, "chirp", 0.055, 0.85) for c in OUT_CHIRPS]     # faint, through the wall, off to the right

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=74,
            draw_hook=over, under_hook=under, sfx=SFX, pose_hook=pose_hook, tail=1.5,
            caption_avoid=[(0, 99, lambda t: (CRX - 90, 1340, CX + 20, F + 20))])
N.main("nigel_bane_ep074_wintering.mp4")

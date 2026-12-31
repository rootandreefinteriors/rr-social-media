"""Day 84 — "bending" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIII bending`).
The seed 2/4 (theme: what you plan something into). The seed he planted in the crack between two floorboards came up in
the night, crooked: it leans toward the window. On his knees, he holds it straight with one fingertip. "Hold still with
me. ...Don't move." He lets go ("Watch."): it leans right back. He has held it since morning; his finger shakes; the
stem starts to bend where he holds it. He lets go: it goes straight back to the window. "It isn't crooked. ...That's
just where the light is." Lead: FEAR (a small living thing he might break).
THE LINE / ENDING: "You've probably been told to stand up straight your whole life. ...Did anyone ever ask what you
were leaning toward?" (question)
C: "Hold still with me. ...Don't move."  T (fear): will it snap where he holds it? It bends; he lets go in time.
One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth
from plant import stem_points, draw_plant, draw_crack

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
OX = 200.0
X_CRACK = 850.0                      # the same crack as D83
L = 130.0                             # the sprout's length

t_hold, t_came, t_but, t_leans, t_so, t_watch, t_see, t_back = (T("hold"), T("came"), T("but"), T("leans"), T("so"),
                                                                T("watch"), T("see"), TE("back"))
t_ive, t_finger, t_bend, t_right, t_went, t_isnt, t_light, t_youve, t_did, t_end = (
    T("i've"), T("finger's"), T("bend"), T("right", 3), T("went"), T("isn't"), T("light"), T("you've"), T("did"),
    TE("toward", 2))
LET1 = t_watch + 0.35                # he lets go: it springs back to the window
HOLD2 = t_back + 0.15                # finger back on it, straightening it
BEND0 = t_bend - 0.6                 # it starts to bend where he holds it
LET2 = TE("it", 7) + 0.25            # "...Right where I'm holding it." he lets go

def spring(t, t0, dur=0.7):
    u = max(0.0, (t - t0) / dur)
    if u >= 1:
        return 1.0
    return 1 - math.exp(-5 * u) * math.cos(9 * u)          # a little overshoot, like a stem

def state(t):
    """lean of the tip (rad, + = toward the window), kink near the top, held (finger on it)"""
    LEAN = 0.72
    if t < LET1:
        held = 1.0
        lean = 0.04
    elif t < HOLD2:
        held = 0.0
        lean = 0.04 + (LEAN - 0.04) * spring(t, LET1)
    elif t < LET2:
        held = 1.0
        lean = LEAN - (LEAN - 0.04) * smooth((t - HOLD2) / 0.8)
    else:
        held = 0.0
        lean = 0.04 + (LEAN - 0.04) * spring(t, LET2)
    kink = 0.0
    if BEND0 < t < LET2:
        kink = 0.55 * smooth((t - BEND0) / 3.0)
    elif t >= LET2:
        kink = 0.55 * max(0.12 / 0.55, 1 - (t - LET2) / 0.6)   # a little crease stays
    return lean, kink, held

def sprout_pts(t):
    lean, kink, held = state(t)
    def ang(s):
        u = s / L
        a = lean * u ** 1.3
        if u > 0.72:
            a += kink * smooth((u - 0.72) / 0.12)
        return a
    return stem_points(X_CRACK, F, L, ang, n=24)

def under(cr, t, pose, env):
    draw_crack(cr, X_CRACK, F)
    pts = sprout_pts(t)
    draw_plant(cr, pts, leaves=[(1.0, 1, 0.75), (1.0, -1, 0.75)], width=4.2)

# ------------------------------------------------------------------ poses (before OX): kneeling, left of it
KNEEL = P(STAND, head=(470, 1120), neck=(455, 1250), hip=(400, 1390), lknee=(470, 1470), lfoot=(300, 1476),
          rknee=(500, 1466), rfoot=(330, F), lelb=(430, 1350), lhand=(480, 1440),
          relb=(560, 1335), rhand=(600, 1420), tilt=0.12, look=(0.85, 0.55), swing=0.0)
def holding(p):
    """his fingertip on the top of the sprout (wherever the sprout's top is held)"""
    return P(p, relb=(560, 1320), rhand=(X_CRACK - OX - 24, F - L + 4), finger=1.0)
HOLD = holding(KNEEL)
HOLD_US = holding(P(KNEEL, look=(0.0, 0.1), tilt=0.05))
HOLD_TENSE = holding(P(KNEEL, look=(0.9, 0.6), eyescale=1.18, tilt=0.16))
FREE = P(KNEEL, relb=(545, 1350), rhand=(580, 1395))
FREE_WIN = P(FREE, head=(474, 1112), look=(0.75, -0.8), tilt=0.12)
FREE_US = P(FREE, look=(0.0, 0.1), tilt=0.05)
FREE_SOFT = P(FREE_US, shut=0.2, tilt=0.07)
FREE_PLANT = P(FREE, look=(0.9, 0.55), tilt=0.14)

pose_track = Track([
    (0, KNOCK, 0),
    (t_hold - 0.3, P(STAND, look=(0.8, 0.6)), 0.5),
    (t_hold + 0.2, HOLD, 1.2),                     # down on his knees, fingertip on it: "Hold still with me."
    (t_came - 0.2, HOLD_US, 1.0),                  # "It came up in the night."
    (t_leans - 0.2, HOLD, 1.0),                    # "It leans toward the window."
    (LET1 - 0.1, FREE, 0.3),                       # "Watch." he lets go
    (t_see, FREE_US, 0.8),                         # "See?"
    (HOLD2 - 0.6, HOLD, 0.6),                      # finger back on it
    (t_ive - 0.2, HOLD_US, 1.0),                   # "I've been holding it since this morning."
    (t_finger - 0.2, HOLD_TENSE, 0.8),             # "My finger's shaking."
    (LET2 - 0.15, FREE, 0.3),                      # lets go
    (t_went - 0.1, FREE_WIN, 1.0),                 # "It went straight back to the window."
    (t_isnt - 0.2, FREE_PLANT, 1.0),               # "It isn't crooked."
    (t_light - 0.3, FREE_WIN, 1.0),                # "That's just where the light is."
    (t_youve - 0.3, FREE_US, 1.0),                 # to us
    (t_did - 0.2, FREE_SOFT, 1.0),
])

def pose_hook(t, p):
    p = dict(p)
    if t_finger - 0.3 < t < LET2 and p.get("finger", 0) > 0.5:   # the finger shakes
        x, y = p["rhand"]; p["rhand"] = (x + 1.6 * math.sin(t * 37), y + 1.0 * math.sin(t * 29))
    return p

x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
CLOSE = (X_CRACK - 30, 1370, 2.4)                  # his fingertip and the sprout
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_hold + 0.2, (OX + 560, 1230, 1.6), 2.2),    # down with him
    (t_came + 0.3, CLOSE, 2.6),                    # the sprout under his finger
    (t_ive - 0.4, (OX + 540, 1200, 1.8), 2.6),     # his face: "I've been holding it since this morning."
    (t_bend - 0.8, CLOSE, 2.0),                    # in close as it bends
    (t_went - 0.2, (OX + 600, 960, 1.15), 3.0),    # out: the sprout, him and the window
    (t_youve - 0.5, (OX + 480, 1110, 1.9), 3.0),   # close for the end
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_hold, mood_vec("drifting"), 1.2),
    (t_but, mood_vec("unease"), 1.5),
    (LET1, mood_vec("curious"), 1.0),
    (t_ive, mood_vec("melancholy"), 1.5),
    (t_bend, mood_vec("unease"), 1.0),
    (t_went, mood_vec("awe"), 1.2),
    (t_youve, mood_vec("drifting"), 1.5),
    (t_did, mood_vec("lonely"), 1.5),
])

MORNING = dict(top=(176, 196, 222), bot=(238, 228, 216), clouds=0.45, cloud_v=4.0, sun=0.55, sun_y=0.62, sun_r=28,
               snow_pile=0.4)
env_track = Track([(0, SKY(**MORNING, drone=0.03), 0)])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=84,
            under_hook=under, pose_hook=pose_hook, tail=1.1,
            caption_avoid=[(0, 99, lambda t: (X_CRACK - 60, F - 130, X_CRACK + 90, F + 30))])
N.main("nigel_bane_ep084_bending.mp4")

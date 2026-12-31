"""Day 86 — "becoming" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII I becoming`).
The seed 4/4 (theme: what you plan something into). It flowered in the night: three small white flowers on a stem that
grew sideways along the floor and then up toward the window. Not tall, not straight; not the tree he planted it to be.
He lies on the floor beside it, face close: "Come closer. ...Look." He smells it: "It smells like outside. ...I've
never been outside. ...It brought some in." Lead: LOVE.
THE LINE / ENDING (the owner's): "It was never going to become a tree. ...It's okay if you don't either."
C: "Come closer. ...Look."  T: what did it become? Small, crooked, alive, in flower.
One continuous shot; the last shot holds on him lying beside it under the window.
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
OX = -140.0
X_CRACK = 850.0

t_come, t_look, t_flowered, t_three, t_grew, t_up, t_tall, t_straight = (T("come"), T("look"), T("flowered"),
                                                                         T("three"), T("grew"), T("up"), T("tall"),
                                                                         T("straight"))
t_planted, t_smells, t_never, t_brought, t_it_was, t_okay, t_end = (T("planted"), T("smells"), T("never"), T("brought"),
                                                                    T("was"), T("okay"), TE("either"))

# ------------------------------------------------------------------ the plant, as D85 left it, now in flower
def ang(s, t):
    a = -1.48 + 1.32 * smooth((s - 70) / 90.0) if s > 70 else -1.48
    return a + 0.025 * math.sin(t * 1.1 + s * 0.02)
def plant_pts(t):
    return stem_points(X_CRACK, F - 2, 390.0, lambda s: ang(s, t), n=40)

LEAVES = [(1.0, 1, 0.9), (1.0, -1, 0.9), (0.82, 1, 0.85), (0.66, -1, 0.85), (0.52, 1, 0.85), (0.40, -1, 0.85)]
FLOWERS = [(1.0, 1.5, 1.0), (0.88, 1.2, 1.0), (0.75, 1.1, 1.0)]

def under(cr, t, pose, env):
    draw_crack(cr, X_CRACK, F)
    draw_plant(cr, plant_pts(t), leaves=LEAVES, flowers=FLOWERS, width=5.4)

# ------------------------------------------------------------------ poses (before OX): lying beside it, head up
PRONE = P(head=(560, 1262), neck=(432, 1408), hip=(170, 1450),
          lelb=(330, 1430), lhand=(410, 1468), relb=(560, 1430), rhand=(600, 1468),
          lknee=(30, 1458), lfoot=(-100, 1468), rknee=(40, 1450), rfoot=(-90, 1462),
          tilt=0.08, look=(0.8, -0.3), swing=0.0)
PRONE_FLOWERS = P(PRONE, look=(0.85, -0.5), eyescale=1.12)
PRONE_UP = P(PRONE, head=(556, 1258), look=(0.6, -0.95), tilt=0.06)       # following the stem up to the window
PRONE_US = P(PRONE, look=(0.0, 0.05), tilt=0.03)
PRONE_SMELL = P(PRONE, head=(640, 1226), neck=(505, 1392), look=(0.8, -0.4), shut=0.92, tilt=0.14)
PRONE_WINDOW = P(PRONE, look=(0.55, -0.95), eyescale=1.1)
PRONE_SOFT = P(PRONE_US, shut=0.15, tilt=0.06)

pose_track = Track([
    (0, KNOCK, 0),
    (t_come - 0.2, P(STAND, look=(0.8, 0.6), tilt=0.1), 0.6),
    (t_come + 0.6, PRONE_US, 1.8),                 # down beside it: "Come closer."
    (t_look - 0.2, PRONE_FLOWERS, 1.0),            # "Look."
    (t_grew - 0.2, PRONE, 0.8),
    (t_up - 0.3, PRONE_UP, 1.2),                   # "...and then up, toward the window."
    (t_tall - 0.2, PRONE_FLOWERS, 1.0),            # "It's not tall. ...It's not straight."
    (t_planted - 0.3, PRONE_US, 1.0),              # "I planted it to be a tree."
    (t_smells - 0.6, PRONE_SMELL, 1.0),            # face to the flowers: "It smells like outside."
    (t_never - 0.2, PRONE_WINDOW, 1.0),            # "I've never been outside."
    (t_brought - 0.2, PRONE_FLOWERS, 1.0),         # "It brought some in."
    (t_it_was - 0.4, PRONE_US, 1.2),               # to us
    (t_okay - 0.2, PRONE_SOFT, 1.0),
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
FLOWER_CLOSE = (700, 1230, 2.2)
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_come + 0.2, (580, 1260, 1.5), 2.6),         # "Come closer.": down and in, to him and the plant
    (t_look + 0.2, FLOWER_CLOSE, 2.4),             # the flowers
    (t_grew + 0.2, (780, 1350, 1.9), 2.0),         # along the floor
    (t_up - 0.2, (780, 900, 1.25), 3.2),           # up the stem to the window
    (t_tall - 0.2, (580, 1260, 1.6), 2.6),        # him and the plant
    (t_smells - 0.8, (630, 1240, 2.0), 2.4),       # close: smelling it
    (t_it_was - 0.6, (520, 1250, 1.85), 2.8), # his face for the line
    (t_end + 0.2, (620, 1060, 1.15), 4.5),         # slow pull back: him, the little plant, the window
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_come, mood_vec("warm"), 1.5),
    (t_grew, mood_vec("drifting"), 1.5),
    (t_up, mood_vec("awe"), 1.5),
    (t_planted, mood_vec("melancholy"), 1.5),
    (t_smells, mood_vec("warm"), 1.5),
    (t_never, mood_vec("lonely"), 1.5),
    (t_brought, mood_vec("warm"), 1.5),
    (t_it_was, mood_vec("drifting"), 1.5),
    (t_okay, mood_vec("hope"), 1.5),
])

MORNING = dict(top=(170, 200, 232), bot=(240, 232, 216), clouds=0.4, cloud_v=4.0, sun=0.75, sun_y=0.5, sun_r=30,
               snow_pile=0.3)
env_track = Track([(0, SKY(**MORNING, drone=0.02), 0)])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=86,
            under_hook=under, tail=3.0,
            caption_avoid=[(0, 99, lambda t: (640, 1050, 870, F + 20))])
N.main("nigel_bane_ep086_becoming.mp4")

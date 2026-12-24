"""Day 75 — "recurring" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII recurring`).
The falling star 1/4, arrival (theme: the same wish). Night. Nigel stands under the window, finger raised, and counts
down with the viewer from five; on "One." a falling star crosses the window, exactly on time. Every night, same second,
same corner of the window. Every night he makes the same wish, and he won't say it ("If I say it, it doesn't count.").
THE LINE: "You've probably made the same wish for years. ...You might not even want it anymore."
Ending: question ("Is it still the one you want?"). Lead: LOVE, with unease (the exactness).
C: "Count it down with me. ...From five."  T (love, with unease): will it come on "one"? It does, exactly.
Bridge: it comes back at the same second every night, and so does his wish -> the wish you make on every candle.
R: one scene (the last candles you blew out). One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth
from star import falling_star

N.setup()
T, TE = N.T, N.TE
OX = 90.0                                # left of the window, so looking up at it reads as looking at it

t_count, t_from, t_one = T("count"), T("from"), TE("one", 1)
t_there, t_every, t_falling, t_wont, t_ive, t_like, t_youve, t_might, t_is, t_end = (
    T("there", 2), T("every"), T("falling"), T("won't"), T("i've"), T("like"), T("you've"), T("might"), T("is", 2), TE("want", 2))
COUNTS = [T("five", 2), T("four"), T("three"), T("two"), T("one", 1)]
STAR = t_one + 0.25                      # exactly on "One."

# ------------------------------------------------------------------ poses (before OX)
UP = P(STAND, head=(468, 766), look=(0.85, -0.8), tilt=0.13, swing=0.0)
UP_POINT = P(UP, relb=(562, 992), rhand=(672, 878), finger=1.0)          # finger raised toward the window
UP_TICK = P(UP_POINT, relb=(560, 1002), rhand=(664, 906))
UP_SEE = P(UP_POINT, eyescale=1.18, tilt=0.16)
CAM = P(STAND, look=(0.0, 0.0), tilt=0.03)
CAM_SOFT = P(CAM, shut=0.2, tilt=0.06)
CAM_CLOSE = P(CAM, eyescale=1.08, tilt=-0.04)

keys = [(0, KNOCK, 0), (t_count - 0.2, CAM, 0.8), (t_from - 0.2, UP_POINT, 1.2)]
for c in COUNTS:                                     # the finger ticks once per number
    keys += [(c - 0.05, UP_TICK, 0.15), (c + 0.25, UP_POINT, 0.3)]
keys += [
    (STAR, UP_SEE, 0.4),                             # there it goes
    (t_every - 0.2, P(UP, eyescale=1.08), 1.0),      # "Every night. Same second."
    (t_wont - 0.3, CAM, 1.2),                        # "I won't tell you what."
    (t_ive - 0.2, CAM_SOFT, 1.2),                    # "I've made it so many times..."
    (t_like - 0.3, CAM, 1.0),                        # the candles
    (t_youve - 0.3, CAM_CLOSE, 1.0),                 # the line
    (t_is - 0.4, UP, 1.2),      # a glance back up at the window
    (t_end - 0.3, CAM, 1.0),
]
pose_track = Track(keys)
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the window
def window_hook(c, t, env, ww, wh):
    falling_star(c, t, STAR, ww, wh)

NIGHT = SKY(top=(10, 16, 46), bot=(28, 34, 74), stars=0.9, clouds=0.1, cloud_v=1.0, drone=0.0)
class Env:
    def at(self, t):
        return NIGHT
env_track = Env()

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (650, 850, 1.15)                               # him and the window together
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_count + 0.3, TWO, 2.6),                       # out: him, finger up, the window
    (STAR + 1.4, (720, 690, 1.3), 2.4),             # drift up toward the window: "Every night. Same second."
    (t_wont - 0.6, (OX + 480, 860, 1.6), 3.0),       # down to him
    (t_ive, (OX + 470, 830, 1.8), 3.5),              # in slowly
    (t_youve - 0.4, (OX + 460, 800, 2.0), 3.5),      # closer for the line
    (t_is - 0.8, TWO, 2.6),                          # out: him and the empty window
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_from, mood_vec("drifting"), 1.0),
    (STAR, mood_vec("awe"), 0.5),
    (t_every, mood_vec("uncanny"), 1.5),
    (t_wont, mood_vec("warm"), 1.5),
    (t_ive, mood_vec("drifting"), 1.5),
    (t_youve, mood_vec("melancholy"), 1.5),
    (t_is, mood_vec("unease"), 1.5),
])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=75,
            window_hook=window_hook, tail=1.3)
N.main("nigel_bane_ep075_recurring.mp4")

"""Day 77 — "missing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII II missing`).
The falling star 3/4, he loses hope (theme: the same wish). Night. Nigel stands under the window looking up; he asks
the viewer to watch it for him. A falling star comes past at the same second every night. He counts down: nothing.
Again: nothing. "It's never been late." The window's stars thin out as the sky starts to pale toward morning (the
measure moving; will it come before it's light?). It doesn't. He sits down under the window, flat.
THE LINE: "Most of the wishes you've made, nobody ever told you no. ...They just didn't come."
Ending: admission ("I'll wait a bit longer. ...You don't have to."). Lead: FEAR (Nigel at stake: his hope).
C: "Keep watching the window. ...Tell me if you see it."  T (fear): will it come? It doesn't.
Bridge: nothing stopped it and nothing said no; it just didn't come -> most wishes end like that. R: the turn.
One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, SIT, smooth

N.setup()
T, TE = N.T, N.TE
OX = 90.0                                # left of the window, so looking up at it reads as looking at it

t_keep, t_tell, t_falling, t_make = T("keep"), T("tell"), T("falling"), T("make")
C1 = [T("five", 1), T("four", 1), T("three", 1), T("two", 1), T("one", 1)]
C2 = [T("five", 2), T("four", 2), T("three", 2), T("two", 2), T("one", 2)]
t_nothing, t_again, t_did, t_never, t_stars, t_nearly, t_nobody, t_just, t_most, t_they, t_ill, t_you, t_end = (
    T("nothing"), T("again"), T("did"), T("never", 1), T("stars"), T("nearly"), T("nobody", 1), T("just", 1),
    T("most"), T("they"), T("i'll"), T("you", 3), TE("to"))
END = t_end + 1.3

# ------------------------------------------------------------------ poses (before OX)
UP = P(STAND, head=(468, 766), look=(0.85, -0.8), tilt=0.13, swing=0.0)
UP_HARD = P(UP, head=(476, 762), eyescale=1.1, tilt=0.17)       # straining to see
UP_WAIT = P(UP, eyescale=1.04, tilt=0.08)
CAM = P(STAND, look=(0.0, 0.0), tilt=0.03)
CAM_HOPE = P(CAM, eyescale=1.12, tilt=0.08)
SITW = P(SIT, head=(440, 1004), tilt=0.02, look=(0.0, 0.05),
         lelb=(380, 1330), lhand=(338, 1462), relb=(522, 1262), rhand=(560, 1272))   # sitting under the window
SIT_FLAT = P(SITW, shut=0.3, tilt=-0.04)
SIT_UP = P(SITW, look=(0.7, -0.85), tilt=0.14, shut=0.1)

pose_track = Track([
    (0, KNOCK, 0),
    (t_keep - 0.3, UP, 0.9),                         # already looking up at the window
    (t_falling - 0.2, UP_WAIT, 1.0),
    (C1[0] - 0.3, UP_HARD, 1.0),                     # the count
    (t_nothing - 0.2, UP_WAIT, 1.0),                 # "Nothing."
    (C2[0] - 0.3, UP_HARD, 1.0),                     # "Again."
    (t_did - 0.3, CAM_HOPE, 0.9),                    # "Did you see it?"
    (t_never - 0.3, UP_WAIT, 1.2),                   # "It's never been late."
    (t_nobody - 0.6, SITW, 1.6),                     # he sits down under the window
    (t_just, SIT_FLAT, 1.2),                         # "It just didn't come."
    (t_most - 0.3, SITW, 1.2),                       # the line, to us
    (t_they, SIT_FLAT, 1.0),
    (t_ill - 0.3, SIT_UP, 1.4),                      # "I'll wait a bit longer."
    (t_you - 0.3, SITW, 1.2),                        # "You don't have to."
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the window: the night thins toward morning
dawn = Track([(0, 0.0, 0), (t_nothing, 0.9, END - t_nothing)])   # eases from "Nothing." to the end

def mix(a, b, u):
    return tuple(int(x + (y - x) * u) for x, y in zip(a, b))

class Env:
    def at(self, t):
        u = dawn.at(t)
        return SKY(top=mix((10, 16, 46), (60, 80, 130), u), bot=mix((28, 34, 74), (150, 130, 150), u),
                   stars=max(0.04, 0.9 - 1.8 * u), clouds=0.12 + 0.2 * u, cloud_v=1.2, drone=0.0)
env_track = Env()

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (650, 850, 1.15)
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_keep + 0.3, TWO, 2.6),                        # out: him and the window
    (C1[0] - 0.5, (720, 690, 1.3), 3.0),             # drift up toward the empty window for the count
    (t_did - 0.5, (OX + 480, 860, 1.6), 2.4),        # down to him: "Did you see it?"
    (t_never + 0.2, TWO, 2.6),                       # out: the stars going
    (t_most - 0.6, (OX + 460, 1080, 1.75), 3.2),      # in on him, sitting, for the line
    (t_ill - 0.4, (650, 850, 1.1), 3.0),             # out: him small under the paling window
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_keep, mood_vec("drifting"), 1.0),
    (t_nothing, mood_vec("unease"), 1.0),
    (t_did, mood_vec("lonely"), 1.0),
    (t_stars, mood_vec("melancholy"), 1.5),
    (t_nobody, mood_vec("void"), 2.0),
    (t_most, mood_vec("lonely"), 1.5),
    (t_ill, mood_vec("drifting"), 1.5),
])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=77, tail=1.3)
N.main("nigel_bane_ep077_missing.mp4")

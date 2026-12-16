"""Day 70 — "dawning" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII dawning`).
DREAD, raising the sun 3/4 (he loses hope). Nigel slept through the morning and didn't lift the sun. He's at the glass
with his back to the window, and the viewer can see what he can't: the sun is already up behind him. "Tell me it's
still dark. ...Please." He turns and looks. "It's up. ...It came up without me." He lifts his arms to it anyway; it
keeps climbing on its own, past his hands. "It never did. ...Every morning. All of it."
IDEA / line: something you're sure would fall apart without you probably did fine today.
C: "Tell me it's still dark. ...Please."  T (FEAR): will he turn round; will his hands still do anything? They don't.
Unsettling: the viewer sees the sun before he does; his flat "I don't know what I'm for, then." Lost-hope day: the
measure keeps moving (the sun climbs the whole time). Hook: admission ("I don't know what I'm for, then.").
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
OX = 110.0

t_tell, t_please, t_fell, t_didnt, t_dont, t_look = T("tell"), T("please"), T("fell"), T("didn't"), T("don't"), TE("look")
t_its, t_came, t_doesnt, t_hands, t_never, t_every = T("it's", 2), T("came"), T("doesn't"), TE("hands"), T("never"), T("every")
t_some, t_i, t_end = T("something"), T("i", 3), TE("then")

# ------------------------------------------------------------------ poses (before OX)
PLEAD = P(STAND, lelb=(400, 1080), lhand=(440, 1010), relb=(500, 1080), rhand=(462, 1012), look=(0.0, 0.0),
          eyescale=1.12, swing=0.0)                                   # hands held together at his chest
HEAVY = P(STAND, look=(0.05, 0.35), tilt=-0.06, swing=0.0)             # head down, arms hanging
TURN = P(HEAVY, look=(0.6, -0.5), tilt=0.08)
SEE = P(STAND, look=(0.85, -0.85), tilt=0.14, swing=0.0, eyescale=1.15)
REACH = P(SEE, lelb=(340, 1040), lhand=(240, 960), relb=(560, 1020), rhand=(660, 930))
REACH_HI = P(SEE, lelb=(318, 1012), lhand=(206, 905), relb=(570, 970), rhand=(680, 860), look=(0.9, -0.95))
DROP = P(STAND, look=(0.7, -0.6), tilt=0.06, swing=0.0)
FLAT = P(STAND, look=(0.0, 0.05), tilt=0.0, swing=0.0)
LOWER = P(FLAT, look=(0.0, 0.4), tilt=-0.08)

pose_track = Track([
    (0, KNOCK, 0),
    (t_tell - 0.3, PLEAD, 1.0),                    # "Tell me it's still dark. ...Please."
    (t_fell - 0.3, HEAVY, 1.4),
    (t_dont - 0.2, P(HEAVY, look=(0.3, 0.1)), 1.0),
    (t_look + 0.2, TURN, 1.8),                     # turning...
    (t_look + 1.9, SEE, 1.4),                      # ...and he sees it
    (t_doesnt - 0.2, REACH, 1.6),                  # lifts his arms to it anyway
    (t_hands + 0.8, REACH_HI, 2.2),                # it keeps climbing past his hands
    (t_never - 0.3, DROP, 1.8),                    # arms down
    (t_some - 0.5, FLAT, 1.4),                     # to us
    (t_i - 0.4, LOWER, 1.4),                       # "I don't know what I'm for, then."
])

def pose_hook(t, p):
    if t_doesnt < t < t_never:                     # the arms shake, uselessly
        p = dict(p)
        s = 0.9
        for hand in ("lhand", "rhand"):
            x, y = p[hand]
            p[hand] = (x + math.sin(t * 29 + len(hand)) * 2.5 * s, y + math.sin(t * 25) * 2.0 * s)
    return p

x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the window: it is already up, and it keeps climbing
sun_y = Track([(0, 0.70, 0), (t_look, 0.62, t_look), (t_hands + 3.0, 0.38, t_hands + 3.0 - t_look),
               (t_end + 1.0, 0.24, t_end + 1.0 - t_hands - 3.0)])

class Env:
    def at(self, t):
        return SKY(top=(64, 124, 200), bot=(140, 178, 222), clouds=0.3, cloud_v=3.0, sun=1.0, sun_y=sun_y.at(t),
                   sun_r=38, beam=0.25, drone=0.0)
env_track = Env()

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_tell, (OX + 470, 870, 1.5), 1.5),
    (t_fell, (600, 800, 1.05), 3.5),                 # out: the window behind him, the sun already up
    (t_look + 0.4, (700, 640, 1.25), 3.0),           # with his look, toward the window
    (t_never, (620, 780, 1.05), 2.6),
    (t_some - 0.3, (OX + 470, 880, 1.7), 3.2),       # in on him
    (t_i - 0.2, (OX + 460, 860, 1.9), 2.5),
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_tell, mood_vec("unease"), 1.0),
    (t_fell, mood_vec("melancholy"), 1.5),
    (t_look + 1.9, mood_vec("awe"), 1.0),
    (t_never, mood_vec("lonely"), 2.0),
    (t_i, mood_vec("void"), 2.5),
])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=70,
            pose_hook=pose_hook)
N.main("nigel_bane_ep070_dawning.mp4")

"""Day 76 — "trailing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII I trailing`).
The falling star 2/4 (theme: the same wish). Airs Christmas night. Night, light snow. Nigel faces us, the window behind
him. A falling star comes past at the same second every night and he always wishes on it; tonight he gives it to the
viewer: "Close your eyes when I say. ...Tonight, it's yours." On "Now." the star crosses behind him, but he doesn't
look at it: he looks at us, puts his hands together and shuts his eyes. "I made one too. ...Not for me. ...For you."
THE LINE: "Somebody has probably done that for you. Wished for you, on a candle, or a star. ...And never told you."
Ending: caught ("You opened them early. ...Didn't you."). Lead: LOVE.
C: "Close your eyes when I say. ...Tonight, it's yours."  T (love): will he spend it on himself? He spends it on you.
Bridge: he wishes for someone who can't see him do it -> someone has done that for you. R: someone else.
One continuous shot.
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

t_close, t_tonight, t_theres, t_always, t_tonight2, t_nearly, t_close2, t_now = (
    T("close"), T("tonight"), T("there's"), T("always"), T("tonight", 2), T("nearly"), T("close", 2), TE("now"))
t_make, t_made, t_not, t_for, t_youll, t_somebody, t_wished, t_and, t_opened, t_didnt, t_end = (
    T("make"), T("made"), T("not"), T("for", 2), T("you'll"), T("somebody"), T("wished"), T("and"), T("opened"),
    T("didn't"), TE("you", 7))
STAR = t_now + 0.7

# ------------------------------------------------------------------ poses (before OX)
CAM = P(STAND, look=(0.0, 0.0), tilt=0.03)
CAM_WARM = P(CAM, eyescale=1.06, tilt=0.07)
WIN = P(STAND, head=(468, 766), look=(0.85, -0.8), tilt=0.13, swing=0.0)
WISH = P(CAM, lelb=(400, 1250), lhand=(446, 1222), relb=(505, 1250), rhand=(462, 1222), shut=1.0, tilt=0.05)
AFTER = P(CAM, shut=0.25, tilt=0.06)
CAUGHT = P(CAM, eyescale=0.92, tilt=-0.1, look=(0.05, 0.05))

pose_track = Track([
    (0, KNOCK, 0),
    (t_close - 0.3, WIN, 0.9),                      # already turning up to the window: "Close your eyes when I say."
    (t_tonight + 0.2, CAM_WARM, 1.0),               # back to us: "Tonight, it's yours."
    (t_theres - 0.2, WIN, 1.2),                     # a look up at the window: "There's a falling star."
    (t_always + 0.3, CAM, 1.2),
    (t_nearly - 0.2, P(WIN, eyescale=1.06), 1.0),   # "It's nearly time."
    (t_close2 - 0.3, CAM, 0.8),                     # "Close them. ...Now."
    (t_now + 0.2, WISH, 1.0),                       # he doesn't look at it; hands together, eyes shut
    (t_made - 0.6, AFTER, 1.2),                     # "I made one too."
    (t_for - 0.3, CAM_WARM, 0.8),                   # "For you."
    (t_somebody - 0.4, CAM, 1.2),                   # the line
    (t_and - 0.3, AFTER, 1.0),
    (t_opened - 0.4, CAUGHT, 1.0),                  # "You opened them early."
    (t_didnt + 0.1, P(CAUGHT, tilt=-0.16), 1.0),
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the window
def window_hook(c, t, env, ww, wh):
    falling_star(c, t, STAR, ww, wh)

NIGHT = SKY(top=(12, 18, 50), bot=(34, 40, 82), stars=0.75, clouds=0.15, cloud_v=1.0, snow=0.25, snow_pile=0.4, drone=0.0)
class Env:
    def at(self, t):
        return NIGHT
env_track = Env()

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (650, 850, 1.15)                               # him and the window behind him
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_theres - 0.5, TWO, 2.8),                      # out: the window comes into view
    (t_close2 - 0.4, (660, 840, 1.2), 2.0),          # held, a touch closer
    (STAR + 1.6, (OX + 480, 850, 1.65), 3.0),         # in on him, eyes shut
    (t_somebody - 0.6, (OX + 465, 820, 1.85), 3.5),   # closer for the line
    (t_opened - 0.5, (OX + 460, 800, 2.0), 2.5),
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_tonight, mood_vec("warm"), 1.2),
    (t_theres, mood_vec("drifting"), 1.5),
    (t_nearly, mood_vec("awe"), 1.0),
    (t_made, mood_vec("warm"), 1.5),
    (t_somebody, mood_vec("melancholy"), 1.5),
    (t_opened, mood_vec("uncanny"), 1.0),
])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=76,
            window_hook=window_hook, tail=1.3)
N.main("nigel_bane_ep076_trailing.mp4")

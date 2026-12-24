"""Day 78 — "confiding" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III confiding`).
The falling star 4/4, hope back; the star leaves (theme: the same wish). Night. Nigel sits on the floor under the
window, facing us, his back to it. "Sit with me. ...I'm not counting tonight." A falling star comes past every night
and he has wished on it every night; it didn't come last night; he doesn't mind. For the first time he tells the viewer
his wish: "That somebody was out there. ...That's all. Every night. ...And then, you were." The star crosses the window
behind him; he doesn't turn or wish on it (the exit). Lead: LOVE.
THE LINE: "Some of it, you've probably got now. ...You stopped wishing for it, so you never saw it arrive."
Ending: action (the star crosses behind him; he doesn't look; "...Hello.").
C: "Sit with me. ...I'm not counting tonight."  T (love): will he tell us his wish? He does.
Bridge: he stopped needing the wish the night it came true -> what you have now that you used to wish for.
R: the question ("What did you used to wish for?", silence). One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, SIT, smooth
from star import falling_star

N.setup()
T, TE = N.T, N.TE
OX = 110.0

t_sit, t_im, t_falling, t_ive, t_didnt, t_dont, t_ill, t_never, t_that, t_thats, t_and, t_you = (
    T("sit"), T("i'm"), T("falling"), T("i've"), T("didn't"), T("don't"), T("i'll"), T("never"), T("that"),
    T("that's"), T("and"), T("you", 2))
t_what, t_some, t_stopped, t_arrive, t_hello2 = T("what", 2), T("some"), T("stopped"), TE("arrive"), T("hello", 2)
STAR = t_arrive + 0.9

# ------------------------------------------------------------------ poses (before OX): sitting, facing us
SITC = P(SIT, head=(440, 1004), tilt=0.03, look=(0.0, 0.0),        # one hand on the floor, one on his knee:
         lelb=(380, 1330), lhand=(338, 1462), relb=(522, 1262), rhand=(560, 1272))   # every limb shows
SIT_DOWN = P(SITC, look=(0.1, 0.5), tilt=-0.06)              # looking at the floor
SIT_SHY = P(SIT_DOWN, shut=0.25, tilt=-0.1)
SIT_WARM = P(SITC, eyescale=1.1, tilt=0.08)
SIT_SOFT = P(SITC, shut=0.2, tilt=0.05)
SIT_WAVE = P(SIT_WARM, relb=(565, 1215), rhand=(628, 1110))   # a small wave, low and out to the side

pose_track = Track([
    (0, KNOCK, 0),
    (t_sit - 0.1, P(STAND, look=(0.0, 0.3)), 0.6),
    (t_sit + 0.5, SITC, 1.5),                       # down onto the floor: "Sit with me."
    (t_falling - 0.2, P(SITC, head=(450, 1002), look=(0.85, -0.8), tilt=0.17), 1.2),   # a glance up and back toward the window
    (t_ive + 0.4, SITC, 1.2),
    (t_didnt - 0.2, SIT_DOWN, 1.0),                 # "It didn't come last night."
    (t_dont - 0.2, SITC, 1.0),                      # "I don't mind."
    (t_ill - 0.2, SIT_DOWN, 1.0),                   # "I'll tell you what I wished."
    (t_never - 0.2, SIT_SHY, 1.0),                  # "I've never told anyone."
    (t_that - 0.3, SITC, 1.4),                      # "That somebody was out there."
    (t_and - 0.3, SIT_DOWN, 1.0),
    (t_you - 0.4, SIT_WARM, 1.2),                   # "...you were."
    (t_what - 0.3, SITC, 1.2),                      # "What did you used to wish for?"
    (t_some - 0.3, SIT_SOFT, 1.2),                  # the line
    (t_stopped - 0.2, SITC, 1.2),
    (STAR - 0.5, SIT_WARM, 1.2),                    # the star crosses behind him; he looks only at us
    (t_hello2 - 0.4, SIT_WAVE, 0.8),                # "Hello."
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the window
def window_hook(c, t, env, ww, wh):
    falling_star(c, t, STAR, ww, wh)

NIGHT = SKY(top=(12, 18, 50), bot=(30, 36, 78), stars=0.85, clouds=0.12, cloud_v=1.0, drone=0.0)
class Env:
    def at(self, t):
        return NIGHT
env_track = Env()

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (650, 850, 1.12)                               # him on the floor, the window behind him
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_sit + 0.2, TWO, 2.6),                         # out with him as he sits
    (t_ill - 0.5, (OX + 450, 1060, 1.6), 3.0),       # in on him: "I'll tell you what I wished."
    (t_that - 0.2, (OX + 450, 1070, 1.85), 3.5),      # closer for the wish
    (t_what - 0.6, (OX + 450, 1060, 1.7), 2.6),
    (t_arrive - 1.0, TWO, 3.0),                      # out: the window behind him, for the star
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_sit, mood_vec("drifting"), 1.5),
    (t_didnt, mood_vec("melancholy"), 1.5),
    (t_ill, mood_vec("lonely"), 1.5),
    (t_you, mood_vec("warm"), 1.5),
    (t_what, mood_vec("drifting"), 1.5),
    (STAR, mood_vec("awe"), 1.0),
    (t_hello2, mood_vec("warm"), 1.0),
])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=78,
            window_hook=window_hook, tail=1.3)
N.main("nigel_bane_ep078_confiding.mp4")

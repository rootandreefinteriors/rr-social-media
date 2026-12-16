"""Day 71 — "resting" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII I resting`).
Raising the sun 4/4 (freedom; the arc ends). Before dawn Nigel sits on the floor facing the window, sitting on his
hands. "Sit on your hands. Like me. ...It's nearly time." It comes up on its own; he found that out yesterday. He has
never once watched it. The sun's edge appears and sticks at the bottom of the window ("Don't help it. ...It's heavy,
not doing it."); his hands twitch under him; he keeps them there; it clears on its own ("Look at that."), the light
comes in over him.
IDEA / line: there's probably something you hold up every day that would come up anyway. You'd get to watch it.
C: "Sit on your hands. Like me."  T (LOVE): will his hands stay down while it sticks? They do; it clears on its own.
Unsettling: the strain of not doing it; the flat "Aren't they." Implied lift: the light reaching him.
Hook: caught ("Your hands are still under you. ...Aren't they.").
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
OX = 110.0

t_sit, t_like, t_nearly, t_comes, t_found, t_ive, t_busy = T("sit"), T("like"), T("nearly"), T("comes"), T("found"), T("i've"), T("busy")
t_there, t_dont, t_heavy, t_look, t_theres, t_youd, t_your, t_end = (T("there", 2), T("don't"), T("heavy"), T("look"),
                                                                    T("there's"), T("you'd"), T("your", 2), TE("they"))

EDGE = t_there - 0.9          # the sun's edge shows at the bottom of the window
CLEAR = t_look - 0.5          # it clears on its own

# ------------------------------------------------------------------ poses (before OX): sitting on his hands
SOH = P(SIT, lelb=(426, 1330), lhand=(436, 1450), relb=(452, 1336), rhand=(462, 1452),
        head=(440, 1004), tilt=0.03, look=(0.0, 0.0))
SOH_WIN = P(SOH, head=(442, 1002), tilt=0.16, look=(0.8, -0.8))
SOH_STRAIN = P(SOH_WIN, lelb=(432, 1312), lhand=(446, 1430), relb=(458, 1318), rhand=(472, 1432), tilt=0.2,
               look=(0.85, -0.85))                                  # shoulders up; the hands want to come out
SOH_SEE = P(SOH_WIN, eyescale=1.14)
SOH_CAM = P(SOH, eyescale=1.08)
SOH_DOWN = P(SOH, look=(0.15, 0.6), tilt=-0.1)                       # a glance at his own hands

pose_track = Track([
    (0, KNOCK, 0),
    (t_sit - 0.1, P(STAND, look=(0.0, 0.3)), 0.6),
    (t_sit + 0.5, SOH, 1.4),                          # down, onto his hands
    (t_nearly - 0.3, SOH_WIN, 1.3),                   # "It's nearly time."
    (t_found - 0.2, SOH_CAM, 1.2),                    # "I found that out yesterday."
    (t_ive + 0.6, SOH_WIN, 1.2),
    (EDGE, SOH_STRAIN, 1.2),                          # there it is; it sticks
    (t_heavy + 0.2, P(SOH_STRAIN, tilt=0.24), 1.0),
    (CLEAR, SOH_SEE, 1.2),                            # "Look at that."
    (t_theres - 0.4, SOH_CAM, 1.4),                   # to us
    (t_your - 0.5, SOH_DOWN, 1.0),                    # "Your hands are still under you."
    (t_your + 1.4, SOH_CAM, 1.0),                     # "...Aren't they."
])

def pose_hook(t, p):
    k = 0.0
    if EDGE < t < CLEAR:
        k = smooth((t - EDGE) / 1.5) * (1.0 + 0.8 * (t_heavy < t < CLEAR))
        for t0 in (t_dont - 0.3, t_heavy + 0.8):     # two twitches: the hands nearly come out
            if t0 < t < t0 + 1.4:
                k += 6.0 * math.sin(math.pi * (t - t0) / 1.4)
    if k:
        p = dict(p)
        for hand, elb in (("lhand", "lelb"), ("rhand", "relb")):
            x, y = p[hand]
            p[hand] = (x + math.sin(t * 31 + len(hand)) * 1.2, y - 2.5 * k)
            ex, ey = p[elb]
            p[elb] = (ex, ey - 1.5 * k)
    return p

x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the window: it comes up on its own
sun_y = Track([(0, 1.32, 0), (EDGE - 2.0, 1.32, 0.1), (EDGE, 1.02, 2.0), (CLEAR - 0.6, 0.96, CLEAR - 0.6 - EDGE),
               (CLEAR + 0.6, 0.62, 1.4), (t_end, 0.50, t_end - CLEAR - 0.6)])
dawn = Track([(0, 0.0, 0), (EDGE - 3.0, 0.15, EDGE - 3.0), (CLEAR - 0.4, 0.45, CLEAR - EDGE), (CLEAR + 0.6, 1.0, 2.5)])

def mix(a, b, u):
    return tuple(int(x + (y - x) * u) for x, y in zip(a, b))

class Env:
    def at(self, t):
        u = dawn.at(t)
        top = mix((18, 26, 64), (100, 160, 230), u)
        bot = mix((45, 50, 100), (240, 200, 160), u)
        return SKY(top=top, bot=bot, stars=0.7 * (1 - smooth(u / 0.6)), clouds=0.3 * u, cloud_v=3.0,
                   sun=1.0, sun_y=sun_y.at(t), sun_r=36, beam=0.5 * smooth((t - CLEAR) / 2.5), drone=0.04)
env_track = Env()

# ------------------------------------------------------------------ camera: ONE continuous shot
WIDE = (620, 860, 1.02)
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_sit + 0.2, WIDE, 2.4),                         # out: him on the floor, the dark window
    (t_found, (OX + 480, 1060, 1.6), 3.0),            # in on him: "I've never once watched it."
    (EDGE - 1.0, (690, 720, 1.18), 3.0),              # out and up: him and the window together
    (CLEAR + 1.0, (640, 840, 1.0), 3.0),              # the light comes in over him
    (t_theres, (OX + 480, 1050, 1.6), 3.5),           # in on him
    (t_your - 0.2, (OX + 470, 1040, 1.85), 3.0),
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_sit, mood_vec("drifting"), 1.5),
    (t_found, mood_vec("melancholy"), 1.5),
    (EDGE, mood_vec("unease"), 1.0),
    (CLEAR, mood_vec("awe"), 1.0),
    (t_theres, mood_vec("warm"), 2.0),
    (t_your, mood_vec("uncanny"), 1.5),
])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=71,
            pose_hook=pose_hook)
N.main("nigel_bane_ep071_resting.mp4")

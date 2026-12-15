"""Day 68 — "lifting" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III lifting`).
Raising the sun 1/4 (Chapter 3: Sisyphus, the morning routine). Every morning Nigel raises the sun: he faces the
window, lifts his arms, and it comes up with them. He believes that if he doesn't, it won't. Played dead straight.
Dawn, the window still dark. "Help me. Hands up. Like this. Slowly." The sun climbs with his hands, sticks near the
bottom of the window ("It's heavier in winter... Higher. ...Nearly."), clears it ("There."), and stays when he lowers
his arms, shaking. "Now everyone gets a day." Then to us: "You've got one too. Something you do every morning so the
day can start. ...What do you think happens if you don't?"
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
OX = 110.0

t_help, t_hands, t_every, t_missed, t_heavier, t_higher, t_nearly = (T("help"), T("hands"), T("every"), T("missed"),
                                                                     T("heavier"), T("higher"), T("nearly"))
t_there, t_now, t_youve, t_what, t_end = T("there", 2), T("now"), T("you've"), T("what"), TE("don't", 2)

LIFT0, CLEAR = t_hands + 0.3, t_there - 0.2

# ------------------------------------------------------------------ poses (before OX); facing the window, up and right
FACE_WIN = P(STAND, look=(0.8, -0.8), tilt=0.12, swing=0.0)
LOW = P(FACE_WIN, lelb=(410, 1110), lhand=(440, 1160), relb=(500, 1110), rhand=(540, 1150), look=(0.0, 0.0), tilt=0.0)
SHOW = P(LOW, lelb=(360, 1070), lhand=(290, 1030), relb=(545, 1070), rhand=(620, 1030), look=(0.0, 0.0))   # "like this"
MID = P(FACE_WIN, lelb=(340, 1040), lhand=(240, 970), relb=(560, 1030), rhand=(660, 950))
HIGH = P(FACE_WIN, lelb=(330, 990), lhand=(225, 880), relb=(570, 970), rhand=(680, 860), look=(0.85, -0.85))
TOP = P(FACE_WIN, lelb=(320, 950), lhand=(215, 820), relb=(580, 930), rhand=(700, 800), look=(0.9, -0.9), tilt=0.16)
DOWN = P(FACE_WIN, lelb=(408, 1100), lhand=(394, 1205), relb=(496, 1100), rhand=(508, 1205), look=(0.8, -0.7))
GLAD = P(DOWN, look=(0.0, 0.0), tilt=0.04, eyescale=1.08)
ASK = P(GLAD, eyescale=1.12, tilt=0.0)

pose_track = Track([
    (0, KNOCK, 0),
    (t_help - 0.3, LOW, 0.9),
    (t_hands - 0.2, SHOW, 1.0),                  # "Hands up. Like this."
    (LIFT0 + 1.2, MID, 4.0),                     # slowly up
    (t_missed, HIGH, 5.0),
    (t_heavier, P(HIGH, lhand=(220, 860), rhand=(688, 840)), 3.0),
    (t_higher - 0.2, TOP, 2.2),                  # "Higher. ...Nearly."
    (CLEAR + 1.4, P(TOP, look=(0.85, -0.85), eyescale=1.1), 0.6),
    (t_now - 1.0, DOWN, 2.0),                    # arms down, shaking; it stays
    (t_youve - 0.4, GLAD, 1.2),
    (t_what - 0.4, ASK, 1.0),
])

def strain(t):
    """Shaking arms while he holds it up; worst near the bottom edge of the window."""
    if LIFT0 < t < t_now:
        k = smooth((t - LIFT0) / 6.0) * (1.6 if t_heavier < t < CLEAR else 0.8)
        if t > CLEAR:
            k *= 1 - smooth((t - CLEAR) / 2.5) * 0.4
        return k
    return 0.0

def pose_hook(t, p):
    s = strain(t)
    if s:
        p = dict(p)
        for hand in ("lhand", "rhand"):
            x, y = p[hand]
            p[hand] = (x + math.sin(t * 31 + len(hand)) * 3 * s, y + math.sin(t * 27) * 2.5 * s)
    return p

x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the sun, following his hands
sun_y = Track([
    (0, 1.30, 0),
    (LIFT0, 1.30, 0),
    (t_every, 1.18, 3.0),
    (t_missed, 1.06, 4.0),
    (t_heavier, 0.98, 3.0),                      # it sticks near the bottom edge
    (t_nearly - 0.4, 0.93, 2.0),
    (CLEAR, 0.55, 1.6),                          # clears it
    (CLEAR + 2.0, 0.50, 3.0),
])
dawn = Track([
    (0, 0.0, 0), (LIFT0, 0.0, 0), (CLEAR - 0.5, 0.45, 9.0), (CLEAR, 1.0, 2.5),
])

def mix(a, b, u):
    return tuple(int(x + (y - x) * u) for x, y in zip(a, b))

class Env:
    def at(self, t):
        u = dawn.at(t)
        top = mix((18, 26, 64), (115, 175, 235), u)
        bot = mix((45, 50, 100), (245, 205, 160), u)
        return SKY(top=top, bot=bot, stars=0.7 * (1 - smooth(u / 0.6)), clouds=0.35 * u, cloud_v=4.0,
                   sun=1.0, sun_y=sun_y.at(t), sun_r=34, beam=0.45 * smooth((t - CLEAR) / 2.0), drone=0.05)
env_track = Env()

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_help + 0.2, (OX + 480, 930, 1.45), 1.5),
    (t_hands + 0.6, (650, 820, 1.05), 3.0),      # out: him and the window together
    (t_missed, (680, 760, 1.2), 9.0),            # a slow push while it climbs
    (t_higher - 0.6, (720, 640, 1.35), 2.4),     # up to the window as it sticks
    (CLEAR + 1.0, (640, 820, 1.05), 2.6),        # out: the light comes in
    (t_youve - 0.6, (OX + 470, 880, 1.8), 3.0),  # in on him
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_hands, mood_vec("drifting"), 1.5),
    (t_heavier, mood_vec("unease"), 1.5),
    (CLEAR, mood_vec("awe"), 1.0),
    (t_now, mood_vec("warm"), 1.5),
    (t_what, mood_vec("uncanny"), 1.5),
])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=68,
            pose_hook=pose_hook)
N.main("nigel_bane_ep068_lifting.mp4")

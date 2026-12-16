"""Day 69 — "relenting" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIII relenting`).
Raising the sun 2/4 (Chapter 3: Sisyphus, the morning routine). Morning, but the window is still dark. Nigel sits on
the floor on his hands: he hasn't lifted the sun today, his arms are too tired, and he wants to know if it comes up
on its own. "Sit down with me. ...Don't let me get up." It stays dark. He can't bear it: he gets up and lifts it with
shaking arms ("Up. ...There.").
IDEA / line: you've probably done something every day for years and never once skipped it; you've never checked what
happens if you do.
C: "Sit down with me. Don't let me get up."  T (FEAR, Nigel at stake): the window stays dark; how long can he leave it?
He can't. Unsettling: "What happens if you skip it tomorrow? ...You don't know. ...You've never checked."
Implied lift: the sun still comes up. Hook: action ("Up. ...There.").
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

t_sit, t_dont, t_morning, t_didnt, t_arms, t_know = T("sit"), T("don't"), T("morning"), T("didn't"), T("arms"), T("know")
t_still1, t_still2, t_youve, t_what, t_youdont, t_checked = T("still"), T("still", 2), T("you've"), T("what"), T("you", 2), TE("checked")
t_cant, t_leave, t_up, t_there, t_end = T("can't", 1), T("leave"), T("up", 4), T("there", 2), TE("there", 2)

# ------------------------------------------------------------------ poses (before OX)
SITH = P(SIT, lelb=(505, 1262), lhand=(590, 1318), relb=(522, 1278), rhand=(602, 1336),   # hugging his knees
         head=(440, 1004), tilt=0.03, look=(0.0, 0.0))
SITH_WIN = P(SITH, head=(442, 1004), tilt=0.16, look=(0.8, -0.8))
SITH_ARMS = P(SITH, tilt=-0.18, look=(0.15, 0.6))                    # looks down at his arms
SITH_ASK = P(SITH, eyescale=1.1, tilt=0.0)
SITH_TENSE = P(SITH_WIN, lelb=(500, 1250), lhand=(588, 1306), relb=(518, 1266), rhand=(600, 1322), tilt=0.12)
UNSIT = P(SIT, lelb=(420, 1320), lhand=(400, 1440), relb=(500, 1300), rhand=(548, 1250), head=(446, 990),
          tilt=0.1, look=(0.7, -0.7))
FACE_WIN = P(STAND, look=(0.8, -0.8), tilt=0.12, swing=0.0)
LOW = P(FACE_WIN, lelb=(410, 1110), lhand=(440, 1160), relb=(500, 1110), rhand=(540, 1150))
MID = P(FACE_WIN, lelb=(340, 1040), lhand=(240, 970), relb=(560, 1030), rhand=(660, 950))
HIGH = P(FACE_WIN, lelb=(330, 990), lhand=(225, 880), relb=(570, 970), rhand=(680, 860), look=(0.85, -0.85))
TOP = P(FACE_WIN, lelb=(320, 950), lhand=(215, 820), relb=(580, 930), rhand=(700, 800), look=(0.9, -0.9), tilt=0.16)

LIFT0 = t_up - 0.1
CLEAR = t_there - 0.3

pose_track = Track([
    (0, KNOCK, 0),
    (t_sit - 0.1, P(STAND, look=(0.0, 0.3)), 0.6),
    (t_sit + 0.5, SITH, 1.4),                       # down onto the floor, onto his hands
    (t_morning - 0.4, SITH_WIN, 1.2),               # "It's morning. It should be up by now."
    (t_arms - 0.4, SITH_ARMS, 1.0),                 # "My arms are so tired."
    (t_know - 0.6, SITH_WIN, 1.2),                  # "If I don't, does it come up on its own?"
    (t_still1 + 0.8, SITH_TENSE, 3.0),              # still dark; the waiting tightens
    (t_youve - 0.5, SITH_ASK, 1.2),                 # to us
    (t_checked + 0.3, SITH_TENSE, 1.4),
    (t_cant - 0.2, UNSIT, 1.2),                     # "I can't." hands out from under him
    (t_leave - 0.1, LOW, 1.5),                      # up on his feet, facing the window
    (LIFT0 + 0.3, MID, 1.6),
    (LIFT0 + 2.2, HIGH, 1.8),
    (CLEAR - 0.6, TOP, 1.0),
    (t_end - 0.2, P(TOP, eyescale=1.1), 0.5),
])

def strain(t):
    if LIFT0 < t:
        return smooth((t - LIFT0) / 1.5) * (1.7 if t < CLEAR else 1.0)
    if t_still1 + 0.8 < t < t_youve - 0.5 or t_checked < t < t_cant:
        return 0.35                                  # restless: he's fighting not to get up
    return 0.0

def pose_hook(t, p):
    s = strain(t)
    if s:
        p = dict(p)
        for hand, elb in (("lhand", "lelb"), ("rhand", "relb")):
            x, y = p[hand]
            p[hand] = (x + math.sin(t * 31 + len(hand)) * 3 * s, y + math.sin(t * 27 + len(hand)) * 2.5 * s)
            ex, ey = p[elb]
            p[elb] = (ex + math.sin(t * 23) * 1.2 * s, ey)
    return p

x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the window: dark morning; the sun only when he lifts
sun_y = Track([(0, 1.32, 0), (LIFT0, 1.32, 0), (LIFT0 + 2.0, 1.08, 2.0), (CLEAR - 0.5, 0.95, 2.0),
               (CLEAR, 0.60, 1.3), (CLEAR + 2.0, 0.55, 2.0)])
dawn = Track([(0, 0.0, 0), (LIFT0, 0.0, 0), (CLEAR - 0.4, 0.45, CLEAR - 0.4 - LIFT0), (CLEAR, 1.0, 2.5)])

def mix(a, b, u):
    return tuple(int(x + (y - x) * u) for x, y in zip(a, b))

class Env:
    def at(self, t):
        u = dawn.at(t)
        top = mix((16, 22, 56), (115, 175, 235), u)
        bot = mix((34, 40, 84), (245, 205, 160), u)
        return SKY(top=top, bot=bot, stars=0.6 * (1 - smooth(u / 0.6)), clouds=0.15 + 0.2 * u, cloud_v=3.0,
                   sun=1.0, sun_y=sun_y.at(t), sun_r=34, beam=0.4 * smooth((t - CLEAR) / 2.0), drone=0.05)
env_track = Env()

# ------------------------------------------------------------------ camera: ONE continuous shot
WIDE = (620, 860, 1.02)
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_sit + 0.2, WIDE, 2.4),                        # out: him on the floor and the dark window
    (t_still1 - 0.2, (700, 690, 1.25), 3.2),          # up toward the window: still dark
    (t_still2 + 0.6, (640, 820, 1.1), 2.6),          # back down
    (t_youve - 0.2, (OX + 500, 1080, 1.75), 3.0),    # in on him, on his hands
    (t_cant - 0.3, WIDE, 2.2),                       # out as he gets up
    (LIFT0 + 0.8, (700, 700, 1.15), 4.5),            # a slow push while it climbs
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_sit, mood_vec("drifting"), 1.5),
    (t_arms, mood_vec("melancholy"), 1.5),
    (t_still1, mood_vec("unease"), 2.0),
    (t_youve, mood_vec("uncanny"), 1.5),
    (t_cant, mood_vec("unease"), 1.0),
    (CLEAR, mood_vec("awe"), 1.2),
])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=69,
            pose_hook=pose_hook)
N.main("nigel_bane_ep069_relenting.mp4")

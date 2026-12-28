"""Day 81 — "abiding" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII I abiding`).
The clock 3/4 (theme: waiting for it to be time). Night. The room is silent: the small wind-up alarm clock that has
ticked beside him since it came has stopped. Nobody wound it; he was so busy waiting for it to ring he forgot to look
after it. Lying on the floor, ear to it: "Put your ear close. ...Like me." He winds the key on its back (the ratchet
is the close sound), whispers "Come on.", and after a silence it ticks again. "There you are." Lead: LOVE.
THE LINE: "There's probably someone you're going to call when you have time. ...They keep going a long time on very
little, too. ...Call them. ...Before you have time."
C: "Put your ear close. ...Like me."  T (love): will it start again? It does.
Bridge: it stopped because nobody wound it -> the person waiting for you to have time.
R: someone else. Ending: instruction. One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth
from clock import draw_clock, ticked, hands

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
OX = 60.0
CLX = 870.0

t_put, t_like, t_hear, t_nothing, t_this, t_tonight, t_nobody, t_iwas = (T("put"), T("like"), T("hear"), T("nothing"),
                                                                         T("this"), T("tonight"), T("nobody"), T("i"))
t_key, t_back, t_come, t_there, t_thereyou, t_keeps, t_not = (T("key"), TE("back"), T("come"), T("there", 2),
                                                              T("there", 3), T("keeps"), T("not"))
t_someone, t_they, t_call, t_before, t_end = T("there's", 2), T("they"), T("call", 2), T("before"), TE("time", 4)
W0, W1 = t_back + 0.2, t_come - 0.3            # he winds the key
TICK0 = t_there - 0.9                          # the first tick, in the silence before "There."
TICKS = [TICK0 + k for k in range(int(t_end + 2 - TICK0))]

# ------------------------------------------------------------------ the clock
def under(cr, t, pose, env):
    shake = 0.0
    if TE("on", 2) - 0.6 < t < TICK0:             # a tiny shake: "Come on."
        shake = 0.05 * math.sin(t * 30) * smooth((t - (TE("on", 2) - 0.6)) / 0.3)
    if W0 < t < W1:
        shake = 0.03 * math.sin(t * 12)
    h, m, sec = hands(3 * 3600 + 17 * 60 + 42 + ticked(t, TICKS))   # stopped until the first tick
    draw_clock(cr, CLX, F, t, scale=0.85, hour=h, minute=m, second=sec,
               alarm=6 / 12 * 2 * math.pi, tilt=shake, sid=300)

# ------------------------------------------------------------------ poses (before OX): flat on the floor, by it
PRONE = P(head=(545, 1306), neck=(400, 1440), hip=(150, 1452),
          lelb=(300, 1420), lhand=(380, 1466), relb=(590, 1440), rhand=(635, 1468),
          lknee=(20, 1456), lfoot=(-110, 1468), rknee=(30, 1448), rfoot=(-100, 1460),
          tilt=0.10, look=(0.9, 0.45), swing=0.0)
PRONE_EAR = P(PRONE, head=(660, 1322), neck=(510, 1448), tilt=0.30, look=(0.4, 0.2), shut=0.35)   # ear to it, listening
PRONE_EAR_SHUT = P(PRONE_EAR, shut=0.9)
PRONE_US = P(PRONE, look=(0.0, 0.1), tilt=0.04)
PRONE_SAD = P(PRONE_US, shut=0.3, look=(0.2, 0.3), tilt=0.0)
PRONE_WIND = P(PRONE, relb=(640, 1400), rhand=(CLX - OX - 52, 1395), look=(0.95, 0.4), eyescale=1.05)
PRONE_HOPE = P(PRONE_WIND, eyescale=1.18, tilt=0.14)
PRONE_WARM = P(PRONE_EAR, shut=0.25, eyescale=1.1, tilt=0.26, look=(0.1, 0.1))
PRONE_SOFT = P(PRONE_US, shut=0.18, tilt=0.06)

pose_track = Track([
    (0, KNOCK, 0),
    (t_put - 0.2, P(STAND, look=(0.8, 0.6), tilt=0.1), 0.6),
    (t_put + 0.5, PRONE_EAR, 1.6),                 # down flat, ear to the clock: "Put your ear close."
    (t_hear - 0.2, PRONE_EAR_SHUT, 1.0),           # "Hear that?" listening, eyes shut
    (t_nothing - 0.2, PRONE_US, 1.2),              # "Nothing."
    (t_this - 0.3, PRONE, 1.0),                    # "This clock has ticked next to me since it came."
    (t_nobody - 0.3, PRONE_SAD, 1.0),              # "Nobody wound it."
    (t_iwas - 0.2, PRONE_US, 1.0),
    (t_key - 0.4, PRONE_WIND, 1.2),                # "There's a key on the back." he winds it
    (t_come - 0.3, PRONE_HOPE, 0.8),               # "Come on."
    (TICK0 + 0.3, PRONE_EAR, 0.9),                 # the tick: ear to it again
    (t_thereyou - 0.2, PRONE_WARM, 1.0),           # "There you are."
    (t_keeps - 0.2, P(PRONE_WARM, shut=0.4), 1.0),
    (t_not - 0.3, PRONE_US, 1.2),                  # "Not forever."
    (t_someone - 0.3, PRONE_US, 0.8),
    (t_they - 0.2, PRONE_SOFT, 1.0),
    (t_call - 0.3, PRONE_US, 1.0),                 # "Call them. ...Before you have time."
])

def pose_hook(t, p):
    if W0 < t < W1:                                # turning the key: a small steady twist
        p = dict(p); x, y = p["rhand"]; p["rhand"] = (x + 4.0 * math.sin(t * 12), y - 3.0 * abs(math.sin(t * 12)))
    return p

x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
FLOOR2 = (690, 1290, 1.45)                          # him on the floor and the clock
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_put + 0.2, FLOOR2, 2.6),                      # down with him
    (t_hear, (740, 1300, 1.7), 3.0),                 # in, listening to nothing
    (t_this - 0.2, FLOOR2, 2.6),
    (t_key - 0.4, (800, 1330, 1.75), 2.4),           # the clock as he winds it
    (TICK0 + 0.4, (770, 1310, 1.85), 2.4),           # his face and the clock for "There you are."
    (t_not - 0.5, (OX + 600, 1290, 1.8), 2.8),       # his face, to us
    (t_call - 1.0, (OX + 610, 1290, 2.0), 3.2),      # closer for the end
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_put, mood_vec("drifting"), 1.5),
    (t_nothing, mood_vec("lonely"), 1.5),
    (t_nobody, mood_vec("melancholy"), 1.5),
    (t_key, mood_vec("unease"), 1.5),
    (TICK0, mood_vec("warm"), 1.0),
    (t_not, mood_vec("lonely"), 1.5),
    (t_someone, mood_vec("drifting"), 1.5),
    (t_call, mood_vec("warm"), 1.5),
])

NIGHT = SKY(top=(12, 18, 50), bot=(30, 36, 78), stars=0.8, clouds=0.12, cloud_v=1.0, drone=0.0)
class Env:
    def at(self, t):
        return NIGHT
env_track = Env()

SFX = [(W0 + 0.05, "wind", 0.13, 0.25, W1 - W0 - 0.1)]
SFX += [(k, "clock_tock" if i % 2 else "clock_tick", 0.075 if i else 0.11, 0.25) for i, k in enumerate(TICKS)]

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=81,
            under_hook=under, pose_hook=pose_hook, sfx=SFX, tail=0.55,
            caption_avoid=[(0, 99, lambda t: (CLX - 80, F - 200, CLX + 170, F + 10))])
N.main("nigel_bane_ep081_abiding.mp4")

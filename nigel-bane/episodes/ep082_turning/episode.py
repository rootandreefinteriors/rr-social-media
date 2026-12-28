"""Day 82 — "turning" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII II turning`).
The clock 4/4, the clock leaves (theme: waiting for it to be time). Airs on New Year's Eve; midnight and the far-off
fireworks carry it, never named. Night. Nigel sits on the floor facing the wind-up alarm clock; he set the alarm
himself, for midnight. "Wait with me. ...It's nearly midnight." It rings (two little bells); he flinches, then lets it
ring out. Nothing in the room changes. "Same room. ...Same me." Fireworks, small and far, in the window. When the
camera drifts back from the window the clock is gone; he looks at the empty floor, then at us. Lead: LOVE.
THE LINE: "Tomorrow, you'll probably wake up as exactly the same person. ...You don't have to fix that first."
C: "Wait with me. ...It's nearly midnight."  T (love, with unease): will it ring, and what then? It rings; nothing
changes; he's all right.  Bridge: he waited for the bell to change something; it rang, and he's the same -> you,
tomorrow.  R: the turn. Ending: action (fireworks; back: the clock is gone). One continuous shot.
"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, SIT, SIT_CAM, SIT_UP, smooth
from clock import draw_clock, ticked, hands

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
OX = 0.0
CLX = 770.0

t_wait, t_nearly, t_this, t_iset, t_every, t_tonight, t_idk = (T("wait"), T("nearly"), T("this"), T("i"), T("every"),
                                                               T("tonight"), T("i", 2))
t_near2, t_oh, t_rang, t_room, t_me, t_ithought = (T("nearly", 2), T("oh"), T("rang"), T("same"), T("same", 2), T("i", 3))
t_tomorrow, t_fix, t_allright, t_look, t_cele, t_end = (T("tomorrow"), T("fix"), T("it's", 2), T("look"),
                                                        T("celebrating"), TE("celebrating"))
t_hny, t_final = T("happy"), TE("are")
RING0 = TE("nearly", 2) + 0.45                   # midnight
RING1 = RING0 + 2.4
GONE = t_end + 0.6                               # the clock goes while the camera is on the window
BACK = t_end + 1.3                               # the camera starts back down
DUR = t_final + 0.8

# ------------------------------------------------------------------ the clock
# A real clock: the second hand steps on every tick; the minute and hour hands move with it. The ticks are laid so
# one lands exactly at midnight (12:00:00), when it rings.
TICKS = sorted(RING0 + k for k in range(-int(RING0 - 0.3), int(GONE - RING0) + 1))
N_RING = sum(1 for k in TICKS if k <= RING0)

def under(cr, t, pose, env):
    if t >= GONE:
        return
    ring = 1.0 if RING0 <= t < RING1 else (max(0.0, 1 - (t - RING1) / 0.3) if t >= RING1 else 0.0)
    h, m, sec = hands(12 * 3600 - N_RING + ticked(t, TICKS))
    draw_clock(cr, CLX, F, t, scale=0.95, hour=h, minute=m, second=sec, alarm=0.0, ring=ring, sid=300)

# ------------------------------------------------------------------ fireworks, small and far, in the window
rng = random.Random(82)
BURSTS = []
tt = RING0 + 0.8
while tt < DUR:
    BURSTS.append((tt, rng.uniform(0.18, 0.82), rng.uniform(0.22, 0.6), rng.choice(
        [(1.0, 0.82, 0.45), (0.95, 0.55, 0.6), (0.6, 0.85, 1.0), (0.75, 1.0, 0.7), (1.0, 0.95, 0.85)]),
        rng.uniform(0.12, 0.2)))
    tt += rng.uniform(0.9, 2.2) if tt < t_look else rng.uniform(0.45, 0.9)

def window_hook(c, t, env, ww, wh):
    for t0, fx, fy, col, size in BURSTS:
        u = (t - t0) / 1.5
        if 0 <= u <= 1:
            cx, cy, r = fx * ww, fy * wh, size * ww * (0.25 + 0.75 * (1 - (1 - u) ** 2))
            a = (1 - u) ** 1.4
            for k in range(14):
                ang = k / 14 * 2 * math.pi + t0
                x, y = cx + r * math.cos(ang), cy + r * math.sin(ang) + 6 * u * u
                c.set_source_rgba(*col, a); c.arc(x, y, 2.6 + 1.8 * (1 - u), 0, 2 * math.pi); c.fill()
            if u < 0.15:
                c.set_source_rgba(1, 1, 0.95, 0.6 * (1 - u / 0.15)); c.arc(cx, cy, 3.0, 0, 2 * math.pi); c.fill()

# ------------------------------------------------------------------ poses (before OX): sitting, facing the clock
SITC = P(SIT_CAM, lelb=(380, 1330), lhand=(338, 1462), relb=(522, 1262), rhand=(560, 1272))   # every limb shows
SIT_CLOCK = P(SITC, look=(0.85, 0.5), tilt=0.10)
SIT_SOFT = P(SITC, shut=0.3, tilt=0.06, look=(0.5, 0.4))
SIT_WARM = P(SITC, eyescale=1.1, tilt=0.06)
SIT_TENSE = P(SIT_CLOCK, head=(452, 1010), eyescale=1.12, tilt=0.14)
SIT_FLINCH = P(SITC, head=(418, 996), neck=(445, 1180), look=(0.8, 0.4), eyescale=1.3, tilt=-0.12)
SIT_SMILE = P(SIT_CLOCK, eyescale=1.08, shut=0.15)
SIT_ROOM = P(SITC, look=(-0.7, -0.3), tilt=-0.06)
SIT_SELF = P(SITC, look=(0.1, 0.8), tilt=-0.1, shut=0.1)
SIT_LOOKUP = P(SIT_UP, lelb=(380, 1330), lhand=(338, 1462), relb=(522, 1262), rhand=(560, 1272))
SIT_EMPTY = P(SIT_CLOCK, eyescale=1.12, tilt=0.12)

pose_track = Track([
    (0, KNOCK, 0),
    (t_wait - 0.1, P(STAND, look=(0.6, 0.5)), 0.6),
    (t_wait + 0.5, SIT_CLOCK, 1.5),                # down on the floor, facing it: "Wait with me."
    (t_nearly - 0.2, SITC, 1.0),                   # "It's nearly midnight."
    (t_this - 0.2, SIT_CLOCK, 1.0),                # "This clock has an alarm."
    (t_every - 0.2, SIT_SOFT, 1.2),                # "Every night I've listened to it tick."
    (t_tonight - 0.2, SIT_WARM, 1.0),              # "Tonight it gets to ring."
    (t_idk - 0.2, SIT_CLOCK, 1.0),
    (t_near2 - 0.2, SIT_TENSE, 1.0),               # "Nearly."
    (RING0, SIT_FLINCH, 0.25),                     # it rings: he flinches
    (RING0 + 0.9, P(SIT_FLINCH, head=(430, 1000), tilt=-0.04), 0.9),   # and lets it ring
    (t_oh - 0.1, P(SIT_CLOCK, eyescale=1.2), 0.8),  # "Oh."
    (t_rang - 0.1, SIT_SMILE, 0.8),                # "It rang."
    (t_room - 0.3, SIT_ROOM, 1.2),                 # "Same room."
    (t_me - 0.3, SIT_SELF, 1.0),                   # "Same me."
    (t_ithought - 0.2, SITC, 1.0),
    (t_tomorrow - 0.3, SIT_WARM, 1.2),             # the line, to us
    (t_fix - 0.2, SITC, 1.0),
    (t_allright - 0.2, P(SITC, shut=0.2, tilt=0.08), 1.0),
    (t_look - 0.3, SIT_LOOKUP, 1.2),               # "Look. Somebody's celebrating."
    (BACK + 0.6, SIT_EMPTY, 1.2),                  # back down: the clock is gone; he looks at the spot
    (t_hny - 1.0, SIT_WARM, 1.0),                  # then at us: "Happy New Year. ...Wherever you are."
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (610, 1210, 1.3)
WINDOW = (830, 560, 1.5)                           # the window only: the floor (and the clock) out of shot
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_wait + 0.2, TWO, 2.6),                      # down with him: him and the clock
    (t_this - 0.3, (CLX - 60, 1330, 1.9), 2.4),    # the clock
    (t_every - 0.2, (OX + 470, 1060, 1.7), 2.6),   # him
    (t_idk - 0.3, (660, 1270, 1.55), 2.4),         # both, close, waiting
    (t_oh + 0.6, (560, 980, 1.05), 3.0),           # out wide: same room
    (t_tomorrow - 0.6, (OX + 460, 1050, 1.8), 3.0),  # close on him for the line
    (t_look - 0.2, WINDOW, 2.6),                   # up to the window: the fireworks
    (BACK, TWO, 2.8),                              # back down: the clock is gone
    (t_hny - 0.6, (OX + 465, 1040, 1.65), 3.4),    # a slow push in for "Happy New Year."
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_wait, mood_vec("drifting"), 1.5),
    (t_tonight, mood_vec("warm"), 1.2),
    (t_near2, mood_vec("unease"), 1.0),
    (RING0, mood_vec("awe"), 0.4),
    (t_rang, mood_vec("warm"), 1.2),
    (t_room, mood_vec("drifting"), 1.5),
    (t_tomorrow, mood_vec("warm"), 1.5),
    (t_look, mood_vec("awe"), 1.2),
    (BACK + 0.6, mood_vec("drifting"), 1.0),
    (t_hny - 1.0, mood_vec("warm"), 1.0),
])

NIGHT = SKY(top=(10, 14, 42), bot=(26, 30, 66), stars=0.75, clouds=0.1, cloud_v=1.0, drone=0.0)
class Env:
    def at(self, t):
        return NIGHT
env_track = Env()

SFX = [(k, "clock_tock" if i % 2 else "clock_tick", 0.065 if k < RING0 else 0.05, 0.3) for i, k in enumerate(TICKS)
       if k > 2.4 and not (RING0 - 0.05 < k < RING1 + 0.5)]
SFX.append((RING0, "ring", 0.26, 0.3, RING1 - RING0))
SFX += [(b[0], "pop_far", 0.05 if b[0] < t_look else 0.07, 0.45) for b in BURSTS]

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=82,
            under_hook=under, window_hook=window_hook, sfx=SFX, tail=DUR - t_final,
            caption_avoid=[(0, GONE, lambda t: (CLX - 80, F - 230, CLX + 170, F + 10))])
N.main("nigel_bane_ep082_turning.mp4")

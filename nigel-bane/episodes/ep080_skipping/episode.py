"""Day 80 — "skipping" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII skipping`).
The clock 2/4 (theme: waiting for it to be time). Morning. Nigel stands left of the window holding the small wind-up
alarm clock; somebody set it for tonight and he doesn't want to wait all day, so he winds the hands on. As they spin,
the window races through the day: the sun climbs, crosses, goes orange (a time-lapse window). "Tell me when to stop."
He stops himself at dusk, just before the alarm. Lead: FEAR (Nigel at stake: his day).
THE LINE: "You've probably wished whole weeks away, to get to one day. ...They were yours too."
C: "Tell me when to stop."  T (fear): will he stop before the day is gone? Only just, at dusk.
Bridge: he wound the day away to get to the ringing -> the weeks you wish away to get to one day.
R: the test (he winds and waits for you to say stop). Ending: caught ("You didn't tell me to stop. ...You wanted to
see it ring too."). Signature visual: the time-lapse window. One continuous shot.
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
OX = 80.0

t_tell, t_this, t_some, t_idw, t_so, t_on, t_look, t_morn, t_aft = (T("tell"), T("this"), T("somebody"), T("i"),
                                                                    T("so"), TE("on"), T("look"), T("morning"),
                                                                    T("afternoon"))
t_when2, t_orange, t_stop1, t_stop2, t_dark, t_skip, t_didnt, t_just = (T("tell", 2), T("orange"), T("stop", 2),
                                                                        T("stop", 3), T("dark"), T("skipped"),
                                                                        T("didn't"), T("just"))
t_youve, t_they, t_you, t_wanted, t_end = T("you've"), T("they"), T("you"), T("wanted", 2), TE("too", 2)
W0, W1 = t_on - 0.3, t_stop2 + 0.15            # he winds from "on." until the second "Stop."

# ------------------------------------------------------------------ the clock in his hands; the day it winds away
# A real clock: the second hand steps on every tick; turning the knob spins the minute hand round (the hour hand
# goes with it), 8:00 in the morning on to 17:42, just short of the alarm at 18:00.
TICKS = [2.6 + k for k in range(int(t_end + 2))]
WOUND = 9.7 * 3600 - 60.0

def wound(t):
    if t < W0:
        return 0.0
    u = min(1.0, (t - W0) / (W1 - W0))
    return WOUND * (u ** 1.15)

def clock_secs(t):
    return 8 * 3600 + ticked(t, TICKS) + wound(t)

def hours(t):
    return clock_secs(t) / 3600.0

def winding(t):
    return 1.0 if W0 < t < W1 else 0.0

def over(cr, t, pose, env):
    lh, rh = pose["lhand"], pose["rhand"]
    k = smooth((t - (t_tell - 0.3)) / 1.0)          # in his left hand at his side through the knock, then held up
    cx = lh[0] * (1 - k) + (lh[0] + rh[0]) / 2 * k
    base = (lh[1] + 70) * (1 - k) + ((lh[1] + rh[1]) / 2 + 52) * k
    h, m, sec = hands(clock_secs(t))
    draw_clock(cr, cx, base, t, scale=0.8, hour=h, minute=m, second=sec,
               alarm=6 / 12 * 2 * math.pi, tag=False, tilt=0.04 * math.sin(t * 9) * winding(t), sid=300)

def pose_hook(t, p):
    if winding(t):                               # his right hand turns the knob, a small steady twist
        p = dict(p); x, y = p["rhand"]; p["rhand"] = (x + 3.0 * math.sin(t * 14), y - 2.0 * abs(math.sin(t * 14)))
    return p

# ------------------------------------------------------------------ poses (before OX): standing, holding it
HOLD = P(STAND, lelb=(398, 1105), lhand=(418, 1178), relb=(506, 1105), rhand=(494, 1178), look=(0.05, 0.35),
         tilt=0.02, swing=0.0)
HOLD_US = P(HOLD, look=(0.0, 0.05), tilt=0.03)
HOLD_WIN = P(HOLD, head=(468, 766), look=(0.85, -0.8), tilt=0.13)
HOLD_WIN_WIDE = P(HOLD_WIN, eyescale=1.15)
HOLD_DOWN = P(HOLD, look=(0.05, 0.45), tilt=-0.06, shut=0.2)
HOLD_SOFT = P(HOLD_US, shut=0.18, tilt=0.06)

pose_track = Track([
    (0, KNOCK, 0),
    (t_tell - 0.3, HOLD_US, 1.0),                  # the clock already in his hands: "Tell me when to stop."
    (t_this - 0.2, HOLD, 1.0),                     # "This clock has an alarm on it."
    (t_idw - 0.2, HOLD_US, 1.0),                   # "I don't want to wait all day."
    (t_so - 0.2, HOLD, 0.8),                       # "So I'm winding it on."
    (t_look - 0.3, HOLD_WIN, 1.2),                 # "Look at the window."
    (t_when2 - 0.3, HOLD_US, 1.0),                 # "Tell me when."
    (t_orange - 0.4, HOLD_WIN_WIDE, 1.0),          # "It's getting orange."
    (t_stop2 + 0.2, HOLD_WIN_WIDE, 0.1),           # "Stop."
    (t_skip - 0.3, HOLD_DOWN, 1.2),                # "I skipped today."
    (t_just - 0.3, HOLD, 1.0),
    (t_youve - 0.3, HOLD_US, 1.2),                 # to us
    (t_they - 0.2, HOLD_SOFT, 1.0),
    (t_you - 0.3, HOLD_US, 1.0),                   # "You didn't tell me to stop."
    (t_wanted - 0.2, P(HOLD_US, eyescale=1.1), 1.0),
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (OX + 560, 900, 1.25)                           # him, the clock and the window
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_tell + 0.2, (OX + 470, 1000, 1.7), 2.0),       # down a touch: the clock in his hands
    (t_so - 0.3, TWO, 2.6),                            # out: him and the window
    (t_aft + 0.5, (OX + 590, 860, 1.4), 4.0),          # a slow push while the day goes
    (t_stop2 + 0.4, TWO, 2.0),
    (t_skip - 0.2, (OX + 470, 1000, 1.7), 3.0),        # in: him and the clock
    (t_youve - 0.4, (OX + 465, 860, 1.95), 3.2),       # closer for the line
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_so, mood_vec("drifting"), 1.5),
    (t_look, mood_vec("awe"), 1.5),
    (t_orange, mood_vec("unease"), 1.2),
    (t_skip, mood_vec("melancholy"), 1.5),
    (t_youve, mood_vec("lonely"), 1.5),
    (t_you, mood_vec("uncanny"), 1.5),
])

def sky_at(h):
    """The window at clock time h (hours)."""
    keys = [(8.0, (176, 196, 222), (238, 226, 214), 0.45, 0.85),
            (11.0, (130, 176, 226), (206, 224, 242), 0.8, 0.35),
            (13.5, (120, 170, 226), (200, 222, 244), 0.9, 0.22),
            (15.5, (150, 180, 214), (226, 222, 206), 0.7, 0.45),
            (16.8, (204, 150, 120), (244, 204, 160), 0.7, 0.78),
            (17.7, (96, 84, 124), (190, 136, 128), 0.25, 0.97)]
    for (h0, a0, b0, s0, y0), (h1, a1, b1, s1, y1) in zip(keys, keys[1:]):
        if h <= h1:
            u = smooth(max(0.0, (h - h0) / (h1 - h0)))
            return (tuple(a0[i] + (a1[i] - a0[i]) * u for i in range(3)), tuple(b0[i] + (b1[i] - b0[i]) * u for i in range(3)),
                    s0 + (s1 - s0) * u, y0 + (y1 - y0) * u)
    return keys[-1][1], keys[-1][2], keys[-1][3], keys[-1][4]

class Env:
    def at(self, t):
        top, bot, sun, sun_y = sky_at(hours(t))
        fast = winding(t)
        dusk = smooth((hours(t) - 17.0) / 0.7)
        return SKY(top=top, bot=bot, clouds=0.55, cloud_v=4.0 + 70.0 * fast, sun=sun, sun_y=sun_y, sun_r=28,
                   stars=0.25 * dusk if t > W1 else 0.0, drone=0.02)
env_track = Env()

SFX = [(k, "clock_tock" if i % 2 else "clock_tick", 0.035 if W0 < k < W1 else 0.06, 0.0) for i, k in enumerate(TICKS)]
x = W0
while x < W1 - 0.6:                                  # the ratchet while he winds
    SFX.append((x, "wind", 0.10, 0.0, 1.2)); x += 1.2

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=80,
            draw_hook=over, pose_hook=pose_hook, sfx=SFX, tail=0.55)
N.main("nigel_bane_ep080_skipping.mp4")

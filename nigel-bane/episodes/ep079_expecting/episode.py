"""Day 79 — "expecting" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIII expecting`).
The clock 1/4, arrival (theme: waiting for it to be time). Late afternoon. A small wind-up alarm clock with a paper tag
"for nigel" stands on the floor, ticking. Nigel crouches well back from it: "Stay back with me. ...It's going to ring."
Somebody set the alarm ("Not me."). The big hand creeps up to the little arrow; "Nearly. ...Nearly. ...Now." A long
silence; it doesn't ring. Lead: FEAR.
THE LINE: "There probably isn't going to be a bell. ...You'd have heard it by now."
C: "Stay back with me. ...It's going to ring."  T (fear, Nigel at stake): what happens when it rings? It doesn't.
Bridge: he waited all day for it to tell him something -> you're waiting to be told it's time.
R: caught ("You thought of it, just now."). Ending: flat fact. Unsettling: "Somebody set the alarm. ...Not me."
Implied lift: nobody needs to ring it; you can just start. One continuous shot.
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
OX = -40.0
CLX = 800.0                      # the clock, on the floor
def S(w, n=1):                   # "...Word": the token starts at the pause, the word near its end
    return max(T(w, n), TE(w, n) - 0.45)

t_stay, t_its, t_this, t_clock, t_tag, t_for, t_some, t_not = (S("stay"), S("it's"), S("this"), T("clock"), T("tag"),
                                                               T("for"), S("somebody"), S("not"))
t_see, t_when, t_idk, t_waited, t_n1, t_n2, t_now = (S("see"), S("when"), S("i", 2), T("i've"), S("nearly"),
                                                    S("nearly", 2), S("now"))
t_nothing, t_didnt, t_iw, t_youve, t_youth, t_there, t_youd, t_end = (S("nothing"), T("didn't"), S("i", 3), S("you've"),
                                                                     S("you"), T("there", 3), S("you'd"), TE("now", 3))
RING_AT = TE("now") + 0.1        # the big hand reaches the arrow on "Now."

# ------------------------------------------------------------------ the clock
# A real clock: the second hand steps on every tick you hear; the minute and hour hands move with it.
# The ticks are laid so one lands exactly on "Now.", when the big hand reaches 12 (4:00:00, the alarm arrow).
TICKS = sorted(RING_AT + k for k in range(-int(RING_AT) + 0, int(t_end + 2 - RING_AT)) if RING_AT + k > 0.3)
N_RING = sum(1 for k in TICKS if k <= RING_AT)

def clock_secs(t):
    return 16 * 3600 - N_RING + ticked(t, TICKS)

def under(cr, t, pose, env):
    h, m, sec = hands(clock_secs(t))
    draw_clock(cr, CLX, F, t, scale=1.0, hour=h, minute=m, second=sec, alarm=0.0, sid=300)

# ------------------------------------------------------------------ poses (before OX)
KNEEL = P(STAND, head=(470, 1120), neck=(455, 1250), hip=(400, 1390), lknee=(470, 1470), lfoot=(300, 1476),
          rknee=(500, 1466), rfoot=(330, F), lelb=(430, 1350), lhand=(480, 1440),
          relb=(530, 1350), rhand=(560, 1440), tilt=0.10, look=(0.85, 0.5), swing=0.0)
KNEEL_US = P(KNEEL, look=(0.0, 0.1), tilt=0.04)
KNEEL_POINT = P(KNEEL, relb=(575, 1330), rhand=(655, 1365), finger=1.0, look=(0.9, 0.55))
KNEEL_TENSE = P(KNEEL, head=(462, 1132), neck=(450, 1262), eyescale=1.16, look=(0.9, 0.55), tilt=0.05,
                lelb=(420, 1340), lhand=(452, 1420), relb=(512, 1338), rhand=(540, 1416))
KNEEL_WIDE = P(KNEEL_TENSE, eyescale=1.24)
KNEEL_LEAN = P(KNEEL, head=(505, 1124), neck=(470, 1255), look=(0.95, 0.5), tilt=0.16)
KNEEL_SOFT = P(KNEEL_US, shut=0.2, tilt=0.07)
KNEEL_LOW = P(KNEEL, look=(0.6, 0.65), shut=0.15, tilt=0.02)

pose_track = Track([
    (0, KNOCK, 0),
    (t_stay - 0.3, P(STAND, look=(0.6, 0.4)), 0.6),
    (t_stay + 0.3, KNEEL, 1.3),                     # down low, well back from it
    (t_this - 0.2, KNEEL_US, 1.0),                  # "This was here when I woke up."
    (t_clock - 0.4, KNEEL_POINT, 0.9),              # "A clock."
    (t_tag + 0.6, KNEEL, 1.0),
    (t_some - 0.2, KNEEL_US, 1.0),                  # "Somebody set the alarm."
    (t_not - 0.2, P(KNEEL_US, eyescale=1.12, tilt=0.0), 0.8),   # "Not me."
    (t_see - 0.3, KNEEL_POINT, 1.0),                # "See the little arrow on the front?"
    (t_idk - 0.2, KNEEL, 1.0),
    (t_waited - 0.3, KNEEL_TENSE, 1.2),             # hunched, waiting
    (t_n2 - 0.2, KNEEL_WIDE, 0.8),
    (RING_AT + 1.4, KNEEL_WIDE, 0.1),
    (t_nothing - 0.4, KNEEL_LEAN, 1.4),             # "Nothing."
    (t_iw - 0.3, KNEEL_LOW, 1.2),                   # "I waited all day for it to tell me something."
    (t_youve - 0.3, KNEEL_US, 1.2),                 # to us
    (t_youth - 0.2, P(KNEEL_US, eyescale=1.1), 1.0),   # "You thought of it, just now."
    (t_there - 0.3, KNEEL_SOFT, 1.2),
    (t_youd - 0.3, KNEEL_US, 1.0),
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (600, 1190, 1.25)
FACE = (CLX + 75, 1380, 2.6)
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_stay + 0.1, TWO, 2.4),                           # out and down with him: him, the gap, the clock
    (t_this + 0.4, (OX + 520, 1180, 1.55), 2.6),        # him
    (t_clock - 0.6, (690, 1300, 1.6), 2.4),             # across to the clock and its tag
    (t_some - 0.5, (OX + 520, 1180, 1.6), 2.4),         # him: "Somebody set the alarm."
    (t_see - 0.4, FACE, 2.6),                           # the face: the little arrow, the big hand
    (t_idk - 0.2, TWO, 2.6),
    (t_waited, (640, 1260, 1.5), 3.0),                  # in a little on both
    (t_n2 - 0.8, FACE, 2.4),                            # the face for "Now."
    (RING_AT + 1.6, (700, 1280, 1.45), 2.4),            # out: nothing happened
    (t_iw - 0.2, (OX + 520, 1180, 1.6), 2.8),           # him
    (t_youth - 0.6, (OX + 505, 1150, 1.95), 3.0),        # closer for the line
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_stay, mood_vec("unease"), 1.0),
    (t_this, mood_vec("curious"), 1.5),
    (t_some, mood_vec("uncanny"), 1.2),
    (t_waited, mood_vec("unease"), 1.5),
    (t_nothing, mood_vec("drifting"), 1.5),
    (t_iw, mood_vec("lonely"), 1.5),
    (t_youth, mood_vec("uncanny"), 1.5),
    (t_there, mood_vec("drifting"), 1.5),
])

EVE = dict(top=(196, 150, 128), bot=(236, 204, 168), clouds=0.5, cloud_v=5.0, sun=0.6, sun_y=0.78, sun_r=28)
DUSK = dict(top=(110, 96, 128), bot=(196, 150, 138), clouds=0.45, cloud_v=5.0, sun=0.2, sun_y=0.95, sun_r=28)
env_track = Track([(0, SKY(**EVE, drone=0.02), 0), (t_nothing, SKY(**DUSK, drone=0.0), 14.0)])

# its tick, the episode's close sound; it never misses one
SFX = [(k, "clock_tock" if i % 2 else "clock_tick", 0.07, 0.3) for i, k in enumerate(TICKS) if k > 2.4]

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=79,
            under_hook=under, sfx=SFX, tail=0.55,
            caption_avoid=[(0, 99, lambda t: (CLX - 90, F - 230, CLX + 170, F + 10))])
N.main("nigel_bane_ep079_expecting.mp4")

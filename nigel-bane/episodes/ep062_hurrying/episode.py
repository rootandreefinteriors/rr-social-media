"""Day 62 — "hurrying" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII II hurrying`).
Sand arc 2/3 (theme: the days you won't remember; prop: the heap of sand the flood left by the corner, now being
taken grain by grain by the draught from the gap). Lead feeling: FEAR.
THE LINE: "That's why your years go faster now. There's nothing new in them for the days to snag on."
C: "Do something you've never done. Right now. Anything." (the week's one dare; he waits through it)
T (fear): a thin trickle runs from the heap across the floor to the gap, faster whenever he keeps still and slower
when he does something new (stands on one foot; turns round slowly); he runs out of new things and it speeds up; will
any be left? A little.
Bridge: it slows down when something's new -> your years go faster because nothing new happens in them to snag on.
R: the test (he waits while you do something new). Ending: question ("When did you last do something for the first
time?"). One continuous shot.
Feel for Nigel: his deadpan, slightly desperate new things; he is scared it all goes.
"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import numpy as np
import nigel as N
from nigel import (P, SKY, Track, mood_vec, KNOCK, STAND, smooth)

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
CX = 1040
OX = 170
HX = 820

t_do, t_wait, t_see, t_water, t_theres, t_gap, t_grain = T("do"), TE("wait"), T("see"), T("water"), T("there's"), T("gap"), T("grain")
t_goes, t_still, t_watch, t_now, t_slower, t_slows = T("goes"), TE("still"), T("watch"), T("now", 2), T("slower"), T("slows")
t_ive, t_slowly, t_slower2, t_thats, t_running, t_speeding = T("i've"), TE("slowly"), T("slower", 2), T("that's"), T("running"), T("speeding")
t_little, t_when, t_end = T("little"), T("when", 3), TE("time")

# ------------------------------------------------------------------ the sand and its speed
spd_tr = Track([(0, 1.0, 0),
                (t_still, 1.9, 1.2),                  # "It goes faster when I keep still." ...Watch.
                (t_now + 0.3, 0.45, 1.6),             # on one foot: slower
                (t_slows + 1.2, 0.9, 1.5),
                (t_ive + 0.4, 0.3, 2.0),              # turning round slowly: slower again
                (t_thats, 1.3, 2.0),
                (t_running, 2.4, 3.0),                # out of new things: speeding up
                (t_little, 1.6, 2.0)])
DT = 1 / 30
_ph = np.cumsum([spd_tr.at(i * DT) * DT for i in range(int(80 / DT))])
def flow_phase(t):
    return _ph[min(len(_ph) - 1, max(0, int(t / DT)))]
heap_h = Track([(0, 60.0, 0), (t_see, 56.0, t_see), (t_running, 36.0, t_running - t_see), (t_little, 24.0, t_little - t_running)])
heap_w = Track([(0, 92.0, 0), (t_see, 88.0, t_see), (t_running, 72.0, t_running - t_see), (t_little, 56.0, t_little - t_running)])

def heap(cr, t):
    h, w = heap_h.at(t), heap_w.at(t)
    cr.move_to(HX - w, F + 1)
    cr.curve_to(HX - w * 0.55, F - h * 0.15, HX - w * 0.35, F - h, HX, F - h)
    cr.curve_to(HX + w * 0.35, F - h, HX + w * 0.55, F - h * 0.15, HX + w, F + 1)
    cr.close_path()
    cr.set_source_rgb(0.93, 0.91, 0.86); cr.fill_preserve(); N.stroke_ink(cr, 3.2, alpha=0.9)
    rr = random.Random(5)
    for _ in range(200):
        u = rr.uniform(-0.95, 0.95); v = rr.random()
        top = h * (1 - abs(u) ** 1.6)
        cr.arc(HX + u * w, F - v * top, 1.3, 0, 2 * math.pi); cr.set_source_rgba(*N.INK, 0.45); cr.fill()

def trickle(cr, t):
    x0, x1 = HX + heap_w.at(t) * 0.7, CX - 3
    ph = flow_phase(t)
    n = 34
    for i in range(n):
        u = (ph * 0.55 + i / n) % 1.0
        x = x0 + (x1 - x0) * u
        y = F - 3 - 2.5 * abs(math.sin(i * 3.7 + ph * 9))
        cr.arc(x, y, 3.4, 0, 2 * math.pi); cr.set_source_rgba(*N.INK, 0.9 * min(1, u * 6) * min(1, (1 - u) * 10))
        cr.fill()
    N.path(cr, N.sketch_pts([(x0, F - 1), (x1, F - 1)], amp=0.6, sid=33, step=24)); N.stroke_ink(cr, 2.0, alpha=0.5)

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def under(cr, t, pose, env):
    corner(cr)
    heap(cr, t)
    trickle(cr, t)

# ------------------------------------------------------------------ poses (before the OX offset)
WAIT = P(STAND, look=(0.0, 0.05), tilt=0.02, eyescale=1.06, swing=0.0)
WAIT_TILT = P(WAIT, tilt=0.12, look=(0.1, 0.0))
LOOKSAND = P(STAND, look=(0.85, 0.75), tilt=0.14, swing=0.0, head=(462, 780))
FROZEN = P(STAND, look=(0.6, 0.7), tilt=0.06, swing=0.0, eyescale=1.12,
           lelb=(412, 1098), lhand=(404, 1210), relb=(492, 1098), rhand=(500, 1210))
ONE_FOOT = P(STAND, look=(0.8, 0.7), tilt=0.10, swing=0.0, eyescale=1.08,
             lelb=(360, 1040), lhand=(270, 1060), relb=(540, 1040), rhand=(630, 1060),
             rknee=(545, 1300), rfoot=(520, F - 115))
ARMS_OUT = P(STAND, look=(0.0, 0.0), swing=0.0, lelb=(360, 1040), lhand=(270, 1060), relb=(540, 1040), rhand=(630, 1060))
TO_US = P(STAND, look=(0.0, 0.08), tilt=0.03, swing=0.0)
TO_US_WIDE = P(TO_US, eyescale=1.12)
RUNNING_OUT = P(STAND, look=(0.75, 0.7), tilt=0.12, swing=0.0, eyescale=1.14,
                lelb=(404, 1080), lhand=(380, 1150), relb=(500, 1080), rhand=(530, 1150))

pose_track = Track([
    (0, KNOCK, 0),
    (t_do - 0.3, WAIT, 0.8),
    (t_wait, WAIT_TILT, 1.4),                     # waiting through the dare, head on one side
    (t_see - 0.3, LOOKSAND, 1.0),
    (t_goes - 0.2, FROZEN, 1.0),                  # dead still: it speeds up
    (t_now - 0.4, ONE_FOOT, 1.4),                 # "Now watch." — up on one foot
    (t_slows + 1.0, P(ONE_FOOT, look=(0.0, 0.1), tilt=0.04), 1.0),
    (t_ive - 0.2, ARMS_OUT, 1.0),                 # then turns round slowly (see `turn`)
    (t_thats - 0.3, TO_US, 1.2),
    (t_running - 0.4, RUNNING_OUT, 1.0),
    (t_little - 0.3, P(RUNNING_OUT, eyescale=1.2), 0.8),
    (t_when - 0.4, TO_US_WIDE, 1.2),
])
TURN0, TURN1 = t_ive + 0.8, t_slower2 + 0.6
def turn(t, p):
    """a slow turn on the spot: the arms swing through as if seen edge-on, the eyes sweep across and back"""
    if not (TURN0 < t < TURN1 + 0.2):
        return p
    u = smooth((t - TURN0) / (TURN1 - TURN0))
    a = 2 * math.pi * u
    c = math.cos(a)
    nx = p["neck"][0]
    for k in ("lelb", "lhand", "relb", "rhand"):
        x, y = p[k]
        p[k] = (nx + (x - nx) * c, y)
    p["look"] = (math.sin(a) * 0.95, p["look"][1])
    p["tilt"] = p["tilt"] + math.sin(a) * 0.08
    return p
x_track = Track([(0, float(OX), 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_do, (OX + 470, 860, 1.85), 7.0),             # slow push in while he waits for you
    (t_see - 0.3, (800, 1240, 1.3), 2.4),           # down to the sand, him beside it
    (t_gap - 0.4, (960, 1410, 2.3), 2.4),            # in on the gap, the grains going through
    (t_goes - 0.4, (790, 1180, 1.3), 2.6),          # out wide: him and the trickle together
    (t_thats - 0.6, (OX + 460, 900, 1.85), 3.0),     # his face for the line
    (t_running - 0.4, (790, 1180, 1.3), 2.6),        # wide: it's speeding up
    (t_little - 0.6, (860, 1380, 2.0), 2.2),         # the little that's left
    (t_when - 0.6, (OX + 470, 890, 1.7), 2.4),       # back to him for the question
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_wait, mood_vec("drifting"), 1.2),
    (t_see, mood_vec("unease"), 1.2),
    (t_slower, mood_vec("curious"), 1.0),
    (t_thats, mood_vec("lonely"), 1.5),
    (t_running, mood_vec("unease"), 1.0),
    (t_when, mood_vec("melancholy"), 1.5),
])

AFT = dict(top=(140, 175, 210), bot=(215, 210, 196), clouds=0.6, cloud_v=9.0, sun=0.6, sun_y=0.5)
sky = Track([(0, SKY(**AFT, drone=0.06), 0), (t_running, SKY(**AFT, drone=0.12), 4.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=62,
            under_hook=under, pose_hook=turn,
            caption_avoid=[(0, 99, lambda t: (HX - 120, 1330, CX + 20, F + 20))])
N.main("nigel_bane_ep062_hurrying.mp4")

"""Day 61 — "sifting" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII I sifting`).
Chapter 3 opens. Sand arc 1/3, arrival (theme: the days you won't remember; prop: a small heap of sand by the
corner, left behind when the flood went down). Lead feeling: LOVE.
THE LINE: "You've lived thousands of days. You've forgotten almost all of them. ...You're standing on them anyway."
C: "Watch. Right here, under my hand." (he sits by the heap, a fistful of sand held over it, running out of the
bottom of his fist in a thin stream: an hourglass made of his hand)
T (love): will he catch the last grain, "today's", before it drops? He does, on his fingertip, and holds it up to us.
Bridge: every grain is a day; he can't tell one from the next, and all of them made the hill -> the days you forgot
are what you're standing on.
R: the turn. Ending: action + flat fact ("...You won't remember it either. ...It's still in the hill.").
Featured close sound: the hiss of the stream (none added; the room is quiet). One continuous shot.
Feel for Nigel: his care over one grain; something the flood left him.
"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import (P, SKY, Track, mood_vec, KNOCK, STAND, SIT, smooth)

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
CX = 1040
OX = 180
HX = 925                     # middle of the heap (world x)

t_watch, t_sand, t_water, t_hill, t_let, t_clock = T("watch"), T("sand"), T("water"), T("hill"), T("let"), TE("clock")
t_every, t_cant, t_go, t_lived, t_birthdays, t_standing = T("every"), T("can't"), TE("go"), T("lived"), TE("birthdays"), T("standing")
t_want, t_today1, t_nearly, t_got, t_thats, t_wont, t_still, t_end = (
    T("want"), TE("today's"), T("nearly"), T("got"), T("that's"), T("won't"), T("still"), TE("hill", 2))

# ------------------------------------------------------------------ the sand
flow_tr = Track([(0, 0.0, 0), (t_watch - 0.2, 0.0, 0.1), (t_watch + 0.4, 1.0, 0.6),
                 (t_want - 0.5, 1.0, 0.1), (t_today1, 0.35, 2.0), (t_nearly - 0.4, 0.0, 1.2)])
heap_tr = Track([(0, 62.0, 0), (t_watch, 62.0, 0.1), (t_nearly, 74.0, t_nearly - t_watch)])
LAST0, LAST1 = t_nearly + 0.2, t_got - 0.05          # the last grain: out of the fist, down onto his fingertip

def heap(cr, t):
    h = heap_tr.at(t)
    w = 112
    cr.move_to(HX - w, F + 1)
    cr.curve_to(HX - w * 0.55, F - h * 0.15, HX - w * 0.35, F - h, HX, F - h)
    cr.curve_to(HX + w * 0.35, F - h, HX + w * 0.55, F - h * 0.15, HX + w, F + 1)
    cr.close_path()
    cr.set_source_rgb(0.93, 0.91, 0.86); cr.fill_preserve(); N.stroke_ink(cr, 3.2, alpha=0.9)
    rr = random.Random(5)
    for _ in range(220):   # stipple
        u = rr.uniform(-0.95, 0.95); v = rr.random()
        top = h * (1 - abs(u) ** 1.6)
        x, y = HX + u * w, F - v * top
        cr.arc(x, y, 1.3, 0, 2 * math.pi); cr.set_source_rgba(*N.INK, 0.45); cr.fill()

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def fingertip(pose, ln=34):
    (x, y), (ex, ey) = pose["lhand"], pose["lelb"]
    dx, dy = x - ex, y - ey
    L = math.hypot(dx, dy) + 1e-6
    return x + dx / L * ln, y + dy / L * ln

def under(cr, t, pose, env):
    corner(cr)
    heap(cr, t)

def grain(cr, x, y, r=5.0):
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgb(0.80, 0.74, 0.60); cr.fill_preserve(); N.stroke_ink(cr, 1.4)

def over(cr, t, pose, env):
    fx, fy = pose["rhand"]
    y0, y1 = fy + 26, F - heap_tr.at(t) + 4
    a = flow_tr.at(t)
    if a > 0.01:
        n = int(26 * a) + 2
        for i in range(n):   # the stream: grains falling out of the bottom of his fist
            ph = (t * 1.7 + i / n) % 1.0
            y = y0 + (y1 - y0) * ph * ph
            x = fx + 2 + math.sin(i * 7.1 + t * 3) * 1.4
            cr.arc(x, y, 2.3, 0, 2 * math.pi); cr.set_source_rgba(*N.INK, 0.85 * min(1, a * 1.5)); cr.fill()
        cr.move_to(fx + 2, y0); cr.line_to(fx + 2, y1)
        cr.set_source_rgba(*N.INK, 0.35 * a); cr.set_line_width(1.8); cr.stroke()
    # his left forefinger, out under the fist once he means to catch the last one
    fin = smooth((t - t_want) / 0.8)
    if fin > 0.01:
        (x, y) = pose["lhand"]; tx, ty = fingertip(pose, 34 * fin)
        cr.move_to(x, y); cr.line_to(tx, ty); N.stroke_ink(cr, 7)
    if LAST0 - 0.3 < t:
        tx, ty = fingertip(pose)
        if t < LAST0:
            grain(cr, fx + 2, y0 - 4)
        elif t < LAST1:
            u = smooth((t - LAST0) / (LAST1 - LAST0))
            grain(cr, fx + 2 + (tx - fx - 2) * u, y0 + (ty - 5 - y0) * u)
        else:
            grain(cr, tx, ty - 5)

# ------------------------------------------------------------------ poses (before the OX offset)
SIT_HOLD = P(SIT, head=(436, 1004), tilt=0.22, look=(0.8, 0.55), relb=(620, 1168), rhand=(HX - OX - 2, 1195), fist=1.0,
             lelb=(505, 1305), lhand=(548, 1292))
SIT_HOLD_US = P(SIT_HOLD, look=(0.05, 0.08), tilt=0.06)
SIT_HOLD_FOND = P(SIT_HOLD, look=(0.75, 0.35), tilt=0.18, eyescale=1.06)
CATCH = P(SIT_HOLD, lelb=(640, 1312), lhand=(HX - OX - 30, 1300), look=(0.85, 0.7), tilt=0.26, eyescale=1.1)
SHOW = P(SIT_HOLD, fist=0.0, relb=(525, 1322), rhand=(566, 1286), lelb=(610, 1150), lhand=(706, 1066),
         look=(0.15, -0.05), tilt=0.05, eyescale=1.08)
SHOW_FOND = P(SHOW, look=(0.55, -0.35), tilt=0.12)

pose_track = Track([
    (0, KNOCK, 0),
    (t_watch - 0.7, SIT_HOLD, 1.3),                 # straight down beside the heap, fist out over it
    (t_sand - 0.2, SIT_HOLD_US, 0.9),
    (t_hill, SIT_HOLD, 0.9),
    (t_every - 0.3, SIT_HOLD_FOND, 1.2),
    (t_lived - 0.4, SIT_HOLD_US, 1.2),
    (t_standing - 0.3, SIT_HOLD_FOND, 1.2),
    (t_want - 0.3, CATCH, 1.2),
    (t_got + 0.6, P(CATCH, eyescale=1.2), 0.5),
    (t_thats - 0.9, SHOW, 1.4),                     # up to the glass: "That's today."
    (t_wont, P(SHOW, look=(0.0, 0.0)), 0.8),
    (t_still - 0.5, SHOW_FOND, 1.2),
])
x_track = Track([(0, float(OX), 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_watch - 0.4, (790, 1240, 1.3), 1.8),          # down with him: sitting, the fist over the heap
    (t_sand - 0.2, (900, 1330, 2.0), 2.4),           # in on the stream
    (t_hill - 0.4, (840, 1190, 1.15), 2.4),          # out: the little hill, by the corner
    (t_every - 0.4, (905, 1310, 2.3), 3.0),          # in on the stream: every grain is a day
    (t_lived - 0.6, (700, 1080, 1.8), 3.0),          # his face for the line
    (t_standing - 0.6, (780, 1220, 1.35), 3.4),      # out: the hill he's sitting by
    (t_want - 0.3, (895, 1275, 2.2), 2.6),           # in on the fist and the finger
    (t_thats - 0.9, (760, 1060, 1.85), 1.8),          # up with the grain to the glass
    (t_still - 0.6, (830, 1220, 1.3), 3.0),          # out: the hill
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_watch, mood_vec("drifting"), 1.2),
    (t_every, mood_vec("warm"), 1.5),
    (t_lived, mood_vec("melancholy"), 1.5),
    (t_want, mood_vec("curious"), 1.0),
    (t_got, mood_vec("awe"), 0.8),
    (t_wont, mood_vec("warm"), 1.5),
])

MORN = dict(top=(150, 190, 225), bot=(225, 220, 200), clouds=0.4, cloud_v=4.0, sun=0.9, sun_y=0.35)
sky = Track([(0, SKY(**MORN, drone=0.05), 0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=61,
            draw_hook=over, under_hook=under,
            caption_avoid=[(0, 99, lambda t: (HX - 140, 1150, HX + 140, F + 20))])
N.main("nigel_bane_ep061_sifting.mp4")

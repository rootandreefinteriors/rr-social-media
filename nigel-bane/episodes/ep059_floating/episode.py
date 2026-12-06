"""Day 59 — "floating" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIII floating`).
Water arc 2/3, the lost-hope day (theme: the thing you won't ask for help with; prop: the flood water coming in
through the hairline gap in the corner). Lead feeling: FEAR for him / LOVE from the viewer.
THE LINE: "The day you stopped trying for something, it probably didn't feel like losing. It felt like this. Like
lying back."
C: "Lie back. Let your arms go." (he lies back onto the water as he says it)
T (fear, Nigel at stake): the water is climbing the tally on the left wall (his days, one mark each); the lower rows
are already under; will it cover the top row, his first days? It stops just below the tops.
Bridge: the water holds him up the moment he stops fighting it -> the thing you stopped trying for didn't feel like
losing, it felt like lying back.
R: the question ("What did you stop trying for?", real silence). Ending: flip ("Okay. You can sit up. ...I'm going to
stay like this a bit."). One whispered stretch (the question). One continuous shot.
Feel for Nigel: he has given up, flat and calm, and that calm is the unsettling part; the viewer wants him to get up.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import (P, SKY, Track, mood_vec, KNOCK, STAND, smooth)

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
CX = 1040          # the corner (same as D57-58); the gap is at its foot
OX = 120

t_lie, t_go, t_like, t_chest, t_corner, t_held = T("lie"), TE("go"), T("like"), T("chest"), T("corner"), T("held")
t_so, t_holds, t_easy, t_those, t_days, t_one = T("so"), T("holds"), T("easy"), T("those"), TE("days"), T("one")
t_water2, t_there, t_one2, t_theday = T("water's", 2), T("there", 2), TE("one", 2), T("the", 6)
t_lying, t_what, t_for2, t_nearly, t_first, t_stopped = T("lying"), T("what"), TE("for", 4), T("nearly"), T("first"), TE("stopped", 2)
t_okay, t_sit, t_im, t_end = T("okay"), T("sit"), T("i'm"), TE("bit")

# ------------------------------------------------------------------ the water level (world y of the surface)
WL0 = 1062
wl_tr = Track([(0, WL0, 0),
               (t_water2 - 0.5, WL0 - 8, 2.0),
               (t_there - 0.2, 1004, 2.2),          # "There goes another one." the diagonals of the top row go under
               (t_nearly - 1.2, 986, 3.0),          # "It's nearly at the top ones."
               (t_first, 978, 2.0),
               (t_stopped - 0.6, 975, 0.8)])        # it stops just below the tops of the first marks
float_tr = Track([(0, 0.0, 0), (t_lie - 0.1, 0.0, 0.1), (t_lie + 0.2, 1.0, 2.4)])

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def surface_pts(t, y, x0=-1800, x1=CX):
    pts, x = [], x0
    while x <= x1:
        pts.append((x, y + math.sin(x * 0.016 + t * 1.6) * 2.4 + math.sin(x * 0.037 - t * 1.1) * 1.3))
        x += 14
    return pts

def under(cr, t, pose, env):
    corner(cr)

def water(cr, t, pose, env):
    """drawn over him and the wall: a grey-blue body of water, deep enough that what's under it goes faint."""
    y = wl_tr.at(t)
    top = surface_pts(t, y)
    cr.move_to(*top[0])
    for p in top[1:]:
        cr.line_to(*p)
    cr.line_to(CX, F + 3); cr.line_to(-1800, F + 3); cr.close_path()
    cr.set_source_rgba(0.80, 0.84, 0.88, 0.62); cr.fill()
    cr.move_to(*top[0])
    for p in top[1:]:
        cr.line_to(*p)
    cr.line_to(CX, F + 3); cr.line_to(-1800, F + 3); cr.close_path()
    cr.set_source_rgba(0.42, 0.52, 0.66, 0.16); cr.fill()
    N.path(cr, top); N.stroke_ink(cr, 3.2, alpha=0.8)
    N.path(cr, [(x, yy + 10) for x, yy in top[::2]]); cr.set_source_rgba(0.42, 0.52, 0.66, 0.35)
    cr.set_line_width(1.6); cr.stroke()
    # a thin stream still coming in at the gap, under the surface
    for k in range(4):
        ph = (t * 1.1 + k * 0.29) % 1.0
        cr.move_to(CX - 4, F - 20 - k * 9)
        cr.curve_to(CX - 30 - 60 * ph, F - 30 - k * 9, CX - 60 - 90 * ph, F - 10 - k * 6, CX - 80 - 120 * ph, F - 6)
        cr.set_source_rgba(0.30, 0.38, 0.50, 0.25 * (1 - ph)); cr.set_line_width(1.6); cr.stroke()
    # rings round him where he lies on the surface
    fw = float_tr.at(t)
    if fw > 0.5:
        for k in range(2):
            ph = (t * 0.35 + k * 0.5) % 1.0
            cx = pose["hip"][0] - 60
            cr.save(); cr.translate(cx, y + 2); cr.scale(1.0, 0.12)
            cr.arc(0, 0, 230 + 260 * ph, math.pi * 1.02, math.pi * 1.98); cr.restore()
            cr.set_source_rgba(*N.INK, 0.22 * (1 - ph) * fw); cr.set_line_width(1.6); cr.stroke()

# ------------------------------------------------------------------ poses (before the OX offset)
IN_WATER = P(STAND, look=(0.0, 0.05), swing=0.0)
LEAN = P(STAND, head=(420, 860), neck=(452, 1010), hip=(500, 1180), lelb=(400, 1060), lhand=(330, 1020),
         relb=(560, 1060), rhand=(640, 1030), tilt=-0.5, look=(0.2, -0.4), swing=0.0)
# lying on the surface (WL0), head to the left, face to us; body and legs just under
FLOAT = P(STAND, head=(352, WL0 - 128), neck=(520, WL0 - 58), hip=(722, WL0 + 4),
          lelb=(598, WL0 + 6), lhand=(668, WL0 + 16), relb=(590, WL0 - 12), rhand=(662, WL0 - 2),
          lknee=(802, WL0 + 10), lfoot=(876, WL0 + 16), rknee=(808, WL0 + 2), rfoot=(882, WL0 + 8),
          tilt=-math.pi / 2 + 0.08, look=(0.0, -0.9), swing=0.0)
FLOAT_US = P(FLOAT, look=(0.85, -0.15), tilt=-math.pi / 2 + 0.16)       # eyes come round to us
FLOAT_WALL = P(FLOAT, look=(-0.2, -0.95), tilt=-math.pi / 2 + 0.02)    # eyes toward the wall behind his head
FLOAT_FLAT = P(FLOAT, look=(0.0, -0.75), eyescale=0.94, shut=0.35)

pose_track = Track([
    (0, KNOCK, 0),
    (t_lie - 0.5, IN_WATER, 0.5),
    (t_lie - 0.1, LEAN, 1.1),
    (t_lie + 1.0, FLOAT, 1.6),
    (t_like - 0.2, FLOAT_US, 1.0),
    (t_corner, FLOAT, 1.2),
    (t_easy - 0.5, FLOAT_US, 1.2),
    (t_those - 0.3, FLOAT_WALL, 1.4),
    (t_theday - 0.6, FLOAT_FLAT, 1.6),
    (t_what - 0.4, FLOAT_US, 1.2),
    (t_nearly - 0.6, FLOAT_WALL, 1.2),
    (t_stopped + 0.4, FLOAT_FLAT, 1.6),
    (t_okay - 0.2, FLOAT_US, 1.2),
    (t_im + 0.4, P(FLOAT_US, shut=0.4), 1.6),
])

def ride(t, p):
    """once he's lying back he rides the surface: up with the water, and a slow bob"""
    fw = float_tr.at(t)
    dy = (wl_tr.at(t) - WL0) + math.sin(t * 1.3) * 3.5 + math.sin(t * 0.7 + 1) * 2.0
    for k in ("head", "neck", "hip", "lelb", "lhand", "relb", "rhand", "lknee", "lfoot", "rknee", "rfoot"):
        x, y = p[k]
        p[k] = (x, y + dy * fw)
    return p

x_track = Track([(0, float(OX), 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_lie, (640, 1010, 1.05), 3.0),                 # out: all of him going back onto the water
    (t_corner - 0.8, (760, 1080, 1.15), 2.6),        # drift right a little: the corner, where it comes in
    (t_so - 0.3, (560, 1010, 1.35), 3.4),            # in on him floating
    (t_those - 0.4, (300, 1010, 1.75), 3.4),         # pan left to the tally on the wall
    (t_theday - 0.8, (OX + 400, 970, 2.1), 4.0),     # back to his face for the line
    (t_what - 0.5, (OX + 400, 965, 2.4), 2.6),       # closer for the whisper
    (t_nearly - 1.4, (270, 1000, 2.0), 3.6),         # the top row: his first days
    (t_okay - 0.6, (560, 1010, 1.05), 4.0),          # out wide: he stays lying there
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_lie, mood_vec("drifting"), 1.5),
    (t_those, mood_vec("melancholy"), 1.5),
    (t_theday, mood_vec("lonely"), 2.0),
    (t_nearly, mood_vec("unease"), 1.0),
    (t_stopped, mood_vec("drifting"), 2.0),
])

GREY = dict(top=(92, 98, 112), bot=(128, 132, 144), clouds=0.95, cloud_v=5.0, sun=0.0)
sky = Track([(0, SKY(**GREY, rain=0.7, drone=0.08), 0), (t_theday, SKY(**GREY, rain=0.6, drone=0.05), 6.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=59,
            draw_hook=water, under_hook=under, pose_hook=ride)
N.main("nigel_bane_ep059_floating.mp4")

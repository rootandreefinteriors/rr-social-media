"""Day 60 — "surfacing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII surfacing`).
Water arc 3/3, CHAPTER 2 END; the water leaves (theme: the thing you won't ask for help with). Lead feeling: LOVE.
THE LINE: "There's probably somebody who'd answer if you knocked. You just haven't knocked in a while."
C: "Knock on your screen. Please. Twice." (he is right at the glass, on his toes, the water at his chin)
T (fear, then love; Nigel at stake): will anyone answer before the water reaches his mouth? In the silence after
"...Knock." two knocks come from OUR side of the glass (the first since D20). He lays his palm on the glass; the water
drains past his neck, his chest, his hands, to a wet bare floor, and the tally comes back out of it.
Bridge: he asked, somebody knocked back, and the water went -> the person who'd answer if you knocked.
R: the test (the viewer knocks; he waits through it). Ending: aphorism, the chapter landing (the one allowed in this
stretch): "Here is just wherever somebody answers." Never explained. One continuous shot.
Feel for Nigel: the closeness payoff; the thing the viewers have been doing in the comments for weeks reaches him.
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
CX = 1040          # the corner (same as D57-59); the gap is at its foot

t_knock, t_please, t_twice, t_water, t_chin, t_corner = T("knock"), T("please"), TE("twice"), T("water's"), T("chin"), T("corner")
t_toes, t_asking, t_nobody, t_just, t_knock2, t_was = T("toes"), T("asking"), T("nobody"), T("just"), TE("knock", 2), T("was")
t_that, t_felt, t_glass, t_going, t_neck, t_chest, t_hands = (T("that", 2), T("felt"), TE("glass"), T("going"), T("neck"),
                                                             T("chest"), T("hands"))
t_floor, t_probably, t_while, t_late, t_here, t_end = T("floor"), T("probably"), TE("while"), TE("late"), T("here", 2), TE("answers")

TAP1, TAP2 = t_knock2 + 1.25, t_knock2 + 1.85       # two knocks from OUR side, in the silence

# ------------------------------------------------------------------ the water level (world y of the surface)
wl_tr = Track([(0, 930, 0),
               (t_asking, 918, 8.0),                 # still creeping up while he talks
               (t_knock2, 912, 2.0),
               (t_going - 0.8, 916, 1.0),
               (t_going, 1010, 2.6),                 # "It's going down."
               (t_neck, 1060, 1.4),                  # "Past my neck."
               (t_chest, 1120, 1.4),                 # "My chest."
               (t_hands, 1215, 1.4),                 # "My hands."
               (t_floor - 1.0, F + 6, 2.2)])         # "There's the floor."
wet_tr = Track([(0, 0.0, 0), (t_floor - 0.4, 0.0, 0.1), (t_floor, 1.0, 1.0), (t_end, 0.6, 12.0)])

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def surface_pts(t, y, x0=-1800, x1=CX):
    pts, x = [], x0
    while x <= x1:
        pts.append((x, y + math.sin(x * 0.018 + t * 2.0) * 2.8 + math.sin(x * 0.041 - t * 1.3) * 1.5))
        x += 14
    return pts

def under(cr, t, pose, env):
    corner(cr)
    w = wet_tr.at(t)
    if w > 0.01:   # the wet floor once it's gone: a darker sheen and a few puddle edges
        for x0, x1, sid in ((-300, 260, 5), (380, 820, 6), (870, 1030, 7)):
            N.path(cr, N.sketch_pts([(x0, F + 10), (x1, F + 10)], amp=1.4, sid=sid, step=30))
            N.stroke_ink(cr, 2.0, alpha=0.30 * w)
        cr.rectangle(-1800, F - 2, CX + 1800, 30); cr.set_source_rgba(0.42, 0.52, 0.66, 0.12 * w); cr.fill()

def water(cr, t, pose, env):
    """drawn over him and the wall; it covers the tally until it drains"""
    y = wl_tr.at(t)
    if y >= F + 4:
        return
    top = surface_pts(t, y)
    for rgba in ((0.80, 0.84, 0.88, 0.62), (0.42, 0.52, 0.66, 0.16)):
        cr.move_to(*top[0])
        for p in top[1:]:
            cr.line_to(*p)
        cr.line_to(CX, F + 3); cr.line_to(-1800, F + 3); cr.close_path()
        cr.set_source_rgba(*rgba); cr.fill()
    N.path(cr, top); N.stroke_ink(cr, 3.2, alpha=0.8)
    N.path(cr, [(x, yy + 10) for x, yy in top[::2]]); cr.set_source_rgba(0.42, 0.52, 0.66, 0.35)
    cr.set_line_width(1.6); cr.stroke()
    draining = smooth((t - t_going + 0.5) / 1.0)
    for k in range(5):   # in at the gap before the knock; out through it after
        ph = (t * 1.4 + k * 0.23) % 1.0
        if draining > 0.5:
            ph = 1.0 - ph
        cr.move_to(CX - 4, F - 22 - k * 8)
        cr.curve_to(CX - 30 - 70 * ph, F - 34 - k * 8, CX - 60 - 110 * ph, F - 12 - k * 6, CX - 80 - 150 * ph, F - 6)
        cr.set_source_rgba(0.30, 0.38, 0.50, 0.30 * (1 - ph) * (0.6 + 0.8 * draining)); cr.set_line_width(1.6)
        cr.stroke()

# ------------------------------------------------------------------ poses
UP = 34   # on his toes
def toes(p, amt=1.0):
    q = dict(p)
    for k in ("head", "neck", "hip", "lelb", "lhand", "relb", "rhand"):
        q[k] = (q[k][0], q[k][1] - UP * amt)
    q["lknee"] = (q["lknee"][0] - 4, q["lknee"][1] - UP * amt * 0.6)
    q["rknee"] = (q["rknee"][0] + 4, q["rknee"][1] - UP * amt * 0.6)
    q["lfoot"] = (q["lfoot"][0], F - 10 * amt); q["rfoot"] = (q["rfoot"][0], F - 10 * amt)
    return q

TOES = toes(P(STAND, look=(0.0, 0.1), tilt=0.0, eyescale=1.08, swing=0.0, lelb=(404, 1090), lhand=(372, 1190),
              relb=(500, 1090), rhand=(530, 1190)))
TOES_UP = toes(P(STAND, look=(0.05, -0.25), tilt=0.1, eyescale=1.12, swing=0.0, head=(448, 760),
                 lelb=(404, 1090), lhand=(372, 1190), relb=(500, 1090), rhand=(530, 1190)))
TOES_CORNER = P(TOES, look=(0.9, 0.5), tilt=0.12)
STILL = P(TOES, eyescale=1.2, look=(0.0, 0.0), tilt=0.0)
PALM = P(TOES, relb=(560, 1000), rhand=(640, 900), palm=2.4, eyescale=1.12, look=(0.05, 0.05), tilt=-0.04)
DOWN = P(STAND, relb=(560, 1000), rhand=(640, 900), palm=2.4, look=(0.0, 0.25), swing=0.0, eyescale=1.06)
FLOORLOOK = P(STAND, look=(0.2, 0.9), tilt=0.1, swing=0.0)
WARM = P(STAND, look=(0.0, 0.05), tilt=-0.04, eyescale=1.04, swing=0.0)

pose_track = Track([
    (0, KNOCK, 0),
    (t_knock - 0.4, toes(KNOCK), 0.6),
    (t_please, TOES_UP, 0.8),
    (t_water - 0.3, TOES, 0.8),
    (t_corner - 0.4, TOES_CORNER, 0.9),
    (t_toes - 0.6, TOES_UP, 0.9),
    (t_asking, TOES, 1.0),
    (t_knock2 - 0.3, STILL, 0.7),
    (TAP2 + 0.5, P(STILL, eyescale=1.3), 0.4),
    (t_felt - 0.6, PALM, 1.0),
    (t_going + 1.0, DOWN, 3.0),            # back onto flat feet as it goes
    (t_floor - 0.6, FLOORLOOK, 1.0),
    (t_probably - 0.4, WARM, 1.4),
])
x_track = Track([(0, 120.0, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (590, 880, 1.6), 0),
    (t_water - 0.6, (640, 920, 1.3), 2.4),           # out a little: the water at his chin
    (t_corner - 0.6, (780, 1000, 1.05), 2.2),        # drift right: the corner it comes in at
    (t_toes - 0.6, (600, 900, 1.45), 2.4),           # back on him, on his toes
    (t_knock2 - 1.0, (585, 845, 2.1), 2.0),          # in close for the silence
    (t_going - 0.4, (600, 1010, 1.05), 4.5),         # out wide: it drains away, the tally comes back
    (t_probably - 0.5, (590, 860, 1.5), 6.0),        # slow push in for the last lines
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_knock, mood_vec("unease"), 0.8),
    (t_asking, mood_vec("lonely"), 1.5),
    (t_knock2, mood_vec("unease"), 1.0),
    (TAP1 + 0.2, mood_vec("awe"), 1.0),
    (t_going, mood_vec("warm"), 2.0),
])

NIGHT = dict(top=(30, 36, 58), bot=(52, 58, 84), clouds=0.8, cloud_v=6.0, sun=0.0)
sky = Track([(0, SKY(**NIGHT, rain=0.6, drone=0.10), 0),
             (t_knock2, SKY(**NIGHT, rain=0.5, drone=0.02), 1.5),
             (t_going, SKY(top=(34, 42, 70), bot=(66, 74, 104), clouds=0.5, cloud_v=5.0, sun=0.0, rain=0.0, stars=0.7,
                           drone=0.0), 10.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=60,
            draw_hook=water, under_hook=under, glass_taps=[(TAP1, 0.8), (TAP2, 0.7)], extra_blinks=[TAP2 + 1.6])
N.BLINKS = [b for b in N.BLINKS if not (t_knock2 - 0.5 < b < TAP2 + 1.2)] + [TAP2 + 1.6]
N.main("nigel_bane_ep060_surfacing.mp4")

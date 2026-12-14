"""Day 66 — "sealing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII I sealing`).
DREAD DAY (Chapter 3's first). Bricks arc 3/5, he loses hope (theme: the life you live without deciding; prop: the wall
he builds in his sleep between him and the glass, now over his head except one brick-sized slot at his eyes).
Lead feeling: FEAR.
THE LINE: "Most walls aren't built by anybody. Just a lot of normal days, one on top of the other."
C: "Look at me. ...While you still can." (his eyes are in the slot; his knock came over the top of the wall)
T (fear, Nigel at stake): will he put the last brick in? He does; his eyes are gone.
Bridge: none of the bricks felt like a wall; each was just the next one -> the normal days, one on another.
Unsettling: his calm ("I'm doing it awake now. It's easier."); the slot closing on his eyes. Lift: none; hope returns
on D67 (the lost-hope day is never the arc's last).
R: the turn. Ending: action (the last brick slides in; "...There."). One continuous shot.
"""
import os
import sys
import math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth
import bricks as B

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y

t_look, t_wall, t_over, t_theres, t_built, t_doing, t_easier = (T("look"), T("wall"), T("over"), T("there's"),
                                                                T("built"), T("doing"), TE("easier"))
t_none, t_each, t_normal, t_most, t_just, t_one_top = T("none"), T("each"), T("normal"), T("most"), T("just", 2), T("top")
t_can, t_see, t_just3, t_there3 = T("can", 2), T("see"), T("just", 3), T("there", 2)

SLOT_ROW = 15                                       # spans y 774..818
SLOT_COL = B.col_at(SLOT_ROW, 452)
sx, sy, sw, sh = B.brick_rect(SLOT_ROW, SLOT_COL)
OX = sx + sw / 2 - 452                              # stand him so his eyes sit in the slot
ROWS = 21                                           # wall top at y 554: over his head
EYE_Y = sy + sh / 2

SLIDE0, SLIDE1 = t_there3 - 0.9, t_there3 + 0.5     # the last brick comes up into the gap, over his eyes

# the gap: three rows round his eyes, about three bricks wide, so his whole face reads through it
HX = OX + 452
GAP = [(r, c) for r in (14, 15, 16) for c in range(B.ncols())
       if abs(B.brick_rect(r, c)[0] + B.BW / 2 - HX) < 150]
LAST = min([g for g in GAP if g[0] == SLOT_ROW], key=lambda g: abs(B.brick_rect(*g)[0] + B.BW / 2 - HX))
rest = sorted([g for g in GAP if g != LAST], key=lambda g: (g[0], -abs(B.brick_rect(*g)[0] + B.BW / 2 - HX)))
PLACE_T = {}
p0, p1 = t_each - 0.3, SLIDE0 - 2.5
for k, g in enumerate(rest):                        # he fills it in from the bottom, edges first
    PLACE_T[g] = p0 + (p1 - p0) * k / max(1, len(rest) - 1)
PLACE_T[LAST] = SLIDE0
SLIDE = 0.7

def over(cr, t, pose, env):
    holes = [g for g in GAP if t < PLACE_T[g] + (SLIDE if g != LAST else SLIDE1 - SLIDE0)]
    B.draw_wall(cr, ROWS, missing=holes)
    for g in holes:                                 # a brick coming up into its place from his side
        t0 = PLACE_T[g]; d = SLIDE if g != LAST else SLIDE1 - SLIDE0
        if t > t0:
            u = smooth((t - t0) / d)
            x, y, w, h = B.brick_rect(*g)
            cr.save(); cr.rectangle(x, y, w, h); cr.clip()
            B.draw_brick(cr, x, y + h * (1 - u) * 1.05, w, h, sid=g[0] * 1000 + g[1])
            cr.restore()
    # the last brick, held up over the wall top earlier ("I'm doing it awake now")
    lift = smooth((t - (t_doing - 0.6)) / 0.9) * (1 - smooth((t - (t_none - 0.6)) / 0.9))
    if lift > 0.01:
        (ax, ay), (bx, by) = pose["lhand"], pose["rhand"]
        cx, cy = (ax + bx) / 2 + OX, (ay + by) / 2
        if cy < F - ROWS * B.BH:
            B.draw_brick(cr, cx - sw / 2, cy - sh - 4, sw, sh, sid=4242)

# poses (before the OX offset)
FACE = P(STAND, head=(452, 790), neck=(452, 955), look=(0.0, 0.0), swing=0.0, tilt=0.0)
KNOCK_TOP = P(FACE, relb=(600, 720), rhand=(610, 520), fist=1.0, look=(0.0, 0.02))
FLAT = P(FACE, shut=0.3, eyescale=0.95)
SIDE = P(FACE, look=(0.6, 0.0), shut=0.2)
LIFT = P(FLAT, lelb=(370, 700), lhand=(410, 530), relb=(530, 700), rhand=(495, 530), look=(0.1, -0.6), shut=0.15)
CLOSE = P(FLAT, shut=0.2, eyescale=1.05)
PLACE = P(FLAT, lelb=(390, 900), lhand=(420, 830), relb=(510, 900), rhand=(485, 830), shut=0.1, eyescale=1.08)

pose_track = Track([
    (0, KNOCK_TOP, 0),
    (t_look - 0.8, FACE, 0.9),              # his eyes in the slot
    (t_wall, SIDE, 1.2),
    (t_theres, FLAT, 1.2),
    (t_doing - 0.8, LIFT, 1.0),             # "I'm doing it awake now." the last brick over the top
    (t_none - 0.6, FLAT, 1.2),
    (t_most - 0.4, CLOSE, 1.6),
    (t_can - 0.5, P(CLOSE, shut=0.0, eyescale=1.12), 1.2),   # "I can still see you."
    (SLIDE0 - 0.5, PLACE, 0.6),
])
x_track = Track([(0, float(OX), 0)])
N.INTRO_KNOCKS = [0.55, 0.9, 1.25]

cam_track = Track([
    (0, (OX + 500, 720, 1.5), 0),
    (t_look - 0.4, (OX + 452, EYE_Y - 20, 1.6), 2.0),     # the gap, his face
    (t_wall - 0.2, (560, 860, 1.0), 3.2),                 # out wide: the wall nearly to the ceiling
    (t_doing - 1.0, (OX + 470, 640, 1.6), 2.4),           # the last brick, held up
    (t_none - 0.4, (OX + 452, EYE_Y - 10, 1.45), 3.0),   # him filling in the gap
    (t_most - 0.6, (OX + 452, EYE_Y, 1.75), 9.0),         # a slow push for the line
    (t_can - 0.4, (OX + 452, EYE_Y, 2.05), 4.0),
    (t_there3 + 0.8, (OX + 452, EYE_Y + 20, 1.8), 3.0),   # hold on the closed wall
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_look, mood_vec("melancholy"), 1.5),
    (t_doing, mood_vec("drifting"), 1.5),
    (t_most, mood_vec("lonely"), 2.0),
    (t_can, mood_vec("unease"), 1.5),
])

GREY = dict(top=(170, 172, 176), bot=(200, 200, 204), clouds=0.3, cloud_v=2.0, sun=0.0)
sky = Track([(0, SKY(**GREY, drone=0.06), 0), (t_most, SKY(**GREY, drone=0.03), 6.0),
             (SLIDE1, SKY(top=(120, 120, 126), bot=(150, 150, 156), clouds=0.2, cloud_v=1.0, sun=0.0, drone=0.0), 2.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=66,
            draw_hook=over, sfx=[(PLACE_T[g] + 0.2, "scritch", 0.22) for g in rest] + [(SLIDE0 + 0.2, "scritch", 0.35), (SLIDE1 - 0.1, "knock_far", 0.22)],
            caption_avoid=[(0, 99, lambda t: (HX - 180, 700, HX + 180, 880))])
N.main("nigel_bane_ep066_sealing.mp4")

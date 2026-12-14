"""Day 67 — "crumbling" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII II crumbling`).
Bricks arc, the end: the wall comes down (redone 2026-12-14 after the owner's notes; the old D67 was dropped).
Picks up exactly where D66 ended: the wall is whole, he is behind it, nothing of him shows.
ONE THOUGHT: walls between people go up one normal week at a time; one brick out is enough to see each other again.
THE LINE: "There's probably someone you've got a wall like this with. Nobody built it on purpose. You just stopped
calling, one normal week at a time."
Open: three knocks from behind the wall; the third knocks one brick out toward us; "Hello? ...Is anyone out there?"
comes through the hole; "...Oh. ...There you are."
C: "Count them with me." He pushes the bricks round his face out on the counts; by "Two" both eyes show, by "Five"
his whole face. The top is stuck; "Come on." — the wall comes down toward us and is gone.
Ending: "Who's on the other side of yours?" One continuous shot.
"""
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, STAND, smooth
import bricks as B

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y

t_oh, t_count, t_one, t_two, t_built, t_three, t_out = T("oh"), T("count"), T("one"), T("two"), T("built"), T("three"), T("out", 2)
t_theres, t_four, t_five, t_stuck, t_come, t_come_e, t_whos = (T("there's"), T("four"), T("five"), TE("stuck"), T("come"),
                                                               TE("on", 2), T("who's"))

SLOT_ROW = 15
c0 = B.col_at(SLOT_ROW, 452)
sx, sy, sw, sh = B.brick_rect(SLOT_ROW, c0)
OX = sx + sw / 2 - 452
HX = OX + 452
ROWS = 21
EYE_Y = sy + sh / 2

def near(row, k):
    cells = sorted(range(B.ncols()), key=lambda c: abs(B.brick_rect(row, c)[0] + B.BW / 2 - HX))
    return [(row, c) for c in cells[:k]]

POP = 1.30                                              # the third knock knocks the first brick out
def band(row, half=150):
    return [(row, c) for c in range(B.ncols()) if abs(B.brick_rect(row, c)[0] + B.BW / 2 - HX) < half]
FIRST = (SLOT_ROW, c0)
GROUPS = [[FIRST]] + [g for g in ([x for x in band(SLOT_ROW) if x != FIRST], band(16), band(14), band(17, 130),
                                  band(13, 110))]
STEP_T = [POP, t_one - 0.45, t_two - 0.45, t_three - 0.45, t_four - 0.45, t_five - 0.45]
OUT, OUT_T = [], []
for g, tp in zip(GROUPS, STEP_T):
    for k, cell in enumerate(sorted(g, key=lambda c: c[1])):
        OUT.append(cell); OUT_T.append(tp + 0.08 * k)
FALL = 1.1
COLLAPSE = t_come_e + 0.2
rr = random.Random(67)
WHEN = {}
for r in range(ROWS):
    for c in range(B.ncols()):
        x, y, w, h = B.brick_rect(r, c)
        WHEN[(r, c)] = COLLAPSE + abs(x + w / 2 - HX) / 1400.0 + (ROWS - r) * 0.035 + rr.uniform(0, 0.25)
WHEN.update(dict(zip(OUT, OUT_T)))

def jiggle(t, cell):
    if cell != (SLOT_ROW, c0):
        return 0.0
    for k in (0.55, 0.92):                              # the first two knocks shake it
        if k <= t < k + 0.25:
            return 3.0 * (1 - (t - k) / 0.25)
    return 0.0

def over(cr, t, pose, env):
    gone = [cell for cell, w in WHEN.items() if t > w]
    if t < COLLAPSE:
        B.draw_wall(cr, ROWS, missing=gone)
        x, y, w, h = B.brick_rect(SLOT_ROW, c0)
        j = jiggle(t, (SLOT_ROW, c0))
        if j:
            B.draw_brick(cr, x, y - j, w, h, sid=SLOT_ROW * 1000 + c0)
    else:
        gs = set(gone)
        for r in range(ROWS):
            for c in range(B.ncols()):
                if (r, c) not in gs:
                    x, y, w, h = B.brick_rect(r, c)
                    B.draw_brick(cr, x, y, w, h, sid=r * 1000 + c)
    for cell in gone:                                   # falling toward us, out of sight
        u = t - WHEN[cell]
        if u <= FALL:
            x, y, w, h = B.brick_rect(*cell)
            dy = 0.5 * 3600 * max(0, u - 0.15) ** 2
            sc = 1 + 0.25 * smooth(u / FALL)
            cr.save(); cr.translate(x + w / 2, y + h / 2 + dy); cr.scale(sc, sc)
            B.draw_brick(cr, -w / 2, -h / 2, w, h, sid=cell[0] * 1000 + cell[1],
                         rot=0.25 * smooth(u / 0.35) * (1 if cell[1] % 2 else -1),
                         alpha=1 - smooth((u - FALL + 0.25) / 0.25))
            cr.restore()

FACE = P(STAND, head=(452, 790), neck=(452, 955), look=(0.0, 0.0), swing=0.0)
PUSH = P(FACE, head=(458, 788), relb=(560, 900), rhand=(560, 820), fist=1.0, eyescale=1.08)
GLAD = P(FACE, eyescale=1.15, look=(0.0, 0.0))
SIDE = P(FACE, look=(0.5, 0.2), shut=0.15)
SOFT = P(FACE, shut=0.2, eyescale=1.05)
LEAN_IN = P(FACE, tilt=0.12, lelb=(360, 880), lhand=(380, 760), relb=(560, 880), rhand=(540, 760),
            look=(0.0, -0.2), shut=0.35)
FREE = P(STAND, look=(0.0, 0.0), eyescale=1.15, swing=0.0)
ASK = P(FREE, eyescale=1.05, shut=0.1, tilt=0.04)

keys = [(0, FACE, 0), (t_oh - 0.3, GLAD, 0.6), (t_count - 0.3, FACE, 0.8)]
for tp in STEP_T[1:]:
    keys += [(tp - 0.35, PUSH, 0.3), (tp + 0.25, FACE, 0.5)]
keys += [(t_built - 0.3, SIDE, 1.0), (t_out - 0.6, GLAD, 0.8), (t_theres - 0.3, SOFT, 1.2),
         (t_stuck - 1.2, LEAN_IN, 0.8), (t_come - 0.3, P(LEAN_IN, tilt=0.2), 0.6),
         (COLLAPSE + 0.4, FREE, 1.2), (t_whos - 0.6, ASK, 1.0)]
pose_track = Track(sorted(keys, key=lambda k: k[0]))
x_track = Track([(0, float(OX), 0)])
N.INTRO_KNOCKS = []                                     # he knocks on the bricks, not on our glass

cam_track = Track([
    (0, (HX, EYE_Y - 30, 1.35), 0),
    (t_oh - 0.5, (HX, EYE_Y, 1.7), 2.0),                # the hole, his eye
    (t_built - 0.4, (560, 900, 1.0), 3.0),              # out wide: the whole wall
    (t_three - 0.8, (HX, EYE_Y + 10, 1.6), 2.4),        # his face coming through
    (t_theres - 0.4, (HX, EYE_Y + 10, 1.95), 7.0),      # a slow push for the line
    (t_stuck - 1.5, (HX + 20, 760, 1.3), 2.4),          # the top of the wall
    (COLLAPSE + 0.6, (540, 960, 1.0), 2.4),             # it all comes down; the room again
    (t_whos - 1.2, (HX + 20, 880, 1.6), 3.0),           # in on him, like every open
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_oh, mood_vec("awe"), 1.0),
    (t_theres, mood_vec("melancholy"), 1.5),
    (t_stuck, mood_vec("unease"), 1.0),
    (COLLAPSE + 0.8, mood_vec("awe"), 1.0),
    (t_whos, mood_vec("warm"), 1.5),
])

DAY = dict(top=(110, 175, 235), bot=(220, 230, 220), clouds=0.6, cloud_v=6.0, sun=0.8, sun_y=0.6)
sky = Track([(0, SKY(**DAY, drone=0.04), 0), (COLLAPSE + 0.5, SKY(**DAY, drone=0.04, beam=0.5), 2.5)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

sfx = [(0.55, "knock_far", 0.8), (0.92, "knock_far", 0.85), (1.28, "knock_far", 1.0), (POP + 0.75, "step_above", 0.3)]
sfx += [(tp + 0.75, "step_above", 0.35) for tp in STEP_T[1:]]
sfx += [(COLLAPSE + 0.6 + k * 0.13, "step_above", 0.25 + 0.1 * (k % 3)) for k in range(12)]
N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=67,
            draw_hook=over, sfx=sfx,
            caption_avoid=[(0, COLLAPSE, lambda t: (HX - 190, EYE_Y - 140, HX + 190, EYE_Y + 120))])
N.main("nigel_bane_ep067_crumbling.mp4")

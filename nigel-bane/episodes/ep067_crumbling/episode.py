"""Day 68 — "crumbling" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III crumbling`).
Bricks arc 5/5, the bricks leave (theme: the life you live without deciding; prop: the wall he built in his sleep
between him and the glass; the slot at his eyes is open). Lead feeling: LOVE.
THE LINE: "Whatever you do every day is going up too. You just don't get to see it till it's up."
C: "Count them with me. Out loud." (his knock came through the slot; he pushes the bricks round it out, one at a time)
T (love, Nigel at stake: will he get through to us?): five come out round his face; the top is stuck; "Come on." —
the whole wall comes down, toward us, out of sight. "...There you are."
Bridge: one brick a night made a wall he never saw going up -> whatever you do every day is going up too.
Implied lift: he's there, whole, in the room again. R: the test (you count; he waits for your count).
Ending: question ("What are you building? ...One a day."). One continuous shot.
"""
import math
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

t_count, t_one, t_two, t_theres, t_never, t_three, t_four, t_five = (T("count"), T("one"), T("two"), T("there's"),
                                                                     T("never"), T("three"), T("four"), T("five"))
t_whatever, t_stuck, t_come, t_come_e, t_are, t_what, t_day = (T("whatever"), TE("stuck"), T("come"), TE("on"),
                                                              T("there", 2), T("what"), TE("day", 2))

SLOT_ROW = 15
SLOT_COL = B.col_at(SLOT_ROW, 452)
sx, sy, sw, sh = B.brick_rect(SLOT_ROW, SLOT_COL)
OX = sx + sw / 2 - 452
ROWS = 21
EYE_Y = sy + sh / 2

# the five he pushes out round his face, on the counts
c0 = SLOT_COL
ROUND = [(SLOT_ROW, c0 + 1), (SLOT_ROW, c0 - 1), (SLOT_ROW + 1, c0 if SLOT_ROW % 2 else c0 + 1),
         (SLOT_ROW - 1, c0 if SLOT_ROW % 2 else c0 + 1), (SLOT_ROW + 1, c0 - 1 if SLOT_ROW % 2 else c0)]
PUSH_T = [t_one - 0.5, t_two - 0.5, t_three - 0.5, t_four - 0.5, t_five - 0.5]
FALL = 1.1
COLLAPSE = t_come_e + 0.2                      # after "Come on." the rest comes down
rr = random.Random(68)
DELAY = {}
for r in range(ROWS):
    for c in range(B.ncols()):
        x, y, w, h = B.brick_rect(r, c)
        d = abs(x + w / 2 - (OX + 452)) / 1400.0 + (ROWS - r) * 0.035 + rr.uniform(0, 0.25)
        DELAY[(r, c)] = COLLAPSE + d
FALL_T = dict(zip(ROUND, PUSH_T))

def fallen(cell, t):
    t0 = FALL_T.get(cell, DELAY.get(cell))
    return t0 is not None and t > t0 + FALL

def over(cr, t, pose, env):
    missing = [(SLOT_ROW, SLOT_COL)]
    for r in range(ROWS):
        for c in range(B.ncols()):
            cell = (r, c)
            t0 = FALL_T.get(cell, DELAY[cell])
            if t > t0:
                missing.append(cell)
    # the standing wall (with holes), then the falling bricks on top
    if t < COLLAPSE:
        B.draw_wall(cr, ROWS, missing=missing)
    else:
        standing = [(r, c) for r in range(ROWS) for c in range(B.ncols())
                    if (r, c) not in set(missing)]
        for r, c in standing:
            x, y, w, h = B.brick_rect(r, c)
            B.draw_brick(cr, x, y, w, h, sid=r * 1000 + c)
    for cell in missing[1:]:
        t0 = FALL_T.get(cell, DELAY[cell])
        u = t - t0
        if 0 <= u <= FALL:
            x, y, w, h = B.brick_rect(*cell)
            tip = smooth(u / 0.35)
            dy = 0.5 * 3600 * max(0, u - 0.2) ** 2
            sc = 1 + 0.25 * smooth(u / FALL)                  # it tips toward us as it drops
            cr.save(); cr.translate(x + w / 2, y + h / 2 + dy); cr.scale(sc, sc)
            B.draw_brick(cr, -w / 2, -h / 2, w, h, sid=cell[0] * 1000 + cell[1], rot=0.25 * tip * (1 if cell[1] % 2 else -1),
                         alpha=1 - smooth((u - FALL + 0.25) / 0.25))
            cr.restore()

FACE = P(STAND, head=(452, 790), neck=(452, 955), look=(0.0, 0.0), swing=0.0)
KNOCK_SLOT = P(FACE, head=(520, 800), relb=(560, 960), rhand=(452, 800), fist=1.0)
PUSH = P(FACE, head=(458, 788), relb=(560, 900), rhand=(560, 820), fist=1.0, eyescale=1.08, look=(0.2, 0.0))
LEAN_IN = P(FACE, head=(470, 794), tilt=0.12, lelb=(360, 880), lhand=(380, 760), relb=(560, 880), rhand=(540, 760),
            look=(0.0, -0.2), shut=0.35)
FREE = P(STAND, look=(0.0, 0.0), eyescale=1.15, swing=0.0, lelb=(400, 1110), lhand=(380, 1215), relb=(500, 1110),
         rhand=(520, 1215))
WARM = P(FREE, eyescale=1.05, shut=0.1, tilt=0.04)

keys = [(0, KNOCK_SLOT, 0), (t_count - 0.6, FACE, 0.9)]
for tp in PUSH_T:
    keys += [(tp - 0.35, PUSH, 0.3), (tp + 0.25, FACE, 0.5)]
keys += [(t_whatever - 0.4, P(FACE, shut=0.15, eyescale=1.05), 1.2),
         (t_stuck - 1.2, LEAN_IN, 0.8),            # "The top's stuck."
         (t_come - 0.3, P(LEAN_IN, tilt=0.2, head=(480, 800)), 0.6),
         (COLLAPSE + 0.4, FREE, 1.2),              # the wall comes down; he's standing there
         (t_what - 0.4, WARM, 1.2)]
pose_track = Track(sorted(keys, key=lambda k: k[0]))
x_track = Track([(0, float(OX), 0)])

cam_track = Track([
    (0, (OX + 452, EYE_Y - 40, 1.8), 0),
    (t_count, (OX + 452, EYE_Y, 2.2), 1.6),            # the slot
    (t_theres - 0.4, (560, 900, 1.0), 3.0),            # out wide: the whole wall
    (t_three - 1.2, (OX + 452, EYE_Y + 10, 1.9), 2.4), # his face coming through
    (t_whatever - 0.4, (OX + 452, EYE_Y + 20, 2.3), 6.0),
    (t_stuck - 1.5, (OX + 470, 760, 1.3), 2.4),        # the top of the wall
    (COLLAPSE + 0.6, (540, 960, 1.0), 2.4),            # wide: it all comes down; the room again
    (t_are - 0.4, (OX + 470, 880, 1.6), 3.5),          # back in on him, like the open
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_one, mood_vec("awe"), 1.2),
    (t_whatever, mood_vec("drifting"), 1.5),
    (t_stuck, mood_vec("unease"), 1.0),
    (COLLAPSE + 0.8, mood_vec("awe"), 1.0),
    (t_are, mood_vec("warm"), 1.5),
])

DAY = dict(top=(110, 175, 235), bot=(220, 230, 220), clouds=0.6, cloud_v=6.0, sun=0.8, sun_y=0.6)
sky = Track([(0, SKY(**DAY, drone=0.04), 0), (COLLAPSE + 0.5, SKY(**DAY, drone=0.04, beam=0.5), 2.5)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

sfx = [(tp + 0.75, "step_above", 0.35) for tp in PUSH_T]
sfx += [(COLLAPSE + 0.6 + k * 0.13, "step_above", 0.25 + 0.1 * (k % 3)) for k in range(12)]
N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=68,
            draw_hook=over, sfx=sfx,
            caption_avoid=[(0, COLLAPSE, lambda t: (sx - 120, sy - 70, sx + sw + 120, sy + sh + 70))])
N.main("nigel_bane_ep068_crumbling.mp4")

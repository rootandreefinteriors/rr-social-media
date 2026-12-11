"""Day 64 — "setting" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIII setting`).
Bricks arc 1/5, arrival (theme: the life you live without deciding; prop: a brick wall he builds in his sleep, right
across the room between him and the glass; two rows today, mortar still wet). Lead feeling: FEAR.
THE LINE: "Most of what you did today, you probably didn't decide. ... Your hands did it. You just came along."
C: "Look down. Tell me you see it too." (he is already crouched at the new wall, hands on a top brick)
T (fear, Nigel at stake): will the brick come out before the mortar sets? It moves a hair; then it's set.
Bridge: he walled himself off in his sleep and doesn't remember deciding to -> you got home today and can't remember a
single turn.
Unsettling: grey dust on his fingers; his own hands did it. Implied lift: none stated; he keeps trying.
R: one scene (the way home). Ending: admission ("...I don't remember deciding. ...I just remember being tired.")
One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth
import bricks as B

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y

t_look, t_bricks, t_between, t_theres, t_fingers, t_think = T("look"), T("bricks"), T("between"), T("there's"), TE("fingers"), T("think")
t_wet, t_if, t_out, t_moved, t_bit = T("still"), T("if"), TE("out", 2), T("moved"), TE("bit")
t_most, t_got, t_your, t_along, t_set, t_dont, t_tired = (T("most"), T("got"), T("your"), TE("along"), T("set"),
                                                          T("don't"), TE("tired"))

# ------------------------------------------------------------------ the wall
ROWS = 2
PULL_COL = B.col_at(1, 515)                          # the top brick under his hands
PULL1 = (t_out + 0.1, t_moved - 0.1)                 # first pull: it gives a hair
PULL2 = (t_set - 1.0, t_set + 0.2)                   # second pull: nothing
SET = t_set
STACK_X = 840

def wetness(t):
    return 0.55 * (1 - smooth((t - SET) / 1.5))

def tug(t, a, b, strength):
    if a <= t <= b:
        u = (t - a) / (b - a)
        return math.sin(u * math.pi * 5) * strength * math.sin(u * math.pi)
    return 0.0

def under(cr, t, pose, env):
    B.loose_stack(cr, STACK_X, 8)

def over(cr, t, pose, env):
    B.draw_wall(cr, ROWS, missing=[(1, PULL_COL)], wet_rows=(0, 1), wet=wetness(t))
    x, y, w, h = B.brick_rect(1, PULL_COL)
    give = smooth((t - PULL1[0]) / (PULL1[1] - PULL1[0])) if t > PULL1[0] else 0.0
    dy = -4 * give + tug(t, *PULL1, 1.5) + tug(t, *PULL2, 0.6)
    rot = 0.035 * give
    B.draw_brick(cr, x, y + dy, w, h, sid=1000 + PULL_COL, wet=wetness(t), rot=rot)
    if t > t_theres - 0.5:
        B.dust(cr, pose, alpha=0.8 * smooth((t - t_theres + 0.5) / 0.6))

# ------------------------------------------------------------------ poses
KNEEL = P(STAND, head=(468, 1105), neck=(462, 1240), hip=(430, 1395), lknee=(500, 1440), lfoot=(330, F),
          rknee=(520, 1430), rfoot=(360, F), lelb=(430, 1320), lhand=(482, 1392),
          relb=(590, 1315), rhand=(560, 1392), tilt=0.06, look=(0.15, 0.75), swing=0.0, fist=0.6)
KNEEL_US = P(KNEEL, look=(0.0, 0.05), tilt=0.02)
LOOKDOWN = P(STAND, look=(0.1, 0.85), tilt=0.08, swing=0.0, lelb=(400, 1110), lhand=(380, 1215),
             relb=(520, 1100), rhand=(560, 1200))
HANDS_UP = P(KNEEL, lelb=(392, 1352), lhand=(338, 1272), relb=(574, 1352), rhand=(628, 1272), fist=0.0,
             look=(0.55, 0.55), tilt=0.0, eyescale=1.08)
HANDS_US = P(HANDS_UP, look=(0.0, 0.05), eyescale=1.12)
PULL = P(KNEEL, head=(452, 1112), neck=(448, 1248), tilt=-0.08, lelb=(416, 1330), relb=(570, 1325), look=(0.2, 0.8))
GRIP_US = P(KNEEL, look=(0.0, 0.1), tilt=0.03, eyescale=1.05)
SAD_US = P(KNEEL_US, shut=0.3, eyescale=0.98, tilt=0.05)

pose_track = Track([
    (0, KNOCK, 0),
    (t_look - 0.3, LOOKDOWN, 0.8),                # "Look down."
    (t_bricks - 0.6, KNEEL, 1.3),                 # down to the wall, hands on a top brick
    (t_between, KNEEL_US, 0.8),                   # "Between me and the glass."
    (t_theres - 0.2, HANDS_UP, 1.0),              # "There's grey dust on my fingers."
    (t_think, HANDS_US, 0.8),                     # "I think I built it. In my sleep."
    (t_wet - 0.4, KNEEL, 1.0),                    # hands back on the brick
    (t_if, GRIP_US, 0.8),
    (PULL1[0], PULL, 0.5), (PULL1[0] + 0.7, KNEEL, 0.5), (PULL1[0] + 1.3, PULL, 0.5),   # pull, pull
    (t_moved - 0.1, P(KNEEL, eyescale=1.12, look=(0.15, 0.85)), 0.5),   # "It moved."
    (t_bit + 0.3, GRIP_US, 1.0),
    (t_most - 0.3, KNEEL_US, 1.2),                # the line, to us
    (t_your - 0.3, HANDS_UP, 1.0),                # "Your hands did it."
    (t_along - 0.2, HANDS_US, 0.9),
    (PULL2[0] - 0.6, KNEEL, 0.8), (PULL2[0], PULL, 0.4), (PULL2[0] + 0.6, KNEEL, 0.4),   # one more pull: nothing
    (t_set + 0.3, P(KNEEL, look=(0.15, 0.85), shut=0.2), 0.6),   # "It's set."
    (t_dont - 0.4, SAD_US, 1.2),                  # "I don't remember deciding."
])
x_track = Track([(0, 0.0, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (470, 880, 1.6), 0),
    (t_look - 0.2, (500, 1150, 1.35), 2.0),       # down: him and the wall
    (t_bricks + 0.4, (560, 1060, 1.0), 3.2),      # out wide: the wall right across the room
    (t_theres - 0.4, (490, 1220, 1.8), 2.2),      # his fingers
    (t_wet - 0.6, (510, 1330, 1.9), 2.2),         # the brick, his hands
    (t_most - 0.8, (470, 1110, 2.3), 4.5),        # his face for the line
    (t_your - 0.3, (490, 1200, 1.9), 2.0),        # his hands
    (PULL2[0] - 1.2, (510, 1320, 1.9), 1.6),      # the brick again
    (t_dont - 0.6, (500, 1170, 1.45), 3.0),       # out a little: him behind his wall
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_look, mood_vec("unease"), 1.2),
    (t_theres, mood_vec("uncanny"), 1.2),
    (t_wet, mood_vec("unease"), 1.0),
    (t_most, mood_vec("drifting"), 1.5),
    (t_set, mood_vec("melancholy"), 1.5),
    (t_dont, mood_vec("lonely"), 1.5),
])

MORNING = dict(top=(150, 190, 225), bot=(225, 225, 215), clouds=0.6, cloud_v=6.0, sun=0.5, sun_y=0.75)
sky = Track([(0, SKY(**MORNING, drone=0.05), 0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=64,
            draw_hook=over, under_hook=under,
            sfx=[(PULL1[0] + 0.3, "scritch", 0.25), (PULL1[0] + 1.5, "scritch", 0.3), (PULL2[0] + 0.2, "scritch", 0.2)],
            caption_avoid=[(0, 99, lambda t: (-400, F - 2 * B.BH - 10, 1500, F + 40))])
N.main("nigel_bane_ep064_setting.mp4")

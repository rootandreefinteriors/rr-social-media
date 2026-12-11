"""Day 67 — "glimmering" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII II glimmering`).
Bricks arc 4/5, hope comes back (theme: the life you live without deciding; prop: the wall he built in his sleep
between him and the glass, complete; but the last brick, the one in front of his eyes, lies on the floor on our side:
pushed out in the night). Lead feeling: LOVE.
THE LINE: "On your worst days, it probably wasn't you that got you up. It was something you'd done a thousand mornings
before."
C: "Come closer. Look through here with me." (his knock came through the slot; now his eye is at it)
T (love): is anyone still on the other side? "...You're still there."
Bridge: the same hands that walled him in, on their own, opened it again -> the habit that gets you up on the days you
can't decide anything.
Unsettling: one galaxy eye in a slot in a wall of bricks. Implied lift: the slot, and his fingertips through it.
R: the question (real silence, never answered). Ending: flat fact ("...Same hands."). One continuous shot.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, STAND, smooth
import bricks as B

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y

t_come, t_look, t_theres, t_built, t_last, t_this, t_on, t_floor = (T("come"), T("look"), T("there's"), T("built"),
                                                                    T("last"), T("this"), T("on"), TE("floor"))
t_did, t_youre, t_there_e, t_worst, t_it_was, t_what, t_ones, t_same, t_hands = (
    T("did"), T("you're"), TE("there", 2), T("worst"), T("something"), T("what"), TE("ones"), T("same"), TE("hands"))

SLOT_ROW = 15
SLOT_COL = B.col_at(SLOT_ROW, 452)
sx, sy, sw, sh = B.brick_rect(SLOT_ROW, SLOT_COL)
OX = sx + sw / 2 - 452
ROWS = 21
EYE_Y = sy + sh / 2
FLOOR_BRICK = (690.0, F + 40)

def over(cr, t, pose, env):
    B.draw_wall(cr, ROWS, missing=[(SLOT_ROW, SLOT_COL)])
    bx, by = FLOOR_BRICK                                                                 # the one he pushed out,
    cr.save(); cr.translate(bx + B.BW / 2, by + B.BH + 4); cr.scale(1.0, 0.12)            # lying on the floor on our side
    cr.arc(0, 0, B.BW * 0.62, 0, 6.2832); cr.set_source_rgba(*N.INK, 0.18); cr.fill(); cr.restore()
    B.draw_brick(cr, bx, by, B.BW, B.BH, sid=4242, rot=-0.05)

FACE = P(STAND, head=(452, 790), neck=(452, 955), look=(0.0, 0.0), swing=0.0)
KNOCK_SLOT = P(FACE, head=(520, 800), relb=(560, 960), rhand=(452, 800), fist=1.0)
NEAR = P(FACE, eyescale=1.15, look=(0.0, 0.0))
LOOK_DOWN = P(FACE, look=(0.55, 0.9), eyescale=1.05)
SOFT = P(FACE, shut=0.2, eyescale=1.1)
WIDE = P(FACE, eyescale=1.25)
FINGERS = P(FACE, head=(380, 790), relb=(500, 960), rhand=(470, 805), finger=1.0, look=(0.3, 0.0))

pose_track = Track([
    (0, KNOCK_SLOT, 0),
    (t_come - 0.5, FACE, 1.0),                  # his eye at the slot
    (t_look, NEAR, 1.0),
    (t_this - 0.3, LOOK_DOWN, 1.0),             # "This morning it was out. On your side, on the floor."
    (t_did - 0.5, SOFT, 1.0),                   # "I did that. In my sleep."
    (t_youre - 0.4, WIDE, 0.8),                 # "...You're still there."
    (t_worst - 0.4, SOFT, 1.6),
    (t_what - 0.3, NEAR, 1.0),
    (t_same - 1.0, P(SOFT, shut=0.1), 1.2),
])
x_track = Track([(0, float(OX), 0)])

cam_track = Track([
    (0, (OX + 452, EYE_Y - 40, 1.8), 0),
    (t_come, (OX + 452, EYE_Y, 2.6), 2.0),             # the slot, his eye
    (t_theres - 0.2, (560, 900, 1.0), 3.0),            # out wide: the whole wall, the brick on our floor
    (t_this - 0.2, (730, F - 40, 1.8), 2.6),           # down to the brick on the floor
    (t_did - 0.6, (OX + 452, EYE_Y, 2.4), 2.6),        # back up to the slot
    (t_youre - 0.6, (OX + 452, EYE_Y, 4.2), 3.0),      # right in on his eye: "You're still there."
    (t_worst - 0.6, (OX + 452, EYE_Y, 2.8), 4.0),
    (t_what - 0.4, (OX + 452, EYE_Y, 3.3), 6.0),       # a slow push through the question and the silence
    (t_same - 1.5, (OX + 452, EYE_Y + 10, 2.4), 2.5),  # ease back a little
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_theres, mood_vec("lonely"), 1.5),
    (t_did, mood_vec("drifting"), 1.2),
    (t_youre, mood_vec("awe"), 1.0),
    (t_worst, mood_vec("warm"), 2.0),
])

MORNING = dict(top=(140, 185, 230), bot=(230, 225, 205), clouds=0.5, cloud_v=5.0, sun=0.7, sun_y=0.7)
sky = Track([(0, SKY(**MORNING, drone=0.04), 0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=67,
            draw_hook=over,
            caption_avoid=[(0, 99, lambda t: (sx - 30, sy - 20, sx + sw + 30, sy + sh + 20)),
                           (0, 99, lambda t: (FLOOR_BRICK[0] - 20, F - 70, FLOOR_BRICK[0] + 120, F + 20))])
N.main("nigel_bane_ep067_glimmering.mp4")

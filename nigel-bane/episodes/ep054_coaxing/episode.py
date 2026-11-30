"""Day 54 — "coaxing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIII coaxing`).
Snail arc 1/4 (theme: looking after something small; prop: a snail). Owner-approved script, 2026-11-30. Lead feeling: LOVE.
THE LINE: "You've probably sat in a parked car outside your own home... Not ready to be a person yet."
C: "Get down low. Down here with me." (he is already going down onto his stomach, chin on the floor)
T (love): a snail, shut in its shell, came in after the rain. He won't touch it; he waits beside it. Will it come out
while he waits? One horn, then the other, on the last lines. Bridge: nothing he does will bring it out, he can only be
there -> the place you go when it's too much, and the people who could only wait. R: one scene (the parked car).
Ending (caught): "You went quiet too." One whispered stretch ("It's shut ... be here"). One continuous shot.
Feel for Nigel: his patience and his whisper; he has company again.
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

t_get, t_low, t_down2, t_me = T("get"), TE("low"), T("down", 2), TE("me")
t_snail, t_wasnt, t_yest = T("snail"), T("wasn't"), TE("yesterday")
t_shut1, t_shut2, t_found, t_touch, t_just, t_here3 = T("shut"), T("shut", 2), TE("found"), T("touch"), T("just"), TE("here", 3)
t_youve1, t_some2, t_much, t_youve2, t_car, t_engine, t_ten = (
    T("you've"), T("somewhere", 2), TE("much"), T("you've", 2), T("car"), T("engine"), T("ten"))
t_not2, t_yet, t_nobody, t_they, t_wait = T("not", 2), TE("yet"), T("nobody"), T("they"), TE("wait")
t_there, t_one, t_horn, t_two, t_hello2, t_you3, t_end = (
    T("there", 2), T("one"), TE("horn"), T("two"), T("hello", 2), T("you", 3), TE("too", 2))

# ------------------------------------------------------------------ the snail
SX = 905.0                    # where it sits on the floor (world)
SC = 2.7
OUT0 = t_wait + 0.5           # it starts to come out in the long silence after "They could only wait."
out_tr = Track([(0, 0.0, 0), (OUT0, 0.55, t_there - OUT0 - 0.2), (t_there + 0.2, 1.0, 1.4)])
horn_a = Track([(0, 0.0, 0), (t_one - 0.7, 1.0, 1.1)])
horn_b = Track([(0, 0.0, 0), (t_two - 0.8, 1.0, 1.1)])
rock = Track([(0, 0.0, 0), (OUT0 - 0.5, 1.0, 0.25), (OUT0 + 0.5, 0.0, 0.6)])   # the shell tips once before it opens

def trail(cr, t, pose, env):
    """it came in overnight: a thin trail along the floor from the right-hand wall to where it stopped"""
    N.draw_trail(cr, [(1080, F - 1), (SX + 40, F - 1)], alpha=0.9)

def snail(cr, t, pose, env):
    N.draw_snail(cr, SX, F + 1, t, face=-1, scale=SC, out=out_tr.at(t), horn_a=horn_a.at(t), horn_b=horn_b.at(t),
                 crawl=0.0, ang=-0.07 * rock.at(t))

# ------------------------------------------------------------------ poses
KNEEL = P(STAND, head=(470, 1120), neck=(455, 1250), hip=(400, 1390), lknee=(470, 1470), lfoot=(300, 1476),
          rknee=(500, 1466), rfoot=(330, F), lelb=(420, 1340), lhand=(470, 1450),
          relb=(560, 1340), rhand=(610, 1440), tilt=0.12, look=(0.7, 0.6), swing=0.0)
PRONE = P(head=(545, 1306), neck=(400, 1440), hip=(150, 1452),          # on his stomach, chin on the floor
          lelb=(300, 1420), lhand=(380, 1466), relb=(640, 1436), rhand=(745, 1468),
          lknee=(20, 1456), lfoot=(-110, 1468), rknee=(30, 1448), rfoot=(-100, 1460),
          tilt=0.10, look=(0.9, 0.45), swing=0.0)
PRONE_US = P(PRONE, look=(0.0, 0.1), tilt=0.04)                         # eyes to us, head still down
PRONE_SNAIL = P(PRONE, look=(0.95, 0.5), eyescale=1.04)
PRONE_BACK = P(PRONE_SNAIL, relb=(600, 1440), rhand=(690, 1468))        # "I'm not going to touch it": the hand draws back
PRONE_SOFT = P(PRONE_US, look=(0.05, 0.2), tilt=0.0)
PRONE_WIDE = P(PRONE_BACK, eyescale=1.16, tilt=0.14)                    # "...There."
PRONE_LAST = P(PRONE_BACK, look=(0.0, 0.08), tilt=0.05, eyescale=1.05)  # "You went quiet too."

pose_track = Track([
    (0, KNOCK, 0),
    (t_get - 0.3, KNEEL, 0.9),                    # "Get down low."
    (t_low - 0.1, PRONE, 1.3),                    # "Down here with me."
    (t_me - 0.2, PRONE_US, 0.6),
    (t_snail - 0.5, PRONE_SNAIL, 0.7),            # "...There's a snail."
    (t_touch - 0.6, PRONE_BACK, 1.0),             # "I'm not going to touch it."
    (t_youve1 - 0.4, PRONE_US, 0.9),              # "...You've got somewhere like that."
    (t_some2 - 0.2, PRONE_SOFT, 1.0),
    (t_engine - 0.3, PRONE_US, 0.8),
    (t_nobody - 0.3, PRONE_SOFT, 0.9),
    (t_they - 0.4, PRONE_BACK, 0.9),              # back to the snail: "They could only wait."
    (t_there - 0.5, PRONE_WIDE, 0.5),             # he sees it move
    (t_hello2 - 0.5, PRONE_BACK, 0.9),            # "...Hello."
    (t_you3 - 0.5, PRONE_LAST, 0.9),
])
x_track = Track([(0, 0.0, 0)])

TWO = (730, 1280, 1.42)                                      # him and the snail, down at floor level
cam_track = Track([                                          # ONE continuous shot
    (0, (470, 880, 1.6), 0),
    (t_get - 0.2, (560, 1230, 1.25), 2.6),                   # down to the floor with him
    (t_snail - 0.8, TWO, 2.2),                               # across to the snail
    (t_shut1 - 0.3, (880, 1390, 2.5), 3.2),                  # in on the shell: "It's shut."
    (t_touch - 0.8, (780, 1330, 1.7), 2.6),                  # out: his hand drawing back
    (t_just - 0.2, TWO, 2.6),                                # "I'm just going to be here." and the wait
    (t_youve1 - 0.3, (590, 1270, 1.75), 3.2),                # over to his face
    (t_youve2, (575, 1262, 2.0), 6.0),                       # the parked car: a slow push
    (t_nobody - 0.2, (640, 1275, 1.6), 3.0),
    (t_they - 0.2, (860, 1385, 2.3), 2.8),                   # back to the shell for the long wait
    (t_there - 0.2, (872, 1378, 2.75), 5.0),                 # in as it comes out: one horn, two
    (t_hello2 - 0.6, (715, 1300, 1.55), 2.6),                # out to both of them: "...Hello."
    (t_you3 - 0.3, (692, 1285, 1.6), 2.4),                   # to him: "You went quiet too."
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_snail, mood_vec("awe"), 1.0),
    (t_shut1, mood_vec("warm"), 1.5),
    (t_youve1, mood_vec("drifting"), 1.5),
    (t_youve2, mood_vec("melancholy"), 1.5),
    (t_nobody, mood_vec("lonely"), 1.5),
    (t_they, mood_vec("warm"), 1.2),
    (t_there, mood_vec("awe"), 0.8),
    (t_hello2, mood_vec("warm"), 1.0),
])

WET = dict(top=(150, 164, 184), bot=(206, 212, 220), clouds=0.75, cloud_v=5.0, sun=0.0, sun_y=0.4, sun_r=26)
CLEAR = dict(top=(160, 188, 222), bot=(226, 230, 232), clouds=0.45, cloud_v=5.0, sun=0.35, sun_y=0.4, sun_r=26)
sky = Track([(0, SKY(**WET, rain=0.22, drone=0.14), 0), (t_snail, SKY(**WET, rain=0.08, drone=0.06), 4.0),
             (t_just, SKY(**WET, rain=0.0, drone=0.02), 3.0), (t_they, SKY(**CLEAR, rain=0.0, drone=0.0), 8.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=54,
            draw_hook=snail, under_hook=trail,
            caption_avoid=[(0, 99, lambda t: (SX - 150, F - 150, SX + 110, F + 30))])
N.BLINKS = [b for b in N.BLINKS if not (t_there - 0.4 < b < t_two + 0.8)]
N.main("nigel_bane_ep054_coaxing.mp4")

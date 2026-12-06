"""Day 63 — "slipping" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III slipping`).
Sand arc 3/3, the sand leaves (theme: the days you won't remember; prop: the last grains of the heap the flood left,
taken one at a time through the hairline gap in the corner by the draught). Lead feeling: LOVE.
THE LINE: "There's a day you've forgotten completely. Someone else probably still has it. Word for word."
C: "Stay with me. It's nearly gone." (he goes down onto his stomach by the last few grains, chin on the floor)
T (love): will he let the last grain go? He picks it up on his fingertip, holds it at the gap; "...Go on."; the
draught takes it (exit).
Bridge: the grains go out through the gap to somewhere he can't see, and they're still somewhere -> the days you forgot
are still kept, by someone else.
R: someone else. Ending: caught ("...You just thought of someone. ...Didn't you."). One continuous shot.
Feel for Nigel: he lets go of something he loved, gently, and is all right.
"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import (P, SKY, Track, mood_vec, KNOCK, STAND, smooth)

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
CX = 1040
OX = 150

t_stay, t_gone, t_there, t_water, t_draught, t_gap, t_grain = T("stay"), TE("gone"), T("there", 2), T("water"), T("draught's"), T("gap"), T("grain")
t_these, t_tried, t_cant, t_going, t_still, t_theres = T("these"), T("tried"), TE("can't"), T("going"), T("still"), T("there's")
t_someone, t_word, t_wearing, t_last, t_finger, t_go, t_on = (T("someone"), T("word"), TE("wearing"), T("last", 2),
                                                             TE("finger"), T("go"), TE("on", 2))
t_you, t_didnt, t_end = T("you", 3), T("didn't"), TE("you", 4)

# ------------------------------------------------------------------ the last grains
X0 = 905.0
LEAVE = [t_gone - 0.8, t_water, t_grain, t_tried + 0.4, t_going + 0.6, t_theres + 0.6, t_word + 0.6]
N_LEFT = len(LEAVE)
rr = random.Random(9)
GRAINS = [(X0 + 18 + i * 17 + rr.uniform(-3, 3), rr.uniform(0, 2)) for i in range(N_LEFT)]   # front of the line goes first
PICK = t_last - 0.6                                  # he picks the last one up onto his fingertip
LET0, LET1 = t_on + 0.4, t_on + 2.6                  # the draught takes it off his finger, into the gap

def fingertip(pose, ln=34):
    (x, y), (ex, ey) = pose["rhand"], pose["relb"]
    dx, dy = x - ex, y - ey
    L = math.hypot(dx, dy) + 1e-6
    return x + dx / L * ln, y + dy / L * ln

def grain(cr, x, y, r=6.5, a=1.0):
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(0.80, 0.74, 0.60, a); cr.fill_preserve(); N.stroke_ink(cr, 1.4, alpha=a)

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def under(cr, t, pose, env):
    corner(cr)
    # a faint trace on the floor where the hill was
    N.path(cr, N.sketch_pts([(X0 - 70, F + 6), (X0 + 60, F + 6)], amp=1.0, sid=44, step=20)); N.stroke_ink(cr, 1.6, alpha=0.25)

def over(cr, t, pose, env):
    for i, (gx, jy) in enumerate(GRAINS):
        lt = LEAVE[len(LEAVE) - 1 - i]               # the one nearest the gap leaves first
        if t < lt:
            wob = math.sin(t * 7 + i) * 0.6 * smooth((t - lt + 1.2) / 1.0)
            grain(cr, gx + wob, F - 4 - jy)
        elif t < lt + 2.0:
            u = smooth((t - lt) / 2.0)
            x = gx + (CX - 2 - gx) * u
            grain(cr, x, F - 4 - jy - math.sin(u * math.pi) * 6, a=1 - smooth((u - 0.85) / 0.15))
    # the very last one, nearest his hand
    lx, ly = X0 - 4, F - 4
    tx, ty = fingertip(pose)
    if t < PICK:
        grain(cr, lx, ly)
    elif t < PICK + 0.6:
        u = smooth((t - PICK) / 0.6)
        grain(cr, lx + (tx - lx) * u, ly + (ty - 5 - ly) * u)
    elif t < LET0:
        grain(cr, tx, ty - 5)
    elif t < LET1:
        u = smooth((t - LET0) / (LET1 - LET0))
        x = tx + (CX - 2 - tx) * u
        y = (ty - 5) + (F - 8 - (ty - 5)) * u - math.sin(u * math.pi) * 22
        grain(cr, x, y, a=1 - smooth((u - 0.88) / 0.12))

# ------------------------------------------------------------------ poses (before the OX offset; from D54's floor poses)
KNEEL = P(STAND, head=(470, 1120), neck=(455, 1250), hip=(400, 1390), lknee=(470, 1470), lfoot=(300, 1476),
          rknee=(500, 1466), rfoot=(330, F), lelb=(420, 1340), lhand=(470, 1450),
          relb=(560, 1340), rhand=(610, 1440), tilt=0.12, look=(0.7, 0.6), swing=0.0)
PRONE = P(head=(545, 1306), neck=(400, 1440), hip=(150, 1452),
          lelb=(300, 1420), lhand=(380, 1466), relb=(640, 1436), rhand=(700, 1468),
          lknee=(20, 1456), lfoot=(-110, 1468), rknee=(30, 1448), rfoot=(-100, 1460),
          tilt=0.10, look=(0.9, 0.45), swing=0.0)
PRONE_US = P(PRONE, look=(0.0, 0.1), tilt=0.04)
PRONE_GRAINS = P(PRONE, look=(0.95, 0.55), eyescale=1.04)
PRONE_SOFT = P(PRONE_US, look=(0.05, 0.2), tilt=0.0, shut=0.25)
PICKUP = P(PRONE_GRAINS, relb=(660, 1440), rhand=(X0 - OX - 30, 1462), finger=1.0, eyescale=1.08)
HOLD = P(PRONE_GRAINS, relb=(720, 1420), rhand=(800, 1400), finger=1.0, eyescale=1.1, look=(0.95, 0.4))
HOLD_US = P(HOLD, look=(0.05, 0.1), tilt=0.04, eyescale=1.04)

pose_track = Track([
    (0, KNOCK, 0),
    (t_stay - 0.4, KNEEL, 0.9),                   # "Stay with me."
    (t_gone - 0.6, PRONE, 1.3),                   # down on his stomach, chin on the floor by the grains
    (t_there - 0.3, PRONE_US, 0.8),
    (t_draught - 0.3, PRONE_GRAINS, 0.9),
    (t_tried - 0.4, PRONE_US, 0.9),               # "I tried to keep it. I can't."
    (t_going - 0.3, PRONE_GRAINS, 0.9),
    (t_theres - 0.4, PRONE_US, 1.0),              # the line, to us
    (t_someone - 0.2, PRONE_SOFT, 1.2),
    (t_wearing + 0.2, PRONE_GRAINS, 1.0),
    (PICK - 0.6, PICKUP, 0.6),                    # "...Last one."
    (PICK + 0.5, HOLD, 1.0),                      # "On my finger." held up by the gap
    (LET1 + 0.3, P(HOLD, look=(0.95, 0.5), eyescale=1.0), 0.6),
    (t_you - 0.5, HOLD_US, 1.2),                  # "...You just thought of someone."
])
x_track = Track([(0, float(OX), 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_stay - 0.2, (820, 1300, 1.45), 2.2),          # down with him onto the floor
    (t_there - 0.2, (930, 1400, 2.3), 2.6),          # in on the last grains and the gap
    (t_tried - 0.6, (OX + 600, 1310, 2.0), 2.6),     # his face: "I tried to keep it."
    (t_going - 0.3, (920, 1390, 2.2), 2.4),          # the grains going
    (t_theres - 0.6, (OX + 580, 1300, 2.35), 4.0),   # his face for the line
    (t_last - 1.2, (880, 1380, 2.1), 2.2),           # the last one, his fingertip, the gap
    (t_you - 0.8, (850, 1330, 1.7), 2.6),            # out: him, his finger, the bare floor
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_stay, mood_vec("melancholy"), 1.2),
    (t_still, mood_vec("drifting"), 1.5),
    (t_theres, mood_vec("warm"), 1.5),
    (t_last, mood_vec("lonely"), 1.2),
    (LET1, mood_vec("warm"), 2.0),
])

EVE = dict(top=(200, 140, 120), bot=(240, 200, 160), clouds=0.5, cloud_v=5.0, sun=0.7, sun_y=0.8)
sky = Track([(0, SKY(**EVE, drone=0.04), 0), (t_end, SKY(top=(120, 100, 130), bot=(200, 160, 150), clouds=0.5,
                                                        cloud_v=5.0, sun=0.3, sun_y=0.95, drone=0.04), 30.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=63,
            draw_hook=over, under_hook=under,
            caption_avoid=[(0, 99, lambda t: (X0 - 40, 1360, CX + 20, F + 20))])
N.main("nigel_bane_ep063_slipping.mp4")

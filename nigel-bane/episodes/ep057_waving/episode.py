"""Day 57 — "waving" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII II waving`).
Snail arc 4/4, the snail leaves (theme: looking after something small). Lead feeling: LOVE.
THE LINE: "Somebody let you help them once, when they didn't need it. That was them being kind to you."
C: "Wave. Go on. It's leaving." (he is kneeling by the corner, waving at it)
T (love): the snail crawls the last bit to a hairline gap at the foot of the corner. Will it look back before it goes?
"Look back. ...Please look back." It turns round to him, then goes through. Gone, on camera.
Bridge: it was getting there on its own and let him carry it anyway -> the person who lets you help.
His finger doesn't fit the gap: there is a way out, and it is snail-sized (the unsettling part, said flatly).
R: the turn. Ending: question. One whispered stretch ("Look back..."). Close sound: the draught. One continuous shot.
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
CX = 1040          # the corner where the back wall meets the right-hand wall; the gap is at its foot
OX = 250           # where he kneels (body offset)

t_wave, t_go, t_leaving, t_going, t_gap1 = T("wave"), T("go"), TE("leaving"), T("going"), T("gap")
t_gave, t_didnt, t_let, t_at_gap = T("gave"), T("didn't"), T("let"), T("at")
t_look1, t_please, t_did, t_horns, t_gone = T("look"), T("please"), T("did"), TE("horns"), T("gone")
t_air, t_cold, t_finger, t_fit, t_sized = T("air"), T("cold"), T("finger"), TE("fit"), TE("snail-sized")
t_somebody, t_kind, t_whos, t_now = T("somebody"), TE("kind"), T("who's"), TE("now", 2)

# ------------------------------------------------------------------ the corner and the gap
def corner(cr, t, pose, env):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    # the hairline gap at the foot of the corner: a dark sliver, a finger's width too narrow
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

# ------------------------------------------------------------------ the snail
SC = 2.0
TURN0, TURN1 = t_did - 0.9, t_horns + 0.5
x_tr = Track([(0, 872.0, 0), (t_wave, 880.0, 0.5), (t_wave + 0.5, 962.0, t_at_gap - t_wave - 0.5),
              (TURN1 + 0.9, 1195.0, t_gone - TURN1 + 0.9)])
crawl_tr = Track([(0, 0.8, 0), (t_at_gap - 0.3, 0.0, 0.8), (TURN1 + 0.6, 1.0, 0.5), (t_gone + 0.4, 0.0, 0.3)])
face_tr = Track([(0, 1.0, 0), (TURN0, -1.0, 0.9), (TURN1, 1.0, 0.8)])   # it turns round to him, then back
horn_tr = Track([(0, 1.0, 0)])

def snail(cr, t, pose, env):
    fc = face_tr.at(t)
    sx = math.copysign(max(0.18, abs(fc)), fc)          # a turn is a squash through the side view, never a pop
    cr.save()
    cr.rectangle(-5000, -5000, CX - 1.5 + 5000, 10000); cr.clip()   # it goes behind the wall at the gap
    xx = x_tr.at(t)
    if fc < 0:
        xx += 72 * SC * 0.5 * (1 - fc) * 0.5            # pivot about its middle, not its tail
    cr.translate(xx, F + 1); cr.scale(sx, 1.0)
    N.draw_snail(cr, 0, 0, t, face=1, scale=SC, out=1.0, horn_a=horn_tr.at(t), horn_b=horn_tr.at(t),
                 crawl=crawl_tr.at(t))
    cr.restore()

def trail(cr, t, pose, env):
    corner(cr, t, pose, env)                       # the corner is BEHIND him (drawn before Nigel)
    N.draw_trail(cr, [(560, F - 1), (x_tr.at(t) - 20, F - 1)], alpha=0.9)

# ------------------------------------------------------------------ poses (world coords before the OX offset)
KNEEL = P(STAND, head=(470, 1120), neck=(455, 1250), hip=(400, 1390), lknee=(470, 1470), lfoot=(300, 1476),
          rknee=(500, 1466), rfoot=(330, F), lelb=(420, 1340), lhand=(470, 1450),
          relb=(560, 1350), rhand=(560, 1440), tilt=0.12, look=(0.75, 0.6), swing=0.0)
WAVE = P(KNEEL, relb=(610, 1250), rhand=(690, 1150), look=(0.7, 0.55))         # his small wave, at the snail
WAVE_US = P(WAVE, look=(0.0, 0.1), tilt=0.04)
WATCH = P(KNEEL, look=(0.85, 0.62), eyescale=1.06)
PLEASE = P(KNEEL, look=(0.9, 0.66), eyescale=1.14, tilt=0.18)
GLAD = P(WAVE, look=(0.9, 0.66), eyescale=1.10, tilt=0.16)
POKE = P(KNEEL, head=(560, 1150), neck=(540, 1272), hip=(470, 1396), relb=(690, 1395), rhand=(770, 1450),
         finger=1.0, look=(0.9, 0.7), tilt=0.2)   # finger to the gap
SIT = P(KNEEL, look=(0.0, 0.1), tilt=0.06, relb=(540, 1360), rhand=(560, 1440))
LAST = P(SIT, look=(0.0, 0.04), tilt=0.02, eyescale=1.03)

pose_track = Track([
    (0, KNOCK, 0),
    (t_wave - 0.6, WAVE, 1.0),                    # "Wave. Go on." — he kneels and waves at it
    (t_leaving - 0.4, WAVE_US, 0.6),              # "It's leaving."
    (t_going - 0.3, WATCH, 0.9),                  # "...It's going to the corner."
    (t_didnt - 0.4, P(WATCH, look=(0.1, 0.2)), 1.0),
    (t_let - 0.3, WATCH, 0.9),
    (t_look1 - 0.4, PLEASE, 0.8),                 # "Look back. ...Please look back."
    (t_did - 0.3, GLAD, 0.6),                     # "...It did." — he waves again, tiny
    (t_horns + 0.3, WATCH, 0.7),
    (t_air - 0.6, POKE, 1.2),                     # "There's air coming through." — finger to the gap
    (t_sized + 0.4, SIT, 1.2),                    # sits back
    (t_somebody - 0.4, SIT, 0.5),
    (t_whos - 0.5, LAST, 0.9),
])
def wave(t, p):
    """the wave itself: a small side-to-side of the raised hand"""
    for a0, a1 in ((t_wave - 0.3, t_leaving + 0.8), (t_did - 0.1, t_horns)):
        a = smooth((t - a0) / 0.4) * (1 - smooth((t - a1) / 0.5))
        if a > 0:
            x, y = p["rhand"]
            p["rhand"] = (x + math.sin(t * 7.0) * 16 * a, y + abs(math.sin(t * 7.0)) * 4 * a)
    if t > t_finger - 0.3 and t < t_fit + 0.5:        # "My finger doesn't fit." — it presses, and won't go in
        a = smooth((t - t_finger + 0.3) / 0.3) * (1 - smooth((t - t_fit) / 0.5))
        x, y = p["rhand"]
        p["rhand"] = (x + 3 * a * abs(math.sin(t * 9)), y)
    return p

x_track = Track([(0, float(OX), 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (720, 880, 1.6), 0),
    (t_wave - 0.2, (840, 1230, 1.2), 2.6),        # down with him: him, the snail, the corner
    (t_gap1 - 0.3, (960, 1360, 1.6), 3.0),         # "There's a gap there."
    (t_gave - 0.2, (820, 1240, 1.4), 3.0),         # back to him: "I gave it a lift."
    (t_at_gap - 0.4, (1000, 1420, 2.3), 2.6),      # in on the snail at the gap
    (t_look1, (1005, 1430, 2.8), 4.5),             # closer: will it look back?
    (t_horns + 0.4, (985, 1410, 2.4), 2.0),
    (t_gone + 0.6, (900, 1340, 1.6), 2.8),         # out a little: the empty gap, his finger
    (t_somebody - 0.5, (740, 1150, 1.8), 3.4),     # over to his face
    (t_whos - 0.3, (780, 1190, 1.5), 3.0),
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_wave, mood_vec("warm"), 1.0),
    (t_didnt, mood_vec("drifting"), 1.5),
    (t_look1, mood_vec("lonely"), 1.2),
    (t_did, mood_vec("awe"), 0.8),
    (t_gone, mood_vec("melancholy"), 1.2),
    (t_cold, mood_vec("uncanny"), 1.5),
    (t_somebody, mood_vec("warm"), 1.5),
    (t_whos, mood_vec("drifting"), 1.5),
])

BRIGHT = dict(top=(150, 190, 236), bot=(222, 234, 244), clouds=0.4, cloud_v=6.0, sun=0.6, sun_y=0.3, sun_r=30)
sky = Track([(0, SKY(**BRIGHT, drone=0.08), 0), (t_look1, SKY(**BRIGHT, drone=0.0), 1.0),
             (t_air, SKY(**BRIGHT, drone=0.03), 3.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=57,
            draw_hook=snail, under_hook=trail, pose_hook=wave,
            caption_avoid=[(0, 99, lambda t: (800, F - 140, CX + 40, F + 30))])
N.BLINKS = [b for b in N.BLINKS if not (t_please - 0.5 < b < t_horns)]
N.main("nigel_bane_ep057_waving.mp4")

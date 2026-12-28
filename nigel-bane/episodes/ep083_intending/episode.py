"""Day 83 — "intending" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III intending`).
The seed 1/4 (theme: what you plan something into; the owner's idea, 2026-12-28). Airs on New Year's Day, never named.
A seed blew in before the video starts; he is already on his hands and knees looking for it. "Help me find it. ...It's
on the floor somewhere. ...It was so small. ...But I saw it. I didn't imagine it." He crawls ("Not here. ...Not here."),
finds it, sits up and holds it up to us: "Look. ...A seed." "Somewhere in there, there's a whole tree. ...Or a flower.
...Or a weed. ...It doesn't know yet." He presses it into a crack between the floorboards: "I'm going to make it a tree.
...Tall. Straight up. Right by the window. ...I've decided." Lead: LOVE, with unease.
THE LINE: "You've probably already made plans for this year. ...It doesn't know about them yet."
C: "Help me find it."  T: is it real, will he find it? He does.  Ending: flat fact, then he pats the floor over it.
One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, SIT, smooth

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y

t_help, t_floor, t_seed1, t_small, t_but, t_didnt, t_not1, t_not2 = (T("help"), T("floor"), T("seed"), T("small"),
                                                                     T("but"), T("didn't"), T("not"), T("not", 2))
t_there, t_look, t_aseed, t_somewhere, t_doesnt, t_im, t_tall, t_straight = (T("there", 2), T("look"), T("seed", 2),
                                                                              T("somewhere", 2), T("doesn't"), T("i'm"),
                                                                              T("tall"), T("straight"))
t_window, t_decided, t_youve, t_it2, t_end = T("window"), TE("decided"), T("you've"), T("doesn't", 2), TE("yet", 2)

OXS = 160.0                          # where he ends up, sitting
X_SEED = OXS + 700.0                 # the seed, on the floor
X_CRACK = OXS + 690.0                # the crack between two boards he plants it in
PICK = t_there + 1.4                 # he picks it up
PLANT = TE("tree", 2) + 0.4          # it goes into the crack ("I'm going to make it a tree.")

# ------------------------------------------------------------------ the seed and the crack
def seed_shape(cr, x, y, s=1.0, ang=0.3, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    cr.move_to(-7, 0); cr.curve_to(-7, -5, 3, -6, 8, 0); cr.curve_to(3, 6, -7, 5, -7, 0); cr.close_path()
    cr.set_source_rgba(0.36, 0.28, 0.2, alpha); cr.fill_preserve()
    cr.set_source_rgba(*N.INK, 0.9 * alpha); cr.set_line_width(1.6); cr.stroke()
    cr.move_to(-3, -1.5); cr.line_to(3, -2.2); cr.set_source_rgba(1, 1, 1, 0.5 * alpha); cr.set_line_width(1.2); cr.stroke()
    cr.restore()

def under(cr, t, pose, env):
    # a crack between two floorboards, just under the floor line
    cr.move_to(X_CRACK - 7, F); cr.line_to(X_CRACK - 1.5, F + 16); cr.line_to(X_CRACK + 1.5, F + 16); cr.line_to(X_CRACK + 7, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.85); cr.fill()
    N.path(cr, N.sketch_pts([(X_CRACK, F + 16), (X_CRACK - 4, F + 60)], amp=0.6, sid=831, step=8)); N.stroke_ink(cr, 1.4, alpha=0.5)
    if t < PICK:                      # lying on the floor, tiny
        seed_shape(cr, X_SEED, F - 4, s=1.0, ang=0.2)

def over(cr, t, pose, env):
    if PICK <= t < PLANT + 0.5:
        hx, hy = pose["rhand"]
        x, y = hx + 6, hy - 9
        a = 1.0
        if t > PLANT - 0.4:          # pressed down into the crack
            u = smooth((t - (PLANT - 0.4)) / 0.6)
            x, y = x + (X_CRACK - x) * u, y + (F + 8 - y) * u
            a = 1.0 - smooth((t - PLANT) / 0.4)
        seed_shape(cr, x, y, s=1.3, ang=0.4, alpha=a)

# ------------------------------------------------------------------ poses (before x offset)
CRAWL = P(STAND, head=(600, 1225), neck=(482, 1305), hip=(330, 1380),
          lelb=(505, 1392), lhand=(528, 1472), relb=(555, 1385), rhand=(585, 1470),
          lknee=(360, 1468), lfoot=(225, 1476), rknee=(392, 1466), rfoot=(258, 1476),
          tilt=0.16, look=(0.6, 0.85), swing=0.0)
CRAWL_US = P(CRAWL, look=(0.0, 0.1), tilt=0.06)
CRAWL_SEE = P(CRAWL, look=(0.8, 0.8), eyescale=1.22, tilt=0.2)
CRAWL_REACH = P(CRAWL_SEE, relb=(640, 1400), rhand=(X_SEED - OXS - 6, 1468), eyescale=1.15)
SITH = P(SIT, head=(440, 1004), tilt=0.04, look=(0.0, 0.0), lelb=(380, 1330), lhand=(338, 1462),
         relb=(560, 1215), rhand=(612, 1140))                          # holding the seed up, out to the side
SITH_SEED = P(SITH, look=(0.75, 0.5), tilt=0.12)
SIT_PLANT = P(SIT, head=(470, 1030), neck=(470, 1200), tilt=0.12, look=(0.8, 0.7), lelb=(380, 1330), lhand=(338, 1462),
              relb=(610, 1330), rhand=(X_CRACK - OXS - 4, 1468))
SIT_UPHAND = P(SIT, head=(448, 1000), tilt=0.15, look=(0.8, -0.75), lelb=(380, 1330), lhand=(338, 1462),
               relb=(585, 1150), rhand=(650, 1040), finger=1.0)
SIT_DECIDED = P(SIT, head=(442, 1004), tilt=0.02, look=(0.0, 0.0), lelb=(380, 1330), lhand=(338, 1462),
                relb=(600, 1320), rhand=(X_CRACK - OXS - 4, 1462))
SIT_US = P(SIT_DECIDED, relb=(522, 1262), rhand=(560, 1272))
SIT_SOFT = P(SIT_US, shut=0.2, tilt=0.06)
SIT_CRACK = P(SIT_DECIDED, look=(0.8, 0.75), tilt=0.12)

pose_track = Track([
    (0, KNOCK, 0),
    (t_help - 0.3, CRAWL, 1.0),                    # already down: on his hands and knees
    (t_but - 0.3, CRAWL_US, 1.0),                  # "But I saw it. I didn't imagine it."
    (t_not1 - 0.5, CRAWL, 0.9),                    # "Not here."
    (t_there - 0.3, CRAWL_SEE, 0.4),               # "There."
    (t_there + 0.6, CRAWL_REACH, 0.8),             # fingertip to it
    (PICK + 0.2, SITH, 1.4),                       # up, sitting, holding it up to us: "Look."
    (t_somewhere - 0.3, SITH_SEED, 1.0),           # looking at it
    (t_doesnt - 0.2, SITH, 1.0),                   # "It doesn't know yet."
    (t_im - 0.2, SIT_PLANT, 1.4),                  # pressing it into the crack
    (t_tall - 0.3, SIT_UPHAND, 1.2),               # "Tall. Straight up. Right by the window."
    (t_decided - 0.3, SIT_DECIDED, 0.8),           # hand on the floor over it: "I've decided."
    (t_youve - 0.4, SIT_US, 1.0),                  # to us
    (t_it2 - 0.3, SIT_CRACK, 1.0),                 # "It doesn't know about them yet."
])

PATS = [t_decided + 0.5, t_decided + 1.1, t_not1 + 0.45, t_not2 + 0.45, t_end + 0.15]
def pose_hook(t, p):
    p = dict(p)
    v = abs(x_track.at(t + 0.05) - x_track.at(t - 0.05)) / 0.1
    if v > 5 and p["hip"][1] > 1350:              # crawling: hands and knees shuffle in turn
        ph = t * 6.0
        for k, d in (("lhand", 0), ("rhand", math.pi), ("lknee", math.pi), ("rknee", 0)):
            x, y = p[k]; p[k] = (x + 14 * math.sin(ph + d), y - 6 * max(0.0, math.sin(ph + d)))
    for tp in PATS:                                # a soft pat on the floor
        u = (t - tp + 0.18) / 0.36
        if 0 <= u <= 1:
            x, y = p["rhand"]; p["rhand"] = (x, y - 16 * math.sin(math.pi * u)); break
    return p

x_track = Track([(0, -150.0, 0), (t_help, -150.0, 0.1), (t_help + 0.3, -20.0, t_small - t_help),
                 (t_not1 - 0.8, 60.0, 1.4), (t_not2 - 0.9, 130.0, 1.6), (t_not2 + 1.2, OXS, 2.0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
def cam_x(t):
    return x_track.at(t)
cam_track = Track([
    (0, (-150 + 470, 880, 1.6), 0),
    (t_help + 0.1, (420, 1230, 1.25), 2.4),            # down to the floor with him
    (t_floor + 0.5, (560, 1240, 1.28), 7.0),            # along the floor as he crawls
    (t_not1 - 0.6, (660, 1250, 1.3), 2.6),
    (t_not2 - 0.6, (760, 1260, 1.35), 2.6),
    (t_there - 0.4, (X_SEED - 80, 1360, 2.3), 1.4),    # in on the seed
    (PICK + 0.4, (OXS + 540, 1110, 2.1), 2.0),         # him, holding it up to us
    (t_im - 0.4, (OXS + 620, 1290, 1.7), 2.4),         # the crack as he plants it
    (t_tall + 0.2, (OXS + 560, 960, 1.25), 2.8),       # out and up: him and the window
    (t_decided - 0.6, (OXS + 580, 1250, 1.55), 2.4),   # down to his hand on the floor
    (t_youve - 0.5, (OXS + 470, 1080, 1.9), 3.0),      # close for the line
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_help, mood_vec("unease"), 1.0),
    (t_but, mood_vec("lonely"), 1.5),
    (t_not1, mood_vec("unease"), 1.2),
    (t_there, mood_vec("awe"), 0.6),
    (t_look, mood_vec("warm"), 1.2),
    (t_somewhere, mood_vec("drifting"), 1.5),
    (t_im, mood_vec("warm"), 1.5),
    (t_youve, mood_vec("uncanny"), 1.5),
    (t_it2, mood_vec("drifting"), 1.5),
])

MORNING = dict(top=(176, 196, 222), bot=(238, 228, 216), clouds=0.5, cloud_v=4.0, sun=0.45, sun_y=0.7, sun_r=28,
               snow=0.15, snow_pile=0.5)
env_track = Track([(0, SKY(**MORNING, drone=0.03), 0)])

SFX = [(tp, "knock_far", 0.07, 0.2) for tp in PATS]

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=83,
            under_hook=under, draw_hook=over, pose_hook=pose_hook, sfx=SFX, tail=0.9,
            caption_avoid=[(t_there - 1.0, t_end + 1, lambda t: (X_CRACK - 60, F - 60, X_SEED + 60, F + 40))])
N.main("nigel_bane_ep083_intending.mp4")

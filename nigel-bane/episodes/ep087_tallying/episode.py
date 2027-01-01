"""Day 87 — "tallying" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII II tallying`).
The same day 1/4 (Chapter 3 landing; theme: a life made of the same day). Morning. He scratches today's mark, the
87th, and steps back: every mark is the same line. The little plant by the window (from the seed arc) is named. Which
line was the day it flowered? He searches the marks, close, and can't tell; while the camera is on the tally the
plant goes; he turns: gone. Lead: FEAR.
THE LINE: "Most of your days end up like that. ...Even the ones where something left."
C: "Watch my hand. ...That's today."  T (fear): will he find its day? No, and while he looks, it goes.
R: caught ("You just tried to remember last Tuesday. ...Didn't you.")
Ending: admission + action ("Not this one.": he scratches a small notch beside today's mark).
Unsettling: the plant gone in the second we looked away.  Lift (implied): he marks this day anyway.
One continuous shot; the plant leaves while the camera is close on the tally (the way the clock went, D82).
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth
from plant import stem_points, draw_plant, draw_crack

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
OX = 120.0
X_CRACK = 850.0

t_watch, t_thats, t_one, t_87, t_theyre, t_theres, t_grew, t_flowered = (T("watch"), T("that's"), T("one"),
                                                                        T("eighty-seven"), T("they're"), T("there's"),
                                                                        T("grew"), T("flowered"))
t_which, t_this1, t_this2, t_cant, t_oh, t_gone, t_right, t_looked = (T("which"), T("this", 2), T("this", 3), T("can't"),
                                                                      T("oh"), T("gone"), T("right"), T("looked"))
t_by, t_you, t_didnt, t_most, t_even, t_not, t_end = (T("by", 2), T("you"), T("didn't"), T("most"), T("even"),
                                                      T("not"), TE("one", 4))
MARK = TE("hand") + 0.15                 # today's mark, scratched in the silence after "Watch my hand."
GONE = t_this2 - 0.3                     # the plant goes while the camera is close on the tally
NOTCH = t_not + 0.35                     # "Not this one.": a small notch beside today's mark
NOTCH_DUR = 0.55

# ------------------------------------------------------------------ the plant (as D86 left it), until it goes
def ang(s, t):
    a = -1.48 + 1.32 * smooth((s - 70) / 90.0) if s > 70 else -1.48
    return a + 0.025 * math.sin(t * 1.1 + s * 0.02)
LEAVES = [(1.0, 1, 0.9), (1.0, -1, 0.9), (0.82, 1, 0.85), (0.66, -1, 0.85), (0.52, 1, 0.85), (0.40, -1, 0.85)]
FLOWERS = [(1.0, 1.5, 1.0), (0.88, 1.2, 1.0), (0.75, 1.1, 1.0)]

def under(cr, t, pose, env):
    draw_crack(cr, X_CRACK, F)
    if t < GONE:
        draw_plant(cr, stem_points(X_CRACK, F - 2, 390.0, lambda s: ang(s, t), n=40), leaves=LEAVES,
                   flowers=FLOWERS, width=5.4)

# ------------------------------------------------------------------ the notch beside today's mark
(MX0, MY0), (MX1, MY1) = N.tally_mark(86)
NA, NB = (MX1 + 16, MY0 + 46), (MX1 + 36, MY0 + 10)      # a short tick to the right of the top of today's line

def notch_tip(t):
    u = smooth((t - NOTCH) / NOTCH_DUR)
    return (NA[0] + (NB[0] - NA[0]) * u, NA[1] + (NB[1] - NA[1]) * u), u

def draw(cr, t, pose, env):
    tip, u = notch_tip(t)
    if u > 0:
        N.path(cr, N.sketch_pts([NA, tip], amp=0.8, sid=877, step=6)); N.stroke_ink(cr, 6.0)

def hook(t, p):
    # his left hand scratches the notch, the same way the engine moves it for a tally mark
    w = smooth((t - NOTCH + 0.4) / 0.4) * (1 - smooth((t - NOTCH - NOTCH_DUR - 0.2) / 0.5))
    if w > 0.001:
        tip, _ = notch_tip(t)
        sh = N.lerp(p["neck"], p["hip"], 0.14)
        elb = (tip[0] + 78, max(tip[1] + 62, sh[1] + 40))
        p["lhand"] = N.lerp(p["lhand"], tip, w)
        p["lelb"] = N.lerp(p["lelb"], elb, w)
        p["look"] = N.lerp(p["look"], (-0.85, 0.1), w)
        p["tilt"] = N.lerp(p["tilt"], -0.1, w)
    return p

# ------------------------------------------------------------------ poses (before OX)
WALL = P(STAND, look=(-0.85, 0.1), tilt=-0.08, swing=0.0)                  # looking at the tally
WALL_UP = P(WALL, look=(-0.85, -0.25), eyescale=1.05)
WALL_FINGER = P(WALL, lelb=(372, 1050), lhand=(322, 1000))     # finger out to the marks (he has stepped left)
WALL_FINGER2 = P(WALL, lelb=(368, 1080), lhand=(318, 1062), look=(-0.85, 0.25))
US = P(STAND, look=(0.0, 0.05), swing=0.0)
PLANT = P(STAND, relb=(545, 1065), rhand=(640, 1090), finger=1.0, look=(0.85, 0.45), tilt=0.08, swing=0.0)
PLANT_LOOK = P(STAND, look=(0.85, 0.5), tilt=0.08, swing=0.0)
TURN = P(STAND, look=(0.9, 0.45), tilt=0.1, eyescale=1.25, swing=0.0)
EMPTY = P(STAND, lelb=(420, 1110), lhand=(440, 1190), relb=(500, 1110), rhand=(520, 1190), look=(0.6, 0.75),
          tilt=0.12, eyescale=1.1, swing=0.0)
US_CLOSE = P(US, eyescale=1.08)
US_SOFT = P(US, shut=0.2, tilt=0.05)

pose_track = Track([
    (0, KNOCK, 0),
    (t_watch - 0.3, P(WALL, lhand=(380, 1150)), 0.8),  # turns to the wall: "Watch my hand."
    (MARK + 1.0, WALL, 0.6),
    (t_thats - 0.1, P(US, look=(-0.3, 0.05)), 0.9),     # "That's today."
    (t_one - 0.2, WALL_UP, 1.0),                        # "One line, for every day I've been here."
    (t_87 - 0.2, WALL, 0.8),
    (t_theyre - 0.2, US, 1.0),                          # "They're all the same line."
    (t_theres - 0.3, PLANT, 1.0),                       # "There's a little plant, by the window."
    (t_grew - 0.2, PLANT_LOOK, 1.0),
    (t_which - 0.4, WALL_FINGER, 1.1),                  # back to the marks: "Which line was that?"
    (t_this1 - 0.2, P(WALL_FINGER, lhand=(335, 1010)), 0.9),
    (t_this2 - 0.3, WALL_FINGER2, 0.9),
    (t_cant - 0.3, WALL, 0.9),                          # "I can't tell."
    (t_oh - 0.9, TURN, 0.8),                            # he turns: "...Oh."
    (t_gone - 0.2, EMPTY, 1.0),                         # "It's gone."
    (t_looked - 0.3, P(EMPTY, look=(0.5, 0.6)), 1.0),
    (t_by - 0.3, WALL, 1.2),                            # "By tomorrow, today will look like all the others."
    (t_you - 0.3, US_CLOSE, 1.0),                       # "You just tried to remember last Tuesday."
    (t_most - 0.3, US, 1.0),
    (t_even - 0.3, US_SOFT, 1.0),
    (t_not - 0.6, WALL, 0.7),                           # "Not this one."
])
x_track = Track([(0, OX, 0), (t_which - 0.4, OX - 90, 1.4), (t_oh - 0.6, OX + 40, 1.2), (t_gone + 0.2, OX + 90, 1.4),
                 (t_by - 0.5, OX, 1.6)])

# ------------------------------------------------------------------ camera: ONE continuous shot
TALLY_WIDE = (360, 1000, 1.3)
TALLY_CLOSE = (350, 1030, 1.75)
ROOM = (600, 1050, 1.08)
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_watch - 0.1, (470, 1020, 1.7), 1.8),          # his hand at the wall
    (t_one - 0.2, TALLY_WIDE, 2.4),                  # all the lines
    (t_theres - 0.4, ROOM, 2.6),                     # out: him, the tally, the plant by the window
    (t_grew - 0.2, (720, 1180, 1.4), 2.4),           # the plant, and him beside it
    (t_which - 0.3, TALLY_CLOSE, 2.4),               # close on the marks (the plant is out of shot)
    (t_cant + 0.6, ROOM, 2.0),                       # back out as he turns: the floor is empty
    (t_gone + 0.6, (760, 1260, 1.5), 2.4),           # the empty crack
    (t_by - 0.2, (470, 1000, 1.45), 2.4),            # him and the wall
    (t_you - 0.2, (OX + 455, 860, 1.85), 2.6),       # close for the caught line
    (t_not - 0.8, (470, 1000, 1.6), 1.8),            # the notch
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_one, mood_vec("drifting"), 1.5),
    (t_theres, mood_vec("warm"), 1.5),
    (t_which, mood_vec("curious"), 1.2),
    (t_cant, mood_vec("unease"), 1.2),
    (t_oh, mood_vec("uncanny"), 0.8),
    (t_gone, mood_vec("lonely"), 1.5),
    (t_you, mood_vec("unease"), 1.5),
    (t_even, mood_vec("melancholy"), 1.5),
    (t_not, mood_vec("warm"), 1.2),
])

MORNING = dict(top=(170, 200, 232), bot=(240, 232, 216), clouds=0.4, cloud_v=4.0, sun=0.75, sun_y=0.5, sun_r=30,
               snow_pile=0.3)
env_track = Track([(0, SKY(**MORNING, drone=0.02), 0), (GONE, SKY(**MORNING, drone=0.0), 2.0),
                   (t_oh + 2.0, SKY(**MORNING, drone=0.02), 3.0)])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=86,
            tally_new=[(MARK, 0.7)], sfx=[(MARK, "scratch", 0.8), (NOTCH, "scratch", 0.22)],
            under_hook=under, draw_hook=draw, pose_hook=hook, tail=1.5,
            caption_avoid=[(0, GONE, lambda t: (640, 1050, 870, F + 20))])
N.main("nigel_bane_ep087_tallying.mp4")

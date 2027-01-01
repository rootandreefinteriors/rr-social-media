"""Day 88 — "choosing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III choosing`).
The same day 2/4 (Chapter 3 landing; theme: a life made of the same day). Day. He stands at the tally, one line for
every day, and asks the viewer to pick one ("Point to one. ...Any of them."). If he could keep one day and have it
again forever, the viewer chooses. He walks his hand slowly along the marks ("Here? ...Here? ...Here."), as if he can
see where you point. The day you picked: he can't remember it; nothing happened; "I think I just knocked. ...And
somebody was there." His eyes go gold (the first full gold). Lead: LOVE.
THE LINE / ENDING (flat fact): "If you got to keep one day forever, it probably wouldn't be a big one. ...It'd be one
you didn't know was good. ...While you were in it."
C: "Point to one. ...Any of them."  T (love): what's in the day you chose for him? Nothing, and it's enough.
R: the swap (the viewer chooses for him).  Unsettling: he seems to see where you point.  Lift: the gold.
One continuous shot. D87's small notch beside the 87th mark stays on the wall.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth, lerp

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y

t_point, t_any, t_these, t_if, t_choose, t_slowly = (T("point"), T("any"), T("these"), T("if"), T("choose"),
                                                     T("slowly"))
t_here1, t_here2, t_here3, t_okay, t_this, t_dont = (T("here"), T("here", 2), T("here", 3), T("okay"), T("this"),
                                                     T("don't"))
t_knocked, t_somebody, t_there, t_keep2, t_if2, t_itd, t_while, t_end = (T("knocked"), T("somebody"), T("there", 2),
                                                                         T("i'd"), T("if", 2), T("it'd"), T("while"),
                                                                         TE("it", 3))

def mark_mid(i):
    (ax, ay), (bx, by) = N.tally_mark(i)
    return ((ax + bx) / 2, (ay + by) / 2 - 18)

STOPS = [(t_slowly + 0.2, mark_mid(12)), (t_here1, mark_mid(17)), (t_here2, mark_mid(56)), (t_here3, mark_mid(38))]
CHOSEN = mark_mid(38)

def finger_at(t):
    if t <= STOPS[0][0]:
        return STOPS[0][1]
    for (t0, p0), (t1, p1) in zip(STOPS, STOPS[1:]):
        if t <= t1:
            u = smooth((t - t0) / (t1 - t0))
            return lerp(p0, p1, u)
    return CHOSEN

def hand_weight(t):
    on1 = smooth((t - (t_slowly - 0.5)) / 0.7) * (1 - smooth((t - (t_dont - 0.4)) / 0.7))
    on2 = smooth((t - (t_keep2 - 0.6)) / 0.6) * (1 - smooth((t - (t_if2 - 0.2)) / 0.7))
    return max(on1, on2)

def hook(t, p):
    w = hand_weight(t)
    if w > 0.001:
        tip = finger_at(t)
        sh = lerp(p["neck"], p["hip"], 0.14)
        elb = (tip[0] + 80, max(tip[1] + 70, sh[1] + 50))
        p["lhand"] = lerp(p["lhand"], tip, w)
        p["lelb"] = lerp(p["lelb"], elb, w)
    return p

# D87's notch beside the 87th mark stays
(MX0, MY0), (MX1, MY1) = N.tally_mark(86)
NA, NB = (MX1 + 16, MY0 + 46), (MX1 + 36, MY0 + 10)
def draw(cr, t, pose, env):
    N.path(cr, N.sketch_pts([NA, NB], amp=0.8, sid=877, step=6)); N.stroke_ink(cr, 6.0)

# body offset: keep him just to the right of where his hand is on the wall
def body_for(tip):
    return tip[0] + 225 - 450
x_track = Track([
    (0, 160.0, 0),
    (t_point + 0.3, body_for(mark_mid(12)) + 30, 2.6),      # over to the start of the marks
    (STOPS[1][0] - 2.0, body_for(mark_mid(17)), 2.0),
    (STOPS[2][0] - 2.4, body_for(mark_mid(56)), 2.4),
    (STOPS[3][0] - 3.2, body_for(CHOSEN), 3.2),
])

WALL = P(STAND, look=(-0.85, 0.1), tilt=-0.08, swing=0.0)
WALL_US = P(STAND, look=(-0.3, 0.0), tilt=-0.03, swing=0.0)
US = P(STAND, look=(0.0, 0.05), swing=0.0)
HERE = P(WALL, look=(-0.2, 0.05), tilt=-0.02, eyescale=1.08)      # glancing at us: "Here?"
US_CLOSE = P(US, eyescale=1.08)
US_SOFT = P(US, shut=0.2, tilt=0.05)
US_WARM = P(US, eyescale=1.12, tilt=0.04)

pose_track = Track([
    (0, KNOCK, 0),
    (t_point - 0.2, WALL_US, 0.8),                 # "Point to one. ...Any of them."
    (t_these - 0.3, WALL, 1.0),                    # "These are my days. One line for each."
    (t_if - 0.3, P(WALL, look=(-0.85, -0.2)), 1.2),
    (t_choose - 0.3, WALL_US, 0.9),                # "You choose."
    (t_slowly - 0.3, WALL, 0.9),                   # "I'll go slowly."
    (t_here1 - 0.2, HERE, 0.6), (t_here1 + 1.0, WALL, 0.6),
    (t_here2 - 0.2, HERE, 0.6), (t_here2 + 1.0, WALL, 0.6),
    (t_here3 - 0.3, P(HERE, eyescale=1.15), 0.6),  # "Here."
    (t_this - 0.3, WALL, 0.9),                     # "This one."
    (t_dont - 0.3, US, 1.0),                       # "I don't remember it."
    (t_knocked - 0.6, P(US, look=(-0.2, -0.1)), 1.0),
    (t_somebody - 0.3, US_CLOSE, 1.0),             # "And somebody was there."
    (t_keep2 - 0.5, WALL, 1.0),                    # "I'd keep this one."
    (t_if2 - 0.3, US_WARM, 1.0),                   # to us
    (t_while - 0.4, US_SOFT, 1.0),
])

CH = CHOSEN
cam_track = Track([
    (0, (160 + 470, 880, 1.6), 0),
    (t_point + 0.2, (430, 990, 1.45), 2.4),        # the wall of marks, him beside it
    (t_these + 0.2, (380, 1020, 1.25), 2.8),       # all of them
    (t_slowly - 0.2, (430, 1000, 1.45), 2.4),       # following his hand
    (t_here2 - 1.2, (420, 1000, 1.5), 2.6),
    (t_this - 0.2, (CH[0] + 80, CH[1] - 40, 1.85), 2.2),   # the one you picked, and his face
    (t_dont - 0.2, (body_for(CH) + 455, 870, 1.8), 2.4),   # close on him
    (t_keep2 - 0.6, (CH[0] + 90, 990, 1.45), 2.2),         # "I'd keep this one."
    (t_if2 - 0.2, (body_for(CH) + 455, 860, 1.9), 2.6),    # close for the line
    (t_end - 1.0, (body_for(CH) + 420, 930, 1.5), 3.0),    # a little out at the end
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_these, mood_vec("drifting"), 1.5),
    (t_slowly, mood_vec("curious"), 1.2),
    (t_here3, mood_vec("uncanny"), 1.0),
    (t_dont, mood_vec("drifting"), 1.5),
    (t_there - 0.2, mood_vec("hope"), 1.8),        # the first full gold: "And somebody was there."
    (t_if2, mood_vec("warm"), 2.0),
    (t_while, mood_vec("hope"), 1.5),
])

DAY = dict(top=(160, 196, 234), bot=(236, 234, 224), clouds=0.5, cloud_v=3.0, sun=0.7, sun_y=0.42, sun_r=30,
           snow_pile=0.25)
env_track = Track([(0, SKY(**DAY, drone=0.02), 0)])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=88,
            draw_hook=draw, pose_hook=hook, tail=1.0)
N.main("nigel_bane_ep088_choosing.mp4")

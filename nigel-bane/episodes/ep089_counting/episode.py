"""Day 89 — "counting" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIII counting`).
The same day 3/4 (Chapter 3 landing; theme: a life made of the same day). Dusk going to dark: the light leaving the
window is the measure, moving all episode. He sits on the floor, away from the tally, and won't draw today's mark:
"Nothing happened today. ...I didn't do anything. ...I just sat here. ...I don't think it counts." He asks the viewer
to say the number for him and waits through the silence; "Okay. ...Okay." He gets up, goes to the wall and scratches
the 89th mark in the last of the light. Lead: FEAR (he has lost hope) -> LOVE (the viewer gets him up).
THE LINE: "Some days, all you'll do is get to the end of it. ...That still counts."
C: "Sit down with me. ...Away from the wall."  T (fear -> love): will he draw it before the light's gone? He does.
R: the test ("Say it for me. ...The number. ...Go on.", a silence)   Ending: action (he scratches it: "Eighty-nine.")
Unsettling: flat, ready to let a day not count; he seems to hear you.  Lift: the mark, in the last light.
One continuous shot. D87's small notch beside the 87th mark stays on the wall.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, SIT_CAM, smooth

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
OX_SIT = 330.0          # sitting, well away from the tally
OX_WALL = 190.0         # standing beside the tally (the 89th mark is at x ~514)

t_sit, t_away, t_theres, t_havent, t_nothing, t_didnt, t_sat, t_dont = (T("sit"), T("away"), T("there's"),
                                                                        T("haven't"), T("nothing"), T("didn't"),
                                                                        T("sat"), T("don't"))
t_dark, t_when, t_say, t_number, t_go, t_ok1, t_ok2, t_some = (T("dark"), T("when"), T("say"), T("number"), T("go"),
                                                               T("okay"), T("okay", 2), T("some"))
t_still, t_89, t_end = T("still"), T("eighty-nine"), TE("eighty-nine")
MARK = TE("counts", 2) + 0.2            # scratched in the beat after "That still counts."
STAND_UP = TE("okay") + 0.1
ARRIVE = t_some + 3.2

# D87's notch beside the 87th mark stays
(MX0, MY0), (MX1, MY1) = N.tally_mark(86)
NA, NB = (MX1 + 16, MY0 + 46), (MX1 + 36, MY0 + 10)
def draw(cr, t, pose, env):
    N.path(cr, N.sketch_pts([NA, NB], amp=0.8, sid=877, step=6)); N.stroke_ink(cr, 6.0)

# ------------------------------------------------------------------ poses (before offset)
SITB = P(SIT_CAM, lelb=(392, 1330), lhand=(372, 1462), relb=(522, 1262), rhand=(560, 1272))     # as D85
SITB_THUMB = P(SITB, lelb=(372, 1240), lhand=(318, 1210), look=(-0.5, 0.0))   # a small point back at the wall
SITB_DOWN = P(SITB, look=(0.1, 0.55), tilt=-0.08, shut=0.3)
SITB_SAD = P(SITB, shut=0.4, tilt=-0.05, look=(0.0, 0.2))
SITB_US = P(SITB, look=(0.0, 0.0))
SITB_WINDOW = P(SITB, head=(452, 1000), look=(0.75, -0.85), tilt=0.1)
SITB_WAIT = P(SITB_US, eyescale=1.1)
SITB_HEAR = P(SITB_US, eyescale=1.15, tilt=0.06, shut=0.0)
WALL = P(STAND, look=(-0.85, 0.1), tilt=-0.08, swing=0.0)
US_TIRED = P(STAND, look=(-0.2, 0.05), shut=0.25, swing=0.0)
US = P(STAND, look=(0.0, 0.05), swing=0.0, shut=0.1)

pose_track = Track([
    (0, KNOCK, 0),
    (t_sit - 0.2, P(STAND, look=(0.0, 0.3)), 0.5),
    (t_sit + 0.4, SITB_US, 1.5),                   # down on the floor: "Sit down with me."
    (t_away - 0.2, SITB_THUMB, 0.9),               # "...Away from the wall."
    (t_theres + 0.6, SITB_THUMB, 0.2),
    (t_havent - 0.3, SITB_DOWN, 1.0),              # "I haven't drawn today's."
    (t_nothing - 0.2, SITB_US, 1.0),               # "Nothing happened today."
    (t_sat - 0.3, SITB_SAD, 1.0),                  # "I just sat here."
    (t_dont - 0.2, SITB_DOWN, 1.0),                # "I don't think it counts."
    (t_dark - 0.6, SITB_WINDOW, 1.2),              # "It's getting dark."
    (t_when - 0.2, SITB_SAD, 1.2),                 # "When it's dark, today's over."
    (t_say - 0.4, SITB_US, 1.0),                   # "Say it for me. ...The number. ...Go on."
    (t_go + 0.2, SITB_WAIT, 1.0),                  # he waits
    (t_ok1 - 0.3, SITB_HEAR, 0.6),                 # "Okay."
    (STAND_UP, P(STAND, look=(-0.4, 0.1), swing=0.0), 1.4),   # he gets up
    (t_ok2 + 0.2, P(STAND, look=(-0.8, 0.1)), 0.8),           # "Okay." and he goes to the wall
    (ARRIVE, WALL, 0.8),
    (t_still - 0.4, US_TIRED, 0.8),                # "That still counts."
    (MARK - 0.2, WALL, 0.5),
    (t_89 + 0.3, US, 1.0),                         # "Eighty-nine."
])
x_track = Track([(0, OX_SIT, 0), (t_ok2 + 0.3, OX_SIT, 0.1), (ARRIVE - 0.3, OX_WALL, t_some + 3.0 - t_ok2 - 0.6)])

# ------------------------------------------------------------------ camera: ONE continuous shot
SITFACE = (OX_SIT + 440, 1060, 1.8)
cam_track = Track([
    (0, (OX_SIT + 470, 880, 1.6), 0),
    (t_sit + 0.2, (640, 1120, 1.35), 2.4),         # him on the floor, the tally on the wall behind/left
    (t_havent - 0.2, SITFACE, 2.6),                # his face
    (t_dark - 0.8, (760, 950, 1.15), 3.0),         # out: him, the darkening window
    (t_say - 0.6, SITFACE, 2.4),                   # close: "Say it for me."
    (t_ok2 - 0.2, (560, 1040, 1.2), 2.6),          # out as he gets up and goes to the wall
    (MARK - 1.2, (520, 1010, 1.6), 1.8),           # the mark going on
    (t_89 + 0.2, (560, 960, 1.4), 2.0),
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_sit, mood_vec("melancholy"), 1.5),
    (t_nothing, mood_vec("lonely"), 1.5),
    (t_dont, mood_vec("void"), 2.0),
    (t_dark, mood_vec("lonely"), 1.5),
    (t_say, mood_vec("drifting"), 1.5),
    (t_ok1, mood_vec("warm"), 1.5),
    (t_some, mood_vec("drifting"), 1.5),
    (t_89, mood_vec("warm"), 1.2),
])

DUSK = SKY(top=(204, 150, 120), bot=(244, 204, 160), clouds=0.5, cloud_v=3.0, sun=0.7, sun_y=0.8, sun_r=28,
           drone=0.02)
LATE = SKY(top=(96, 84, 124), bot=(190, 136, 128), clouds=0.35, cloud_v=2.5, sun=0.25, sun_y=0.97, sun_r=28,
           stars=0.1, drone=0.02)
LAST = SKY(top=(40, 40, 82), bot=(92, 74, 110), clouds=0.2, cloud_v=2.0, sun=0.0, sun_y=1.0, sun_r=28,
           stars=0.45, drone=0.01)
NIGHT = SKY(top=(12, 18, 50), bot=(30, 36, 78), stars=0.8, clouds=0.12, cloud_v=1.0, drone=0.0)
env_track = Track([(0, DUSK, 0), (t_sit, LATE, t_dark - t_sit), (t_dark, LAST, MARK - t_dark),
                   (MARK + 0.8, NIGHT, 1.8)])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=88,
            tally_new=[(MARK, 0.75)], sfx=[(MARK, "scratch", 0.8)], draw_hook=draw, tail=1.2)
N.main("nigel_bane_ep089_counting.mp4")

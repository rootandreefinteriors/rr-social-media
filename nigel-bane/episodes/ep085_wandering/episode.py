"""Day 85 — "wandering" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII wandering`).
The seed 3/4 (theme: what you plan something into). He held the sprout straight too long; this morning it lay flat on
the floor. He thinks he broke it. He sits with his back to it: "Don't look at it. ...Look at me." While he talks to us,
behind him, where we can see it and he can't, it lifts off the floor and grows its own way, up toward the window. "It's
very quiet back there. ...Don't tell me. ...You're looking at it. ...Aren't you." He turns: "...Oh." The first gold in
his eyes. Lead: FEAR (he's given up) -> hope back.
THE LINE / ENDING: "It was waiting for me to stop. ...Is there something you keep standing over?" (question)
C: "Don't look at it. ...Look at me."  T: will it come back? The viewer sees it before he does.
One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, SIT, SIT_CAM, smooth
from plant import stem_points, draw_plant, draw_crack

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
OX = 560.0
X_CRACK = 850.0

t_dont, t_look, t_theres, t_tried, t_this, t_ithink, t_so, t_iwanted = (T("don't"), T("look", 2), T("there's"),
                                                                        T("tried"), T("this"), T("think"), T("so"),
                                                                        T("wanted"))
t_quiet, t_dont2, t_youre, t_arent, t_oh, t_itwas, t_is, t_end = (T("quiet"), T("don't", 2), T("you're"), T("aren't"),
                                                                  T("oh"), T("waiting"), T("is", 2), TE("over"))
GROW0 = TE("was", 2) + 0.3              # it starts to lift, in the silence after "...I never asked what it was."
GROW1 = t_oh - 0.6                   # fully up by the time he turns
TURN = t_oh - 0.5

# ------------------------------------------------------------------ the plant: flat on the floor, then up on its own
def plant_pts(t):
    g = smooth(max(0.0, min(1.0, (t - GROW0) / (GROW1 - GROW0))))
    L = 130.0 + 260.0 * g
    def ang(s):
        a = -1.48                                         # lying flat, pointing away from him
        if s > 70:
            a += 1.32 * smooth((s - 70) / 90.0) * smooth(min(1.0, g * 1.3))
        return a + 0.03 * math.sin(t * 1.3 + s * 0.02) * g   # a breath of movement once it's up
    return stem_points(X_CRACK, F - 2, L, ang, n=36), g

def under(cr, t, pose, env):
    draw_crack(cr, X_CRACK, F)
    pts, g = plant_pts(t)
    leaves = [(1.0, 1, 0.6 + 0.3 * g), (1.0, -1, 0.6 + 0.3 * g)]
    for k, (u, side) in enumerate([(0.82, 1), (0.66, -1), (0.52, 1), (0.40, -1)]):
        sz = max(0.0, min(1.0, g * 4 - k * 0.6))
        if sz > 0.05:
            leaves.append((u, side, 0.85 * sz))
    draw_plant(cr, pts, leaves=leaves, width=4.2 + 1.2 * g)

# ------------------------------------------------------------------ poses (before OX): sitting, facing us, the plant at his back
SITB = P(SIT_CAM, lelb=(392, 1330), lhand=(372, 1462), relb=(522, 1262), rhand=(560, 1272))
SITB_THUMB = P(SITB, lelb=(372, 1240), lhand=(318, 1210), look=(-0.3, 0.05))   # a small point back over his shoulder
SITB_DOWN = P(SITB, look=(0.1, 0.55), tilt=-0.08, shut=0.25)
SITB_SAD = P(SITB, shut=0.35, tilt=-0.05, look=(0.0, 0.2))
SITB_AWAY = P(SITB, look=(0.75, 0.05), tilt=0.06)
SITB_SIDE = P(SITB, look=(-0.55, 0.0))                 # his eyes slide toward it; his head doesn't turn
SITB_US = P(SITB, look=(0.0, 0.0), eyescale=1.08)
SITB_TURN = P(SITB, head=(418, 1000), look=(-0.9, -0.55), tilt=-0.14, eyescale=1.25)
SITB_SOFT = P(SITB_US, shut=0.18, tilt=0.06)

pose_track = Track([
    (0, KNOCK, 0),
    (t_dont - 0.2, P(STAND, look=(0.0, 0.3)), 0.5),
    (t_dont + 0.4, SITB_US, 1.4),                  # down on the floor, facing us: "Don't look at it. ...Look at me."
    (t_theres - 0.2, SITB_THUMB, 0.9),             # "There's a little plant behind me."
    (t_tried - 0.3, SITB_DOWN, 1.0),               # "I tried to make it grow straight."
    (t_ithink - 0.2, SITB_SAD, 1.0),               # "I think I broke it."
    (t_so - 0.2, SITB_AWAY, 1.0),                  # "So I'm not going to look at it anymore."
    (t_iwanted - 0.3, SITB_SAD, 1.2),              # "I wanted it to be a tree so badly..."
    (t_quiet - 0.4, SITB_SIDE, 1.0),               # "It's very quiet back there."
    (t_dont2 - 0.2, SITB_US, 0.8),                 # "Don't tell me."
    (t_youre - 0.2, P(SITB_US, eyescale=1.15), 0.8),   # "You're looking at it. ...Aren't you."
    (TURN, SITB_TURN, 0.7),                        # he turns: "...Oh."
    (t_itwas - 0.4, P(SITB_TURN, eyescale=1.1, look=(-0.8, -0.4)), 1.0),
    (t_is - 0.4, SITB_SOFT, 1.0),                  # to us: "Is there something you keep standing over?"
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (870, 1180, 1.35)                            # him, and the plant behind him
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_dont + 0.2, TWO, 2.4),
    (t_theres + 0.4, (820, 1320, 1.7), 2.4),       # the plant, lying flat
    (t_tried - 0.2, (OX + 450, 1080, 1.65), 2.6),  # his face
    (GROW0 - 1.0, (830, 1150, 1.4), 3.0),         # his face, with room behind him for what happens
    (TURN - 0.2, (840, 1040, 1.15), 2.4),          # out as he turns: it's up
    (t_is - 0.6, (OX + 450, 1060, 1.85), 3.0),     # close for the question
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_dont, mood_vec("melancholy"), 1.2),
    (t_ithink, mood_vec("lonely"), 1.5),
    (t_iwanted, mood_vec("melancholy"), 1.5),
    (t_quiet, mood_vec("drifting"), 1.5),
    (t_youre, mood_vec("uncanny"), 1.0),
    (TURN + 0.2, mood_vec("hope"), 0.5),           # the first gold
    (t_is, mood_vec("warm"), 2.5),
])

DAY = dict(top=(166, 194, 228), bot=(232, 232, 228), clouds=0.45, cloud_v=4.0, sun=0.55, sun_y=0.45, sun_r=28,
           snow_pile=0.35)
env_track = Track([(0, SKY(**DAY, drone=0.03), 0), (GROW0, SKY(**DAY, drone=0.0), 3.0)])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=85,
            under_hook=under, tail=1.5,
            caption_avoid=[(0, 99, lambda t: (X_CRACK - 200, F - 360, X_CRACK + 40, F + 30))])
N.main("nigel_bane_ep085_wandering.mp4")

"""Day 83 — "enduring" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III enduring`).
The cold 1/4 (theme: getting through). Airs on New Year's Day, never named. Morning, freezing, snow outside. Frost on the
inside of the window glass, creeping in from the corners; his breath shows. He rubs his hands, breathes on them, keeps
moving: if he stops, he slows. Partway he does slow; his eyes close; his hands stop (the scare). "No. ...Keep going."
Lead: FEAR (Nigel at stake: the cold).
THE LINE: "The hardest thing you've got through, probably nobody saw. ...You did it like this. ...One small thing.
Then the next."  Ending: admission ("I don't know how long it lasts. ...I'm not stopping to find out.").
C: "Rub your hands together. Like this. ...Faster."  T (fear): will he keep moving? He nearly stops, then goes on; the
frost stops short of the middle.  Bridge: he gets through the cold by doing the next small thing, and nobody sees it ->
the hardest thing you got through.  R: the test ("Are yours warm yet?", silence). One continuous shot.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth
from frost import draw_frost, draw_breath

N.setup()
T, TE = N.T, N.TE
OX = 80.0

t_rub, t_like, t_faster, t_cold, t_look, t_ice, t_inside, t_creep = (T("rub"), T("like"), T("faster"), T("cold"),
                                                                     T("look"), T("ice"), T("inside"), T("creeping"))
t_if, t_so, t_ijust, t_rub2, t_breathe, t_again, t_tired, t_no = (T("if"), T("so", 2), T("i", 4), T("rub", 2),
                                                                  T("breathe"), T("again"), T("tired"), T("no"))
t_keep, t_are, t_hardest, t_you, t_one, t_idk, t_im, t_end = (T("keep"), T("are"), T("hardest"), T("you"), T("one"),
                                                              T("i", 5), T("i'm", 2), TE("out", 2))
SLOW0, STOP = TE("tired") - 0.6, TE("tired") + 0.9     # he slows, then his hands stop
GO = t_no + 0.1                                         # "No." he starts again

# ------------------------------------------------------------------ rubbing his hands (speed 0..1 over time)
def rub_speed(t):
    if t < t_rub - 0.1:
        return 0.0
    if t < t_faster:
        return 0.55
    if t < t_breathe - 0.3:
        return 1.0
    if t < TE("them") + 0.6:
        return 0.0                                      # breathing on them
    if t < SLOW0:
        return 1.0
    if t < STOP:
        return max(0.0, 1.0 - (t - SLOW0) / (STOP - SLOW0))
    if t < GO:
        return 0.0
    return min(1.0, (t - GO) / 0.6)

def pose_hook(t, p):
    s = rub_speed(t)
    p = dict(p)
    if s > 0.01:                                        # palms sliding past each other
        ph = math.sin(t * (9 + 9 * s)) * 13 * min(1.0, s * 1.5)
        lx, ly = p["lhand"]; rx, ry = p["rhand"]
        p["lhand"] = (lx + ph, ly - abs(ph) * 0.2); p["rhand"] = (rx - ph, ry + abs(ph) * 0.2)
    if not (STOP - 0.3 < t < GO):                       # a shiver, all the time he isn't nodding off
        hx, hy = p["head"]; p["head"] = (hx + 1.1 * math.sin(t * 31), hy)
    return p

# ------------------------------------------------------------------ poses (before OX): standing left of the window
RUB = P(STAND, lelb=(400, 1110), lhand=(452, 1066), relb=(508, 1110), rhand=(470, 1066), look=(0.0, 0.1),
        tilt=0.02, swing=0.0)
RUB_US = P(RUB, look=(0.0, 0.0))
RUB_WIN = P(RUB, head=(468, 766), look=(0.85, -0.8), tilt=0.13)
BREATHE = P(RUB, lelb=(420, 1060), lhand=(478, 965), relb=(540, 1060), rhand=(500, 968), look=(0.25, 0.8), tilt=0.06)
TIRED = P(RUB, head=(448, 792), shut=0.55, tilt=-0.08, look=(0.0, 0.3))
NODDING = P(RUB, head=(440, 806), neck=(450, 960), shut=0.92, tilt=-0.16, look=(0.0, 0.4),
            lelb=(404, 1120), lhand=(440, 1150), relb=(500, 1120), rhand=(478, 1150))
AWAKE = P(RUB, eyescale=1.22, tilt=0.04)
RUB_SOFT = P(RUB_US, shut=0.2, tilt=0.05)

pose_track = Track([
    (0, KNOCK, 0),
    (t_rub - 0.3, RUB_US, 0.8),                    # hands together: "Rub your hands together."
    (t_cold - 0.2, RUB, 0.8),                      # "It's so cold in here."
    (t_look - 0.3, RUB_WIN, 1.2),                  # "Look at the window."
    (t_if - 0.3, RUB_US, 1.2),                     # "If I stop moving, I get slow."
    (t_ijust - 0.2, RUB, 1.0),
    (t_breathe - 0.3, BREATHE, 0.8),               # "Breathe on them."
    (t_again - 0.3, RUB, 0.8),                     # "Again."
    (SLOW0 - 0.8, TIRED, 1.2),                     # "I'm so tired."
    (STOP - 0.2, NODDING, 1.4),                    # his hands stop; his eyes close
    (GO, AWAKE, 0.35),                             # "No."
    (t_keep + 0.3, RUB, 0.8),                      # "Keep going."
    (t_are - 0.3, RUB_US, 1.0),                    # "Are yours warm yet?"
    (t_hardest - 0.2, RUB_US, 0.8),
    (t_one - 0.2, RUB_SOFT, 1.0),
    (t_idk - 0.3, RUB_US, 1.0),
])
x_track = Track([(0, OX, 0)])

# ------------------------------------------------------------------ the frost and his breath
cover_track = Track([(0, 0.42, 0), (t_creep, 0.56, 4.0), (SLOW0, 0.72, STOP - SLOW0 + 1.6), (t_end, 0.74, 1.0)])
glow_track = Track([(0, 0.0, 0), (t_hardest, 0.35, 12.0)])

def window_hook(c, t, env, ww, wh):
    draw_frost(c, ww, wh, cover_track.at(t), glow=glow_track.at(t))

BREATHS = []
tb = t_rub + 0.8
while tb < t_end:
    BREATHS.append(tb)
    tb += 2.6 if not (SLOW0 < tb < GO) else 3.6
BREATHS += [TE("breathe") + 0.05, TE("breathe") + 1.1]

def over(cr, t, pose, env):
    for b in BREATHS:
        u = (t - b) / 1.5
        if 0 <= u <= 1:
            hx, hy = pose["head"]
            if abs(b - TE("breathe")) < 1.5:              # onto his hands, downward
                draw_breath(cr, hx + OX + 40, hy + 95 + 40 * u, u, dx=0.4, alpha=0.9)
            else:
                draw_breath(cr, hx + OX + 55, hy + 70, u, dx=1.0, alpha=1.0)

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (OX + 560, 900, 1.25)
WINDOW = (905, 370, 1.9)
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_rub + 0.2, (OX + 470, 960, 1.7), 2.0),      # down a touch: his hands
    (t_cold - 0.2, TWO, 2.4),                      # him and the window
    (t_look + 0.2, WINDOW, 2.6),                   # the frost on the glass
    (t_if - 0.4, TWO, 2.6),
    (t_breathe - 0.8, (OX + 480, 930, 1.85), 2.2), # close: breath on his hands
    (SLOW0 - 0.4, (OX + 470, 880, 2.0), 3.0),      # his face as he slows
    (GO + 0.8, TWO, 2.4),                          # out: the window has crept further
    (t_hardest - 0.4, (OX + 470, 870, 1.9), 3.2),  # close for the line
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_rub, mood_vec("unease"), 1.2),
    (t_look, mood_vec("lonely"), 1.5),
    (t_ijust, mood_vec("drifting"), 1.5),
    (SLOW0, mood_vec("melancholy"), 1.5),
    (GO, mood_vec("unease"), 0.5),
    (t_are, mood_vec("curious"), 1.2),
    (t_hardest, mood_vec("lonely"), 1.5),
    (t_idk, mood_vec("drifting"), 1.5),
])

COLD = dict(top=(92, 120, 172), bot=(150, 172, 210), clouds=0.6, cloud_v=2.0, sun=0.0, snow=0.45, snow_pile=0.6)
DAWN = dict(top=(118, 128, 180), bot=(220, 176, 170), clouds=0.5, cloud_v=2.0, sun=0.3, sun_y=0.92, snow=0.3, snow_pile=0.6)
env_track = Track([(0, SKY(**COLD, drone=0.04), 0), (t_hardest, SKY(**DAWN, drone=0.02), 12.0)])

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=83,
            draw_hook=over, pose_hook=pose_hook, window_hook=window_hook, tail=0.55)
N.main("nigel_bane_ep083_enduring.mp4")

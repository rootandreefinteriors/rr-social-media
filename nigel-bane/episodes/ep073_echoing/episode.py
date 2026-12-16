"""Day 73 — "echoing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III echoing`).
The cricket 2/3, contact (theme: the company you only notice when it stops). Night. Nigel sits on the floor facing
the corner, where a cricket sits by the hairline gap. He clicks his tongue, softly. It sings every night, and he thinks
he knows what it's saying: "Is anyone out there? ...Same as me." Nobody ever answers it, so he and the viewer click
together. A silence. Then it answers, twice. Lead feeling: LOVE.
THE LINE: "Half of what you say to people means the same thing. 'Did you get home?' 'Have you eaten?' ...Are you
there." Ending: flat fact ("Somebody usually says yes."), and it chirps once more.
C: "Click your tongue. Like this. ...Soft."  T (love): will it answer? A silence, then two chirps.
Bridge: it sings every night to whoever's listening, same as him -> what you say to the people you love.
R: the test (you click with him; he waits). One continuous shot.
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
CX = 1040
OX = 210

t_click, t_this, t_soft, t_theres, t_sings, t_think, t_is2, t_same, t_nobody = (
    T("click"), TE("this"), TE("soft"), T("there's"), T("sings"), T("think"), T("is", 2), T("same"), T("nobody"))
t_so, t_click2, t_now, t_wait, t_answered, t_us, t_half, t_are, t_somebody, t_end = (
    T("so"), T("click", 2), TE("now"), TE("wait"), T("answered"), TE("us"), T("half"), T("are"), T("somebody"), TE("yes"))

CRX = 975.0
CLICKS = [t_this + 0.35, t_this + 0.95, t_soft + 0.45, t_now + 0.3, t_now + 1.0]       # his tongue clicks
CHIRPS = [TE("here") + 0.3, TE("corner") + 0.35, TE("night") + 0.3, TE("night") + 0.9, TE("saying") + 0.25,
          TE("me", 1) + 0.35,                                                           # "Same as me." ...
          t_wait + 0.55, t_wait + 1.15,                                                 # it answers, twice
          TE("thing") + 0.4, t_end + 0.35]

def singing(t):
    return max([0.0] + [1.0 - abs(t - c - 0.07) / 0.25 for c in CHIRPS if abs(t - c - 0.07) < 0.25])

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def under(cr, t, pose, env):
    corner(cr)

def over(cr, t, pose, env):
    turn = smooth((t - (t_wait + 0.2)) / 0.4) * (1 - smooth((t - (t_wait + 2.0)) / 0.6))
    N.draw_cricket(cr, CRX, F, t, face=-1, scale=2.0, alpha=1.0, sing=singing(t), walk=0.0, ant=0.3 + 0.8 * turn, sid=160)

# ------------------------------------------------------------------ poses (before OX): sitting, facing the corner
SITC = P(SIT, head=(442, 1004), tilt=0.06, look=(0.85, 0.35))              # looking at the cricket
SITC_US = P(SIT, head=(440, 1004), tilt=0.03, look=(0.0, 0.0))
SITC_CLICK = P(SITC_US, eyescale=1.06)
SITC_LISTEN = P(SITC, tilt=0.14, eyescale=1.12)
SITC_GLAD = P(SITC, eyescale=1.18, tilt=0.1)
SITC_SOFT = P(SITC_US, shut=0.2, tilt=0.05)

pose_track = Track([
    (0, KNOCK, 0),
    (t_click - 0.4, P(STAND, look=(0.4, 0.4)), 0.6),
    (t_click + 0.3, SITC_CLICK, 1.4),             # down onto the floor: "Click your tongue. Like this."
    (t_theres - 0.4, SITC, 1.2),                  # "There's a cricket in here."
    (t_think - 0.3, SITC_US, 1.0),                # "I think I know what it's saying."
    (t_is2 - 0.2, SITC, 0.9),                     # "Is anyone out there?"
    (t_same + 0.2, SITC_US, 1.0),                 # "Same as me."
    (t_click2 - 0.3, SITC_CLICK, 0.8),            # "Click with me. ...Now."
    (t_now + 1.4, SITC_LISTEN, 1.2),              # "Wait."
    (t_wait + 0.6, SITC_GLAD, 0.6),               # it answers
    (t_half - 0.4, SITC_US, 1.2),                 # the line, to us
    (t_are - 0.2, SITC_SOFT, 1.0),
    (t_somebody - 0.3, SITC, 1.0),                # back to the cricket
])

def pose_hook(t, p):
    if any(c - 0.05 < t < c + 0.18 for c in CLICKS):     # a little nod of the head with each click
        p = dict(p); hx, hy = p["head"]; p["head"] = (hx, hy + 4)
    return p

x_track = Track([(0, float(OX), 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
TWO = (830, 1180, 1.5)
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_click + 0.2, (OX + 500, 1090, 1.6), 2.0),     # down with him
    (t_theres - 0.2, TWO, 2.6),                      # him and the cricket by the gap
    (t_think - 0.3, (600, 1060, 1.9), 2.8),     # his face: "I think I know what it's saying."
    (t_nobody, TWO, 2.6),
    (t_now, (840, 1210, 1.62), 3.0),                  # in on the cricket for the silence
    (t_half - 0.4, (600, 1060, 1.9), 3.0),     # his face for the line
    (t_somebody - 0.6, TWO, 2.6),
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_click, mood_vec("drifting"), 1.0),
    (t_think, mood_vec("lonely"), 1.5),
    (t_now, mood_vec("unease"), 1.0),
    (t_wait + 0.6, mood_vec("awe"), 0.8),
    (t_half, mood_vec("warm"), 1.5),
])

NIGHT = SKY(top=(14, 20, 52), bot=(32, 38, 80), stars=0.8, clouds=0.15, cloud_v=2.0, drone=0.0)
class Env:
    def at(self, t):
        return NIGHT
env_track = Env()

SFX = [(c, "chirp", 0.13, 0.4) for c in CHIRPS] + [(c, "click", 0.22, -0.1) for c in CLICKS]

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=73,
            draw_hook=over, under_hook=under, sfx=SFX, pose_hook=pose_hook, tail=1.3,
            caption_avoid=[(0, 99, lambda t: (CRX - 90, 1360, CX + 20, F + 20))])
N.main("nigel_bane_ep073_echoing.mp4")

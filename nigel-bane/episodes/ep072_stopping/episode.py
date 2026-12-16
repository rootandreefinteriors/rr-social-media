"""Day 72 — "stopping" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII II stopping`).
The cricket 1/3, arrival (theme: the company you only notice when it stops). Night. Nigel drops to the floor by the
hairline gap in the corner: something has been chirping every night, and it stops whenever he gets close. He stays
dead still until it forgets he's there; it comes out of the gap and sings right in front of him. Lead feeling: LOVE.
THE LINE: "There's a sound in your home you've stopped hearing. The fridge. Someone breathing in the next room.
...You'd notice the second it stopped."
C: "Shh. Don't move. ...Listen."  T (love): will it sing again with him right there? It does, out in the open.
Bridge: he'd heard it every night and only noticed it the night it stopped -> the sounds you only notice when they stop.
R: the turn. Ending: instruction to the cricket ("Keep going."), and it does. One continuous shot.
Voiced 2026-12-14 (parked as the D68 cricket draft); word timings from an ElevenLabs transcription, 2026-12-16.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y
CX = 1040
OX = 150

t_shh, t_move, t_listen, t_there, t_every, t_its, t_stops, t_see = (T("shh"), T("move"), T("listen"), T("there", 2),
                                                                    T("every"), T("it's"), T("stops"), T("see"))
t_so, t_here, t_thereyou, t_ive, t_theres, t_fridge, t_someone, t_youd, t_keep, t_end = (
    T("so"), TE("here"), T("there", 3), T("i've"), T("there's"), T("fridge"), T("someone"), T("you'd"), T("keep"), TE("going", 2))

# ------------------------------------------------------------------ the cricket
OUT0, OUT1 = t_here + 1.6, t_here + 3.6          # it walks out of the gap
CRX = 935.0                                       # where it stops, in front of his face
CHIRPS = ([t_listen + 0.9, t_listen + 1.6, t_listen + 2.3, t_there + 0.9, t_there + 1.6, TE("sound") + 0.3,
           TE("humming") + 0.2, TE("cricket") + 0.4, TE("wall") + 0.3] +
          [t_here + 0.8, t_here + 1.3] +                                   # it starts again, in the gap
          [OUT1 + 0.6, TE("night", 2) + 0.2, TE("tonight") + 0.2, TE("stopped") + 0.3, TE("hearing") + 0.3,
           TE("fridge") + 0.3, TE("room", 2) + 0.4, TE("room", 2) + 1.3] +
          [t_end + 0.25, t_end + 0.85])                                    # "Keep going." ...and it does
SING_T = sorted(CHIRPS)
SILENT_FROM = TE("room", 2) + 1.6                    # it stops under "You'd notice the second it stopped."

def singing(t):
    return max([0.0] + [1.0 - abs(t - c - 0.07) / 0.25 for c in SING_T if abs(t - c - 0.07) < 0.25])

def cricket_pos(t):
    if t < OUT0:
        return CX - 4, 0.0, 0.0
    u = smooth((t - OUT0) / (OUT1 - OUT0))
    return CX - 4 + (CRX - CX + 4) * u, min(1.0, (t - OUT0) / 0.5), (1.0 if t < OUT1 else 0.0)

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def under(cr, t, pose, env):
    corner(cr)

def over(cr, t, pose, env):
    x, a, w = cricket_pos(t)
    if a > 0:
        N.draw_cricket(cr, x, F, t, face=-1, scale=2.0, alpha=a, sing=singing(t), walk=w, ant=0.3, sid=160)

# ------------------------------------------------------------------ poses (before OX)
KNEEL = P(STAND, head=(470, 1120), neck=(455, 1250), hip=(400, 1390), lknee=(470, 1470), lfoot=(300, 1476),
          rknee=(500, 1466), rfoot=(330, F), lelb=(420, 1340), lhand=(470, 1450),
          relb=(560, 1340), rhand=(610, 1440), tilt=0.12, look=(0.7, 0.6), swing=0.0)
PRONE = P(head=(545, 1306), neck=(400, 1440), hip=(150, 1452),
          lelb=(300, 1420), lhand=(380, 1466), relb=(590, 1440), rhand=(635, 1468),
          lknee=(20, 1456), lfoot=(-110, 1468), rknee=(30, 1448), rfoot=(-100, 1460),
          tilt=0.10, look=(0.9, 0.45), swing=0.0)
PRONE_US = P(PRONE, look=(0.0, 0.1), tilt=0.04)
PRONE_GAP = P(PRONE, look=(0.95, 0.5), eyescale=1.06)
PRONE_STILL = P(PRONE_GAP, eyescale=1.12)
PRONE_SEE = P(PRONE, look=(0.9, 0.6), eyescale=1.16, tilt=0.06)
PRONE_SOFT = P(PRONE_US, shut=0.2)

pose_track = Track([
    (0, KNOCK, 0),
    (t_shh - 0.2, KNEEL, 0.8),                    # "Shh."
    (t_move - 0.3, PRONE, 1.3),                   # down flat: "Don't move."
    (t_listen + 0.2, PRONE_GAP, 1.0),             # listening toward the corner
    (t_every - 0.3, PRONE_US, 1.0),
    (t_its - 0.2, PRONE_GAP, 0.9),                # "It's a cricket."
    (t_see - 0.2, PRONE_US, 0.8),                 # "See?"
    (t_so + 0.4, PRONE_STILL, 1.4),               # dead still
    (OUT0 + 0.3, PRONE_SEE, 1.0),                 # there it is
    (t_ive - 0.2, P(PRONE_SEE, eyescale=1.08), 1.0),
    (t_theres - 0.4, PRONE_US, 1.2),              # the line, to us
    (t_someone - 0.2, PRONE_SOFT, 1.0),
    (t_youd - 0.3, PRONE_US, 0.8),
    (t_keep - 0.4, PRONE_SEE, 1.0),               # "Keep going."
])
x_track = Track([(0, float(OX), 0), (t_stops - 0.1, float(OX), 0.1), (t_stops + 1.3, OX + 35.0, 1.4)])  # edges closer

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (OX + 470, 880, 1.6), 0),
    (t_shh, (820, 1290, 1.45), 2.2),                 # down with him onto the floor
    (t_listen + 0.5, (850, 1200, 1.7), 2.6),         # toward the corner: the gap
    (t_every, (OX + 600, 1250, 2.0), 2.6),           # his face
    (t_so, (850, 1200, 1.75), 3.0),                  # him and the gap, held
    (OUT1, (870, 1230, 1.9), 2.5),                   # in on it, out in the open
    (t_theres - 0.5, (OX + 640, 1260, 2.2), 3.0),    # his face for the line
    (t_keep - 1.2, (850, 1200, 1.7), 2.4),           # him and the cricket together
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_shh, mood_vec("unease"), 1.0),
    (t_every, mood_vec("drifting"), 1.5),
    (t_so, mood_vec("curious"), 1.5),
    (OUT0, mood_vec("awe"), 1.0),
    (t_ive, mood_vec("warm"), 1.5),
    (t_theres, mood_vec("lonely"), 1.5),
    (t_keep, mood_vec("warm"), 1.0),
])

NIGHT = SKY(top=(14, 20, 52), bot=(32, 38, 80), stars=0.8, clouds=0.15, cloud_v=2.0, drone=0.0)
class Env:
    def at(self, t):
        return NIGHT
env_track = Env()

SFX = [(c, "chirp", 0.13, 0.4) for c in CHIRPS]

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=72,
            draw_hook=over, under_hook=under, sfx=SFX, tail=1.5,
            caption_avoid=[(0, 99, lambda t: (CRX - 70, 1340, CX + 20, F + 20))])
N.main("nigel_bane_ep072_stopping.mp4")

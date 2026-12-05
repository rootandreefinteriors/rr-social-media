"""Day 58 — "seeping" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII III seeping`).
Water arc 1/3 (theme: the thing you won't ask for help with; prop: rain coming in through the hairline gap in the
corner, the one the snail left by on D57). Lead feeling: FEAR (Nigel at stake).
THE LINE: "There's probably something you've held shut on your own so long, you forgot you could ask someone to hold it
with you."
C: "Lift your feet up. Off the floor." (re-varied by the 2026-12-01 review; he is crouched at the corner, both palms
pressed over the gap, the floor already under water)
T (fear, Nigel at stake): will it stop if he holds it? It comes round his fingers; he lifts his hands to check and it
spurts; by the end it is at his shins and his hands are back on it.
Bridge: he holds it shut alone and it still comes in; he'd ask us, and we can't reach -> the thing you hold in alone.
R: caught ("Check your jaw. It's shut tight, isn't it."). Ending: admission. One whispered stretch ("I could ask you.
...You can't reach."). One continuous shot.
Feel for Nigel: he is in real trouble for the first time, and he nearly asks the viewer for help.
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
CX = 1040          # the corner (same as D57); the gap is at its foot
OX = 300

t_lift, t_floor, t_coming, t_rain, t_gap, t_snail = T("lift"), TE("floor"), T("coming"), T("rain"), T("gap"), T("snail")
t_ive, t_still, t_round, t_ankles = T("i've"), T("still"), T("round"), T("ankles")
t_if, t_off, t_faster, t_checked = T("if"), TE("off", 2), T("faster"), TE("checked")
t_check, t_shut, t_theres, t_forgot, t_withyou = T("check"), T("shut"), T("there's"), T("forgot"), TE("you", 4)
t_could2, t_cant, t_reach, t_shins, t_arms, t_taking, t_end = (
    T("could", 2), T("can't"), TE("reach"), T("shins"), T("arms"), T("taking"), TE("off", 3))

# ------------------------------------------------------------------ the water
ANKLE, SHIN = F - 36, F - 118
lvl_tr = Track([(0, F - 22, 0), (t_lift, ANKLE + 4, t_ankles - t_lift),
                (t_faster - 0.6, ANKLE - 22, 1.4),                     # the spurt while his hands are off
                (t_faster + 1.2, ANKLE - 28, 1.0),
                (t_check, SHIN + 26, t_shins - t_check),               # rising all through the line
                (t_shins, SHIN, 2.5), (t_end, SHIN - 8, 3.0)])
spurt_tr = Track([(0, 0.0, 0), (t_if + 0.9, 0.0, 0.1), (t_off - 0.2, 1.0, 0.4), (t_faster + 0.8, 0.0, 0.8)])

def corner(cr):
    N.path(cr, N.sketch_pts([(CX, F + 2), (CX, -400)], amp=0.8, sid=171, step=30)); N.stroke_ink(cr, 3.0, alpha=0.75)
    cr.move_to(CX - 3.5, F); cr.line_to(CX - 1.4, F - 62); cr.line_to(CX + 1.4, F - 62); cr.line_to(CX + 3.5, F)
    cr.close_path(); cr.set_source_rgba(*N.INK, 0.92); cr.fill()

def surface_pts(t, y, x0=-1800, x1=CX):
    pts, x = [], x0
    while x <= x1:
        pts.append((x, y + math.sin(x * 0.018 + t * 2.2) * 3.0 + math.sin(x * 0.041 - t * 1.4) * 1.6))
        x += 14
    return pts

def under(cr, t, pose, env):
    corner(cr)

def water(cr, t, pose, env):
    """drawn over him: he is standing in it. A pale wash below one wavering line, stopped at the corner."""
    y = lvl_tr.at(t)
    top = surface_pts(t, y)
    cr.move_to(*top[0])
    for p in top[1:]:
        cr.line_to(*p)
    cr.line_to(CX, F + 3); cr.line_to(-1800, F + 3); cr.close_path()
    cr.set_source_rgba(0.42, 0.52, 0.66, 0.20); cr.fill()
    N.path(cr, top); N.stroke_ink(cr, 3.2, alpha=0.78)
    N.path(cr, [(x, yy + 9) for x, yy in top[::2]]); cr.set_source_rgba(0.42, 0.52, 0.66, 0.35)
    cr.set_line_width(1.6); cr.stroke()
    # where it comes in: thin streams out of the gap and round his fingers
    s = spurt_tr.at(t)
    gy = F - 30
    for k in range(5):
        ph = (t * 1.6 + k * 0.37) % 1.0
        L = 40 + 30 * k + 120 * s
        dx = -L * ph
        cr.move_to(CX - 4, gy - 8 + k * 7)
        cr.curve_to(CX - 4 + dx * 0.4, gy - 14 + k * 7 - 10 * s, CX - 4 + dx * 0.8, y - 2, CX - 4 + dx, y + 1)
        N.stroke_ink(cr, 1.6 + 1.2 * s, alpha=(0.55 + 0.3 * s) * (1 - ph * 0.6))
    corner(cr)
    for k, ang in (("lhand", -1.2), ("rhand", -1.35)):       # his flat palms, pressed over the gap
        hx, hy = pose[k]
        if hy < F - 140 or hx < CX - 160:                    # only when his hands are down at the gap
            continue
        cr.save(); cr.translate(hx + 6, hy); cr.rotate(ang)
        cr.scale(1.0, 0.55); cr.arc(0, 0, 20, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*N.PAPER); cr.fill_preserve(); N.stroke_ink(cr, 4.5)

# ------------------------------------------------------------------ poses (before the OX offset)
CROUCH = P(STAND, head=(610, 1095), neck=(560, 1240), hip=(452, 1340),
           lknee=(540, 1380), lfoot=(470, F), rknee=(520, 1396), rfoot=(440, F),
           lelb=(672, 1290), lhand=(728, 1438), relb=(700, 1312), rhand=(734, 1462),
           tilt=0.22, look=(0.85, 0.75), swing=0.0)
CROUCH_US = P(CROUCH, look=(-0.05, 0.1), tilt=0.12, eyescale=1.08)
LIFTED = P(CROUCH, lelb=(668, 1262), lhand=(712, 1350), relb=(694, 1282), rhand=(722, 1372), eyescale=1.16, look=(0.9, 0.8))
STRAIN = P(CROUCH, look=(0.85, 0.78), eyescale=1.10, tilt=0.26)
TIRED = P(CROUCH_US, head=(600, 1110), tilt=0.18, eyescale=1.0, look=(0.0, 0.15))

pose_track = Track([
    (0, KNOCK, 0),
    (t_lift - 0.6, CROUCH_US, 1.1),                # "Lift your feet up." — down at the corner, palms on the gap
    (t_coming - 0.3, CROUCH, 0.8),                 # "...It's coming in."
    (t_snail - 0.4, CROUCH_US, 0.8),
    (t_ive - 0.3, STRAIN, 0.8),                    # "I've got my hands over it."
    (t_ankles - 0.2, CROUCH_US, 0.8),              # "It's at my ankles."
    (t_if - 0.1, CROUCH, 0.5),
    (t_if + 0.9, LIFTED, 0.5),                     # he lifts his hands: it spurts
    (t_faster + 0.3, CROUCH, 0.5),                 # hands straight back
    (t_checked - 0.4, CROUCH_US, 0.7),             # "I checked."
    (t_could2 - 0.4, CROUCH_US, 0.5),
    (t_shins - 0.4, STRAIN, 0.8),
    (t_arms - 0.3, TIRED, 1.2),                    # "My arms are tired."
])
def shake(t, p):
    """his arms tremble on the gap, more as it goes on"""
    a = 0.3 + 0.7 * smooth((t - t_check) / 20.0)
    on = smooth((t - t_lift) / 1.0)
    for k in ("lhand", "rhand"):
        x, y = p[k]
        p[k] = (x + math.sin(t * 19 + (k == "lhand")) * 1.6 * a * on, y + math.sin(t * 23) * 1.2 * a * on)
    return p
x_track = Track([(0, float(OX), 0)])

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (760, 880, 1.6), 0),
    (t_lift - 0.2, (760, 1200, 1.05), 2.8),          # out: all of him, crouched at the corner, the water across the floor
    (t_gap - 0.3, (980, 1410, 2.1), 2.8),            # in on the gap and his hands
    (t_ive - 0.2, (950, 1390, 2.4), 4.0),            # "Round my fingers."
    (t_ankles - 0.6, (860, 1300, 1.55), 2.4),        # out: "It's at my ankles."
    (t_checked, (900, 1180, 1.9), 2.8),              # to his face for the jaw
    (t_theres, (905, 1170, 2.25), 7.0),              # slow push through the line
    (t_could2 - 0.3, (912, 1165, 2.5), 3.0),         # whispered
    (t_shins - 0.6, (790, 1230, 1.1), 3.2),          # out: the water is at his shins
    (t_arms, (820, 1240, 1.25), 4.0),
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_lift, mood_vec("unease"), 0.8),
    (t_snail, mood_vec("melancholy"), 1.2),
    (t_ive, mood_vec("unease"), 1.0),
    (t_check, mood_vec("drifting"), 1.5),
    (t_theres, mood_vec("lonely"), 1.5),
    (t_could2, mood_vec("melancholy"), 1.2),
    (t_shins, mood_vec("unease"), 1.0),
    (t_arms, mood_vec("lonely"), 1.5),
])

EVE = dict(top=(64, 72, 96), bot=(110, 116, 136), clouds=0.85, cloud_v=7.0, sun=0.0)
sky = Track([(0, SKY(**EVE, rain=0.75, drone=0.10), 0), (t_check, SKY(**EVE, rain=0.9, drone=0.06), 6.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=58,
            draw_hook=water, under_hook=under, pose_hook=shake,
            caption_avoid=[(0, 99, lambda t: (880, F - 160, CX + 40, F + 30))])
N.main("nigel_bane_ep058_seeping.mp4")

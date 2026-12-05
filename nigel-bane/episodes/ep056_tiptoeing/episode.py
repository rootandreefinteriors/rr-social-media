"""Day 56 — "tiptoeing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII I tiptoeing`).
Snail arc 3/4 (theme: looking after something small; prop: the snail). Lead feeling: FEAR (the creature at stake).
THE LINE: "You were probably gentler with a stranger today than with whoever's closest to you."
C: "Don't move. Look at the floor for me." (whispered; he is frozen mid-step, one foot off the floor, eyes wide on us)
T (fear): he has lost the snail and daren't put his foot down: is it under him? We can see what he can't: its thin
trail runs up his standing leg and his back. He lowers the foot, slowly: nothing. On the last line two horns rise
over the top of his head; he doesn't know.
Bridge: so careful with the floor he never checked himself -> careful with strangers, not with the ones closest.
R: the swap (he asks you to look for him). Ending: flat fact. One whispered stretch (the opening). Close sound: his
foot touching down in the silence. One continuous shot.
Feel for Nigel: the frozen stare is the creepy part; his fear of hurting it is the tender part.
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

t_dont, t_look, t_cant, t_lost, t_foot1 = T("don't"), T("look"), T("can't"), T("lost"), T("foot")
t_if, t_under, t_look3, t_ive, t_careful1 = T("if"), T("under"), T("look", 3), T("i've", 2), T("careful")
t_youre, t_hold, t_snap, t_over2, t_nothing1 = T("you're"), T("hold"), T("snap"), T("over", 2), TE("nothing")
t_putting, t_slowly, t_nothing2, t_its_not = T("putting"), TE("slowly"), T("nothing", 2), T("it's")
t_was_so, t_never, t_you_were, t_end = T("was", 2), T("never"), T("you", 7), TE("you", 8)

# ------------------------------------------------------------------ poses
FROZEN = P(STAND, rknee=(505, 1306), rfoot=(538, 1398),                 # mid-step, right foot off the floor
           lknee=(434, 1360), lfoot=(420, F),
           lelb=(362, 1062), lhand=(300, 1108), relb=(546, 1062), rhand=(612, 1104),   # arms out for balance
           look=(0.0, 0.06), eyescale=1.14, tilt=0.02, swing=0.0)
FROZEN_DOWN = P(FROZEN, look=(0.12, 0.85), eyescale=1.08, tilt=0.06)    # he daren't tip his head; only his eyes go down
FROZEN_SOFT = P(FROZEN, look=(0.0, 0.12), eyescale=1.0, tilt=0.0)
LOWER = P(FROZEN_DOWN, rknee=(482, 1352), rfoot=(500, F - 6))           # the foot coming down, slowly
DOWN = P(STAND, look=(0.1, 0.8), eyescale=1.05, swing=0.0, lelb=(392, 1090), lhand=(360, 1170),
         relb=(510, 1090), rhand=(540, 1170))
RELIEF = P(STAND, look=(0.0, 0.1), tilt=-0.05, swing=0.0)
LAST = P(STAND, look=(0.0, 0.02), tilt=0.02, eyescale=1.02, swing=0.0)

pose_track = Track([
    (0, KNOCK, 0),
    (t_dont - 0.5, FROZEN, 0.6),                  # "Don't move." — he freezes mid-step
    (t_look - 0.2, FROZEN_DOWN, 0.8),             # "Look at the floor for me."
    (t_cant - 0.1, FROZEN, 0.7),                  # "I can't look down."
    (t_if - 0.2, FROZEN_DOWN, 0.9),               # "If I put this foot down..."
    (t_look3 - 0.3, FROZEN, 0.6),                 # "Look for me."
    (t_youre - 0.3, FROZEN_SOFT, 1.2),
    (t_snap - 0.3, FROZEN, 0.8),
    (t_putting - 0.4, FROZEN_DOWN, 0.8),          # "...I'm putting it down."
    (t_putting + 0.6, LOWER, t_slowly - t_putting + 0.4),      # slowly, the whole silence
    (t_slowly + 1.0, DOWN, 0.5),                  # the foot touches down
    (t_nothing2 + 0.6, RELIEF, 1.2),              # "...Nothing." — relief
    (t_was_so - 0.3, RELIEF, 0.4),
    (t_you_were - 0.6, LAST, 1.0),
])
def breathe(t, p):
    """held still on one leg: the faintest wobble while the foot is up"""
    up = 1.0 - smooth((t - t_putting) / 3.0)
    on = smooth((t - t_dont) / 0.6)
    a = up * on
    if a > 0:
        for k in ("head", "neck", "lelb", "lhand", "relb", "rhand", "rknee", "rfoot"):
            x, y = p[k]
            p[k] = (x + math.sin(t * 1.7) * 2.2 * a, y + math.sin(t * 1.3 + 1) * 1.0 * a)
    return p
x_track = Track([(0, 0.0, 0)])

# ------------------------------------------------------------------ the snail (on him, where he can't see)
def trail(cr, t, pose, env):
    """its trail: in across the floor from the right, onto his standing foot, up his leg and his back to his head"""
    hx, hy = pose["head"]
    lf, lk, hp, nk = pose["lfoot"], pose["lknee"], pose["hip"], pose["neck"]
    pts = [(1100, F - 2), (760, F - 2), (560, F - 3), (lf[0] + 20, lf[1] - 6),
           (lk[0] + 19, lk[1]), (hp[0] + 20, hp[1] + 10), (hp[0] + 20, hp[1] - 60), (nk[0] + 22, nk[1] + 60),
           (nk[0] + 22, nk[1] + 5), (hx + 90, hy + 150), (hx + 128, hy + 96)]
    sk = N.sketch_pts(pts, amp=0.4, sid=141, step=8)
    N.path(cr, sk); cr.set_source_rgba(0.80, 0.84, 0.90, 0.55); cr.set_line_width(9); cr.stroke()   # wet sheen
    N.path(cr, sk); cr.set_dash([14, 5, 4, 6]); N.stroke_ink(cr, 3.2, alpha=0.55); cr.set_dash([])

horn_tr = Track([(0, 0.0, 0), (t_you_were - 0.2, 0.55, 1.4), (t_end - 1.2, 1.0, 1.0)])
def horns(cr, t, pose, env):
    """drawn BEHIND him: the snail sits on top of his head at the back; only its horns ever show, over the top"""
    h = smooth(horn_tr.at(t))
    if h < 0.02:
        return
    hx, hy = pose["head"]
    top = hy - N.HEAD_R
    for k, (bx, lean) in enumerate(((hx + 30, 0.18), (hx + 66, 0.40))):
        sway = math.sin(t * 2.1 + k * 1.7) * 0.07
        L = 118 * h
        by = top + 30
        tx, ty = bx + math.sin(lean + sway) * L, by - math.cos(lean + sway) * L
        cr.move_to(bx, by); cr.curve_to(bx + 2, by - L * 0.4, tx - 3, ty + L * 0.35, tx, ty)
        N.stroke_ink(cr, 5.0)
        cr.arc(tx, ty, 7.5, 0, 2 * math.pi); cr.set_source_rgb(*N.INK); cr.fill()

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (470, 880, 1.6), 0),
    (t_dont - 0.2, (520, 1040, 1.02), 3.0),        # out to all of him, frozen, and the floor (and the trail)
    (t_lost - 0.3, (500, 1180, 1.25), 4.0),        # down a little: his raised foot
    (t_look3 - 0.3, (470, 900, 1.45), 3.0),        # back up to his face
    (t_ive - 0.2, (462, 830, 1.9), 8.0),           # slow push: careful with strangers
    (t_snap - 0.4, (480, 980, 1.3), 3.0),          # out again: the trail up his back is in view
    (t_putting - 0.4, (500, 1330, 1.7), 2.6),      # down to the foot as it comes down
    (t_nothing2, (480, 1060, 1.15), 3.2),          # out: all of him, relieved
    (t_never - 0.3, (460, 790, 1.55), 3.4),        # up to his face; the top of his head in frame
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_dont, mood_vec("unease"), 0.8),
    (t_ive, mood_vec("drifting"), 1.5),
    (t_snap, mood_vec("melancholy"), 1.5),
    (t_putting, mood_vec("unease"), 1.0),
    (t_nothing2, mood_vec("warm"), 1.2),
    (t_you_were, mood_vec("uncanny"), 1.5),
])

NIGHT = dict(top=(18, 22, 44), bot=(44, 50, 78), clouds=0.25, cloud_v=2.0, sun=0.0, stars=0.9)
sky = Track([(0, SKY(**NIGHT, drone=0.12), 0), (t_dont, SKY(**NIGHT, drone=0.0), 1.0),
             (t_nothing2 + 1.0, SKY(**NIGHT, drone=0.08), 4.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=56,
            draw_hook=trail, under_hook=horns, pose_hook=breathe, sfx=[(t_slowly + 1.0, "knock_far", 0.25)])
N.main("nigel_bane_ep056_tiptoeing.mp4")

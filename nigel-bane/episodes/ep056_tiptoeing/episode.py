"""Day 56 — "tiptoeing" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII I tiptoeing`).
Snail arc 3/4 (theme: looking after something small; prop: the snail). Lead feeling: FEAR (the creature at stake).
THE LINE: "You were probably gentler with a stranger today than with whoever's closest to you."
C: "Don't move. Look at the floor for me." (whispered; he is frozen mid-step, one foot off the floor, eyes wide on us)
T (fear): he has lost the snail and daren't put his foot down: is it under him? We can see what he can't: it is
right under his raised foot. While he talks it climbs his standing leg and body to his shoulder; he lowers the foot,
slowly: nothing there. It sits on his shoulder for the last line; he doesn't know. (Re-cut 2026-12-05, owner: the
first cut's trail line on him and horns behind his head were wrong.)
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
FROZEN = P(STAND, lknee=(398, 1306), lfoot=(362, 1398),                 # mid-step, LEFT foot off the floor
           rknee=(470, 1360), rfoot=(486, F),                           # standing on his right
           lelb=(362, 1062), lhand=(300, 1108), relb=(546, 1062), rhand=(612, 1104),   # arms out for balance
           look=(0.0, 0.06), eyescale=1.14, tilt=0.02, swing=0.0)
FROZEN_DOWN = P(FROZEN, look=(-0.12, 0.85), eyescale=1.08, tilt=-0.04)  # he daren't tip his head; only his eyes go down
FROZEN_SOFT = P(FROZEN, look=(0.0, 0.12), eyescale=1.0, tilt=0.0)
LOWER = P(FROZEN_DOWN, lknee=(420, 1352), lfoot=(400, F - 6))           # the foot coming down, slowly
DOWN = P(STAND, look=(-0.1, 0.8), eyescale=1.05, swing=0.0, lelb=(392, 1090), lhand=(360, 1170),
         relb=(546, 1062), rhand=(600, 1120))
RELIEF = P(STAND, look=(0.0, 0.1), tilt=-0.05, swing=0.0, relb=(540, 1070), rhand=(585, 1150))
LAST = P(RELIEF, look=(0.0, 0.02), tilt=0.02, eyescale=1.02)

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
    (t_slowly + 1.0, DOWN, 0.5),                  # the foot touches down: nothing under it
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
        for k in ("head", "neck", "lelb", "lhand", "relb", "rhand", "lknee", "lfoot"):
            x, y = p[k]
            p[k] = (x + math.sin(t * 1.7) * 2.2 * a, y + math.sin(t * 1.3 + 1) * 1.0 * a)
    return p
x_track = Track([(0, 0.0, 0)])

# ------------------------------------------------------------------ the snail
# It starts on the floor right under his raised foot (we can see it; he can't look down). While he talks it crawls
# to his standing foot and up his leg and body to his shoulder; when the foot comes down, the floor is empty.
UNDER = 368.0
CLIMB0, CLIMB1 = t_youre - 0.5, t_putting - 1.2
s_tr = Track([(0, 0.0, 0), (CLIMB0, 0.0, 0.1), (CLIMB0 + 0.1, 1.0, CLIMB1 - CLIMB0)])
SC = 1.45

def snail(cr, t, pose, env):
    nk, hp, rk, rf, el = pose["neck"], pose["hip"], pose["rknee"], pose["rfoot"], pose["relb"]
    sh = (nk[0] + (hp[0] - nk[0]) * 0.14, nk[1] + (hp[1] - nk[1]) * 0.14)
    perch = (sh[0] + (el[0] - sh[0]) * 0.42, sh[1] + (el[1] - sh[1]) * 0.42)
    pts = [(UNDER, F), (rf[0] - 10, F), (rf[0] - 4, F - 30), rk, hp, (nk[0], nk[1] + 70), sh, perch]
    segs = [math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6 for a, b in zip(pts, pts[1:])]
    d = s_tr.at(t) * sum(segs)
    k = 0
    while k < len(segs) - 1 and d > segs[k]:
        d -= segs[k]; k += 1
    a, b = pts[k], pts[k + 1]
    ux, uy = (b[0] - a[0]) / segs[k], (b[1] - a[1]) / segs[k]
    px, py = a[0] + ux * min(d, segs[k]), a[1] + uy * min(d, segs[k])
    ang = math.atan2(uy, ux)
    moving = 1.0 if CLIMB0 < t < CLIMB1 + 0.3 else 0.0
    N.draw_snail(cr, px, py, t, face=1, scale=SC, out=1.0, horn_a=1.0, horn_b=1.0, crawl=moving, ang=ang)

# ------------------------------------------------------------------ camera: ONE continuous shot
cam_track = Track([
    (0, (470, 880, 1.6), 0),
    (t_dont - 0.2, (480, 1060, 1.02), 3.0),        # out to all of him, frozen, and the snail under his foot
    (t_lost - 0.3, (420, 1250, 1.45), 4.0),        # down: his raised foot, the snail right under it
    (t_look3 - 0.3, (470, 900, 1.45), 3.0),        # back up to his face
    (t_ive - 0.2, (460, 1000, 1.25), 5.0),         # out: all of him while it crawls to his foot and climbs
    (t_snap - 0.4, (470, 930, 1.55), 4.0),         # in a little as it reaches his shoulder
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
            draw_hook=snail, pose_hook=breathe, sfx=[(t_slowly + 1.0, "knock_far", 0.25)])
N.main("nigel_bane_ep056_tiptoeing.mp4")

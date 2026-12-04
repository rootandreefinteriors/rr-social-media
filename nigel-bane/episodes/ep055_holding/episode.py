"""Day 55 — "holding" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII holding`).
Snail arc 2/4 (theme: looking after something small; prop: the snail). Lead feeling: LOVE.
THE LINE: "That might be the most anyone has ever needed you. And you were just lying there."
C: "Hold your finger out. Like mine. Keep it still." (his own arm is already out, finger pointing, the snail on it)
T (love): the snail crosses his hand to his fingertip; he brings it up to the glass. Will it reach the viewer's finger?
It stretches off his fingertip and touches the glass (a soft tap on our side) on "...There."
Bridge: it weighs nothing and he can't move or think about anything else -> someone fell asleep on your arm, it went
dead, and you stayed. R: the test (you hold your finger still with him). Ending (admission): "I can't feel my arm.
...I don't mind." One whispered stretch (the line). Close sound: the tap of the horn on the glass. One continuous shot.
Feel for Nigel: his delight in a cold, wet thing; his arm going dead for it, and not minding.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import (P, SKY, Track, mood_vec, KNOCK, STAND, smooth)

N.setup()
T, TE = N.T, N.TE

t_hold, t_like, t_keep, t_still = T("hold"), T("like"), T("keep"), TE("still")
t_snails, t_cross, t_slowly, t_cold, t_ilike = T("snail's"), T("crossing"), T("slowly"), T("cold"), T("like", 2)
t_weigh, t_move, t_think = T("weigh"), T("move"), T("think")
t_bring, t_glass, t_keep2, t_mine2, t_is = T("bringing"), T("glass"), T("keep", 2), T("mine", 2), TE("is", 2)
t_this, t_someone, t_arm1, t_stayed, t_moved = T("this"), T("someone"), T("arm"), T("stayed"), TE("moved")
t_that, t_needed, t_lying, t_there = T("that"), T("needed"), T("lying"), TE("there", 3)
t_reach, t_off, t_toward, t_nearly, t_there3 = T("reaching"), T("off"), T("toward"), T("nearly"), T("there", 4)
t_cant3, t_arm3, t_mind = T("can't", 3), TE("arm", 3), TE("mind")

# ------------------------------------------------------------------ poses
# his right arm straight out to the side, index finger pointing; the snail rides along it
ARM = dict(relb=(565, 1012), rhand=(668, 1004), finger=1.0, swing=0.0)
HOLD = P(STAND, **ARM, lelb=(400, 1080), lhand=(372, 1170), look=(0.75, 0.25), tilt=0.10)
HOLD_US = P(HOLD, look=(0.0, 0.05), tilt=0.03)
HOLD_FOND = P(HOLD, look=(0.85, 0.3), tilt=0.16, eyescale=1.06)
UP = dict(relb=(560, 975), rhand=(664, 930), finger=1.0, swing=0.0)          # brought up toward the glass
RAISE = P(STAND, **UP, lelb=(400, 1080), lhand=(372, 1170), look=(0.8, -0.1), tilt=0.08)
RAISE_US = P(RAISE, look=(0.05, 0.0), tilt=0.02)
RAISE_HOLD = P(RAISE, look=(0.85, -0.15), tilt=0.12, eyescale=1.10)
RAISE_LAST = P(RAISE, look=(0.0, 0.02), tilt=0.06, eyescale=1.03)

pose_track = Track([
    (0, KNOCK, 0),
    (t_hold - 0.4, HOLD, 0.9),                    # "Hold your finger out." — his arm goes out, finger pointing
    (t_like - 0.1, HOLD_US, 0.5),                 # "Like mine."
    (t_snails - 0.5, HOLD, 0.8),                  # "...The snail's on my hand."
    (t_ilike - 0.4, HOLD_FOND, 0.8),              # "I like it."
    (t_weigh - 0.3, HOLD_US, 0.8),                # "It doesn't weigh anything, and I can't move."
    (t_think - 0.2, HOLD, 0.9),
    (t_bring - 0.2, RAISE, 1.8),                  # "...I'm bringing it up to the glass."
    (t_keep2 - 0.3, RAISE_US, 0.6),               # "Keep your finger there. Where mine is."
    (t_this - 0.5, RAISE_US, 0.4),
    (t_that - 0.4, RAISE_US, 0.6),
    (t_reach - 0.6, RAISE_HOLD, 0.8),             # "...It's reaching."
    (t_cant3 - 0.5, RAISE_LAST, 0.9),             # "...I can't feel my arm."
])

def tremble(t, p):
    """after the touch his arm starts to go: the faintest shake, and it sinks a little"""
    a = smooth((t - t_cant3 + 0.8) / 2.0)
    if a > 0:
        x, y = p["rhand"]
        p["rhand"] = (x + math.sin(t * 23) * 1.6 * a, y + 10 * a + math.sin(t * 17) * 1.4 * a)
        ex, ey = p["relb"]
        p["relb"] = (ex, ey + 4 * a)
    return p

x_track = Track([(0, 0.0, 0)])

# ------------------------------------------------------------------ the snail
# f runs along his arm, shoulder (0) -> elbow -> hand -> fingertip (1). During the knock it is on his upper arm.
f_tr = Track([(0, 0.32, 0), (t_cross - 0.5, 0.40, 0.1), (t_cross, 0.80, t_bring - t_cross - 0.5),
              (t_bring + 1.5, 0.86, 4.0), (t_this, 0.93, 12.0)])
crawl_tr = Track([(0, 0.0, 0), (t_cross - 0.3, 1.0, 0.8), (t_bring - 0.8, 0.4, 2.0), (t_this, 0.6, 1.5),
                  (t_reach - 0.4, 1.0, 0.6), (t_there3, 0.0, 0.8)])
# reaching: it stretches off the fingertip toward the lens (it grows a little as it comes closer to us)
reach_tr = Track([(0, 0.0, 0), (t_reach - 0.3, 0.55, t_nearly - t_reach), (t_nearly, 0.85, t_there3 - t_nearly - 0.2),
                  (t_there3 - 0.15, 1.0, 0.3)])
horn_tr = Track([(0, 1.0, 0)])
SC = 1.15

def snail(cr, t, pose, env):
    nk, hp = pose["neck"], pose["hip"]
    sh = (nk[0] + (hp[0] - nk[0]) * 0.14, nk[1] + (hp[1] - nk[1]) * 0.14)
    el, hd = pose["relb"], pose["rhand"]
    fx, fy = hd[0] - el[0], hd[1] - el[1]
    fl = math.hypot(fx, fy) + 1e-6
    tip = (hd[0] + fx / fl * 34, hd[1] + fy / fl * 34)
    pts = [sh, el, hd, tip]
    segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    r = reach_tr.at(t)
    d = f_tr.at(t) * sum(segs) + 10 * r
    k = 0
    while k < 2 and d > segs[k]:
        d -= segs[k]; k += 1
    a, b = pts[k], pts[k + 1]
    ux, uy = (b[0] - a[0]) / segs[k], (b[1] - a[1]) / segs[k]
    px, py = a[0] + ux * d, a[1] + uy * d
    nx, ny = uy, -ux                                # normal pointing "up" off the top of his arm
    if ny > 0:
        nx, ny = -nx, -ny
    px += nx * 4.5; py += ny * 4.5
    ang = math.atan2(uy, ux) - 0.55 * smooth(r)     # it lifts its front toward us as it reaches
    N.draw_snail(cr, px, py, t, face=1, scale=SC * (1 + 0.22 * smooth(r)), out=1.0, horn_a=horn_tr.at(t),
                 horn_b=horn_tr.at(t), crawl=crawl_tr.at(t), ang=ang)

# ------------------------------------------------------------------ camera: ONE continuous shot
HAND = (650, 1000)
cam_track = Track([
    (0, (470, 880, 1.6), 0),
    (t_hold - 0.2, (555, 960, 1.38), 2.2),                     # out: him, and the arm going out
    (t_snails - 0.6, (630, 985, 2.4), 3.0),                    # in on the hand: the snail crossing it
    (t_cold - 0.2, (650, 995, 3.2), 6.0),                      # slow push: "cold. And wet. I like it."
    (t_weigh - 0.4, (575, 930, 1.9), 3.0),                     # back: his face and the hand together
    (t_bring - 0.3, (600, 905, 2.0), 2.6),                     # the arm comes up with it
    (t_this - 0.3, (500, 830, 2.3), 3.2),                      # over to his face for the story
    (t_that - 0.4, (488, 805, 2.7), 6.0),                      # slow push in for the whispered line
    (t_reach - 0.8, (668, 928, 3.6), 3.0),                     # across to the fingertip as it reaches
    (t_nearly - 0.3, (682, 922, 4.6), t_there3 - t_nearly + 0.2),   # closer and closer: toward your finger
    (t_cant3 - 0.6, (560, 900, 1.75), 3.2),                    # out: him, his arm still up, the snail on it
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_snails, mood_vec("awe"), 1.0),
    (t_cold, mood_vec("warm"), 1.5),
    (t_weigh, mood_vec("drifting"), 1.5),
    (t_bring, mood_vec("curious"), 1.2),
    (t_this, mood_vec("drifting"), 1.5),
    (t_someone, mood_vec("melancholy"), 1.5),
    (t_that, mood_vec("lonely"), 1.5),
    (t_reach, mood_vec("awe"), 1.2),
    (t_there3, mood_vec("warm"), 1.0),
])

DAY = dict(top=(168, 196, 226), bot=(228, 232, 234), clouds=0.5, cloud_v=4.0, sun=0.4, sun_y=0.35, sun_r=26)
LATE = dict(top=(206, 178, 160), bot=(236, 214, 190), clouds=0.45, cloud_v=4.0, sun=0.5, sun_y=0.55, sun_r=28)
sky = Track([(0, SKY(**DAY, drone=0.10), 0), (t_this, SKY(**DAY, drone=0.04), 4.0),
             (t_reach, SKY(**LATE, drone=0.0), 10.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=55,
            draw_hook=snail, pose_hook=tremble, glass_taps=[(t_there3 + 0.05, 0.45)],
            caption_avoid=[(0, 99, lambda t: (560, 820, 800, 1050))])
N.BLINKS = [b for b in N.BLINKS if not (t_nearly - 0.5 < b < t_there3 + 1.2)]
N.main("nigel_bane_ep055_holding.mp4")

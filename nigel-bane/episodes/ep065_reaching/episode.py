"""Day 65 — "reaching" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII reaching`).
Bricks arc 2. Script written by the owner, 2026-12-14 (replaces the earlier version, which made no sense).
Night. The wall he builds in his sleep is up to his chest; he leans on it. He asks us to watch his hands while he
sleeps; he hasn't slept properly in days. Asleep, his hand takes a loose brick and lays it on top of the wall. He
wakes: "Oh. There I go again." Then the point, about phone use: "You have a brick you reach for unconsciously. You're
holding it right now." (he holds a loose brick up toward the glass, the way you're holding your phone) "Building a wall
between yourself and your reality. You should be sleeping." One continuous shot.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
import nigel as N
from nigel import P, SKY, Track, mood_vec, KNOCK, STAND, smooth
import bricks as B

N.setup()
T, TE = N.T, N.TE
F = N.FLOOR_Y

t_keep, t_theres, t_havent, t_tired, t_eyes, t_watch_e = (T("keep"), T("there's"), T("haven't"), T("tired"), T("eyes"),
                                                          TE("watch"))
t_did, t_oh, t_again, t_didnt, t_have, t_holding, t_building, t_should = (
    T("did"), T("oh"), TE("again"), T("didn't"), T("have"), T("holding"), T("building", 2), T("should"))

ROWS = 7                                   # top of the wall at about his chest
TOP = F - ROWS * B.BH
LOOSE = [(ROWS, B.col_at(ROWS, 760)), (ROWS, B.col_at(ROWS, 760) + 1), (ROWS + 1, B.col_at(ROWS + 1, 810))]

# asleep, his hand takes a loose brick and lays it on top of the wall
SLEEP = t_watch_e + 0.4
H1, GRAB, LIFT, OVER, DROP, BACK = SLEEP + 1.4, SLEEP + 3.2, SLEEP + 4.2, SLEEP + 5.8, SLEEP + 7.0, SLEEP + 8.4
WAKE = t_did - 0.7
TAKEN = LOOSE[0]
PLACED = (ROWS, B.col_at(ROWS, 600))
SECOND = LOOSE[1]                          # the one he holds up to us
PICK2, PUT2 = t_have - 0.2, t_should - 0.6

def over(cr, t, pose, env):
    gone = set()
    if t > GRAB:
        gone.add(TAKEN)
    if PICK2 < t < PUT2:
        gone.add(SECOND)
    extra = [c for c in LOOSE if c not in gone] + ([PLACED] if t > DROP else [])
    B.draw_wall(cr, ROWS, extra=extra)
    hx, hy = pose["rhand"]
    if GRAB < t <= DROP or PICK2 < t < PUT2:
        B.draw_brick(cr, hx - B.BW / 2, hy - B.BH + 8, B.BW, B.BH, sid=4321)

LEAN = P(STAND, head=(468, 905), neck=(460, 1050), hip=(448, 1310), lknee=(440, 1400), rknee=(480, 1400),
         lelb=(360, 1166), lhand=(448, 1160), relb=(592, 1166), rhand=(516, 1158), tilt=0.05, look=(0.0, 0.1),
         swing=0.0)
LEAN_US = P(LEAN, look=(0.0, 0.0), eyescale=1.05)
LEAN_SIDE = P(LEAN, look=(0.7, 0.4), tilt=0.1)
TIRED = P(LEAN_US, shut=0.4, tilt=0.08)
HEAVY = P(LEAN_US, shut=0.6, tilt=0.12)
ASLEEP = P(LEAN, head=(478, 935), tilt=0.22, shut=1.0, look=(0.2, 0.3))
bx_, by_, bw_, bh_ = B.brick_rect(*TAKEN)
px_, py_, pw_, ph_ = B.brick_rect(*PLACED)
REACH = P(ASLEEP, relb=(650, 1150), rhand=(bx_ + bw_ / 2, by_ + 10))
UP = P(ASLEEP, relb=(640, 1100), rhand=(bx_ + bw_ / 2 - 30, by_ - 60))
OVERW = P(ASLEEP, relb=(600, 1110), rhand=(px_ + pw_ / 2, py_ - 45))
SET = P(ASLEEP, relb=(600, 1150), rhand=(px_ + pw_ / 2, py_ + 10))
WOKEN = P(LEAN, look=(0.0, 0.05))
SEES = P(WOKEN, look=(0.7, 0.6), eyescale=1.12, tilt=0.12)
SAD = P(WOKEN, look=(0.0, 0.0), shut=0.3, tilt=0.06)
sx_, sy_, sw_, sh_ = B.brick_rect(*SECOND)
TAKE2 = P(SAD, relb=(650, 1150), rhand=(sx_ + sw_ / 2, sy_ + 10), look=(0.6, 0.5))
HOLD = P(SAD, relb=(640, 1110), rhand=(690, 1010), look=(0.0, 0.0), shut=0.2, eyescale=1.05)   # held up, beside him
DOWN = P(SAD, shut=0.45, tilt=0.1)

pose_track = Track([
    (0, KNOCK, 0),
    (t_keep - 0.3, LEAN, 1.2),                 # arms folded on top of the wall
    (t_keep + 0.6, LEAN_US, 0.8),
    (t_theres, LEAN_SIDE, 1.0),                # "There's a wall between me and you."
    (t_havent - 0.3, TIRED, 1.2),              # "I haven't had a restful sleep in days. I'm so tired."
    (t_eyes - 0.2, HEAVY, 1.4),                # "My eyes are going. You watch."
    (SLEEP, ASLEEP, 1.2),
    (H1, REACH, 1.6),                          # his sleeping hand goes to a loose brick
    (LIFT, UP, 0.9),
    (OVER, OVERW, 1.3),
    (DROP - 0.6, SET, 0.7),                    # and lays it on top of the wall
    (BACK - 0.6, ASLEEP, 1.2),
    (WAKE, WOKEN, 0.9),                        # "Did they move?"
    (t_oh - 0.3, SEES, 0.9),                   # "...Oh. There I go again."
    (t_didnt - 0.3, SAD, 1.0),                 # "I didn't decide to. I was asleep."
    (PICK2 - 0.6, TAKE2, 0.8),
    (t_holding - 0.5, HOLD, 1.0),              # "You're holding it right now."
    (PUT2 - 0.6, P(TAKE2, look=(0.2, 0.2)), 0.7),
    (t_should - 0.2, DOWN, 1.2),               # "You should be sleeping."
])
x_track = Track([(0, 0.0, 0)])

cam_track = Track([
    (0, (470, 880, 1.6), 0),
    (t_keep, (480, 920, 1.55), 1.5),
    (t_theres - 0.2, (560, 960, 1.0), 3.0),    # out wide: the wall across the room, night window
    (t_havent - 0.4, (480, 950, 1.9), 3.0),    # his tired face
    (t_watch_e - 0.4, (590, 1030, 1.35), 2.6), # out: his hands and the loose bricks while he sleeps
    (WAKE + 0.2, (560, 990, 1.55), 2.0),
    (t_have - 0.6, (560, 980, 1.6), 2.0),
    (t_holding, (570, 970, 1.9), 3.0),         # him holding the brick up to us
    (t_should - 0.8, (490, 950, 2.1), 3.0),
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_theres, mood_vec("unease"), 1.2),
    (t_havent, mood_vec("lonely"), 1.5),
    (WAKE, mood_vec("curious"), 1.0),
    (t_oh, mood_vec("melancholy"), 1.0),
    (t_have, mood_vec("unease"), 1.5),
    (t_should, mood_vec("drifting"), 1.5),
])

NIGHT = dict(top=(20, 28, 60), bot=(50, 60, 100), stars=0.8, clouds=0.0, sun=0.0)
sky = Track([(0, SKY(**NIGHT, drone=0.05), 0), (SLEEP, SKY(**NIGHT, drone=0.0), 2.0),
             (WAKE, SKY(**NIGHT, drone=0.05), 2.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=65,
            draw_hook=over, sfx=[(GRAB, "scritch", 0.15), (DROP, "knock_far", 0.25), (PICK2 + 0.3, "scritch", 0.12)],
            caption_avoid=[(0, 99, lambda t: (-400, TOP - 10, 1500, F + 40))])
N.BLINKS = [b for b in N.BLINKS if not (SLEEP - 1 < b < WAKE + 0.5)]
N.main("nigel_bane_ep065_reaching.mp4")

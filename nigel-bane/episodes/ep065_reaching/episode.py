"""Day 65 — "reaching" (posts as `IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII reaching`).
Bricks arc 2/5 (theme: the life you live without deciding; prop: the wall he builds in his sleep between him and the
glass, now up to his chest, with three loose bricks waiting on top). Lead feeling: LOVE, fear underneath.
THE LINE: "Before you're properly awake, your hand is already reaching for something. Whatever it is, you've probably
practised that more than anything."
C: "Keep an eye on my hands while I sleep. Tell me if they move." (he leans on the wall, arms folded on top)
T (love and fear): he falls asleep; will his sleeping hand go to the loose bricks? It goes to them, stops, turns, and
lays itself flat on the glass, toward us.
Bridge: his hands build while he sleeps, so whatever they reach for asleep is what they've practised -> the first thing
your hand goes for in the morning.
Unsettling: the hand moving on its own while his eyes are shut. Implied lift: the hand went to you.
R: the swap (you watch for him). Ending: caught ("...It went to you. ...You saw."). One continuous shot.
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

t_keep, t_theres, t_chest, t_before, t_want, t_rest, t_eyes = (T("keep"), T("there's"), T("chest"), T("before"),
                                                              T("want"), T("rest"), T("eyes"))
t_watch, t_watch_e, t_did, t_oh, t_went, t_saw = T("watch"), TE("watch"), T("did"), T("oh"), T("went"), T("saw")

ROWS = 7                                   # top of the wall at about his chest
TOP = F - ROWS * B.BH
LOOSE = [(ROWS, B.col_at(ROWS, 760)), (ROWS, B.col_at(ROWS, 760) + 1), (ROWS + 1, B.col_at(ROWS + 1, 810))]

# the sleeping hand: to the loose bricks, a hover, then it turns and goes flat on the glass
SLEEP = t_watch_e + 0.4
H1, H2, H3, H4 = SLEEP + 1.6, SLEEP + 4.2, SLEEP + 6.0, SLEEP + 8.0
WAKE = t_did - 0.6

def over(cr, t, pose, env):
    B.draw_wall(cr, ROWS, extra=LOOSE)

LEAN = P(STAND, head=(468, 905), neck=(460, 1050), hip=(448, 1310), lknee=(440, 1400), rknee=(480, 1400),
         lelb=(360, 1166), lhand=(448, 1160), relb=(592, 1166), rhand=(516, 1158), tilt=0.05, look=(0.0, 0.1),
         swing=0.0)
LEAN_US = P(LEAN, look=(0.0, 0.0), eyescale=1.05)
LEAN_SIDE = P(LEAN, look=(0.7, 0.4), tilt=0.1)
HEAVY = P(LEAN_US, shut=0.45, tilt=0.12)
ASLEEP = P(LEAN, head=(478, 935), tilt=0.22, shut=1.0, look=(0.2, 0.3))
REACH_BRICKS = P(ASLEEP, relb=(630, 1150), rhand=(700, 1112), finger=0.4)
HOVER = P(REACH_BRICKS, relb=(640, 1130), rhand=(730, 1080), finger=0.0)
TO_GLASS = P(ASLEEP, relb=(640, 1140), rhand=(770, 1065), palm=2.3)
WOKEN = P(TO_GLASS, head=(462, 905), tilt=0.06, shut=0.0, look=(0.0, 0.05), eyescale=1.0)
SEES = P(WOKEN, look=(0.75, 0.05), eyescale=1.15, tilt=0.12)
TENDER = P(WOKEN, look=(0.0, 0.0), eyescale=1.1, shut=0.15)

pose_track = Track([
    (0, KNOCK, 0),
    (t_keep - 0.3, LEAN, 1.2),                 # arms folded on top of the wall
    (t_keep + 0.6, LEAN_US, 0.8),
    (t_theres, LEAN_SIDE, 1.0),                # "There's a wall between me and the glass."
    (t_chest, LEAN_US, 1.0),
    (t_before - 0.3, LEAN_US, 0.5),
    (t_want - 0.3, LEAN_SIDE, 1.0),            # "I want to know what mine reach for."
    (t_rest - 0.4, LEAN_US, 1.0),
    (t_eyes - 0.2, HEAVY, 1.6),                # "My eyes are going."
    (t_watch - 0.3, P(HEAVY, shut=0.75), 1.2),
    (SLEEP, ASLEEP, 1.2),
    (H1, REACH_BRICKS, 1.8),                   # the hand gets up on its own
    (H2, HOVER, 1.2),                          # it hovers over the loose bricks
    (H3, TO_GLASS, 1.8),                       # turns, and goes flat on the glass
    (WAKE, WOKEN, 0.9),                        # "Did they move?"
    (t_oh - 0.3, SEES, 0.9),                   # "...Oh."
    (t_went - 0.2, TENDER, 1.2),               # "It went to you."
])
x_track = Track([(0, 0.0, 0)])

cam_track = Track([
    (0, (470, 880, 1.6), 0),
    (t_keep, (480, 920, 1.55), 1.5),
    (t_theres - 0.2, (560, 960, 1.0), 3.0),    # out wide: the wall across the room, night window
    (t_before - 0.6, (475, 950, 2.1), 4.0),    # in on his face for the line
    (t_want - 0.3, (560, 1000, 1.45), 2.4),    # his hands, the loose bricks
    (t_eyes - 0.4, (485, 950, 1.85), 3.0),
    (t_watch_e, (580, 1020, 1.35), 2.8),       # out: his hands and the bricks, while he sleeps
    (H3 + 1.0, (560, 990, 1.55), 3.0),
    (t_went - 0.5, (560, 985, 1.8), 4.0),      # in, slowly, on him and his hand on the glass
])
follow_track = Track([(0, 0.0, 0)])

mood_track = Track([
    (0, mood_vec("curious"), 0),
    (t_theres, mood_vec("unease"), 1.2),
    (t_before, mood_vec("drifting"), 1.5),
    (t_eyes, mood_vec("lonely"), 1.5),
    (WAKE, mood_vec("curious"), 1.0),
    (t_oh, mood_vec("awe"), 1.0),
    (t_went, mood_vec("warm"), 1.5),
])

NIGHT = dict(top=(20, 28, 60), bot=(50, 60, 100), stars=0.8, clouds=0.0, sun=0.0)
sky = Track([(0, SKY(**NIGHT, drone=0.05), 0), (SLEEP, SKY(**NIGHT, drone=0.0), 2.0),
             (WAKE, SKY(**NIGHT, drone=0.05), 2.0)])
class Env:
    def at(self, t):
        return sky.at(t)
env_track = Env()

N.configure(mood_track, pose_track, x_track, cam_track, follow_track, env_track, tally_base=65,
            draw_hook=over, sfx=[(H2 + 0.3, "scritch", 0.12), (H4 - 0.2, "knock_far", 0.10)],
            caption_avoid=[(0, 99, lambda t: (-400, TOP - 10, 1500, F + 40))])
N.BLINKS = [b for b in N.BLINKS if not (SLEEP - 1 < b < WAKE + 0.5)]
N.main("nigel_bane_ep065_reaching.mp4")

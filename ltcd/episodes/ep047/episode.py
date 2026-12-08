"""Day 47 -- WAITING episode (no comments at all on the day 46 posts).
The message is the star.

He is still where day 46 left him: the END OF THE ANTENNA, in space, at sunrise - the day-side Earth below, the sun,
the red/white mast, the blinking beacon + END OF ANTENNA plate, his flag, the space station with its blind down. He stands
on the tip holding the sign up to us: TELL ME WHAT TO DO NEXT IN THE COMMENTS. Dead stare, breathing, the odd blink, eyes
flick down to the sign once. The only beat: he turns the sign to himself, writes "NO AIR UP HERE.", turns it back and keeps
staring. Slow blink. Hard cut. ~21 s.
Copied from ep045 (tests/waiting_ref); only the place + line changed. The tip is drawn by ep046's own code, frozen at the
moment of its ask so everything is exactly where it was left.
"""
import sys, os
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import cairo
from ltcd import FLOOR_Y

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep046_episode", os.path.join(HERE, "..", "ep046", "episode.py"))
E46 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E46)
L.render_frame = _RF; L.sign_front = _SF

HB = E46.TIPX                       # where he did the ask on day 46 (on the tip)
TF = E46.T_ASK + 3.0                # the tip as it looked during the day 46 ask (station parked, blind down)

def cam(x, z, fs=1530):
    return (x, FLOOR_Y - (fs - 960) / z, z)

S = M.Scene(x0=HB - 540)
S.floor = False

def tip(cr, t):
    E46.tip_world(cr, TF + 0.0 * t)
    E46.draw_flag(cr, E46.FLAG_X, FLOOR_Y - 5, 1.0, t, None, planted=True)
S.background(tip)

S.auto_blinks = False
S.blink(2.4, 9.9, 14.6)
S.hold_sign(0.0, 21.0, extra="NO AIR UP HERE.", write_at=6.6, push=False)
CAM0 = cam(HB + 40, 0.62, fs=1560)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0
S.camera(0.5, *cam(HB + 50, 0.70, fs=1580), 20.0)                        # slow creep in
S.set(4.0, "hold_front", "dead_stare", dur=0.12, look=(0.0, 0.85))       # eyes flick down to the sign...
S.set(4.7, "hold_front", "dead_stare", dur=0.12, look=(0.0, 0.0))        # ...and back to us
S.set(18.2, "hold_front", "dead_stare", dur=0.3, lid=1.0)                # one slow blink
S.set(18.65, "hold_front", "dead_stare", dur=0.35)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
    else:
        S.render("day047.mp4")

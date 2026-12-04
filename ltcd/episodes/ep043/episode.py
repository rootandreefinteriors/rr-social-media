"""Day 43 -- WAITING episode (no qualifying comment on the day 42 posts).
The message is the star.

He is still where day 42 left him: the tiny PRIVATE ISLAND - sea everywhere, the one palm, the PRIVATE ISLAND sign, the
coconut on the sand, the private jet N-JUST-ME parked with its nose on the palm and the stairs down, Jerry next to it.
He stands holding the sign up to us: TELL ME WHAT TO DO NEXT IN THE COMMENTS. Dead stare, breathing, the odd blink,
eyes flick down to the sign once. The only beat: he turns the sign to himself, writes "STILL HERE.", turns it
back and keeps staring. Slow blink. Hard cut. ~21 s.
Copied from ep040 (tests/waiting_ref); only the place + line changed. The island is drawn by ep042's own code, frozen
at the moment of its ask so everything is exactly where it was left.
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
_spec = importlib.util.spec_from_file_location("ep042_episode", os.path.join(HERE, "..", "ep042", "episode.py"))
E42 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E42)
L.render_frame = _RF; L.sign_front = _SF

HB = E42.AXI                        # where he did the ask on day 42 (on the island, by the jet stairs)
TF = E42.T_ASK + 3.0                # the island as it looked during the day 42 ask

def cam(x, z, fs=1530):
    return (x, FLOOR_Y - (fs - 960) / z, z)

S = M.Scene(x0=HB - 540)
S.floor = False

def island(cr, t):
    E42.island_world(cr, TF)
S.background(island)

S.auto_blinks = False
S.blink(2.4, 9.9, 14.6)
S.hold_sign(0.0, 21.0, extra="STILL HERE.", write_at=6.6, push=False)
CAM0 = cam(HB, 0.72, fs=1630)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0
S.camera(0.5, *cam(HB, 0.80, fs=1640), 20.0)                              # slow creep in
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
        S.render("day043.mp4")

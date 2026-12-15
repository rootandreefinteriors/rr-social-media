"""Day 54 -- WAITING episode (no comments at all on the day 53 posts).
The message is the star.

He is still where day 53 left him: ROCK BOTTOM, the cave deep under the Earth (stalactites, the pale light shaft from the hole
far above, glowing blue crystals, the ROCK BOTTOM sign, his crater with every rock he ate scattered around it, the bib by the
sign). He wears Bub's conductor's cap. He stands in the light shaft holding the sign up to us: TELL ME WHAT TO DO NEXT IN THE
COMMENTS. Dead stare, breathing, the odd blink, eyes flick down to the sign once. The only beat: he turns the sign to himself,
writes "STILL DOWN HERE.", turns it back and keeps staring. Slow blink. Hard cut. ~21 s.
Copied from ep047 (tests/waiting_ref); only the place + line changed. The cave is drawn by ep053's own code, frozen after its
impact so the rocks and the bib lie exactly where they landed.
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
_spec = importlib.util.spec_from_file_location("ep053_episode", os.path.join(HERE, "..", "ep053", "episode.py"))
E53 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E53)
L.render_frame = _RF; L.sign_front = _SF

HB = E53.BH - 150                   # where he did the ask on day 53
TF = E53.T_ASK + 3.0                # the cave as it looked during the day 53 ask (smoke gone, rocks + bib landed)

def cam(x, z, fs=1530):
    return (x, FLOOR_Y - (fs - 960) / z, z)

S = M.Scene(x0=HB - 540)
S.floor = False

def cave(cr, t):
    E53.bottom_world(cr, TF)
    E53.burst(cr, TF)
S.background(cave)

def cap_prop(cr, t, p, ly):
    if ly == "front": E53.his_cap(cr, t, p)
S.prop(cap_prop)

S.auto_blinks = False
S.blink(2.4, 9.9, 14.6)
S.hold_sign(0.0, 21.0, extra="STILL DOWN HERE.", write_at=6.6, push=False)
CAM0 = cam(HB + 440, 0.60, fs=1560)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0
S.camera(0.5, *cam(HB + 460, 0.66, fs=1580), 20.0)                       # slow creep in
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
        S.render("day054.mp4")

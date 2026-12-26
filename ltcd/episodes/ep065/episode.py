"""Day 65 -- WAITING episode (no comments at all on the day 64 posts).
The message is the star.

He is still where day 64 left him: THE TOWN SQUARE on the night after Christmas (navy sky, stars, the full moon, snowy
roofs with string lights, the big tree, the VISIT SANTA board with the SANTA IS SICK note, the Santa chair with the red
suit + beard lying in the snow beside it, the empty sack, falling snow). He still wears the Santa hat, the HELLO ? sticker
and the bracelet. The friend in the blue beanie stands on the left, the smallest kid hugs her teddy. He holds the sign up
to us: TELL ME WHAT TO DO NEXT IN THE COMMENTS. Dead stare, breathing, the odd blink, eyes flick down to the sign once.
The only beat: he turns the sign to himself, writes "CHRISTMAS IS OVER.", turns it back and keeps staring. Slow blink.
Hard cut. ~21 s. Copied from ep054 (tests/waiting_ref); only the place + line changed. The square, the friend and the kid
are drawn by ep064's own code, frozen in their day-64 ask poses (they keep breathing and blinking).
"""
import sys, os
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import cairo
from ltcd import FLOOR_Y, lerp

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep064_episode", os.path.join(HERE, "..", "ep064", "episode.py"))
E64 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E64)
L.render_frame = _RF; L.sign_front = _SF
E63 = E64.E63

AX = E64.AX                          # where he did the ask on day 64 (TS - 200)
T0 = E64.CUT_ASK + 0.3               # the friend + kid as they stood in the day-64 ask
def te(t): return T0 + t

cam = E64.cam
S = M.Scene(x0=AX - 540)
S.floor = False

def square(cr, t):
    E64.ts_world(cr, te(t))
    E64.snowflakes(cr, te(t), density=0.9)
S.background(square)

def others(cr, t, p, ly):
    if ly != "back": return
    E64.land_prop(cr, te(t), p, "back")         # the suit + beard in the snow by the chair
    E64.draw_sack_world(cr, te(t))              # the empty sack
    E64.draw_kids(cr, te(t))                    # the smallest kid with the teddy
    E64.draw_friend(cr, te(t))                  # the friend in the blue beanie
S.prop(others)

def under_sign(cr, t, p, ly):                   # sticker + bracelet (the sign covers them, as it would)
    if ly != "front": return
    E63.draw_tag(cr, p, written=1.0)
    el, hd = p["relb"], p["rhand"]
    import math
    x, y = lerp(el, hd, 0.8); ang = math.atan2(hd[1] - el[1], hd[0] - el[0])
    E63.draw_bracelet(cr, x, y, ang=ang + math.pi / 2, s=0.8)
S.prop(under_sign)

S.auto_blinks = False
S.blink(2.4, 9.9, 14.6)
S.hold_sign(0.0, 21.0, extra="CHRISTMAS IS OVER.", write_at=6.6, push=False)

def hat(cr, t, p, ly):
    if ly == "front": E64.draw_hat(cr, p, te(t))
S.prop(hat)

CAM0 = cam(AX - 60, 0.66)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0
S.camera(0.5, *cam(AX - 30, 0.72), 20.0)                               # slow creep in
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
        S.render("day065.mp4")

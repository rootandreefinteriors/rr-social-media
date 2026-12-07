"""Day 46: TikTok @andrafobia: "climb much more higher to the end of antenna". See BEATS.md.
On the observation deck at night he reads the card and looks up: the 'antenna' on the spire is two feet tall, with a plate
END OF ANTENNA. He runs right to the ROOF ACCESS door, finds the antenna's EXTEND panel, points Jerry at the button and goes out
into the wind. Jerry can't reach it (tiny arms) and presses it with his snout. On the spire he grabs the little antenna - CLUNK -
it telescopes up and yanks him along. He climbs while it keeps extending: the city falls away, clouds, Santa's sleigh pulls
alongside and checks its list, frost and icicles, an icy rung - he slips and hangs by one hand, a wide shot (a speck on a
hair-thin line), space, a satellite clips his curl, the sun comes up over the curve of the Earth and melts the frost. CLUNK: it
runs out of antenna. He climbs the last rungs to the END OF ANTENNA plate, hauls onto the tip, balances. Pull-out: a speck on a
line off the curve of the Earth. He plants a flag with his own face on it, salutes; a space station drifts by, the astronaut
stares over a drink pouch and pulls the blind down. Ask at the end of the antenna.
"""
import sys, os, math, random
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import cairo
from ltcd import ramp, lerp, FLOOR_Y, pulse
from ink import smooth, sketch_line, draw_text

_RF = L.render_frame
_SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep044_episode", os.path.join(HERE, "..", "ep044", "episode.py"))
E44 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E44)
L.render_frame = _RF; L.sign_front = _SF
E41, E35, E34 = E44.E41, E44.E35, E44.E34

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
_lw = E44._lw
hsh = E44.hsh
keys_at = E44.keys_at

def cam(x, z, fs=1530):
    return (x, FLOOR_Y - (fs - 960) / z, z)

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("balance", lelb=(400, 800), lhand=(260, 760), relb=(680, 800), rhand=(820, 760), lhand_t="open", rhand_t="open")
P_("hang_rim", lelb=(450, 520), lhand=(470, 400), relb=(630, 520), rhand=(610, 400), lhand_t="grip", rhand_t="grip", nowalk=1.0)
P_("reach_r", relb=(700, 1020), rhand=(830, 1110), rhand_t="grip")
P_("point_hi", relb=(660, 780), rhand=(760, 640), rhand_t="point")
P_("salute", relb=(670, 800), rhand=(610, 650), rhand_t="flat", lean=0.0)
P_("plant", relb=(660, 980), rhand=(705, 1080), rhand_t="grip")
P_("hold_flag", relb=(650, 960), rhand=(690, 900), rhand_t="grip")

# ================================================================ places
DECK, HXD, REX_D = E44.DECK, E44.HXD, E44.REX_D
TF = E44.DOOR0 - 0.05                  # the deck with its elevator closed (Jerry is drawn here by us)
PRESS_P = 0.35
REX_P = HXD + 1500.0                   # Jerry when he presses the button
_hb = E41.jerry_head(REX_P, 1, E41.jerry_st(), 0, PRESS_P)
PB_X, PB_Y = _hb[0] + 170.0, _hb[1] + 20.0   # the EXTEND button: exactly where Jerry's snout lands
WALL_X0 = PB_X - 330.0                 # the tower core wall (right end of the deck)
DOORX = PB_X + 820.0                   # ROOF ACCESS door
HX2 = PB_X - 360.0                     # him next to the panel
REX_W = REX_P - 800.0                  # Jerry waiting behind him
TOPX = E44.TOPX                        # the spire's tip (day 44)
AX = TOPX + 300.0                      # the tiny antenna on the cap
CLB = 140000000.0                      # the climb
WX = 150000000.0                       # the wide shot (night)
TIPX = 160000000.0                     # the end of the antenna
PX = 170000000.0                       # the pull-out

# ================================================================ timeline
T_READ = 0.3
T_LOOKUP = 2.35
CUT_INS = 2.9; CUT_BACK = 4.2
T_TURN = 4.75; RUN0 = 4.95
T_PANEL = 6.15; T_EYEJ = 6.75; T_POINT = 7.1; T_POINTUP = 7.65; T_JNOD = 7.95
T_DOOR = 8.4; WALK0, WALK1 = 8.75, 9.3; T_SLAM = 9.45
CUT_JP = 9.6; J_REACH0, J_REACH1 = 9.75, 10.45; J_PRESS = 10.75
CUT_SP = 11.2; T_GRAB = 11.55; T_CLUNK = 12.0
CUT_CLIMB = 12.9
T_CLOUD0, T_CLOUD1 = 14.9, 16.2
SANTA0, SANTA_IN, SANTA_LIST, SANTA_LOOK, SANTA_TICK, SANTA_OUT, SANTA1 = 16.5, 17.3, 17.9, 18.6, 19.2, 19.9, 20.7
FROST0, FROST1 = 20.6, 22.2
T_SLIP = 23.0
CUT_WIDE = 25.4; CUT_CLIMB2 = 26.4; T_FIX = 26.55; T_LOOKUS0, T_LOOKUS1 = 26.85, 27.4
SAT0, SAT_HIT, SAT1 = 27.6, 28.9, 30.4; DUCK0, DUCK1 = 28.45, 29.5
T_SUN = 30.6; MELT0, MELT1 = 31.0, 32.4
T_STOP = 32.6; LAST0, LAST1 = 33.2, 34.5
CUT_TIP = 34.6; HAUL0, HAUL1 = 34.8, 35.35; T_STANDTOP = 35.5; WOB0, WOB1 = 35.6, 36.9
CUT_PULL = 37.2; PULL0, PULL1 = 37.35, 40.2
CUT_TIP2 = 40.4; T_FLAG = 40.55
T_PLANT0, T_PLANT1 = 43.3, 43.75; T_SALUTE = 44.05
ST0, ST_IN = 44.9, 46.2; T_TURNL = 46.0; T_SIP = 46.5; BLOB0 = 46.8; BLIND0, BLIND1 = 47.75, 48.25; T_TURNB = 48.45
T_ASK = 48.9; ASK_HOLD = 5.4
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    if t < CUT_INS - FR: return "deck"
    if t < CUT_BACK - FR: return "ins"
    if t < CUT_JP - FR: return "deck"
    if t < CUT_SP - FR: return "jp"
    if t < CUT_CLIMB - FR: return "spire"
    if t < CUT_WIDE - FR: return "climb"
    if t < CUT_CLIMB2 - FR: return "wide"
    if t < CUT_TIP - FR: return "climb"
    if t < CUT_PULL - FR: return "tip"
    if t < CUT_TIP2 - FR: return "pull"
    return "tip"

# ================================================================ the deck (+ the core wall, door, EXTEND panel)
def jerry_deck(t):
    """(X, face, pitch, st) on the deck."""
    st = E41.jerry_st(look=(1.0, 0.2), smile=0.5)
    if t < RUN0 + 0.15:
        st.update(look=(1.0, -0.6) if t > T_LOOKUP + 0.3 else (1.0, 0.2))
        return REX_D, 1, 0.0, st
    if t < T_PANEL:
        u = ramp(t, RUN0 + 0.15, T_PANEL)
        st.update(walk=(t - RUN0) * 13 * (1 - u), look=(1.0, 0.0))
        return lerp(REX_D, REX_W, smooth(u)), 1, 0.0, st
    X, pitch = REX_W, 0.0
    if t < T_POINT: st.update(look=(1.0, 0.1))
    elif t < T_JNOD: st.update(look=(1.0, -0.8), smile=0.4)
    elif t < T_JNOD + 0.6:
        pitch = 0.10 * math.sin(math.pi * (t - T_JNOD) / 0.3) ** 2; st.update(look=(1.0, -0.5), smile=0.6)
    else: st.update(look=(1.0, 0.0) if t < T_DOOR else (1.0, 0.1), smile=0.55)
    if t >= CUT_JP - FR:
        if t < J_REACH1 + 0.1:
            u = ramp(t, CUT_JP, J_REACH0 + 0.3)
            X = lerp(REX_W, REX_P - 120, smooth(u))
            st.update(arms=0.5 + 0.5 * math.sin(t * 28) if t > J_REACH0 else 0.0, look=(1.0, -0.9), worry=0.4, smile=0.2,
                      walk=(t - CUT_JP) * 12 * (1 - u))
            pitch = -0.06
        else:
            u = smooth(ramp(t, J_REACH1 + 0.1, J_PRESS))
            X = lerp(REX_P - 120, REX_P, u); pitch = lerp(-0.06, PRESS_P, u)
            st.update(look=(1.0, 0.1), lid=0.4 * u, smile=0.5)
    return X, 1, pitch, st

def core_wall(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    x0 = WALL_X0
    cr.rectangle(x0, vy0 - 100, vx1 - x0 + 200, FLOOR_Y - 140 - vy0 + 100); cr.set_source_rgb(0.40, 0.41, 0.46); cr.fill()
    for k in range(-8, 4):
        yy = FLOOR_Y - 140 - 420 * k
        sketch_line(cr, [(x0, yy), (vx1 + 100, yy)], 3, sid=80000 + k % 5, amp=0.2, alpha=0.35)
    sketch_line(cr, [(x0, vy0 - 100), (x0, FLOOR_Y - 140)], 8, sid=80010, amp=0.2)
    # the EXTEND panel
    sk_rect(cr, PB_X - 190, PB_Y - 250, PB_X + 190, PB_Y + 380, 6, sid=80020, fill=(0.85, 0.82, 0.30))
    draw_text(cr, "ANTENNA", PB_X, PB_Y - 190, 62, color=(25, 25, 25))
    lit = J_PRESS <= t < J_PRESS + 0.7
    sk_circ(cr, PB_X, PB_Y + 10, 95, 6, sid=80021, fill=(0.35, 0.85, 0.35) if lit else (0.20, 0.62, 0.25))
    sk_poly(cr, [(PB_X - 45, PB_Y + 40), (PB_X + 45, PB_Y + 40), (PB_X, PB_Y - 35)], 4, sid=80022, fill=(1, 1, 1))
    draw_text(cr, "EXTEND", PB_X, PB_Y + 135, 44, color=(25, 25, 25))
    sk_circ(cr, PB_X, PB_Y + 250, 60, 5, sid=80023, fill=(0.75, 0.20, 0.20))
    sk_poly(cr, [(PB_X - 28, PB_Y + 232), (PB_X + 28, PB_Y + 232), (PB_X, PB_Y + 278)], 3, sid=80024, fill=(1, 1, 1))
    draw_text(cr, "RETRACT", PB_X, PB_Y + 345, 30, color=(25, 25, 25))
    # the door
    dw, dh = 560, 1250
    sk_rect(cr, DOORX - dw / 2 - 30, FLOOR_Y - 140 - dh - 30, DOORX + dw / 2 + 30, FLOOR_Y - 140, 6, sid=80030, fill=(0.30, 0.30, 0.34))
    o = smooth(ramp(t, T_DOOR, T_DOOR + 0.3)) * (1 - ramp(t, T_SLAM - 0.08, T_SLAM, "linear"))
    if o > 0.01:   # the night sky outside, wind streaming out
        cr.rectangle(DOORX - dw / 2, FLOOR_Y - 140 - dh, dw, dh); cr.set_source_rgb(0.05, 0.07, 0.18); cr.fill()
        rr = random.Random(3)
        for k in range(12):
            cr.rectangle(DOORX - dw / 2 + rr.uniform(10, dw - 20), FLOOR_Y - 140 - dh + rr.uniform(20, dh - 40), 8, 8)
        cr.set_source_rgba(1, 1, 0.9, 0.9); cr.fill()
    door_w = dw * (1 - 0.85 * o)
    sk_rect(cr, DOORX - dw / 2, FLOOR_Y - 140 - dh, DOORX - dw / 2 + door_w, FLOOR_Y - 140, 5, sid=80031, fill=(0.80, 0.22, 0.20))
    if o < 0.3:
        cx = DOORX - dw / 2 + door_w / 2
        sk_rect(cr, cx - 220, FLOOR_Y - 140 - dh + 120, cx + 220, FLOOR_Y - 140 - dh + 460, 4, sid=80032, fill=(1, 1, 1))
        draw_text(cr, "ROOF", cx, FLOOR_Y - 140 - dh + 215, 74, color=(200, 30, 30))
        draw_text(cr, "ACCESS", cx, FLOOR_Y - 140 - dh + 300, 64, color=(200, 30, 30))
        draw_text(cr, "AUTHORIZED ONLY", cx, FLOOR_Y - 140 - dh + 395, 36, color=(30, 30, 30))
        sk_circ(cr, DOORX + dw / 2 - 70, FLOOR_Y - 140 - dh / 2, 22, 3, sid=80033, fill=(0.85, 0.80, 0.4))

def deck_wind(cr, t):
    if not (T_DOOR + 0.1 <= t < T_SLAM + 0.3): return
    for i in range(8):
        q = ((t * 1.6 + i / 8) % 1.0)
        y = FLOOR_Y - 1300 + 150 * i
        x = DOORX - 300 - 2600 * q
        sketch_line(cr, [(x, y), (x - 420, y + 15), (x - 760, y - 10)], 6, sid=80100 + i, amp=0.5, color=(1, 1, 1),
                    alpha=0.85 * math.sin(math.pi * q))

def deck_scene(cr, t):
    E44.deck_world(cr, TF)
    core_wall(cr, t)
    X, face, pitch, st = jerry_deck(t)
    E41.draw_jerry(cr, t, X, face, st, pitch=pitch, helmet_on=False)
    if mode(t) == "jp" and J_PRESS <= t < J_PRESS + 0.35:
        L.burst_lines(cr, PB_X, PB_Y, (t - J_PRESS) / 0.35, r0=110, r1=220, n=9, sid=80200)

# ================================================================ the spire tip + the tiny antenna
def ext_at(t):
    """how far the antenna has extended above its 2-ft rest (spire scene only)."""
    if t < T_CLUNK: return 0.0
    u = t - T_CLUNK
    return 140 * min(u, 0.2) / 0.2 + 1800 * max(0.0, u - 0.15) ** 2

SEC = 95.0
def plate(cr, x, y, s=1.0, sid=81000):
    """END OF ANTENNA plate, top-centre at (x, y)."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    sk_rect(cr, -170, 0, 170, 150, 5, sid=sid, fill=(0.96, 0.96, 0.92))
    draw_text(cr, "END OF", 0, 48, 50, color=(30, 30, 30))
    draw_text(cr, "ANTENNA", 0, 108, 56, color=(200, 30, 30))
    cr.restore()

def beacon(cr, t, x, y, r=42, sid=81010):
    on = (t % 1.2) < 0.6
    cr.arc(x, y, r * 3.4, 0, 2 * math.pi); cr.set_source_rgba(1, 0.2, 0.15, 0.30 if on else 0.05); cr.fill()
    sk_circ(cr, x, y, r, 4, sid=sid, fill=(1, 0.25, 0.2) if on else (0.55, 0.15, 0.15))

def tiny_antenna(cr, t, ext):
    yb = FLOOR_Y + 10
    top = FLOOR_Y - 380 - ext
    # sections: the base stub + the ones that slid out (each narrower, with a collar)
    sketch_line(cr, [(AX, yb), (AX, FLOOR_Y - 380)], 14, sid=81020, amp=0.1, color=(0.45, 0.46, 0.50))
    if ext > 1:
        y = FLOOR_Y - 380; k = 0
        while y > top + 1:
            y2 = max(top, y - 420)
            sk_rect(cr, AX - 9, y2, AX + 9, y, 3, sid=81030 + k % 5, fill=(0.85, 0.2, 0.2) if k % 2 == 0 else (0.98, 0.98, 0.98))
            sk_rect(cr, AX - 15, y - 14, AX + 15, y, 3, sid=81040 + k % 5, fill=(0.55, 0.56, 0.60))
            y = y2; k += 1
    sketch_line(cr, [(TOPX + 150, yb), (AX, FLOOR_Y - 120)], 8, sid=81021, amp=0.1, color=(0.45, 0.46, 0.50))
    plate(cr, AX, top + 70, 0.55)
    beacon(cr, t, AX, top - 30)

def spire_scene(cr, t, show_ext=True):
    tt = t + 50.0                             # night in day 44's clock
    E44.panorama(cr, tt, TOPX, E44.HOR_TOP, night=1.0, lights=1.0)
    E44.spire(cr, tt, TOPX, FLOOR_Y, cups=True, beacon=False)
    tiny_antenna(cr, t, ext_at(t) if show_ext else 0.0)

def spire_wind(cr, t):
    for i in range(4):
        q = ((t * 0.9 + i / 4) % 1.0)
        y = FLOOR_Y - 1300 + 260 * i
        x = TOPX - 1300 + 2600 * q
        sketch_line(cr, [(x, y), (x + 300, y - 10), (x + 520, y + 6)], 5, sid=81100 + i, amp=0.5, color=(1, 1, 1),
                    alpha=0.6 * math.sin(math.pi * q))

# ================================================================ the climb (scrolling mast)
YH = 640.0
YT, ST = YH - 170, 260.0
PHK = [(CUT_CLIMB, 0.0), (T_CLOUD0, 3.6), (SANTA0, 7.0), (SANTA1, 13.0), (T_SLIP, 16.5), (T_LOOKUS1, 16.5), (DUCK0, 18.4),
       (DUCK1, 18.4), (T_SUN, 20.5), (T_STOP, 23.0), (LAST0, 23.0), (LAST1, 25.6)]
ALTK = [(CUT_CLIMB - 0.3, 0.0), (T_CLOUD0, 0.15), (T_CLOUD1, 0.33), (SANTA1, 0.42), (T_SLIP, 0.50), (CUT_CLIMB2, 0.56),
        (SAT0, 0.66), (T_SUN, 0.88), (T_STOP, 1.0)]
def ph_at(t): return keys_at(PHK, t)
def alt_at(t):
    a = keys_at(ALTK, t)
    if T_STOP <= t < T_STOP + 0.5: a += 0.004 * math.sin((t - T_STOP) * 30) * (1 - ramp(t, T_STOP, T_STOP + 0.5))
    return a
def climb_speed(t): return (ph_at(t + 0.05) - ph_at(t - 0.05)) / 0.1
def frost_at(t):
    return smooth(ramp(t, FROST0, FROST1)) * (1 - smooth(ramp(t, MELT0, MELT1)))
def sun_k(t): return smooth(ramp(t, T_SUN, T_SUN + 1.6))

def limb_y(a): return lerp(YH + 3400, YH + 1250, smooth(ramp(a, 0.55, 0.85)))
EARTH_R = 9000.0

def earth(cr, t, cx, ly, R, sk, glow_w):
    """the curve of the Earth: blue disc with top at y = ly, a thin atmosphere line, dawn light from the right."""
    cy = ly + R
    cr.arc(cx, cy, R + glow_w * 2.2, 0, 2 * math.pi); cr.set_source_rgba(0.35, 0.60, 1.0, 0.25); cr.fill()
    cr.arc(cx, cy, R + glow_w, 0, 2 * math.pi); cr.set_source_rgba(0.55, 0.78, 1.0, 0.55); cr.fill()
    cr.arc(cx, cy, R, 0, 2 * math.pi); cr.set_source_rgb(lerp(0.06, 0.34, sk), lerp(0.12, 0.58, sk), lerp(0.30, 0.88, sk)); cr.fill()
    # cloud swirls on the night side / day side
    rr = random.Random(17)
    for k in range(26):
        a = -math.pi / 2 + rr.uniform(-0.5, 0.5)
        d = rr.uniform(0.02, 0.22) * R
        x = cx + (R - d) * math.cos(a); y = cy + (R - d) * math.sin(a)
        cr.new_sub_path(); cr.save(); cr.translate(x, y); cr.scale(1, 0.22)
        cr.arc(0, 0, rr.uniform(0.012, 0.03) * R, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.10 + 0.35 * sk); cr.fill()

def stars(cr, x0, y0, x1, y1, n, seed, alpha, size):
    rr = random.Random(seed)
    for k in range(n):
        cr.rectangle(rr.uniform(x0, x1), rr.uniform(y0, y1), size, size)
    cr.set_source_rgba(1, 1, 0.92, alpha); cr.fill()

def climb_bg(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    a = alt_at(t)
    sk = sun_k(t)
    # sky: night navy -> black space
    k = smooth(ramp(a, 0.4, 0.7))
    c = (lerp(0.07, 0.01, k), lerp(0.09, 0.01, k), lerp(0.24, 0.05, k))
    cr.rectangle(vx0 - 200, vy0 - 200, vx1 - vx0 + 400, vy1 - vy0 + 400); cr.set_source_rgb(*c); cr.fill()
    # stars (slow parallax)
    sa = 0.45 + 0.55 * smooth(ramp(a, 0.35, 0.65))
    off = a * 900
    stars(cr, CLB - 1200, -1600 + off, CLB + 1200, 2600 + off, 120, 31, sa, _lw(cr, 4.0))
    stars(cr, CLB - 1200, -1600 + off - 4200, CLB + 1200, -1600 + off, 120, 32, sa, _lw(cr, 4.0))
    # the moon (upper left)
    my = -250 + a * 600
    sk_circ(cr, CLB - 620, my, 150, 5, sid=82000, fill=(0.98, 0.96, 0.82), color=(0.4, 0.4, 0.35))
    for dx, dy, r in ((-40, -30, 28), (50, 40, 20), (-10, 60, 14)):
        cr.arc(CLB - 620 + dx, my + dy, r, 0, 2 * math.pi)
    cr.set_source_rgba(0.75, 0.73, 0.6, 0.6); cr.fill()
    # the sun (comes up over the limb, right)
    ly = limb_y(a)
    if t >= T_SUN - 0.2:
        sy = ly - 60 - 420 * sk
        cr.arc(CLB + 560, sy, 280, 0, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.5, 0.30 * sk); cr.fill()
        cr.arc(CLB + 560, sy, 150, 0, 2 * math.pi); cr.set_source_rgb(1.0, 0.92, 0.62); cr.fill()
    # the city lights below (fall away fast)
    yg = YH + 1100 + a * 14000
    if yg < vy1 + 200:
        cr.rectangle(vx0 - 200, yg, vx1 - vx0 + 400, vy1 - yg + 300); cr.set_source_rgb(0.05, 0.05, 0.10); cr.fill()
        rr = random.Random(41)
        sz = max(_lw(cr, 3), 14 * (1 - a * 4))
        for kk in range(260):
            dx = rr.uniform(-1600, 1600); dd = rr.uniform(0, 2600)
            cr.rectangle(CLB + dx, yg + 30 + dd, sz, sz)
        cr.set_source_rgba(1.0, 0.86, 0.45, 0.95); cr.fill()
    # moonlit sea of clouds below (after passing through)
    yc = YH + 900 + (a - 0.30) * 4000
    if a > 0.28 and yc < vy1 + 300:
        cr.rectangle(vx0 - 200, yc + 120, vx1 - vx0 + 400, vy1 - yc + 300); cr.set_source_rgb(0.62, 0.66, 0.80); cr.fill()
        for i in range(9):
            O.draw_cloud(cr, CLB - 1300 + 330 * i, yc + 60, s=2.6 + 0.5 * (i % 3), alpha=1.0)
    # the Earth
    if ly < vy1 + 400:
        earth(cr, t, CLB, ly, EARTH_R, sk, 70)
    # the mast
    mast(cr, t)

def mast(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    ph = ph_at(t)
    off = (ph * ST)
    hw = 230
    x0, x1 = CLB - hw, CLB + hw
    fr = frost_at(t)
    # bands (red / white), each 6 rungs long, scrolling with his climb
    band = 6 * ST
    b0 = math.floor((vy0 - YT - off) / band) - 1
    b1 = math.ceil((vy1 - YT - off) / band) + 1
    top_y = None
    if t >= T_STOP - 0.4:   # the very last section is right above him
        top_y = YT - 3.0 * ST + (ph - 23.0) * ST
    for b in range(int(b0), int(b1) + 1):
        ya = YT + off + b * band; yb = ya + band
        if top_y is not None and yb < top_y: continue
        ya2 = max(ya, top_y) if top_y is not None else ya
        cr.rectangle(x0, ya2, 2 * hw, yb - ya2); cr.set_source_rgb(*((0.86, 0.22, 0.20) if b % 2 == 0 else (0.97, 0.97, 0.95))); cr.fill()
    lw = _lw(cr, 4)
    # lattice X-bracing
    cr.save(); cr.rectangle(x0, (top_y if top_y is not None else vy0 - 200), 2 * hw, vy1 + 400); cr.clip()
    k0 = int(math.floor((vy0 - YT - off) / ST)) - 2; k1 = int(math.ceil((vy1 - YT - off) / ST)) + 2
    cr.set_line_width(lw * 0.7); cr.set_source_rgba(0.35, 0.10, 0.10, 0.55)
    for kk in range(k0, k1):
        y = YT + off + kk * ST
        cr.move_to(x0, y); cr.line_to(x1, y + ST); cr.move_to(x1, y); cr.line_to(x0, y + ST)
    cr.stroke()
    # rungs
    for kk in range(k0, k1):
        y = YT + off + kk * ST
        cr.rectangle(x0 - 10, y - 12, 2 * hw + 20, 24)
    cr.set_source_rgb(0.55, 0.56, 0.60); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(lw * 0.8); cr.stroke()
    if fr > 0.02:   # ice on the rungs
        for kk in range(k0, k1):
            y = YT + off + kk * ST
            for j in range(5):
                xx = x0 + 40 + 95 * j
                L_ = (26 + 22 * hsh(kk, j)) * fr
                cr.move_to(xx - 10, y + 10); cr.line_to(xx + 10, y + 10); cr.line_to(xx, y + 10 + L_); cr.close_path()
        cr.set_source_rgba(0.80, 0.92, 1.0, 0.95); cr.fill()
    # collars (telescope joints) every 4 bands
    for b in range(int(b0), int(b1) + 1):
        if b % 4: continue
        y = YT + off + b * band
        sk_rect(cr, x0 - 34, y - 30, x1 + 34, y + 30, 5, sid=82100 + b % 5, fill=(0.50, 0.51, 0.56))
    cr.restore()
    # rails
    yt = top_y if top_y is not None else vy0 - 200
    sketch_line(cr, [(x0, yt), (x0, vy1 + 200)], 12, sid=82110, amp=0.15)
    sketch_line(cr, [(x1, yt), (x1, vy1 + 200)], 12, sid=82111, amp=0.15)
    if top_y is not None:
        sk_rect(cr, x0 - 20, top_y - 24, x1 + 20, top_y + 10, 5, sid=82120, fill=(0.55, 0.56, 0.60))
        sketch_line(cr, [(CLB + 120, top_y - 20), (CLB + 120, top_y - 330)], 12, sid=82121, amp=0.1, color=(0.45, 0.46, 0.50))
        sketch_line(cr, [(x0, top_y - 120), (CLB - 420, top_y - 120)], 8, sid=82122, amp=0.1, color=(0.45, 0.46, 0.50))
        plate(cr, CLB - 420, top_y - 120, 0.8)
        beacon(cr, t, CLB + 120, top_y - 360, r=40)

def cloud_pass(cr, t, front=False):
    """the cloud bank he climbs through."""
    a = alt_at(t)
    yc = YH + (a - 0.24) * 45000
    vx0, vy0, vx1, vy1 = O._visible(cr)
    if yc < vy0 - 1400 or yc > vy1 + 1400: return
    rr = random.Random(7 if front else 8)
    for i in range(14 if front else 10):
        x = CLB + rr.uniform(-1300, 1300); y = yc + rr.uniform(-900, 900)
        if front and abs(x - CLB) < 300 and abs(y - YH) < 500: x += 600 * (1 if x > CLB else -1)
        O.draw_cloud(cr, x, y, s=rr.uniform(3.0, 4.6), alpha=0.92 if front else 1.0)

# ---------------------------------------------------------------- Santa
def santa_x(t):
    if t < SANTA_IN: return lerp(CLB + 1900, CLB - 520, smooth(ramp(t, SANTA0, SANTA_IN)))
    if t < SANTA_OUT: return CLB - 520
    u = ramp(t, SANTA_OUT, SANTA1, "inn"); return lerp(CLB - 520, CLB - 3200, u)

def santa(cr, t):
    if not (SANTA0 <= t < SANTA1): return
    x = santa_x(t); y = YH + 380 + 30 * math.sin(t * 3.0)
    if t >= SANTA_OUT: y -= 500 * ramp(t, SANTA_OUT, SANTA1, "inn")
    s = 0.85
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    # two reindeer ahead (to the left), harness lines
    for i, rx in enumerate((-760, -1180)):
        gal = math.sin(t * 9 + i * 1.7)
        sketch_line(cr, [(-150, -40), (rx + 150, -60)], 4, sid=83000 + i, amp=0.2, color=(0.45, 0.30, 0.18))
        sk_ell(cr, rx, -60, 150, 62, 5, sid=83010 + i, fill=(0.62, 0.42, 0.25))
        for lx in (-90, 90):
            sketch_line(cr, [(rx + lx, -20), (rx + lx + 50 * gal * (1 if lx > 0 else -1), 70)], 7, sid=83020 + i, amp=0.2)
        sketch_line(cr, [(rx - 120, -90), (rx - 175, -175)], 10, sid=83030 + i, amp=0.2, color=(0.62, 0.42, 0.25))
        sk_ell(cr, rx - 200, -195, 55, 38, 4, sid=83040 + i, fill=(0.62, 0.42, 0.25))
        cr.arc(rx - 225, -205, 8, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
        cr.arc(rx - 252, -190, 10, 0, 2 * math.pi); cr.set_source_rgb(0.25, 0.18, 0.12); cr.fill()
        for d in (-1, 1):   # antlers
            sketch_line(cr, [(rx - 190, -230), (rx - 190 + 40 * d, -300), (rx - 190 + 75 * d, -310)], 6, sid=83050 + i, amp=0.2, color=(0.45, 0.32, 0.2))
            sketch_line(cr, [(rx - 190 + 40 * d, -300), (rx - 190 + 25 * d, -345)], 6, sid=83060 + i, amp=0.2, color=(0.45, 0.32, 0.2))
    # Santa (sits facing left, head turned to us/him)
    look = 1.0 if SANTA_IN + 0.2 <= t < SANTA_LIST or SANTA_LOOK <= t < SANTA_TICK else (0.0 if t >= SANTA_LIST else -1.0)
    down = SANTA_LIST <= t < SANTA_LOOK or SANTA_TICK <= t < SANTA_OUT
    sk_ell(cr, 40, -160, 135, 125, 6, sid=83100, fill=(0.82, 0.12, 0.14))
    sk_circ(cr, 40, -330, 78, 5, sid=83101, fill=(1.0, 0.86, 0.76))
    sk_poly(cr, [(-30, -380), (110, -380), (60, -500), (20, -470)], 5, sid=83102, fill=(0.82, 0.12, 0.14))
    sk_circ(cr, 20, -480, 22, 4, sid=83103, fill=(1, 1, 1))
    sk_rect(cr, -40, -400, 120, -370, 4, sid=83104, fill=(1, 1, 1))
    ey = -335 + (14 if down else 0)
    for ex in (14, 66):
        cr.arc(ex + 16 * look, ey, 8, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    sk_poly(cr, [(-30, -305), (110, -305), (95, -220), (40, -185), (-15, -220)], 5, sid=83105, fill=(1, 1, 1))   # beard
    # the list: unrolls down past the sleigh
    if t >= SANTA_LIST - 0.1:
        L_ = 120 + 900 * smooth(ramp(t, SANTA_LIST, SANTA_LIST + 0.5))
        sk_rect(cr, 120, -230, 250, -230 + L_, 4, sid=83110, fill=(0.98, 0.95, 0.82))
        cr.set_line_width(_lw(cr, 1.5)); cr.set_source_rgba(0.2, 0.2, 0.2, 0.6)
        for j in range(int(L_ // 40)):
            yy = -200 + 40 * j; cr.move_to(140, yy); cr.line_to(230 - 30 * hsh(j, 3), yy)
        cr.stroke()
        if t >= SANTA_TICK:
            sketch_line(cr, [(150, -40), (175, -10), (225, -80)], 7, sid=83111, amp=0.1, color=(0.8, 0.1, 0.1))
        sk_circ(cr, 145, -220, 28, 4, sid=83112, fill=(1.0, 0.86, 0.76))
    # the sleigh
    sk_poly(cr, [(-180, -120), (240, -120), (300, -260), (330, -260), (290, 20), (-150, 20)], 6, sid=83120, fill=(0.75, 0.10, 0.12))
    sketch_line(cr, [(-220, 70), (330, 70), (380, 20)], 9, sid=83121, amp=0.2, color=(0.85, 0.70, 0.25))
    sketch_line(cr, [(-60, 20), (-60, 70)], 7, sid=83122, amp=0.1, color=(0.85, 0.70, 0.25))
    sketch_line(cr, [(180, 20), (180, 70)], 7, sid=83123, amp=0.1, color=(0.85, 0.70, 0.25))
    sk_ell(cr, 230, -250, 90, 70, 5, sid=83124, fill=(0.55, 0.35, 0.20))      # the sack
    cr.restore()

# ---------------------------------------------------------------- the satellite
def sat_pos(t):
    if t < SAT_HIT:
        u = ramp(t, SAT0, SAT_HIT, "linear")
        return lerp(CLB + 1500, CLB + 20, u), lerp(YH - 220, YH - 190, u), 0.1 * u
    u = ramp(t, SAT_HIT, SAT1, "linear")
    return lerp(CLB + 20, CLB - 1600, u), YH - 190 - 260 * u, 0.1 + 5.0 * u

def satellite(cr, t):
    if not (SAT0 <= t < SAT1): return
    x, y, ang = sat_pos(t)
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    for d in (-1, 1):
        sketch_line(cr, [(d * 60, 0), (d * 130, 0)], 6, sid=84000 + d, amp=0.1)
        sk_rect(cr, d * 130, -55, d * 330, 55, 4, sid=84010 + d, fill=(0.20, 0.32, 0.62))
        cr.set_line_width(_lw(cr, 1.5)); cr.set_source_rgba(0.7, 0.8, 1.0, 0.7)
        for j in range(1, 4):
            xx = d * (130 + 50 * j); cr.move_to(xx, -55); cr.line_to(xx, 55)
        cr.move_to(d * 130, 0); cr.line_to(d * 330, 0); cr.stroke()
    sk_rect(cr, -60, -70, 60, 70, 5, sid=84020, fill=(0.85, 0.75, 0.35))
    sk_ell(cr, 0, -110, 55, 22, 4, sid=84021, fill=(0.9, 0.9, 0.9))
    sketch_line(cr, [(0, -110), (0, -160)], 4, sid=84022, amp=0.1)
    on = (t % 0.6) < 0.3
    cr.arc(0, -165, 10, 0, 2 * math.pi); cr.set_source_rgb(*((0.3, 1.0, 0.4) if on else (0.1, 0.4, 0.15))); cr.fill()
    cr.restore()

# ---------------------------------------------------------------- frost on him
def frost_fx(cr, t, p):
    fr = frost_at(t)
    hx, hy = p["head"]
    if fr > 0.02:
        # frost cap on the head + icicles under it + on the hands
        cr.save(); cr.arc(hx, hy - 4, 118, math.pi * 1.15, math.pi * 1.85); cr.set_line_width(14 * fr); cr.set_source_rgba(0.92, 0.97, 1.0, 0.95); cr.stroke(); cr.restore()
        for j in range(5):
            xx = hx - 70 + 35 * j
            yy = hy + 108 - 8 * abs(j - 2)
            L_ = (40 + 30 * hsh(j, 9)) * fr
            cr.move_to(xx - 12, yy); cr.line_to(xx + 12, yy); cr.line_to(xx, yy + L_); cr.close_path()
        for key in ("lhand", "rhand"):
            x, y = p[key]
            for j in range(3):
                xx = x - 25 + 25 * j; L_ = (24 + 16 * hsh(j, 4)) * fr
                cr.move_to(xx - 8, y + 30); cr.line_to(xx + 8, y + 30); cr.line_to(xx, y + 30 + L_); cr.close_path()
        cr.set_source_rgba(0.80, 0.92, 1.0, 0.95); cr.fill()
        if t < MELT0:   # breath puffs
            q = (t * 0.8) % 1.0
            O.draw_smoke_puff(cr, hx + 40, hy - 160 - 220 * q, 40 + 50 * q, alpha=0.55 * (1 - q) * fr, dark=-0.3)
    if MELT0 <= t < MELT1 + 0.6:   # drips
        for j in range(4):
            q = ((t - MELT0) * 1.4 + j / 4) % 1.0
            O.draw_droplet(cr, hx - 60 + 40 * j, hy + 120 + 400 * q, 13, color=(0.75, 0.88, 1.0))

# ---------------------------------------------------------------- climbing pose
def dangle_ang(t):
    if not (T_SLIP <= t < T_FIX + 0.6): return 0.0
    u = t - T_SLIP
    a = 0.40 * math.sin(u * 4.6) * math.exp(-u * 0.30)
    if t >= T_FIX: a *= 1 - smooth(ramp(t, T_FIX, T_FIX + 0.5))
    return a

def slip_dy(t):
    if t < T_SLIP: return 0.0
    return 2 * ST * smooth(ramp(t, T_SLIP, T_SLIP + 0.25))

def climb_pose(t, p):
    ph = ph_at(t)
    cx = CLB
    bob = 16 * math.sin(2 * math.pi * ph)
    duck = 150 * smooth(ramp(t, DUCK0, DUCK0 + 0.2)) * (1 - smooth(ramp(t, DUCK1 - 0.3, DUCK1)))
    yb = YH + bob + duck
    p["head"] = (cx, yb); p["neck"] = (cx, yb + 128); p["hip"] = (cx, yb + 478)
    for side, key in ((0, "l"), (1, "r")):
        sx = -1 if side == 0 else 1
        u = (ph + side) % 2.0
        if u < 1.0: y = YT + ST * u; x = cx + sx * 175
        else:
            v = u - 1.0; y = YT + ST - ST * smooth(v); x = cx + sx * (175 + 70 * math.sin(math.pi * v))
        p[key + "hand"] = (x, y); p[key + "elb"] = (cx + sx * 250, (y + yb + 128) / 2 + 30)
        w = (ph + side + 1) % 2.0
        fy = YH + 680 + 150 * w if w < 1.0 else YH + 830 - 150 * smooth(w - 1.0)
        p[key + "foot"] = (cx + sx * 120, fy + duck * 0.3); p[key + "knee"] = (cx + sx * 210, (fy + yb + 478) / 2 - 10)
        p[key + "hand_t"] = "mitt"
    if T_SLIP <= t < T_FIX + 0.6:
        # the left hand slips on the ice: he drops two rungs and hangs by the right hand, swinging
        rh = (cx + 175, YT + ST * (ph % 1.0))
        p["rhand"] = rh
        dy = slip_dy(t) * (1 - smooth(ramp(t, T_FIX - 0.05, T_FIX + 0.35)))
        if t < T_FIX:
            q = t * 9.0
            p["lhand"] = (cx - 260 + 50 * math.sin(q), YH + 60 + dy + 60 * math.cos(q * 1.3))
            p["lelb"] = (cx - 230, YH + 160 + dy)
        else:
            p["lhand"] = (cx - 175, YT + ST * (ph % 1.0)); p["lelb"] = (cx - 250, YH + 170)
        for k in L.JOINTS:
            if k in ("rhand", "lhand"): continue
            p[k] = (p[k][0], p[k][1] + dy)
        a = dangle_ang(t)
        if abs(a) > 1e-4:
            c, s_ = math.cos(a), math.sin(a)
            for k in L.JOINTS:
                if k == "rhand": continue
                dx, dy2 = p[k][0] - rh[0], p[k][1] - rh[1]
                p[k] = (rh[0] + dx * c - dy2 * s_, rh[1] + dx * s_ + dy2 * c)
        p["lfoot"] = (p["lfoot"][0] - 30, p["lfoot"][1] + 60); p["rfoot"] = (p["rfoot"][0] + 30, p["rfoot"][1] + 60)
    fr = frost_at(t)
    if fr > 0.05 and not (T_SLIP <= t < T_FIX):   # shivering
        jx = 7 * fr * math.sin(t * 61); jy = 4 * fr * math.cos(t * 53)
        for k in L.JOINTS:
            if k in ("lhand", "rhand"): continue
            p[k] = (p[k][0] + jx, p[k][1] + jy)
    p["nowalk"] = 1.0; p["lag"] = 0.35
    look_santa = SANTA_IN + 0.3 <= t < SANTA_OUT + 0.2
    look_us = T_LOOKUS0 <= t < T_LOOKUS1
    look_sat = SAT0 + 0.5 <= t < DUCK1 + 0.2
    look_sun = T_SUN + 0.3 <= t < T_STOP
    look_up = T_STOP + 0.2 <= t
    p["back"] = 0.0 if (look_santa or look_us or look_sat or look_sun) else 1.0
    if look_santa: p["turn"] = -1.1
    elif look_sat: p["turn"] = 1.1
    elif look_sun: p["turn"] = 0.9
    elif look_us: p["turn"] = 0.0
    if SAT_HIT <= t < SAT_HIT + 0.6: p["curl"] = p.get("curl", 0.0) - 1.2 * (1 - ramp(t, SAT_HIT, SAT_HIT + 0.6))
    return p

def climb_props(cr, t, p, ly):
    if ly == "back":
        return
    cloud_pass(cr, t, front=True)
    santa_front = False
    v = climb_speed(t)
    if v > 1.5 or (CUT_CLIMB <= t < SANTA0 or SANTA1 <= t < T_SLIP or SAT1 <= t < T_STOP):   # speed lines (the mast is still extending)
        k = 1.0 if t < T_STOP else 0.0
        for i in range(9):
            x = CLB - 760 + 190 * i
            if abs(x - CLB) < 260: continue
            y = ((i * 517 + t * 5200) % 2900) - 700
            sketch_line(cr, [(x, y), (x, y + 420 * k)], 6, sid=85000 + i, amp=0.2, color=(1, 1, 1), alpha=0.55 * k)
    satellite(cr, t)
    frost_fx(cr, t, p)
    if T_SLIP <= t < T_SLIP + 0.4:
        L.burst_lines(cr, CLB - 175, YT + 100, (t - T_SLIP) / 0.4, r0=70, r1=170, n=9, sid=85100)
    if T_FIX <= t < T_FIX + 0.3:
        hx, hy = p["lhand"]; L.burst_lines(cr, hx, hy, (t - T_FIX) / 0.3, r0=60, r1=140, n=8, sid=85110)
    if SAT_HIT <= t < SAT_HIT + 0.3:
        L.burst_lines(cr, CLB, YH - 230, (t - SAT_HIT) / 0.3, r0=60, r1=150, n=8, sid=85120)
    if T_STOP <= t < T_STOP + 0.35:
        draw_text(cr, "CLUNK.", CLB - 480, YH - 520, 120, color=(240, 240, 240), alpha=1 - ramp(t, T_STOP, T_STOP + 0.35))

def climb_back(cr, t):
    climb_bg(cr, t)
    santa(cr, t)
    cloud_pass(cr, t, front=False)

# ================================================================ the wide shot (night): a speck on a hair-thin line
def speck(cr, x, y, s=1.0, ang=0.0, hang=True, sid=86000, col=None):
    """a tiny him: hanging by one hand at (x, y) (hang) or standing with feet at (x, y)."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    w = 9
    ck = dict(color=col) if col else {}
    if hang:
        sketch_line(cr, [(0, 0), (-20, 200)], w, sid=sid, amp=0.2, **ck)
        sk_circ(cr, -20, 290, 95, 7, sid=sid + 1, fill=(1, 1, 1))
        sketch_line(cr, [(-20, 380), (-20, 700)], w, sid=sid + 2, amp=0.2, **ck)
        sketch_line(cr, [(-20, 440), (-160, 560)], w, sid=sid + 3, amp=0.2, **ck)
        sketch_line(cr, [(-20, 700), (-80, 950)], w, sid=sid + 4, amp=0.2, **ck)
        sketch_line(cr, [(-20, 700), (50, 950)], w, sid=sid + 5, amp=0.2, **ck)
    else:
        sketch_line(cr, [(-60, 0), (0, -260)], w, sid=sid, amp=0.2, **ck)
        sketch_line(cr, [(60, 0), (0, -260)], w, sid=sid + 1, amp=0.2, **ck)
        sketch_line(cr, [(0, -260), (0, -560)], w, sid=sid + 2, amp=0.2, **ck)
        sketch_line(cr, [(0, -500), (-140, -400)], w, sid=sid + 3, amp=0.2, **ck)
        sketch_line(cr, [(0, -500), (140, -400)], w, sid=sid + 4, amp=0.2, **ck)
        sk_circ(cr, 0, -660, 100, 7, sid=sid + 5, fill=(1, 1, 1))
        sketch_line(cr, [(0, -760), (25, -840), (70, -830)], w, sid=sid + 6, amp=0.2, **ck)
    cr.restore()

WTOP = -5200.0
def wide_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 200, vy0 - 200, vx1 - vx0 + 400, vy1 - vy0 + 400); cr.set_source_rgb(0.04, 0.05, 0.16); cr.fill()
    stars(cr, vx0, vy0, vx1, vy1, 220, 51, 0.9, _lw(cr, 3.0))
    # the city at the bottom + the tower
    yg = 6800.0
    cr.rectangle(vx0 - 200, yg, vx1 - vx0 + 400, 9000); cr.set_source_rgb(0.05, 0.05, 0.10); cr.fill()
    rr = random.Random(61)
    for k in range(700):
        cr.rectangle(WX + rr.uniform(-6500, 6500), yg + rr.uniform(20, 2600), _lw(cr, 3.5), _lw(cr, 3.5))
    cr.set_source_rgba(1.0, 0.86, 0.45, 0.95); cr.fill()
    cr.rectangle(WX - 110, yg - 1300, 220, 1300); cr.set_source_rgb(0.22, 0.25, 0.34); cr.fill()
    # cloud deck
    for i in range(16):
        O.draw_cloud(cr, WX - 6000 + 800 * i, 2300 + 140 * math.sin(i * 1.7), s=7.0 + 2 * (i % 3), alpha=0.95)
    # the mast: a hair-thin line from the tower up to the top
    sketch_line(cr, [(WX, yg - 1300), (WX, WTOP)], max(_lw(cr, 2.6), 30), sid=86100, amp=0.1, color=(0.85, 0.80, 0.80))
    beacon(cr, t, WX, WTOP - 60, r=60)
    # him dangling just under the top
    speck(cr, WX + 10, WTOP + 600, 3.2, ang=dangle_ang(t), hang=True)

# ================================================================ the end of the antenna (space, sunrise)
EARTH_TOP = FLOOR_Y - 1500.0
def tip_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 200, vy0 - 200, vx1 - vx0 + 400, vy1 - vy0 + 400); cr.set_source_rgb(0.01, 0.01, 0.05); cr.fill()
    stars(cr, TIPX - 3500, FLOOR_Y - 5200, TIPX + 3500, FLOOR_Y + 1500, 260, 71, 0.9, _lw(cr, 3.5))
    # the sun up on the right
    cr.arc(TIPX + 760, FLOOR_Y - 1640, 300, 0, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.5, 0.30); cr.fill()
    cr.arc(TIPX + 760, FLOOR_Y - 1640, 130, 0, 2 * math.pi); cr.set_source_rgb(1.0, 0.93, 0.66); cr.fill()
    earth(cr, t, TIPX, EARTH_TOP, 5200.0, 1.0, 60)
    station(cr, t)
    # the mast below the cap
    cr.rectangle(TIPX - 80, FLOOR_Y + 10, 160, 4000); cr.set_source_rgb(0.86, 0.22, 0.20); cr.fill()
    for k in range(6):
        cr.rectangle(TIPX - 80, FLOOR_Y + 300 + 600 * k, 160, 300)
    cr.set_source_rgb(0.97, 0.97, 0.95); cr.fill()
    sketch_line(cr, [(TIPX - 80, FLOOR_Y + 10), (TIPX - 80, FLOOR_Y + 4000)], 8, sid=87000, amp=0.1)
    sketch_line(cr, [(TIPX + 80, FLOOR_Y + 10), (TIPX + 80, FLOOR_Y + 4000)], 8, sid=87001, amp=0.1)
    sk_ell(cr, TIPX, FLOOR_Y + 10, 200, 40, 5, sid=87002, fill=(0.62, 0.63, 0.68))
    # the beacon on its stalk + the plate
    bx = TIPX + 330
    sketch_line(cr, [(TIPX + 150, FLOOR_Y + 10), (bx, FLOOR_Y - 120)], 8, sid=87003, amp=0.1, color=(0.45, 0.46, 0.50))
    sketch_line(cr, [(bx, FLOOR_Y - 60), (bx, FLOOR_Y - 360)], 12, sid=87004, amp=0.1, color=(0.45, 0.46, 0.50))
    plate(cr, bx, FLOOR_Y - 300, 0.8)
    beacon(cr, t, bx, FLOOR_Y - 390, r=44)

def tip_props(cr, t, p, ly):
    if ly != "front": return
    if WOB0 <= t < WOB1 + 0.3:
        L.burst_lines(cr, TIPX, FLOOR_Y - 10, ((t - WOB0) * 2) % 1.0, r0=220, r1=300, n=6, sid=87100) if t < WOB0 + 0.5 else None
    if T_PLANT1 <= t < T_PLANT1 + 0.35:
        L.burst_lines(cr, FLAG_X, FLOOR_Y - 20, (t - T_PLANT1) / 0.35, r0=60, r1=150, n=8, sid=87110)
    if BLOB0 <= t < T_ASK:   # the floating coffee blob
        bx, by = blob_pos(t)
        k = 1 + 0.12 * math.sin(t * 7)
        sk_ell(cr, bx, by, 46 * k, 46 / k, 4, sid=87120, fill=(0.45, 0.28, 0.14))

# ---------------------------------------------------------------- the flag
FLAG_X = TIPX + 175.0
def draw_flag(cr, x, y, s, t, p, planted=False):
    """the flag: a pole with a white cloth showing his own face (eyes + the curl). (x, y) = the hand or the foot of the pole."""
    if planted: x0, yb = x, y
    else: x0, yb = x, y + 260
    top = yb - 820 * s
    sketch_line(cr, [(x0, yb), (x0, top)], 9, sid=88000, amp=0.1, color=(0.55, 0.56, 0.60))
    wv = 10 * math.sin(t * 4)
    pts = [(x0, top), (x0 + 330 * s, top + wv), (x0 + 330 * s, top + 220 * s - wv), (x0, top + 220 * s)]
    sk_poly(cr, pts, 5, sid=88001, fill=(1, 1, 1))
    fx, fy = x0 + 165 * s, top + 115 * s
    sk_circ(cr, fx, fy, 62 * s, 4, sid=88002, fill=(1, 1, 1))
    for ex in (-20, 20):
        cr.arc(fx + ex * s, fy - 6 * s, 9 * s, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    sketch_line(cr, [(fx - 18 * s, fy + 26 * s), (fx + 18 * s, fy + 26 * s)], 4, sid=88003, amp=0.1)
    sketch_line(cr, [(fx, fy - 62 * s), (fx + 12 * s, fy - 100 * s), (fx + 40 * s, fy - 98 * s)], 5, sid=88004, amp=0.1)
    sk_circ(cr, x0, top - 10, 14, 3, sid=88005, fill=(0.85, 0.75, 0.3))

def flag_hand(cr, x, y, s, t, p): draw_flag(cr, x, y, s, t, p)
def flag_planted(cr, x, y, s, t, p): draw_flag(cr, FLAG_X, FLOOR_Y - 5, 1.0, t, p, planted=True)

# ---------------------------------------------------------------- the space station + astronaut
SX1, SY = TIPX - 760.0, FLOOR_Y - 1950.0
def station_x(t):
    if t < ST0: return None
    u = smooth(ramp(t, ST0, ST_IN))
    return lerp(TIPX - 3600, SX1, u) + 25 * (t - ST_IN if t > ST_IN else 0)

def blob_pos(t):
    x = station_x(t) or SX1
    u = t - BLOB0
    return x + 150 + 70 * u, SY + 40 - 30 * u + 20 * math.sin(u * 3)

def station(cr, t):
    x = station_x(t)
    if x is None: return
    y = SY + 15 * math.sin(t * 0.8)
    # solar wings
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 300, y), (x + d * 620, y)], 10, sid=89000 + d, amp=0.1, color=(0.6, 0.6, 0.65))
        sk_rect(cr, x + d * 420 - 140, y - 420, x + d * 420 + 140, y - 60, 4, sid=89010 + d, fill=(0.18, 0.28, 0.58))
        sk_rect(cr, x + d * 420 - 140, y + 60, x + d * 420 + 140, y + 420, 4, sid=89020 + d, fill=(0.18, 0.28, 0.58))
    # the module
    sk_rect(cr, x - 320, y - 150, x + 320, y + 150, 6, sid=89030, fill=(0.88, 0.88, 0.86))
    for k in range(1, 4):
        sketch_line(cr, [(x - 320 + 160 * k, y - 150), (x - 320 + 160 * k, y + 150)], 3, sid=89040 + k, amp=0.1, alpha=0.5)
    # the window + the astronaut
    wx, wy = x + 90, y - 5
    sk_circ(cr, wx, wy, 105, 5, sid=89050, fill=(0.12, 0.14, 0.22))
    cr.save(); cr.arc(wx, wy, 98, 0, 2 * math.pi); cr.clip()
    sk_circ(cr, wx - 10, wy + 10, 80, 4, sid=89051, fill=(0.95, 0.95, 0.95))     # helmet
    sk_circ(cr, wx - 10, wy + 10, 56, 4, sid=89052, fill=(1.0, 0.88, 0.78))     # face
    look = 1.0 if t >= ST_IN - 0.4 else 0.0
    for ex in (-30, 10):
        cr.arc(wx + ex + 10 * look, wy + 2, 7, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    sketch_line(cr, [(wx - 25, wy + 34), (wx + 5, wy + 34)], 3, sid=89053, amp=0.1)
    sip = 1.0 if T_SIP <= t < T_SIP + 0.7 else 0.0
    sk_rect(cr, wx + 18, wy + 30 - 20 * sip, wx + 58, wy + 95 - 20 * sip, 3, sid=89054, fill=(0.85, 0.85, 0.85))
    sketch_line(cr, [(wx + 38, wy + 30 - 20 * sip), (wx + 20, wy + 20 - 25 * sip)], 3, sid=89055, amp=0.1)
    # the blind comes down
    bl = smooth(ramp(t, BLIND0, BLIND1))
    if bl > 0.01:
        cr.rectangle(wx - 110, wy - 110, 220, 220 * bl); cr.set_source_rgb(0.78, 0.76, 0.70); cr.fill()
        cr.set_line_width(_lw(cr, 1.5)); cr.set_source_rgba(0.3, 0.3, 0.3, 0.6)
        for j in range(int(10 * bl)):
            cr.move_to(wx - 110, wy - 110 + 22 * j); cr.line_to(wx + 110, wy - 110 + 22 * j)
        cr.stroke()
    cr.restore()

# ================================================================ the pull-out
P_TOP = 0.0
P_GROUND = 40000.0
P_R = 130000.0
def pull_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 2000, vy0 - 2000, vx1 - vx0 + 4000, vy1 - vy0 + 4000); cr.set_source_rgb(0.01, 0.01, 0.05); cr.fill()
    sz = _lw(cr, 3.2)
    stars(cr, vx0, vy0, vx1, vy1, 300, 81 + int(_scale(cr) * 1000) % 3, 0.9, sz)
    # the Earth (top at P_GROUND), dawn on the right
    earth(cr, t, PX, P_GROUND, P_R, 1.0, max(_lw(cr, 4), 500))
    # the sun on the limb
    sx = PX + 19000; sy = P_GROUND + P_R - math.sqrt(P_R ** 2 - 19000 ** 2) - 2600
    cr.arc(sx, sy, max(_lw(cr, 30), 5500), 0, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.5, 0.25); cr.fill()
    cr.arc(sx, sy, max(_lw(cr, 10), 1800), 0, 2 * math.pi); cr.set_source_rgb(1.0, 0.93, 0.66); cr.fill()
    # the city: a dot of lights at the foot of the line
    cr.arc(PX, P_GROUND + 300, max(_lw(cr, 6), 700), 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.86, 0.45, 0.9); cr.fill()
    # the antenna: a hair-thin line
    cr.move_to(PX, P_GROUND); cr.line_to(PX, P_TOP); cr.set_line_width(max(_lw(cr, 2.6), 60)); cr.set_source_rgb(0.92, 0.55, 0.5); cr.stroke()
    beacon(cr, t, PX + 330, P_TOP - 390, r=44)
    if _scale(cr) > 0.03:
        sk_ell(cr, PX, P_TOP + 10, 200, 40, 5, sid=87002, fill=(0.62, 0.63, 0.68))
        sketch_line(cr, [(PX + 330, P_TOP - 60), (PX + 330, P_TOP - 360)], 12, sid=87004, amp=0.1, color=(0.45, 0.46, 0.50))
        speck(cr, PX, P_TOP, 1.25, hang=False, col=(0.95, 0.95, 0.95))
    else:   # too small to draw: a white dot that stays visible
        cr.arc(PX, P_TOP - 400, _lw(cr, 6), 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill()

def _scale(cr):
    m = cr.get_matrix(); return math.hypot(m.xx, m.yx)

# ================================================================ hooks
def hook_main(t, p):
    m = mode(t)
    if m in ("ins", "jp", "wide", "pull"):
        p["show"] = 0.0
    if m == "deck":
        if WALK1 - 0.05 <= t: p["show"] = 0.0
        if T_DOOR + 0.1 <= t < WALK1:
            p["curl"] = p.get("curl", 0.0) - 0.8
    if m == "spire":
        if t >= T_GRAB:
            ext = ext_at(t)
            gy = FLOOR_Y - 300 - ext
            u = smooth(ramp(t, T_GRAB, T_GRAB + 0.25))
            p["rhand"] = lerp(p["rhand"], (AX - 10, gy), u); p["rhand_t"] = "grip"
            lift = max(0.0, ext - 140)
            if lift > 0:
                for k in L.JOINTS:
                    if k == "rhand": continue
                    p[k] = (p[k][0] + 0.25 * min(lift, 200) , p[k][1] - lift)
                k2 = smooth(ramp(t, T_CLUNK + 0.3, T_CLUNK + 0.55))
                p["lhand"] = lerp(p["lhand"], (AX - 20, gy + 120), k2); p["lhand_t"] = "grip"
                for f in ("lfoot", "rfoot"):
                    p[f] = (p[f][0], p[f][1] + 40 * math.sin(t * 18 + (0 if f == "lfoot" else 1.5)))
                p["nowalk"] = 1.0
    if m == "climb":
        p = climb_pose(t, p)
    if m == "tip":
        if t < HAUL1:
            dy = 820 * (1 - smooth(ramp(t, HAUL0, HAUL1)))
            for k in L.JOINTS: p[k] = (p[k][0], p[k][1] + dy)
            u = smooth(ramp(t, HAUL0 + 0.1, HAUL1))
            p["lhand"] = lerp((TIPX - 130, FLOOR_Y - 20), p["lhand"], u)
            p["rhand"] = lerp((TIPX + 130, FLOOR_Y - 20), p["rhand"], u)
            p["lelb"] = lerp((TIPX - 200, FLOOR_Y + 120 + dy * 0.3), p["lelb"], u)
            p["relb"] = lerp((TIPX + 200, FLOOR_Y + 120 + dy * 0.3), p["relb"], u)
            p["lhand_t"] = p["rhand_t"] = "grip"
        if WOB0 <= t < WOB1:
            a = 0.11 * math.sin((t - WOB0) * 7.5) * (1 - ramp(t, WOB1 - 0.4, WOB1))
            fx, fy = (p["lfoot"][0] + p["rfoot"][0]) / 2, FLOOR_Y
            c, s_ = math.cos(a), math.sin(a)
            for k in L.JOINTS:
                if k in ("lfoot", "rfoot"): continue
                dx, dy = p[k][0] - fx, p[k][1] - fy
                p[k] = (fx + dx * c - dy * s_, fy + dx * s_ + dy * c)
        if T_PLANT0 <= t < T_PLANT1 + 0.1:
            u = smooth(ramp(t, T_PLANT0, T_PLANT1))
            p["rhand"] = lerp(p["rhand"], (FLAG_X, FLOOR_Y - 320), u)
    return p

def props_main(cr, t, p, ly):
    m = mode(t)
    if m == "climb":
        climb_props(cr, t, p, ly)
    if m == "tip":
        tip_props(cr, t, p, ly)
    if m == "spire" and ly == "front":
        spire_wind(cr, t)
        if T_CLUNK <= t < T_CLUNK + 0.4:
            draw_text(cr, "CLUNK.", AX + 420, FLOOR_Y - 900, 120, color=(240, 240, 240), alpha=1 - ramp(t, T_CLUNK, T_CLUNK + 0.4))
    if m == "deck" and ly == "front":
        deck_wind(cr, t)

# ================================================================ world
def world(cr, t):
    m = mode(t)
    if m in ("deck", "jp"):
        deck_scene(cr, t)
    elif m in ("ins", "spire"):
        spire_scene(cr, t)
    elif m == "climb":
        climb_back(cr, t)
    elif m == "wide":
        wide_world(cr, t)
    elif m == "tip":
        tip_world(cr, t)
    elif m == "pull":
        pull_world(cr, t)

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=HXD - 540)
S.auto_blinks = True
S.floor = False
S.card("andrafobia", "climb much more higher to the end of antenna", "0", t0=0.3)
CAM_A = cam(HXD - 380, 0.52, fs=1650)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_main)
S.background(world)
S.prop(props_main)
deadpan_pull = E35.deadpan_pull

# ---------------------------------------------------------------- A: the deck
S.camera(0.0, *cam(HXD - 300, 0.55, fs=1650), 2.4, "linear")
S.read_card(T_READ, react="deadpan", lines=2)
S.set(T_LOOKUP, "stand", "deadpan", dur=0.12, look=(0.3, -1.0), lid=0.2)
S.set(T_LOOKUP + 0.18, "stand", "deadpan", dur=0.3, look=(0.3, -1.0), lid=0.15, tilt=-0.1)
# insert: the spire's tiny antenna
S.cut(CUT_INS - FR, cam=(AX - 60, FLOOR_Y - 330, 1.0))
S.camera(CUT_INS, AX - 60, FLOOR_Y - 360, 1.08, CUT_BACK - CUT_INS, "linear")
S.sfx(CUT_INS, "wind", 0.05, dur=1.2)
S.sfx(CUT_INS + 0.4, "tick", 0.02); S.sfx(CUT_INS + 1.6, "tick", 0.02)
S.cut(CUT_BACK - FR, cam=cam(HXD - 150, 0.60, fs=1650))
S.set(CUT_BACK - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
# runs right; Jerry follows
S.set(T_TURN, "stand", "deadpan", dur=0.25, turn=0.8, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, HX2 - 540, dur=1.0)
S.camera(RUN0, *cam(HX2 - 150, 0.50, fs=1650), 1.15)
for k in range(4): S.sfx(RUN0 + 0.25 + 0.27 * k, "thud", 0.045)
S.set(T_PANEL, "stand", "deadpan", dur=0.3, turn=0.5, look=(0.6, -1.0), lid=0.2, tilt=-0.06)
S.set(T_EYEJ, "stand", "deadpan", dur=0.25, turn=-0.5, look=(-1.0, -0.6), lid=0.35)
S.set(T_POINT, "point_hi", "deadpan", dur=0.3, turn=0.3, look=(-0.8, -0.6), lid=0.35)
S.sfx(T_POINT + 0.2, "tap", 0.04)
S.set(T_POINTUP, "point_up", "deadpan", dur=0.3, turn=0.0, look=(-0.6, -0.6), lid=0.35)
S.set(T_DOOR - 0.15, "stand", "deadpan", dur=0.3, turn=0.8, look=(1.0, 0.0), lid=0.35)
S.sfx(T_DOOR, "wind", 0.10, dur=1.2); S.sfx(T_DOOR, "clack", 0.05)
S.camera(T_DOOR - 0.2, *cam(DOORX - 500, 0.50, fs=1650), 0.8)
S.walk_to(WALK0, DOORX - 540, dur=WALK1 - WALK0)
S.sfx(T_SLAM, "thud", 0.11); S.shake(T_SLAM, 0.25, 8)

# ---------------------------------------------------------------- Jerry and the button
S.cut(CUT_JP - FR, cam=(PB_X - 600, PB_Y + 380, 0.50))
for k in range(5): S.sfx(J_REACH0 + 0.14 * k, "squeak", 0.02)
S.sfx(J_PRESS, E41.snd("beep.wav"), 0.08)
S.sfx(J_PRESS + 0.25, "whine", 0.03, dur=0.5)

# ---------------------------------------------------------------- B: the spire - CLUNK
S.cut(CUT_SP - FR, cam=(TOPX + 150, FLOOR_Y - 640, 0.58), x=TOPX - 540)
S.x = TOPX - 540
S.set(CUT_SP - FR, "stand", "deadpan", dur=0.0, turn=0.7, look=(1.0, 0.2), lid=0.35)
S.set(T_GRAB - 0.15, "reach_r", "deadpan", dur=0.3, turn=0.7, look=(1.0, 0.3), lid=0.35)
S.sfx(T_GRAB + 0.2, "tok", 0.04)
S.sfx(T_CLUNK, "clack", 0.12); S.sfx(T_CLUNK + 0.02, "thud", 0.08); S.shake(T_CLUNK, 0.3, 10)
S.set(T_CLUNK + 0.12, "hang_rim", "holding_it", dur=0.2, turn=0.3, look=(0.3, -0.8), lid=0.15, nowalk=1.0)
S.sfx(T_CLUNK + 0.2, "slide_up", 0.07)
S.camera(T_CLUNK + 0.15, TOPX + 250, FLOOR_Y - 1700, 0.58, CUT_CLIMB - T_CLUNK - 0.15, "inn")

# ---------------------------------------------------------------- C: the climb
CAM_C = (CLB + 40, 600.0, 0.62)
S.cut(CUT_CLIMB - FR, cam=CAM_C, x=CLB - 540)
S.x = CLB - 540
S.set(CUT_CLIMB - FR, "stand", "deadpan", dur=0.0, lid=0.35, nowalk=1.0)
def climb_sfx(t0, t1, g=0.016):
    ph0 = ph_at(t0); t = t0
    while t < t1:
        ph = ph_at(t)
        if int(ph) != int(ph0): S.sfx(t, "squeak", g); ph0 = ph
        t += 1 / 30
climb_sfx(CUT_CLIMB, T_SLIP)
S.sfx(CUT_CLIMB, "whoosh", 0.05, dur=2.0)
S.sfx(T_CLOUD0 + 0.2, "whoosh", 0.07, dur=1.3)
# Santa
for k in range(6): S.sfx(SANTA0 + 0.4 + 0.2 * k, "ding", 0.012 if k % 2 else 0.018)
S.set(SANTA_IN + 0.3, "stand", "deadpan", dur=0.3, lid=0.4, nowalk=1.0, look=(-1.0, 0.1))
S.sfx(SANTA_LIST, "flip", 0.05)
S.sfx(SANTA_TICK, "scribble", 0.04, dur=0.25)
S.set(SANTA_TICK + 0.1, "stand", "dead_stare", dur=0.2, nowalk=1.0, look=(-1.0, 0.1))
for k in range(4): S.sfx(SANTA_OUT + 0.1 + 0.2 * k, "ding", 0.012)
S.set(SANTA_OUT + 0.25, "stand", "deadpan", dur=0.3, lid=0.35, nowalk=1.0)
# the cold
S.sfx(FROST0, "wind", 0.07, dur=2.4)
S.set(FROST0 + 0.4, "stand", "holding_it", dur=0.5, lid=0.3, nowalk=1.0)
# the slip
S.sfx(T_SLIP, "squeak", 0.08); S.shake(T_SLIP, 0.3, 10)
hb = T_SLIP + 0.3; gap = 0.42
while hb < CUT_CLIMB2 + 0.2:
    S.sfx(hb, "thud", 0.06); S.sfx(hb + 0.11, "thud", 0.04); hb += gap; gap = max(0.28, gap * 0.94)
S.cut(CUT_WIDE - FR, cam=(WX, -900.0, 0.105))
S.sfx(CUT_WIDE, "wind", 0.06, dur=0.9)
S.cut(CUT_CLIMB2 - FR, cam=(CLB + 40, 640.0, 0.70))
S.sfx(T_FIX, "tok", 0.08); S.sfx(T_FIX + 0.02, "thud", 0.06)
S.set(T_FIX + 0.1, "stand", "deadpan", dur=0.25, lid=0.4, nowalk=1.0)
S.set(T_LOOKUS0, "stand", "dead_stare", dur=0.2, nowalk=1.0)
S.set(T_LOOKUS1, "stand", "deadpan", dur=0.2, lid=0.35, nowalk=1.0)
S.camera(T_LOOKUS1, *CAM_C, 0.5)
climb_sfx(T_LOOKUS1, DUCK0)
# satellite
S.sfx(SAT0 + 0.2, "boop", 0.02); S.sfx(SAT0 + 0.8, "boop", 0.02); S.sfx(SAT0 + 1.4, "boop", 0.025)
S.set(SAT0 + 0.5, "stand", "deadpan", dur=0.3, lid=0.3, nowalk=1.0, look=(1.0, 0.0))
S.set(DUCK0 - 0.15, "stand", "holding_it", dur=0.12, ease="snap", nowalk=1.0, look=(1.0, -0.3), eyescale=1.12, lid=0.0)
S.sfx(SAT_HIT, "boing", 0.07)
S.set(DUCK1, "stand", "deadpan", dur=0.3, lid=0.4, nowalk=1.0, look=(-1.0, -0.2))
climb_sfx(DUCK1, T_STOP)
# sunrise + thaw
S.set(T_SUN + 0.3, "stand", "deadpan", dur=0.5, lid=0.25, nowalk=1.0, look=(1.0, 0.0))
S.sfx(T_SUN + 0.2, "twinkle", 0.025)
for k in range(4): S.sfx(MELT0 + 0.3 + 0.35 * k, "drip", 0.035)
S.set(MELT1, "stand", "deadpan", dur=0.4, lid=0.35, nowalk=1.0, look=(1.0, 0.0))
# CLUNK - out of antenna
S.sfx(T_STOP, "clack", 0.12); S.sfx(T_STOP + 0.02, "thud", 0.08); S.shake(T_STOP, 0.35, 12)
S.set(T_STOP + 0.2, "stand", "deadpan", dur=0.3, lid=0.35, nowalk=1.0)
climb_sfx(LAST0, LAST1, 0.02)

# ---------------------------------------------------------------- D: the end of the antenna
S.cut(CUT_TIP - FR, cam=cam(TIPX + 60, 0.50, fs=1500), x=TIPX - 540)
S.x = TIPX - 540
S.set(CUT_TIP - FR, "hang_rim", "holding_it", dur=0.0, look=(0.0, -0.6), lid=0.2)
S.sfx(HAUL0 + 0.1, "squeak", 0.04); S.sfx(HAUL1, "thud", 0.07)
S.set(HAUL1 - 0.1, "crouch", "deadpan", dur=0.2, look=(0.0, 0.3), lid=0.35)
S.set(T_STANDTOP, "balance", "holding_it", dur=0.25, look=(0.0, 0.2), lid=0.25)
S.sfx(WOB0, "whine", 0.015, dur=1.0)
S.set(WOB1, "stand", "deadpan", dur=0.35, look=(0.6, 0.6), lid=0.35)
S.set(WOB1 + 0.2, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
# the pull-out
S.cut(CUT_PULL - FR, cam=(PX, (960 - 900) / 0.36, 0.36))
_N = 24
for _i in range(_N):
    _u = 1 - (1 - (_i + 1) / _N) ** 2
    _z = 0.36 * (0.02 / 0.36) ** _u
    _ys = lerp(900, 520, _u)
    S.camera(PULL0 + (PULL1 - PULL0) * _i / _N, PX, (960 - _ys) / _z, _z, (PULL1 - PULL0) / _N, "linear")
S.sfx(PULL0, "whoosh", 0.05, dur=2.6)
# the flag
S.cut(CUT_TIP2 - FR, cam=cam(TIPX + 60, 0.50, fs=1500))
S.set(CUT_TIP2 - FR, "stand", "dead_stare", dur=0.0, look=(0.0, 0.0))
S.t = T_FLAG
deadpan_pull(S, T_FLAG, "flag", flag_hand, (0, 0), held=True)
S.set(T_FLAG + 2.3, "hold_flag", "deadpan", dur=0.3, look=(0.4, -0.3), lid=0.35)
S.set(T_PLANT0, "plant", "deadpan", dur=0.4, look=(0.5, 0.6), lid=0.35)
S.hide("flag", T_PLANT1)
S.place("flag_planted", flag_planted, (FLAG_X, FLOOR_Y), t_on=T_PLANT1, layer="back")
S.sfx(T_PLANT1, "tok", 0.09); S.sfx(T_PLANT1 + 0.02, "thud", 0.06)
S.set(T_SALUTE, "salute", "dead_stare", dur=0.3, look=(0.0, 0.0), lid=0.3)
S.sfx(T_SALUTE + 0.25, "tap", 0.03)
S.camera(T_SALUTE, *cam(TIPX - 150, 0.47, fs=1500), 1.2)
# the space station
S.sfx(ST0 + 0.3, "whine", 0.012, dur=1.5)
S.set(T_TURNL, "stand", "deadpan", dur=0.4, turn=-0.7, look=(-1.0, -0.6), lid=0.35)
S.sfx(T_SIP + 0.1, "slurp", 0.03)
S.sfx(BLOB0 + 0.1, "blub", 0.02)
S.sfx(BLIND0, "zip_down", 0.04)
S.set(T_TURNB, "stand", "deadpan", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.camera(T_TURNB, *cam(TIPX - 60, 0.50, fs=1500), 0.5)

# ---------------------------------------------------------------- the ask (end of the antenna)
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(TIPX - 30, 0.55, fs=1500), 3.0)
S.blink(6.5, 15.9, 24.0, 33.9, 45.4)
S.camkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day046.mp4")

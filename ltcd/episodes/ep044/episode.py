"""Day 44: TikTok @rymanyegrovo: "go to a city climb the tallest tower and admire how big the city is". See BEATS.md.
He reads the card on the private island; a skyline sits on the horizon. He rides Jerry across the sea (a seagull sits on his head),
they climb out at BIG CITY's harbour and Jerry shakes off like a dog. THE TALLEST TOWER: the camera tilts up and up. The elevator
line is 6 hours, so he digs two suction cups out of his hip and climbs the outside. An office worker stares at him over his coffee;
Jerry can't climb (tiny arms) and queues. A gust pops a cup - he dangles - slaps it back on, sprints to the top, hauls himself onto
the spire's tip, turns and looks out: the city goes to the horizon (the island + jet a speck at sea). His eyes widen, a real small
smile; the sun sets and the lights come on across the whole city; king-of-the-world pose. Button: DING - Jerry corks out of the
observation deck elevator. He drops down beside it. Ask on the deck, night city behind.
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
_spec = importlib.util.spec_from_file_location("ep042_episode", os.path.join(HERE, "..", "ep042", "episode.py"))
E42 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E42)
L.render_frame = _RF; L.sign_front = _SF
E41 = E42.E41
E33, E34, E35 = E41.E33, E41.E34, E41.E35

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E33.cam
_lw = E42._lw

def hsh(*a):
    """deterministic 0..1 hash."""
    x = 0
    for v in a: x = (x * 1000003 + int(v) * 7919 + 12345) & 0xFFFFFFFF
    x ^= x >> 13; x = (x * 0x5bd1e995) & 0xFFFFFFFF; x ^= x >> 15
    return (x & 0xFFFFFF) / float(0xFFFFFF)

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("hold_cups", relb=(650, 960), rhand=(690, 900), rhand_t="grip")
P_("balance", lelb=(400, 800), lhand=(260, 760), relb=(680, 800), rhand=(820, 760), lhand_t="open", rhand_t="open")
P_("king", lelb=(390, 760), lhand=(240, 660), relb=(690, 760), rhand=(840, 660), lhand_t="open", rhand_t="open", lean=0.0)
P_("hang_rim", lelb=(450, 520), lhand=(470, 400), relb=(630, 520), rhand=(610, 400), lhand_t="grip", rhand_t="grip", nowalk=1.0)

# ================================================================ places
ISL = E42                          # the private island (day 42)
X_STOP, PALM_X, REX_I, AXI = E42.X_STOP, E42.PALM_X, E42.REX_I, E42.AXI
TF = E42.T_ASK + 3.0               # the island exactly as it was left
SHORE = PALM_X + 900 + 250         # where the sand meets the sea on the right
CITY = 80000000.0                  # BIG CITY harbour promenade
HARB = CITY - 2600.0               # the harbour edge (water to the left)
TX = CITY + 3400.0                 # THE TALLEST TOWER (centre)
TW = 1200.0                        # half width of its shaft
TH = 12000.0                       # roof height above the street (200 floors)
FLH = TH / 200.0
HX = TX - TW - 700.0               # him at the foot of the tower
REX_B = HX - 1150.0                # Jerry next to him
DOOR_X = TX - 650.0                # the observation deck elevator door (lobby)
LINE_X0 = DOOR_X - 380.0           # the line of tourists starts here and runs left
N_LINE = 15; LINE_DX = 210.0
REX_LINE = LINE_X0 - N_LINE * LINE_DX - 560.0
CLB = 90000000.0                   # the climb (scrolling facade) - him at x = CLB
TOPX = 100000000.0                 # the spire's tip: he stands at FLOOR_Y
DECK = 110000000.0                 # the observation deck
ELV_X = DECK - 1400.0              # the deck elevator
REX_D = DECK - 700.0               # Jerry lands here on the deck
HXD = DECK + 520.0                 # him on the deck (the ask)

# ================================================================ timeline
T_READ = 0.3
T_LOOKR, T_TURNR = 2.4, 2.6
T_JW0, T_JW1 = 2.25, 2.85
CUT_RIDE = 3.0; WADE0 = 3.15
GULL0, GULL_SIT, GULL_OUT, GULL_GONE = 4.3, 4.8, 5.9, 6.5
CUT_DOCK = 7.1; J_OUT1 = 7.75; J_WALK1 = 8.3; SHAKE0, SHAKE1 = 8.35, 9.0
CUT_STAND = 9.1; T_UP = 9.3; TILT0, TILT1 = 9.55, 11.75
CUT_BACK = 12.15; T_LINE = 12.95; J_LINE0, J_LINE1 = 13.5, 14.3
T_PULL = 14.5
CUT_CLIMB = 17.2; SLAP1, SLAP2 = 17.35, 17.62
T_WORKER = 19.25; T_SIP = 19.95
CUT_JER = 20.8; J_GIVEUP = 22.25; J_BACK = 22.65
CUT_CLIMB2 = 23.2
T_GUST = 27.3; T_POPOFF = 27.55
CUT_WIDE = 28.4; CUT_CLIMB3 = 29.2; T_FIX = 29.9; T_LOOKUS0, T_LOOKUS1 = 30.15, 30.7
T_SPRINT = 30.8
CUT_TOP = 33.6; HAUL0, HAUL1 = 34.05, 34.65; T_STANDTOP = 34.85; WOB0, WOB1 = 35.0, 36.2
T_TURN_OUT = 36.3; PULL0, PULL1 = 36.5, 39.4
CUT_FACE = 39.6; CUT_NIGHT = 42.0; CUT_KING = 44.6
CUT_DECK = 46.5; T_DING = 46.8; DOOR0, DOOR1 = 46.95, 47.3; T_CORK = 47.65; T_JLAND = 48.05
T_DROP0, T_DLAND = 48.15, 48.45
T_ASK = 48.95; ASK_HOLD = 5.4
T_END = T_ASK + 6.9 + ASK_HOLD

def mode(t):
    if t < CUT_RIDE - FR: return "isl"
    if t < CUT_DOCK - FR: return "wade"
    if t < CUT_STAND - FR: return "dock"
    if t < CUT_CLIMB - FR: return "base"
    if t < CUT_JER - FR: return "climb"
    if t < CUT_CLIMB2 - FR: return "jer"
    if t < CUT_WIDE - FR: return "climb"
    if t < CUT_CLIMB3 - FR: return "wide"
    if t < CUT_TOP - FR: return "climb"
    if t < CUT_DECK - FR: return "top"
    return "deck"

def keys_at(keys, t):
    """piecewise-linear value from [(t, v), ...]."""
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= t < b: return va + (vb - va) * (t - a) / (b - a) if b > a else vb
    return keys[-1][1]

# ================================================================ Jerry state per scene
def jerry_state(t):
    """(X, lift, face, pitch, st) or None."""
    m = mode(t)
    st = E41.jerry_st(look=(1.0, 0.2), smile=0.5)
    if m == "isl":
        X = REX_I
        if t >= T_JW0:
            u = ramp(t, T_JW0, T_JW1); X = REX_I + 300 * smooth(u)
            st.update(walk=(t - T_JW0) * 14 * (1 - u), look=(1.0, 0.0))
        if t < T_LOOKR: st.update(look=(0.6, 0.3))
        return X, 0.0, 1, 0.0, st
    if m == "wade":
        X = wade_x(t)
        st.update(walk=(t - WADE0) * 9 if t > WADE0 else 0.0, look=(1.0, -0.1), smile=0.55)
        if GULL_SIT <= t < GULL_OUT: st.update(look=(0.6, -0.9))
        return X, -wade_depth(X), 1, 0.0, st
    if m == "dock":
        if t < J_OUT1:
            u = ramp(t, CUT_DOCK, J_OUT1)
            X = lerp(HARB - 900, HARB + 250, u); lift = -lerp(520, 0, smooth(u)); pitch = -0.12 * math.sin(math.pi * u)
            st.update(walk=t * 10, look=(1.0, 0.0))
            return X, lift, 1, pitch, st
        if t < SHAKE0:
            u = ramp(t, J_OUT1, J_WALK1)
            X = lerp(HARB + 250, HARB + 1050, smooth(u)); st.update(walk=(t - J_OUT1) * 12, look=(1.0, 0.0))
            return X, 0.0, 1, 0.0, st
        X = HARB + 1050
        k = ramp(t, SHAKE0, SHAKE0 + 0.1) * (1 - ramp(t, SHAKE1 - 0.15, SHAKE1))
        st.update(look=(0.2 * math.sin(t * 50), -0.2), lid=0.7 * k, smile=0.3)
        return X, 0.0, 1, 0.07 * math.sin(t * 46) * k, st
    if m == "base":
        if t < J_LINE0:
            st.update(look=(1.0, -0.8) if TILT0 <= t < CUT_BACK else (1.0, 0.2))
            if t >= T_LINE: st.update(look=(-1.0, 0.1))
            return REX_B, 0.0, 1 if t < T_LINE + 0.2 else -1, 0.0, st
        u = ramp(t, J_LINE0, J_LINE1)
        X = lerp(REX_B, REX_LINE, smooth(u)); st.update(walk=(t - J_LINE0) * 13 * (1 - u), look=(-1.0, 0.0))
        if t >= J_LINE1: st.update(look=(1.0, 0.3), smile=0.45)
        return X, 0.0, -1 if t < J_LINE1 + 0.2 else 1, 0.0, st
    if m == "jer":
        X = TX - TW - 330
        if t < J_GIVEUP:
            k = ramp(t, CUT_JER, CUT_JER + 0.2)
            lift = 280 * abs(math.sin((t - CUT_JER) * 5.0)) * k
            st.update(arms=0.5 + 0.5 * math.sin(t * 30), look=(1.0, -1.0), worry=0.5, smile=0.1, walk=t * 20 * k)
            return X, lift, 1, -0.30 * k, st
        if t < J_BACK:
            st.update(look=(-0.2, 0.0), worry=0.7, smile=-0.1, lid=0.3)
            return X, 0.0, 1, 0.0, st
        u = t - J_BACK
        st.update(walk=u * 12, look=(-1.0, 0.1), worry=0.4, smile=0.1)
        return X - 900 * u, 0.0, -1, 0.0, st
    return None

def wade_x(t):
    if t < WADE0: return SHORE - 1500
    u = t - WADE0
    return SHORE - 1500 + 950 * u

def wade_depth(X):
    return 430 * smooth((X - SHORE + 300) / 1100)

def seat(t):
    s = jerry_state(t)
    X, lift, face, pitch, st = s
    x, y = E33.rex_world(X, lift, pitch, face, 215, 615)
    return (x, y - O._walkbob(st))

def draw_jerry_now(cr, t):
    s = jerry_state(t)
    if s is None: return
    X, lift, face, pitch, st = s
    E41.draw_jerry(cr, t, X, face, st, lift=lift, pitch=pitch, helmet_on=False)

# ================================================================ far skyline (from the island / sea)
SKY_B = [(-1, 90, 0.0), (0, 150, 0.0), (1, 110, 0.0), (2, 60, 1.0), (3, 210, 0.0), (4, 130, 0.0), (5, 80, 0.0), (6, 170, 0.0),
         (7, 100, 0.0), (8, 140, 0.0), (9, 70, 0.0), (10, 120, 0.0)]
def skyline(cr, x, yb, k, alpha=1.0):
    """the city on the horizon, tallest tower in the middle. x = centre, yb = horizon, k = scale."""
    lw = _lw(cr, 2.5)
    col = (0.60, 0.67, 0.80)
    cr.save(); cr.translate(x, yb); cr.scale(k, k)
    for i in range(-14, 15):
        if i == 0: continue
        w = 38 + 30 * hsh(i, 1); h = 40 + 170 * hsh(i, 2) * (1 - abs(i) / 18.0)
        bx = i * 46 - w / 2
        cr.rectangle(bx, -h, w, h); cr.set_source_rgba(*col, alpha); cr.fill_preserve()
        cr.set_source_rgba(0.35, 0.40, 0.52, alpha); cr.set_line_width(lw / k); cr.stroke()
    # the tallest tower
    cr.rectangle(-24, -520, 48, 520); cr.set_source_rgba(0.55, 0.63, 0.78, alpha); cr.fill_preserve()
    cr.set_source_rgba(0.30, 0.36, 0.50, alpha); cr.set_line_width(lw / k); cr.stroke()
    cr.rectangle(-15, -580, 30, 60); cr.set_source_rgba(0.55, 0.63, 0.78, alpha); cr.fill()
    cr.move_to(0, -580); cr.line_to(0, -680); cr.set_line_width(lw / k); cr.set_source_rgba(0.30, 0.36, 0.50, alpha); cr.stroke()
    cr.arc(0, -684, 6, 0, 2 * math.pi); cr.set_source_rgba(0.95, 0.2, 0.2, alpha); cr.fill()
    cr.restore()

def sea_bg(cr, t, sky_x, sky_k):
    E42.sky(cr, E42.grad_bands(-3000, FLOOR_Y - 600, (0.40, 0.62, 0.94), (0.74, 0.89, 0.99)), bottom=FLOOR_Y - 600)
    vx0, vy0, vx1, vy1 = O._visible(cr)
    for x, y, s in ((X_STOP - 3000, -500, 4.0), (X_STOP + 1500, 200, 3.0), (X_STOP + 6000, -300, 4.0), (X_STOP + 11000, 100, 3.2),
                    (X_STOP + 16000, -200, 3.6), (X_STOP - 8000, 0, 3.4)):
        O.draw_cloud(cr, x, y, s=s)
    skyline(cr, sky_x, FLOOR_Y - 600, sky_k)
    cr.rectangle(vx0 - 100, FLOOR_Y - 600, vx1 - vx0 + 200, 6000); cr.set_source_rgb(0.20, 0.50, 0.76); cr.fill()
    cr.rectangle(vx0 - 100, FLOOR_Y - 600, vx1 - vx0 + 200, 260); cr.set_source_rgb(0.28, 0.58, 0.82); cr.fill()
    rr = random.Random(9)
    for k in range(60):
        x = rr.uniform(X_STOP - 9000, X_STOP + 20000); y = rr.uniform(FLOOR_Y - 500, FLOOR_Y + 1400)
        x += 80 * math.sin(t * 1.5 + k)
        sketch_line(cr, [(x, y), (x + 180, y - 18), (x + 360, y)], 5, sid=65000 + k % 7, amp=0.3, color=(1, 1, 1), alpha=0.55)
    E42.island(cr, TF)
    E42.island_jet(cr, TF)

def front_water(cr, t, x0, x1, top):
    """sea in front of a wader: from x0 to x1, surface at y = top."""
    vx0, vy0, vx1, vy1 = O._visible(cr)
    x0 = max(x0, vx0 - 200); x1 = min(x1, vx1 + 200)
    if x1 <= x0: return
    pts = [(x0, vy1 + 300)]
    n = 24
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append((x, top + 14 * math.sin(x / 140.0 + t * 5)))
    pts.append((x1, vy1 + 300))
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.set_source_rgba(0.22, 0.52, 0.79, 0.96); cr.fill()
    sketch_line(cr, pts[1:-1], 6, sid=70010, amp=0.3, color=(1, 1, 1), alpha=0.85)

def wade_fx(cr, t):
    s = jerry_state(t); X = s[0]
    if X > SHORE - 400:
        # wake / splash around Jerry's legs
        for k in range(6):
            q = ((t * 2.2 + k / 6) % 1.0)
            O.draw_smoke_puff(cr, X - 300 + 420 * k / 5 + 200 * q, FLOOR_Y - 130 - 120 * q, 60 + 70 * q, alpha=0.7 * (1 - q), dark=-0.2)

# ================================================================ the seagull
def gull(cr, t, p):
    if not (GULL0 <= t < GULL_GONE) or mode(t) != "wade": return
    hx, hy = p["head"]
    sit = (hx + 10, hy - 150)
    if t < GULL_SIT:
        u = ramp(t, GULL0, GULL_SIT)
        x = lerp(hx + 900, sit[0], smooth(u)); y = lerp(hy - 800, sit[1], smooth(u)) - 120 * math.sin(math.pi * u)
        O.draw_seagull(cr, x, y, s=0.9, flap=math.sin(t * 22), facing=-1, sid=70100)
    elif t < GULL_OUT:
        O.draw_seagull(cr, sit[0], sit[1] + 4 * math.sin(t * 3), s=0.9, flap=0.6, facing=-1 if t < 5.35 else 1, sid=70100)
    else:
        u = ramp(t, GULL_OUT, GULL_GONE)
        x = lerp(sit[0], sit[0] - 900, u); y = lerp(sit[1], sit[1] - 900, u)
        O.draw_seagull(cr, x, y, s=0.9, flap=math.sin(t * 22), facing=-1, sid=70100)

# ================================================================ people
SHIRTS = [(0.85, 0.30, 0.30), (0.30, 0.55, 0.85), (0.95, 0.75, 0.25), (0.40, 0.70, 0.45), (0.70, 0.45, 0.80), (0.95, 0.55, 0.30),
          (0.35, 0.35, 0.40), (0.90, 0.90, 0.88)]
def person(cr, x, yb, s=1.0, col=(0.85, 0.3, 0.3), sid=71000, look=0.0, cam_up=0.0, t=0.0, phone=0.0):
    """a simple tourist, feet at (x, yb), ~600 tall at s=1."""
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    sketch_line(cr, [(-30, 0), (-22, -230)], 9, sid=sid, amp=0.2)
    sketch_line(cr, [(30, 0), (22, -230)], 9, sid=sid + 1, amp=0.2)
    sk_rect(cr, -55, -470, 55, -220, 6, sid=sid + 2, fill=col)
    if cam_up > 0.01:
        sketch_line(cr, [(-50, -440), (-40, -560 * 1.0)], 8, sid=sid + 3, amp=0.2)
        sketch_line(cr, [(50, -440), (40, -560)], 8, sid=sid + 4, amp=0.2)
        sk_rect(cr, -55, -640, 55, -560, 4, sid=sid + 5, fill=(0.2, 0.2, 0.22))
    else:
        sketch_line(cr, [(-55, -440), (-80, -270)], 8, sid=sid + 3, amp=0.2)
        sketch_line(cr, [(55, -440), (80 if phone < 0.5 else 30, -270 if phone < 0.5 else -380)], 8, sid=sid + 4, amp=0.2)
        if phone > 0.5: sk_rect(cr, 15, -420, 50, -360, 3, sid=sid + 6, fill=(0.15, 0.15, 0.18))
    sk_circ(cr, 0, -540, 70, 6, sid=sid + 7, fill=(1, 1, 0.98))
    for ex in (-22, 22):
        cr.arc(ex + 22 * look, -548, 8, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    cr.restore()

# ================================================================ the city (street level)
CITY_COLS = [(0.86, 0.84, 0.78), (0.78, 0.82, 0.86), (0.90, 0.86, 0.80), (0.74, 0.76, 0.80), (0.84, 0.80, 0.74)]
def city_buildings(cr, x0, x1, yb, seed=1, hmin=1500, hmax=5200, s=1.0):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    x = x0; i = 0
    while x < x1:
        w = (520 + 500 * hsh(seed, i, 1)) * s
        if x + w > vx0 - 200 and x < vx1 + 200:
            h = (hmin + (hmax - hmin) * hsh(seed, i, 2)) * s
            col = CITY_COLS[int(hsh(seed, i, 3) * len(CITY_COLS))]
            sk_rect(cr, x, yb - h, x + w - 40 * s, yb, 5, sid=72000 + (i % 13), fill=col)
            ww = 70 * s; gap = 130 * s
            nx = max(1, int((w - 120 * s) // gap))
            cr.save()
            for r in range(int((h - 200 * s) // (190 * s))):
                for c in range(nx):
                    wx = x + 60 * s + c * gap; wy = yb - h + 100 * s + r * 190 * s
                    cr.rectangle(wx, wy, ww, 110 * s)
            cr.set_source_rgb(0.55, 0.68, 0.80); cr.fill()
            cr.restore()
        x += w; i += 1

def tower_city(cr, t, glow=1.0):
    """THE TALLEST TOWER in city coords: shaft, floor numbers, observation deck ring, crown, spire."""
    lw = _lw(cr, 4.0)
    vx0, vy0, vx1, vy1 = O._visible(cr)
    x0, x1 = TX - TW, TX + TW
    top = FLOOR_Y - TH
    # shaft
    cr.rectangle(x0, top + 1500, 2 * TW, TH - 1500); cr.set_source_rgb(0.62, 0.76, 0.87); cr.fill()
    # crown setback
    cr.rectangle(TX - 820, top, 1640, 1520); cr.set_source_rgb(0.60, 0.74, 0.86); cr.fill()
    # reflections
    cr.save(); cr.rectangle(x0, top, 2 * TW, TH); cr.clip()
    for k in range(10):
        yy = top + k * 1300
        cr.move_to(x0, yy + 900); cr.line_to(x0 + 700, yy); cr.line_to(x0 + 1100, yy); cr.line_to(x0 + 400, yy + 900); cr.close_path()
        cr.set_source_rgba(1, 1, 1, 0.22); cr.fill()
    cr.restore()
    # floor lines (only the visible ones)
    cr.set_line_width(lw * 0.6); cr.set_source_rgba(0.30, 0.40, 0.52, 0.7)
    k0 = max(0, int((FLOOR_Y - vy1) / FLH) - 1); k1 = min(200, int((FLOOR_Y - vy0) / FLH) + 1)
    step = 1 if (FLH * _scale(cr)) > 6 else 5
    for k in range(k0 - k0 % step, k1, step):
        y = FLOOR_Y - k * FLH
        xa, xb = (x0, x1) if y > top + 1500 else (TX - 820, TX + 820)
        cr.move_to(xa, y); cr.line_to(xb, y)
    cr.stroke()
    for k in range(1, 8):                         # mullions
        xx = x0 + k * 2 * TW / 8
        cr.move_to(xx, FLOOR_Y); cr.line_to(xx, top + 1500)
    cr.set_line_width(lw * 0.5); cr.stroke()
    # floor numbers painted at the edge
    for f in (25, 50, 75, 100, 125, 150):
        y = FLOOR_Y - f * FLH
        if vy0 - 400 < y < vy1 + 400:
            sk_rect(cr, x0 + 60, y - 260, x0 + 760, y + 40, 4, sid=73000 + f % 7, fill=(0.20, 0.26, 0.36))
            draw_text(cr, str(f), x0 + 410, y - 110, 230, color=(240, 240, 235))
    # observation deck ring
    dy = top + 1700
    sk_rect(cr, TX - 1380, dy - 260, TX + 1380, dy + 40, 5, sid=73020, fill=(0.85, 0.86, 0.88))
    cr.rectangle(TX - 1340, dy - 220, 2680, 160); cr.set_source_rgb(0.30, 0.42, 0.58); cr.fill()
    cr.set_line_width(lw * 1.4); cr.set_source_rgb(*INKC)
    cr.rectangle(x0, top + 1500, 2 * TW, TH - 1500); cr.stroke()
    cr.rectangle(TX - 820, top, 1640, 1500); cr.stroke()
    # roof + spire + red light
    sk_rect(cr, TX - 900, top - 60, TX + 900, top + 40, 4, sid=73030, fill=(0.75, 0.77, 0.80))
    sk_poly(cr, [(TX - 160, top - 60), (TX + 160, top - 60), (TX + 50, top - 900), (TX - 50, top - 900)], 4, sid=73031, fill=(0.80, 0.82, 0.85))
    sketch_line(cr, [(TX, top - 900), (TX, top - 1700)], 22, sid=73032, amp=0.1, color=(0.55, 0.56, 0.60))
    on = (t % 1.2) < 0.6
    cr.arc(TX, top - 1730, 160, 0, 2 * math.pi); cr.set_source_rgba(1, 0.2, 0.15, 0.25 if on else 0.05); cr.fill()
    sk_circ(cr, TX, top - 1730, 50, 4, sid=73033, fill=(1, 0.25, 0.2) if on else (0.55, 0.15, 0.15))

def _scale(cr):
    m = cr.get_matrix(); return math.hypot(m.xx, m.yx)

def lobby(cr, t):
    """the tower's lobby front: the elevator door, the sign, the WAIT sign."""
    sk_rect(cr, DOOR_X - 260, FLOOR_Y - 820, DOOR_X + 260, FLOOR_Y, 5, sid=73100, fill=(0.80, 0.82, 0.84))
    sk_rect(cr, DOOR_X - 230, FLOOR_Y - 780, DOOR_X - 4, FLOOR_Y, 4, sid=73101, fill=(0.66, 0.68, 0.72))
    sk_rect(cr, DOOR_X + 4, FLOOR_Y - 780, DOOR_X + 230, FLOOR_Y, 4, sid=73102, fill=(0.66, 0.68, 0.72))
    sk_rect(cr, DOOR_X - 420, FLOOR_Y - 1180, DOOR_X + 420, FLOOR_Y - 900, 5, sid=73103, fill=(0.14, 0.16, 0.22))
    draw_text(cr, "OBSERVATION", DOOR_X, FLOOR_Y - 1080, 80, color=(240, 210, 120))
    draw_text(cr, "DECK  ELEVATOR", DOOR_X, FLOOR_Y - 990, 66, color=(255, 255, 255))
    # the WAIT sign on a stand
    sx = LINE_X0 - 120
    sketch_line(cr, [(sx, FLOOR_Y - 230), (sx, FLOOR_Y - 720)], 9, sid=73110, amp=0.2, color=(0.3, 0.3, 0.32))
    sk_rect(cr, sx - 210, FLOOR_Y - 1000, sx + 210, FLOOR_Y - 720, 5, sid=73111, fill=(1.0, 0.92, 0.35))
    draw_text(cr, "WAIT TIME", sx, FLOOR_Y - 920, 58, color=(30, 30, 30))
    draw_text(cr, "6 HRS", sx, FLOOR_Y - 810, 96, color=(200, 30, 30))

def the_line(cr, t, s=0.66):
    for i in range(N_LINE):
        x = LINE_X0 - i * LINE_DX
        person(cr, x, FLOOR_Y - 230 + 6 * (i % 2), s=s, col=SHIRTS[i % len(SHIRTS)], sid=71000 + 20 * (i % 6),
               look=-0.6 if i % 3 else 0.4, phone=1.0 if i % 4 == 1 else 0.0)

def city_ground(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    E42.sky(cr)
    for x, y, s in ((CITY - 3000, -700, 3.6), (CITY + 2500, -1500, 3.0), (CITY + 7000, -900, 3.4), (TX - 2000, FLOOR_Y - 8600, 5.0),
                    (TX + 2400, FLOOR_Y - 9400, 4.5), (TX - 600, FLOOR_Y - 10500, 4.0), (CITY - 9000, -300, 3.2)):
        O.draw_cloud(cr, x, y, s=s)
    city_buildings(cr, HARB + 300, CITY + 16000, FLOOR_Y - 180, seed=3, hmin=1800, hmax=5600)
    # harbour water (left) + promenade
    cr.rectangle(vx0 - 100, FLOOR_Y - 180, vx1 - vx0 + 200, 7000); cr.set_source_rgb(0.80, 0.79, 0.75); cr.fill()
    cr.rectangle(vx0 - 100, FLOOR_Y - 180, HARB - vx0 + 100, 7000); cr.set_source_rgb(0.20, 0.50, 0.76); cr.fill()
    sketch_line(cr, [(HARB, FLOOR_Y - 180), (HARB, vy1 + 200)], 6, sid=73200, amp=0.2)
    sketch_line(cr, [(HARB, FLOOR_Y - 180), (vx1 + 100, FLOOR_Y - 180)], 4, sid=73201, amp=0.3, alpha=0.6)
    for k in range(int((vx1 - HARB) // 800) + 2):         # paving joints
        xx = HARB + 400 + k * 800
        if xx > vx0 - 100: sketch_line(cr, [(xx, FLOOR_Y - 170), (xx - 120, FLOOR_Y + 300)], 3, sid=73210 + k % 5, amp=0.2, alpha=0.35)
    rr = random.Random(4)
    for k in range(18):
        x = rr.uniform(HARB - 9000, HARB - 200); y = rr.uniform(FLOOR_Y - 150, FLOOR_Y + 900)
        sketch_line(cr, [(x, y), (x + 160, y - 16), (x + 320, y)], 5, sid=73220 + k % 7, amp=0.3, color=(1, 1, 1), alpha=0.55)
    O.draw_lamp(cr, HARB + 600, yb=FLOOR_Y - 60, sid=73300)
    O.draw_lamp(cr, HX - 2300, yb=FLOOR_Y - 60, sid=73301)
    O.draw_sign(cr, HARB + 1600, FLOOR_Y - 60, "WELCOME TO|BIG CITY", sid=73310, w=560, size=64)
    tower_city(cr, t)
    lobby(cr, t)

def city_world(cr, t):
    city_ground(cr, t)
    m = mode(t)
    if m in ("base", "jer"):
        the_line(cr, t)
    draw_jerry_now(cr, t)
    if m == "jer" and t < J_GIVEUP:
        for i in range(5):
            q = ((t * 3.0 + i / 5) % 1.0)
            x = TX - TW + 30 + 25 * i
            sketch_line(cr, [(x, FLOOR_Y - 1500 - 60 * i), (x + 10, FLOOR_Y - 1500 - 60 * i + 300 * q)], 5, sid=73500 + i,
                        amp=0.3, color=(1, 1, 1), alpha=0.9 * (1 - q))
    if m == "dock":
        front_water(cr, t, -1e12, HARB, FLOOR_Y - 120)
        if SHAKE0 <= t < SHAKE1 + 0.4:          # the spray
            X = HARB + 1050
            rr = random.Random(int(t * 30) % 7)
            q = ramp(t, SHAKE0, SHAKE1 + 0.4)
            for k in range(26):
                a = rr.uniform(0, 2 * math.pi); r = rr.uniform(300, 1300) * (0.3 + q)
                cx, cy = X - 200 + r * math.cos(a), FLOOR_Y - 900 + r * math.sin(a) * 0.8
                sk_circ(cr, cx, cy, rr.uniform(16, 34), 3, sid=73400 + k % 9, fill=(0.75, 0.88, 1.0), alpha=1 - 0.7 * q)

# ================================================================ the climb (scrolling facade)
FH = 330.0                                    # floor height on the facade
FLOORS = [(CUT_CLIMB, 0.0), (SLAP2 + 0.1, 0.0), (T_WORKER, 1.3), (T_SIP + 0.7, 2.1), (CUT_JER, 2.4), (CUT_CLIMB2, 30.0),
          (26.0, 88.0), (T_GUST, 118.0), (T_POPOFF, 119.0), (T_SPRINT, 119.0), (CUT_TOP, 200.0)]
PHASE = [(CUT_CLIMB, 0.0), (SLAP2 + 0.1, 0.0), (T_WORKER, 1.9), (T_SIP + 0.7, 2.6), (CUT_JER, 3.0), (CUT_CLIMB2, 3.0),
         (26.0, 11.0), (T_GUST, 15.2), (T_POPOFF, 15.5), (T_SPRINT, 15.5), (CUT_TOP, 27.0)]
def floor_at(t): return keys_at(FLOORS, t)
def phase_at(t): return keys_at(PHASE, t)
def climb_speed(t): return (floor_at(t + 0.05) - floor_at(t - 0.05)) / 0.1
YH = 640.0                                    # his head on screen in the climb (world y)
FAC_X0 = CLB - 460.0                          # the facade's left corner (sky + city to the left of it)
WORK_F = 1.15                                  # the office worker's floor

def climb_bg(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    F = floor_at(t)
    hk = min(1.0, F / 200.0)
    # sky to the left of the corner: deeper with height; the city sinks away
    c0 = (lerp(0.55, 0.30, hk), lerp(0.72, 0.48, hk), lerp(0.95, 0.88, hk))
    cr.rectangle(vx0 - 100, vy0 - 100, FAC_X0 - vx0 + 100, vy1 - vy0 + 200); cr.set_source_rgb(*c0); cr.fill()
    # the far city rooftops (they sink as he climbs)
    base = YH + 900 + F * FH * 0.35
    cr.save(); cr.rectangle(vx0 - 100, vy0 - 100, FAC_X0 - vx0 + 100, vy1 - vy0 + 200); cr.clip()
    for i in range(-30, 6):
        w = 160 + 120 * hsh(i, 7); h = 300 + 1500 * hsh(i, 8)
        bx = FAC_X0 + i * 200
        cr.rectangle(bx, base - h, w, h + 4000); cr.set_source_rgb(0.70, 0.74, 0.82); cr.fill_preserve()
        cr.set_source_rgb(0.42, 0.46, 0.56); cr.set_line_width(_lw(cr, 2)); cr.stroke()
    cr.restore()
    # the facade
    x0 = FAC_X0
    cr.rectangle(x0, vy0 - 100, vx1 - x0 + 100, vy1 - vy0 + 200); cr.set_source_rgb(0.60, 0.75, 0.87); cr.fill()
    yoff = F * FH
    k0 = int(math.floor(F + (YH - vy1) / FH)) - 1
    k1 = int(math.ceil(F + (YH - vy0) / FH)) + 1
    lw = _lw(cr, 4)
    for k in range(k0, k1 + 1):
        y = YH - (k - F) * FH                 # the slab at the bottom of floor k's windows
        cr.rectangle(x0, y - 50, vx1 - x0 + 100, 70); cr.set_source_rgb(0.42, 0.52, 0.62); cr.fill()
        if k % 10 == 0 and k > 0:
            draw_text(cr, "FLOOR %d" % k, CLB + 620, y - 175, 92, color=(255, 255, 255), alpha=0.9)
    # mullions
    cr.set_line_width(lw * 0.8); cr.set_source_rgba(0.30, 0.40, 0.52, 0.9)
    xx = x0
    while xx < vx1 + 100:
        cr.move_to(xx, vy0 - 100); cr.line_to(xx, vy1 + 100); xx += 300
    cr.stroke()
    # streak reflections (scroll with the glass)
    cr.save(); cr.rectangle(x0, vy0 - 100, vx1 - x0 + 100, vy1 - vy0 + 200); cr.clip()
    for k in range(-2, 8):
        yy = ((k * 900 + yoff * 1.0) % 7200) + vy0 - 1800
        cr.move_to(x0, yy + 800); cr.line_to(x0 + 600, yy); cr.line_to(x0 + 900, yy); cr.line_to(x0 + 300, yy + 800); cr.close_path()
        cr.set_source_rgba(1, 1, 1, 0.20); cr.fill()
    cr.restore()
    sketch_line(cr, [(x0, vy0 - 100), (x0, vy1 + 100)], 9, sid=74000, amp=0.2)
    # the office worker's window
    worker(cr, t, YH - (WORK_F - F) * FH)
    # clouds while passing the cloud layer
    for i in range(7):
        cf = 92 + 4 * i
        y = YH - (cf - F) * FH * 0.9
        if vy0 - 900 < y < vy1 + 900:
            O.draw_cloud(cr, CLB - 900 + 330 * i + 200 * math.sin(i * 2.1), y, s=4.0 + 0.6 * (i % 3), alpha=0.9)

def worker(cr, t, yslab):
    """an office: desk, monitor, a worker with a coffee mug. yslab = the slab under that floor."""
    x0, x1 = CLB + 230, CLB + 960
    top = yslab - FH + 30
    if yslab < -3000 or top > 4000: return
    cr.rectangle(x0, top, x1 - x0, yslab - 50 - top); cr.set_source_rgb(0.86, 0.88, 0.86); cr.fill()
    cr.rectangle(x0, top, x1 - x0, 60); cr.set_source_rgb(0.95, 0.95, 0.90); cr.fill()
    # the worker (head and shoulders above the desk)
    look = 0.0 if t < T_WORKER else -1.0
    sip = 0.0
    if T_SIP <= t < T_SIP + 0.8: sip = math.sin(math.pi * (t - T_SIP) / 0.8)
    wx = x0 + 330
    sk_rect(cr, wx - 70, yslab - 220, wx + 70, yslab - 100, 4, sid=74100, fill=(0.95, 0.95, 0.98))
    sketch_line(cr, [(wx, yslab - 215), (wx, yslab - 130)], 6, sid=74101, amp=0.1, color=(0.75, 0.15, 0.20))
    sk_circ(cr, wx, yslab - 262, 48, 4, sid=74102, fill=(1, 1, 0.98))
    for ex in (-14, 14):
        cr.arc(wx + ex + 12 * look, yslab - 268, 6, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
    sketch_line(cr, [(wx - 12, yslab - 240), (wx + 10, yslab - 240)], 3, sid=74103, amp=0.1)
    # the mug: rises to his mouth for the sip
    mx, my = wx + 80 - 60 * sip, yslab - 140 - 90 * sip
    sk_rect(cr, mx - 22, my - 50, mx + 22, my, 3, sid=74104, fill=(0.98, 0.98, 0.95))
    sketch_line(cr, [(wx + 60, yslab - 150), (mx - 20, my - 20)], 6, sid=74105, amp=0.1)
    # desk + monitor in front
    sk_rect(cr, x0 + 40, yslab - 120, x1 - 40, yslab - 60, 4, sid=74106, fill=(0.62, 0.45, 0.30))
    sk_rect(cr, wx + 150, yslab - 290, wx + 340, yslab - 150, 4, sid=74107, fill=(0.20, 0.22, 0.26))
    sketch_line(cr, [(wx + 245, yslab - 150), (wx + 245, yslab - 120)], 6, sid=74108, amp=0.1)
    # the glass over it
    cr.rectangle(x0, top, x1 - x0, yslab - 50 - top); cr.set_source_rgba(0.75, 0.88, 1.0, 0.18); cr.fill()

def draw_cup(cr, x, y, s=1.0, sid=74200, ang=0.0):
    """a red rubber suction cup seen face-on (stuck to the glass) with its grey handle."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_circ(cr, 0, 0, 62, 4, sid=sid, fill=(0.85, 0.18, 0.20))
    sk_circ(cr, 0, 0, 34, 3, sid=sid + 1, fill=(0.65, 0.12, 0.15))
    sk_rect(cr, -14, -14, 14, 14, 3, sid=sid + 2, fill=(0.6, 0.6, 0.64))
    cr.restore()

def cups_in_hand(cr, x, y, s, t, p):
    hx, hy = p["rhand"]
    draw_cup(cr, hx - 20, hy - 70, 0.9 * s, sid=74210, ang=0.3)
    draw_cup(cr, hx + 40, hy - 40, 0.9 * s, sid=74220, ang=-0.2)

DANGLE = (T_POPOFF, T_FIX)
def dangle_ang(t):
    if not (T_POPOFF <= t < T_FIX + 0.6): return 0.0
    u = t - T_POPOFF
    a = 0.42 * math.sin(u * 4.6) * math.exp(-u * 0.35)
    if t >= T_FIX: a *= 1 - smooth(ramp(t, T_FIX, T_FIX + 0.5))
    return a

def slip(t):
    if t < T_POPOFF + 0.5: return 0.0
    return 110 * smooth(ramp(t, T_POPOFF + 0.5, T_FIX - 0.1))

def climb_pose(t, p):
    ph = phase_at(t)
    frz = T_POPOFF <= t < T_SPRINT
    cx = CLB
    bob = 16 * math.sin(2 * math.pi * ph)
    p["head"] = (cx, YH + bob); p["neck"] = (cx, YH + 128 + bob); p["hip"] = (cx, YH + 478 + bob)
    YT, ST = YH - 170, 260.0
    for side, key in ((0, "l"), (1, "r")):
        sx = -1 if side == 0 else 1
        u = (ph + side) % 2.0
        if u < 1.0: y = YT + ST * u; x = cx + sx * 175
        else:
            v = u - 1.0; y = YT + ST - ST * smooth(v); x = cx + sx * (175 + 70 * math.sin(math.pi * v))
        p[key + "hand"] = (x, y); p[key + "elb"] = (cx + sx * 245, (y + YH + 128 + bob) / 2 + 30)
        w = (ph + side + 1) % 2.0
        if w < 1.0: fy = YH + 680 + 150 * w
        else: fy = YH + 830 - 150 * smooth(w - 1.0)
        p[key + "foot"] = (cx + sx * 120, fy); p[key + "knee"] = (cx + sx * 205, (fy + YH + 478) / 2 - 10)
        p[key + "hand_t"] = "mitt"
    if frz and t >= T_POPOFF:
        # hanging by the right cup; the left arm flails; the whole body swings around the right hand
        rh = (cx + 175, YT + 40 + slip(t))
        p["rhand"] = rh
        if t < T_FIX:
            q = t * 9.0
            p["lhand"] = (cx - 260 + 50 * math.sin(q), YH + 60 + 60 * math.cos(q * 1.3))
            p["lelb"] = (cx - 220, YH + 140)
        else:
            p["lhand"] = (cx - 175, YT + 40 + slip(t)); p["lelb"] = (cx - 245, YH + 170)
        a = dangle_ang(t)
        if abs(a) > 1e-4:
            c, s_ = math.cos(a), math.sin(a)
            for k in L.JOINTS:
                if k == "rhand": continue
                dx, dy = p[k][0] - rh[0], p[k][1] - rh[1]
                p[k] = (rh[0] + dx * c - dy * s_, rh[1] + dx * s_ + dy * c)
        p["lfoot"] = (p["lfoot"][0] - 30, p["lfoot"][1] + 60); p["rfoot"] = (p["rfoot"][0] + 30, p["rfoot"][1] + 60)
    p["nowalk"] = 1.0; p["lag"] = 0.35
    # back to us while climbing, except when he looks
    look_worker = T_WORKER + 0.25 <= t < T_SIP + 0.75
    look_us = T_LOOKUS0 <= t < T_LOOKUS1
    p["back"] = 0.0 if (look_worker or look_us) else 1.0
    if look_worker: p["turn"] = 1.15
    elif look_us: p["turn"] = 0.0
    if t >= T_GUST - 0.1 and t < T_FIX: p["curl"] = p.get("curl", 0.0) - 0.6
    return p

def climb_props(cr, t, p, ly):
    if ly == "back":
        for key in ("lhand", "rhand"):
            if key == "lhand" and T_POPOFF <= t < T_FIX:
                hx, hy = p["lhand"]; draw_cup(cr, hx, hy - 10, 0.85, sid=74230, ang=t * 6)   # flapping with his hand
                continue
            hx, hy = p[key]
            if (key == "lhand" and t < SLAP1) or (key == "rhand" and t < SLAP2):
                continue
            draw_cup(cr, hx, hy - 30, 0.9, sid=74240 if key == "lhand" else 74250)
        return
    v = climb_speed(t)
    if v > 10:                                  # speed lines
        k = min(1.0, (v - 10) / 20.0)
        for i in range(9):
            x = CLB - 700 + 170 * i
            y = ((i * 517 + t * 4200) % 2600) - 600
            sketch_line(cr, [(x, y), (x, y + 380 * k)], 6, sid=74300 + i, amp=0.2, color=(1, 1, 1), alpha=0.8 * k)
    if T_GUST <= t < T_GUST + 1.4:              # the gust
        q = ramp(t, T_GUST, T_GUST + 1.4)
        for i in range(7):
            y = YH - 300 + 160 * i
            x = CLB - 1300 + 3000 * q + 120 * math.sin(i * 2.3)
            sketch_line(cr, [(x, y), (x + 520, y - 20), (x + 900, y + 10)], 6, sid=74320 + i, amp=0.5, color=(1, 1, 1), alpha=0.9 * (1 - q))
    for t0, key in ((SLAP1, "lhand"), (SLAP2, "rhand"), (T_FIX, "lhand")):
        if t0 <= t < t0 + 0.3:
            hx, hy = p[key]; L.burst_lines(cr, hx, hy - 30, (t - t0) / 0.3, r0=70, r1=150, n=8, sid=74340)
    if T_POPOFF <= t < T_POPOFF + 0.35:
        L.burst_lines(cr, CLB - 175, YH - 160, (t - T_POPOFF) / 0.35, r0=70, r1=170, n=9, sid=74350)
        draw_text(cr, "POP!", CLB - 420, YH - 420, 130, color=(200, 40, 40), alpha=1 - ramp(t, T_POPOFF, T_POPOFF + 0.35))

# ================================================================ the wide shot: a speck dangling
def tiny_guy(cr, x, y, ang, sid=75000):
    """a tiny stick him hanging by one hand at (x, y) (world units, drawn at real scale)."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(2.4, 2.4)
    sketch_line(cr, [(0, 0), (-20, 200)], 9, sid=sid, amp=0.2)
    sk_circ(cr, -20, 290, 95, 7, sid=sid + 1, fill=(1, 1, 1))
    sketch_line(cr, [(-20, 380), (-20, 700)], 9, sid=sid + 2, amp=0.2)
    sketch_line(cr, [(-20, 440), (-160, 560 + 60 * math.sin(x))], 9, sid=sid + 3, amp=0.2)
    sketch_line(cr, [(-20, 700), (-80, 950)], 9, sid=sid + 4, amp=0.2)
    sketch_line(cr, [(-20, 700), (50, 950)], 9, sid=sid + 5, amp=0.2)
    cr.restore()

def wide_world(cr, t):
    city_ground(cr, t)
    the_line(cr, t)
    E41.draw_jerry(cr, t, REX_LINE, 1, E41.jerry_st(look=(1.0, -1.0), smile=0.2, worry=0.4), helmet_on=False)
    yb = FLOOR_Y - 119 * FLH
    a = dangle_ang(t)
    draw_cup(cr, TX - TW + 60, yb - 20, 1.6, sid=75100)
    tiny_guy(cr, TX - TW + 60, yb, a)

# ================================================================ the top
def nightk(t):
    return smooth(ramp(t, 41.2, 43.6))

def sun_y(t, hor):
    return lerp(hor - 1500, hor + 400, smooth(ramp(t, 36.0, 42.6)))

def lights_on(t, r, R):
    t0 = 42.3 + 1.9 * (1.0 - r / float(R))
    return ramp(t, t0, t0 + 0.35)

ROWS = []
d = 22.0
while d < 30000: ROWS.append(d); d *= 1.16
NR = len(ROWS)

def coast_x(cx, d): return cx - 1600 - 0.95 * d

def panorama(cr, t, cx, hor, night=0.0, lights=None, isle=True):
    """the whole city seen from the top: sky, sun, sea on the left with the far island, rows of buildings to the horizon."""
    vx0, vy0, vx1, vy1 = O._visible(cr)
    lw = _lw(cr, 1.6)
    # sky
    nb = 14
    day0, day1 = (0.32, 0.50, 0.86), (1.0, 0.74, 0.48)
    n0, n1 = (0.03, 0.04, 0.12), (0.16, 0.14, 0.30)
    for i in range(nb):
        y0 = hor - 9000 + 9000 * i / nb; y1 = hor - 9000 + 9000 * (i + 1) / nb
        if i == 0: y0 = vy0 - 200
        u = i / (nb - 1.0)
        c = tuple(lerp(lerp(a, b, u ** 1.6), lerp(a2, b2, u), night) for a, b, a2, b2 in zip(day0, day1, n0, n1))
        if y1 > vy0 - 200 and y0 < vy1:
            cr.rectangle(vx0 - 200, y0, vx1 - vx0 + 400, y1 - y0 + 2); cr.set_source_rgb(*c); cr.fill()
    if night > 0.2:
        rr = random.Random(11)
        sz = _lw(cr, 3.0)
        for k in range(160):
            sx = cx + rr.uniform(-12000, 12000); sy = hor - rr.uniform(300, 9000)
            cr.rectangle(sx, sy, sz, sz)
        cr.set_source_rgba(1, 1, 0.92, min(1.0, (night - 0.2) * 1.6)); cr.fill()
    # the sun (sets behind the horizon)
    sy = sun_y(t, hor)
    if sy < hor + 500:
        cr.save(); cr.rectangle(vx0 - 200, vy0 - 200, vx1 - vx0 + 400, hor - vy0 + 200); cr.clip()
        cr.arc(cx + 2600, sy, 900, 0, 2 * math.pi); cr.set_source_rgba(1, 0.75, 0.4, 0.25 * (1 - night)); cr.fill()
        cr.arc(cx + 2600, sy, 520, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.62, 0.28, 1 - 0.6 * night); cr.fill()
        cr.restore()
    # sea (everything below the horizon), then the land wedge
    sea = (lerp(0.28, 0.08, night), lerp(0.52, 0.14, night), lerp(0.78, 0.30, night))
    cr.rectangle(vx0 - 200, hor, vx1 - vx0 + 400, vy1 - hor + 400); cr.set_source_rgb(*sea); cr.fill()
    if night < 0.95:      # sun glitter on the sea
        rr = random.Random(5)
        for k in range(40):
            dd = rr.uniform(20, 2500); x = coast_x(cx, dd) - rr.uniform(200, 6000) * (0.2 + dd / 2500)
            cr.rectangle(x, hor + dd, 40 + dd * 0.08, 4 + dd * 0.006)
        cr.set_source_rgba(1, 0.9, 0.7, 0.5 * (1 - night)); cr.fill()
    if isle:              # the private island + the jet, a speck at sea
        dd = 1700; ix = coast_x(cx, dd) - 2300; iy = hor + dd
        cr.save(); cr.translate(ix, iy)
        cr.scale(1, 0.25); cr.arc(0, 0, 330, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(lerp(0.95, 0.35, night), lerp(0.86, 0.32, night), lerp(0.62, 0.30, night)); cr.fill()
        cr.rectangle(ix - 240, iy - 70, 260, 40); cr.set_source_rgb(lerp(0.97, 0.45, night), lerp(0.97, 0.45, night), lerp(0.96, 0.5, night)); cr.fill()
        cr.move_to(ix + 160, iy - 20); cr.line_to(ix + 170, iy - 260); cr.set_line_width(_lw(cr, 3)); cr.set_source_rgb(0.4, 0.3, 0.2); cr.stroke()
        cr.arc(ix + 170, iy - 270, 60, 0, 2 * math.pi); cr.set_source_rgb(0.25, 0.55, 0.25); cr.fill()
    land = (lerp(0.78, 0.12, night), lerp(0.76, 0.12, night), lerp(0.72, 0.18, night))
    dmax = (vy1 - hor) + 2000
    cr.move_to(coast_x(cx, 0), hor); cr.line_to(vx1 + 400, hor); cr.line_to(vx1 + 400, hor + dmax); cr.line_to(coast_x(cx, dmax), hor + dmax)
    cr.close_path(); cr.set_source_rgb(*land); cr.fill()
    # rows of buildings, far to near
    far_c, near_c = (0.80, 0.80, 0.84), (0.62, 0.62, 0.68)
    nf, nn = (0.10, 0.11, 0.20), (0.07, 0.07, 0.12)
    for r, d in enumerate(ROWS):
        y = hor + d
        if y - 0.5 * d > vy1 + 50: break
        if y < vy0 - 50: continue
        w = max(0.12 * d, _lw(cr, 3.0))
        u = r / float(NR - 1)
        col = tuple(lerp(lerp(a, b, u), lerp(a2, b2, u), night) for a, b, a2, b2 in zip(far_c, near_c, nf, nn))
        xl = max(vx0 - 200, coast_x(cx, d) + 50)
        i0 = int(math.floor((xl - cx) / w)); i1 = int(math.ceil((vx1 + 200 - cx) / w))
        if i1 - i0 > 2500: i1 = i0 + 2500
        tops = []
        for i in range(i0, i1):
            bh = d * (0.06 + 0.34 * hsh(r, i, 5) ** 2) * (1.0 + 0.5 * math.exp(-(i * w / (2500 + 2 * d)) ** 2))
            bx = cx + i * w
            cr.rectangle(bx + 0.06 * w, y - bh, w * 0.88, bh + 0.2 * d)
            tops.append((bx, bh))
        cr.set_source_rgb(*col); cr.fill_preserve()
        if w * _scale(cr) > 5:
            cr.set_source_rgba(0.15, 0.15, 0.2, 0.6); cr.set_line_width(lw); cr.stroke()
        else:
            cr.new_path()
        lk = 0.0 if lights is None else (lights_on(t, r, NR) if lights == "wave" else float(lights))
        if lk > 0.01:
            sz = min(max(0.12 * w, _lw(cr, 1.6)), _lw(cr, 5.0))
            for (bx, bh) in tops:
                for j in range(3):
                    hx = bx + w * (0.2 + 0.6 * hsh(r, bx, j))
                    hy = y - bh * (0.15 + 0.75 * hsh(r, bx, j + 9))
                    cr.rectangle(hx, hy, sz, sz)
            cr.set_source_rgba(1.0, 0.86, 0.45, lk); cr.fill()

def spire(cr, t, x, yb, cups=True, beacon=True):
    """the spire's tip (he stands on the cap at yb) and the tower falling away below it."""
    lw = _lw(cr, 5)
    vx0, vy0, vx1, vy1 = O._visible(cr)
    # the tower below: crown, deck ring, shaft running down out of frame
    sk_rect(cr, x - 900, yb + 1500, x + 900, yb + 3200, 6, sid=76000, fill=(0.60, 0.74, 0.86))
    sk_rect(cr, x - 1380, yb + 3200, x + 1380, yb + 3500, 6, sid=76001, fill=(0.85, 0.86, 0.88))
    cr.rectangle(x - 1340, yb + 3240, 2680, 160); cr.set_source_rgb(0.95, 0.85, 0.55) if nightk(t) > 0.5 else cr.set_source_rgb(0.30, 0.42, 0.58); cr.fill()
    cr.rectangle(x - TW, yb + 3500, 2 * TW, max(0.0, vy1 - yb) + 3000); cr.set_source_rgb(0.58, 0.72, 0.85); cr.fill()
    cr.set_line_width(lw); cr.set_source_rgb(*INKC)
    cr.rectangle(x - TW, yb + 3500, 2 * TW, max(0.0, vy1 - yb) + 3000); cr.stroke()
    if nightk(t) > 0.3:
        rr = random.Random(2); sz = 60
        for k in range(160):
            wx = x - TW + 80 + rr.uniform(0, 2 * TW - 160); wy = yb + 3600 + rr.uniform(0, 30000)
            cr.rectangle(wx, wy, sz, sz * 1.4)
        cr.set_source_rgba(1, 0.86, 0.45, nightk(t)); cr.fill()
    sk_poly(cr, [(x - 160, yb + 1500), (x + 160, yb + 1500), (x + 45, yb + 300), (x - 45, yb + 300)], 5, sid=76002, fill=(0.80, 0.82, 0.85))
    sketch_line(cr, [(x, yb + 300), (x, yb)], 26, sid=76003, amp=0.1, color=(0.55, 0.56, 0.60))
    if cups:
        draw_cup(cr, x - 40, yb + 420, 0.8, sid=76010); draw_cup(cr, x + 45, yb + 560, 0.8, sid=76020)
    # the cap he stands on + the beacon
    sk_ell(cr, x, yb + 10, 190, 40, 5, sid=76004, fill=(0.75, 0.76, 0.80))
    if beacon:
        bx = x + 300
        sketch_line(cr, [(bx, yb + 10), (bx, yb - 380)], 12, sid=76005, amp=0.1, color=(0.45, 0.46, 0.50))
        sketch_line(cr, [(x + 150, yb + 10), (bx, yb - 120)], 8, sid=76006, amp=0.1, color=(0.45, 0.46, 0.50))
        on = (t % 1.2) < 0.6
        cr.arc(bx, yb - 410, 150, 0, 2 * math.pi); cr.set_source_rgba(1, 0.2, 0.15, 0.30 if on else 0.05); cr.fill()
        sk_circ(cr, bx, yb - 410, 42, 4, sid=76007, fill=(1, 0.25, 0.2) if on else (0.55, 0.15, 0.15))

HOR_TOP = FLOOR_Y - 220
def top_world(cr, t):
    lights = None
    if t >= CUT_NIGHT - FR: lights = "wave"
    panorama(cr, t, TOPX, HOR_TOP, night=nightk(t), lights=lights)
    spire(cr, t, TOPX, FLOOR_Y, cups=t >= HAUL1)
    if t < HAUL1:   # the cups still in use on the mast below him
        pass

def top_props(cr, t, p, ly):
    if ly != "front": return
    if WOB0 <= t < WOB1 + 0.3 or CUT_KING - FR <= t < CUT_DECK:     # wind
        for i in range(4):
            q = ((t * 0.9 + i / 4) % 1.0)
            y = 500 + 230 * i
            x = TOPX - 1300 + 2600 * q
            sketch_line(cr, [(x, y), (x + 300, y - 10), (x + 520, y + 6)], 5, sid=76100 + i, amp=0.5, color=(1, 1, 1), alpha=0.7 * math.sin(math.pi * q))

# ================================================================ the deck
def deck_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    panorama(cr, t, DECK + 800, FLOOR_Y - 900, night=1.0, lights=1.0, isle=False)
    # deck floor + railing
    cr.rectangle(vx0 - 100, FLOOR_Y - 140, vx1 - vx0 + 200, 4000); cr.set_source_rgb(0.30, 0.30, 0.36); cr.fill()
    sketch_line(cr, [(vx0 - 100, FLOOR_Y - 140), (vx1 + 100, FLOOR_Y - 140)], 5, sid=77000, amp=0.2, color=(0.7, 0.7, 0.75))
    for k in range(int((vx1 - vx0) // 420) + 3):
        xx = vx0 - (vx0 % 420) + k * 420
        sketch_line(cr, [(xx, FLOOR_Y - 140), (xx, FLOOR_Y - 640)], 8, sid=77010 + k % 7, amp=0.2, color=(0.75, 0.76, 0.80))
    for yy in (FLOOR_Y - 640, FLOOR_Y - 400):
        sketch_line(cr, [(vx0 - 100, yy), (vx1 + 100, yy)], 12, sid=77020 + int(yy) % 3, amp=0.2, color=(0.80, 0.81, 0.85))
    # the elevator (a box on the deck)
    ex = ELV_X
    sk_rect(cr, ex - 700, FLOOR_Y - 1900, ex + 700, FLOOR_Y - 60, 6, sid=77100, fill=(0.62, 0.64, 0.70))
    sk_rect(cr, ex - 560, FLOOR_Y - 1600, ex + 560, FLOOR_Y - 60, 5, sid=77101, fill=(0.20, 0.20, 0.24))
    o = smooth(ramp(t, DOOR0, DOOR1))
    if t >= DOOR0:
        # Jerry crammed in the car
        cr.save(); cr.rectangle(ex - 560, FLOOR_Y - 1600, 1120, 1540); cr.clip()
        cr.rectangle(ex - 560, FLOOR_Y - 1600, 1120, 1540); cr.set_source_rgb(*O.DINO_GREEN); cr.fill()
        if t < T_CORK:
            sk_ell(cr, ex - 120, FLOOR_Y - 1050, 420, 380, 6, sid=77110, fill=O.DINO_GREEN)
            sk_circ(cr, ex + 60, FLOOR_Y - 1180, 80, 5, sid=77111, fill=(1, 1, 1))
            cr.arc(ex + 80, FLOOR_Y - 1170, 34, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.fill()
            sketch_line(cr, [(ex - 80, FLOOR_Y - 860), (ex + 60, FLOOR_Y - 830), (ex + 220, FLOOR_Y - 880)], 7, sid=77112, amp=0.2)
            E34.name_tag(cr, ex - 250, FLOOR_Y - 500, 1.3, ang=0.2, sid=77120)
        else:
            cr.rectangle(ex - 560, FLOOR_Y - 1600, 1120, 1540); cr.set_source_rgb(0.85, 0.82, 0.70); cr.fill()
        cr.restore()
    for side in (-1, 1):
        dx0 = ex + side * (8 + 552 * o) if side > 0 else ex - 560 - 552 * o
        if side > 0: sk_rect(cr, ex + 4 + 552 * o, FLOOR_Y - 1600, ex + 560 + 552 * o, FLOOR_Y - 60, 4, sid=77130, fill=(0.75, 0.77, 0.80))
        else: sk_rect(cr, ex - 560 - 552 * o, FLOOR_Y - 1600, ex - 4 - 552 * o, FLOOR_Y - 60, 4, sid=77131, fill=(0.75, 0.77, 0.80))
    sk_rect(cr, ex - 700, FLOOR_Y - 2300, ex - 560, FLOOR_Y - 60, 6, sid=77140, fill=(0.62, 0.64, 0.70))
    sk_rect(cr, ex + 560, FLOOR_Y - 2300, ex + 700, FLOOR_Y - 60, 6, sid=77141, fill=(0.62, 0.64, 0.70))
    sk_rect(cr, ex - 700, FLOOR_Y - 2000, ex + 700, FLOOR_Y - 1600, 6, sid=77142, fill=(0.62, 0.64, 0.70))
    lit = T_DING <= t < T_DING + 1.0
    sk_circ(cr, ex, FLOOR_Y - 1800, 60, 4, sid=77150, fill=(1.0, 0.85, 0.3) if lit else (0.5, 0.5, 0.52))
    draw_text(cr, "200", ex - 330, FLOOR_Y - 1800, 90, color=(255, 230, 150))
    # Jerry corked out onto the deck
    if t >= T_CORK:
        st = E41.jerry_st(look=(1.0, 0.1), smile=0.6)
        if t < T_JLAND:
            u = ramp(t, T_CORK, T_JLAND, "linear")
            X = lerp(ex - 300, REX_D, u); lift = 500 * 4 * u * (1 - u)
            st.update(look=(1.0, -0.3), mouth=0.4, smile=0.3, pupil=0.7)
        else:
            X, lift = REX_D, 0.0
            if t >= T_DLAND: st.update(look=(1.0, 0.2), smile=0.7)
        E41.draw_jerry(cr, t, X, 1, st, lift=lift, helmet_on=False)
        if T_CORK <= t < T_CORK + 0.45:
            draw_text(cr, "POP!", ex, FLOOR_Y - 2150, 170, color=(200, 40, 40), alpha=1 - ramp(t, T_CORK, T_CORK + 0.45))
        if T_JLAND <= t < T_JLAND + 0.5:
            q = ramp(t, T_JLAND, T_JLAND + 0.5)
            for j in range(5):
                O.draw_smoke_puff(cr, REX_D - 500 + 230 * j, FLOOR_Y - 60 - 60 * q, 120 + 90 * q, alpha=0.7 * (1 - q), dark=-0.1)

# ================================================================ hooks
def riding(t): return mode(t) in ("wade", "dock")

def hook_main(t, p):
    m = mode(t)
    if riding(t):
        sx, sy = seat(t)
        hx, hy = p["hip"]
        dx, dy = sx - hx, sy - 30 - hy
        for k in L.JOINTS: p[k] = (p[k][0] + dx, p[k][1] + dy)
        if m == "dock" and SHAKE0 <= t < SHAKE1:
            k_ = ramp(t, SHAKE0, SHAKE0 + 0.1) * (1 - ramp(t, SHAKE1 - 0.15, SHAKE1))
            for k in L.JOINTS:
                j = 1.0 if k in ("head", "lhand", "rhand", "lelb", "relb") else 0.5
                p[k] = (p[k][0] + 26 * j * k_ * math.sin(t * 46 + j), p[k][1] + 14 * j * k_ * math.cos(t * 39))
    if m == "climb":
        p = climb_pose(t, p)
    if m in ("jer", "wide"):
        p["show"] = 0.0
    if m == "top":
        if t < HAUL1:
            dy = 820 * (1 - smooth(ramp(t, HAUL0, HAUL1)))
            for k in L.JOINTS: p[k] = (p[k][0], p[k][1] + dy)
            u = smooth(ramp(t, HAUL0 + 0.1, HAUL1))
            p["lhand"] = lerp((TOPX - 130, FLOOR_Y - 20), p["lhand"], u)
            p["rhand"] = lerp((TOPX + 130, FLOOR_Y - 20), p["rhand"], u)
            p["lelb"] = lerp((TOPX - 200, FLOOR_Y + 120 + dy * 0.3), p["lelb"], u)
            p["relb"] = lerp((TOPX + 200, FLOOR_Y + 120 + dy * 0.3), p["relb"], u)
            p["lhand_t"] = p["rhand_t"] = "grip"
        if WOB0 <= t < WOB1:
            a = 0.10 * math.sin((t - WOB0) * 7.5) * (1 - ramp(t, WOB1 - 0.4, WOB1))
            fx, fy = (p["lfoot"][0] + p["rfoot"][0]) / 2, FLOOR_Y
            c, s_ = math.cos(a), math.sin(a)
            for k in L.JOINTS:
                if k in ("lfoot", "rfoot"): continue
                dx, dy = p[k][0] - fx, p[k][1] - fy
                p[k] = (fx + dx * c - dy * s_, fy + dx * s_ + dy * c)
        if CUT_KING - FR <= t: p["curl"] = p.get("curl", 0.0) - 0.35 + 0.25 * math.sin(t * 9)
    if m == "deck":
        if t < T_DROP0: p["show"] = 0.0
        elif t < T_DLAND:
            u = ramp(t, T_DROP0, T_DLAND, "inn")
            for k in L.JOINTS: p[k] = (p[k][0], p[k][1] - 1700 * (1 - u))
    return p

def props_main(cr, t, p, ly):
    m = mode(t)
    if m == "wade" and ly == "front":
        gull(cr, t, p)
    if m == "climb":
        climb_props(cr, t, p, ly)
    if m == "top":
        top_props(cr, t, p, ly)

# ================================================================ world
def world(cr, t):
    m = mode(t)
    if m == "isl":
        sea_bg(cr, t, X_STOP + 1750, 2.6)
        draw_jerry_now(cr, t)
    elif m == "wade":
        X = wade_x(t)
        k = lerp(1.6, 3.4, smooth(ramp(t, CUT_RIDE, CUT_DOCK)))
        sea_bg(cr, t, X + 1500, k)
        draw_jerry_now(cr, t)
        front_water(cr, t, SHORE - 100, 1e12, FLOOR_Y - 110)
        wade_fx(cr, t)
    elif m in ("dock", "base", "jer"):
        city_world(cr, t)
    elif m == "wide":
        wide_world(cr, t)
    elif m == "climb":
        climb_bg(cr, t)
    elif m == "top":
        top_world(cr, t)
    elif m == "deck":
        deck_world(cr, t)

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=AXI - 540)
S.auto_blinks = True
S.floor = False
S.card("rymanyegrovo", "go to a city climb the tallest tower and admire how big the city is", "0", t0=0.3)
CAM_A = cam(AXI - 250, 0.50, fs=1655)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_main)
S.background(world)
S.prop(props_main)
deadpan_pull = E35.deadpan_pull

# ---------------------------------------------------------------- A: the island
S.camera(0.0, *cam(AXI - 150, 0.47, fs=1655), T_LOOKR, "linear")
S.read_card(T_READ, react="deadpan", lines=2)
S.set(T_LOOKR, "stand", "deadpan", dur=0.25, look=(1.0, -0.1), lid=0.3)
S.set(T_TURNR, "stand", "deadpan", dur=0.3, turn=0.7, look=(1.0, -0.1), lid=0.3)
S.camera(T_LOOKR, *cam(AXI + 150, 0.46, fs=1660), 0.6)
for k in range(3): S.sfx(T_JW0 + 0.05 + 0.25 * k, "thud", 0.07)

# ---------------------------------------------------------------- B: wading across the sea on Jerry
def wade_cam_x(t): return wade_x(t) + 350
S.cut(CUT_RIDE - FR, cam=cam(wade_cam_x(CUT_RIDE), 0.40, fs=1560))
S.set(CUT_RIDE - FR, "ride", "deadpan", dur=0.0, turn=0.9, look=(1.0, 0.0), lid=0.35)
S.camera(CUT_RIDE, *cam(wade_cam_x(CUT_DOCK), 0.40, fs=1560), CUT_DOCK - CUT_RIDE, "linear")
S.sfx(WADE0 + 0.3, E42.snd("splash.wav"), 0.08); S.sfx(WADE0 + 0.9, E42.snd("splash.wav"), 0.06)
for k in range(5): S.sfx(WADE0 + 1.6 + 0.7 * k, "rummage", 0.025, dur=0.35)
S.set(GULL_SIT + 0.35, "ride", "deadpan", dur=0.3, turn=0.9, look=(1.0, -0.3), lid=0.45)
S.sfx(GULL_SIT, "pat", 0.05)
S.set(GULL_SIT + 1.2, "ride", "dead_stare", dur=0.3, turn=0.2, look=(0.0, 0.0))
S.set(GULL_OUT + 0.3, "ride", "deadpan", dur=0.3, turn=0.9, look=(1.0, -0.2), lid=0.3)

# ---------------------------------------------------------------- C: BIG CITY harbour
S.cut(CUT_DOCK - FR, cam=cam(HARB + 500, 0.36, fs=1600))
S.set(CUT_DOCK - FR, "ride", "deadpan", dur=0.0, turn=0.9, look=(1.0, 0.0), lid=0.35)
S.camera(J_OUT1, *cam(HARB + 1100, 0.38, fs=1600), J_WALK1 - J_OUT1 + 0.3)
S.sfx(CUT_DOCK + 0.1, E42.snd("splash.wav"), 0.09)
for k in range(3): S.sfx(J_OUT1 + 0.1 + 0.18 * k, "thud", 0.05)
S.sfx(SHAKE0, "rummage", 0.07, dur=SHAKE1 - SHAKE0)
S.set(SHAKE0 + 0.05, "ride", "deadpan", dur=0.1, turn=0.6, look=(0.0, 0.0), lid=0.55)
S.set(SHAKE1, "ride", "dead_stare", dur=0.2, turn=0.0, look=(0.0, 0.0))

# ---------------------------------------------------------------- D: the tower
CAM_B = cam(HX + 520, 0.50, fs=1650)
S.cut(CUT_STAND - FR, cam=CAM_B, x=HX - 540)
S.x = HX - 540
S.set(CUT_STAND - FR, "stand", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.0), lid=0.35)
S.set(T_UP, "stand", "deadpan", dur=0.3, turn=0.5, look=(0.6, -1.0), lid=0.15, tilt=-0.08)
S.camera(TILT0, TX - 300, FLOOR_Y - TH - 900, 0.36, TILT1 - TILT0, "smooth")
S.sfx(TILT0, "whoosh", 0.05, dur=1.8)
S.sfx(TILT1 - 0.1, "tick", 0.03)
S.cut(CUT_BACK - FR, cam=CAM_B)
S.set(CUT_BACK - FR, "stand", "dead_stare", dur=0.0, turn=0.0, look=(0.0, 0.0))
S.set(T_LINE, "stand", "deadpan", dur=0.25, turn=0.4, look=(0.9, 0.2), lid=0.35)
S.camera(T_LINE, *cam(HX + 300, 0.36, fs=1600), 0.6)
S.set(T_LINE + 0.6, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.1), lid=0.35)
S.camera(J_LINE0, *cam(HX - 1400, 0.30, fs=1600), J_LINE1 - J_LINE0)
for k in range(4): S.sfx(J_LINE0 + 0.1 + 0.2 * k, "thud", 0.045)
S.set(J_LINE1 - 0.1, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
S.camera(J_LINE1, *cam(HX + 120, 0.52, fs=1650), 0.35)
S.t = T_PULL
deadpan_pull(S, T_PULL, "cups", cups_in_hand, (0, 0), held=True)
S.set(T_PULL + 2.35, "hold_cups", "deadpan", dur=0.3, look=(0.6, 0.3), lid=0.35)
S.set(T_PULL + 2.55, "hold_cups", "dead_stare", dur=0.15, look=(0.0, 0.0))
S.hide("cups", CUT_CLIMB - FR)

# ---------------------------------------------------------------- E: the climb
CAM_C = (CLB + 60, 575.0, 0.62)
S.cut(CUT_CLIMB - FR, cam=CAM_C, x=CLB - 540)
S.x = CLB - 540
S.set(CUT_CLIMB - FR, "stand", "deadpan", dur=0.0, lid=0.35, nowalk=1.0)
S.sfx(SLAP1, "pop", 0.07); S.sfx(SLAP1 + 0.02, "thud", 0.04)
S.sfx(SLAP2, "pop", 0.07); S.sfx(SLAP2 + 0.02, "thud", 0.04)
def climb_sfx(t0, t1):
    ph0 = phase_at(t0); t = t0
    while t < t1:
        ph = phase_at(t)
        if int(ph) != int(ph0): S.sfx(t, "squeak", 0.018); ph0 = ph
        t += 1 / 30
climb_sfx(SLAP2 + 0.1, CUT_JER)
S.set(T_WORKER + 0.2, "stand", "deadpan", dur=0.25, look=(1.0, 0.0), lid=0.35, nowalk=1.0)
S.set(T_SIP + 0.85, "stand", "deadpan", dur=0.25, look=(0.0, -0.4), lid=0.35, nowalk=1.0)
S.sfx(T_SIP + 0.2, "tick", 0.02)
# Jerry can't climb
S.cut(CUT_JER - FR, cam=cam(TX - TW - 300, 0.36, fs=1640))
S.sfx(CUT_JER + 0.1, "squeak", 0.04)
for k in range(8): S.sfx(CUT_JER + 0.2 + 0.18 * k, "squeak", 0.03 if k % 2 else 0.02)
S.sfx(J_GIVEUP - 0.1, "thud", 0.06)
S.cut(CUT_CLIMB2 - FR, cam=CAM_C)
climb_sfx(CUT_CLIMB2, T_GUST)
S.sfx(CUT_CLIMB2 + 0.3, "whoosh", 0.03, dur=2.0)
S.sfx(24.6, "whoosh", 0.05, dur=1.2)
S.sfx(T_GUST, "wind", 0.10, dur=1.6)
S.sfx(T_POPOFF, "pop", 0.10); S.shake(T_POPOFF, 0.3, 10)
S.set(T_POPOFF + 0.05, "stand", "holding_it", dur=0.15, lid=0.2, nowalk=1.0)
hb = T_POPOFF + 0.3; gap = 0.42
while hb < T_FIX:
    S.sfx(hb, "thud", 0.06); S.sfx(hb + 0.11, "thud", 0.04); hb += gap; gap = max(0.28, gap * 0.94)
S.sfx(T_POPOFF + 0.6, "squeak", 0.04); S.sfx(CUT_CLIMB3 + 0.1, "squeak", 0.05)
S.cut(CUT_WIDE - FR, cam=(TX - 200, FLOOR_Y - 7500, 0.12))
S.sfx(CUT_WIDE, "wind", 0.06, dur=0.8)
S.cut(CUT_CLIMB3 - FR, cam=(CLB + 60, 620.0, 0.70))
S.sfx(T_FIX, "pop", 0.10); S.sfx(T_FIX + 0.02, "thud", 0.07)
S.set(T_FIX + 0.1, "stand", "deadpan", dur=0.25, lid=0.4, nowalk=1.0)
S.set(T_LOOKUS0, "stand", "dead_stare", dur=0.2, nowalk=1.0)
S.set(T_LOOKUS1, "stand", "deadpan", dur=0.2, lid=0.35, nowalk=1.0)
S.camera(T_SPRINT, *CAM_C, 0.4)
climb_sfx(T_SPRINT, CUT_TOP)
S.sfx(T_SPRINT, "whoosh", 0.07, dur=2.6)

# ---------------------------------------------------------------- F: the top
S.cut(CUT_TOP - FR, cam=cam(TOPX + 80, 0.52, fs=1500), x=TOPX - 540)
S.x = TOPX - 540
S.set(CUT_TOP - FR, "hang_rim", "holding_it", dur=0.0, look=(0.0, -0.6), lid=0.2)
S.sfx(HAUL0 + 0.1, "squeak", 0.04); S.sfx(HAUL1, "thud", 0.07)
S.set(HAUL1 - 0.1, "crouch", "deadpan", dur=0.2, look=(0.0, 0.3), lid=0.35)
S.set(T_STANDTOP, "balance", "holding_it", dur=0.25, look=(0.0, 0.2), lid=0.25)
S.sfx(WOB0, "wind", 0.07, dur=1.2)
S.set(WOB1, "stand", "deadpan", dur=0.35, look=(0.0, 0.0), lid=0.35)
S.set(T_TURN_OUT, "stand", "deadpan", dur=0.4, turn=0.9, look=(1.0, 0.1), lid=0.3)
S.camera(PULL0, TOPX, FLOOR_Y + 9000, 0.06, PULL1 - PULL0, "smooth")
S.sfx(PULL0, "whoosh", 0.04, dur=2.6)
# close: the admiring
S.cut(CUT_FACE - FR, cam=(TOPX + 40, 590.0, 2.0))
S.set(CUT_FACE - FR, "stand", "deadpan", dur=0.0, turn=0.7, look=(0.9, 0.0), lid=0.3)
S.set(CUT_FACE + 0.25, "stand", "deadpan", dur=1.3, turn=0.7, look=(0.9, -0.05), lid=0.0, eyescale=1.18, pupil=1.25, brow=0.35)
S.set(CUT_FACE + 1.5, "stand", "neutral", dur=0.9, turn=0.7, look=(0.9, -0.05), lid=0.0, eyescale=1.18, pupil=1.3, brow=0.35,
      smile=0.55, shine=0.8, mouth="auto")
S.camera(CUT_FACE, TOPX + 40, 600.0, 2.25, CUT_NIGHT - CUT_FACE, "linear")
S.sfx(CUT_FACE + 1.6, "ding", 0.02)
# night falls, the lights come on
S.cut(CUT_NIGHT - FR, cam=(TOPX, FLOOR_Y + 7000, 0.075))
S.camera(CUT_NIGHT, TOPX, FLOOR_Y + 6000, 0.085, CUT_KING - CUT_NIGHT, "linear")
for k in range(6): S.sfx(42.4 + 0.33 * k, "ding", 0.015 + 0.004 * k)
# king of the world
S.cut(CUT_KING - FR, cam=cam(TOPX + 40, 0.46, fs=1500))
S.set(CUT_KING - FR, "king", "neutral", dur=0.0, turn=0.6, look=(0.8, -0.2), lid=0.1, smile=0.4, mouth="auto", tilt=-0.1)
S.camera(CUT_KING, *cam(TOPX + 40, 0.52, fs=1520), CUT_DECK - CUT_KING, "linear")
S.sfx(CUT_KING, "wind", 0.06, dur=1.8)

# ---------------------------------------------------------------- G: the deck - Jerry took the elevator
CAM_D = cam(DECK - 350, 0.34, fs=1640)
S.cut(CUT_DECK - FR, cam=CAM_D, x=HXD - 540)
S.x = HXD - 540
S.set(CUT_DECK - FR, "cannonball", "deadpan", dur=0.0, look=(0.0, 0.5), lid=0.35)
S.sfx(T_DING, "ding", 0.08)
S.sfx(DOOR0, "slide_down", 0.04, dur=0.35)
S.sfx(T_CORK, E41.snd("cork.wav"), 0.14); S.shake(T_CORK, 0.25, 8)
S.sfx(T_JLAND, "thud", 0.12); S.shake(T_JLAND, 0.3, 10)
S.set(T_DLAND - 0.02, "crouch", "deadpan", dur=0.06, ease="snap", look=(0.0, 0.3), lid=0.4)
S.sfx(T_DLAND, "thud", 0.10)
S.set(T_DLAND + 0.2, "stand", "deadpan", dur=0.3, ease="back", look=(-0.8, 0.0), lid=0.4, turn=-0.4)
S.set(T_DLAND + 0.5, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0), turn=0.0)
S.camera(T_DLAND, *cam(HXD - 250, 0.44, fs=1645), 0.5)

# ---------------------------------------------------------------- the ask (observation deck, night)
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False, keep=dict(smile=0.12))
S.camera(T_ASK + 6.9, *cam(HXD - 120, 0.52, fs=1645), 3.0)
S.blink(6.2, 15.6, 24.3, 32.0, 46.0)
S.camkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day044.mp4")

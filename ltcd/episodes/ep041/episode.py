"""Day 41: IG @bloody_reckless_1995: "Adopt an alien kitty, fly home so it can go live with your other kitty and make them a
little house with stuff to climb and name them". See BEATS.md.
He runs out of the truck depot through a dust devil to a MARS ALIEN KITTY RESCUE, picks the lonely one in the box (slow blinks),
adopts it (form + ADOPTED stamp), it knocks a mug off the table with its antennae and points home at Earth; he pulls a rocket from
his hip (Jerry doesn't fit - his tail sticks out of the hatch), re-entry, a tiny parachute then a huge one, lands in his backyard.
Jerry pops out like a cork (his helmet flies off), helmets off, the black kitten comes out the cat flap, standoff -> nose boop ->
friends; he hammers together a cat house with stuff to climb, paints TATER and TOT over the doors, Jerry licks his lips, and the
kittens sleep in Jerry's fishbowl helmet instead. Ask in the backyard with the Cat House on the Kings donation page.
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
_spec = importlib.util.spec_from_file_location("ep039_episode", os.path.join(HERE, "..", "ep039", "episode.py"))
E39 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E39)
L.render_frame = _RF
E38, E36, E35, E34, E33, E32 = E39.E38, E39.E36, E39.E35, E39.E34, E39.E33, E39.E32
L.POSES.update({})

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
RS = E33.RS
cam = E33.cam
helmet = E33.helmet
GREEN = E36.GREEN

def snd(name): return os.path.join(HERE, name)

# ================================================================ places
HB = E39.HB                         # him at the depot (day 39/40 ask)
REX_D = E39.REX_D
DDX = HB + 3300.0                   # dust devil at the depot's right
RES = 41000000.0                    # MARS ALIEN KITTY RESCUE: him
PEN0, PEN1 = RES - 1500.0, RES - 400.0
BOX_X = RES + 420.0
TABLE_X = RES + 860.0
VOL_X = RES + 1130.0
DOME_X = RES + 300.0
ROCK_R = RES + 2000.0               # the rocket at the rescue
REX_R = RES - 2600.0                # Jerry hiding at the rescue (behind the dome's left? no: behind a boulder)
FORM_X = 41500000.0                 # the adoption form insert
SKYX = 41600000.0                   # the Earth-dot insert
SPX = 42000000.0                    # space
FLX = 43000000.0                    # falling through Earth's sky
YD = 44000000.0                     # the backyard: him
HOUSE_X = YD - 1700.0
FLAP_X = HOUSE_X                    # the cat flap at the bottom of the back door
CH_X = YD - 620.0                   # the cat house
ROCK_Y = YD + 2000.0                # the rocket in the yard
REX_Y = YD + 1450.0                 # Jerry in the yard (near foot), facing left
HELM_REST = (YD + 760.0, FLOOR_Y - 300.0)   # Jerry's helmet on the lawn (centre)
MYHELM_REST = (YD + 1150.0, FLOOR_Y - 175.0)
PAINT_X = 44500000.0                # the name-painting insert

# ================================================================ timeline
T_READ = 0.3
T_TURN = 2.45; T_RUN = 2.7; T_RUN1 = 4.1
CUT_RES = 4.35; T_SKID = 4.9
T_SWARM = 5.2
T_FLOAT0, T_BOOP, T_FLOAT1 = 5.6, 6.3, 7.0
T_LOOKBOX = 7.0
CUT_BOX = 7.5; T_PEEK0, T_PEEK1 = 7.65, 8.0; T_KBL1 = 8.4
T_HBL = 9.35; T_KBL2 = 10.25; T_SMILE1 = 10.3
CUT_FORM = 11.0; T_W0, T_W1 = 11.3, 12.1; T_STAMP = 12.45
CUT_HOLD = 13.0; T_MUGLOOK = 13.3; T_GLOW0 = 13.75; T_SLIDE0, T_SLIDE1 = 13.9, 14.5; T_FALL0, T_FALL1 = 14.5, 14.85
T_ALOOK = 15.0; T_HLOOKUS = 15.3
T_POINT = 15.75
CUT_SKY = 16.35
CUT_BACK = 17.35; T_HOP0, T_HOP1 = 17.5, 17.85
T_PULL = 18.0; POP_ROCK = T_PULL + 2.1
CUT_WIDE = 20.35; T_JPEEK = 20.6
CUT_LAUNCH = 21.4; T_BEEPS = (21.6, 22.1, 22.6); T_IGN = 23.0; T_LIFT = 23.5
CUT_SPACE = 25.3
CUT_FALL = 28.0; T_CHUTE1 = 30.0; T_CHUTE2 = 30.75
CUT_YARDW = 31.5; T_TOUCH = 32.7
CUT_YARD = 33.4; T_KDOWN0, T_KDOWN1 = 33.55, 33.9; T_CORK = 34.15; T_HFLY1 = 35.0; T_HROLL1 = 35.5
T_HOFF0, T_HOFF1, T_HTOSS1 = 35.6, 36.1, 36.6
T_BREATH = 36.7
T_FLAP = 37.3; T_BK0, T_BK1 = 37.4, 38.8
T_STAND0 = 38.9; T_STAND1 = 40.5
T_CREEP0, T_CREEP1 = 40.5, 41.2; T_BOOP2 = 41.25; T_SBL = 41.6; T_BUMP = 42.2; T_EXHALE = 42.4
T_HAM = 42.9; POP_HAM = T_HAM + 2.1
T_B0, T_B1 = 45.7, 48.7
T_PLAY0, T_PLAY1 = 49.0, 50.6
CUT_PAINT = 50.9; T_P1a, T_P1b = 51.05, 51.75; T_P2a, T_P2b = 51.95, 52.4
CUT_JERRY = 52.7; T_LICK = 53.0; T_STAREJ = 53.4; T_JAWAY = 54.2
CUT_HELM = 54.7; T_HLOOK1 = 55.2; T_HLOOK2 = 55.75; T_SMILE2 = 56.3
CUT_ASK = 57.0; T_ASK = 57.15; ASK_HOLD = 5.0
T_PAGE = T_ASK + 6.9 + ASK_HOLD
T_END = T_PAGE + 2.9

def mode(t):
    if t < CUT_RES - FR: return "depot"
    if t < CUT_FORM - FR: return "res"
    if t < CUT_HOLD - FR: return "form"
    if t < CUT_SKY - FR: return "res"
    if t < CUT_BACK - FR: return "sky"
    if t < CUT_LAUNCH - FR: return "res"
    if t < CUT_SPACE - FR: return "launch"
    if t < CUT_FALL - FR: return "space"
    if t < CUT_YARDW - FR: return "fall"
    if t < CUT_YARD - FR: return "yardw"
    if CUT_PAINT - FR <= t < CUT_JERRY - FR: return "paint"
    return "yard"

# ================================================================ sounds
SR = 44100
def make_sfx():
    import numpy as np, wave
    def save(name, x):
        x = x / (np.abs(x).max() + 1e-9) * 0.9
        with wave.open(snd(name), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    def tt(d): return np.arange(int(d * SR)) / SR
    def meow(f0, d):
        t = tt(d); u = t / d
        f = f0 * (0.85 + 0.35 * np.sin(np.pi * u ** 0.8)) * (1 + 0.02 * np.sin(2 * np.pi * 7 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
        return sig * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.12) * (0.6 + 0.4 * np.sin(np.pi * u))
    save("mew.wav", meow(1250, 0.32))
    save("mew_lo.wav", meow(900, 0.38))
    save("mew_hi.wav", meow(1500, 0.25))
    t = tt(0.4); f = 700 + 900 * t / 0.4                         # alien mew: a little warble up
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.06 * np.sin(2 * np.pi * 18 * t))) / SR
    save("mew_alien.wav", (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.minimum(1, t / 0.03) * np.minimum(1, (0.4 - t) / 0.1))
    rng = np.random.default_rng(41)
    d = 1.6; t = tt(d); nz = rng.standard_normal(len(t))
    lp = np.convolve(nz, np.ones(60) / 60, mode="same")
    save("purr.wav", lp * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * t) ** 2) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4))
    t = tt(0.25)                                                   # cork pop
    save("cork.wav", np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t / 0.03) + 250) / SR) * np.exp(-t / 0.05)
         + rng.standard_normal(len(t)) * np.exp(-t / 0.01) * 0.4)
    t = tt(0.18)
    save("beep.wav", np.sin(2 * np.pi * 880 * t) * np.minimum(1, t / 0.005) * np.minimum(1, (0.18 - t) / 0.02))
    t = tt(0.5); f = 400 + 500 * (t / 0.5)                          # antenna "wooo"
    save("glow.wav", np.sin(2 * np.pi * np.cumsum(f * (1 + 0.03 * np.sin(2 * np.pi * 9 * t))) / SR) * np.sin(np.pi * t / 0.5) ** 2)

if not os.path.exists(snd("glow.wav")): make_sfx()

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("cradle", lelb=(470, 985), lhand=(515, 925), relb=(612, 985), rhand=(566, 925), lhand_t="grip", rhand_t="grip")
P_("to_head", lelb=(440, 720), lhand=(505, 540), relb=(642, 720), rhand=(577, 540), lhand_t="grip", rhand_t="grip")
P_("lift_up", lelb=(450, 560), lhand=(470, 380), relb=(630, 560), rhand=(610, 380), lhand_t="grip", rhand_t="grip")
P_("hold_ham", relb=(650, 900), rhand=(690, 820), rhand_t="grip")
P_("write", relb=(640, 1000), rhand=(700, 1050), rhand_t="grip")

# ================================================================ Jerry
def jerry_st(**kw):
    st = dict(O.DINO); st.update(s=RS, look=(0.8, 0.3), smile=0.5, lid=0.0, mouth=0.0, arms=0.0, walk=0.0)
    st.update(kw); return st

def draw_jerry(cr, t, X, face, st, lift=0.0, pitch=0.0, helmet_on=True, sid=33020):
    blink = 0.0
    for b in (1.9, 9.0, 20.9, 39.5, 47.5, 56.0, 61.0, 66.0):
        if b <= t < b + 0.16: blink = math.sin(math.pi * (t - b) / 0.16)
    cr.save(); cr.translate(0, -lift)
    O.draw_trex(cr, X, st, t, face=face, pitch=pitch, blink=blink)
    cr.restore()
    rw = E33.rex_world
    bob = O._walkbob(st)
    x, y = rw(X, lift, pitch, face, 215, 600)
    E32.draw_saddle(cr, x, y + 10 - bob, pitch * face + 0.08 * face, 1.0, sid=33510, stirrups=False)
    tx, ty = rw(X, lift, pitch, face, *E34.TAG_LH)
    E34.name_tag(cr, tx, ty - bob, 1.1, ang=(-0.12 + pitch * face) * (1 if face == -1 else -1), sid=36010)
    if helmet_on:
        hx, hy = rw(X, lift, pitch, face, -235, 930)
        helmet(cr, hx, hy - bob, 300, sid=sid)

def jerry_head(X, face, st, lift=0.0, pitch=0.0):
    hx, hy = E33.rex_world(X, lift, pitch, face, -235, 930)
    return hx, hy - O._walkbob(st)

def jerry_depot(cr, t):
    if t < T_RUN:
        st = jerry_st(look=(1.0, 0.3) if t < T_TURN else (1.0, 0.0), smile=0.5)
        draw_jerry(cr, t, REX_D, -1 if t < T_TURN + 0.15 else 1, st)
    else:
        u = t - T_RUN
        X = REX_D + 900 * u + 400 * u * u
        st = jerry_st(walk=u * 14, look=(1.0, 0.0), smile=0.6, mouth=0.2)
        draw_jerry(cr, t, X, 1, st)

def jerry_rescue(cr, t):
    """Jerry hides behind a boulder at the left of the rescue (scared of aliens), peeking."""
    peek = smooth(ramp(t, T_JPEEK, T_JPEEK + 0.5)) if t >= CUT_WIDE - FR else 0.6
    st = jerry_st(look=(1.0, 0.1), pupil=0.55, worry=0.9, smile=0.0, mouth=0.15, sweat=1.0)
    draw_jerry(cr, t, REX_R + 250 * peek, 1, st, pitch=0.05 + 0.04 * math.sin(t * 22))
    # the boulder in front of him
    sk_poly(cr, [(REX_R - 900, FLOOR_Y), (REX_R - 820, FLOOR_Y - 700), (REX_R - 300, FLOOR_Y - 1050), (REX_R + 300, FLOOR_Y - 950),
                 (REX_R + 650, FLOOR_Y - 500), (REX_R + 720, FLOOR_Y)], 7, sid=50010, fill=(0.62, 0.34, 0.24))

# ================================================================ the depot (opening)
def depot_world(cr, t):
    E39.draw_depot_bg(cr, 99.0, painted=1.0, board="1,000,000")
    E39.rig_all(cr, E39.FX_D, FLOOR_Y, t, E39.RED, num="1", decal=True, him=False, sid=45000)
    E39.draw_pile(cr, 99.0)
    jerry_depot(cr, t)
    E39.draw_jam(cr, t)

def depot_front(cr, t, p):
    E39.draw_aliens(cr, 99.0, "B")
    E39.draw_pile(cr, 99.0, front=True)
    if t >= T_RUN + 0.3:
        E35.draw_dust_devil(cr, t, DDX)
    if t >= CUT_RES - 0.4:
        vx0, vy0, vx1, vy1 = O._visible(cr)
        cr.rectangle(vx0 - 100, vy0 - 100, vx1 - vx0 + 200, vy1 - vy0 + 200)
        cr.set_source_rgba(0.80, 0.55, 0.40, ramp(t, CUT_RES - 0.4, CUT_RES - 0.08)); cr.fill()

# ================================================================ the rescue
KIT = [  # pen kitties: (x, phase, kind, float)
    (RES - 1380, 0.0, "sit", 0), (RES - 1130, 1.3, "loaf", 0), (RES - 880, 2.1, "sit", 0), (RES - 620, 0.7, "sit", 1),
    (RES - 1250, 3.3, "sit", 2), (RES - 760, 4.1, "loaf", 0)]

def draw_dome(cr, t):
    x = DOME_X; R = 1350
    cr.save(); cr.rectangle(x - R - 20, FLOOR_Y - R - 40, 2 * R + 40, R + 40); cr.clip()
    cr.arc(x, FLOOR_Y, R, math.pi, 2 * math.pi); cr.close_path()
    cr.set_source_rgb(0.90, 0.90, 0.88); cr.fill()
    cr.restore()
    for k in range(1, 6):
        a = math.pi + k * math.pi / 6
        sketch_line(cr, [(x, FLOOR_Y), (x + R * math.cos(a), FLOOR_Y + R * math.sin(a))], 3, sid=50100 + k, alpha=0.25)
    for k in (0.45, 0.75):
        cr.arc(x, FLOOR_Y, R * k, math.pi, 2 * math.pi); cr.set_source_rgba(0.07, 0.07, 0.09, 0.2); cr.set_line_width(3); cr.stroke()
    cr.arc(x, FLOOR_Y, R, math.pi, 2 * math.pi); cr.set_source_rgb(*INKC); cr.set_line_width(7); cr.stroke()
    # sign on the dome
    sk_rect(cr, x - 900, FLOOR_Y - 1300, x + 900, FLOOR_Y - 1000, 6, sid=50120, fill=(0.98, 0.97, 0.93))
    draw_text(cr, "MARS ALIEN KITTY", x, FLOOR_Y - 1200, 110, color=(40, 120, 60))
    draw_text(cr, "RESCUE", x, FLOOR_Y - 1075, 100, color=(40, 120, 60))
    # door
    sk_rect(cr, x + 400, FLOOR_Y - 600, x + 750, FLOOR_Y, 5, sid=50121, fill=(0.70, 0.72, 0.76))
    # ADOPT DON'T SHOP placard
    sk_rect(cr, x - 1180, FLOOR_Y - 900, x - 520, FLOOR_Y - 730, 5, sid=50122, fill=(1.0, 0.93, 0.55))
    draw_text(cr, "ADOPT DON'T SHOP", x - 850, FLOOR_Y - 815, 62, color=(30, 30, 34))

def pen_kitty(cr, t, i):
    x, ph, kind, fl = KIT[i]
    lean = smooth(ramp(t, T_SWARM, T_SWARM + 0.6)) if t < CUT_HOLD else 0.4
    xx = x + 70 * lean * (1 if x > RES - 900 else 0.5)
    y = FLOOR_Y - 10
    if fl:
        y -= 120 + 60 * math.sin(t * 1.7 + ph)
    if fl == 1 and T_FLOAT0 <= t < T_FLOAT1 + 0.6:          # the one that floats up and boops his helmet
        u = ramp(t, T_FLOAT0, T_BOOP); v = ramp(t, T_BOOP, T_FLOAT1 + 0.6)
        tx, ty = RES - 140, FLOOR_Y - 900
        if t < T_BOOP: xx, y = lerp(xx, tx, smooth(u)), lerp(y, ty, smooth(u)) - 120 * math.sin(math.pi * u)
        else: xx, y = lerp(tx, xx, smooth(v)), lerp(ty, y, smooth(v)) - 60 * math.sin(math.pi * v)
    bl = 0.0
    if (t * 0.6 + ph) % 4.0 < 0.15: bl = 1.0
    look = (1.0, -0.4) if t >= T_SWARM else (0.3 * math.sin(t + ph), 0.0)
    O.draw_alien_kitty(cr, xx, y, 1.35, t, kind=kind, look=look, blink=bl, sid=50200 + 40 * i, glow=0.3 if fl else 0.0)

def draw_pen(cr, t, front):
    if not front:
        for i in range(len(KIT)):
            pen_kitty(cr, t, i)
        return
    # fence in front of the kitties
    sketch_line(cr, [(PEN0, FLOOR_Y - 120), (PEN1, FLOOR_Y - 120)], 7, sid=50300, amp=0.2, color=(0.55, 0.36, 0.22))
    sketch_line(cr, [(PEN0, FLOOR_Y - 40), (PEN1, FLOOR_Y - 40)], 7, sid=50301, amp=0.2, color=(0.55, 0.36, 0.22))
    for k in range(int((PEN1 - PEN0) // 120) + 1):
        xx = PEN0 + k * 120
        sketch_line(cr, [(xx, FLOOR_Y), (xx, FLOOR_Y - 160)], 9, sid=50302 + k % 7, amp=0.1, color=(0.55, 0.36, 0.22))

def draw_box(cr, x, part):
    """cardboard box; part back/front (the kitty sits between)."""
    if part == "back":
        sk_poly(cr, [(x - 170, FLOOR_Y - 230), (x - 120, FLOOR_Y - 270), (x + 210, FLOOR_Y - 270), (x + 170, FLOOR_Y - 230)], 4, sid=50400,
                fill=(0.62, 0.46, 0.30))
        return
    sk_rect(cr, x - 170, FLOOR_Y - 230, x + 170, FLOOR_Y, 5, sid=50401, fill=(0.80, 0.62, 0.40))
    sk_poly(cr, [(x - 170, FLOOR_Y - 230), (x - 250, FLOOR_Y - 330), (x - 190, FLOOR_Y - 340), (x - 120, FLOOR_Y - 232)], 4, sid=50402,
            fill=(0.84, 0.66, 0.44))
    sk_poly(cr, [(x + 170, FLOOR_Y - 230), (x + 260, FLOOR_Y - 320), (x + 210, FLOOR_Y - 340), (x + 125, FLOOR_Y - 232)], 4, sid=50403,
            fill=(0.84, 0.66, 0.44))
    sketch_line(cr, [(x - 60, FLOOR_Y - 130), (x + 60, FLOOR_Y - 130)], 4, sid=50404, alpha=0.4)

def kblink(t):
    for b, d in ((T_KBL1, 0.8), (T_KBL2, 0.8), (T_SBL, 0.8), (CUT_HELM + 0.5, 0.9), (60.0, 0.2), (65.0, 0.2)):
        if b <= t < b + d: return math.sin(math.pi * (t - b) / d)
    if (t % 3.7) < 0.12: return 1.0
    return 0.0

def draw_table(cr, t):
    x = TABLE_X
    sk_rect(cr, x - 200, FLOOR_Y - 420, x + 200, FLOOR_Y - 380, 4, sid=50500, fill=(0.80, 0.80, 0.84))
    for d in (-1, 1):
        sketch_line(cr, [(x + d * 170, FLOOR_Y - 380), (x + d * 170, FLOOR_Y)], 8, sid=50501 + (d > 0), amp=0.1, color=(0.5, 0.5, 0.55))

MUG0 = (TABLE_X - 120, FLOOR_Y - 420)
def mug_state(t):
    """(x, yb, ang)"""
    if t < T_SLIDE0: return MUG0[0], MUG0[1], 0.0
    if t < T_SLIDE1:
        u = smooth(ramp(t, T_SLIDE0, T_SLIDE1))
        return lerp(MUG0[0], TABLE_X - 205, u), MUG0[1], 0.0
    if t < T_FALL1:
        u = ramp(t, T_FALL0, T_FALL1, "linear")
        return TABLE_X - 205 - 70 * u, lerp(MUG0[1], FLOOR_Y - 10, u * u), -2.2 * u
    return TABLE_X - 290, FLOOR_Y - 10, -1.57

def draw_mug(cr, t):
    x, yb, a = mug_state(t)
    cr.save(); cr.translate(x, yb); cr.rotate(a)
    sk_rect(cr, -38, -90, 38, 0, 4, sid=50510, fill=(0.95, 0.95, 0.92))
    cr.arc(42, -48, 24, -math.pi / 2, math.pi / 2); cr.set_source_rgb(*INKC); cr.set_line_width(7); cr.stroke()
    draw_text(cr, "#1", 0, -45, 34, color=(200, 50, 50))
    cr.restore()
    if T_FALL1 <= t < T_FALL1 + 0.5:
        q = ramp(t, T_FALL1, T_FALL1 + 0.5)
        O.draw_smoke_puff(cr, x, FLOOR_Y - 40 - 60 * q, 80 + 60 * q, alpha=0.7 * (1 - q), dark=0.15)

def vol_look(t):
    if t < CUT_HOLD: return (-1.0, 0.0)
    if t < T_FALL1 + 0.1: return (-1.0, -0.2)
    if t < T_ALOOK + 0.4: return (-1.0, 0.6)
    return (-1.0, 0.0)

def draw_volunteer(cr, t):
    E36.alien(cr, VOL_X, FLOOR_Y, 1.25, look=vol_look(t), sid=50600, blink=1.0 if (t % 4.1) < 0.12 else 0.0)

def res_world(cr, t):
    E34.mars_sky_ground(cr, RES, seed=41)
    HOR = E34.HOR
    vx0, vy0, vx1, vy1 = O._visible(cr)
    sk_poly(cr, [(RES - 12000, HOR), (RES - 7000, HOR - 300), (RES - 3500, HOR - 140), (RES - 600, HOR - 360), (RES + 3000, HOR - 180),
                 (RES + 8000, HOR - 280), (RES + 12000, HOR)], 5, sid=50700, fill=(0.80, 0.52, 0.38))
    cr.rectangle(vx0 - 100, HOR, vx1 - vx0 + 200, FLOOR_Y - HOR + 1); cr.set_source_rgb(0.80, 0.46, 0.30); cr.fill()
    cr.rectangle(vx0 - 100, FLOOR_Y, vx1 - vx0 + 200, 4000); cr.set_source_rgb(0.74, 0.40, 0.26); cr.fill()
    sketch_line(cr, [(vx0 - 100, FLOOR_Y), (vx1 + 100, FLOOR_Y)], 6, sid=50701, amp=0.3)
    # Earth: a tiny blue dot in the pink sky
    ex, ey = RES + 1500, FLOOR_Y - 2600
    cr.arc(ex, ey, 22, 0, 2 * math.pi); cr.set_source_rgb(0.35, 0.60, 1.0); cr.fill()
    draw_dome(cr, t)
    if t >= POP_ROCK:
        jerry_rescue(cr, t)
        rk_y = FLOOR_Y
        rise = 0.0
        if mode(t) == "launch" and t >= T_LIFT:
            u = t - T_LIFT; rise = 300 * u + 900 * u * u
        sh = 8 * math.sin(t * 60) if mode(t) == "launch" and T_IGN - 0.3 <= t < T_LIFT + 0.4 else 0.0
        fl = 0.0
        if mode(t) == "launch" and t >= T_IGN: fl = min(1.0, 0.4 + (t - T_IGN) * 1.5)
        draw_rocket_full(cr, t, ROCK_R + sh, rk_y - rise, flame=fl, tail=True, flame_len=1.0 + min(2.0, rise / 700))
    elif t >= CUT_WIDE - FR:
        jerry_rescue(cr, t)
    draw_pen(cr, t, front=False)
    draw_pen(cr, t, front=True)
    draw_table(cr, t)
    draw_volunteer(cr, t)
    draw_mug(cr, t)
    draw_box(cr, BOX_X, "back")
    box_kitty(cr, t)
    draw_box(cr, BOX_X, "front")

def box_kitty(cr, t):
    """the lonely one in the box (until he picks it up at the form cut)."""
    if t >= CUT_FORM - FR: return
    u = smooth(ramp(t, T_PEEK0, T_PEEK1)) if t >= T_PEEK0 else 0.0
    y = FLOOR_Y - 120 - 110 * u
    lk = (-1.0, -0.3) if t >= T_PEEK1 else (0.0, 0.3)
    cr.save(); cr.rectangle(BOX_X - 600, -5000, 1200, 5000 + FLOOR_Y - 232); cr.clip()
    O.draw_alien_kitty(cr, BOX_X, y, 1.1, t, kind="sit", look=lk, blink=kblink(t), sid=51000)
    cr.restore()

# ================================================================ the rocket (+ Jerry's tail)
def draw_rocket_full(cr, t, x, yb, flame=0.0, tail=True, flame_len=1.0, chute=0.0, heat=0.0, crew=True):
    if heat > 0.01:
        for k in range(5):
            r = 520 + 90 * k + 40 * math.sin(t * 30 + k)
            cr.arc(x, yb - 200, r, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.55 - 0.08 * k, 0.15, 0.18 * heat); cr.fill()
    E33.draw_rocket(cr, x, yb, 0.0, flame=flame, t=t, flame_len=flame_len)
    # bigger porthole with him + the kitty
    if crew:
        px, py = x, yb - 1600
        sk_circ(cr, px, py, 170, 7, sid=52000, fill=(0.55, 0.75, 0.95))
        cr.save(); cr.arc(px, py, 160, 0, 2 * math.pi); cr.clip()
        E39.mini_him(cr, px - 40, py + 40, 0.75)
        O.cat_face(cr, px + 85, py + 45, 42, "alien", look=(-0.4, 0.0), sid=52010)
        cr.restore()
        cr.arc(px - 40, py - 40, 110, math.pi * 1.1, math.pi * 1.45); cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(12); cr.stroke()
    # the hatch, with Jerry's tail sticking out of it
    hx0, hy0 = x - 210, yb - 900
    if tail:
        w = math.sin(t * 7) * 0.25 + (0.5 * math.sin(t * 13) if flame > 0.5 or heat > 0.1 else 0.0)
        base_y = hy0 + 160
        pts = [(hx0 + 10, base_y - 70)]
        for k in range(1, 7):
            u = k / 6
            pts.append((hx0 - 520 * u, base_y - 70 + 20 * u + 160 * w * u * u))
        for k in range(6, -1, -1):
            u = k / 6
            pts.append((hx0 - 520 * u - (25 if k == 6 else 0), base_y + 75 - 120 * u + 160 * w * u * u))
        sk_poly(cr, pts, 5, sid=52020, fill=O.DINO_GREEN)
    sk_rect(cr, hx0 - 10, hy0, hx0 + 120, hy0 + 330, 5, sid=52030, fill=(0.85, 0.85, 0.82))
    if chute > 0.01:
        draw_chute(cr, t, x, yb - 2480, chute)

def draw_chute(cr, t, x, ytop, size):
    R = 260 + 1500 * size
    cy = ytop - 300 - 1600 * size
    for d in (-1, 0, 1):
        sketch_line(cr, [(x, ytop), (x + d * R * 0.9, cy)], 4, sid=52100 + d, amp=0.1)
    pts = []
    for i in range(25):
        a = math.pi + math.pi * i / 24
        pts.append((x + R * math.cos(a), cy + 0.55 * R * math.sin(a)))
    for i in range(6, -1, -1):
        u = i / 6
        pts.append((x - R + 2 * R * u, cy + 40 * math.sin(u * math.pi * 6)))
    sk_poly(cr, pts, 6, sid=52110, fill=(0.95, 0.35, 0.30))
    for k in range(1, 4):
        sketch_line(cr, [(x - R + 2 * R * k / 4, cy), (x - R * 0.5 + R * k / 2 - R * 0.0, cy - 0.5 * R * math.sin(math.pi * k / 4))], 4,
                    sid=52120 + k, alpha=0.6)

# ================================================================ the form + sky inserts
def form_insert(cr, t):
    cr.rectangle(FORM_X - 3000, -3000, 6000, 8000); cr.set_source_rgb(0.80, 0.46, 0.30); cr.fill()
    x0, y0, x1, y1 = FORM_X - 380, 180, FORM_X + 380, 1300
    sk_rect(cr, x0 - 30, y0 - 40, x1 + 30, y1 + 30, 6, sid=53000, fill=(0.60, 0.42, 0.26))
    sk_rect(cr, x0, y0, x1, y1, 5, sid=53001, fill=(0.99, 0.99, 0.97))
    sk_rect(cr, FORM_X - 120, y0 - 70, FORM_X + 120, y0 + 10, 4, sid=53002, fill=(0.75, 0.75, 0.78))
    draw_text(cr, "ADOPTION FORM", FORM_X, y0 + 110, 70)
    draw_text(cr, "MARS ALIEN KITTY RESCUE", FORM_X, y0 + 185, 34, color=(40, 120, 60))
    O.cat_face(cr, FORM_X - 210, y0 + 380, 90, "alien", sid=53010)
    draw_text(cr, "KITTY #47", FORM_X + 110, y0 + 330, 48)
    draw_text(cr, "EYES: 3", FORM_X + 110, y0 + 410, 40)
    draw_text(cr, "NEW HOME:", FORM_X - 200, y0 + 620, 50)
    sketch_line(cr, [(FORM_X - 60, y0 + 650), (FORM_X + 330, y0 + 650)], 3, sid=53020, alpha=0.5)
    rv = ramp(t, T_W0, T_W1, "linear")
    if rv > 0:
        cr.save(); cr.rectangle(FORM_X - 70, y0 + 540, 420 * rv, 130); cr.clip()
        draw_text(cr, "EARTH", FORM_X + 130, y0 + 610, 80, color=(30, 60, 160), rot=-0.03)
        cr.restore()
    if T_W0 - 0.2 <= t < T_W1 + 0.3:                # his mitten + pen
        k = smooth(ramp(t, T_W0 - 0.2, T_W0)) * (1 - smooth(ramp(t, T_W1, T_W1 + 0.3)))
        px = FORM_X - 60 + 420 * rv + 14 * math.sin(t * 30)
        py = y0 + 640 + 10 * math.sin(t * 23) + 500 * (1 - k)
        L.draw_pen(cr, px + 10, py - 30, ang=0.3)
        L.draw_hand(cr, (px + 30, py + 30), (px + 160, py + 260), "mitt", 1, sid=53030)
    draw_text(cr, "SIGNED:", FORM_X - 220, y0 + 820, 44)
    draw_text(cr, "(a squiggle)", FORM_X + 90, y0 + 820, 36, alpha=0.0)
    sketch_line(cr, [(FORM_X - 100, y0 + 830), (FORM_X - 40, y0 + 800), (FORM_X + 20, y0 + 840), (FORM_X + 90, y0 + 790), (FORM_X + 150, y0 + 835)],
                5, sid=53040, amp=0.3, color=(30, 60, 160))
    if t >= T_STAMP - 0.35:
        # the green hand comes down with the stamp
        u = ramp(t, T_STAMP - 0.35, T_STAMP, "linear"); v = ramp(t, T_STAMP + 0.2, T_STAMP + 0.5)
        sy = lerp(-300, y0 + 1060, u) - 1400 * v
        if t >= T_STAMP:
            cr.save(); cr.translate(FORM_X + 30, y0 + 960); cr.rotate(-0.18)
            k = O.back_out(min(1.0, (t - T_STAMP) / 0.15), 1.8) if hasattr(O, "back_out") else 1.0
            cr.scale(k, k)
            sk_rect(cr, -280, -85, 280, 85, 7, sid=53050, fill=None)
            draw_text(cr, "ADOPTED", 0, 0, 120, color=(200, 40, 40))
            cr.restore()
        sk_rect(cr, FORM_X - 60, sy - 260, FORM_X + 120, sy - 120, 5, sid=53060, fill=(0.45, 0.30, 0.20))
        sk_rect(cr, FORM_X - 90, sy - 120, FORM_X + 150, sy - 40, 5, sid=53061, fill=(0.25, 0.25, 0.28))
        sk_circ(cr, FORM_X + 30, sy - 330, 80, 4, sid=53062, fill=GREEN)

def sky_insert(cr, t):
    E34.mars_sky_ground(cr, SKYX, seed=41)
    vx0, vy0, vx1, vy1 = O._visible(cr)
    cr.rectangle(vx0 - 100, E34.HOR, vx1 - vx0 + 200, 5000); cr.set_source_rgb(0.80, 0.46, 0.30); cr.fill()
    # the blue dot, twinkling
    ex, ey = SKYX + 230, 500
    g = 0.5 + 0.5 * math.sin(t * 6)
    cr.arc(ex, ey, 70 + 20 * g, 0, 2 * math.pi); cr.set_source_rgba(0.5, 0.75, 1.0, 0.25); cr.fill()
    cr.arc(ex, ey, 34, 0, 2 * math.pi); cr.set_source_rgb(0.30, 0.58, 1.0); cr.fill()
    cr.arc(ex, ey, 34, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
    # the antenna from the bottom-left, its glowing tip pointing at the dot
    a = (SKYX - 650, 2100); tip = (SKYX - 40, 820 - 30 * math.sin(t * 3))
    mid = ((a[0] + tip[0]) / 2 - 60, (a[1] + tip[1]) / 2)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for w_, c_ in ((46, INKC), (32, (0.62, 0.86, 0.50))):
        cr.move_to(*a); cr.curve_to(mid[0], mid[1], mid[0], mid[1], tip[0], tip[1]); cr.set_source_rgb(*c_); cr.set_line_width(w_); cr.stroke()
    gl = 0.6 + 0.4 * math.sin(t * 9)
    cr.arc(tip[0], tip[1], 90 + 30 * gl, 0, 2 * math.pi); cr.set_source_rgba(0.75, 1.0, 0.55, 0.35); cr.fill()
    sk_circ(cr, tip[0], tip[1], 48, 5, sid=53101, fill=(0.86, 1.0, 0.62))

# ================================================================ space + fall
def draw_earth(cr, cx, cy, R, sid=54000):
    cr.arc(cx, cy, R + 60, 0, 2 * math.pi); cr.set_source_rgba(0.5, 0.75, 1.0, 0.25); cr.fill()
    cr.arc(cx, cy, R, 0, 2 * math.pi); cr.set_source_rgb(0.25, 0.50, 0.88); cr.fill()
    cr.save(); cr.arc(cx, cy, R, 0, 2 * math.pi); cr.clip()
    rr = random.Random(sid)
    for k in range(7):
        x = cx + rr.uniform(-0.8, 0.8) * R; y = cy + rr.uniform(-0.8, 0.8) * R
        sk_ell(cr, x, y, rr.uniform(0.18, 0.4) * R, rr.uniform(0.12, 0.3) * R, 4, sid=sid + k, fill=(0.40, 0.70, 0.35))
    for k in range(5):
        x = cx + rr.uniform(-0.9, 0.9) * R; y = cy + rr.uniform(-0.9, 0.9) * R
        sk_ell(cr, x, y, rr.uniform(0.2, 0.45) * R, 0.06 * R, 0.1, sid=sid + 20 + k, fill=(1, 1, 1), alpha=0.8)
    cr.restore()
    cr.arc(cx, cy, R, 0, 2 * math.pi); cr.set_source_rgb(*INKC); cr.set_line_width(8); cr.stroke()

def space_rocket_x(t): return SPX - 1900 + 900 * (t - CUT_SPACE)

def space_world(cr, t):
    E33.stars(cr, t, seed=41)
    u = ramp(t, CUT_SPACE, CUT_FALL)
    E33.draw_mars_planet(cr, SPX - 1700 - 300 * u, 3600 + 300 * u, 900 * (1 - 0.35 * u), sid=34600)
    draw_earth(cr, SPX + 1400 - 200 * u, -1300 + 100 * u, 450 + 650 * u)

def space_rocket(cr, t):
    x = space_rocket_x(t); yb = 2900 - 450 * (t - CUT_SPACE)
    cr.save(); cr.translate(x, yb - 1200); cr.rotate(0.9); cr.translate(-x, -(yb - 1200))
    draw_rocket_full(cr, t, x, yb, flame=1.0, tail=True, flame_len=1.3)
    cr.restore()

FL_SKY = [(-99999, (0.30, 0.52, 0.86)), (-1500, (0.42, 0.64, 0.92)), (500, (0.58, 0.77, 0.96)), (1600, (0.72, 0.86, 0.98))]
def fall_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    for i, (y, c) in enumerate(FL_SKY):
        y1 = FL_SKY[i + 1][0] if i + 1 < len(FL_SKY) else 99999
        top = max(y, vy0 - 100); bot = min(y1, vy1 + 100)
        if bot > top: cr.rectangle(vx0 - 100, top, vx1 - vx0 + 200, bot - top + 1); cr.set_source_rgb(*c); cr.fill()
    sp = fall_speed(t)
    rr = random.Random(41)
    for k in range(10):
        bx = FLX + rr.uniform(-2400, 2400)
        by0 = rr.uniform(-1500, 3500)
        y = (by0 - sp * 0.0 + fall_dist(t)) % 5200 - 1700
        O.draw_cloud(cr, bx, y, s=rr.uniform(2.0, 3.6), alpha=0.95)

def fall_speed(t):
    if t < T_CHUTE1: return 5200.0
    if t < T_CHUTE2: return 4800.0
    return 5200.0 * math.exp(-(t - T_CHUTE2) * 6) + 500

def fall_dist(t):
    d = 0.0; tt = CUT_FALL; dt = 1 / 60
    while tt < t: d += fall_speed(tt) * dt; tt += dt
    return d

def fall_rocket(cr, t):
    x = FLX + 15 * math.sin(t * 40) * (1 if t < T_CHUTE2 else 0.2)
    yb = 1500 + (40 * math.sin(math.pi * ramp(t, T_CHUTE2, T_CHUTE2 + 0.4)) if t >= T_CHUTE2 else 0)
    heat = 1.0 - ramp(t, T_CHUTE1 - 0.6, T_CHUTE2 + 0.3)
    ch = 0.0
    if t >= T_CHUTE1: ch = 0.0 + 0.04 * O.back_out(min(1.0, (t - T_CHUTE1) / 0.2), 2.0) if hasattr(O, "back_out") else 0.04
    if t >= T_CHUTE2: ch = 0.04 + 0.96 * (L.back_out(min(1.0, (t - T_CHUTE2) / 0.25), 1.6))
    draw_rocket_full(cr, t, x, yb, flame=0.0, tail=True, chute=ch, heat=heat)
    if heat > 0.05:   # streaks rising off the hot bottom
        for k in range(6):
            q = ((t * 3 + k / 6) % 1.0)
            O.draw_smoke_puff(cr, x - 300 + 120 * k, yb - 100 - 1800 * q, 120 + 80 * q, alpha=0.6 * (1 - q) * heat, dark=0.4)

# ================================================================ the backyard
YSKY = [(-99999, (0.48, 0.70, 0.95)), (-800, (0.60, 0.79, 0.97)), (400, (0.74, 0.87, 0.99))]
GRASS_C = (0.55, 0.78, 0.42)
def yard_world(cr, t):
    vx0, vy0, vx1, vy1 = O._visible(cr)
    for i, (y, c) in enumerate(YSKY):
        y1 = YSKY[i + 1][0] if i + 1 < len(YSKY) else FLOOR_Y - 400
        top = max(y, vy0 - 100); bot = min(y1, vy1 + 100)
        if bot > top: cr.rectangle(vx0 - 100, top, vx1 - vx0 + 200, bot - top + 1); cr.set_source_rgb(*c); cr.fill()
    cr.rectangle(vx0 - 100, FLOOR_Y - 400, vx1 - vx0 + 200, 400); cr.set_source_rgb(0.62, 0.82, 0.50); cr.fill()
    cr.rectangle(vx0 - 100, FLOOR_Y, vx1 - vx0 + 200, 4000); cr.set_source_rgb(*GRASS_C); cr.fill()
    O.draw_cloud(cr, YD - 900, 250, s=1.6); O.draw_cloud(cr, YD + 1600, 120, s=2.0); O.draw_cloud(cr, YD + 3600, 350, s=1.4)
    # a tree at the back
    sk_rect(cr, YD + 2700, FLOOR_Y - 1100, YD + 2860, FLOOR_Y - 330, 5, sid=55000, fill=(0.55, 0.38, 0.24))
    sk_circ(cr, YD + 2780, FLOOR_Y - 1350, 450, 6, sid=55001, fill=(0.40, 0.68, 0.33))
    O.draw_picket_fence(cr, YD - 6000, YD + 6000, yb=FLOOR_Y - 330, sid=55010)
    O.draw_house_front(cr, HOUSE_X, yb=FLOOR_Y, t=t, sid=55100)
    # the cat flap at the bottom of the back door
    fl = 0.0
    if T_FLAP <= t < T_FLAP + 0.8: fl = math.sin(math.pi * ramp(t, T_FLAP, T_FLAP + 0.8)) * math.cos((t - T_FLAP) * 14)
    sk_rect(cr, FLAP_X - 70, FLOOR_Y - 250, FLAP_X + 70, FLOOR_Y - 110, 4, sid=55200, fill=(0.55, 0.22, 0.20))
    cr.save(); cr.translate(FLAP_X, FLOOR_Y - 245); cr.scale(1, math.cos(fl * 1.2))
    sk_rect(cr, -60, 0, 60, 130, 3, sid=55201, fill=(0.75, 0.75, 0.80))
    cr.restore()
    sketch_line(cr, [(vx0 - 100, FLOOR_Y), (vx1 + 100, FLOOR_Y)], 6, sid=55300, amp=0.3)
    for k in range(40):
        gx = YD - 4000 + k * 210
        sketch_line(cr, [(gx, FLOOR_Y + 60 + (k * 37) % 90), (gx + 14, FLOOR_Y + 20 + (k * 37) % 90)], 4, sid=55310 + k % 7, amp=0.2,
                    color=(0.36, 0.60, 0.28))
    # the cat house (after the build)
    if t >= T_B1 - 0.35:
        draw_cat_house(cr, CH_X, t)
    # the rocket in the yard
    m = mode(t)
    if m == "yardw":
        u = ramp(t, CUT_YARDW, T_TOUCH)
        yb = lerp(FLOOR_Y - 2600, FLOOR_Y, u)
        draw_rocket_full(cr, t, ROCK_Y, yb, tail=True, chute=1.0 if t < T_TOUCH + 0.2 else 1.0 - 0.6 * ramp(t, T_TOUCH, T_TOUCH + 0.7))
    else:
        draw_rocket_full(cr, t, ROCK_Y, FLOOR_Y, tail=t < T_CORK, crew=False)
        if t < T_CORK + 2:
            pass
    # my helmet on the grass
    if t >= T_HTOSS1:
        helmet(cr, MYHELM_REST[0], MYHELM_REST[1], 175, sid=55400, collar=False)

def chute_on_ground(cr, t):
    if mode(t) == "yardw" and t >= T_TOUCH:
        q = ramp(t, T_TOUCH, T_TOUCH + 0.8)

# cat house geometry: platforms (dx, dy from base) where kittens can sit
CH_SPOTS = {"post_top": (-330, -1010), "roof": (40, -760), "ramp": (330, -330), "door_l": (-100, -150), "door_r": (180, -150),
            "plat": (-330, -620), "rocket": (180, -1130)}
def draw_cat_house(cr, x, t):
    wood, wood_d = (0.88, 0.70, 0.46), (0.70, 0.52, 0.32)
    rope = (0.88, 0.78, 0.58)
    yb = FLOOR_Y
    # scratching post (left), with platforms
    sk_rect(cr, x - 380, yb - 1000, x - 280, yb, 5, sid=56000, fill=rope)
    for k in range(14):
        sketch_line(cr, [(x - 380, yb - 40 - 70 * k), (x - 280, yb - 70 - 70 * k)], 3, sid=56001 + k % 5, alpha=0.5)
    sk_rect(cr, x - 500, yb - 1030, x - 160, yb - 990, 5, sid=56010, fill=(0.56, 0.50, 0.64))
    sk_rect(cr, x - 500, yb - 640, x - 160, yb - 600, 5, sid=56011, fill=(0.56, 0.50, 0.64))
    # the house body (two round doors)
    sk_rect(cr, x - 280, yb - 560, x + 340, yb, 6, sid=56020, fill=wood)
    for k in range(1, 6):
        sketch_line(cr, [(x - 280, yb - 560 + 93 * k), (x + 340, yb - 560 + 93 * k)], 3, sid=56021 + k, alpha=0.3)
    sk_poly(cr, [(x - 340, yb - 550), (x + 30, yb - 800), (x + 400, yb - 550)], 6, sid=56030, fill=(0.80, 0.34, 0.30))
    for dx in (-100, 180):
        cr.arc(x + dx, yb - 110, 95, math.pi, 2 * math.pi); cr.line_to(x + dx + 95, yb); cr.line_to(x + dx - 95, yb); cr.close_path()
        cr.set_source_rgb(0.15, 0.10, 0.08); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    # name plaques over the doors
    for i, (dx, name, t0, t1) in enumerate(((-100, "TATER", T_P1a, T_P1b), (180, "TOT", T_P2a, T_P2b))):
        sk_rect(cr, x + dx - 120, yb - 330, x + dx + 120, yb - 240, 4, sid=56040 + i, fill=(0.98, 0.96, 0.90))
        rv = ramp(t, t0, t1, "linear")
        if rv > 0:
            cr.save(); cr.rectangle(x + dx - 120, yb - 340, 240 * rv, 110); cr.clip()
            draw_text(cr, name, x + dx, yb - 285, 56 if len(name) > 3 else 64, color=(40, 90, 170))
            cr.restore()
    # ramp on the right up to the roof
    sk_poly(cr, [(x + 340, yb - 420), (x + 700, yb), (x + 640, yb), (x + 340, yb - 340)], 4, sid=56050, fill=wood_d)
    for k in range(5):
        sketch_line(cr, [(x + 380 + 60 * k, yb - 370 + 70 * k), (x + 410 + 60 * k, yb - 405 + 70 * k)], 4, sid=56051 + k)
    # tiny rocket on top
    sk_rect(cr, x + 130, yb - 1100, x + 230, yb - 870, 4, sid=56060, fill=(0.95, 0.95, 0.93))
    sk_poly(cr, [(x + 130, yb - 1100), (x + 180, yb - 1200), (x + 230, yb - 1100)], 4, sid=56061, fill=(0.80, 0.16, 0.14))
    sketch_line(cr, [(x + 180, yb - 870), (x + 180, yb - 760)], 6, sid=56062)
    sk_rect(cr, x + 105, yb - 1110, x + 255, yb - 1090, 3, sid=56063, fill=(0.56, 0.50, 0.64))
    # dangling toy mouse
    sw = 0.25 * math.sin(t * 2.3)
    ax, ay = x - 230, yb - 990
    mx, my = ax + 260 * math.sin(sw), ay + 260 * math.cos(sw)
    sketch_line(cr, [(ax, ay), (mx, my)], 3, sid=56070, amp=0.1)
    sk_ell(cr, mx, my + 25, 40, 26, 3, sid=56071, fill=(0.70, 0.70, 0.74))

def ch_pt(name):
    dx, dy = CH_SPOTS[name]; return CH_X + dx, FLOOR_Y + dy

# ================================================================ kittens in the yard
def alien_kitty_yard(t):
    """(x, yb, kind, face, look, s) of TATER in the yard, or None while he holds/carries it."""
    if t < T_KDOWN0: return None
    if t < T_KDOWN1:
        return None
    if t < T_CREEP0:
        x = YD + 380
        look = (-1.0, 0.0) if t >= T_BK1 - 0.3 else (0.5, -0.6)
        return x, FLOOR_Y, "sit", -1, look, 1.1
    if t < T_BUMP + 0.8:
        u = smooth(ramp(t, T_CREEP0, T_CREEP1))
        x = lerp(YD + 380, YD + 90, u)
        return x, FLOOR_Y, "walk" if t < T_CREEP1 else "sit", -1, (-1.0, 0.0), 1.1
    if t < T_PLAY0: return YD + 90, FLOOR_Y, "sit", -1, (-0.6, -0.2), 1.1
    return None

def black_kitten_yard(t):
    if t < T_BK0: return None
    if t < T_BK1:
        u = ramp(t, T_BK0, T_BK1, "linear")
        return lerp(FLAP_X + 60, YD - 400, u), FLOOR_Y, "walk", 1, (0.6, 0.0), 1.1
    if t < T_CREEP0: return YD - 400, FLOOR_Y, "sit", 1, (1.0, 0.0), 1.1
    if t < T_BUMP + 0.8:
        u = smooth(ramp(t, T_CREEP0, T_CREEP1))
        return lerp(YD - 400, YD - 130, u), FLOOR_Y, "walk" if t < T_CREEP1 else "sit", 1, (1.0, 0.0), 1.1
    if t < T_PLAY0: return YD - 130, FLOOR_Y, "sit", 1, (0.6, -0.2), 1.1
    return None

PLAY_B = [(T_PLAY0, ("ground", YD - 130)), (T_PLAY0 + 0.4, "post_top"), (T_PLAY0 + 1.1, "plat"), (T_PLAY1, "plat")]
PLAY_A = [(T_PLAY0, ("ground", YD + 90)), (T_PLAY0 + 0.3, "ramp"), (T_PLAY0 + 0.7, "roof"), (T_PLAY0 + 1.2, "rocket"), (T_PLAY1, "rocket")]
def play_pos(keys, t):
    def pt(k):
        if isinstance(k, tuple): return (k[1], FLOOR_Y)
        return ch_pt(k)
    for i in range(len(keys) - 1):
        t0, k0 = keys[i]; t1, k1 = keys[i + 1]
        if t0 <= t < t1:
            u = smooth(ramp(t, t0, min(t1, t0 + 0.4)))
            a, b = pt(k0), pt(k1)
            return lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 160 * math.sin(math.pi * u), u < 1
    a = pt(keys[-1][1]); return a[0], a[1], False

def draw_yard_kittens(cr, t):
    m = mode(t)
    if m not in ("yard",): return
    if T_PLAY0 <= t < CUT_HELM - FR:
        x, y, mv = play_pos(PLAY_B, t)
        O.draw_cat(cr, x, y, 1.0, t, kind="fall" if mv else "sit", col="black", look=(0.5, -0.4), blink=kblink(t), sid=57000)
        x, y, mv = play_pos(PLAY_A, t)
        O.draw_alien_kitty(cr, x, y, 1.0, t, kind="fall" if mv else "sit", look=(-0.5, -0.4), blink=kblink(t), sid=57100, glow=0.5 if mv else 0.0)
        return
    if t >= CUT_HELM - FR:
        return
    b = black_kitten_yard(t)
    if b:
        x, y, kind, face, look, s = b
        puff = 0.35 * smooth(ramp(t, T_STAND0, T_STAND0 + 0.3)) * (1 - smooth(ramp(t, T_STAND1 - 0.3, T_STAND1)))
        O.draw_cat(cr, x, y, s, t, kind=kind, col="black", face=face, look=look, blink=kblink(t) if t < T_STAND0 or t > T_STAND1 else 0.0,
                   phase=t * 10, sid=57000, puff=puff if kind != "sit" else 0.0, swish=1.0 + 2 * puff)
        if kind == "sit" and puff > 0.05:   # a puffed-up tail ring
            pass
    a = alien_kitty_yard(t)
    if a:
        x, y, kind, face, look, s = a
        fl = 0.0
        if T_STAND0 <= t < T_STAND1: fl = 0.5 + 0.5 * math.sin(t * 25)
        O.draw_alien_kitty(cr, x, y, s, t, kind=kind, face=face, look=look, blink=kblink(t) if t < T_STAND0 or t > T_STAND1 else 0.0,
                           phase=t * 10, sid=57100, glow=fl)
    if T_BOOP2 <= t < T_BOOP2 + 0.35:
        L.burst_lines(cr, YD - 20, FLOOR_Y - 190, (t - T_BOOP2) / 0.35, r0=20, r1=60, n=6, sid=57200)
    if T_BUMP <= t < T_PLAY0:
        for side in (-1, 1):
            L.motion_lines(cr, YD - 20 + side * 330, FLOOR_Y - 200, math.pi * (1 if side < 0 else 0), n=2, length=40, alpha=0.6,
                           sid=57210 + side, width=4)

def jerry_yard(cr, t):
    m = mode(t)
    if m not in ("yard",): return
    if t < T_CORK - FR: return
    face = -1
    st = jerry_st(look=(-1.0, 0.3), smile=0.5)
    lift = 0.0
    if t < T_CORK + 0.6:
        u = ramp(t, T_CORK, T_CORK + 0.6, "linear")
        X = lerp(ROCK_Y - 300, REX_Y, u); lift = 500 * 4 * u * (1 - u)
        st.update(look=(-1.0, -0.3), pupil=0.6, mouth=0.4, smile=0.2)
    else:
        X = REX_Y
    if T_LICK <= t < CUT_HELM:
        st.update(look=(-1.0, 0.5), mouth=0.5 if t < T_JAWAY else 0.0, smile=0.8, pupil=1.0)
        if t >= T_JAWAY: st.update(look=(1.0, -0.8), mouth=0.0, smile=0.6, lid=0.3)
    if t >= CUT_HELM: st.update(look=(-1.0, 0.6), smile=0.6)
    draw_jerry(cr, t, X, face, st, lift=lift, helmet_on=False)
    if T_LICK <= t < T_JAWAY:   # drool / tongue
        mx, my = O.trex_pt(X, st, face=face, which="mouth")
        k = ramp(t, T_LICK, T_LICK + 0.4)
        cr.move_to(mx + 10, my + 10); cr.line_to(mx + 10, my + 10 + 90 * k)
        cr.set_source_rgba(0.6, 0.85, 1.0, 0.9); cr.set_line_width(14); cr.stroke()

def jerry_helmet(cr, t):
    """Jerry's fishbowl helmet: flies off at the cork pop, bounces, rolls to rest on the lawn; the kittens sleep in it later."""
    m = mode(t)
    if m != "yard" or t < T_CORK: return
    if t < T_HFLY1:
        u = ramp(t, T_CORK, T_HFLY1, "linear")
        x = lerp(ROCK_Y - 500, HELM_REST[0] + 350, u); y = lerp(FLOOR_Y - 1500, HELM_REST[1], u) - 1200 * 4 * u * (1 - u)
    elif t < T_HROLL1:
        u = smooth(ramp(t, T_HFLY1, T_HROLL1))
        x = lerp(HELM_REST[0] + 350, HELM_REST[0], u); y = HELM_REST[1] - 120 * math.sin(math.pi * min(1, u * 2)) * (1 - u)
    else:
        x, y = HELM_REST
    if t >= CUT_HELM - FR:
        # the two kittens curled up inside
        bl = kblink(t)
        O.draw_cat(cr, x - 85, y + 240, 1.25, t, kind="loaf", col="black", look=(0.4, 0.2), blink=max(bl, 0.75), sid=57300)
        O.draw_alien_kitty(cr, x + 105, y + 245, 1.25, t, kind="loaf", look=(-0.4, 0.2), blink=max(bl, 0.75), sid=57400)
        for k in range(3):
            q = ((t - CUT_HELM) * 0.5 + k / 3) % 1.0
            draw_text(cr, "z", x + 160 + 40 * k, y - 220 - 200 * q, 50 + 20 * k, alpha=0.8 * (1 - q))
    helmet(cr, x, y, 300, sid=57500, collar=False)

# ================================================================ him: helmet / held things
def held_kitty(t):
    """'arms' | 'head' | None : where the adopted kitty is on him."""
    if CUT_HOLD - FR <= t < T_HOP0: return "arms"
    if T_HOP0 <= t < CUT_LAUNCH - FR: return "head"
    if CUT_YARD - FR <= t < T_KDOWN0: return "head"
    return None

def my_helmet_c(t, p):
    hx, hy = p["head"]
    base = (hx + 6, hy - 10)
    if t < T_HOFF0 or mode(t) != "yard": return base
    if t < T_HOFF1:
        u = smooth(ramp(t, T_HOFF0, T_HOFF1)); return (base[0], base[1] - 0 * u)
    if t < T_HTOSS1:
        u = ramp(t, T_HOFF1, T_HTOSS1, "linear")
        return lerp(base[0], MYHELM_REST[0], u), lerp(base[1], MYHELM_REST[1], u) - 500 * 4 * u * (1 - u)
    return None

def props_front(cr, t, p, ly):
    if ly != "front": return
    m = mode(t)
    if m == "depot":
        depot_front(cr, t, p)
    show = p.get("show", 1.0) >= 0.5
    if show and m in ("depot", "res", "yard"):
        hc = my_helmet_c(t, p)
        if hc is not None and not (m == "yard" and t >= T_HTOSS1):
            helmet(cr, hc[0], hc[1], 175, sid=33000)
        hk = held_kitty(t)
        if hk == "arms":
            hx = (p["lhand"][0] + p["rhand"][0]) / 2; hy = (p["lhand"][1] + p["rhand"][1]) / 2 + 40
            gl = 0.0
            if T_GLOW0 <= t < T_FALL1: gl = 1.0
            if t >= T_POINT: gl = 0.8 + 0.2 * math.sin(t * 9)
            look = (0.0, -0.6)
            if T_MUGLOOK <= t < T_FALL1 + 0.3: look = (1.0, 0.3)
            if t >= T_FALL1 + 0.3: look = (-0.3, -0.8)
            O.draw_alien_kitty(cr, hx, hy + 20, 1.05, t, kind="loaf", look=look, blink=kblink(t), sid=51000, glow=gl,
                               antenna_point=smooth(ramp(t, T_POINT, T_POINT + 0.4)))
        elif hk == "head":
            hc = my_helmet_c(t, p) or p["head"]
            u = smooth(ramp(t, T_HOP0, T_HOP1)) if t < T_HOP1 + 0.1 else 1.0
            if mode(t) == "yard": u = 1.0
            hx = (p["lhand"][0] + p["rhand"][0]) / 2; hy = (p["lhand"][1] + p["rhand"][1]) / 2 + 40
            tx, ty = hc[0], hc[1] - 175 + 12
            x, y = lerp(hx, tx, u), lerp(hy, ty, u) - 200 * math.sin(math.pi * u) * (u < 1)
            O.draw_alien_kitty(cr, x, y, 0.85, t, kind="loaf", look=(0.3, 0.3), blink=kblink(t), sid=51000)
        if m == "yard" and T_KDOWN0 <= t < T_KDOWN1:
            u = ramp(t, T_KDOWN0, T_KDOWN1, "linear")
            hc = my_helmet_c(t, p) or p["head"]
            x = lerp(hc[0], YD + 380, u); y = lerp(hc[1] - 163, FLOOR_Y, u) - 200 * math.sin(math.pi * u)
            O.draw_alien_kitty(cr, x, y, 0.9, t, kind="fall", look=(0.3, 0.6), sid=51000)
    if m == "res" and T_BOOP <= t < T_BOOP + 0.3:
        L.burst_lines(cr, RES - 120, FLOOR_Y - 1010, (t - T_BOOP) / 0.3, r0=30, r1=80, n=6, sid=58000)
    if m == "yard":
        draw_yard_kittens(cr, t)
        jerry_helmet(cr, t)
        jerry_yard(cr, t)
        if T_HAM <= t < T_B1 + 0.3:
            ham(cr, t, p)
        if T_B0 <= t < T_B1:
            O.draw_build_cloud(cr, CH_X - 60, FLOOR_Y - 480, t, T_B0, T_B1 - T_B0, r=560)
        if T_CORK <= t < T_CORK + 0.5:
            q = ramp(t, T_CORK, T_CORK + 0.5)
            for j in range(5):
                O.draw_smoke_puff(cr, ROCK_Y - 300 - 150 * j, FLOOR_Y - 800 + 80 * j, 140 + 100 * q, alpha=0.7 * (1 - q), dark=0.1)
            draw_text(cr, "POP!", ROCK_Y - 700, FLOOR_Y - 1350, 160, alpha=1 - q, color=(200, 40, 40))
        if show and T_STAND0 + 0.3 <= t < T_STAND1:          # sweat drop
            hx, hy = p["head"]
            q = ((t - T_STAND0) * 1.2) % 1.0
            sk_ell(cr, hx + 140, hy - 60 + 100 * q, 16, 24, 3, sid=58010, fill=(0.6, 0.85, 1.0))
    if m == "yardw":
        if t >= T_TOUCH:
            q = ramp(t, T_TOUCH, T_TOUCH + 0.8)
            for j in range(8):
                O.draw_smoke_puff(cr, ROCK_Y - 900 + 250 * j, FLOOR_Y - 80 - 120 * q, 200 + 150 * q, alpha=0.8 * (1 - q), dark=0.1)
    if m == "launch":
        draw_launch_smoke(cr, t)

def draw_launch_smoke(cr, t):
    if t < T_IGN: return
    u = t - T_IGN
    for k in range(14):
        side = -1 if k % 2 else 1
        spread = min(1.0, u / 1.4)
        x = ROCK_R + side * (200 + 160 * (k // 2) * spread * 2.0)
        y = FLOOR_Y - 60 - 90 * ((k * 37) % 5) * spread
        r = (160 + 70 * ((k * 13) % 4)) * (0.4 + 0.9 * spread)
        O.draw_smoke_puff(cr, x + 30 * math.sin(t * 2 + k), y, r, alpha=0.95)

HAM_SW = []          # swing times (taps)
_t = T_B0 + 0.1; _g = 0.42
while _t < T_B1 - 0.15:
    HAM_SW.append(_t); _t += _g; _g = max(0.16, _g * 0.88)
def ham_phase(t):
    """0 = up, 1 = down (tap)."""
    for s in HAM_SW:
        if s - 0.12 <= t < s + 0.1:
            return 1.0 - abs(t - s) / 0.12 if t < s else 1.0 - (t - s) / 0.1
    return 0.0

def ham(cr, t, p):
    hx, hy = p["rhand"]
    if t < POP_HAM: return
    ang = -0.4 + 1.6 * ham_phase(t) if T_B0 <= t < T_B1 else 0.2
    O.draw_hammer(cr, hx, hy, s=1.0, ang=ang)

def ham_hook(t, p):
    if T_B0 <= t < T_B1:
        ph = ham_phase(t)
        p["rhand"] = (p["hip"][0] - 160 - 60 * ph, p["hip"][1] - 260 + 220 * ph)
        p["relb"] = (p["hip"][0] - 40, p["hip"][1] - 230)
        p["rhand_t"] = "grip"
    return p

# ================================================================ hide him where he isn't
def hook_main(t, p):
    m = mode(t)
    if m in ("form", "sky", "launch", "space", "fall", "yardw", "paint"):
        p["show"] = 0.0
    if m == "res" and CUT_WIDE - FR <= t < CUT_LAUNCH - FR:
        pass
    return ham_hook(t, p)

# ================================================================ scene
deadpan_pull = E35.deadpan_pull
S = M.Scene(start_body="stand", start_face="deadpan", x0=HB - 540)
S.auto_blinks = True
S.floor = False
CARD_TEXT = ("Adopt an alien kitty, fly home so it can go live with your other kitty and make them a little house with stuff to "
             "climb and name them")
S.card("bloody_reckless_1995", CARD_TEXT, "1", t0=0.3)
NOCARD = [False]
_card_ov = S.overlays[-1]
S.overlays[-1] = lambda cr, t: None if NOCARD[0] else _card_ov(cr, t)
CAM_A = cam(HB + 450, 0.46, fs=1670)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.hook(hook_main)

# ---------------------------------------------------------------- A: depot
S.read_card(T_READ, react="deadpan", lines=2)
S.set(T_TURN, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.3)
S.run_to(T_RUN, HB + 2600 - 540, dur=T_RUN1 - T_RUN)
S.camera(T_RUN, *cam(HB + 2300, 0.40, fs=1690), T_RUN1 - T_RUN)
S.sfx(T_RUN + 0.1, "whoosh", 0.05, dur=0.5)
for k in range(5): S.sfx(T_RUN + 0.2 + 0.32 * k, "thud", 0.04)
S.sfx(T_RUN + 0.6, "wind", 0.07, dur=1.4)

# ---------------------------------------------------------------- B: the rescue
CAM_R = cam(RES - 250, 0.45, fs=1670)
S.cut(CUT_RES - FR, cam=CAM_R, x=RES - 1100 - 540)
S.set(CUT_RES - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.3, run=1.0)
S.x = RES - 1100 - 540
S.run_to(CUT_RES, RES - 540, dur=T_SKID - CUT_RES)
S.sfx(T_SKID - 0.1, "skid", 0.06, dur=0.4)
S.set(T_SKID + 0.1, "stand", "deadpan", dur=0.3, turn=0.0, look=(-0.6, 0.2), lid=0.35)
S.sfx(T_SWARM, snd("mew_alien.wav"), 0.10); S.sfx(T_SWARM + 0.25, snd("mew_alien.wav"), 0.07); S.sfx(T_SWARM + 0.5, snd("mew_hi.wav"), 0.06)
S.sfx(T_SWARM + 0.8, snd("mew_alien.wav"), 0.06)
S.set(T_FLOAT0 + 0.2, "stand", "deadpan", dur=0.4, look=(-0.3, -0.9), lid=0.3)
S.sfx(T_BOOP, "boop", 0.10); S.blink(T_BOOP + 0.05)
S.set(T_BOOP + 0.4, "stand", "deadpan", dur=0.4, look=(0.0, 0.0), lid=0.4)
S.set(T_LOOKBOX, "stand", "deadpan", dur=0.3, look=(1.0, 0.4), lid=0.35)
S.set(T_LOOKBOX + 0.25, "stand", "deadpan", dur=0.35, turn=0.4, look=(1.0, 0.4), lid=0.35)
CAM_B = cam(RES + 230, 0.78, fs=1600)
S.cut(CUT_BOX - FR, cam=CAM_B)
S.camera(CUT_BOX + 0.1, *cam(RES + 260, 0.86, fs=1590), T_SMILE1 - CUT_BOX + 0.6, "linear")
S.sfx(T_PEEK0 + 0.1, snd("mew.wav"), 0.06)
S.set(T_KBL1 + 0.1, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.5), lid=0.3)
S.set(T_HBL, "stand", "neutral", dur=0.4, turn=0.4, look=(1.0, 0.5), lid=1.0, smile=0.0)
S.set(T_HBL + 0.6, "stand", "neutral", dur=0.4, turn=0.4, look=(1.0, 0.5), lid=0.25, smile=0.1)
S.set(T_SMILE1, "stand", "neutral", dur=0.6, turn=0.3, look=(1.0, 0.5), lid=0.2, smile=0.45)
S.sfx(T_KBL2 + 0.3, snd("purr.wav"), 0.05)

# form insert
S.cut(CUT_FORM - FR, cam=(FORM_X, 800, 1.05))
NOCARD_RANGES = [(CUT_FORM - FR, CUT_HOLD - FR), (CUT_SKY - FR, CUT_BACK - FR), (CUT_PAINT - FR, CUT_JERRY - FR)]
S.sfx(T_W0, "scribble", 0.07, dur=T_W1 - T_W0)
S.sfx(T_STAMP, "thud", 0.14); S.shake(T_STAMP, 0.25, 10)

# holding it; the mug
CAM_H = cam(RES + 380, 0.56, fs=1650)
S.cut(CUT_HOLD - FR, cam=CAM_H, x=RES - 540)
S.set(CUT_HOLD - FR, "cradle", "neutral", dur=0.0, look=(0.3, 0.7), lid=0.25, smile=0.35, tilt=0.06)
S.set(T_MUGLOOK + 0.35, "cradle", "deadpan", dur=0.3, turn=0.3, look=(1.0, 0.3), lid=0.3)
S.sfx(T_GLOW0, snd("glow.wav"), 0.05)
S.sfx(T_SLIDE0, "slide_up", 0.02, dur=0.6)
S.sfx(T_FALL1, "clack", 0.08); S.sfx(T_FALL1 + 0.05, "thud", 0.05)
S.set(T_FALL1 + 0.1, "cradle", "deadpan", dur=0.25, turn=0.3, look=(0.6, 0.9), lid=0.3)
S.set(T_HLOOKUS, "cradle", "deadpan", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.sfx(T_POINT, snd("glow.wav"), 0.06); S.sfx(T_POINT + 0.2, snd("mew_alien.wav"), 0.07)
S.set(T_POINT + 0.3, "cradle", "deadpan", dur=0.35, turn=0.1, look=(0.5, -1.0), lid=0.2)
# the sky insert
S.cut(CUT_SKY - FR, cam=(SKYX, 1000, 1.0))
S.camera(CUT_SKY, SKYX + 80, 900, 1.12, CUT_BACK - CUT_SKY, "linear")
S.sfx(CUT_SKY + 0.2, "twinkle", 0.05)
# back: it hops on his helmet, he pulls a rocket
S.cut(CUT_BACK - FR, cam=CAM_H)
S.set(CUT_BACK - FR, "cradle", "deadpan", dur=0.0, look=(0.6, -1.0), lid=0.2)
S.set(T_HOP0 - 0.05, "stand", "deadpan", dur=0.25, look=(0.2, -0.9), lid=0.3)
S.sfx(T_HOP1, "pat", 0.06)
S.set(T_HOP1 + 0.05, "stand", "deadpan", dur=0.25, look=(0.0, 0.0), lid=0.4)
S.x = RES - 540
deadpan_pull(S, T_PULL, "rocket", lambda cr, x, y, s, t, p: None, (RES + 800, FLOOR_Y - 250))
S.camera(T_PULL, *cam(RES + 300, 0.52, fs=1660), 1.6)
S.sfx(POP_ROCK + 0.05, "kaboom", 0.08, dur=0.8); S.sfx(POP_ROCK + 0.08, "thud", 0.1)
S.cut(CUT_WIDE - FR, cam=cam(RES + 200, 0.19, fs=1760))
S.set(CUT_WIDE, "stand", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.8), lid=0.25)
S.set(CUT_WIDE + 0.7, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.sfx(T_JPEEK + 0.2, "squeak", 0.04)

# ---------------------------------------------------------------- C: launch -> space -> fall
S.cut(CUT_LAUNCH - FR, cam=cam(ROCK_R - 350, 0.36, fs=1720))
for tb in T_BEEPS: S.sfx(tb, snd("beep.wav"), 0.06)
S.sfx(T_IGN, "kaboom", 0.25, dur=2.6); S.shake(T_IGN, 1.5, 12)
S.camera(T_LIFT, ROCK_R - 350, FLOOR_Y - 3000, 0.36, CUT_SPACE - T_LIFT, "inn")
S.sfx(T_LIFT + 0.3, "whoosh", 0.08, dur=1.2)
S.cut(CUT_SPACE - FR, cam=(SPX - 200, 1000, 0.25))
S.camera(CUT_SPACE + 0.1, SPX + 100, 700, 0.27, CUT_FALL - CUT_SPACE - 0.1, "linear")
S.sfx(CUT_SPACE + 0.3, "twinkle", 0.03)
S.cut(CUT_FALL - FR, cam=(FLX, 650, 0.42))
S.sfx(CUT_FALL, "wind", 0.10, dur=T_CHUTE2 - CUT_FALL)
S.shake(CUT_FALL, T_CHUTE2 - CUT_FALL, 8)
hb = CUT_FALL + 0.2; gap = 0.55
while hb < T_CHUTE1:
    S.sfx(hb, "thud", 0.06); S.sfx(hb + 0.12, "thud", 0.04); hb += gap; gap = max(0.28, gap * 0.9)
S.sfx(T_CHUTE1, "pop", 0.05)
S.sfx(T_CHUTE2, "poof", 0.20); S.sfx(T_CHUTE2, "thud", 0.12)
S.camera(T_CHUTE2, FLX, 350, 0.30, 0.5)
S.cut(CUT_YARDW - FR, cam=cam(YD + 300, 0.20, fs=1760))
S.sfx(T_TOUCH, "thud", 0.20); S.shake(T_TOUCH, 0.4, 12); S.sfx(T_TOUCH, "kaboom", 0.06, dur=0.8)

# ---------------------------------------------------------------- D: the backyard
CAM_Y = cam(YD + 800, 0.44, fs=1680)
S.cut(CUT_YARD - FR, cam=CAM_Y, x=YD - 540)
S.x = YD - 540
S.set(CUT_YARD - FR, "stand", "deadpan", dur=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(T_KDOWN1, "pat", 0.05)
S.set(T_KDOWN0 + 0.1, "stand", "deadpan", dur=0.3, look=(0.8, 0.6), lid=0.35)
S.sfx(T_CORK, snd("cork.wav"), 0.14); S.shake(T_CORK, 0.25, 8)
S.set(T_CORK + 0.15, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, -0.4), lid=0.1)
S.sfx(T_HFLY1, "bonk", 0.06); S.sfx(T_CORK + 0.6, "thud", 0.10)
S.set(T_HOFF0 - 0.3, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.set(T_HOFF0, "to_head", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35)
S.set(T_HOFF0 + 0.3, "lift_up", "deadpan", dur=0.25, look=(0.0, -0.5), lid=0.35)
S.set(T_HOFF1, "stand", "deadpan", dur=0.3, look=(0.6, 0.2), lid=0.35)
S.sfx(T_HTOSS1, "bonk", 0.05)
S.set(T_BREATH, "stand", "neutral", dur=0.5, look=(0.0, -0.3), lid=0.6, smile=0.15, stretch=0.06)
S.set(T_BREATH + 0.55, "stand", "deadpan", dur=0.3, look=(0.0, 0.0), lid=0.35)
S.sfx(T_FLAP, "clack", 0.05); S.sfx(T_FLAP + 0.15, "clack", 0.03)
S.camera(T_FLAP - 0.1, *cam(YD - 300, 0.40, fs=1690), 0.8)
S.sfx(T_FLAP + 0.4, snd("mew.wav"), 0.06)
S.set(T_FLAP + 0.15, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.5), lid=0.3)
S.sfx(T_BK1 - 0.1, snd("mew_alien.wav"), 0.05)
# standoff
S.camera(T_STAND0, *cam(YD, 0.66, fs=1630), T_STAND1 - T_STAND0, "linear")
hb = T_STAND0 + 0.1; gap = 0.5
while hb < T_STAND1 - 0.1:
    S.sfx(hb, "thud", 0.05); S.sfx(hb + 0.12, "thud", 0.03); hb += gap; gap = max(0.32, gap * 0.92)
S.set(T_STAND0 + 0.2, "stand", "deadpan", dur=0.25, turn=0.0, look=(-0.8, 0.8), lid=0.2, sweat=0.0)
S.set(T_STAND0 + 0.6, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.8, 0.8), lid=0.2)
S.set(T_STAND0 + 1.0, "stand", "deadpan", dur=0.25, turn=0.0, look=(-0.8, 0.8), lid=0.2)
S.set(T_STAND0 + 1.35, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.8, 0.8), lid=0.15)
S.set(T_CREEP0, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.9), lid=0.15)
S.sfx(T_BOOP2, "boop", 0.08)
S.sfx(T_BUMP, snd("purr.wav"), 0.07)
S.set(T_EXHALE, "stand", "neutral", dur=0.6, look=(0.0, 0.6), lid=0.3, smile=0.5)
S.set(T_EXHALE + 0.6, "stand", "neutral", dur=0.4, look=(0.0, 0.0), lid=0.3, smile=0.4)
# the hammer + build
S.camera(T_HAM, *cam(YD - 250, 0.44, fs=1680), 1.0)
S.set(T_HAM - 0.1, "stand", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, 0.3), lid=0.35)
deadpan_pull(S, T_HAM + 0.1, "hammer", lambda cr, x, y, s, t, p: None, (0, 0), held=True)
POP_HAM = T_HAM + 0.1 + 2.1
S.set(POP_HAM + 0.2, "hold_ham", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.2), lid=0.35)
S.set(T_B0, "stand", "determined", dur=0.25, turn=-0.6, look=(-1.0, 0.3), lid=0.3)
for s_ in HAM_SW: S.sfx(s_, "clack", 0.04)
S.sfx(T_B0, "rummage", 0.04, dur=T_B1 - T_B0)
S.sfx(T_B1 - 0.1, "poof", 0.10); S.sfx(T_B1, "twinkle", 0.05)
S.set(T_B1 + 0.1, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.3), lid=0.3)
S.camera(T_B1 - 0.3, *cam(YD - 420, 0.40, fs=1690), 0.6)
for k, tt_ in enumerate((T_PLAY0 + 0.3, T_PLAY0 + 0.75, T_PLAY0 + 1.2)): S.sfx(tt_, "pat", 0.04)
S.sfx(T_PLAY0 + 0.5, snd("mew_hi.wav"), 0.05); S.sfx(T_PLAY0 + 1.1, snd("mew_alien.wav"), 0.05)
S.set(T_PLAY0 + 0.5, "stand", "neutral", dur=0.4, turn=-0.6, look=(-1.0, -0.8), lid=0.3, smile=0.25)
# the paint insert
S.cut(CUT_PAINT - FR, cam=(CH_X + 40, FLOOR_Y - 290, 1.6))
S.sfx(T_P1a, "scribble", 0.06, dur=T_P1b - T_P1a); S.sfx(T_P2a, "scribble", 0.06, dur=T_P2b - T_P2a)
# Jerry's lips
S.cut(CUT_JERRY - FR, cam=cam(YD + 700, 0.40, fs=1690))
S.set(CUT_JERRY - FR, "stand", "deadpan", dur=0.0, turn=-0.3, look=(-1.0, 0.0), lid=0.35)
S.sfx(T_LICK + 0.1, "slurp", 0.04, dur=0.6)
S.set(T_STAREJ, "stand", "dead_stare", dur=0.35, turn=0.5, look=(1.0, -0.6), lid=0.3)
S.sfx(T_JAWAY + 0.1, "whoosh", 0.03, dur=0.3)
# the kittens in the helmet
S.cut(CUT_HELM - FR, cam=cam(YD + 420, 0.56, fs=1650))
S.set(CUT_HELM - FR, "stand", "deadpan", dur=0.0, turn=-0.4, look=(-1.0, -0.4), lid=0.3)
S.set(T_HLOOK1, "stand", "deadpan", dur=0.35, turn=0.3, look=(0.9, 0.7), lid=0.3)
S.set(T_HLOOK2, "stand", "deadpan", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.set(T_SMILE2, "stand", "neutral", dur=0.6, look=(0.0, 0.0), lid=0.25, smile=0.55)
S.sfx(CUT_HELM + 0.3, snd("purr.wav"), 0.05)

# ---------------------------------------------------------------- the ask (backyard) + donation page
ASKX = YD
S.cut(CUT_ASK - FR, cam=cam(ASKX + 120, 0.52, fs=1655), x=ASKX - 540)
S.set(CUT_ASK - FR, "stand", "neutral", dur=0.0, look=(0.0, 0.0), smile=0.4, lid=0.3)
S.x = ASKX - 540
DONATE = ["TO HELP SAVE", "REAL CATS,", "PLEASE DONATE", "TO THE CAT HOUSE", "ON THE KINGS AT", "CATHOUSEON", "THEKINGS.COM"]
ASKL = ["TELL ME", "WHAT TO DO", "NEXT IN THE", "COMMENTS"]
NOW = [0.0]
_orig_front = L.sign_front
F_DON = _orig_front(" ".join(DONATE), lines=DONATE)
F_ASK = _orig_front(" ".join(ASKL), lines=ASKL)
def _front(cr, w, h): (F_ASK if NOW[0] >= T_PAGE + 0.18 else F_DON)(cr, w, h)
L.sign_front = lambda *a, **k: _front
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD + 2.9, push=False, keep=dict(smile=0.35))
L.sign_front = _orig_front
S.sfx(T_PAGE, "flip", 0.07)
S.camera(T_ASK + 6.9, ASKX + 60, FLOOR_Y - 740, 0.95, 0.7)
S.camera(T_PAGE + 0.35, *cam(ASKX + 80, 0.58, fs=1645), 0.5)
def page_flip(cr, t, p, ly):
    if ly != "front" or not (T_PAGE <= t < T_PAGE + 0.36): return
    u = (t - T_PAGE) / 0.36
    cx, cy = ASKX, 1120 - 16
    top = cy - 280 + 26
    if u < 0.5:
        L.sketch_rect(cr, cx - 205, top, cx + 205, top + (560 - 60) * (1 - 2 * u), 4, sid=58900, fill=(1, 1, 1))
    else:
        L.sketch_rect(cr, cx - 205, top - 160 * (u - 0.5) * 2, cx + 205, top, 4, sid=58901, fill=(0.95, 0.95, 0.93))
S.prop(page_flip)
S.sfx(T_ASK + 7.4, snd("purr.wav"), 0.03)
S.blink(6.0, 13.6, 20.8, 33.8, 38.3, 44.0, 49.6, 54.9)
S.camkeys.sort(key=lambda k: k[0])

# ---------------------------------------------------------------- draw
def world(cr, t):
    NOW[0] = t
    NOCARD[0] = any(a <= t < b for a, b in NOCARD_RANGES)
    m = mode(t)
    if m == "depot": depot_world(cr, t)
    elif m in ("res", "launch"): res_world(cr, t)
    elif m == "form": form_insert(cr, t)
    elif m == "sky": sky_insert(cr, t)
    elif m == "space": space_world(cr, t); space_rocket(cr, t)
    elif m == "fall": fall_world(cr, t); fall_rocket(cr, t)
    elif m in ("yardw", "yard", "paint"): yard_world(cr, t)
    if m == "paint":
        # his mitten with a brush painting the names
        if T_P1a - 0.15 <= t < T_P2b + 0.2:
            if t < T_P1b + 0.1: dx, rv = -100, ramp(t, T_P1a, T_P1b, "linear")
            else: dx, rv = 180, ramp(t, T_P2a, T_P2b, "linear")
            bx = CH_X + dx - 120 + 240 * rv + 10 * math.sin(t * 30); by = FLOOR_Y - 285 + 8 * math.sin(t * 21)
            sketch_line(cr, [(bx, by), (bx + 60, by + 140)], 12, sid=58950, color=(0.55, 0.36, 0.22))
            sk_rect(cr, bx - 12, by - 30, bx + 12, by + 5, 3, sid=58951, fill=(0.25, 0.45, 0.75))
            L.draw_hand(cr, (bx + 70, by + 160), (bx + 200, by + 400), "mitt", 1, sid=58952)
S.background(world)
S.prop(props_front)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day041.mp4")

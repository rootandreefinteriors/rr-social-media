"""Day 62: TikTok @parrothaircut: "He gets kidnapped by the Secret Service for building a matrix." See BEATS.md.
IN THE MATRIX (day 61): he reads the card; a payphone rings on his right; he runs to it and picks up -> he comes out of a
payphone in a NIGHT PARKING LOT. A helicopter spotlight; a black SUV skids in; agents (suits, shades, earpieces - they look
exactly like the matrix agents) keep coming out of it; a second SUV; they close in; hands up; TOP SECRET folder; dogpile.
CUT: the back seat between two huge agents. CUT: SUBLEVEL 99 interrogation room: lamp, EXHIBIT folder, stare-off he wins;
the agent slaps STORE: a giant crate drops over him. CUT: THE WAREHOUSE - endless identical crates. He pops out; the
deja-vu cat pops out of a crate, then out of another one. The ask, in the warehouse.
"""
import sys, os, math, random
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import cairo
from ltcd import ramp, lerp, FLOOR_Y
from ink import smooth, sketch_line, draw_text

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep061_episode", os.path.join(HERE, "..", "ep061", "episode.py"))
E61 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E61)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
cam = E61.cam
MX = E61.MX                             # where day 61 left him (body centre)
TF61 = E61.T_END
GRN = E61.GRN
SUIT = E61.SUIT
INKC = (0.07, 0.07, 0.09)

# ================================================================ places
KX = 640000000.0                        # lot / car / room / warehouse: his spot (body centre)
PH_M = MX + 640                          # the matrix payphone (centre)
PH_L = KX - 330                          # the lot payphone pole

# ================================================================ timeline
T_READ = 0.3
RING0 = 2.0; T_TURN = 2.15; RUN0 = 2.35; RUN_D = 0.75; GRAB = 3.25; T_FLASH = 3.4
CUT_LOT = 3.6
HANGUP = 4.1; T_LOOKL = 4.7; T_LOOKR = 5.1
SPOT = 5.5; T_LOOKUP = 5.75
SUV1 = 6.3; SUV_D = 0.65
DOOR = 7.2; T_LOOKAG = 7.45; T_US1 = 7.95
CLOWN0 = 8.5; CLOWN1 = 10.4
SUV2 = 10.6
STEP0 = 11.6; STEP_G = 0.42
HANDS = 12.95
FOLDER = 13.8; T_LEAN = 14.25; T_NOD = 14.6
PILE = 15.25; PILE_D = 1.4
CUT_CAR = 16.65
C_LOOKL = 17.15; C_LOOKR = 17.65; C_US = 18.1; REACH = 18.55; SNAPH = 18.75; HAND_DN = 19.25
CUT_ROOM = 20.05
LAMP = 20.3; SLAM = 21.3; T_LOOKDN = 21.6; T_UPAG = 22.4; T_SHRUG = 22.75
LEAN0 = 23.7; LEAN1 = 26.6
CRACK = 26.85; BUTTON = 27.35; DROP = 27.55; LAND = 27.85
STAMP = 28.75; SINK0 = 29.35; SINK1 = 30.1
CUT_WH = 30.15
KNOCK1 = 30.6; KNOCK2 = 31.15
PULL0 = 31.5; PULL1 = 34.3
LIDPOP = 34.55; T_RISE = 34.6; W_LOOKL = 35.35; W_LOOKR = 35.85; W_US = 36.35
CUT_OUT = 36.75
CAT_A = 37.25; CAT_GL = 38.35; CAT_B = 38.45; CAT_IN = 39.75
T_US9 = 40.35
T_ASK = 41.0; ASK_HOLD = 12.6
T_END = T_ASK + 6.9 + ASK_HOLD

def in_matrix(t): return t < CUT_LOT - FR
def in_lot(t): return CUT_LOT - FR <= t < CUT_CAR - FR
def in_car(t): return CUT_CAR - FR <= t < CUT_ROOM - FR
def in_room(t): return CUT_ROOM - FR <= t < CUT_WH - FR
def in_wh(t): return t >= CUT_WH - FR

# ================================================================ colours
NIGHT = ((0.05, 0.07, 0.15), (0.13, 0.16, 0.28), (0.30, 0.34, 0.48))
ASPH = (0.36, 0.37, 0.41); ASPH_L = (0.92, 0.88, 0.55)
SUVC = (0.07, 0.07, 0.09); GLASS = (0.16, 0.20, 0.26)
CONC = (0.56, 0.57, 0.58); CONC_D = (0.44, 0.45, 0.47); CONC_F = (0.36, 0.37, 0.39)
WOODC = (0.74, 0.58, 0.36); WOODD = (0.56, 0.42, 0.25)
MANILA = (0.93, 0.83, 0.58)
REDB = (0.86, 0.16, 0.14)

# ================================================================ helpers
def agent(cr, x, yb, s, t, face=-1, lean=0.0, arm=0.0, run=0.0, phase=0.0, sid=0, alpha=1.0, glitch=0.0):
    """E61 agent; face=-1 looks left (the drawing's own way), +1 mirrored to look right. lean rotates round the feet."""
    cr.save(); cr.translate(x, yb); cr.rotate(lean * face)
    if face > 0: cr.scale(-1, 1)
    E61.draw_agent(cr, 0, 0, s, t, run, phase, arm, alpha=alpha, sid=sid, glitch=glitch)
    cr.restore()

def draw_payphone(cr, x, yb, t, glow=0.0, ring=False, receiver=True, sid=0):
    """a payphone box on a pole; (x, yb) = pole foot."""
    col = (0.62, 0.64, 0.68)
    sketch_line(cr, [(x, yb), (x, yb - 900)], 16, sid=sid, amp=0.2, color=(0.30, 0.31, 0.34))
    dx = 0.0
    if ring: dx = 6 * math.sin(t * 70)
    cr.save(); cr.translate(dx, 0)
    sk_rect(cr, x - 120, yb - 1300, x + 120, yb - 880, 6, sid=sid + 1, fill=col)
    sk_rect(cr, x - 80, yb - 1250, x + 80, yb - 1120, 4, sid=sid + 2, fill=(0.86, 0.88, 0.90))
    for r in range(3):
        for c in range(3):
            sk_rect(cr, x - 55 + c * 40, yb - 1090 + r * 40, x - 25 + c * 40, yb - 1062 + r * 40, 2, sid=sid + 3 + r * 3 + c,
                    fill=(0.85, 0.86, 0.88))
    # hook + receiver
    sk_rect(cr, x + 85, yb - 1220, x + 112, yb - 1050, 3, sid=sid + 14, fill=(0.25, 0.25, 0.28))
    if receiver:
        draw_receiver(cr, x + 98, yb - 1135, 0.0, sid=sid + 15)
    cr.restore()
    if glow > 0:
        cr.save(); cr.rectangle(x - 150, yb - 1330, 300, 480); cr.set_source_rgba(*GRN, 0.35 * glow); cr.set_line_width(14); cr.stroke(); cr.restore()
    if ring:
        for k in range(2):
            ph = (t * 3 + k * 0.5) % 1.0
            for d in (-1, 1):
                cr.save(); cr.translate(x + d * (140 + 80 * ph), yb - 1150)
                cr.arc(0, 0, 40 + 50 * ph, -0.6 if d > 0 else math.pi - 0.6, 0.6 if d > 0 else math.pi + 0.6)
                cr.set_source_rgba(*(GRN if glow > 0 else (0.95, 0.95, 0.95)), 0.8 * (1 - ph)); cr.set_line_width(7); cr.stroke(); cr.restore()

def draw_receiver(cr, x, y, ang, sid=0):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    sk_rect(cr, -14, -70, 14, 70, 4, sid=sid, fill=(0.22, 0.22, 0.25))
    sk_ell(cr, 0, -78, 24, 16, 4, sid=sid + 1, fill=(0.22, 0.22, 0.25))
    sk_ell(cr, 0, 78, 24, 16, 4, sid=sid + 2, fill=(0.22, 0.22, 0.25))
    cr.restore()

def draw_suv(cr, x, yb, s=1.0, face=-1, door=0.0, sid=0):
    """a big black SUV, side view, nose toward `face`; (x, yb) = centre between the wheels on the ground."""
    cr.save(); cr.translate(x, yb); cr.scale(s * (-face), s)      # drawn nose-right, flipped for face=-1
    sk_rect(cr, -400, -330, 420, -90, 6, sid=sid, fill=SUVC)
    sk_poly(cr, [(-400, -330), (-380, -560), (220, -560), (330, -330)], 6, sid=sid + 1, fill=SUVC)
    # windows (tinted)
    sk_poly(cr, [(-360, -350), (-345, -530), (-110, -530), (-110, -350)], 4, sid=sid + 2, fill=GLASS)
    sk_poly(cr, [(-90, -350), (-90, -530), (200, -530), (295, -350)], 4, sid=sid + 3, fill=GLASS)
    # lights, grille, mirror
    sk_rect(cr, 395, -300, 425, -255, 3, sid=sid + 4, fill=(1.0, 0.95, 0.7))
    sk_rect(cr, -410, -300, -390, -250, 3, sid=sid + 5, fill=(0.9, 0.15, 0.15))
    sketch_line(cr, [(-400, -200), (420, -200)], 3, sid=sid + 6, color=(0.25, 0.25, 0.28))
    for wx in (-250, 260):
        sk_circ(cr, wx, -80, 90, 6, sid=sid + 7 + (wx > 0), fill=(0.05, 0.05, 0.06))
        sk_circ(cr, wx, -80, 40, 4, sid=sid + 9 + (wx > 0), fill=(0.55, 0.56, 0.6))
    if door > 0:
        # the rear door swung open toward us (a dark gap + the door slab)
        sk_poly(cr, [(-120, -530), (-120, -110), (-330, -110), (-345, -530)], 4, sid=sid + 11, fill=(0.02, 0.02, 0.03))
        w = 230 * door
        sk_poly(cr, [(-120, -540), (-120 + w * 0.35, -560), (-120 + w * 0.35, -90), (-120, -100)], 5, sid=sid + 12, fill=SUVC)
    cr.restore()

def draw_folder(cr, x, y, s=1.0, ang=0.0, kind="secret", sid=0):
    """a manila folder held up / lying; (x, y) = centre."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    sk_rect(cr, -170, -125, 170, 125, 5, sid=sid, fill=MANILA)
    if kind == "secret":
        cr.save(); cr.translate(0, -70); cr.rotate(-0.08)
        sk_rect(cr, -150, -30, 150, 30, 4, sid=sid + 1, fill=(0.98, 0.92, 0.88), color=REDB)
        draw_text(cr, "TOP SECRET", 0, 0, 40, color=(200, 30, 30)); cr.restore()
        # a photo of him in green code
        sk_rect(cr, -70, -25, 70, 110, 4, sid=sid + 2, fill=(0.02, 0.08, 0.04))
        for k in range(5):
            cr.move_to(-58 + k * 28, -15); cr.line_to(-58 + k * 28, 100); cr.set_source_rgba(*GRN, 0.4); cr.set_line_width(5); cr.stroke()
        cr.arc(0, 25, 24, 0, 2 * math.pi); cr.set_source_rgb(0.98, 0.98, 0.98); cr.fill()
        cr.move_to(0, 49); cr.line_to(0, 95); cr.move_to(0, 60); cr.line_to(-22, 85); cr.move_to(0, 60); cr.line_to(22, 85)
        cr.set_source_rgb(0.98, 0.98, 0.98); cr.set_line_width(6); cr.stroke()
        cr.move_to(0, 2); cr.curve_to(-10, -14, 12, -18, 4, -4); cr.set_line_width(5); cr.stroke()
    cr.restore()

def draw_exhibits(cr, x, y, sid=0):
    """two photos on the table, seen from the side as flat cards propped by the agent's hand... drawn as a standing folder."""
    sk_rect(cr, x - 300, y - 230, x + 300, y, 5, sid=sid, fill=MANILA)
    for k, (lab, xx) in enumerate((("EXHIBIT A", x - 150), ("EXHIBIT B", x + 150))):
        sk_rect(cr, xx - 120, y - 210, xx + 120, y - 40, 4, sid=sid + 1 + k, fill=(0.02, 0.08, 0.04) if k == 0 else (0.95, 0.95, 0.95))
        if k == 0:
            for j in range(6):
                cr.move_to(xx - 100 + j * 40, y - 200); cr.line_to(xx - 100 + j * 40, y - 50)
                cr.set_source_rgba(*GRN, 0.7); cr.set_line_width(6); cr.stroke()
        else:
            O.draw_cat(cr, xx, y - 52, s=0.5, t=0.0, kind="sit", col="black", face=1, sid=sid + 10)
        draw_text(cr, lab, xx, y - 18, 30, color=(40, 30, 20))

def draw_crate(cr, x, yb, t=0.0, lid=0.0, label=True, w=300, h=760, sid=0, ang=0.0):
    """a big wooden crate; (x, yb) = bottom centre. lid: 0 on .. 1 popped off and tilted away."""
    cr.save(); cr.translate(x, yb); cr.rotate(ang)
    sk_rect(cr, -w, -h, w, 0, 7, sid=sid, fill=WOODC)
    for k in range(1, 5):
        y = -h * k / 5
        sketch_line(cr, [(-w, y), (w, y)], 3, sid=sid + 1 + k, amp=0.3, color=WOODD)
    sketch_line(cr, [(-w + 20, -20), (w - 20, -h + 20)], 9, sid=sid + 7, amp=0.3, color=WOODD)
    for d in (-1, 1):
        sk_rect(cr, d * w - (40 if d > 0 else 0), -h, d * w + (0 if d > 0 else 40), 0, 4, sid=sid + 8 + (d > 0), fill=WOODD)
    if label:
        cr.save(); cr.translate(0, -h * 0.58); cr.rotate(-0.05)
        sk_rect(cr, -210, -55, 210, 55, 4, sid=sid + 11, fill=(0.95, 0.86, 0.62), color=REDB)
        draw_text(cr, "TOP SECRET", 0, -2, 58, color=(190, 35, 30))
        cr.restore()
        draw_text(cr, "DO NOT OPEN", 0, -h * 0.28, 46, color=(70, 45, 25))
        draw_text(cr, "9906753", 0, -h * 0.15, 34, color=(70, 45, 25))
    cr.restore()
    # the lid (a plank on top)
    if lid < 1.0:
        u = lid
        cr.save(); cr.translate(x + 280 * u * ((sid % 2) * 2 - 1 if False else 1), yb - h - 600 * u + 1400 * u * u); cr.rotate(ang + 2.0 * u)
        sk_rect(cr, -w - 15, -32, w + 15, 0, 5, sid=sid + 12, fill=WOODD)
        cr.restore()

def lid_on_floor(cr, x, yb, sid=0):
    cr.save(); cr.translate(x, yb); cr.rotate(0.04)
    sk_rect(cr, -315, -32, 315, 0, 5, sid=sid, fill=WOODD); cr.restore()

# ================================================================ THE MATRIX (opening)
def matrix_bg(cr, t):
    E61.matrix_world(cr, TF61 + t)
    ring = RING0 <= t < GRAB
    draw_payphone(cr, PH_M, FLOOR_Y, t, glow=1.0, ring=ring, receiver=t < GRAB, sid=62010)

# ================================================================ THE LOT
def lot_bg(cr, t):
    vx0, vx1 = KX - 9000, KX + 9000
    for (y0, y1, col) in ((FLOOR_Y - 12000, FLOOR_Y - 1500, NIGHT[0]), (FLOOR_Y - 1500, FLOOR_Y - 800, NIGHT[1]), (FLOOR_Y - 800, FLOOR_Y, NIGHT[2])):
        cr.rectangle(vx0, y0, vx1 - vx0, y1 - y0 + 1); cr.set_source_rgb(*col); cr.fill()
    rr = random.Random(62)
    for k in range(70):
        sx = KX + rr.uniform(-4000, 4000); sy = FLOOR_Y - rr.uniform(1000, 3600)
        cr.arc(sx, sy, rr.uniform(3, 6), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.9, 0.7); cr.fill()
    # a low dark warehouse block far back with one lit window
    sk_rect(cr, KX - 3000, FLOOR_Y - 700, KX + 3200, FLOOR_Y - 220, 5, sid=62101, fill=(0.10, 0.12, 0.18))
    sk_rect(cr, KX + 1500, FLOOR_Y - 560, KX + 1640, FLOOR_Y - 440, 3, sid=62102, fill=(0.95, 0.85, 0.5))
    # asphalt + lines
    cr.rectangle(vx0, FLOOR_Y - 220, vx1 - vx0, 6000); cr.set_source_rgb(*ASPH); cr.fill()
    for k in range(-12, 13):
        x = KX + k * 520
        cr.move_to(x - 40, FLOOR_Y - 200); cr.line_to(x + 160, FLOOR_Y + 500)
        cr.set_source_rgba(*ASPH_L, 0.55); cr.set_line_width(12); cr.stroke()
    sketch_line(cr, [(vx0, FLOOR_Y - 220), (vx1, FLOOR_Y - 220)], 5, sid=62103, amp=0.3)
    # a street lamp
    lx = KX + 1500
    cr.save(); cr.translate(lx - 200, FLOOR_Y); cr.scale(1.0, 0.22)
    cr.arc(0, 0, 700, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.85, 0.45, 0.12); cr.fill(); cr.restore()
    sketch_line(cr, [(lx, FLOOR_Y - 230), (lx, FLOOR_Y - 1700), (lx - 220, FLOOR_Y - 1760)], 14, sid=62104, amp=0.3, color=(0.25, 0.26, 0.3))
    sk_ell(cr, lx - 230, FLOOR_Y - 1740, 70, 26, 4, sid=62105, fill=(1.0, 0.88, 0.5))
    draw_payphone(cr, PH_L, FLOOR_Y - 60, t, receiver=t >= HANGUP, sid=62110)

# ---------------------------------------------------------------- SUVs + agents in the lot
def suv1_x(t):
    if t < SUV1: return KX + 4200
    u = ramp(t, SUV1, SUV1 + SUV_D, "out")
    return lerp(KX + 4200, KX + 860, u)

def suv2_x(t):
    if t < SUV2: return KX - 4600
    return lerp(KX - 4600, KX - 1200, ramp(t, SUV2, SUV2 + SUV_D, "out"))

SUV1_Y = FLOOR_Y + 40
SUV2_Y = FLOOR_Y - 150; SUV2_S = 0.78
DOOR1_X = KX + 860 + 230          # where agents step out (suv faces left: rear door is on the right half)
DOOR2_X = KX - 1200 - 230

def _mk_lot_agents():
    rr = random.Random(162)
    A = []
    # agent 0: the folder agent, first out
    A.append(dict(src=1, t=DOOR, x=KX + 720, d=0.05))
    times1 = [CLOWN0 + 0.0, CLOWN0 + 0.45, CLOWN0 + 0.8, CLOWN0 + 1.08, CLOWN0 + 1.3, CLOWN0 + 1.48, CLOWN0 + 1.62, CLOWN0 + 1.74]
    slots1 = [(KX + 700, 0.35), (KX + 1000, 0.55), (KX + 1300, 0.30), (KX + 1600, 0.6), (KX + 1900, 0.4), (KX + 1150, 0.85),
              (KX + 2200, 0.75), (KX + 1550, 0.95)]
    for tt, (x, d) in zip(times1, slots1): A.append(dict(src=1, t=tt, x=x, d=d))
    times2 = [SUV2 + SUV_D + 0.05 + 0.14 * k for k in range(6)]
    slots2 = [(KX - 520, 0.2), (KX - 820, 0.45), (KX - 1150, 0.7), (KX - 650, 0.75), (KX - 1500, 0.4), (KX - 1850, 0.85)]
    for tt, (x, d) in zip(times2, slots2): A.append(dict(src=2, t=tt, x=x, d=d))
    return A
LOT_AGENTS = _mk_lot_agents()

def lot_agent_state(a, t):
    d = a["d"]; s = 0.95 - 0.40 * d; yb = FLOOR_Y - 300 * d
    face = -1 if a["src"] == 1 else 1
    sx = DOOR1_X if a["src"] == 1 else DOOR2_X
    u = ramp(t, a["t"], a["t"] + 0.45, "out")
    x = lerp(sx, a["x"], u)
    run = 1.0 if u < 0.98 else 0.0
    phase = (t - a["t"]) * 16
    # three steps in, in unison
    k = 0.0
    for i in range(3):
        k += ramp(t, STEP0 + i * STEP_G, STEP0 + i * STEP_G + 0.22, "smooth")
    x = lerp(x, KX, 0.09 * k)
    if 0.01 < (k % 1.0) < 0.99: run = max(run, 0.6); phase = k * math.pi * 2
    arm = 0.0
    if a is LOT_AGENTS[0] and t >= FOLDER - 0.3:
        arm = smooth(ramp(t, FOLDER - 0.3, FOLDER))
    # the dogpile: everyone near dives in
    if t >= PILE - 0.15:
        uu = ramp(t, PILE - 0.15, PILE + 0.12, "inn")
        x = lerp(x, KX + (x - KX) * 0.15, uu)
    return x, yb, s, face, run, phase, arm

def draw_lot_agents(cr, t, layer):
    for a in sorted(LOT_AGENTS, key=lambda a: -a["d"]):
        if t < a["t"]: continue
        x, yb, s, face, run, phase, arm = lot_agent_state(a, t)
        near = a["d"] < 0.5
        if t >= PILE + 0.05 and abs(x - KX) < 700: continue        # inside the cloud
        if (layer == "back") != (a["d"] >= 0.25): continue
        al = min(1.0, (t - a["t"]) / 0.1)
        agent(cr, x, yb, s, t, face=face, arm=arm, run=run, phase=phase, sid=62200 + LOT_AGENTS.index(a) * 20, alpha=al)
        if a is LOT_AGENTS[0] and FOLDER - 0.3 <= t < PILE:
            hx = x - 200 * s * arm; hy = yb - lerp(390, 800, arm) * s
            draw_folder(cr, hx - 80, hy + 40, s=lerp(0.4, 1.25, arm), ang=-0.08, sid=62180)

def spot(cr, t):
    """the helicopter spotlight from above (world space, over everything in the lot)."""
    if not (SPOT <= t < CUT_CAR - FR): return
    on = 1.0 if t >= SPOT + 0.04 else 0.0
    wob = 18 * math.sin(t * 1.7)
    cx = KX + wob
    cr.save()
    cr.move_to(cx - 90, FLOOR_Y - 6000); cr.line_to(cx + 90, FLOOR_Y - 6000); cr.line_to(cx + 420, FLOOR_Y + 20); cr.line_to(cx - 420, FLOOR_Y + 20)
    cr.close_path(); cr.set_source_rgba(1.0, 1.0, 0.92, 0.14 * on); cr.fill()
    cr.translate(cx, FLOOR_Y + 20); cr.scale(1.0, 0.16)
    cr.arc(0, 0, 440, 0, 2 * math.pi); cr.set_source_rgba(1.0, 1.0, 0.9, 0.22 * on); cr.fill()
    cr.restore()

def dogpile(cr, t):
    if not (PILE <= t < CUT_CAR + 0.1): return
    u = t - PILE
    g = min(1.0, u / 0.15)
    x, y = KX, FLOOR_Y - 420
    rr = random.Random(int(t * 15))
    for k in range(11):
        a = k / 11 * 2 * math.pi + t * 4
        bx, by = x + math.cos(a) * 330 * g, y + math.sin(a) * 260 * g
        sk_circ(cr, bx + 14 * math.sin(t * 17 + k), by + 10 * math.cos(t * 13 + k), (170 + 30 * math.sin(k * 2.3 + t * 9)) * g, 6,
                sid=62300 + k, fill=(0.80, 0.80, 0.82))
    sk_circ(cr, x, y, 260 * g, 6, sid=62320, fill=(0.80, 0.80, 0.82))
    # bits of agents flicking out: a black sleeve + white mitten, shades, a shoe; and once, HIS hand
    for k in range(4):
        ph = (t * 2.2 + k * 0.27) % 1.0
        a = k * 1.9 + int(t * 2.2 + k * 0.27) * 2.3
        px, py = x + math.cos(a) * (300 + 120 * ph), y + math.sin(a) * (220 + 90 * ph) - 60
        if k == 0:
            cr.save(); cr.translate(px, py); cr.rotate(a)
            sketch_line(cr, [(0, 0), (120, 0)], 26, sid=62330, amp=0.2, color=SUIT); sk_circ(cr, 140, 0, 22, 4, sid=62331, fill=(0.98, 0.98, 0.98)); cr.restore()
        elif k == 1:
            cr.save(); cr.translate(px, py); cr.rotate(a * 0.3)
            for gx in (-34, 34):
                cr.rectangle(gx - 28, -16, 56, 32); cr.set_source_rgb(0.04, 0.04, 0.05); cr.fill()
            cr.move_to(-6, -6); cr.line_to(6, -6); cr.set_line_width(6); cr.stroke(); cr.restore()
        elif k == 2:
            sk_ell(cr, px, py, 42, 18, 3, rot=a, sid=62332, fill=(0.05, 0.05, 0.06))
        else:
            L.draw_impact(cr, px, py, ph, r=44, sid=7) if hasattr(L, "draw_impact") else O.draw_impact(cr, px, py, ph, r=44, sid=7)
    # his hand pokes out of the top, once, a flat little wave
    if 0.55 <= u < 1.05:
        q = math.sin(math.pi * ramp(u, 0.55, 1.05, "linear"))
        hx, hy = x + 40, y - 330 - 140 * q
        sketch_line(cr, [(x + 40, y - 300), (hx, hy)], 9, sid=62340, amp=0.2)
        L.draw_hand(cr, (hx, hy), (x + 40, y - 300), "open", 1, sid=62341)
    if u < 0.4: L.burst_lines(cr, x, y, u / 0.4, r0=330, r1=560, n=12, sid=19)

# ================================================================ THE CAR
def car_bg(cr, t):
    cr.rectangle(KX - 6000, FLOOR_Y - 8000, 12000, 12000); cr.set_source_rgb(0.10, 0.10, 0.12); cr.fill()
    # the rear window behind them: night road, lights streaking past
    x0, x1, y0, y1 = KX - 1000, KX + 1000, FLOOR_Y - 1420, FLOOR_Y - 900
    sk_rect(cr, x0, y0, x1, y1, 7, sid=62400, fill=(0.05, 0.07, 0.14))
    cr.save(); cr.rectangle(x0 + 6, y0 + 6, x1 - x0 - 12, y1 - y0 - 12); cr.clip()
    for k in range(8):
        ph = ((t - CUT_CAR) * 0.9 + k / 8) % 1.0
        lx = x1 + 300 - (x1 - x0 + 900) * ph
        cr.move_to(lx, y0 + 140); cr.line_to(lx + 260, y0 + 140)
        cr.set_source_rgba(1.0, 0.78, 0.35, 0.9); cr.set_line_width(22); cr.stroke()
        lx2 = x1 + 300 - (x1 - x0 + 900) * ((ph * 1.6 + 0.3) % 1.0)
        cr.move_to(lx2, y1 - 120); cr.line_to(lx2 + 120, y1 - 120)
        cr.set_source_rgba(0.95, 0.95, 1.0, 0.5); cr.set_line_width(10); cr.stroke()
    cr.restore()
    # the back seat
    sk_rect(cr, KX - 1300, FLOOR_Y - 640, KX + 1300, FLOOR_Y + 600, 7, sid=62401, fill=(0.20, 0.20, 0.23))
    for k in (-1, 0, 1):
        sketch_line(cr, [(KX + k * 430, FLOOR_Y - 620), (KX + k * 430, FLOOR_Y - 300)], 4, sid=62402 + k, color=(0.12, 0.12, 0.14))

def car_agent_face(t, side):
    """side -1 = the left agent. Starts looking away from him, snaps to him when he reaches."""
    if t < SNAPH: return side          # looking outward
    return -side

def draw_car_agents(cr, t):
    for side in (-1, 1):
        x = KX + side * 400
        f = car_agent_face(t, side)
        agent(cr, x, FLOOR_Y + 300, 1.22, t, face=f, sid=62420 + (side > 0) * 30)

def car_front(cr, t):
    # the front seats' backs: hide everything below the chest
    sk_poly(cr, [(KX - 1500, FLOOR_Y - 400), (KX - 160, FLOOR_Y - 440), (KX - 120, FLOOR_Y + 900), (KX - 1500, FLOOR_Y + 900)], 7,
            sid=62440, fill=(0.14, 0.14, 0.16))
    sk_poly(cr, [(KX + 1500, FLOOR_Y - 400), (KX + 160, FLOOR_Y - 440), (KX + 120, FLOOR_Y + 900), (KX + 1500, FLOOR_Y + 900)], 7,
            sid=62441, fill=(0.14, 0.14, 0.16))
    sk_rect(cr, KX - 170, FLOOR_Y - 400, KX + 170, FLOOR_Y + 900, 6, sid=62442, fill=(0.12, 0.12, 0.14))

# ================================================================ THE ROOM (SUBLEVEL 99)
AG_X0 = KX + 980
TABLE_X0, TABLE_X1, TABLE_Y = KX + 260, KX + 800, FLOOR_Y - 420
LAMP_X, LAMP_Y = KX + 360, FLOOR_Y - 1180
BTN_X, BTN_Y = KX + 1420, FLOOR_Y - 820
MIR = (KX - 620, FLOOR_Y - 1700, KX + 160, FLOOR_Y - 1080)

def lamp_angle(t):
    if t < LAMP: return 0.0
    u = t - LAMP
    return 0.26 * smooth(min(1.0, u / 0.35)) + 0.08 * math.sin(u * 4.5) * math.exp(-u * 0.8)

def room_bg(cr, t):
    cr.rectangle(KX - 6000, FLOOR_Y - 8000, 12000, 8000); cr.set_source_rgb(*CONC); cr.fill()
    for k in range(-12, 13):            # concrete block lines
        cr.move_to(KX + k * 320, FLOOR_Y - 8000); cr.line_to(KX + k * 320, FLOOR_Y)
    cr.set_source_rgba(*CONC_D, 0.5); cr.set_line_width(4); cr.stroke()
    for j in range(25):
        cr.move_to(KX - 6000, FLOOR_Y - j * 160); cr.line_to(KX + 6000, FLOOR_Y - j * 160)
    cr.set_source_rgba(*CONC_D, 0.5); cr.set_line_width(4); cr.stroke()
    cr.rectangle(KX - 6000, FLOOR_Y, 12000, 3000); cr.set_source_rgb(*CONC_F); cr.fill()
    sketch_line(cr, [(KX - 6000, FLOOR_Y), (KX + 6000, FLOOR_Y)], 7, sid=62501, amp=0.4)
    # sign
    sk_rect(cr, KX + 560, FLOOR_Y - 1660, KX + 1160, FLOOR_Y - 1480, 5, sid=62502, fill=(0.95, 0.80, 0.20))
    draw_text(cr, "SUBLEVEL 99", KX + 860, FLOOR_Y - 1570, 56, color=(30, 30, 30))
    # the one-way mirror + shades glinting behind it
    x0, y0, x1, y1 = MIR
    sk_rect(cr, x0, y0, x1, y1, 8, sid=62503, fill=(0.12, 0.14, 0.17))
    cr.move_to(x0 + 60, y1 - 40); cr.line_to(x0 + 260, y0 + 40); cr.set_source_rgba(1, 1, 1, 0.10); cr.set_line_width(40); cr.stroke()
    n = 0
    if t >= LEAN0 + 0.6: n = 1
    if t >= LEAN0 + 1.5: n = 3
    if t >= LEAN0 + 2.2: n = 8
    if t >= DROP + 0.8: n = 8
    SPOTS = [(0.5, 0.45), (0.25, 0.35), (0.75, 0.55), (0.15, 0.7), (0.4, 0.75), (0.62, 0.28), (0.85, 0.25), (0.88, 0.75)]
    for k in range(n):
        u, v = SPOTS[k]
        gx, gy = lerp(x0 + 60, x1 - 60, u), lerp(y0 + 60, y1 - 60, v)
        for dx in (-26, 26):
            cr.rectangle(gx + dx - 20, gy - 12, 40, 24); cr.set_source_rgba(0.02, 0.02, 0.03, 0.95); cr.fill()
            if (int(t * 3 + k) % 4) == 0:
                cr.move_to(gx + dx - 12, gy - 6); cr.line_to(gx + dx, gy - 6); cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(4); cr.stroke()
    # the red button on the wall
    sk_rect(cr, BTN_X - 110, BTN_Y - 140, BTN_X + 110, BTN_Y + 140, 6, sid=62504, fill=(0.70, 0.71, 0.73))
    press = 1.0 if BUTTON <= t < BUTTON + 0.25 else 0.0
    sk_circ(cr, BTN_X, BTN_Y - 20, 70 - 10 * press, 6, sid=62505, fill=REDB)
    draw_text(cr, "STORE", BTN_X, BTN_Y + 95, 40, color=(30, 30, 30))
    # the chair (behind him)
    if t < LAND:
        sk_rect(cr, KX - 170, FLOOR_Y - 380, KX + 140, FLOOR_Y - 345, 5, sid=62506, fill=(0.42, 0.43, 0.46))
        for d in (-1, 1): sketch_line(cr, [(KX + d * 130, FLOOR_Y - 345), (KX + d * 150, FLOOR_Y)], 9, sid=62507 + (d > 0), color=(0.30, 0.30, 0.33))
        sk_rect(cr, KX - 190, FLOOR_Y - 900, KX - 150, FLOOR_Y - 360, 5, sid=62509, fill=(0.42, 0.43, 0.46))
    # the hanging lamp
    ang = lamp_angle(t)
    cr.save(); cr.translate(LAMP_X, LAMP_Y - 900); cr.rotate(ang)
    sketch_line(cr, [(0, -3000), (0, 900)], 5, sid=62510, amp=0.1)
    cr.translate(0, 900)
    # light cone
    cr.move_to(-90, 40); cr.line_to(90, 40); cr.line_to(520, 1300); cr.line_to(-520, 1300); cr.close_path()
    cr.set_source_rgba(1.0, 0.97, 0.75, 0.16); cr.fill()
    sk_poly(cr, [(-40, 0), (40, 0), (110, 60), (-110, 60)], 5, sid=62511, fill=(0.25, 0.27, 0.25))
    sk_ell(cr, 0, 62, 60, 14, 3, sid=62512, fill=(1.0, 0.97, 0.75))
    cr.restore()

def room_agent_state(t):
    """(x, lean, arm, sweat 0..1)"""
    x = AG_X0; lean = 0.0; arm = 0.0
    if SLAM - 0.35 <= t < SLAM + 0.4:
        arm = smooth(ramp(t, SLAM - 0.35, SLAM - 0.1)) * (1 - ramp(t, SLAM + 0.05, SLAM + 0.4))
    if LEAN0 <= t < CRACK + 0.3:
        lean = 0.28 * smooth(ramp(t, LEAN0, LEAN1)) * (1 - ramp(t, CRACK, CRACK + 0.3))
    if t >= CRACK:
        x = lerp(AG_X0, BTN_X - 140, ramp(t, CRACK, BUTTON - 0.1, "smooth"))
    if BUTTON - 0.3 <= t < BUTTON + 0.6:
        arm = smooth(ramp(t, BUTTON - 0.3, BUTTON - 0.05)) * (1 - ramp(t, BUTTON + 0.3, BUTTON + 0.6))
    sweat = ramp(t, LEAN0 + 0.8, LEAN1)
    return x, lean, arm, sweat

def draw_room_agent(cr, t):
    x, lean, arm, sweat = room_agent_state(t)
    face = -1 if t < CRACK + 0.1 or t >= BUTTON + 0.7 else 1
    run = 1.0 if (CRACK + 0.05 <= t < BUTTON - 0.15) else 0.0
    if face > 0 and BUTTON - 0.3 <= t < BUTTON + 0.6: face = 1
    agent(cr, x, FLOOR_Y, 0.95, t, face=face, lean=lean, arm=arm, run=run, phase=t * 14, sid=62600)
    # sweat drops flying off his head
    if sweat > 0.02 and t < BUTTON + 0.8:
        hx = x + math.sin(lean * face) * 845 * 0.95
        hy = FLOOR_Y - math.cos(lean * face) * 845 * 0.95
        nd = int(1 + 5 * sweat)
        for k in range(nd):
            ph = (t * (1.2 + sweat) + k / nd) % 1.0
            dx = (110 + 120 * ph) * (1 if k % 2 else -1); dy = -60 - 80 * ph + 260 * ph * ph
            cr.save(); cr.translate(hx + dx, hy + dy)
            cr.move_to(0, -22); cr.curve_to(14, -2, 12, 14, 0, 14); cr.curve_to(-12, 14, -14, -2, 0, -22)
            cr.set_source_rgba(0.55, 0.80, 1.0, 1 - ph); cr.fill_preserve(); cr.set_source_rgba(0.1, 0.1, 0.15, 1 - ph); cr.set_line_width(3); cr.stroke()
            cr.restore()

def draw_table(cr, t):
    """the metal table, side view (front layer)."""
    sk_rect(cr, TABLE_X0, TABLE_Y, TABLE_X1, TABLE_Y + 40, 6, sid=62520, fill=(0.62, 0.64, 0.68))
    for xx in (TABLE_X0 + 40, TABLE_X1 - 40):
        sketch_line(cr, [(xx, TABLE_Y + 40), (xx, FLOOR_Y)], 12, sid=62521 + (xx > KX + 500), color=(0.35, 0.36, 0.4))
    if t >= SLAM:
        draw_exhibits(cr, (TABLE_X0 + TABLE_X1) / 2, TABLE_Y, sid=62530)

def crate_y_room(t):
    if t < DROP: return None
    if t < LAND:
        u = ramp(t, DROP, LAND, "inn")
        return lerp(FLOOR_Y - 2600, FLOOR_Y, u)
    if t < SINK0: return FLOOR_Y
    return FLOOR_Y + 1600 * ramp(t, SINK0, SINK1, "inn")

def room_front(cr, t):
    draw_table(cr, t)
    y = crate_y_room(t)
    if y is not None:
        cr.save()
        if t >= SINK0:
            cr.rectangle(KX - 3000, FLOOR_Y - 5000, 6000, 5000); cr.clip()
        draw_crate(cr, KX - 20, y, t, lid=0.0, label=t >= STAMP, sid=62700)
        cr.restore()
        if t >= SINK0:     # the hatch in the floor
            cr.save(); cr.translate(KX - 20, FLOOR_Y + 10); cr.scale(1.0, 0.08)
            cr.rectangle(-330, -60, 660, 120); cr.set_source_rgb(0.05, 0.05, 0.06); cr.fill(); cr.restore()
        if LAND <= t < LAND + 1.4:
            u = (t - LAND) / 1.4
            for k in range(6):
                d = -1 if k % 2 else 1
                O.draw_smoke_puff(cr, KX + d * (320 + 420 * u + 60 * k), FLOOR_Y - 60 - 30 * k * u, 70 + 90 * u, alpha=0.8 * (1 - u))
        if STAMP - 0.15 <= t < STAMP + 0.35:      # the stamp coming down
            q = 1 - ramp(t, STAMP - 0.15, STAMP, "inn") + ramp(t, STAMP + 0.1, STAMP + 0.35)
            O.draw_stamp(cr, KX + 10, FLOOR_Y - 760 * 0.58 - 40 - 200 * q, s=2.0)
    if t < LAND:
        pass

# ================================================================ THE WAREHOUSE
WH_CRATES = []
def _mk_wh():
    rr = random.Random(9)
    out = []
    # depth rows of identical crate stacks, far to near
    for row in range(7, 0, -1):
        s = 1.0 / (1 + row * 0.55)
        yb = FLOOR_Y - 900 * (1 - s) * 1.25
        for i in range(-60, 61):
            x = KX + i * 700 * s * 1.05 + (row % 2) * 300 * s
            nh = 2 + (rr.random() < 0.5) + (rr.random() < 0.2)
            for j in range(nh):
                out.append((row, x, yb - j * 790 * s, s))
    return out
WH_CRATES = _mk_wh()

def wh_bg(cr, t):
    cr.rectangle(KX - 30000, FLOOR_Y - 30000, 60000, 30000); cr.set_source_rgb(0.30, 0.27, 0.24); cr.fill()
    cr.rectangle(KX - 30000, FLOOR_Y - 400, 60000, 30400); cr.set_source_rgb(0.52, 0.49, 0.45); cr.fill()
    # ceiling lamps rows
    for row in range(5, 0, -1):
        s = 1.0 / (1 + row * 0.55)
        for i in range(-30, 31):
            x = KX + i * 1500 * s
            y = FLOOR_Y - 3800 * s - 900 * (1 - s)
            cr.arc(x, y, 60 * s, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.9, 0.6, 0.85); cr.fill()
    vis_x0 = KX - 9000; vis_x1 = KX + 9000
    for row, x, yb, s in WH_CRATES:
        if x < vis_x0 or x > vis_x1: continue
        shade = 0.45 + 0.55 * s
        cr.save(); cr.translate(x, yb); cr.scale(s, s)
        col = tuple(c * shade + 0.30 * (1 - shade) for c in WOODC)
        cr.rectangle(-300, -760, 600, 760); cr.set_source_rgb(*col); cr.fill()
        cr.rectangle(-300, -760, 600, 760); cr.set_source_rgba(0.1, 0.07, 0.04, 0.9); cr.set_line_width(10); cr.stroke()
        cr.move_to(-280, -20); cr.line_to(280, -740); cr.set_line_width(12); cr.stroke()
        cr.restore()
    sketch_line(cr, [(KX - 30000, FLOOR_Y), (KX + 30000, FLOOR_Y)], 6, sid=62801, amp=0.3)
    # haze toward the far rows
    cr.rectangle(KX - 30000, FLOOR_Y - 30000, 60000, 30000)
    cr.set_source_rgba(0.85, 0.78, 0.62, 0.06); cr.fill()

# neighbour crates (the cats live in them)
NB_L = KX - 760; NB_R = KX + 760

def cat_peek(t, which):
    """0..1 how far the cat is up out of the crate."""
    if which == "L":
        if t < CAT_A: return 0.0
        return ramp(t, CAT_A, CAT_A + 0.35, "out") * (1 - ramp(t, CAT_IN, CAT_IN + 0.25, "inn"))
    if t < CAT_B: return 0.0
    return ramp(t, CAT_B, CAT_B + 0.3, "out") * (1 - ramp(t, CAT_IN, CAT_IN + 0.25, "inn"))

def draw_nb_crate(cr, t, x, which, sid):
    q = cat_peek(t, which)
    top = FLOOR_Y - 760
    if q > 0.01:
        cr.save(); cr.rectangle(x - 400, top - 1000, 800, 1000); cr.clip()
        gl = 0.0
        if which == "R": gl = 1.0 - ramp(t, CAT_B, CAT_B + 0.3, "linear")
        look = (1.0, 0.3) if which == "L" else (-1.0, 0.3)
        if t >= CAT_A + 0.6 and which == "L": look = (0.0, 0.0) if t < CAT_GL else (1.0, 0.0)
        if gl > 0.01:
            for k, dx in enumerate((-40, 30, 0)):
                O.draw_cat(cr, x + dx * gl, top + 250 - 330 * q, s=1.15, t=t, kind="sit", col="black", face=1, look=look, sid=sid + 50,
                           alpha=0.45 if k < 2 else 1.0)
        else:
            O.draw_cat(cr, x, top + 250 - 330 * q, s=1.15, t=t, kind="sit", col="black", face=1, look=look, sid=sid + 50)
        cr.restore()
    lid = 0.0
    draw_crate(cr, x, FLOOR_Y, t, lid=1.0, label=True, sid=sid)
    # lid tilted up on one side while the cat peeks
    cr.save(); cr.translate(x - 300, top); cr.rotate(-0.5 * q)
    sk_rect(cr, -15, -32, 615, 0, 5, sid=sid + 12, fill=WOODD); cr.restore()

def my_crate(cr, t, layer):
    """his crate in the warehouse: front layer while he's inside, back layer once he's out."""
    if not in_wh(t): return
    want = "front" if t < CUT_OUT - FR else "back"
    if layer != want: return
    jig = 0.0
    for tk in (KNOCK1, KNOCK2):
        if tk <= t < tk + 0.25: jig = 0.03 * math.sin((t - tk) * 60) * (1 - (t - tk) / 0.25)
    lid = 0.0 if t < LIDPOP else min(1.0, (t - LIDPOP) / 0.45)
    cx = KX - 20 if t < CUT_OUT - FR else KX - 20
    draw_crate(cr, cx, FLOOR_Y, t, lid=lid if lid < 1.0 else 1.0, label=True, sid=62700, ang=jig)
    if t >= LIDPOP + 0.45:
        lid_on_floor(cr, KX + 560, FLOOR_Y, sid=62712)
    if LIDPOP <= t < LIDPOP + 0.3:
        L.burst_lines(cr, KX - 20, FLOOR_Y - 780, (t - LIDPOP) / 0.3, r0=200, r1=380, n=10, sid=23)

# ================================================================ world + props
def world(cr, t):
    if in_matrix(t): matrix_bg(cr, t)
    elif in_lot(t): lot_bg(cr, t)
    elif in_car(t): car_bg(cr, t)
    elif in_room(t): room_bg(cr, t)
    else: wh_bg(cr, t)

def props_main(cr, t, p, ly):
    if in_matrix(t):
        if ly == "front" and GRAB <= t:
            pass
        return
    if in_lot(t):
        if ly == "back":
            if t >= SUV2: draw_suv(cr, suv2_x(t), SUV2_Y, s=SUV2_S, face=1, door=1.0 if t >= SUV2 + SUV_D else 0.0, sid=62150)
            draw_lot_agents(cr, t, "back")
            return
        if t >= SUV1:
            # skid smoke
            if SUV1 + 0.2 <= t < SUV1 + 1.3:
                u = (t - SUV1 - 0.2) / 1.1
                for k in range(4):
                    O.draw_smoke_puff(cr, suv1_x(t) + 300 + 140 * k + 200 * u, FLOOR_Y - 40 - 40 * k * u, 60 + 80 * u, alpha=0.7 * (1 - u))
            draw_suv(cr, suv1_x(t), SUV1_Y, s=1.0, face=-1, door=ramp(t, DOOR - 0.2, DOOR + 0.1) if t >= DOOR - 0.2 else 0.0, sid=62130)
        draw_lot_agents(cr, t, "front")
        dogpile(cr, t)
        spot(cr, t)
        return
    if in_car(t):
        if ly == "back": draw_car_agents(cr, t)
        else: car_front(cr, t)
        return
    if in_room(t):
        if ly == "back":
            draw_room_agent(cr, t)
        else:
            room_front(cr, t)
        return
    # warehouse
    if ly == "back":
        if t >= CUT_OUT - FR:
            pass
        draw_nb_crate(cr, t, NB_L, "L", 62900)
        draw_nb_crate(cr, t, NB_R, "R", 62950)
    my_crate(cr, t, ly)

# receiver in his hand (matrix grab + lot hang-up)
def receiver_prop(cr, t, p, ly):
    if ly != "front": return
    if GRAB <= t < HANGUP:
        hx, hy = p["rhand"]
        draw_receiver(cr, hx + 10, hy - 10, 0.35, sid=62090)

def flash_ov(cr, t):
    if T_FLASH <= t < CUT_LOT + 0.35:
        a = ramp(t, T_FLASH, CUT_LOT - FR) if t < CUT_LOT else 1 - ramp(t, CUT_LOT, CUT_LOT + 0.35)
        cr.set_source_rgba(0.6, 1.0, 0.7, a); cr.paint()

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("phone", relb=(660, 860), rhand=(640, 690), rhand_t="grip")
P_("hangup", relb=(380, 900), rhand=(330, 860), rhand_t="grip")
P_("hands_up", lelb=(420, 760), lhand=(410, 600), relb=(660, 760), rhand=(670, 600), lhand_t="open", rhand_t="open")
P_("lean_look", relb=(640, 990), rhand=(650, 1130))
P_("reach_win", lelb=(400, 900), lhand=(300, 840), lhand_t="point")
L.POSES["sit_chair"] = dict(head=(540, 752), neck=(540, 878), hip=(540, 1228), lknee=(680, 1235), rknee=(700, 1245),
                            lfoot=(690, FLOOR_Y), rfoot=(715, FLOOR_Y), lelb=(600, 1060), lhand=(690, 1080),
                            relb=(620, 1070), rhand=(710, 1090), lfoot_dir=0.6, rfoot_dir=0.6, nowalk=1.0)
L.POSES["sit_shrug"] = dict(L.POSES["sit_chair"], neck=(540, 866), lelb=(440, 1000), lhand=(380, 930), relb=(650, 1000),
                            rhand=(710, 930), lhand_t="open", rhand_t="open")
L.POSES["hide"] = dict(L.POSES["sit_floor"], nowalk=1.0)

# ================================================================ body hook
def hook_post(t, p):
    if CUT_ROOM - FR <= t < LAND:
        # sitting: hip on the chair
        pass
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=MX - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He gets kidnapped by the Secret Service for building a matrix.", "0", t0=0.3)
CAM_A = cam(MX + 60, 0.64, fs=1560)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.background(world)
S.prop(props_main)
S.prop(receiver_prop)

# ---------------------------------------------------------------- A: the matrix
S.read_card(T_READ, react="deadpan", lines=2)
for k in range(5): S.sfx(RING0 + 0.25 * k, "ding", 0.025)
S.set(RING0 + 0.1, "stand", "deadpan", dur=0.15, look=(1.0, 0.0), lid=0.3)
S.set(T_TURN, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.camera(RUN0, *cam(MX + 380, 0.62, fs=1560), 1.0, "smooth")
S.run_to(RUN0, PH_M - 200 - 540, RUN_D)
S.set(GRAB - 0.15, "phone", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.sfx(GRAB, "clack", 0.05)
S.sfx(T_FLASH, "zip", 0.05, dur=0.3)

# ---------------------------------------------------------------- B: the lot
CAM_LOT = cam(KX + 60, 0.62, fs=1560)
S.cut(CUT_LOT - FR, cam=CAM_LOT, x=KX - 540)
S.set(CUT_LOT - FR, "phone", "deadpan", dur=0.0, turn=-0.5, look=(-0.6, 0.0), lid=0.35)
S.set(HANGUP - 0.25, "hangup", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, -0.3), lid=0.4)
S.sfx(HANGUP, "clack", 0.05)
S.set(HANGUP + 0.3, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.set(T_LOOKL, "stand", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, 0.0), lid=0.35)
S.set(T_LOOKR, "stand", "deadpan", dur=0.35, turn=0.4, look=(1.0, 0.0), lid=0.35)
S.sfx(SPOT, "thud", 0.12); S.sfx(SPOT, "wind", 0.03, dur=CUT_CAR - SPOT)
S.set(T_LOOKUP, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, -1.0), lid=0.5)
S.sfx(SUV1 + 0.05, "skid", 0.08, dur=0.6)
S.set(SUV1 + SUV_D + 0.15, "stand", "deadpan", dur=0.25, turn=0.3, look=(1.0, 0.1), lid=0.35)
S.sfx(DOOR, "clack", 0.05)
S.set(T_LOOKAG, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.4), lid=0.35)
S.set(T_US1, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.3)
S.camera(CLOWN0, *cam(KX + 450, 0.50, fs=1560), 2.0, "smooth")
for a in LOT_AGENTS[1:]:
    S.sfx(a["t"], "pop", 0.02)
S.set(CLOWN0 + 0.4, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.2), lid=0.35)
S.set(CLOWN0 + 1.3, "stand", "deadpan", dur=0.4, turn=0.5, look=(1.0, -0.2), lid=0.2)
S.sfx(SUV2 + 0.05, "skid", 0.06, dur=0.6)
S.camera(SUV2, *cam(KX + 100, 0.40, fs=1560), 1.0, "smooth")
S.set(SUV2 + 0.4, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -0.2), lid=0.35)
S.set(STEP0 - 0.2, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.3)
for i in range(3): S.sfx(STEP0 + i * STEP_G + 0.2, "step", 0.12)
S.camera(STEP0, *cam(KX + 120, 0.52, fs=1560), 1.4, "smooth")
S.set(HANDS, "hands_up", "dead_stare", dur=0.7, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.sfx(FOLDER, "flip", 0.05)
S.set(T_LEAN, "hands_up", "deadpan", dur=0.3, turn=0.4, look=(1.0, -0.1), lid=0.4, tilt=0.06)
S.set(T_NOD, "hands_up", "deadpan", dur=0.15, turn=0.4, look=(1.0, 0.2), lid=0.45, tilt=0.06)
S.set(T_NOD + 0.18, "hands_up", "deadpan", dur=0.2, turn=0.4, look=(1.0, -0.1), lid=0.4)
S.sfx(PILE, "whoosh", 0.08, dur=0.4)
for k in range(5): S.sfx(PILE + 0.1 + 0.25 * k, "thud", 0.07)
S.shake(PILE, 1.2, 10)

# ---------------------------------------------------------------- C: the car
CAM_CAR = (KX, FLOOR_Y - 760, 0.95)
S.cut(CUT_CAR - FR, cam=CAM_CAR, x=KX - 540)
S.set(CUT_CAR - FR, "stand", "deadpan", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.4, lelb=(500, 980), lhand=(520, 1120),
      relb=(580, 980), rhand=(560, 1120))
S.sfx(CUT_CAR, "wind", 0.02, dur=CUT_ROOM - CUT_CAR)
S.set(C_LOOKL, "stand", "deadpan", dur=0.3, turn=-0.4, look=(-1.0, 0.0), lid=0.4, lelb=(500, 980), lhand=(520, 1120),
      relb=(580, 980), rhand=(560, 1120))
S.set(C_LOOKR, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.0), lid=0.4, lelb=(500, 980), lhand=(520, 1120),
      relb=(580, 980), rhand=(560, 1120))
S.set(C_US, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35, lelb=(500, 980), lhand=(520, 1120),
      relb=(580, 980), rhand=(560, 1120))
S.set(REACH, "stand", "deadpan", dur=0.25, turn=-0.3, look=(-1.0, -0.4), lid=0.35, lelb=(430, 900), lhand=(360, 820),
      lhand_t="point", relb=(580, 980), rhand=(560, 1120))
S.sfx(SNAPH, "whoosh", 0.04, dur=0.2)
S.set(SNAPH + 0.15, "stand", "deadpan", dur=0.12, turn=0.0, look=(0.0, 0.0), lid=0.3, lelb=(430, 900), lhand=(360, 820),
      lhand_t="point", relb=(580, 980), rhand=(560, 1120))
S.set(HAND_DN, "stand", "dead_stare", dur=0.5, turn=0.0, look=(0.0, 0.0), lid=0.35, lelb=(500, 980), lhand=(520, 1120),
      relb=(580, 980), rhand=(560, 1120))

# ---------------------------------------------------------------- D: the room
CAM_ROOM = cam(KX + 420, 0.52, fs=1560)
S.cut(CUT_ROOM - FR, cam=CAM_ROOM, x=KX - 540)
S.set(CUT_ROOM - FR, "sit_chair", "deadpan", dur=0.0, turn=0.5, look=(1.0, 0.0), lid=0.4)
S.sfx(LAMP, "squeak", 0.04)
S.set(LAMP + 0.3, "sit_chair", "dead_stare", dur=0.25, turn=0.5, look=(1.0, -0.2), lid=0.6)
S.sfx(SLAM, "thud", 0.14); S.shake(SLAM, 0.25, 6)
S.set(T_LOOKDN, "sit_chair", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.8), lid=0.45)
S.set(T_UPAG, "sit_chair", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.3), lid=0.4)
S.set(T_SHRUG, "sit_shrug", "deadpan", dur=0.35, turn=0.5, look=(1.0, -0.3), lid=0.45)
S.set(T_SHRUG + 0.75, "sit_chair", "deadpan", dur=0.35, turn=0.6, look=(1.0, -0.3), lid=0.4)
S.camera(LEAN0, *cam(KX + 480, 0.62, fs=1560), LEAN1 - LEAN0, "smooth")
S.set(LEAN0 + 0.4, "sit_chair", "dead_stare", dur=1.2, turn=0.6, look=(1.0, -0.4), lid=0.25)
for k in range(5): S.sfx(LEAN0 + 0.7 + 0.55 * k, "drip", 0.04)
S.sfx(LEAN0 + 0.6, "tick", 0.04); S.sfx(LEAN0 + 1.5, "tick", 0.04); S.sfx(LEAN0 + 2.2, "tick", 0.05)
S.camera(CRACK, *cam(KX + 650, 0.46, fs=1560), 0.6, "smooth")
S.set(CRACK + 0.2, "sit_chair", "deadpan", dur=0.3, turn=0.6, look=(1.0, -0.2), lid=0.35)
S.sfx(BUTTON, "clack", 0.1); S.sfx(BUTTON + 0.05, "buzzer", 0.05, dur=0.5)
S.set(BUTTON + 0.05, "sit_chair", "deadpan", dur=0.2, turn=0.0, look=(0.0, -1.0), lid=0.3)
S.sfx(DROP, "whoosh", 0.05, dur=0.3)
S.set(LAND - FR, "hide", "deadpan", dur=0.0)
S.sfx(LAND, "kaboom", 0.4, dur=1.4); S.shake(LAND, 0.8, 22)
S.sfx(STAMP, "clack", 0.1); S.camera(LAND + 0.3, *cam(KX + 300, 0.50, fs=1560), 0.6, "smooth")
S.sfx(SINK0, "slide_down", 0.05, dur=0.7)

# ---------------------------------------------------------------- E: the warehouse
CAM_WH0 = cam(KX - 20, 0.60, fs=1560)
S.cut(CUT_WH - FR, cam=CAM_WH0, x=KX - 540)
S.set(CUT_WH - FR, "hide", "deadpan", dur=0.0)
S.sfx(KNOCK1, "tok", 0.08); S.sfx(KNOCK1 + 0.12, "tok", 0.07); S.sfx(KNOCK2, "tok", 0.08)
S.camera(PULL0, *cam(KX + 150, 0.14, fs=1560), PULL1 - PULL0, "smooth")
S.sfx(PULL0, "wind", 0.03, dur=3.0)
S.camera(PULL1 + 0.1, *cam(KX - 20, 0.52, fs=1560), 0.25, "smooth")
S.sfx(LIDPOP, "pop", 0.1)
S.set(T_RISE, "stand", "deadpan", dur=0.35, turn=0.0, look=(0.0, -0.3), lid=0.4, nowalk=1.0)
S.set(W_LOOKL, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, 0.0), lid=0.35, nowalk=1.0)
S.set(W_LOOKR, "stand", "deadpan", dur=0.35, turn=0.5, look=(1.0, 0.0), lid=0.35, nowalk=1.0)
S.set(W_US, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.3, nowalk=1.0)
CAM_OUT = cam(KX - 20, 0.50, fs=1560)
S.cut(CUT_OUT - FR, cam=CAM_OUT, x=KX - 540 - 20)
S.set(CUT_OUT - FR, "stand", "deadpan", dur=0.0, nowalk=0.0)
S.sfx(CAT_A, "squeak", 0.03)
S.set(CAT_A + 0.25, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -0.1), lid=0.4)
S.sfx(CAT_GL, "zip", 0.04, dur=0.2)
S.set(CAT_B + 0.25, "stand", "deadpan", dur=0.35, turn=0.5, look=(1.0, -0.1), lid=0.4)
S.set(CAT_B + 0.9, "stand", "deadpan", dur=0.35, turn=-0.5, look=(-1.0, -0.1), lid=0.45)
S.sfx(CAT_IN + 0.1, "tok", 0.04); S.sfx(CAT_IN + 0.14, "tok", 0.04)
S.set(T_US9, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.3)

# ---------------------------------------------------------------- the ask
S.t = T_ASK
S.x = KX - 540 - 20
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(KX + 40, 0.62, fs=1560), 3.0)
S.blink(1.9, 4.5, 9.9, 17.9, 21.0, 30.0, 37.0, 40.8)
S.hook(hook_post)
S.overlays.insert(0, flash_ov)
S.overlays.insert(0, E61.glitch_ov) if False else None
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build()
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day062.mp4")

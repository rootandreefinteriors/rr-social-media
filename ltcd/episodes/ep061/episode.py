"""Day 61: TikTok @parrothaircut: "He makes a matrix". See BEATS.md.
THE STREET (day 60): he reads the card, runs out right. CUT: a dark basement room with one old computer. He pulls a
keyboard, types faster and faster, 99%... ENTER: the matrix pours out of the screen and the room dissolves into falling
green code. Inside: the same black cat walks past twice (a glitch) -> an agent -> it copies itself into a crowd -> they
hurl code -> bullet time -> second volley: he stops it with one hand, drops it, beckons -> they charge -> he snaps:
every agent bursts into code. The cat walks by a third time and leaves backwards. The ask, in the matrix.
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
_spec = importlib.util.spec_from_file_location("ep060_episode", os.path.join(HERE, "..", "ep060", "episode.py"))
E60 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E60)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
cam = E60.cam
TF60 = E60.T_END
HX60 = E60.HX
AX60 = HX60 - 90                       # where day 60 left him (body centre)

# ================================================================ places
MX = 530000000.0                       # THE ROOM -> THE MATRIX: his spot (body centre)
DESK_X0, DESK_X1, DESK_TOP = MX + 70, MX + 660, 1085
KB_X0, KB_X1 = MX + 95, MX + 330
MON_X = MX + 495                       # monitor centre
SCR = (MON_X - 150, DESK_TOP - 300, MON_X + 150, DESK_TOP - 80)   # screen rect

# ================================================================ timeline
T_READ = 0.3
T_TURN = 1.9; RUN0 = 2.1; RUN_D = 1.1
CUT_ST = 3.3; SKID_D = 0.7
T_US1 = 4.1
PULL = 4.4; KB_ON = PULL + 2.1
T_TYPE0 = 6.9; FAST1 = 9.0; FAST2 = 11.0; T99 = 13.3
T_LOOKUS = 13.8; T_FINGER = 14.2; ENTER = 14.6; READY = 14.7
SPILL = 15.0; WIPE0 = 15.4; WIPE1 = 16.8
T_LOOKL = 17.0; T_LOOKR = 17.6; T_US2 = 18.3
CAT1 = 18.6; CAT_D = 1.5; CAT2 = 20.4
T_US3 = 22.3
AG1 = 22.9; T_LOOKAG = 23.3
T_US4 = 26.3
THROW1 = 26.9; BT0 = 27.15; BT1 = 30.0; SLOW = 0.07
T_UP = 30.3; T_US5 = 30.8
THROW2 = 31.1; STOP = 31.5; T_LOOKCH = 32.3; FLICK = 32.8
BECKON = 33.6; CHARGE = 34.6; SNAP = 35.9; BURST = 36.0
T_LOWER = 38.4
CAT3 = 39.0; CAT3_STOP = 39.9; CAT3_GL = 40.8; CAT3_OUT = 40.9; CAT3_END = 41.8
T_US6 = 41.9
T_ASK = 42.6; ASK_HOLD = 11.0
T_END = T_ASK + 6.9 + ASK_HOLD

def room(t): return CUT_ST - FR <= t
def matrix_on(t): return t >= WIPE0

# ================================================================ colours
GRN = (0.25, 1.0, 0.45); GRN_D = (0.08, 0.45, 0.18); GRN_W = (0.85, 1.0, 0.88)
MBG = (0.015, 0.05, 0.03)
WALL = (0.20, 0.21, 0.25); WALL_D = (0.13, 0.13, 0.16); FLOORC = (0.11, 0.11, 0.13)
BEIGE = (0.86, 0.82, 0.70); WOOD = (0.45, 0.30, 0.20)
SUIT = (0.09, 0.09, 0.11)

# ================================================================ code rain
GLYPHS = "01ZXV7Q4K9A3E8H2M5W6Y=+*<>:"

def _glyph(cr, ch, x, y, size, col, alpha):
    cr.set_font_size(size); cr.move_to(x, y); cr.set_source_rgba(col[0], col[1], col[2], alpha); cr.show_text(ch)

def code_rain(cr, t, x0, x1, y0, y1, sp=70, size=52, speed=1.0, alpha=1.0, seed=0, nstreams=2, trail=13):
    cr.save()
    cr.select_font_face("monospace", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    H_ = y1 - y0
    i0 = int(math.floor(x0 / sp)); i1 = int(math.ceil(x1 / sp))
    for i in range(i0, i1):
        rr = random.Random(seed * 100003 + (i % 997))
        x = i * sp
        for s in range(nstreams):
            v = (500 + 700 * rr.random()) * speed
            off = rr.random() * (H_ + trail * size * 1.1)
            head = y0 + ((off + t * v) % (H_ + trail * size * 1.1))
            for j in range(trail):
                y = head - j * size * 1.1
                if y < y0 - size or y > y1 + size: continue
                k = int(y // (size * 1.1))
                ch = GLYPHS[(i * 7 + k * 13 + int(t * 6 + (i * 3 + k) % 5) * (1 if (i + k) % 4 == 0 else 0)) % len(GLYPHS)]
                if j == 0: col, a = GRN_W, 1.0
                else: col, a = GRN, (1 - j / trail) ** 1.3
                _glyph(cr, ch, x, y, size, col, a * alpha)
    cr.restore()

def floor_grid(cr, t, alpha=1.0):
    cr.save()
    cr.rectangle(MX - 4000, FLOOR_Y, 8000, 1400); cr.set_source_rgb(0.01, 0.035, 0.02); cr.fill()
    vx, vy = MX + 300, FLOOR_Y - 900
    for k in range(-30, 31):
        xb = MX + 300 + k * 260
        # from the horizon line down to far below
        u0 = 0.0
        xa = lerp(vx, xb, (FLOOR_Y - vy) / (FLOOR_Y + 1400 - vy))
        cr.move_to(lerp(vx, xb, (FLOOR_Y - vy) / (FLOOR_Y + 1400 - vy) * 1.0), FLOOR_Y)
        cr.line_to(xb, FLOOR_Y + 1400)
    cr.set_source_rgba(*GRN, 0.35 * alpha); cr.set_line_width(4); cr.stroke()
    for j in range(12):
        y = FLOOR_Y + 1400 * ((j + (t * 0.25) % 1.0) / 12) ** 1.8
        cr.move_to(MX - 4000, y); cr.line_to(MX + 4000, y)
    cr.set_source_rgba(*GRN, 0.35 * alpha); cr.set_line_width(4); cr.stroke()
    cr.move_to(MX - 4000, FLOOR_Y); cr.line_to(MX + 4000, FLOOR_Y)
    cr.set_source_rgba(*GRN, 0.8 * alpha); cr.set_line_width(7); cr.stroke()
    cr.restore()

def matrix_world(cr, t):
    cr.rectangle(MX - 4000, FLOOR_Y - 5000, 8000, 5000); cr.set_source_rgb(*MBG); cr.fill()
    # a green haze at body height so his ink lines (and the suits) read
    HAZE = (0.30, 0.52, 0.34)
    nb = 48
    for k in range(nb):
        u = (k + 1) / nb
        y0 = lerp(FLOOR_Y - 2000, FLOOR_Y - 1150, u)
        c = tuple(lerp(MBG[i], HAZE[i], u ** 1.4) for i in range(3))
        cr.rectangle(MX - 4000, y0, 8000, FLOOR_Y - y0); cr.set_source_rgb(*c); cr.fill()
    calm = 1.0 - 0.45 * ramp(t, BURST + 1.5, BURST + 3.0)
    code_rain(cr, t, MX - 2600, MX + 3200, FLOOR_Y - 4200, FLOOR_Y - 40, sp=46, size=30, speed=0.7 * calm, alpha=0.35, seed=3,
              nstreams=1, trail=11)
    code_rain(cr, t, MX - 2600, MX + 3200, FLOOR_Y - 4200, FLOOR_Y - 40, sp=110, size=54, speed=1.0 * calm, alpha=0.75, seed=7,
              nstreams=1, trail=12)
    floor_grid(cr, t)

# ================================================================ the room
def draw_rabbit_poster(cr, x, y, sid=0):
    sk_rect(cr, x - 210, y - 260, x + 210, y + 260, 6, sid=sid, fill=(0.93, 0.92, 0.88))
    draw_text(cr, "FOLLOW THE", x, y - 200, 46, color=(30, 30, 34))
    draw_text(cr, "WHITE RABBIT", x, y + 200, 46, color=(30, 30, 34))
    # the rabbit (white on a dark square)
    sk_rect(cr, x - 150, y - 150, x + 150, y + 150, 4, sid=sid + 1, fill=(0.18, 0.18, 0.22))
    sk_ell(cr, x + 10, y + 60, 75, 55, 4, sid=sid + 2, fill=(0.98, 0.98, 0.98))
    sk_circ(cr, x - 60, y + 5, 40, 4, sid=sid + 3, fill=(0.98, 0.98, 0.98))
    sk_ell(cr, x - 80, y - 75, 14, 50, 3, rot=-0.25, sid=sid + 4, fill=(0.98, 0.98, 0.98))
    sk_ell(cr, x - 50, y - 80, 14, 50, 3, rot=0.15, sid=sid + 5, fill=(0.98, 0.98, 0.98))
    sk_circ(cr, x + 85, y + 50, 16, 3, sid=sid + 6, fill=(0.98, 0.98, 0.98))

def progress(t):
    if t < T_TYPE0 + 0.5: return 0.0
    if t < T99:
        u = ramp(t, T_TYPE0 + 0.5, T99, "linear")
        return 0.99 * u ** 1.6
    if t < ENTER + 0.05: return 0.99
    return 1.0

def type_rate(t):
    """keystrokes per second"""
    if t < T_TYPE0 or t >= T99: return 0.0
    if t < FAST1: return 3.0
    if t < FAST2: return 7.0
    return 16.0

def screen(cr, t):
    x0, y0, x1, y1 = SCR
    sk_rect(cr, x0, y0, x1, y1, 5, sid=61010, fill=(0.02, 0.07, 0.03))
    cr.save(); cr.rectangle(x0 + 6, y0 + 6, x1 - x0 - 12, y1 - y0 - 12); cr.clip()
    cr.select_font_face("monospace", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    if t < T_TYPE0:
        if int(t * 2.5) % 2 == 0: _glyph(cr, "_", x0 + 20, y0 + 50, 34, GRN, 1.0)
    else:
        cr.set_font_size(30); cr.set_source_rgb(*GRN)
        cr.move_to(x0 + 16, y0 + 44); cr.show_text("> MAKE MATRIX"[: int(1 + (t - T_TYPE0) * 6)])
        if t >= T_TYPE0 + 0.5:
            p = progress(t)
            if t < READY:
                cr.move_to(x0 + 16, y0 + 92); cr.show_text("BUILDING" + "." * (int(t * 3) % 4))
                bx0, bx1, by0, by1 = x0 + 16, x1 - 16, y0 + 116, y0 + 152
                cr.rectangle(bx0, by0, bx1 - bx0, by1 - by0); cr.set_line_width(3); cr.stroke()
                cr.rectangle(bx0 + 4, by0 + 4, (bx1 - bx0 - 8) * p, by1 - by0 - 8); cr.fill()
                cr.set_font_size(48)
                txt = "%d%%" % int(round(p * 100))
                if T99 <= t and int(t * 4) % 2 == 1: txt = ""
                cr.move_to(x0 + 100, y0 + 205); cr.show_text(txt)
            else:
                fl = 1.0 if int((t - READY) * 8) % 2 == 0 else 0.5
                cr.set_source_rgba(*GRN, fl)
                cr.set_font_size(40); cr.move_to(x0 + 22, y0 + 120); cr.show_text("100%")
                cr.set_font_size(32); cr.move_to(x0 + 22, y0 + 170); cr.show_text("MATRIX READY")
    if t >= SPILL:       # the code pours out
        code_rain(cr, t, x0, x1, y0, y1, sp=36, size=26, speed=1.4, alpha=1.0, seed=11, nstreams=2, trail=8)
    cr.restore()

def shake_of(t):
    if FAST2 <= t < T99:
        k = 4 + 8 * ramp(t, FAST2, T99)
        return (k * math.sin(t * 61), k * 0.6 * math.cos(t * 47))
    return (0.0, 0.0)

def desk_and_computer(cr, t):
    # desk
    sk_rect(cr, DESK_X0 + 30, DESK_TOP, DESK_X0 + 70, FLOOR_Y, 5, sid=61020, fill=WOOD)
    sk_rect(cr, DESK_X1 - 70, DESK_TOP, DESK_X1 - 30, FLOOR_Y, 5, sid=61021, fill=WOOD)
    sk_rect(cr, DESK_X0, DESK_TOP, DESK_X1, DESK_TOP + 40, 6, sid=61022, fill=WOOD)
    # cables to the floor
    sketch_line(cr, [(MON_X + 120, DESK_TOP + 20), (MON_X + 170, DESK_TOP + 200), (MON_X + 120, FLOOR_Y - 10), (MON_X + 330, FLOOR_Y - 6)],
                6, sid=61023, amp=0.6, color=(0.06, 0.06, 0.07))
    dx, dy = shake_of(t)
    cr.save(); cr.translate(dx, dy)
    # the monitor (a deep old CRT)
    sk_rect(cr, MON_X - 60, DESK_TOP - 40, MON_X + 60, DESK_TOP, 5, sid=61024, fill=BEIGE)
    sk_rect(cr, MON_X - 200, DESK_TOP - 360, MON_X + 200, DESK_TOP - 30, 7, sid=61025, fill=BEIGE)
    screen(cr, t)
    # sticky note
    cr.save(); cr.translate(MON_X + 150, DESK_TOP - 340); cr.rotate(0.12)
    sk_rect(cr, -55, -45, 55, 55, 3, sid=61026, fill=(1.0, 0.92, 0.35))
    draw_text(cr, "WAKE", 0, -10, 28, color=(40, 40, 50)); draw_text(cr, "UP", 0, 25, 28, color=(40, 40, 50))
    cr.restore()
    # smoke when it's working too hard
    if FAST2 + 0.6 <= t < ENTER + 0.8:
        q = ramp(t, FAST2 + 0.6, FAST2 + 1.5) * (1 - ramp(t, ENTER + 0.2, ENTER + 0.8))
        for j in range(3):
            ph = ((t - FAST2) * 0.9 + j / 3) % 1.0
            O.draw_smoke_puff(cr, MON_X + 60 * math.sin(j * 2 + t), DESK_TOP - 380 - 400 * ph, 40 + 80 * ph, alpha=0.6 * q * (1 - ph))
    cr.restore()
    # keyboard
    if t >= KB_ON:
        draw_keyboard(cr, t)

LOST_KEYS = [(11.3, 0), (11.8, 3), (12.2, 7), (12.6, 10), (12.9, 5), (13.15, 12)]

def draw_keyboard(cr, t, x0=KB_X0, x1=KB_X1, y1=DESK_TOP, sid=61040):
    dx, dy = shake_of(t)
    dx *= 0.5; dy *= 0.5
    sk_poly(cr, [(x0 + dx, y1 + dy), (x1 + dx, y1 + dy), (x1 - 12 + dx, y1 - 34 + dy), (x0 + 12 + dx, y1 - 34 + dy)], 5, sid=sid, fill=BEIGE)
    lost = [k for tk, k in LOST_KEYS if t >= tk]
    n = 14
    for k in range(n):
        if k in lost: continue
        r = k // 7; c = k % 7
        kx = x0 + 26 + c * (x1 - x0 - 52) / 6; ky = y1 - 26 + r * 12
        cr.rectangle(kx - 11 + dx, ky - 5 + dy, 22, 8); cr.set_source_rgb(0.55, 0.52, 0.45); cr.fill()

def flying_keys(cr, t):
    for tk, k in LOST_KEYS:
        if not (tk <= t < tk + 1.2) or t >= WIPE0: continue
        u = t - tk
        rr = random.Random(k)
        c = k % 7
        sx = KB_X0 + 26 + c * (KB_X1 - KB_X0 - 52) / 6
        x = sx + (rr.random() - 0.3) * 500 * u
        y = DESK_TOP - 30 - 900 * u + 1500 * u * u
        cr.save(); cr.translate(x, y); cr.rotate(u * 9 * (1 if k % 2 else -1))
        sk_rect(cr, -16, -14, 16, 14, 3, sid=61060 + k, fill=BEIGE)
        cr.restore()

def room_world(cr, t):
    cr.rectangle(MX - 4000, FLOOR_Y - 5000, 8000, 5000); cr.set_source_rgb(*WALL); cr.fill()
    cr.rectangle(MX - 4000, FLOOR_Y - 120, 8000, 120); cr.set_source_rgb(*WALL_D); cr.fill()
    cr.rectangle(MX - 4000, FLOOR_Y, 8000, 1400); cr.set_source_rgb(*FLOORC); cr.fill()
    sketch_line(cr, [(MX - 4000, FLOOR_Y), (MX + 4000, FLOOR_Y)], 7, sid=61001, amp=0.4)
    # the light: a bare bulb on a cord, a soft pool of light
    bx, by = MX + 250, FLOOR_Y - 1350
    cr.save(); cr.translate(bx, by); cr.scale(1.0, 0.75)
    for r, a in ((900, 0.05), (650, 0.06), (420, 0.07)):
        cr.arc(0, 600, r, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.95, 0.7, a); cr.fill()
    cr.restore()
    sketch_line(cr, [(bx, by - 2600), (bx, by - 40)], 5, sid=61002, amp=0.2)
    sk_circ(cr, bx, by, 42, 5, sid=61003, fill=(1.0, 0.96, 0.7))
    draw_rabbit_poster(cr, MX - 370, FLOOR_Y - 1050, sid=61004)
    desk_and_computer(cr, t)

def wipe_y(t):
    return lerp(FLOOR_Y - 3800, FLOOR_Y + 1500, ramp(t, WIPE0, WIPE1, "linear"))

# ================================================================ the agents
def draw_agent(cr, x, yb, s, t, run=0.0, phase=0.0, arm=0.0, alpha=1.0, sid=0, glitch=0.0):
    cr.save(); cr.translate(x, yb); cr.scale(s, s)
    if alpha < 0.999 or glitch > 0: cr.push_group()
    sw = math.sin(phase) * run
    # legs
    for d, ph in ((-1, 0.0), (1, math.pi)):
        sv = math.sin(phase + ph) * run
        hip = (d * 26, -360)
        foot = (d * 55 + 110 * sv, -14 * max(0.0, math.cos(phase + ph)) * run)
        knee = ((hip[0] + foot[0]) / 2 + 30 * run, -185)
        sketch_line(cr, [hip, knee, foot], 30, sid=sid + 1 + (d > 0), amp=0.15, color=SUIT)
        sk_ell(cr, foot[0] - 14, foot[1] - 8, 40, 16, 3, sid=sid + 3 + (d > 0), fill=(0.05, 0.05, 0.06))
    # arms (left arm toward him throws)
    la_h = lerp((-112, -390), (-200, -800), arm)
    la_e = lerp((-122, -560), (-170, -640), arm)
    ra_h = (112 - 60 * sw, -390 - 40 * abs(sw)); ra_e = (122, -560)
    la_h = (la_h[0] + 60 * sw * (1 - arm), la_h[1])
    for sh, el, hd, k in (((-92, -705), la_e, la_h, 0), ((92, -705), ra_e, ra_h, 1)):
        sketch_line(cr, [sh, el, hd], 26, sid=sid + 5 + k, amp=0.15, color=SUIT)
        sk_circ(cr, hd[0], hd[1], 20, 4, sid=sid + 7 + k, fill=(0.98, 0.98, 0.98))
    # jacket + shirt + tie
    sk_poly(cr, [(-98, -722), (98, -722), (80, -338), (-80, -338)], 5, sid=sid + 9, fill=SUIT, amp=0.2)
    sk_poly(cr, [(-36, -722), (36, -722), (0, -575)], 3, sid=sid + 10, fill=(0.98, 0.98, 0.98), amp=0.1)
    sk_poly(cr, [(-9, -712), (9, -712), (12, -560), (0, -535), (-12, -560)], 2, sid=sid + 11, fill=(0.05, 0.05, 0.06), amp=0.1)
    sketch_line(cr, [(0, -722), (0, -740)], 10, sid=sid + 12, amp=0.1)
    # head
    hx, hy = 0, -845
    sk_circ(cr, hx, hy, 108, 6, sid=sid + 13, fill=(0.98, 0.98, 0.98))
    cr.arc(hx, hy, 104, math.pi * 1.06, math.pi * 1.94); cr.close_path(); cr.set_source_rgb(0.08, 0.08, 0.09); cr.fill()
    # shades (looking left, toward him)
    for gx in (-62, 14):
        cr.save(); cr.translate(hx + gx, hy + 4)
        cr.rectangle(-28, -18, 56, 36); cr.set_source_rgb(0.04, 0.04, 0.05); cr.fill(); cr.restore()
    cr.move_to(hx - 6, hy - 6); cr.line_to(hx + 14, hy - 6); cr.set_line_width(6); cr.set_source_rgb(0.04, 0.04, 0.05); cr.stroke()
    cr.move_to(hx - 90, hy - 6); cr.line_to(hx - 106, hy - 10); cr.stroke()
    cr.move_to(hx + 42, hy - 6); cr.line_to(hx + 100, hy - 12); cr.stroke()
    sketch_line(cr, [(hx - 46, hy + 58), (hx - 4, hy + 56)], 5, sid=sid + 14, amp=0.1)
    # earpiece: a curly cord from the ear down into the collar
    pts = [(hx + 104 + 10 * math.sin(k * 1.7), hy + 10 + k * 18) for k in range(8)]
    sketch_line(cr, pts, 4, sid=sid + 15, amp=0.2, color=(0.78, 0.80, 0.84))
    if alpha < 0.999 or glitch > 0:
        cr.pop_group_to_source()
        if glitch > 0:
            # sliced/offset copy while it glitches in
            for k in range(6):
                cr.save(); cr.rectangle(-400, -1000 + k * 180, 800, 180); cr.clip()
                cr.translate(glitch * 80 * math.sin(k * 3.1 + t * 40), 0)
                cr.get_source().set_matrix(cairo.Matrix(x0=-glitch * 80 * math.sin(k * 3.1 + t * 40)))
                cr.paint_with_alpha(alpha); cr.restore()
        else:
            cr.paint_with_alpha(alpha)
    cr.restore()

def _mk_agents():
    rr = random.Random(61)
    A = [dict(x=MX + 620, d=0.0, t=AG1)]
    times = [24.2, 24.75, 25.15, 25.45]
    copies = [1, 2, 4, 8]
    k = 0
    slots = []
    for row in range(4):
        n = [5, 7, 8, 10][row]
        for j in range(n):
            d = 0.15 + 0.28 * row + rr.uniform(-0.05, 0.05)
            x = MX + 520 + row * 260 + j * (380 + 140 * row) + rr.uniform(-60, 60)
            slots.append((x, d))
    rr.shuffle(slots)
    tt = []
    for g, (t0, c) in enumerate(zip(times, copies)):
        for m in range(c): tt.append(t0 + 0.04 * m)
    while len(tt) < len(slots): tt.append(25.7 + 0.012 * (len(tt) - 15))
    for (x, d), t0 in zip(slots, tt):
        if abs(x - (MX + 620)) < 150 and d < 0.3: continue
        A.append(dict(x=x, d=d, t=t0))
    return A
AGENTS = _mk_agents()

def agent_place(a, t):
    """(x, yb, s, run, phase, arm) for agent a at time t."""
    d = a["d"]; s = 0.95 - 0.42 * d; yb = FLOOR_Y - 330 * d
    x = a["x"]; run = 0.0; phase = 0.0; arm = 0.0
    k = hash((round(a["x"]), round(d * 100))) % 100 / 100.0
    if THROW1 - 0.35 <= t < BT1 + 0.4:
        arm = smooth(ramp(t, THROW1 - 0.35 + 0.1 * k, THROW1 + 0.05 * k)) * (1 - ramp(t, BT1 + 0.1, BT1 + 0.4))
        if BT0 <= t < BT1: arm = 1.0 - 0.15 * ramp(t, BT0, BT1)
    if THROW2 - 0.3 <= t < STOP + 0.6:
        arm = smooth(ramp(t, THROW2 - 0.3 + 0.08 * k, THROW2 + 0.05 * k)) * (1 - ramp(t, STOP + 0.2, STOP + 0.6))
    if t >= CHARGE:
        u = ramp(t, CHARGE, SNAP, "linear")
        x = lerp(x, MX + 330 + (x - MX - 520) * 0.35, u ** 1.3)
        run = 1.0; phase = (t - CHARGE) * 16 + k * 6
    return x, yb, s, run, phase, arm

def agents_alive(t): return t < BURST

def draw_agents(cr, t):
    if not matrix_on(t) or t < AG1 - FR or not agents_alive(t): return
    for a in sorted(AGENTS, key=lambda a: -a["d"]):
        if t < a["t"]: continue
        x, yb, s, run, phase, arm = agent_place(a, t)
        gl = 1.0 - ramp(t, a["t"], a["t"] + 0.25, "linear")
        al = min(1.0, (t - a["t"]) / 0.08)
        draw_agent(cr, x, yb, s, t, run, phase, arm, alpha=al, sid=62000 + int(a["x"]) % 900, glitch=gl)
        if gl > 0.01:
            cr.save(); cr.rectangle(x - 130 * s, yb - 980 * s, 260 * s, 980 * s)
            cr.set_source_rgba(*GRN, 0.5 * gl); cr.set_line_width(8); cr.stroke(); cr.restore()

# ================================================================ chunks of code
def warp(t):
    """bullet-time clock."""
    if t < BT0: return t
    if t < BT1: return BT0 + (t - BT0) * SLOW
    return BT0 + (BT1 - BT0) * SLOW + (t - BT1)

def _volley(seed, n, t0, front=True):
    rr = random.Random(seed)
    out = []
    for k in range(n):
        out.append(dict(x0=MX + 560 + rr.uniform(0, 1300), y0=FLOOR_Y - 760 - rr.uniform(0, 260), y1=FLOOR_Y - 640 - rr.uniform(0, 330),
                        t=t0 + rr.uniform(0, 0.12), ch=GLYPHS[rr.randrange(len(GLYPHS))], rot=rr.uniform(-1, 1)))
    out.sort(key=lambda c: c["x0"])
    return out
V1 = _volley(5, 12, THROW1)
V2 = _volley(9, 10, THROW2)
for k, c in enumerate(V2):
    c["xs"] = MX + 260 + k * 85 + random.Random(k).uniform(-20, 20)
    c["ys"] = FLOOR_Y - 900 + (k % 4) * 95
    c["yf"] = FLOOR_Y - 30 - (k % 3) * 8

def draw_chunk(cr, x, y, ch, rot=0.0, glow=1.0, s=1.0, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.arc(0, 0, 70, 0, 2 * math.pi); cr.set_source_rgba(*GRN, 0.18 * glow * alpha); cr.fill()
    sk_rect(cr, -38, -38, 38, 38, 5, sid=63000 + ord(ch), fill=GRN, alpha=alpha)
    cr.select_font_face("monospace", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    _glyph(cr, ch, -16, 18, 50, (0.02, 0.2, 0.06), alpha)
    cr.restore()

V1_SPEED = 2600.0
def chunk1_pos(c, t):
    if t < c["t"]: return None
    dt = warp(t) - warp(c["t"])
    x = c["x0"] - V1_SPEED * dt
    u = min(1.0, (c["x0"] - x) / 900.0)
    y = lerp(c["y0"], c["y1"], u)
    return x, y

def draw_chunks(cr, t):
    if not matrix_on(t): return
    if THROW1 <= t < BT1 + 1.0:
        for c in V1:
            p = chunk1_pos(c, t)
            if not p: continue
            x, y = p
            if x < MX - 2500: continue
            if BT0 <= t < BT1 + 0.1:
                q = ramp(t, BT0, BT0 + 0.3) * (1 - ramp(t, BT1 - 0.05, BT1 + 0.1))
                for j in range(4):           # bullet-time ripples trailing it
                    ph = ((t - BT0) * 1.2 + j / 4) % 1.0
                    cr.save(); cr.translate(x + 50 + 260 * ph, y); cr.scale(0.35, 1.0)
                    cr.arc(0, 0, 60 + 80 * ph, 0, 2 * math.pi); cr.restore()
                    cr.set_source_rgba(*GRN, 0.6 * q * (1 - ph)); cr.set_line_width(5); cr.stroke()
            else:
                # speed streak
                cr.move_to(x + 40, y); cr.line_to(x + 340, y); cr.set_source_rgba(*GRN, 0.35); cr.set_line_width(14); cr.stroke()
            draw_chunk(cr, x, y, c["ch"], rot=c["rot"] * warp(t) * 3)
    if THROW2 <= t < BURST + 0.05:
        for c in V2:
            if t < c["t"]: continue
            if t < FLICK:
                u = ramp(t, c["t"], STOP + 0.35, "out")
                x = lerp(c["x0"], c["xs"], u); y = lerp(c["y0"], c["ys"], u)
                if t >= STOP + 0.35:
                    x += 3 * math.sin(t * 23 + c["x0"]); y += 4 * math.sin(t * 7 + c["xs"])
                rot = c["rot"] * (1 - u) * 3
                if t < STOP:
                    cr.move_to(x + 40, y); cr.line_to(x + 300, y); cr.set_source_rgba(*GRN, 0.3); cr.set_line_width(12); cr.stroke()
                draw_chunk(cr, x, y, c["ch"], rot=rot)
            else:
                k = V2.index(c)
                td = FLICK + 0.03 * k
                tt_ = max(0.0, t - td)
                yy = c["ys"] + 2600 * tt_ * tt_
                if yy >= c["yf"]:
                    yy = c["yf"]
                rot = 0.3 * min(1.0, tt_ * 3) * (1 if k % 2 else -1)
                draw_chunk(cr, c["xs"], yy, c["ch"], rot=rot, glow=0.6)

def chunk_land_times():
    out = []
    for k, c in enumerate(V2):
        td = FLICK + 0.03 * k
        out.append(td + math.sqrt(max(0.0, (c["yf"] - c["ys"]) / 2600.0)))
    return out

# ================================================================ the burst
def draw_burst(cr, t):
    if not (BURST <= t < BURST + 2.4): return
    u = t - BURST
    cr.save(); cr.select_font_face("monospace", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for a in AGENTS:
        x, yb, s, run, phase, arm = agent_place(a, SNAP)
        rr = random.Random(int(a["x"]) % 10007)
        for k in range(9):
            sx = x + rr.uniform(-90, 90) * s; sy = yb - rr.uniform(40, 950) * s
            vx = rr.uniform(300, 1700); vy = rr.uniform(-900, 200)
            px = sx + vx * u; py = sy + vy * u + 300 * u * u
            a_ = max(0.0, 1 - u / 2.2) * (1.0 if k else 0.8)
            _glyph(cr, GLYPHS[(k * 5 + int(a["x"])) % len(GLYPHS)], px, py, 60 * s, GRN_W if k % 3 == 0 else GRN, a_)
    for c in V2:
        rr = random.Random(int(c["xs"]))
        for k in range(4):
            px = c["xs"] + rr.uniform(200, 1200) * u; py = c["yf"] - rr.uniform(100, 700) * u + 250 * u * u
            _glyph(cr, c["ch"], px, py, 50, GRN, max(0.0, 1 - u / 2.0))
    cr.restore()
    if u < 0.6:
        L.burst_lines(cr, MX + 700, FLOOR_Y - 500, u / 0.6, r0=300, r1=900, n=16, sid=17)

# ================================================================ the cat
def cat_state(t):
    """(x, kind, face, phase, look, glitch) or None"""
    for t0 in (CAT1, CAT2):
        if t0 <= t < t0 + CAT_D:
            u = (t - t0) / CAT_D
            return (lerp(MX - 1250, MX + 1250, u), "walk", 1, (t - t0) * 11, (0.0, 0.0), 1.0 - ramp(t, t0, t0 + 0.2) if t0 == CAT2 else 0.0)
    if CAT3 <= t < CAT3_END:
        if t < CAT3_STOP:
            u = ramp(t, CAT3, CAT3_STOP, "linear")
            return (lerp(MX - 1250, MX + 300, u), "walk", 1, (t - CAT3) * 11, (0.0, 0.0), 0.0)
        if t < CAT3_OUT:
            look = (-0.9, -0.8) if t >= CAT3_STOP + 0.25 else (0.0, 0.0)
            return (MX + 300, "sit", 1, 0.0, look, 1.0 - ramp(t, CAT3_GL, CAT3_OUT, "linear") if t >= CAT3_GL else 0.0)
        u = ramp(t, CAT3_OUT, CAT3_END, "linear")
        return (lerp(MX + 300, MX - 1250, u), "walk", 1, -(t - CAT3_OUT) * 11, (0.0, 0.0), 0.0)
    return None

def draw_the_cat(cr, t):
    st = cat_state(t)
    if not st: return
    x, kind, face, phase, look, gl = st
    yb = FLOOR_Y + 70
    if gl > 0.01:
        for k, dx in enumerate((-40, 30, 0)):
            O.draw_cat(cr, x + dx * gl, yb, s=1.15, t=t, kind=kind, col="black", face=face, look=look, phase=phase, sid=64000,
                       alpha=0.45 if k < 2 else 1.0)
        cr.save(); cr.rectangle(x - 170, yb - 260, 340, 260); cr.set_source_rgba(*GRN, 0.5 * gl); cr.set_line_width(6); cr.stroke(); cr.restore()
    else:
        O.draw_cat(cr, x, yb, s=1.15, t=t, kind=kind, col="black", face=face, look=look, phase=phase, sid=64000)

# ================================================================ world
def world(cr, t):
    if not room(t):
        E60.world(cr, TF60)
        return
    if t < WIPE0:
        room_world(cr, t)
        return
    matrix_world(cr, t)
    if t < WIPE1:
        wy = wipe_y(t)
        cr.save(); cr.rectangle(MX - 4000, wy, 8000, 6000); cr.clip()
        room_world(cr, t)
        cr.restore()
        # the bright edge of code eating the room
        cr.save(); cr.select_font_face("monospace", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        for i in range(-40, 50):
            x = MX + i * 70
            for j in range(5):
                y = wy - j * 60 + 25 * math.sin(i * 1.3)
                _glyph(cr, GLYPHS[(i * 3 + j * 7 + int(t * 10)) % len(GLYPHS)], x, y, 56, GRN_W if j == 0 else GRN, 1.0 - j / 5)
        cr.restore()

# ================================================================ props
def props_main(cr, t, p, ly):
    if not room(t):
        E60.props_main(cr, TF60, p, ly)
        return
    if ly == "back":
        draw_agents(cr, t)
        return
    # front
    if t < WIPE0 + 0.6:
        flying_keys(cr, t)
    draw_chunks(cr, t)
    draw_the_cat(cr, t)
    draw_burst(cr, t)

# ================================================================ glitch overlay (screen tear)
GLITCHES = [(CAT2 - 0.05, 0.25), (AG1 - 0.05, 0.3), (CAT3_GL, 0.2)]
def glitch_ov(cr, t):
    for t0, d in GLITCHES:
        if t0 <= t < t0 + d:
            tgt = cr.get_target()
            snap = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
            c2 = cairo.Context(snap); c2.set_source_surface(tgt, 0, 0); c2.paint()
            rr = random.Random(int(t * 30))
            for k in range(7):
                y = rr.uniform(0, L.H); h = rr.uniform(20, 90); dx = rr.uniform(-60, 60)
                cr.save(); cr.rectangle(0, y, L.W, h); cr.clip(); cr.set_source_surface(snap, dx, 0); cr.paint(); cr.restore()
                cr.save(); cr.rectangle(0, y, L.W, h * 0.3); cr.set_source_rgba(*GRN, 0.25); cr.fill(); cr.restore()

# ================================================================ poses
def P_(name, **kw): L.POSES[name] = kw
P_("type", lelb=(585, 985), lhand=(655, 1055), relb=(690, 960), rhand=(770, 1055), lhand_t="mitt", rhand_t="mitt")
P_("type_one", relb=(690, 960), rhand=(760, 1050), rhand_t="point")
P_("finger_up", relb=(690, 800), rhand=(720, 640), rhand_t="point")
P_("enter", relb=(700, 930), rhand=(790, 1050), rhand_t="point")
P_("mlean", lelb=(420, 860), lhand=(350, 760), relb=(660, 860), rhand=(730, 760), lhand_t="open", rhand_t="open")
P_("stop_hand", relb=(690, 870), rhand=(790, 780), rhand_t="open")
P_("flick", relb=(690, 880), rhand=(780, 800), rhand_t="point")
P_("beckon", relb=(680, 960), rhand=(790, 920), rhand_t="open")
P_("snap", relb=(700, 830), rhand=(740, 680), rhand_t="fist")
P_("snap_o", relb=(700, 830), rhand=(750, 670), rhand_t="open")

# ================================================================ body hook
def hook_post(t, p):
    if not room(t): return p
    # typing: hands bob on the keys
    r = type_rate(t)
    if r > 0 and t >= T_TYPE0 + 0.15:
        if t < FAST1:
            ph = (t * r) % 1.0
            d = 18 * math.exp(-ph * 6)
            p["rhand"] = (p["rhand"][0] + 30 * math.sin(int(t * r) * 2.3), p["rhand"][1] - 26 + d * 2)
        else:
            amp = 26 if t < FAST2 else 18
            p["lhand"] = (p["lhand"][0] + 10 * math.sin(t * r * 2.1), p["lhand"][1] - amp * abs(math.sin(t * r * math.pi)))
            p["rhand"] = (p["rhand"][0] + 10 * math.sin(t * r * 1.7 + 1), p["rhand"][1] - amp * abs(math.cos(t * r * math.pi)))
    # bullet time: slow windmill
    if BT0 + 0.3 <= t < BT1:
        u = (t - BT0) * 1.1
        p["lhand"] = (p["lhand"][0] + 60 * math.sin(u), p["lhand"][1] + 50 * math.cos(u))
        p["rhand"] = (p["rhand"][0] + 60 * math.sin(u + 2), p["rhand"][1] + 50 * math.cos(u + 2))
        p["curl"] = 0.6 * math.sin((t - BT0) * 2.0)
    # the beckon: fingers curl
    if BECKON + 0.3 <= t < CHARGE:
        p["rhand_t"] = "mitt" if int((t - BECKON) * 4) % 2 else "open"
    return p

# ================================================================ scene
S = M.Scene(start_body="stand", start_face="deadpan", x0=AX60 - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He makes a matrix", "0", t0=0.3)
CAM_A = cam(HX60 - 280, 0.64, fs=1560)
S.camkeys[0] = (0.0, CAM_A, 0); S.cam = CAM_A
S.background(world)
S.prop(props_main)

def pull(t, name, drawer, land, held=True):
    n0 = len(S.keys)
    S.pocket_pull(t, name, drawer, land, narrow_w=0, held=held)
    for i in range(n0, len(S.keys)):
        tk, d, dur, ease = S.keys[i]
        d2 = L.pose("stand", "deadpan", look=d.get("look", (0.0, 0.0)), tilt=d.get("tilt", 0.0))
        S.keys[i] = (tk, d2, dur, ease)
    S.keys[:] = [k for i, k in enumerate(S.keys) if i < n0 or k[0] <= t + 2.2]

# ---------------------------------------------------------------- A: THE STREET
S.read_card(T_READ, react="deadpan", lines=1)
S.set(T_TURN, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.35)
S.run_to(RUN0, AX60 + 1000 - 540, RUN_D)
S.sfx(RUN0, "whoosh", 0.03, dur=0.5)

# ---------------------------------------------------------------- B: the room
CAM_B = cam(MX + 200, 0.66, fs=1560)
S.cut(CUT_ST - FR, cam=CAM_B, x=MX - 1100 - 540)
S.set(CUT_ST - FR, "stand", "deadpan", dur=0.0, turn=0.6, look=(1.0, 0.0), lid=0.35, run=1.0)
S.xkeys.append((CUT_ST, MX - 540, SKID_D, "out")); S.x = MX - 540
S.set(CUT_ST + SKID_D * 0.4, "stand", "deadpan", dur=0.15, turn=0.6, look=(1.0, 0.0), lid=0.35, run=0.0, lean=-0.15)
S.sfx(CUT_ST + SKID_D * 0.3, "skid", 0.05)
S.set(T_US1 - 0.4, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.1), lean=0.0)
S.set(T_US1, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0))
# the keyboard
pull(PULL, "kb", lambda cr, x, y, s, t, p: None, ((KB_X0 + KB_X1) / 2, DESK_TOP))
S.sfx(KB_ON + 0.05, "clack", 0.05)
S.set(KB_ON + 0.1, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.3))
# typing
S.set(T_TYPE0 - 0.2, "type_one", "deadpan", dur=0.3, turn=0.45, look=(1.0, -0.1), lid=0.4)
t_ = T_TYPE0 + 0.15
while t_ < T99:
    r = type_rate(t_)
    S.sfx(t_, "tap", 0.035 if r < 5 else 0.03)
    t_ += 1.0 / r if r < 10 else 1.0 / 9
S.set(FAST1 - 0.2, "type", "deadpan", dur=0.3, turn=0.45, look=(1.0, -0.1), lid=0.45)
S.set(FAST2 - 0.2, "type", "deadpan", dur=0.3, turn=0.45, look=(1.0, -0.15), lid=0.3, sweat=0.3)
S.set(FAST2 + 1.2, "type", "holding_it", dur=0.6, turn=0.45, look=(1.0, -0.15), sweat=0.7, twitch=0.4)
for tk, k in LOST_KEYS: S.sfx(tk, "pop", 0.03)
S.sfx(FAST2 + 0.6, "whine", 0.015, dur=T99 - FAST2 - 0.6)
# 99%
S.set(T99 + 0.05, "type", "deadpan", dur=0.25, turn=0.45, look=(1.0, -0.15), lid=0.4, sweat=0.4)
S.set(T_LOOKUS, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0), sweat=0.2)
S.set(T_FINGER, "finger_up", "deadpan", dur=0.3, turn=0.2, look=(0.8, -0.2), lid=0.4)
S.set(ENTER - 0.08, "enter", "deadpan", dur=0.1, ease="snap", turn=0.4, look=(1.0, 0.0), lid=0.45)
S.sfx(ENTER, "clack", 0.1); S.shake(ENTER, 0.3, 6)
S.sfx(READY, "ding", 0.05)
S.set(SPILL - 0.1, "stand", "deadpan", dur=0.35, turn=0.4, look=(1.0, 0.2), lid=0.3)
S.sfx(SPILL, "whoosh", 0.05, dur=0.5)
# the room dissolves
S.sfx(WIPE0, "wind", 0.06, dur=WIPE1 - WIPE0 + 0.5); S.sfx(WIPE0, "whoosh", 0.07, dur=1.4)
S.set(WIPE0 + 0.4, "stand", "dead_stare", dur=0.5, turn=0.0, look=(0.3, -0.9))
S.camera(WIPE0, *cam(MX + 120, 0.56, fs=1540), WIPE1 - WIPE0 + 0.4, "smooth")
# ---------------------------------------------------------------- C: in the matrix
S.set(T_LOOKL - 0.15, "stand", "deadpan", dur=0.15, look=(-1.0, -0.2), lid=0.35)
S.set(T_LOOKL, "stand", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, -0.2), lid=0.35)
S.set(T_LOOKR - 0.15, "stand", "deadpan", dur=0.15, turn=-0.6, look=(1.0, -0.2), lid=0.35)
S.set(T_LOOKR, "stand", "deadpan", dur=0.4, turn=0.6, look=(1.0, -0.2), lid=0.35)
S.set(T_US2, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0))
# the cat, twice
for t0 in (CAT1, CAT2):
    for k in range(int(CAT_D / 0.2)): S.sfx(t0 + 0.2 * k, "tiptoe", 0.02)
    S.set(t0 + 0.1, "stand", "deadpan", dur=0.3, look=(-0.8, 0.9), lid=0.4)
    S.set(t0 + CAT_D * 0.5, "stand", "deadpan", dur=0.5, look=(0.8, 0.9), lid=0.4)
S.set(CAT1 + CAT_D + 0.1, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
S.sfx(CAT2 - 0.05, "zip", 0.03, dur=0.2)
S.set(CAT2 + CAT_D + 0.1, "stand", "deadpan", dur=0.4, look=(0.9, 0.6), lid=0.45)
S.set(T_US3, "stand", "dead_stare", dur=0.8, look=(0.0, 0.0), lid=0.5)
# the agent
S.sfx(AG1 - 0.05, "zip", 0.05, dur=0.25)
S.camera(AG1, *cam(MX + 420, 0.50, fs=1560), 1.2, "smooth")
S.set(T_LOOKAG - 0.15, "stand", "deadpan", dur=0.15, look=(1.0, 0.0), lid=0.35)
S.set(T_LOOKAG, "stand", "deadpan", dur=0.35, turn=0.6, look=(1.0, -0.1), lid=0.35)
for a in AGENTS[1:]:
    if a["t"] < 25.6: S.sfx(a["t"], "zip", 0.02, dur=0.15)
S.sfx(25.6, "whoosh", 0.04, dur=0.6)
S.camera(24.2, *cam(MX + 700, 0.40, fs=1560), 2.0, "smooth")
S.set(25.2, "stand", "deadpan", dur=0.5, turn=0.6, look=(1.0, -0.2), lid=0.2)
S.set(T_US4, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0))
# volley 1 + bullet time
S.sfx(THROW1, "whoosh", 0.06, dur=0.3)
S.camera(BT0, *cam(MX - 80, 0.52, fs=1560), 1.0, "smooth")
S.set(BT0, "mlean", "dead_stare", dur=1.0, lean=-0.95, look=(0.6, -0.3), lid=0.2, nowalk=1.0)
S.set(BT0 + 1.6, "mlean", "dead_stare", dur=1.0, lean=-1.02, look=(0.9, -0.6), lid=0.1, nowalk=1.0)
S.sfx(BT0, "whine", 0.03, dur=BT1 - BT0); S.sfx(BT0 + 0.05, "wind", 0.03, dur=BT1 - BT0)
S.sfx(BT1, "whoosh", 0.06, dur=0.4)
S.set(T_UP, "stand", "deadpan", dur=0.3, ease="back", lean=0.0, look=(0.0, 0.0), nowalk=0.0)
S.sfx(T_UP, "boing", 0.03)
S.set(T_US5, "stand", "dead_stare", dur=0.3, look=(0.0, 0.0))
# volley 2: stopped
S.sfx(THROW2, "whoosh", 0.06, dur=0.3)
S.camera(THROW2, *cam(MX + 300, 0.50, fs=1560), 1.0, "smooth")
S.set(STOP - 0.12, "stop_hand", "deadpan", dur=0.12, ease="snap", turn=0.3, look=(1.0, -0.2), lid=0.45)
S.sfx(STOP, "whine", 0.03, dur=FLICK - STOP)
S.set(T_LOOKCH, "stop_hand", "deadpan", dur=0.4, turn=0.4, look=(0.8, -0.5), lid=0.45, tilt=0.1)
S.set(FLICK - 0.12, "flick", "deadpan", dur=0.12, ease="snap", turn=0.3, look=(0.8, -0.4), lid=0.45)
for tl in chunk_land_times(): S.sfx(tl, "tick", 0.04)
S.set(FLICK + 0.4, "stand", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0))
# beckon -> charge -> snap
S.set(BECKON, "beckon", "deadpan", dur=0.35, turn=0.4, look=(1.0, -0.1), lid=0.4)
S.camera(CHARGE, *cam(MX + 380, 0.47, fs=1560), SNAP - CHARGE, "smooth")
for k in range(int((SNAP - CHARGE) / 0.11)): S.sfx(CHARGE + 0.11 * k, "step", 0.03)
S.set(CHARGE + 0.2, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.0), lid=0.4)
S.set(SNAP - 0.35, "snap", "deadpan", dur=0.2, turn=0.2, look=(0.0, 0.0), lid=0.45)
S.set(SNAP - 0.02, "snap_o", "deadpan", dur=0.05, ease="snap", turn=0.2, look=(0.0, 0.0), lid=0.45)
S.sfx(SNAP, "clap", 0.1)
S.sfx(BURST, "kaboom", 0.45, dur=2.4); S.shake(BURST, 1.2, 18); S.flash(BURST, 0.5, color=(0.8, 1.0, 0.85))
S.camera(BURST + 0.2, *cam(MX + 250, 0.54, fs=1560), 2.0, "smooth")
S.set(BURST + 0.2, "snap_o", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35)
S.set(T_LOWER, "stand", "dead_stare", dur=0.6, look=(0.0, 0.0))
# the cat, a third time
for k in range(int((CAT3_STOP - CAT3) / 0.2)): S.sfx(CAT3 + 0.2 * k, "tiptoe", 0.02)
S.camera(CAT3, *cam(MX + 100, 0.60, fs=1560), 1.2, "smooth")
S.set(CAT3 + 0.3, "stand", "deadpan", dur=0.4, look=(-0.6, 0.9), lid=0.4)
S.set(CAT3_STOP + 0.1, "stand", "deadpan", dur=0.4, look=(0.6, 0.9), lid=0.4, tilt=0.06)
S.sfx(CAT3_GL, "zip", 0.03, dur=0.2)
for k in range(int((CAT3_END - CAT3_OUT) / 0.2)): S.sfx(CAT3_OUT + 0.2 * k, "tiptoe", 0.02)
S.set(CAT3_OUT + 0.2, "stand", "deadpan", dur=0.6, look=(-0.7, 0.9), lid=0.4, tilt=0.0)
S.set(T_US6, "stand", "dead_stare", dur=0.35, look=(0.0, 0.0))

# ---------------------------------------------------------------- the ask
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(MX + 60, 0.64, fs=1560), 3.0)
S.blink(4.6, 8.8, 17.4, 21.0, 27.0, 31.0, 34.4, 39.4)
S.hook(hook_post)
S.overlays.insert(0, glitch_ov)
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
        S.render("day061.mp4")

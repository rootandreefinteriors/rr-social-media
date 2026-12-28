"""Day 67: TikTok @parrothaircut: "He meets Famous people." See BEATS.md.
THE CITY at sunset: he reads the card, hails a ride - a stretch limo that won't stop coming. It drives him off to the right.
THE BOULEVARD (night premiere): searchlights, FAMOUS on the hill, the red carpet, paparazzi. The bouncer: "?" is not on THE
LIST. Pixel shades (DEAL WITH IT) -> the rope comes off. The movie star (TING, finger guns, a snapshot), the pop diva (a high
note shatters his shades), the action hero walking away from explosions (cool guys don't look). An autograph book: every
famous person signs, faster and faster, until it is a tower that topples. A group selfie on a stick that keeps coming:
3-2-1, a flash so big it floors everyone famous. The photo: everyone blinked but him. The cameras turn on him; the star at
his feet reads ?. The ask on the red carpet.
"""
import sys, os, math, random
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import moves as M
import ltcd as L
import objects as O
import character as C
import cairo
from ltcd import ramp, lerp, FLOOR_Y, Track, pulse
from ink import smooth, sketch_line, draw_text, back_out

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep066_episode", os.path.join(HERE, "..", "ep066", "episode.py"))
E66 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E66)
L.render_frame = _RF; L.sign_front = _SF
E63 = E66.E63
NPC = E63.NPC

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse
INKC = (0.07, 0.07, 0.09)
RED = (0.84, 0.16, 0.18); GOLD = (1.0, 0.84, 0.35); CARPET = (0.78, 0.10, 0.14); CARPET_D = (0.60, 0.06, 0.10)
BLACK = (0.10, 0.10, 0.12); WHITE = (0.98, 0.98, 0.97)
cam = E66.cam
ST = E66.ST
R = C.HEAD_R

# ================================================================ places
AXC = ST + 300                     # where he stands in THE CITY
BV = 1100000000.0                  # THE BOULEVARD
ROPE0, ROPE1 = BV + 80, BV + 330   # velvet rope posts
BOUNCER_X = BV + 470
WALL0, WALL1 = BV + 760, BV + 2900 # step-and-repeat wall
HX1 = BV + 1100                    # him on the carpet (star + diva)
HX2 = BV + 1300                    # him for autographs / selfie / ask

# ================================================================ timeline
T_READ = 0.3
HAIL = 1.4; LIMO0 = 1.75; LIMO1 = 2.9; DOOR0 = 3.0; IN_STEP = 3.15
CUT1 = 3.45; LIMO_GO1 = 4.3
CUT2 = 4.3; LIMO_B0 = 4.3; LIMO_B1 = 5.0
CUT3 = 5.4; LIMO_LEAVE0 = 5.65; LIMO_LEAVE1 = 6.5
BOUNCE_IN = 6.0; B_LIST = 6.7; B_TAG = 7.15; B_LIST2 = 7.55; B_SHAKE = 7.9
DIG1 = 8.6                         # pixel shades (pop at DIG1 + 2.1)
SH_POP = DIG1 + 2.1; SH_ON0 = 10.95; SH_ON1 = 11.3
B_STARE = 11.35; UNHOOK = 11.85; B_WAVE = 12.1
WALK1 = 12.4; WALK1_D = 1.0
STAR_TURN = 13.5; TING = 13.85; FG_STAR = 14.3; FG_HIM = 14.8; ARM_ROUND = 15.25; SNAP = 15.55; ARM_OFF = 16.2
DIVA_IN0 = 16.3; DIVA_IN1 = 16.95; NOTE0 = 17.25; NOTE1 = 18.7; CRACK = 17.6; SHATTER = 17.9; QUIFF = 17.65
FRAMES_OFF = 18.75
BOOM1 = 19.35; HERO0 = 19.45; HERO1 = 20.85; LOOK_BOOM = 20.2; TURN_HEAD = 20.9; HAND_OFF = 21.35
WALK2 = 21.4; WALK2_D = 1.2; BOOM2 = 21.85
DIG2 = 22.8                        # the autograph book (pop at DIG2 + 2.1)
BOOK_POP = DIG2 + 2.1
LINE0 = 26.9; LINE_END = 33.15
TOPPLE = 33.3; THUD = 33.75
LOOK_BOOK = 34.0; LOOK_US1 = 34.45
DIG3 = 34.9                        # the selfie stick (pop at DIG3 + 2.1)
STICK_POP = DIG3 + 2.1; EXT1 = 37.7
PILE0 = 37.35; PILE1 = 38.2
CD0 = 38.4; FLASH = 39.8
RETRACT0 = 40.75; RETRACT1 = 41.2; PRINT0 = 41.25; PRINT1 = 41.7
CUT4 = 41.9; CUT5 = 43.4           # the photo close-up
STORM0 = 43.45; STORM1 = 45.2; STAR_Q = 44.0; LOOK_DOWN = 44.15; LOOK_US2 = 44.75; PUT_AWAY = 44.85
CUT_ASK = 45.4
T_ASK = 45.55; ASK_HOLD = 9.0
T_END = T_ASK + 6.9 + ASK_HOLD

def in_city(t): return t < CUT2 - FR
def in_bv(t): return t >= CUT2 - FR
def in_photo(t): return CUT4 - FR <= t < CUT5 - FR

# ================================================================ helpers
def _vis(cr):
    x0, y0 = cr.device_to_user(0, 0); x1, y1 = cr.device_to_user(L.W, L.H)
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def head_pt(p, dx, dy):
    """a point on a head (dx, dy in head-local px), following tilt."""
    hx, hy = p["head"]; a = p.get("tilt", 0.0)
    return (hx + dx * math.cos(a) - dy * math.sin(a), hy + dx * math.sin(a) + dy * math.cos(a))

def eye_xs(p):
    turn = p.get("turn", 0.0); lx = p.get("look", (0, 0))[0]
    out = []
    for side in (-1, 1):
        sx_, fs, vis = C._proj(side * 40, turn)
        out.append((sx_, fs, vis))
    return out

def pixel_shades(cr, p, crack=0.0, alpha=1.0, sid=67000):
    """DEAL-WITH-IT pixel shades over the eyes (head-local)."""
    hx, hy = p["head"]
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    px = 11
    for (sx_, fs, vis) in eye_xs(p):
        if not vis: continue
        w = max(0.4, fs)
        x0 = sx_ - 40 * w; x1 = sx_ + 40 * w
        cr.rectangle(x0, -46, x1 - x0, 30); cr.rectangle(x0 + px, -16, x1 - x0 - px, 11); cr.rectangle(x0 + 2 * px, -5, x1 - x0 - 3 * px, 11)
        cr.set_source_rgba(0.05, 0.05, 0.06, alpha); cr.fill()
        cr.rectangle(x0 + 8, -40, 11, 11); cr.rectangle(x0 + 19, -29, 11, 11); cr.set_source_rgba(1, 1, 1, alpha); cr.fill()
        if crack > 0.01:
            cr.move_to(sx_, -46); cr.line_to(sx_ - 10, -28); cr.line_to(sx_ + 8, -18); cr.line_to(sx_ - 4, 4)
            cr.move_to(sx_ - 10, -28); cr.line_to(x0 + 4, -20)
            cr.set_source_rgba(1, 1, 1, alpha * crack); cr.set_line_width(4); cr.stroke()
    a, b = eye_xs(p)[0][0], eye_xs(p)[1][0]
    cr.rectangle(min(a, b) - 46, -46, abs(b - a) + 92, 12); cr.set_source_rgba(0.05, 0.05, 0.06, alpha); cr.fill()
    cr.restore()

def plain_shades(cr, p, col=(0.08, 0.08, 0.1), star=False):
    hx, hy = p["head"]
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    for (sx_, fs, vis) in eye_xs(p):
        if not vis: continue
        if star:
            O.draw_star(cr, sx_, -18, 40, color=col)
        else:
            cr.save(); cr.translate(sx_, -16); cr.scale(max(0.45, fs), 1.0)
            cr.arc(0, 0, 34, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgb(*col); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    a, b = eye_xs(p)[0][0], eye_xs(p)[1][0]
    cr.move_to(min(a, b) + 28, -24); cr.line_to(max(a, b) - 28, -24); cr.set_source_rgb(*INKC); cr.set_line_width(6); cr.stroke()
    cr.restore()

def torso(cr, p, col, w_top=40, w_bot=50, sid=67100, lapels=None, extend=20):
    nk, hp = p["neck"], p["hip"]
    pts = [(nk[0] - w_top, nk[1] + 14), (nk[0] + w_top, nk[1] + 14), (hp[0] + w_bot, hp[1] + extend), (hp[0] - w_bot, hp[1] + extend)]
    sk_poly(cr, pts, 5, sid=sid, fill=col)
    if lapels:
        sk_poly(cr, [(nk[0] - 22, nk[1] + 14), (nk[0], nk[1] + 120), (nk[0] + 22, nk[1] + 14)], 4, sid=sid + 1, fill=lapels)

# ================================================================ famous people (NPC rigs + looks)
def draw_npc(cr, N, t, kind, mod=None, alpha=1.0, blur=0.0):
    p, x = N.pose_at(t)
    if mod:
        p = mod(p); p = C.constrain(p)
    s = N.s
    cr.save(); cr.translate(x, FLOOR_Y); cr.scale(s, s); cr.translate(-x, -FLOOR_Y)
    if alpha < 0.999: cr.push_group()
    if p["lfoot"][1] > FLOOR_Y - 120: L.draw_shadow(cr, x, scale=0.85)
    if blur > 0.01:
        for k in range(4):
            cr.move_to(x + 60 + 40 * k, FLOOR_Y - 900 + 180 * k); cr.line_to(x + 260 + 40 * k, FLOOR_Y - 900 + 180 * k)
        cr.set_source_rgba(0.1, 0.1, 0.12, 0.45 * blur); cr.set_line_width(7); cr.stroke()
    LOOKS[kind](cr, t, p, N)
    L.draw_grips(cr, p)
    if alpha < 0.999: cr.pop_group_to_source(); cr.paint_with_alpha(alpha)
    cr.restore()
    return p

def _guy_clothed(cr, t, p, N, clothes, head_extra=None, behind=None):
    q = dict(p); q["larm_over"] = q["rarm_over"] = 1.0
    if behind: behind(cr, q)
    C.draw_guy(cr, t, q, N.blink(t))
    if clothes: clothes(cr, q)
    C.draw_arm_over(cr, q, "l"); C.draw_arm_over(cr, q, "r")
    if head_extra: head_extra(cr, q)

def quiff(cr, p, flat=0.0):
    hx, hy = p["head"]
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    up = 1.0 - flat
    pts = [(-R * 0.95, -R * 0.45), (-R * 0.9, -R * 0.95), (-R * 0.3, -R * (1.05 + 0.5 * up)), (R * 0.6, -R * (1.1 + 0.75 * up)),
           (R * (1.15 + 0.6 * flat), -R * (0.95 + 0.45 * up)), (R * 0.95, -R * 0.5), (R * 0.4, -R * 0.75), (-R * 0.4, -R * 0.7)]
    sk_poly(cr, pts, 5, sid=67200, fill=(0.16, 0.12, 0.10))
    cr.restore()

def look_star(cr, t, p, N):
    def clothes(c, q):
        torso(c, q, WHITE, sid=67210, lapels=(0.15, 0.15, 0.17))
        nk = q["neck"]
        sk_poly(c, [(nk[0], nk[1] + 26), (nk[0] - 34, nk[1] + 8), (nk[0] - 34, nk[1] + 44)], 3, sid=67213, fill=BLACK)
        sk_poly(c, [(nk[0], nk[1] + 26), (nk[0] + 34, nk[1] + 8), (nk[0] + 34, nk[1] + 44)], 3, sid=67214, fill=BLACK)
    def hx_(c, q):
        quiff(c, q, flat=ramp(t, QUIFF, QUIFF + 0.2))
    _guy_clothed(cr, t, p, N, clothes, hx_)
    if TING <= t < TING + 0.5:
        mx, my = head_pt(p, 20 + 30 * p.get("turn", 0.0), 52)
        O.draw_sparkle(cr, mx + 40, my - 10, (t - TING) / 0.5, r=70, color=(1.0, 1.0, 1.0))

def look_hero(cr, t, p, N):
    def clothes(c, q):
        torso(c, q, (0.30, 0.38, 0.22), w_top=34, w_bot=44, sid=67220)
        nk = q["neck"]
        c.arc(nk[0], nk[1] + 14, 30, 0, math.pi); c.set_source_rgb(*WHITE); c.fill()
    def hx_(c, q):
        O.draw_headband(c, q, col=(0.85, 0.12, 0.14), sid=67225)
        hx, hy = q["head"]
        c.save(); c.translate(hx, hy); c.rotate(q.get("tilt", 0.0))
        for k in range(14):
            rr = random.Random(k)
            c.arc(rr.uniform(-60, 60), rr.uniform(55, 95), 3, 0, 2 * math.pi)
        c.set_source_rgba(0.2, 0.2, 0.2, 0.7); c.fill(); c.restore()
        # tail of the headband
        tx, ty = head_pt(q, -R * 0.98, -R * 0.5)
        sketch_line(c, [(tx, ty), (tx - 60, ty + 30 + 10 * math.sin(t * 9)), (tx - 110, ty + 50)], 14, sid=67227, amp=0.2, color=(0.85, 0.12, 0.14))
    _guy_clothed(cr, t, p, N, clothes, hx_)

def look_chef(cr, t, p, N, col=WHITE):
    def clothes(c, q):
        torso(c, q, col, sid=67230)
        nk, hp = q["neck"], q["hip"]
        for k in range(3):
            y = lerp(nk[1], hp[1], 0.25 + 0.2 * k)
            for d in (-1, 1):
                c.arc(lerp(nk[0], hp[0], 0.3) + d * 16, y, 6, 0, 2 * math.pi)
        c.set_source_rgb(*INKC); c.fill()
    def hx_(c, q):
        hx, hy = q["head"]
        c.save(); c.translate(hx, hy); c.rotate(q.get("tilt", 0.0))
        sk_rect(c, -R * 0.8, -R * 1.25, R * 0.8, -R * 0.65, 5, sid=67235, fill=WHITE)
        for dx in (-0.55, 0.0, 0.55):
            sk_circ(c, dx * R, -R * 1.6, R * 0.5, 5, sid=67236 + int(dx * 10), fill=WHITE)
        c.restore()
    _guy_clothed(cr, t, p, N, clothes, hx_)

def look_astro(cr, t, p, N, col=(0.92, 0.92, 0.94)):
    def clothes(c, q):
        torso(c, q, col, w_top=52, w_bot=58, sid=67240)
        nk, hp = q["neck"], q["hip"]
        sk_rect(c, nk[0] - 30, nk[1] + 80, nk[0] + 30, nk[1] + 140, 4, sid=67241, fill=(0.3, 0.45, 0.8))
        c.arc(nk[0] - 12, nk[1] + 100, 6, 0, 2 * math.pi); c.set_source_rgb(0.9, 0.2, 0.2); c.fill()
    def hx_(c, q):
        hx, hy = q["head"]
        c.arc(hx, hy, R * 1.38, 0, 2 * math.pi); c.set_source_rgba(0.75, 0.88, 1.0, 0.35); c.fill_preserve()
        c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke()
        c.move_to(hx - R * 0.8, hy - R * 0.9); c.curve_to(hx - R * 0.6, hy - R * 1.2, hx - R * 0.2, hy - R * 1.3, hx + R * 0.1, hy - R * 1.28)
        c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(10); c.stroke()
    _guy_clothed(cr, t, p, N, clothes, hx_)

def look_magic(cr, t, p, N, col=BLACK):
    def behind(c, q):
        nk, hp = q["neck"], q["hip"]
        sk_poly(c, [(nk[0] - 50, nk[1] + 10), (nk[0] + 50, nk[1] + 10), (hp[0] + 150, hp[1] + 230), (hp[0] - 150, hp[1] + 230)], 5,
                sid=67250, fill=(0.75, 0.10, 0.18))
    def clothes(c, q):
        torso(c, q, col, sid=67251, lapels=WHITE)
    def hx_(c, q):
        hx, hy = q["head"]
        c.save(); c.translate(hx, hy); c.rotate(q.get("tilt", 0.0) - 0.08)
        sk_rect(c, -R * 1.15, -R * 0.95, R * 1.15, -R * 0.78, 5, sid=67252, fill=BLACK)
        sk_rect(c, -R * 0.72, -R * 2.1, R * 0.72, -R * 0.9, 5, sid=67253, fill=BLACK)
        c.rectangle(-R * 0.72, -R * 1.12, R * 1.44, R * 0.16); c.set_source_rgb(0.75, 0.10, 0.18); c.fill()
        c.restore()
    _guy_clothed(cr, t, p, N, clothes, hx_, behind)

def look_boxer(cr, t, p, N, col=(0.85, 0.12, 0.14)):
    def clothes(c, q):
        hp = q["hip"]
        sk_rect(c, hp[0] - 62, hp[1] - 40, hp[0] + 62, hp[1] + 10, 5, sid=67260, fill=GOLD)
        sk_circ(c, hp[0], hp[1] - 15, 28, 4, sid=67261, fill=(1.0, 0.95, 0.6))
    def hx_(c, q):
        for hd in ("lhand", "rhand"):
            x, y = q[hd]; sk_circ(c, x, y, 40, 5, sid=67262 + (hd == "rhand"), fill=col)
    _guy_clothed(cr, t, p, N, clothes, hx_)

def look_rocker(cr, t, p, N, col=BLACK):
    def clothes(c, q):
        torso(c, q, col, sid=67270, lapels=(0.25, 0.25, 0.28))
    def hx_(c, q):
        hx, hy = q["head"]
        c.save(); c.translate(hx, hy); c.rotate(q.get("tilt", 0.0))
        pts = []
        for k in range(9):
            a = -2.6 + k * 0.65 / 1.0 * (5.2 / 5.2) * 0.65 / 0.65 * (1.0)
        for k in range(8):
            a = math.pi + 0.15 + k * (math.pi - 0.3) / 7
            pts.append((math.cos(a) * R * 0.98, math.sin(a) * R * 0.98))
            a2 = a + (math.pi - 0.3) / 14
            pts.append((math.cos(a2) * R * 1.75, math.sin(a2) * R * 1.75))
        pts.append((R * 0.98, -R * 0.15))
        sk_poly(c, pts, 5, sid=67272, fill=(0.12, 0.10, 0.12))
        c.restore()
        plain_shades(c, q, col=(0.9, 0.15, 0.25), star=True)
    _guy_clothed(cr, t, p, N, clothes, hx_)

def look_diva(cr, t, p, N, hair=(0.98, 0.82, 0.40), dress=(0.62, 0.20, 0.70)):
    hx, hy = p["head"]
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    sk_ell(cr, 0, -R * 0.15, R * 1.9, R * 1.65, 6, sid=67280, fill=hair)
    cr.restore()
    O.draw_mom(cr, t, p, N.blink(t), s=1.0, hair=hair, dress=dress, bun=False)
    nk, hp = p["neck"], p["hip"]
    for k in range(10):
        rr = random.Random(k * 7 + 1)
        u = rr.random(); v = rr.uniform(-1, 1)
        x = lerp(nk[0], hp[0], u) + v * lerp(26, 90, u); y = lerp(nk[1] + 30, hp[1] + 130, u)
        O.draw_star(cr, x, y, 9 + 4 * abs(math.sin(t * 6 + k)), color=(1.0, 1.0, 0.85))
    plain_shades(cr, p, col=(0.85, 0.35, 0.65))

def look_queen(cr, t, p, N):
    O.draw_mom(cr, t, p, N.blink(t), s=1.0, hair=(0.85, 0.85, 0.88), dress=(0.40, 0.20, 0.62), bun=True)
    hx, hy = p["head"]
    cr.save(); cr.translate(hx, hy - R - 40); cr.rotate(p.get("tilt", 0.0))
    sk_poly(cr, [(-60, 10), (-64, -50), (-32, -20), (0, -62), (32, -20), (64, -50), (60, 10)], 4, sid=67290, fill=GOLD)
    for x in (-32, 0, 32): cr.arc(x, -6, 7, 0, 2 * math.pi)
    cr.set_source_rgb(0.8, 0.1, 0.2); cr.fill()
    cr.restore()

def look_bouncer(cr, t, p, N):
    def clothes(c, q):
        torso(c, q, BLACK, w_top=58, w_bot=56, sid=67300)
        nk = q["neck"]
        draw_text(c, "STAFF", nk[0], nk[1] + 120, 34, color=(240, 240, 240))
    def hx_(c, q):
        plain_shades(c, q)
        if t < UNHOOK + 0.2 or True:
            lh = q["lhand"]
            if q.get("lhand_t") == "grip":
                sk_rect(c, lh[0] - 85, lh[1] - 230, lh[0] + 85, lh[1] - 10, 5, sid=67301, fill=(0.75, 0.6, 0.4))
                sk_rect(c, lh[0] - 70, lh[1] - 205, lh[0] + 70, lh[1] - 25, 3, sid=67302, fill=WHITE)
                draw_text(c, "THE LIST", lh[0], lh[1] - 178, 28, color=(30, 30, 40))
                for k in range(4):
                    c.move_to(lh[0] - 55, lh[1] - 140 + 28 * k); c.line_to(lh[0] + 50 - 15 * (k % 2), lh[1] - 140 + 28 * k)
                c.set_source_rgb(0.4, 0.4, 0.45); c.set_line_width(3); c.stroke()
    _guy_clothed(cr, t, p, N, clothes, hx_)

LOOKS = dict(star=look_star, hero=look_hero, chef=look_chef, astro=look_astro, magic=look_magic, boxer=look_boxer,
             rocker=look_rocker, diva=look_diva, queen=look_queen, bouncer=look_bouncer,
             chef2=lambda c, t, p, N: look_chef(c, t, p, N, col=(0.95, 0.88, 0.70)),
             boxer2=lambda c, t, p, N: look_boxer(c, t, p, N, col=(0.2, 0.4, 0.85)),
             rocker2=lambda c, t, p, N: look_rocker(c, t, p, N, col=(0.45, 0.10, 0.12)),
             diva2=lambda c, t, p, N: look_diva(c, t, p, N, hair=(0.30, 0.15, 0.10), dress=(0.95, 0.75, 0.20)),
             magic2=lambda c, t, p, N: look_magic(c, t, p, N, col=(0.25, 0.20, 0.45)),
             astro2=lambda c, t, p, N: look_astro(c, t, p, N, col=(0.95, 0.65, 0.30)))

# poses for NPCs + him
def P_(name, **kw): L.POSES[name] = kw
P_("hail", relb=(660, 760), rhand=(690, 600), rhand_t="open")
P_("fingergun_l", lelb=(400, 880), lhand=(280, 860), lhand_t="point", relb=(680, 880), rhand=(800, 860), rhand_t="point")
P_("fingergun_r", relb=(680, 880), rhand=(800, 860), rhand_t="point", lelb=(470, 980), lhand=(560, 930), lhand_t="point")
P_("fingergun_both_l", lelb=(400, 880), lhand=(270, 860), lhand_t="point", relb=(560, 960), rhand=(420, 920), rhand_t="point")
P_("list_hold", lelb=(450, 1000), lhand=(470, 920), lhand_t="grip")
P_("list_point", lelb=(450, 1000), lhand=(470, 920), lhand_t="grip", relb=(560, 900), rhand=(420, 870), rhand_t="point")
P_("unhook", lelb=(450, 1000), lhand=(470, 920), lhand_t="grip", relb=(470, 1050), rhand=(370, 1100), rhand_t="grip", lean=-0.12)
P_("usher", relb=(380, 900), rhand=(260, 880), rhand_t="open", lelb=(450, 1000), lhand=(470, 920), lhand_t="grip")
P_("diva_pose", lelb=(420, 860), lhand=(470, 720), lhand_t="open", relb=(660, 980), rhand=(600, 1110), rhand_t="open")
P_("diva_sing", lelb=(400, 820), lhand=(330, 660), lhand_t="open", relb=(680, 820), rhand=(750, 660), rhand_t="open")
P_("flex", lelb=(400, 820), lhand=(440, 680), lhand_t="fist", relb=(680, 820), rhand=(640, 680), rhand_t="fist")
P_("sign_l", lelb=(430, 940), lhand=(300, 900), lhand_t="grip")
P_("book_out", relb=(690, 960), rhand=(740, 950), rhand_t="open")
P_("book_strain", relb=(690, 1000), rhand=(740, 1010), rhand_t="open", lelb=(600, 1000), lhand=(700, 1000), lhand_t="open", lean=-0.04)
P_("tower_hold", relb=(670, 1000), rhand=(760, 960), rhand_t="open", lelb=(560, 980), lhand=(740, 1080), lhand_t="open")
P_("selfie", relb=(650, 760), rhand=(640, 600), rhand_t="grip")
P_("photo_hold", lelb=(460, 990), lhand=(500, 960), relb=(620, 990), rhand=(580, 960), lhand_t="grip", rhand_t="grip")
P_("arm_round_l", lelb=(430, 820), lhand=(300, 780), lhand_t="open")

# ---------------------------------------------------------------- the cast
def mk(kind, x0, body="stand", face="deadpan", s=1.0, **kw):
    N = NPC(x0, body, face, s=s, hair="bald", **kw); N.kind = kind; return N

# the bouncer
BO = mk("bouncer", BOUNCER_X + 700, "list_hold", "deadpan", s=1.12, turn=-0.6, look=(-1.0, 0.0), lid=0.4)
BO.move(BOUNCE_IN, BOUNCER_X, 0.55, ease="out")
BO.key(B_LIST, "list_hold", "deadpan", dur=0.25, turn=-0.3, look=(-0.2, 0.9), lid=0.5)
BO.key(B_TAG, "list_point", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, 0.3), lid=0.45)
BO.key(B_LIST2, "list_hold", "deadpan", dur=0.25, turn=-0.3, look=(-0.2, 0.9), lid=0.5)
BO.key(B_SHAKE, "list_hold", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, 0.0), lid=0.45)
BO.key(B_STARE, "list_hold", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, -0.1), lid=0.2, brow=0.3)
BO.key(UNHOOK, "unhook", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.4), lid=0.45)
BO.key(B_WAVE, "usher", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.45)
BO.key(WALK1 + 0.9, "arms_crossed", "deadpan", dur=0.4, turn=-0.3, look=(-0.4, 0.0), lid=0.45)
BO.key(FLASH, "lie_back", "dizzy", dur=0.15, ease="snap")
BO.blinks = [9.0, 14.0, 26.0, 31.0]
BO.done()
def bouncer_hook(p, t):
    if B_SHAKE <= t < B_SHAKE + 0.7:
        d = 14 * math.sin((t - B_SHAKE) * 26) * (1 - (t - B_SHAKE) / 0.7)
        p["head"] = (p["head"][0] + d, p["head"][1]); p["look"] = (p["look"][0] + d / 30, p["look"][1])
    return p

# the movie star at the wall
STAR = mk("star", BV + 1450, "hands_hips", "smug", turn=0.0, look=(0.0, 0.0), lid=0.3)
STAR.key(STAR_TURN, "hands_hips", "smug", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.3)
STAR.key(TING - 0.1, "hands_hips", "happy", dur=0.2, turn=-0.4, look=(-0.6, 0.0), smile=0.9, mouth="grin", eyes="normal", lid=0.3)
STAR.key(FG_STAR, "fingergun_l", "smug", dur=0.2, ease="back", turn=-0.6, look=(-1.0, 0.0), lid=0.3, smile=0.7)
STAR.key(ARM_ROUND, "arm_round_l", "happy", dur=0.3, turn=0.0, look=(0.0, 0.0), smile=0.9, mouth="grin", eyes="normal")
STAR.move(ARM_ROUND, HX1 + 250, 0.3, ease="out")
STAR.key(ARM_OFF, "hands_hips", "smug", dur=0.3, turn=0.3, look=(0.5, 0.0), lid=0.3)
STAR.move(ARM_OFF + 0.1, HX1 + 420, 0.4, ease="out")
STAR.key(NOTE0 + 0.1, "stand", "shocked", dur=0.15, turn=0.5, look=(1.0, -0.2), eyescale=1.15)
STAR.key(NOTE1, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, 0.0), lid=0.5)
STAR.key(BOOM1 + 0.15, "stand", "shocked", dur=0.15, turn=-0.6, look=(-1.0, -0.2), eyescale=1.15)
STAR.move(BOOM1 + 0.3, HX2 + 520, 0.8, ease="out")
STAR.key(BOOM1 + 0.9, "hands_hips", "smug", dur=0.3, turn=-0.4, look=(-1.0, 0.0), lid=0.3)
# signs first: steps to the signing spot
SIGN_X = HX2 + 450
STAR.key(BOOK_POP + 0.2, "stand", "smug", dur=0.2, turn=-0.6, look=(-1.0, 0.2), lid=0.3)
STAR.move(BOOK_POP + 0.1, SIGN_X, 0.15)
SIGNS = []                         # (t0, t1, who) scribble windows (+ pages)
def sign_at(N, t0, d, who):
    N.key(t0, "sign_l", "deadpan", dur=0.12, turn=-0.6, look=(-1.0, 0.5), lid=0.4)
    N.key(t0 + d, "stand", "deadpan", dur=0.1, turn=-0.6, look=(-1.0, 0.0), lid=0.4)
    SIGNS.append((t0, t0 + d, N))
sign_at(STAR, 25.15, 0.45, "star")
STAR.move(25.7, HX2 - 520, 0.6, ease="smooth")
STAR.key(25.75, "stand", "smug", dur=0.2, turn=-0.6, look=(-1.0, 0.0), lid=0.3)
STAR.key(26.4, "hands_hips", "smug", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.3)

# the pop diva
DIVA = mk("diva", BV + 2700, "diva_pose", "smug", turn=-0.6, look=(-1.0, 0.0), lid=0.25, smile=0.3)
DIVA.move(DIVA_IN0, HX1 + 800, DIVA_IN1 - DIVA_IN0, ease="out")
DIVA.key(DIVA_IN1, "diva_pose", "smug", dur=0.25, turn=-0.3, look=(-0.6, 0.0), lid=0.25, smile=0.3)
DIVA.key(NOTE0, "diva_sing", "singing", dur=0.25, ease="back", turn=-0.4, mouth="o", open=0.9, eyes="closed")
DIVA.key(NOTE1, "diva_pose", "smug", dur=0.3, turn=-0.5, look=(-1.0, 0.0), lid=0.25, smile=0.4)
DIVA.key(BOOM1 + 0.15, "diva_pose", "shocked", dur=0.15, turn=-0.5, look=(-1.0, -0.2), eyescale=1.15)
DIVA.move(BOOM1 + 0.3, HX2 + 800, 0.8, ease="out")
DIVA.key(BOOM1 + 0.9, "diva_pose", "smug", dur=0.3, turn=-0.4, look=(-1.0, 0.0), lid=0.25, smile=0.3)
DIVA.move(25.65, SIGN_X, 0.25)
sign_at(DIVA, 25.95, 0.4, "diva")
DIVA.move(26.4, HX2 - 760, 0.6, ease="smooth")
DIVA.key(27.05, "diva_pose", "smug", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.25, smile=0.3)

# the action hero
HERO = mk("hero", BV - 250, "stand", "deadpan", s=1.06, turn=0.6, look=(1.0, 0.0), lid=0.45, brow=-0.3)
HERO.move(HERO0, HX1 - 260, HERO1 - HERO0, ease="out")
HERO.key(TURN_HEAD - 0.2, "stand", "deadpan", dur=0.25, turn=0.4, look=(1.0, 0.0), lid=0.45, brow=-0.3,
         relb=(680, 760), rhand=(780, 640), rhand_t="open")
HERO.key(HAND_OFF, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.0), lid=0.45, brow=-0.3)
HERO.move(WALK2, HX2 - 240, WALK2_D, ease="smooth")
HERO.key(WALK2 + WALK2_D + 0.1, "arms_crossed", "deadpan", dur=0.3, turn=0.3, look=(0.6, 0.0), lid=0.45, brow=-0.3)
HERO.move(26.25, SIGN_X, 0.35)
HERO.key(26.25, "stand", "deadpan", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.45, brow=-0.3)
sign_at(HERO, 26.62, 0.3, "hero")
HERO.move(26.95, HX2 - 1000, 0.6, ease="smooth")
HERO.key(27.6, "arms_crossed", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.45, brow=-0.3)
HERO.blinks = [24.0, 29.0]

# the line: famous people, faster and faster
LINE_KINDS = ["chef", "astro", "magic", "boxer", "queen", "rocker", "diva2", "chef2", "astro2", "boxer2", "magic2", "rocker2"]
LINE = []
tt = LINE0; k = 0
while True:
    g = max(0.12, 0.62 * 0.87 ** k)
    if tt + g > LINE_END: break
    kind = LINE_KINDS[k % len(LINE_KINDS)]
    a = min(0.45, g * 0.9); sd = max(0.08, min(0.45, g * 0.6)); lv = max(0.22, min(0.6, g))
    N = mk(kind, HX2 + 1500, "stand", "deadpan", s=1.0, turn=-0.6, look=(-1.0, 0.0), lid=0.4)
    N.move(tt, SIGN_X, a, ease="out", run=1.0 if g < 0.4 else 0.0)
    sign_at(N, tt + a, sd, kind)
    N.move(tt + a + sd, HX2 - 1700, lv, ease="inn", run=1.0)
    N.t_on, N.t_off, N.g = tt, tt + a + sd + lv, g
    N.blinks = []
    N.done(); LINE.append(N)
    tt += g; k += 1
N_LINE = len(LINE)

for N_ in (STAR, DIVA, HERO): pass

# the crowd for the selfie: the three + six more
CROWD_SPOTS = {"star": -300, "diva": -560, "hero": -820, "chef": 300, "astro": 560, "magic": 820, "boxer": 1080,
               "queen": -1080, "rocker": 1340}
STAR.move(PILE0, HX2 + CROWD_SPOTS["star"], PILE1 - PILE0, ease="out")
STAR.key(PILE1 - 0.1, "fingergun_r", "smug", dur=0.25, ease="back", turn=0.3, look=(0.3, -0.6), lid=0.3, smile=0.7)
DIVA.move(PILE0, HX2 + CROWD_SPOTS["diva"], PILE1 - PILE0, ease="out")
DIVA.key(PILE1 - 0.1, "diva_pose", "smug", dur=0.25, turn=0.3, look=(0.3, -0.6), lid=0.25, smile=0.5)
HERO.move(PILE0, HX2 + CROWD_SPOTS["hero"], PILE1 - PILE0, ease="out")
HERO.key(PILE1 - 0.1, "flex", "deadpan", dur=0.25, ease="back", turn=0.3, look=(0.3, -0.6), lid=0.45, brow=-0.3)
CROWD = []
for kind in ("chef", "astro", "magic", "boxer", "queen", "rocker"):
    N = mk(kind, HX2 + (2200 if CROWD_SPOTS[kind] > 0 else -2200), "stand", "happy", turn=0.0, look=(0.0, -0.5), smile=0.6)
    N.move(PILE0 + 0.05 * len(CROWD), HX2 + CROWD_SPOTS[kind], PILE1 - PILE0, ease="out", run=1.0)
    body = {"chef": "thumbs_up", "astro": "wave", "magic": "present", "boxer": "cheer", "queen": "wave_left", "rocker": "point_up"}[kind]
    N.key(PILE1 - 0.05, body, "happy", dur=0.25, ease="back", turn=0.2 * (1 if CROWD_SPOTS[kind] < 0 else -1), look=(0.0, -0.6), smile=0.7,
          eyes="normal")
    CROWD.append(N)
# the flash floors everyone famous
for i, N in enumerate([STAR, DIVA, HERO] + CROWD):
    N.key(FLASH + 0.05, "lie_back" if i % 2 == 0 else "sit_floor", "dizzy", dur=0.12, ease="snap")
    N.key(CUT5 - FR, "lie_back" if i % 2 == 0 else "sit_floor", "dizzy", dur=0.0)
    N.key(T_ASK, "lie_back" if i % 2 == 0 else "sit_floor", "dizzy", dur=0.0)
    N.move(CUT_ASK - FR, HX2 + [-760, -1000, -1250, 620, 880, 1140, 1400, -1500, 1650][i], 0.001, walk=False)
    N.blinks = getattr(N, "blinks", [])
for N in [STAR, DIVA, HERO] + CROWD + [BO]:
    N.K.sort(key=lambda k: k[0]); N.X.sort(key=lambda k: k[0]); N.done()

def star_vis(t): return in_bv(t) and t >= CUT3 - FR
def diva_vis(t): return t >= DIVA_IN0
def hero_vis(t): return t >= HERO0

# ================================================================ THE BOULEVARD (world)
NIGHT = [(0.10, 0.10, 0.22), (0.14, 0.13, 0.30), (0.20, 0.16, 0.36), (0.30, 0.20, 0.40)]

def searchlights(cr, t, vx0, vx1, vy0):
    if t >= FLASH: return
    for k, bx in enumerate((BV - 400, BV + 1500, BV + 3200)):
        a = -math.pi / 2 + 0.45 * math.sin(t * 0.9 + k * 2.1)
        L_ = 4000
        x0, y0 = bx, FLOOR_Y - 1700
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx
        cr.move_to(x0 - nx * 30, y0 - ny * 30); cr.line_to(x0 + dx * L_ - nx * 260, y0 + dy * L_ - ny * 260)
        cr.line_to(x0 + dx * L_ + nx * 260, y0 + dy * L_ + ny * 260); cr.line_to(x0 + nx * 30, y0 + ny * 30); cr.close_path()
        cr.set_source_rgba(1.0, 0.97, 0.8, 0.13); cr.fill()

def famous_sign(cr, t, vx0, vx1):
    cx = (vx0 + vx1) / 2
    hx = cx - (cx - (BV + 900)) * 0.12
    hy = FLOOR_Y - 1250
    cr.move_to(hx - 1700, hy + 500); cr.curve_to(hx - 900, hy - 420, hx + 700, hy - 480, hx + 1700, hy + 500); cr.close_path()
    cr.set_source_rgb(0.16, 0.12, 0.26); cr.fill()
    letters = "FAMOUS"
    for i, ch in enumerate(letters):
        lx = hx - 780 + i * 150; ly = hy - 120 + 40 * abs(i - 2.5) / 2.5
        if False:
            u = min(1.0, (t - FLASH - 0.6) / 0.5)
            cr.save(); cr.translate(lx + 90, ly + 60); cr.rotate(1.45 * u * u); cr.translate(-(lx + 90), -(ly + 60))
            draw_text(cr, ch, lx, ly, 150, color=(240, 240, 235)); cr.restore()
        else:
            draw_text(cr, ch, lx, ly, 150, color=(240, 240, 235))

def theatre(cr, t, a, b):
    x0, x1 = BV + 500, BV + 3200
    if b < x0 or a > x1: return
    sk_rect(cr, x0, FLOOR_Y - 2100, x1, FLOOR_Y, 7, sid=67400, fill=(0.55, 0.12, 0.16))
    for k in range(5):
        sk_rect(cr, x0 + 80 + k * 540, FLOOR_Y - 2050, x0 + 160 + k * 540, FLOOR_Y, 4, sid=67401 + k, fill=(0.45, 0.08, 0.12))
    # marquee
    mx0, mx1, my0, my1 = x0 + 250, x1 - 250, FLOOR_Y - 1700, FLOOR_Y - 1330
    sk_rect(cr, mx0, my0, mx1, my1, 7, sid=67410, fill=(0.98, 0.95, 0.85))
    draw_text(cr, "PREMIERE TONIGHT", (mx0 + mx1) / 2, (my0 + my1) / 2 - 60, 120, color=(40, 30, 40))
    draw_text(cr, "STARRING: EVERYONE", (mx0 + mx1) / 2, (my0 + my1) / 2 + 80, 74, color=(200, 30, 40))
    on = t < FLASH or t > FLASH + 1.2
    for i in range(int((mx1 - mx0) // 70) + 1):
        for yy in (my0 - 26, my1 + 26):
            x = mx0 + i * 70
            lit = on and ((i + int(t * 6)) % 3 != 0)
            cr.arc(x, yy, 13, 0, 2 * math.pi); cr.set_source_rgb(*((1.0, 0.92, 0.5) if lit else (0.5, 0.45, 0.3))); cr.fill()

def step_repeat(cr, t, a, b):
    if b < WALL0 or a > WALL1: return
    sk_rect(cr, WALL0, FLOOR_Y - 1100, WALL1, FLOOR_Y, 6, sid=67420, fill=(0.97, 0.97, 0.96))
    for i in range(int((WALL1 - WALL0) // 260)):
        for j in range(4):
            x = WALL0 + 130 + i * 260 + (130 if j % 2 else 0); y = FLOOR_Y - 980 + j * 260
            if x > WALL1 - 60: continue
            if (i + j) % 2 == 0:
                O.draw_star(cr, x, y, 38, color=(0.95, 0.75, 0.25))
            else:
                draw_text(cr, "PREMIERE", x, y, 30, color=(150, 40, 60))

def walk_star(cr, x, y, q=0.0, sid=67430):
    sk_rect(cr, x - 160, y - 95, x + 160, y + 95, 4, sid=sid, fill=(0.22, 0.20, 0.22))
    O.draw_star(cr, x, y + 4, 92, color=(0.95, 0.62, 0.68))
    cr.save(); cr.translate(x, y + 4)
    pts = [((92 if k % 2 == 0 else 41) * math.cos(-math.pi / 2 + k * math.pi / 5), (92 if k % 2 == 0 else 41) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    cr.move_to(*pts[0])
    for pt in pts[1:]: cr.line_to(*pt)
    cr.close_path(); cr.set_source_rgb(0.85, 0.65, 0.25); cr.set_line_width(5); cr.stroke(); cr.restore()
    if q > 0.01:
        draw_text(cr, "?", x, y + 10, 84, color=(120, 90, 30), alpha=min(1.0, q))

def boom_bg(cr, t, t0, x, y, rmax, sid):
    u = t - t0
    if u < 0 or u > 2.2: return
    r = rmax * back_out(min(1.0, u / 0.35), 1.4)
    a = 1.0 - ramp(u, 0.9, 1.6)
    for k in range(4):
        O.draw_smoke_puff(cr, x + (k - 1.5) * r * 0.5, y - r * 0.4 - 220 * u, r * 0.45, alpha=0.6 * (1 - ramp(u, 1.2, 2.2)), dark=0.6)
    if a > 0.02:
        O.draw_boom(cr, x, y, r, t, sid=sid, alpha=a)

def boulevard(cr, t):
    vx0, vy0, vx1, vy1 = _vis(cr)
    a, b = vx0 - 50, vx1 + 50
    y = FLOOR_Y - 600; k = 0
    while y > vy0 - 900:
        cr.rectangle(a, y - 900, b - a, 901); cr.set_source_rgb(*NIGHT[min(len(NIGHT) - 1, k)]); cr.fill()
        y -= 900; k += 1
    for i in range(int(a // 170) - 1, int(b // 170) + 2):
        rr = random.Random(i)
        sx, sy = i * 170 + rr.uniform(0, 120), FLOOR_Y - 1800 - rr.uniform(0, 2200)
        if sy > vy0 - 10:
            cr.arc(sx, sy, rr.uniform(3, 7), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.9, 0.8); cr.fill()
    searchlights(cr, t, a, b, vy0)
    famous_sign(cr, t, a, b)
    # far buildings left + right of the theatre
    for i in range(int((a - BV) // 600) - 1, int((b - BV) // 600) + 2):
        bx = BV + i * 600; hh = 820 + 180 * ((i * 5) % 3)
        cr.rectangle(bx, FLOOR_Y - hh, 520, hh); cr.set_source_rgb(0.18, 0.15, 0.28); cr.fill()
        for r in range(int(hh // 200) - 1):
            for c in range(3):
                if (r + c + i) % 3: cr.rectangle(bx + 60 + c * 150, FLOOR_Y - hh + 90 + r * 200, 70, 100)
        cr.set_source_rgba(1.0, 0.85, 0.45, 0.6); cr.fill()
    theatre(cr, t, a, b)
    boom_bg(cr, t, BOOM1, BV + 250, FLOOR_Y - 420, 520, 67450)
    boom_bg(cr, t, BOOM2, BV - 100, FLOOR_Y - 560, 820, 67460)
    step_repeat(cr, t, a, b)
    for x in (BV - 1500, BV - 650):
        if a - 500 < x < b + 500: O.draw_palm(cr, x, t, h=1150, sid=67470 + int(x - BV) % 7)
    # carpet + sidewalk + road
    cr.rectangle(a, FLOOR_Y, b - a, 170); cr.set_source_rgb(*CARPET); cr.fill()
    cr.rectangle(a, FLOOR_Y + 150, b - a, 20); cr.set_source_rgb(*CARPET_D); cr.fill()
    cr.rectangle(a, FLOOR_Y + 170, b - a, 300); cr.set_source_rgb(0.42, 0.40, 0.42); cr.fill()
    for i in range(int((a - BV) // 520) - 1, int((b - BV) // 520) + 2):
        x = BV + 100 + i * 520
        walk_star(cr, x, FLOOR_Y + 320, q=0.0, sid=67430 + (i % 5))
    cr.rectangle(a, FLOOR_Y + 470, b - a, 40); cr.set_source_rgb(0.55, 0.55, 0.55); cr.fill()
    cr.rectangle(a, FLOOR_Y + 510, b - a, max(600, vy1 - FLOOR_Y)); cr.set_source_rgb(0.16, 0.16, 0.19); cr.fill()
    sketch_line(cr, [(a, FLOOR_Y), (b, FLOOR_Y)], 5, sid=67480, amp=0.3)
    # his star (under the ask spot): ? appears at STAR_Q
    if t >= STAR_Q:
        walk_star(cr, HX2 + 0, FLOOR_Y + 320, q=ramp(t, STAR_Q, STAR_Q + 0.3), sid=67490)
        if t < STAR_Q + 0.6:
            O.draw_sparkle(cr, HX2 + 60, FLOOR_Y + 260, (t - STAR_Q) / 0.6, r=110, color=(1.0, 0.95, 0.6))

def rope(cr, t):
    """velvet rope on two brass posts; unhooked at UNHOOK (the right end drops)."""
    for x in (ROPE0, ROPE1):
        sk_rect(cr, x - 12, FLOOR_Y - 330, x + 12, FLOOR_Y, 4, sid=67500 + (x > ROPE0), fill=GOLD)
        sk_circ(cr, x, FLOOR_Y - 345, 22, 4, sid=67502 + (x > ROPE0), fill=GOLD)
        sk_ell(cr, x, FLOOR_Y - 6, 50, 14, 4, sid=67504 + (x > ROPE0), fill=GOLD)
    u = ramp(t, UNHOOK, UNHOOK + 0.35)
    end = lerp((ROPE1, FLOOR_Y - 320), (ROPE0 + 60, FLOOR_Y - 20), u)
    mid = lerp(((ROPE0 + ROPE1) / 2, FLOOR_Y - 230), (ROPE0 + 20, FLOOR_Y - 140), u)
    sketch_line(cr, [(ROPE0, FLOOR_Y - 320), mid, end], 22, sid=67506, amp=0.2, color=INKC)
    sketch_line(cr, [(ROPE0, FLOOR_Y - 320), mid, end], 14, sid=67507, amp=0.2, color=(0.6, 0.08, 0.14))

# ================================================================ the limo
LIMO_L = 4300; LIMO_H = 560; DOOR_OFF = 1150    # door centre = front - DOOR_OFF
def stretch_limo(cr, xf, yb, door=0.0, sid=67600):
    """a very long black limo facing right; xf = front bumper x, yb = road under the wheels."""
    x0 = xf - LIMO_L
    sk_poly(cr, [(x0, yb - 120), (x0, yb - 380), (x0 + 240, yb - LIMO_H), (xf - 520, yb - LIMO_H), (xf - 300, yb - 400),
                 (xf, yb - 360), (xf, yb - 120)], 7, sid=sid, fill=(0.08, 0.08, 0.10))
    n = int((LIMO_L - 900) // 330)
    for k in range(n):
        wx = x0 + 300 + k * 330
        sk_rect(cr, wx, yb - LIMO_H + 40, wx + 260, yb - 400, 4, sid=sid + 1 + k % 5, fill=(0.30, 0.34, 0.42))
    sketch_line(cr, [(x0 + 10, yb - 300), (xf - 10, yb - 300)], 6, sid=sid + 8, color=(0.75, 0.76, 0.8))
    sk_rect(cr, xf - 40, yb - 340, xf, yb - 290, 4, sid=sid + 9, fill=(1.0, 0.95, 0.7))
    for wx in (x0 + 450, xf - 550):
        cr.arc(wx, yb - 110, 110, 0, 2 * math.pi); cr.set_source_rgb(0.05, 0.05, 0.06); cr.fill()
        cr.arc(wx, yb - 110, 45, 0, 2 * math.pi); cr.set_source_rgb(0.7, 0.7, 0.72); cr.fill()
    dx = xf - DOOR_OFF
    if door > 0.01:
        sk_rect(cr, dx - 150, yb - LIMO_H + 30, dx + 150, yb - 130, 4, sid=sid + 10, fill=(0.02, 0.02, 0.03))
        w = 300 * (1 - 0.75 * door)
        sk_poly(cr, [(dx - 150, yb - LIMO_H + 30), (dx - 150 - w * 0.25, yb - LIMO_H + 10), (dx - 150 - w * 0.25, yb - 110),
                     (dx - 150, yb - 130)], 5, sid=sid + 11, fill=(0.12, 0.12, 0.14))
    else:
        sketch_line(cr, [(dx - 150, yb - LIMO_H + 30), (dx - 150, yb - 130), (dx + 150, yb - 130), (dx + 150, yb - LIMO_H + 30)], 4,
                    sid=sid + 12, color=(0.3, 0.3, 0.35))

ROAD_C = FLOOR_Y + 380              # the city road (in front of the sidewalk)
ROAD_B = FLOOR_Y + 600              # the boulevard road
def limo_city_x(t):
    if t < LIMO0: return None
    if t < LIMO1:
        u = ramp(t, LIMO0, LIMO1, "out")
        return lerp(AXC - 1600, AXC + DOOR_OFF, u)
    if t < CUT1 - FR: return AXC + DOOR_OFF
    u = (t - CUT1) / (LIMO_GO1 - CUT1)
    return AXC + DOOR_OFF + 3600 * u * u
def limo_bv_x(t):
    if t < LIMO_B0 - FR: return None
    if t < LIMO_B1: return lerp(BV - 2800, BV - 200 + DOOR_OFF, ramp(t, LIMO_B0, LIMO_B1, "out"))
    if t < LIMO_LEAVE0: return BV - 200 + DOOR_OFF
    u = (t - LIMO_LEAVE0) / (LIMO_LEAVE1 - LIMO_LEAVE0)
    if u > 1.6: return None
    return BV - 200 + DOOR_OFF + 4200 * u * u

# ================================================================ the book (autographs)
BOOK_H0, BOOK_H1 = 46, 1300
N_SIG = len(SIGNS)
SIGNS.sort(key=lambda s: s[0])
def n_signed(t):
    n = 0.0
    for (a, b, _) in SIGNS:
        if t >= b: n += 1
        elif t > a: n += (t - a) / (b - a)
    return n
def book_h(t):
    return BOOK_H0 + (BOOK_H1 - BOOK_H0) * (n_signed(t) / N_SIG) ** 1.5
SET_DOWN = None
for (a_, b_, _) in SIGNS:
    if book_h(b_) > 250: SET_DOWN = b_ + 0.02; break
BOOK_X = HX2 + 200                  # the tower stands here once it's set down

def book_stack(cr, x, ybot, h, w=220, ang=0.0, sid=67700, sigs=0):
    cr.save(); cr.translate(x, ybot); cr.rotate(ang)
    sk_rect(cr, -w / 2, -h, w / 2, 0, 5, sid=sid, fill=(0.99, 0.98, 0.93))
    rr = random.Random(sid)
    cols = [(0.85, 0.15, 0.2), (0.15, 0.3, 0.8), (0.1, 0.1, 0.1), (0.75, 0.2, 0.7), (0.1, 0.55, 0.3)]
    nl = int(h // 26)
    for k in range(nl):
        yy = -14 - k * 26
        if yy < -h + 12: break
        x0_ = rr.uniform(-w / 2 + 14, -10); L_ = rr.uniform(50, w / 2)
        cr.move_to(x0_, yy)
        for j in range(5):
            cr.line_to(x0_ + L_ * (j + 1) / 5, yy + (8 if j % 2 else -8))
        cr.set_source_rgb(*cols[k % 5]); cr.set_line_width(4); cr.stroke()
    sk_rect(cr, -w / 2 - 8, -h - 16, w / 2 + 8, -h, 4, sid=sid + 1, fill=(0.45, 0.22, 0.14))
    sk_rect(cr, -w / 2 - 8, 0, w / 2 + 8, 16, 4, sid=sid + 2, fill=(0.45, 0.22, 0.14))
    if h > 300:
        sk_rect(cr, -w / 2 + 10, -150, w / 2 - 10, -60, 4, sid=sid + 3, fill=GOLD)
        draw_text(cr, "AUTOGRAPHS", 0, -104, 30, color=(70, 40, 20))
    cr.restore()

# ================================================================ HIM
S = M.Scene(start_body="stand", start_face="deadpan", x0=AXC - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He meets Famous people.", "1", t0=0.3)
CAM0 = cam(AXC + 220, 0.72)
S.camkeys[0] = (0.0, CAM0, 0); S.cam = CAM0

def world(cr, t):
    if in_city(t):
        E66.city_world(cr, t, dusk=True, poster=False)
    else:
        boulevard(cr, t)
S.background(world)

def dig_pull(t, hold_pose, look=(0.4, -0.3), **kw):
    """deadpan dig at the hip (no pocket) -> pull -> POP at t + 2.1, then hold_pose."""
    ox = S.x
    POCKET = (588 + ox, 1092)
    A, C_, B = POCKET, (690 + ox, 860), (720 + ox, 560)
    T_REACH, T_PULL, T_POP = t + 0.35, t + 1.2, t + 2.1
    S.set(t, "stand", "deadpan", dur=0.35, look=(0.35, 0.9), tilt=0.06, **kw)
    S.set(T_PULL - 0.05, "stand", "deadpan", dur=0.5, look=(0.45, -0.5), tilt=-0.02, **kw)
    S.set(T_POP + 0.05, hold_pose, "deadpan", dur=0.25, ease="back", look=look, **kw)
    S.sfx(T_REACH + 0.1, "rummage", 0.05, dur=0.7); S.sfx(T_POP, "pop", 0.08)
    def bez(u): return ((1 - u) ** 2 * A[0] + 2 * (1 - u) * u * C_[0] + u * u * B[0], (1 - u) ** 2 * A[1] + 2 * (1 - u) * u * C_[1] + u * u * B[1])
    def hk(tt, p):
        if T_REACH <= tt < T_PULL:
            u = ramp(tt, T_REACH, T_REACH + 0.25)
            dig = ramp(tt, T_REACH + 0.25, T_REACH + 0.35) * (1 - ramp(tt, T_PULL - 0.15, T_PULL - 0.05))
            p["rhand"] = lerp(p["rhand"], (POCKET[0] + 14 * math.sin(tt * 24) * dig, POCKET[1] + 6 * math.sin(tt * 31) * dig), u)
        if T_PULL <= tt < T_POP: p["rhand"] = bez(ramp(tt, T_PULL, T_POP)); p["rhand_t"] = "none"
        return p
    def pr(cr, tt, p, ly):
        if ly != "front" or not (T_PULL <= tt < T_POP + 0.35): return
        if tt < T_POP:
            (ax, ay), (bx, by) = POCKET, bez(ramp(tt, T_PULL, T_POP))
            ang = math.atan2(by - ay, bx - ax); L_ = math.hypot(bx - ax, by - ay)
            cr.save(); cr.translate(ax, ay); cr.rotate(ang); sk_rect(cr, -10, -26, L_ + 6, 26, 6, sid=67801, fill=(0.95, 0.95, 0.95)); cr.restore()
            h = bez(ramp(tt, T_PULL, T_POP)); C.draw_hand(cr, h, (h[0] - 30, h[1] + 60), "mitt", 1, sid=451)
        else:
            L.burst_lines(cr, p["rhand"][0], p["rhand"][1] - 60, (tt - T_POP) / 0.4, r0=90, r1=160, n=10, sid=9)
    S.hook(hk); S.prop(pr)
    S.t = T_POP + 0.3
    return T_POP

# ---------------------------------------------------------------- A: the city
S.read_card(T_READ, react="deadpan", lines=1, dur=1.0, face="deadpan")
S.set(HAIL, "hail", "deadpan", dur=0.3, ease="back", turn=-0.5, look=(-1.0, 0.0), lid=0.35)
S.set(LIMO0 + 0.3, "hail", "deadpan", dur=0.3, turn=-0.4, look=(-0.8, 0.2), lid=0.3)
S.set(LIMO0 + 0.8, "hail", "deadpan", dur=0.4, turn=0.0, look=(0.0, 0.3), lid=0.4)        # it keeps coming
S.set(LIMO1 + 0.05, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(LIMO0, "whoosh", 0.06, dur=1.0); S.sfx(LIMO1 - 0.15, "skid", 0.05, dur=0.3)
S.set(DOOR0 + 0.05, "stand", "deadpan", dur=0.25, turn=0.3, look=(0.5, 0.6), lid=0.4)
S.sfx(DOOR0, "clack", 0.05)
S.camera(CUT1, *cam(AXC + 1600, 0.72), LIMO_GO1 - CUT1, "inn")
S.sfx(CUT1 + 0.1, "whoosh", 0.08, dur=0.8)

def him_hidden(t): return CUT1 - FR <= t < CUT3 - FR
def hide_hook(t, p):
    if him_hidden(t): p["show"] = 0.0
    return p
S.hook(hide_hook)

def city_prop(cr, t, p, ly):
    if not in_city(t): return
    if ly == "front":
        xf = limo_city_x(t)
        if xf is not None:
            stretch_limo(cr, xf, ROAD_C, door=ramp(t, DOOR0, DOOR0 + 0.2) * (1 - ramp(t, CUT1 - 0.1, CUT1)))
        if not him_hidden(t):
            E63.draw_tag(cr, p, written=1.0); E66.draw_bracelet(cr, p)
S.prop(city_prop)

# ---------------------------------------------------------------- B: the boulevard
S.cut(CUT2 - FR, cam=cam(BV - 400, 0.66))
S.camera(CUT2 + 0.1, *cam(BV - 100, 0.66), LIMO_B1 - CUT2, "out")
S.sfx(CUT2, "whoosh", 0.05, dur=0.6); S.sfx(LIMO_B1 - 0.2, "skid", 0.04, dur=0.3)
HXA = BV - 200
CAM_B = cam(BV + 120, 0.66)
S.cut(CUT3 - FR, cam=CAM_B, x=HXA - 540)
S.set(CUT3 - FR, "stand", "deadpan", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.set(CUT3 + 0.3, "stand", "deadpan", dur=0.1, ease="snap", lid=0.85)                 # flash-blinded blink
S.set(CUT3 + 0.5, "stand", "deadpan", dur=0.2, lid=0.4)
S.sfx(LIMO_LEAVE0, "whoosh", 0.06, dur=0.7)
S.set(BOUNCE_IN + 0.3, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.4)
S.set(B_TAG + 0.1, "stand", "deadpan", dur=0.3, turn=0.2, look=(0.2, 0.9), lid=0.5, tilt=0.06)     # looks down at his ?
S.set(B_SHAKE + 0.1, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.45)
S.camera(B_TAG, *cam(BV + 80, 0.8, up=-80), 0.8, "smooth")
# pixel shades
dig_pull(DIG1, "hail", look=(0.4, -0.6), turn=0.0)
S.set(SH_ON0, "facepalm", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.set(SH_ON1, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(SH_ON1 - 0.05, "tok", 0.05)
S.set(B_STARE + 0.1, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.4)
S.sfx(UNHOOK + 0.1, "clack", 0.05)
S.camera(B_STARE, *cam(BV + 200, 0.74, up=-40), 0.7, "smooth")
S.walk_to(WALK1, HX1 - 540, WALK1_D)
S.camera(WALK1, *cam(BV + 1350, 0.66), WALK1_D + 0.2, "smooth")
# the movie star
S.set(STAR_TURN + 0.1, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.4)
S.sfx(TING, "ding", 0.05)
S.set(FG_HIM, "fingergun_r", "deadpan", dur=0.2, ease="back", turn=0.5, look=(1.0, 0.0), lid=0.4)
S.sfx(FG_HIM + 0.15, "tok", 0.04)
S.set(ARM_ROUND, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.sfx(SNAP, "clack", 0.08)
S.flash(SNAP, 0.35)
S.camera(FG_STAR - 0.3, *cam(BV + 1300, 0.8, up=-60), 0.8, "smooth")
# the diva
S.camera(DIVA_IN0, *cam(BV + 1480, 0.68), 0.7, "smooth")
S.set(DIVA_IN0 + 0.3, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.4)
S.set(NOTE0 + 0.3, "stand", "deadpan", dur=0.12, ease="snap", turn=0.5, look=(1.0, 0.0), lid=0.0, eyescale=1.1, lean=-0.06)
S.sfx(NOTE0, "whine", 0.06, dur=1.4)
S.sfx(CRACK, "tick", 0.06); S.sfx(SHATTER, "clack", 0.09); S.sfx(SHATTER + 0.05, "tick", 0.05)
S.shake(SHATTER, 0.3, 8)
S.set(SHATTER + 0.3, "stand", "deadpan", dur=0.4, turn=0.4, look=(1.0, 0.0), lid=0.45, lean=0.0)
S.set(FRAMES_OFF - 0.2, "stand", "deadpan", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.5)
# the hero
S.sfx(BOOM1, "kaboom", 0.25); S.shake(BOOM1, 0.4, 10)
S.camera(BOOM1 - 0.1, *cam(BV + 820, 0.6), 0.6, "smooth")
S.set(BOOM1 + 0.3, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.set(LOOK_BOOM, "stand", "deadpan", dur=0.4, turn=-0.7, look=(-1.0, -0.2), lid=0.3)
S.set(TURN_HEAD + 0.05, "stand", "deadpan", dur=0.25, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.sfx(TURN_HEAD + 0.05, "pat", 0.05)
S.xkeys.append((WALK2, HX2 - 540, WALK2_D, "smooth")); S.x = HX2 - 540
S.set(WALK2, "stand", "deadpan", dur=0.3, turn=0.2, look=(0.3, 0.0), lid=0.45)
S.sfx(BOOM2, "kaboom", 0.5); S.shake(BOOM2, 0.6, 16)
S.camera(WALK2, *cam(BV + 1350, 0.6), 1.2, "smooth")
S.set(BOOM2 + 0.15, "stand", "deadpan", dur=0.12, ease="snap", turn=0.0, look=(0.0, 0.0), lid=0.4, eyescale=1.05)
S.set(WALK2 + WALK2_D, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)
# the autograph book
S.camera(DIG2, *cam(BV + 1500, 0.66, up=-40), 1.2, "smooth")
dig_pull(DIG2, "book_out", look=(0.6, 0.0), turn=0.4)
for (a_, b_, N_) in SIGNS:
    S.sfx(a_, "scribble", 0.05 if b_ - a_ > 0.2 else 0.03, dur=max(0.08, b_ - a_))
S.set(LINE0 + 0.2, "book_out", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.4)
S.set(SET_DOWN - 0.2, "book_strain", "deadpan", dur=0.2, turn=0.4, look=(0.6, 0.2), lid=0.35, sweat=0.2)
S.set(SET_DOWN, "tower_hold", "deadpan", dur=0.25, turn=0.4, look=(0.7, -0.4), lid=0.35, sweat=0.3)
S.sfx(SET_DOWN, "thud", 0.08)
S.set(30.8, "tower_hold", "deadpan", dur=1.5, turn=0.3, look=(0.5, -0.9), lid=0.25, sweat=0.7, tilt=-0.05)
S.set(32.4, "tower_hold", "deadpan", dur=0.6, turn=0.0, look=(0.0, 0.0), lid=0.3, sweat=0.9, quiver=0.5)
S.camera(LINE0 + 1.2, *cam(BV + 1500, 0.58, up=60), 3.0, "smooth")
S.camera(30.5, *cam(BV + 1700, 0.5, up=200), 2.5, "smooth")
S.set(TOPPLE - 0.05, "stand", "deadpan", dur=0.3, turn=0.4, look=(1.0, -0.5), lid=0.2, sweat=0.9, eyescale=1.08)
S.sfx(THUD, "thud", 0.35); S.shake(THUD, 0.5, 18)
S.set(THUD + 0.1, "stand", "deadpan", dur=0.12, ease="snap", turn=0.4, look=(1.0, 0.4), lid=0.35, sweat=0.4)
S.set(LOOK_BOOK, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.5), lid=0.45, sweat=0.0)
S.set(LOOK_US1, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)
# selfie
S.camera(DIG3, *cam(BV + 1250, 0.55, up=160), 1.5, "smooth")
dig_pull(DIG3, "selfie", look=(-0.4, -0.9), turn=-0.2)
S.sfx(STICK_POP + 0.1, "slide_up", 0.05)
S.set(EXT1 + 0.1, "selfie", "deadpan", dur=0.3, turn=-0.3, look=(-0.5, -0.9), lid=0.4, tilt=-0.05)
S.sfx(PILE0, "whoosh", 0.06, dur=0.8)
for k in range(3): S.sfx(CD0 + 0.45 * k, "tick", 0.07)
S.sfx(FLASH, "kaboom", 0.45); S.sfx(FLASH + 0.02, "clack", 0.12); S.shake(FLASH, 0.8, 22)
S.set(FLASH + 0.02, "selfie", "deadpan", dur=0.08, ease="snap", turn=-0.3, look=(-0.5, -0.9), lid=0.0, eyescale=1.15)
S.set(FLASH + 0.9, "selfie", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.4)
S.set(RETRACT0, "photo_hold", "deadpan", dur=0.4, turn=0.0, look=(0.0, 0.6), lid=0.4)
S.sfx(RETRACT0, "slide_down", 0.05); S.sfx(PRINT0, "zip", 0.05)
S.camera(FLASH + 0.6, *cam(HX2 - 80, 0.66, up=-40), 1.0, "smooth")
# back from the photo: the paparazzi storm
S.cut(CUT5 - FR, cam=cam(HX2 - 60, 0.72, up=-60))
S.set(CUT5 - FR, "photo_hold", "deadpan", dur=0.0, turn=0.0, look=(0.0, 0.0), lid=0.4)
for k in range(14):
    S.sfx(STORM0 + k * 0.12, "tick", 0.05)
S.set(STORM0 + 0.1, "photo_hold", "deadpan", dur=0.1, ease="snap", lid=0.9)
S.set(STORM0 + 0.3, "photo_hold", "deadpan", dur=0.2, lid=0.4)
S.sfx(STAR_Q, "twinkle", 0.06)
S.set(LOOK_DOWN, "photo_hold", "deadpan", dur=0.3, turn=0.0, look=(0.0, 1.0), lid=0.5, tilt=0.08)
S.set(LOOK_US2, "stand", "deadpan", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.45)
S.camera(STAR_Q - 0.2, *cam(HX2 - 40, 0.72, up=-180), 0.6, "smooth")

def flashes_at(t):
    """paparazzi flash pops: list of (t0) for the off-screen cameras."""
    pops = [CUT3 + 0.05, CUT3 + 0.25, CUT3 + 0.4, CUT3 + 0.7, 6.4, 7.1, WALK1 + 0.1, WALK1 + 0.4, WALK1 + 0.6, WALK1 + 0.9,
            13.0, 13.9, 14.5, SNAP, 16.6, 19.0]
    pops += [STORM0 + k * 0.12 for k in range(14)]
    return pops
POPS = flashes_at(0)
for tp in POPS[:16]: S.sfx(tp, "tick", 0.03)

def bv_back(cr, t, p, ly):
    if not in_bv(t) or in_photo(t): return
    if ly == "back":
        rope(cr, t)
        if BOUNCE_IN <= t:
            def bm(q): return bouncer_hook(q, t)
            draw_npc(cr, BO, t, "bouncer", mod=bm)
        # far ones first
        if hero_vis(t):
            def hm(q):
                if TURN_HEAD - 0.15 <= t < HAND_OFF:
                    hx, hy = p["head"]
                    q["rhand"] = (hx - 30, hy - R * 0.9); q["relb"] = (hx - 160, hy - 10); q["rhand_t"] = "open"
                return q
            draw_npc(cr, HERO, t, "hero", mod=hm)
        if diva_vis(t): draw_npc(cr, DIVA, t, "diva")
        def sm(q):
            if ARM_ROUND + 0.15 <= t < ARM_OFF:
                q["lhand"] = (p["neck"][0] + 70, p["neck"][1] + 10); q["lelb"] = (p["neck"][0] + 150, p["neck"][1] - 40)
            return q
        draw_npc(cr, STAR, t, "star", mod=sm)
        for N in LINE:
            if N.t_on <= t < N.t_off:
                spd = 1.0 if N.g < 0.3 else 0.0
                draw_npc(cr, N, t, N.kind, blur=spd)
        for N in CROWD:
            if t >= PILE0: draw_npc(cr, N, t, N.kind)
        # the note: rings out of her mouth
        if NOTE0 <= t < NOTE1:
            q, x = DIVA.pose_at(t)
            mx, my = head_pt(q, -60, 40)
            for k in range(4):
                u = ((t - NOTE0) * 1.6 + k / 4) % 1.0
                rr_ = 60 + 900 * u
                cr.arc(mx, my, rr_, math.pi * 0.75, math.pi * 1.25)
                cr.set_source_rgba(0.95, 0.4, 0.8, 0.8 * (1 - u)); cr.set_line_width(10); cr.stroke()
            for k in range(3):
                u = ((t - NOTE0) * 1.2 + k / 3) % 1.0
                O.draw_note(cr, mx - 200 - 500 * u, my - 120 - 80 * k + 30 * math.sin(u * 9), s=0.7) if hasattr(O, "draw_note") else None
        return

def bv_front(cr, t, p, ly):
    if ly != "front" or not in_bv(t) or in_photo(t): return
    xf = limo_bv_x(t)
    if xf is not None:
        stretch_limo(cr, xf, ROAD_B, door=ramp(t, LIMO_B1 + 0.1, LIMO_B1 + 0.3) * (1 - ramp(t, LIMO_LEAVE0 - 0.2, LIMO_LEAVE0)))
    if him_hidden(t): return
    # the shades
    if SH_POP <= t < SH_ON1:
        hx, hy = p["rhand"]
        if t < SH_ON0:
            q = dict(head=(hx + 10, hy - 50), tilt=0.0, turn=0.0)
            pixel_shades(cr, q)
        else:
            u = ramp(t, SH_ON0, SH_ON1)
            q = dict(p); q["head"] = lerp((hx + 10, hy - 50), p["head"], u)
            pixel_shades(cr, q)
    elif SH_ON1 <= t < SHATTER:
        pixel_shades(cr, p, crack=ramp(t, CRACK, CRACK + 0.1))
    elif SHATTER <= t < SHATTER + 0.9:
        u = t - SHATTER
        hx, hy = p["head"]
        rr = random.Random(5)
        for k in range(16):
            vx = rr.uniform(-260, 260); vy = rr.uniform(-420, -100)
            x = hx + rr.uniform(-80, 80) + vx * u; y = hy - 30 + vy * u + 1700 * u * u
            sz = rr.choice((11, 11, 22))
            cr.rectangle(x, y, sz, sz); cr.set_source_rgb(0.05, 0.05, 0.06); cr.fill()
    # the book
    if BOOK_POP <= t:
        h = book_h(t)
        if t < SET_DOWN:
            hx, hy = p["rhand"]
            book_stack(cr, hx + 10, hy - 4, h, w=200)
        elif t < TOPPLE:
            sway = 0.035 * (h / BOOK_H1) * math.sin(t * 3.4) * ramp(t, SET_DOWN + 1.0, SET_DOWN + 2.0)
            book_stack(cr, BOOK_X, FLOOR_Y, h, w=240, ang=sway)
        else:
            u = ramp(t, TOPPLE, THUD, "inn")
            cr.save(); cr.translate(BOOK_X + 120, FLOOR_Y); cr.rotate(u * math.pi / 2); cr.translate(-(BOOK_X + 120), -FLOOR_Y)
            book_stack(cr, BOOK_X, FLOOR_Y, BOOK_H1, w=240)
            cr.restore()
            if THUD <= t < THUD + 1.4:
                v = t - THUD
                for k in range(6):
                    O.draw_smoke_puff(cr, BOOK_X + 300 + k * 230, FLOOR_Y - 60 - 120 * v, 90 + 100 * v, alpha=0.8 * (1 - v / 1.4))
    # pens in the signers' hands
    for (a_, b_, N_) in SIGNS:
        if a_ - 0.05 <= t < b_ + 0.05:
            q, x = N_.pose_at(t)
            q = C.constrain(q) if False else q
            jx = 22 * math.sin(t * 41) * (a_ <= t < b_); jy = 9 * math.sin(t * 29) * (a_ <= t < b_)
            hx, hy = q["lhand"]
            L.draw_pen(cr, hx + jx, hy - 10 + jy, ang=-0.4)
    # the selfie stick + phone
    if STICK_POP <= t < PRINT1 + 0.1:
        hx, hy = p["rhand"]
        ext = ramp(t, STICK_POP, EXT1, "out") * (1 - ramp(t, RETRACT0, RETRACT1))
        Ls = 120 + 900 * ext
        ang = math.radians(-118)
        px_, py_ = hx + Ls * math.cos(ang), hy + Ls * math.sin(ang)
        segs = 5
        for k in range(segs):
            a0, a1 = k / segs, (k + 1) / segs
            sketch_line(cr, [(hx + Ls * a0 * math.cos(ang), hy + Ls * a0 * math.sin(ang)), (hx + Ls * a1 * math.cos(ang), hy + Ls * a1 * math.sin(ang))],
                        14 - 1.5 * k, sid=67900 + k, amp=0.1, color=(0.25, 0.25, 0.28))
        cr.save(); cr.translate(px_, py_); cr.rotate(ang + math.pi / 2)
        sk_rect(cr, -70, -120, 70, 120, 6, sid=67910, fill=BLACK)
        sk_rect(cr, -55, -100, 55, 95, 3, sid=67911, fill=(0.35, 0.55, 0.85))
        if CD0 <= t < FLASH:
            n = 3 - int((t - CD0) / 0.47)
            draw_text(cr, str(max(1, n)), 0, 0, 120, color=(255, 255, 255), rot=0.0)
        if FLASH - 0.05 <= t < FLASH + 0.3:
            cr.arc(0, -80, 60 + 300 * (t - FLASH + 0.05), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
        cr.restore()
        if PRINT0 <= t:
            u = ramp(t, PRINT0, PRINT1)
            photo_small(cr, px_, py_ + 120 + 140 * u, s=0.45 + 0.1 * u)
    if PRINT1 + 0.1 <= t < PUT_AWAY + 0.2:
        lh, rh = p["lhand"], p["rhand"]
        photo_small(cr, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 - 60, s=0.55)
    E63.draw_tag(cr, p, written=1.0)
    E66.draw_bracelet(cr, p)

def photo_small(cr, x, y, s=0.5):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    sk_rect(cr, -180, -200, 180, 200, 5, sid=67920, fill=WHITE)
    sk_rect(cr, -150, -170, 150, 110, 3, sid=67921, fill=(0.35, 0.10, 0.20))
    cr.restore()

S.prop(bv_back); S.prop(bv_front)

# ---------------------------------------------------------------- the photo close-up (screen space)
PHOTO_CAST = ["queen", "hero", "diva", "star", "HIM", "chef", "astro", "magic", "boxer"]
def mini_face(cr, x, y, r, kind, closed=True):
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgb(*WHITE); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    if kind == "HIM":
        for d in (-1, 1):
            cr.save(); cr.translate(x + d * r * 0.33, y - r * 0.1); cr.scale(0.75, 1.0)
            cr.arc(0, 0, r * 0.26, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgb(*WHITE); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
            cr.arc(x + d * r * 0.33, y - r * 0.08, r * 0.1, 0, 2 * math.pi); cr.fill()
            cr.move_to(x + d * r * 0.33 - r * 0.2, y - r * 0.27); cr.line_to(x + d * r * 0.33 + r * 0.2, y - r * 0.27)
            cr.set_line_width(5); cr.stroke()
        cr.move_to(x - r * 0.25, y + r * 0.45); cr.line_to(x + r * 0.25, y + r * 0.45); cr.set_line_width(5); cr.stroke()
        cr.move_to(x, y - r); cr.curve_to(x - r * 0.4, y - r * 1.5, x + r * 0.5, y - r * 1.6, x + r * 0.15, y - r * 1.2)
        cr.set_line_width(5); cr.stroke()
        return
    for d in (-1, 1):
        cr.move_to(x + d * r * 0.33 - r * 0.2, y - r * 0.1); cr.curve_to(x + d * r * 0.33 - r * 0.1, y + r * 0.05, x + d * r * 0.33 + r * 0.1, y + r * 0.05, x + d * r * 0.33 + r * 0.2, y - r * 0.1)
    cr.move_to(x - r * 0.3, y + r * 0.4); cr.curve_to(x - r * 0.1, y + r * 0.6, x + r * 0.1, y + r * 0.6, x + r * 0.3, y + r * 0.4)
    cr.set_source_rgb(*INKC); cr.set_line_width(5); cr.stroke()
    if kind == "chef":
        cr.rectangle(x - r * 0.7, y - r * 1.55, r * 1.4, r * 0.65); cr.set_source_rgb(*WHITE); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
    elif kind == "astro":
        cr.arc(x, y, r * 1.3, 0, 2 * math.pi); cr.set_source_rgba(0.75, 0.88, 1.0, 0.35); cr.fill_preserve(); cr.set_source_rgb(*INKC); cr.set_line_width(4); cr.stroke()
    elif kind == "magic":
        cr.rectangle(x - r * 0.6, y - r * 1.9, r * 1.2, r * 1.0); cr.rectangle(x - r, y - r * 0.95, r * 2, r * 0.15); cr.set_source_rgb(*BLACK); cr.fill()
    elif kind == "boxer":
        for d in (-1, 1): cr.arc(x + d * r * 1.3, y + r * 1.1, r * 0.4, 0, 2 * math.pi); cr.set_source_rgb(0.85, 0.12, 0.14); cr.fill()
    elif kind == "queen":
        cr.move_to(x - r * 0.5, y - r * 0.95); cr.line_to(x - r * 0.55, y - r * 1.4); cr.line_to(x - r * 0.2, y - r * 1.15); cr.line_to(x, y - r * 1.5)
        cr.line_to(x + r * 0.2, y - r * 1.15); cr.line_to(x + r * 0.55, y - r * 1.4); cr.line_to(x + r * 0.5, y - r * 0.95); cr.close_path()
        cr.set_source_rgb(*GOLD); cr.fill()
    elif kind == "hero":
        cr.rectangle(x - r, y - r * 0.6, r * 2, r * 0.22); cr.set_source_rgb(0.85, 0.12, 0.14); cr.fill()
    elif kind == "diva":
        cr.save(); cr.translate(x, y - r * 0.2); cr.scale(1.6, 1.0); cr.arc(0, -r * 0.6, r, math.pi, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.98, 0.82, 0.40); cr.fill()
    elif kind == "star":
        cr.move_to(x - r, y - r * 0.5); cr.curve_to(x - r * 0.5, y - r * 1.8, x + r * 0.8, y - r * 1.8, x + r * 1.1, y - r * 0.7)
        cr.close_path(); cr.set_source_rgb(0.16, 0.12, 0.10); cr.fill()

def photo_ov(cr, t):
    if not in_photo(t): return
    cr.set_source_rgb(*CARPET); cr.paint()
    u = back_out(min(1.0, (t - CUT4) / 0.25), 1.5)
    cr.save(); cr.translate(540, 1130); cr.scale(0.6 + 0.4 * u, 0.6 + 0.4 * u); cr.rotate(-0.04)
    sk_rect(cr, -430, -500, 430, 520, 7, sid=67950, fill=WHITE)
    sk_rect(cr, -380, -450, 380, 330, 5, sid=67951, fill=(0.20, 0.14, 0.32))
    for k in range(40):
        rr = random.Random(k)
        cr.new_sub_path(); cr.arc(rr.uniform(-370, 370), rr.uniform(-440, -150), rr.uniform(2, 5), 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 0.9, 0.8); cr.fill()
    cr.rectangle(-380, 160, 760, 170); cr.set_source_rgb(*CARPET); cr.fill()
    for i, kind in enumerate(PHOTO_CAST):
        x = -336 + i * 84; y = 40 + (0 if kind == "HIM" else (30 if i % 2 else -20))
        r = 60 if kind == "HIM" else 40
        if kind != "HIM":
            sketch_line(cr, [(x, y + r), (x, y + 160)], 6, sid=67960 + i, amp=0.3)
    for i, kind in enumerate(PHOTO_CAST):
        x = -336 + i * 84; y = 40 + (0 if kind == "HIM" else (30 if i % 2 else -20))
        if kind == "HIM": continue
        mini_face(cr, x, y, 44, kind)
    i = PHOTO_CAST.index("HIM"); x = -336 + i * 84
    sketch_line(cr, [(x, 100), (x, 200)], 7, sid=67970, amp=0.3)
    mini_face(cr, x, 40, 60, "HIM")
    draw_text(cr, "ME + FAMOUS PEOPLE", 0, 420, 54, color=(40, 40, 60))
    cr.restore()

def paparazzi_ov(cr, t):
    """dark silhouettes of photographers at the bottom corners, cameras up, flash pops."""
    if not in_bv(t) or in_photo(t) or t < CUT3 - FR or t >= CUT_ASK - FR: return
    on = (6.3 <= t < 7.4) or (WALK1 <= t < 13.6) or (SNAP - 0.4 <= t < SNAP + 0.5) or (STORM0 - 0.1 <= t < STORM1)
    if not on: return
    for i, (x, y) in enumerate(((60, 1830), (250, 1900), (850, 1880), (1030, 1820))):
        cr.arc(x, y - 40, 95, 0, 2 * math.pi); cr.set_source_rgb(0.06, 0.06, 0.08); cr.fill()
        cr.rectangle(x - 170, y + 40, 340, 200); cr.fill()
        cx, cy = x + (60 if x < 540 else -60), y - 170
        cr.rectangle(cx - 75, cy - 50, 150, 100); cr.fill()
        cr.arc(cx, cy, 34, 0, 2 * math.pi); cr.set_source_rgb(0.3, 0.32, 0.38); cr.fill()
        cr.rectangle(cx - 30, cy - 85, 60, 36); cr.set_source_rgb(0.85, 0.85, 0.88); cr.fill()
        for k, tp in enumerate(POPS):
            if (k + i) % 4 == 0 and tp <= t < tp + 0.18:
                L.burst_lines(cr, cx, cy - 70, (t - tp) / 0.2, r0=40, r1=170, n=10, sid=12, width=7)
                cr.arc(cx, cy - 70, 60, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9 * (1 - (t - tp) / 0.18)); cr.fill()
    for tp in POPS:
        if tp <= t < tp + 0.12:
            cr.set_source_rgba(1, 1, 1, 0.22 * (1 - (t - tp) / 0.12)); cr.paint()

def mega_flash(cr, t):
    if FLASH <= t < FLASH + 1.3:
        a = 1.0 if t < FLASH + 0.3 else (1 - (t - FLASH - 0.3) / 1.0) ** 1.3
        cr.set_source_rgba(1, 1, 1, a); cr.paint()

def snap_frame(cr, t):
    if SNAP <= t < SNAP + 0.55:
        cr.set_source_rgba(1, 1, 1, 1.0); cr.set_line_width(46); cr.rectangle(23, 23, L.W - 46, L.H - 46); cr.stroke()

S.overlays.insert(0, mega_flash)
S.overlays.insert(0, snap_frame)
S.overlays.insert(0, paparazzi_ov)
S.overlays.insert(0, photo_ov)

# ---------------------------------------------------------------- the ask (on the red carpet)
AX = HX2
S.cut(CUT_ASK - FR, cam=cam(AX - 200, 0.8), x=AX - 540)
S.set(CUT_ASK - FR, "stand", "deadpan", dur=0.0, nowalk=0.0)
S.x = AX - 540
S.t = T_ASK
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(AX - 150, 0.88), 2.0)

def ask_prop(cr, t, p, ly):
    pass

S.blink(1.3, 4.0, 9.4, 13.2, 19.0, 24.0, 28.0, 36.0, 42.5, 49.0, 55.0)
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build(T_END)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t, "signs", N_SIG, "set_down", SET_DOWN)
    else:
        S.render("day067.mp4", T_END)

"""Day 63: TikTok @parrothaircut: "He tries to make a friend." See BEATS.md.
THE WAREHOUSE (day 62): he reads the card; the deja-vu cat peeks out, he offers a hand, both cats duck back in. He runs
out RIGHT through the EXIT roller door -> THE PLAYGROUND at dusk (new world). HELLO MY NAME IS "?". The bench: a guy
behind a newspaper - scoot, scoot, peek - the guy folds up and leaves. FREE HUGS: a jogger skids, then sprints away; the
sign falls flat. Bigger: a firework rocket taller than him - BE MY FRIEND? across the whole sky; the stick bonks him.
A guy in a blue beanie walks in (same "?" sticker) - points at the sky - the YES/NO note - YES - fist bump - smiles.
Button: on the bench the friend pulls a friendship bracelet out of HIS hip. The ask, at the playground.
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
from ltcd import ramp, lerp, FLOOR_Y, Track
from ink import smooth, sketch_line, draw_text

_RF = L.render_frame; _SF = L.sign_front
_spec = importlib.util.spec_from_file_location("ep062_episode", os.path.join(HERE, "..", "ep062", "episode.py"))
E62 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E62)
L.render_frame = _RF; L.sign_front = _SF

FR = 1 / 30
sk_rect, sk_poly, sk_circ, sk_ell = O.sketch_rect, O.sketch_poly, O.sketch_circle, O.sketch_ellipse

def cam(x, z, fs=1560, up=0.0):
    return (x, FLOOR_Y - up - (fs - 960) / z, z)

# ================================================================ places
KX = E62.KX                              # the warehouse: his spot (body centre KX - 20)
DOOR_X = KX + 2350                       # the EXIT roller door
PG = 700000000.0                         # THE PLAYGROUND
BEN = PG + 700                           # bench centre
SWX = PG - 1250                          # swing set
LAMPX = PG + 1650
ROCK_X = PG + 520                        # the rocket (planted)

# ================================================================ timeline
T_READ = 0.3
CAT_A = 1.75; T_OFFER = 2.0; CAT_IN = 2.5; CATR_A = 2.25
T_LOOKR = 2.85; RUN0 = 3.05; RUN_D = 0.75
DOOR_UP = 3.35; T_FLASH = 3.75
CUT_PG = 4.1
SKID = 4.1
TAG0 = 4.9                     # dig -> sticker pops at TAG0 + 1.4
T_SLAP = 6.55; T_WRITE = 6.95; T_US1 = 7.5
WALK0 = 7.85; WALK_D = 0.9; T_SIT = 8.95
SC1 = 9.45; SC2 = 10.25; PEEK = 10.85
G_LOWER = 11.35; G_FOLD = 12.0; G_UP = 12.45; G_WALK0 = 12.7; G_WALK1 = 14.3
T_WATCH = 12.6; T_US2 = 13.4
STAND = 13.75; STEP0 = 13.95
HUG0 = 14.7                   # dig -> sign at HUG0 + 1.4
T_PLANT = 16.25; T_ARMS = 16.55
J0 = 16.2; J_SEE = 17.05; J_STOP = 17.3; J_GO = 17.9; J1 = 18.6
SIGN_SPIN = 18.0; SIGN_FLAT = 18.55
T_LOWER = 19.2
T_SKY = 19.75; T_US3 = 20.2
ROCK0 = 20.5                  # deep dig -> rocket pops at ROCK0 + 1.6
T_LOOKUP = 22.3
MATCH0 = 22.95                # dig -> match at MATCH0 + 1.0
LIGHT = 24.25; FUSE0 = 24.35; FUSE1 = 26.3
BACK0 = 24.7; T_EARS = 25.4
LAUNCH = 26.35; BURST = 27.35
CAM_DN = 29.0; BONK = 29.55
HOLD0 = 30.1
F0 = 30.75; F1 = 32.25        # the friend walks in
F_POINT = 32.6; F_AT = 33.15; T_NOD = 33.3
NOTE0 = 33.9                  # dig -> note at NOTE0 + 1.2
F_TAP = 35.6; CHECK = 35.85
T_PUTAWAY = 36.6
BUMP0 = 37.2; BUMP = 37.65
SMILE = 38.15
CUT_BENCH = 38.9
BR0 = 39.3; BR_POP = 40.3; BR_GIVE = 40.7; BR_ON = 41.15
T_ADMIRE = 41.45; T_US4 = 42.25; BLINK2 = 43.0
CUT_ASK = 43.55
T_ASK = 43.65; ASK_HOLD = 9.9
T_END = T_ASK + 6.9 + ASK_HOLD

def in_wh(t): return t < CUT_PG - FR

# ================================================================ colours
SKY = [(0.98, 0.72, 0.50), (0.95, 0.60, 0.50), (0.84, 0.50, 0.56), (0.62, 0.42, 0.60), (0.40, 0.32, 0.56), (0.24, 0.22, 0.45),
       (0.15, 0.15, 0.36)]
GRASS = (0.48, 0.62, 0.38); DIRT = (0.80, 0.70, 0.55); RUBBER = (0.60, 0.42, 0.38)
METAL = (0.35, 0.38, 0.44); RED = (0.86, 0.22, 0.18); BLUE = (0.25, 0.45, 0.85); YEL = (0.98, 0.80, 0.25)
GOLD = (1.0, 0.84, 0.35); PINK = (1.0, 0.55, 0.75)

# ================================================================ helpers (NPCs on his rig)
def walk_legs(p, ph, wk, d, run=0.0):
    """the engine's walk cycle (legs + arm swing) for an NPC pose in pose space."""
    if wk < 0.001: return p
    stride = 58 + 40 * run; liftk = 34 + 30 * run
    bob = (10 + 14 * run) * abs(math.sin(ph)) * wk
    hipx, hipy = p["hip"]
    for side, off in (("l", 0.0), ("r", math.pi)):
        s = math.sin(ph + off)
        lift = max(0.0, math.cos(ph + off)) * liftk
        foot = (hipx + stride * s, FLOOR_Y - lift)
        knee = ((hipx + foot[0]) / 2 + d * (20 + 30 * run), (hipy + FLOOR_Y) / 2 - lift * 0.55)
        p[side + "foot"] = lerp(p[side + "foot"], foot, wk)
        p[side + "knee"] = lerp(p[side + "knee"], knee, wk)
    for side, off in (("l", math.pi), ("r", 0.0)):
        s = math.sin(ph + off)
        if run > 0.3:
            ex, ey = p["neck"][0] + (-1 if side == "l" else 1) * 40 + 30 * s * d, p["neck"][1] + 150
            p[side + "elb"] = lerp(p[side + "elb"], (ex, ey), wk); p[side + "hand"] = lerp(p[side + "hand"], (ex + 50 * d, ey - 60 - 30 * s), wk)
            p[side + "hand_t"] = "fist"
        else:
            p[side + "hand"] = (p[side + "hand"][0] + 40 * s * wk, p[side + "hand"][1])
    for k in ("head", "neck", "hip", "lelb", "relb", "lhand", "rhand"):
        p[k] = (p[k][0], p[k][1] + bob)
    p["lean"] = p.get("lean", 0.0) + d * wk * 0.06 * run
    p["lfoot_dir"] = 0.9 * d; p["rfoot_dir"] = 0.9 * d
    return p

def lean_about_feet(p, ang):
    if abs(ang) < 1e-4: return p
    fx = (p["lfoot"][0] + p["rfoot"][0]) / 2
    c, s_ = math.cos(ang), math.sin(ang)
    for k in C.JOINTS:
        if k in ("lfoot", "rfoot"): continue
        dx, dy = p[k][0] - fx, p[k][1] - FLOOR_Y
        p[k] = (fx + dx * c - dy * s_, FLOOR_Y + dx * s_ + dy * c)
    return p

class NPC:
    def __init__(self, x0, body="stand", face="deadpan", s=0.95, hair="bald", **kw):
        self.K = [(0.0, C.pose(body, face, **kw), 0)]
        self.X = [(0.0, x0, 0)]
        self.s = s; self.hair = hair; self.blinks = []
        self.walks = []           # (t0, t1, run)
    def key(self, t, body, face="deadpan", dur=0.25, ease="smooth", **kw):
        self.K.append((t, C.pose(body, face, **kw), dur, ease))
    def move(self, t, x, dur, ease="linear", run=0.0, walk=True):
        self.X.append((t, x, dur, ease))
        if walk: self.walks.append((t, t + dur, run))
    def done(self):
        self.KT, self.XT = Track(self.K), Track(self.X)
    def blink(self, t):
        for b in self.blinks:
            if b <= t < b + 0.14: return math.sin(math.pi * (t - b) / 0.14)
        return 0.0
    def pose_at(self, t):
        p = dict(self.KT.at(t)); x = self.XT.at(t)
        d = 1
        for (a, b, run) in self.walks:
            if a <= t < b:
                x1 = self.XT.at(t + 0.02); d = 1 if x1 >= x else -1
                wk = min(1.0, (t - a) / 0.12, (b - t) / 0.12)
                p = walk_legs(p, (t - a) * (9.0 + 7.0 * run), wk, d, run)
                p["look"] = (p["look"][0] + 0.5 * d * wk, p["look"][1])
        ox = x - 540
        for j in C.JOINTS: p[j] = (p[j][0] + ox, p[j][1])
        p = lean_about_feet(p, p.get("lean", 0.0))
        p["lean"] = 0.0
        p["breath_ph"] = t * 1.8 + 1.0
        p["hair"] = self.hair
        return C.constrain(p), x
    def draw(self, cr, t, extra=None, alpha=1.0):
        p, x = self.pose_at(t)
        cr.save(); cr.translate(x, FLOOR_Y); cr.scale(self.s, self.s); cr.translate(-x, -FLOOR_Y)
        if alpha < 0.999: cr.push_group()
        if p["lfoot"][1] > FLOOR_Y - 120: L.draw_shadow(cr, x, scale=0.85)
        C.draw_guy(cr, t, p, self.blink(t))
        if extra: extra(cr, t, p)
        L.draw_grips(cr, p)
        if alpha < 0.999: cr.pop_group_to_source(); cr.paint_with_alpha(alpha)
        cr.restore()
        return p
    def world_pt(self, t, pt):
        _, x = self.pose_at(t)
        return (x + (pt[0] - x) * self.s, FLOOR_Y + (pt[1] - FLOOR_Y) * self.s)

# ================================================================ props
def draw_cap(cr, p, col=(0.42, 0.36, 0.30), sid=63010):
    """a flat cap on an NPC's head."""
    hx, hy = p["head"]; R = C.HEAD_R; tn = p.get("turn", 0.0)
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    sk_poly(cr, [(-R * 0.98, -R * 0.35), (-R * 0.85, -R * 0.85), (-R * 0.2, -R * 1.12), (R * 0.6, -R * 1.02), (R * 1.0, -R * 0.5),
                 (R * 1.0, -R * 0.35)], 5, sid=sid, fill=col)
    bx = -R * 1.25 if tn < 0 else R * 0.6
    sk_poly(cr, [(bx, -R * 0.42), (bx + R * 0.65, -R * 0.45), (bx + R * 0.65, -R * 0.3), (bx, -R * 0.28)], 4, sid=sid + 1, fill=col)
    cr.restore()

def draw_beanie(cr, p, col=BLUE, sid=63020):
    hx, hy = p["head"]; R = C.HEAD_R
    cr.save(); cr.translate(hx, hy); cr.rotate(p.get("tilt", 0.0))
    cr.save(); cr.arc(0, -R * 0.15, R * 1.06, math.pi, 2 * math.pi); cr.close_path(); cr.set_source_rgb(*col); cr.fill_preserve()
    cr.set_source_rgb(0.07, 0.07, 0.08); cr.set_line_width(6); cr.stroke(); cr.restore()
    sk_rect(cr, -R * 1.08, -R * 0.42, R * 1.08, -R * 0.12, 5, sid=sid, fill=lerp(col, (0, 0, 0), 0.2))
    for k in range(-4, 5):
        cr.move_to(k * R * 0.22, -R * 0.4); cr.line_to(k * R * 0.22, -R * 0.14)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.set_line_width(3); cr.stroke()
    sk_circ(cr, 0, -R * 1.25, R * 0.22, 4, sid=sid + 1, fill=(0.97, 0.97, 0.97))
    cr.restore()

def draw_tag(cr, p, written=1.0, sid=63030, s=1.0):
    """HELLO my name is ? sticker on the chest (left side of the chest as we see it)."""
    nk, hp = p["neck"], p["hip"]
    cx, cy = lerp(nk, hp, 0.28); cx -= 48 * s
    cr.save(); cr.translate(cx, cy); cr.scale(s, s); cr.rotate(-0.05)
    sk_rect(cr, -62, -44, 62, 44, 3, sid=sid, fill=(0.99, 0.99, 0.99))
    cr.rectangle(-60, -42, 120, 30); cr.set_source_rgb(*RED); cr.fill()
    draw_text(cr, "HELLO", 0, -28, 22, color=(255, 255, 255))
    if written > 0.02:
        draw_text(cr, "?", 0, 12, 46, color=(20, 20, 30), alpha=min(1.0, written))
    cr.restore()

def tag_card(cr, x, y, s=1.0):
    """the sticker held in his hand (before it goes on)."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    sk_rect(cr, -62, -44, 62, 44, 3, sid=63035, fill=(0.99, 0.99, 0.99))
    cr.rectangle(-60, -42, 120, 30); cr.set_source_rgb(*RED); cr.fill()
    draw_text(cr, "HELLO", 0, -28, 22, color=(255, 255, 255))
    cr.restore()

def draw_paper(cr, x, y, w=330, h=420, folded=0.0, sid=63040):
    """an open newspaper held up (x, y = centre)."""
    w = lerp(w, 120, folded); h = lerp(h, 200, folded)
    sk_rect(cr, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 4, sid=sid, fill=(0.93, 0.92, 0.88))
    if folded < 0.5:
        draw_text(cr, "NEWS", x, y - h / 2 + 40, 44, color=(30, 30, 30))
        for k in range(6):
            yy = y - h / 2 + 90 + k * 50
            for c in (-1, 1):
                cr.move_to(x + c * w * 0.06, yy); cr.line_to(x + c * (w / 2 - 20), yy)
        cr.set_source_rgba(0.2, 0.2, 0.2, 0.45); cr.set_line_width(6); cr.stroke()
        cr.move_to(x, y - h / 2 + 70); cr.line_to(x, y + h / 2 - 10); cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(3); cr.stroke()

def draw_hug_sign(cr, x, yb, ang=0.0, sid=63050):
    """FREE HUGS on a stick; (x, yb) = the stick's foot; rotates about the foot."""
    cr.save(); cr.translate(x, yb); cr.rotate(ang)
    sketch_line(cr, [(0, 0), (0, -900)], 12, sid=sid, amp=0.3, color=(0.55, 0.38, 0.22))
    sk_rect(cr, -260, -1180, 260, -840, 6, sid=sid + 1, fill=(0.99, 0.97, 0.90))
    draw_text(cr, "FREE", 0, -1080, 96, color=(220, 50, 70))
    draw_text(cr, "HUGS", 0, -940, 96, color=(220, 50, 70))
    cr.restore()

ROCK_BOT = FLOOR_Y - 760; ROCK_TOP = FLOOR_Y - 1460
def draw_rocket(cr, x, dy=0.0, stick=True, body=True, sid=63060):
    """a giant firework rocket: a long guide stick (planted in the ground) and a striped body + nose cone."""
    if stick:
        sketch_line(cr, [(x, ROCK_BOT + dy), (x, FLOOR_Y + 10 + dy)], 16, sid=sid, amp=0.3, color=(0.55, 0.38, 0.22))
    if body:
        w = 105
        sk_rect(cr, x - w, ROCK_TOP + dy, x + w, ROCK_BOT + dy, 6, sid=sid + 1, fill=RED)
        for k in range(1, 4):
            yy = ROCK_TOP + dy + (ROCK_BOT - ROCK_TOP) * k / 4
            cr.rectangle(x - w + 4, yy - 22, 2 * w - 8, 44); cr.set_source_rgb(*YEL); cr.fill()
        O.draw_star(cr, x, ROCK_TOP + dy + 160, 60, color=GOLD) if hasattr(O, "draw_star") else None
        sk_poly(cr, [(x - w - 15, ROCK_TOP + dy), (x, ROCK_TOP + dy - 220), (x + w + 15, ROCK_TOP + dy)], 6, sid=sid + 2, fill=BLUE)
        for d in (-1, 1):
            sk_poly(cr, [(x + d * w, ROCK_BOT + dy - 160), (x + d * (w + 90), ROCK_BOT + dy + 40), (x + d * w, ROCK_BOT + dy)], 5,
                    sid=sid + 3 + (d > 0), fill=BLUE)

FUSE_PTS = [(ROCK_X - 20, ROCK_BOT + 10), (ROCK_X - 90, ROCK_BOT + 120), (ROCK_X - 60, ROCK_BOT + 220), (ROCK_X - 140, ROCK_BOT + 300)]
def fuse_pt(u):
    """u 0 = the dangling end .. 1 = the rocket."""
    pts = FUSE_PTS[::-1]
    f = u * (len(pts) - 1); i = min(len(pts) - 2, int(f)); v = f - i
    return lerp(pts[i], pts[i + 1], v)

def draw_note(cr, x, y, s=1.0, check=0.0, sid=63080):
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.rotate(-0.04)
    sk_rect(cr, -190, -150, 190, 150, 4, sid=sid, fill=(0.99, 0.99, 0.96))
    for k in range(6):
        cr.move_to(-180, -110 + k * 50); cr.line_to(180, -110 + k * 50)
    cr.set_source_rgba(0.55, 0.70, 0.95, 0.5); cr.set_line_width(3); cr.stroke()
    draw_text(cr, "WILL YOU BE", 0, -105, 44, color=(25, 25, 40))
    draw_text(cr, "MY FRIEND?", 0, -50, 44, color=(25, 25, 40))
    for k, lab in enumerate(("YES", "NO")):
        bx = -150 + k * 180
        sk_rect(cr, bx, 25, bx + 50, 75, 3, sid=sid + 1 + k, fill=(1, 1, 1))
        draw_text(cr, lab, bx + 100, 50, 40, color=(25, 25, 40))
    if check > 0.01:
        u = min(1.0, check)
        a, b, c = (-150, 45), (-125, 80), (-80, -5)
        cr.move_to(*a)
        if u < 0.4: cr.line_to(*lerp(a, b, u / 0.4))
        else: cr.line_to(*b); cr.line_to(*lerp(b, c, (u - 0.4) / 0.6))
        cr.set_source_rgb(0.85, 0.15, 0.2); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.restore()

def draw_bracelet(cr, x, y, ang=0.0, s=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    cols = [RED, YEL, BLUE, PINK, (0.4, 0.8, 0.4)]
    for k in range(5):
        cr.save(); cr.translate(-40 + k * 20, 0)
        sk_ell(cr, 0, 0, 12, 34, 3, sid=63090 + k, fill=cols[k]); cr.restore()
    cr.restore()

def draw_match(cr, x, y, lit=True, t=0.0):
    sketch_line(cr, [(x, y + 40), (x, y - 40)], 7, sid=63095, amp=0.2, color=(0.85, 0.72, 0.5))
    sk_circ(cr, x, y - 44, 10, 3, sid=63096, fill=RED)
    if lit:
        fl = 1 + 0.15 * math.sin(t * 40)
        cr.save(); cr.translate(x, y - 66)
        cr.move_to(0, -38 * fl); cr.curve_to(22, -8, 16, 18, 0, 18); cr.curve_to(-16, 18, -22, -8, 0, -38 * fl)
        cr.set_source_rgb(1.0, 0.62, 0.15); cr.fill(); cr.restore()

# ================================================================ THE WAREHOUSE
NB_L, NB_R = E62.NB_L, E62.NB_R

def cat_up(t, which):
    if which == "L":
        if t < CAT_A: return 0.0
        return ramp(t, CAT_A, CAT_A + 0.3, "out") * (1 - ramp(t, CAT_IN, CAT_IN + 0.18, "inn"))
    if t < CATR_A: return 0.0
    return ramp(t, CATR_A, CATR_A + 0.25, "out") * (1 - ramp(t, CAT_IN + 0.15, CAT_IN + 0.33, "inn"))

def nb_crate(cr, t, x, which, sid):
    q = cat_up(t, which); top = FLOOR_Y - 760
    if q > 0.01:
        cr.save(); cr.rectangle(x - 400, top - 1000, 800, 1000); cr.clip()
        look = (1.0, 0.3) if which == "L" else (-1.0, 0.3)
        O.draw_cat(cr, x, top + 250 - 330 * q, s=1.15, t=t, kind="sit", col="black", face=1, look=look, sid=sid + 50)
        cr.restore()
    E62.draw_crate(cr, x, FLOOR_Y, t, lid=1.0, label=True, sid=sid)
    cr.save(); cr.translate(x - 300, top); cr.rotate(-0.5 * q)
    sk_rect(cr, -15, -32, 615, 0, 5, sid=sid + 12, fill=E62.WOODD); cr.restore()

def wh_world(cr, t):
    E62.wh_bg(cr, t)
    # the EXIT roller door in the back wall
    x0, x1, y0 = DOOR_X - 420, DOOR_X + 420, FLOOR_Y - 1250
    up = ramp(t, DOOR_UP, DOOR_UP + 0.4, "out")
    cr.rectangle(x0 - 60, y0 - 60, x1 - x0 + 120, FLOOR_Y - y0 + 60); cr.set_source_rgb(0.25, 0.23, 0.21); cr.fill()
    cr.rectangle(x0, y0, x1 - x0, FLOOR_Y - y0); cr.set_source_rgb(1.0, 0.96, 0.85); cr.fill()
    sh = (FLOOR_Y - y0) * (1 - up)
    if sh > 2:
        cr.rectangle(x0, y0, x1 - x0, sh); cr.set_source_rgb(0.55, 0.56, 0.58); cr.fill()
        for k in range(int(sh // 60) + 1):
            cr.move_to(x0, y0 + k * 60); cr.line_to(x1, y0 + k * 60)
        cr.set_source_rgba(0.2, 0.2, 0.22, 0.6); cr.set_line_width(5); cr.stroke()
    if up > 0:
        cr.save(); cr.move_to(x0, FLOOR_Y); cr.line_to(x1, FLOOR_Y); cr.line_to(x1 + 900, FLOOR_Y + 600); cr.line_to(x0 - 900, FLOOR_Y + 600)
        cr.close_path(); cr.set_source_rgba(1.0, 0.95, 0.8, 0.35 * up); cr.fill(); cr.restore()
    sk_rect(cr, x0 - 60, y0 - 60, x1 + 60, FLOOR_Y, 6, sid=63101)
    sk_rect(cr, DOOR_X - 170, y0 - 230, DOOR_X + 170, y0 - 100, 5, sid=63102, fill=(0.15, 0.65, 0.30))
    draw_text(cr, "EXIT", DOOR_X, y0 - 165, 84, color=(255, 255, 255))

def wh_props(cr, t, p, ly):
    if ly != "back": return
    nb_crate(cr, t, NB_L, "L", 63200)
    nb_crate(cr, t, NB_R, "R", 63250)
    E62.draw_crate(cr, KX - 20, FLOOR_Y, t, lid=1.0, label=True, sid=62700)
    E62.lid_on_floor(cr, KX + 560, FLOOR_Y, sid=62712)

def flash_ov(cr, t):
    if T_FLASH <= t < CUT_PG + 0.35:
        a = ramp(t, T_FLASH, CUT_PG - FR) if t < CUT_PG else 1 - ramp(t, CUT_PG, CUT_PG + 0.35)
        cr.set_source_rgba(1.0, 0.97, 0.88, a); cr.paint()

# ================================================================ THE PLAYGROUND
def _vis(cr):
    x0, y0 = cr.device_to_user(0, 0); x1, y1 = cr.device_to_user(L.W, L.H)
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def swing_set(cr, x, t):
    w, h = 1000, 1150
    for d in (-1, 1):
        sketch_line(cr, [(x + d * w / 2 - d * 140, FLOOR_Y - 60), (x + d * w / 2, FLOOR_Y - h), (x + d * w / 2 + d * 140, FLOOR_Y - 60)],
                    14, sid=63300 + (d > 0), amp=0.3, color=METAL)
    sketch_line(cr, [(x - w / 2, FLOOR_Y - h), (x + w / 2, FLOOR_Y - h)], 16, sid=63302, amp=0.2, color=METAL)
    for k, sx in enumerate((x - 220, x + 220)):
        ang = 0.25 * math.sin(t * 2.2 + k * 1.3) * (1.0 if k == 0 else 0.25)
        cx, cy = sx, FLOOR_Y - h
        ln = 760
        bx, by = cx + ln * math.sin(ang), cy + ln * math.cos(ang)
        for dd in (-70, 70):
            sketch_line(cr, [(cx + dd, cy), (bx + dd * math.cos(ang), by - dd * math.sin(ang))], 4, sid=63310 + k * 2 + (dd > 0), amp=0.2,
                        color=(0.3, 0.3, 0.33))
        cr.save(); cr.translate(bx, by); cr.rotate(-ang)
        sk_rect(cr, -95, -10, 95, 22, 4, sid=63320 + k, fill=RUBBER); cr.restore()

def slide(cr, x):
    sketch_line(cr, [(x - 300, FLOOR_Y - 40), (x - 300, FLOOR_Y - 900)], 12, sid=63330, amp=0.3, color=METAL)
    sketch_line(cr, [(x - 160, FLOOR_Y - 40), (x - 160, FLOOR_Y - 900)], 12, sid=63331, amp=0.3, color=METAL)
    for k in range(6):
        y = FLOOR_Y - 140 - k * 140
        sketch_line(cr, [(x - 300, y), (x - 160, y)], 8, sid=63332 + k, amp=0.2, color=METAL)
    sk_rect(cr, x - 330, FLOOR_Y - 940, x - 120, FLOOR_Y - 900, 4, sid=63340, fill=YEL)
    sk_poly(cr, [(x - 130, FLOOR_Y - 930), (x + 500, FLOOR_Y - 120), (x + 640, FLOOR_Y - 60), (x + 640, FLOOR_Y - 20), (x + 480, FLOOR_Y - 70),
                 (x - 130, FLOOR_Y - 870)], 5, sid=63341, fill=(0.95, 0.40, 0.30))

def sandbox(cr, x):
    sk_rect(cr, x - 420, FLOOR_Y - 120, x + 420, FLOOR_Y - 30, 5, sid=63350, fill=(0.65, 0.45, 0.28))
    cr.save(); cr.translate(x, FLOOR_Y - 120); cr.scale(1, 0.25); cr.arc(0, 0, 380, math.pi, 2 * math.pi); cr.set_source_rgb(0.94, 0.85, 0.60)
    cr.fill(); cr.restore()
    sk_poly(cr, [(x + 120, FLOOR_Y - 140), (x + 170, FLOOR_Y - 230), (x + 230, FLOOR_Y - 140)], 4, sid=63351, fill=(0.3, 0.6, 0.9))
    sketch_line(cr, [(x - 150, FLOOR_Y - 140), (x - 60, FLOOR_Y - 300)], 8, sid=63352, amp=0.2, color=(0.9, 0.3, 0.3))

def pg_world(cr, t):
    vx0, vy0, vx1, vy1 = _vis(cr)
    a, b = vx0 - 50, vx1 + 50
    # dusk sky, solid bands
    top = min(vy0, FLOOR_Y - 600) - 100
    y = FLOOR_Y - 420; k = 0
    cr.rectangle(a, y - 400, b - a, 500); cr.set_source_rgb(*SKY[0]); cr.fill()
    y -= 400
    while y > top:
        col = SKY[min(len(SKY) - 1, 1 + k // 2)]
        cr.rectangle(a, y - 420, b - a, 421); cr.set_source_rgb(*col); cr.fill()
        y -= 420; k += 1
    # first stars
    rr = random.Random(63)
    for i in range(120):
        sx = PG + rr.uniform(-6000, 6000); sy = FLOOR_Y - rr.uniform(2300, 6500)
        if a < sx < b:
            cr.arc(sx, sy, rr.uniform(4, 8), 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.92, 0.7); cr.fill()
    # low sun
    cr.arc(PG - 2300, FLOOR_Y - 520, 260, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.82, 0.55, 0.5); cr.fill()
    # houses far back (silhouettes)
    for i in range(int((a - PG) // 700) - 1, int((b - PG) // 700) + 2):
        hx = PG + i * 700; hh = 380 + 90 * ((i * 7) % 3)
        cr.move_to(hx, FLOOR_Y - 420); cr.line_to(hx, FLOOR_Y - 420 - hh); cr.line_to(hx + 280, FLOOR_Y - 420 - hh - 170)
        cr.line_to(hx + 560, FLOOR_Y - 420 - hh); cr.line_to(hx + 560, FLOOR_Y - 420); cr.close_path()
        cr.set_source_rgb(0.42, 0.30, 0.42); cr.fill()
        cr.rectangle(hx + 220, FLOOR_Y - 420 - hh + 90, 110, 90); cr.set_source_rgba(1.0, 0.85, 0.45, 0.8); cr.fill()
    # grass + rubber ground
    cr.rectangle(a, FLOOR_Y - 420, b - a, 300); cr.set_source_rgb(*GRASS); cr.fill()
    cr.rectangle(a, FLOOR_Y - 120, b - a, max(600, vy1 - FLOOR_Y + 200)); cr.set_source_rgb(*DIRT); cr.fill()
    sketch_line(cr, [(a, FLOOR_Y - 120), (b, FLOOR_Y - 120)], 4, sid=63400, amp=0.6, alpha=0.6)
    # chain-link fence
    fy0, fy1 = FLOOR_Y - 820, FLOOR_Y - 380
    for i in range(int((a - PG) // 900) - 1, int((b - PG) // 900) + 2):
        px = PG + 150 + i * 900
        sketch_line(cr, [(px, fy1 + 20), (px, fy0 - 20)], 10, sid=63401 + (i % 5), amp=0.2, color=(0.45, 0.47, 0.52))
    sketch_line(cr, [(a, fy0), (b, fy0)], 7, sid=63410, amp=0.2, color=(0.45, 0.47, 0.52))
    for i in range(int((a - PG) // 60) - 1, int((b - PG) // 60) + 2):
        x = PG + i * 60
        cr.move_to(x, fy0); cr.line_to(x + 440, fy1); cr.move_to(x + 440, fy0); cr.line_to(x, fy1)
    cr.set_source_rgba(0.40, 0.42, 0.48, 0.45); cr.set_line_width(3); cr.stroke()
    # sign on the fence
    sk_rect(cr, PG + 1950, FLOOR_Y - 760, PG + 2650, FLOOR_Y - 560, 5, sid=63420, fill=(0.20, 0.45, 0.30))
    draw_text(cr, "PLAYGROUND", PG + 2300, FLOOR_Y - 690, 62, color=(255, 250, 230))
    draw_text(cr, "OPEN TILL DARK", PG + 2300, FLOOR_Y - 615, 38, color=(255, 250, 230))
    slide(cr, PG - 2700)
    swing_set(cr, SWX, t)
    sandbox(cr, PG + 2450)
    # lamp post (just lit)
    sketch_line(cr, [(LAMPX, FLOOR_Y - 60), (LAMPX, FLOOR_Y - 1500)], 14, sid=63430, amp=0.2, color=(0.2, 0.2, 0.24))
    cr.arc(LAMPX, FLOOR_Y - 1530, 140, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.9, 0.6, 0.25); cr.fill()
    sk_circ(cr, LAMPX, FLOOR_Y - 1530, 55, 5, sid=63431, fill=(1.0, 0.92, 0.6))
    O.draw_bench(cr, BEN, FLOOR_Y - 10)

# ================================================================ NPCs
SIT = dict(head=(540, 752), neck=(540, 878), hip=(540, 1228), lknee=(400, 1300), rknee=(680, 1300),
           lfoot=(430, FLOOR_Y), rfoot=(650, FLOOR_Y), lelb=(465, 1075), lhand=(462, 1200),
           relb=(615, 1075), rhand=(618, 1200), lfoot_dir=-0.5, rfoot_dir=0.5, nowalk=1.0)
L.POSES["sit_bench"] = SIT
L.POSES["read"] = dict(SIT, lelb=(430, 950), lhand=(400, 790), relb=(650, 950), rhand=(680, 790), lhand_t="grip", rhand_t="grip")
L.POSES["read_hi"] = dict(SIT, lelb=(420, 880), lhand=(400, 690), relb=(660, 880), rhand=(680, 690), lhand_t="grip", rhand_t="grip")
L.POSES["read_low"] = dict(SIT, lelb=(430, 1010), lhand=(420, 940), relb=(650, 1010), rhand=(660, 940), lhand_t="grip", rhand_t="grip")
L.POSES["carry_paper"] = dict(relb=(620, 960), rhand=(600, 1080), rhand_t="grip")

# --- the newspaper guy
GX = BEN + 250
NG = NPC(GX, "read", "deadpan", s=0.95, turn=-0.3)
NG.key(SC1 + 0.15, "read_hi", "deadpan", dur=0.3)
NG.key(SC2 + 0.15, "read_hi", "deadpan", dur=0.35, hop=0)
NG.key(G_LOWER, "read_low", "deadpan", dur=0.35, turn=-0.8, look=(-1.0, 0.4), lid=0.35)
NG.key(G_LOWER + 0.4, "read_low", "dead_stare", dur=0.2, turn=-0.8, look=(-1.0, 0.5), lid=0.25)
NG.key(G_FOLD, "read_low", "deadpan", dur=0.3, turn=-0.6, look=(-0.8, 0.2), lid=0.4)
NG.key(G_UP, "carry_paper", "deadpan", dur=0.3, turn=0.6, look=(1.0, 0.0), lid=0.4)
NG.move(G_WALK0, BEN + 2800, G_WALK1 - G_WALK0)
NG.blinks = [G_LOWER + 0.9]
NG.done()

def paper_state(t):
    """(x, y, folded) in world, from the guy's hands."""
    p, x = NG.pose_at(t)
    hl = NG.world_pt(t, p["lhand"]); hr = NG.world_pt(t, p["rhand"])
    cx, cy = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
    fold = ramp(t, G_FOLD, G_FOLD + 0.3)
    return cx, cy, fold

def ng_extra(cr, t, p):
    draw_cap(cr, p)

def draw_ng(cr, t):
    if t >= G_WALK1: return
    p = NG.draw(cr, t, ng_extra)
    cx, cy, fold = paper_state(t)
    if fold < 0.5:
        draw_paper(cr, cx, cy - 60 + 200 * ramp(t, G_LOWER, G_LOWER + 0.35), folded=fold)
    else:
        hr = NG.world_pt(t, p["rhand"])
        cr.save(); cr.translate(hr[0], hr[1]); cr.rotate(0.3); draw_paper(cr, 0, 0, folded=1.0); cr.restore()
    # mittens over the paper edge
    for hd, el, sd in (("lhand", "lelb", -1), ("rhand", "relb", 1)):
        if fold < 0.5:
            cr.save(); cr.translate(GX, FLOOR_Y); cr.scale(NG.s, NG.s); cr.translate(-GX, -FLOOR_Y)
            L.draw_hand(cr, p[hd], p[el], "mitt", sd, sid=63500 + (sd > 0)); cr.restore()

# --- the jogger
JX0 = PG + 2400
JG = NPC(JX0, "stand", "determined", s=0.85, turn=-0.6, look=(-1.0, 0.0), run=0.0)
JG.move(J0, PG + 900, J_STOP - J0, ease="out", run=1.0)
JG.key(J0, "stand", "determined", dur=0.1, turn=-0.6, look=(-1.0, 0.0), run=0.0)
JG.key(J_SEE, "stand", "shocked", dur=0.12, ease="snap", turn=-0.8, look=(-1.0, 0.1), eyescale=1.25, curl_up=1.0)
JG.key(J_STOP + 0.25, "cower", "scared", dur=0.2, turn=-0.8, look=(-1.0, 0.0))
JG.key(J_GO - 0.1, "stand", "scared", dur=0.12, turn=0.6, look=(1.0, 0.0))
JG.move(J_GO, PG + 4200, J1 - J_GO, ease="inn", run=1.0)
JG.done()
JG_Y = 0

def draw_jogger(cr, t):
    if not (J0 <= t < J1 + 0.1): return
    cr.save(); cr.translate(0, JG_Y)
    p = JG.draw(cr, t, lambda c, tt, pp: O.draw_headband(c, pp, col=(0.95, 0.30, 0.35)))
    cr.restore()
    if J_STOP - 0.2 <= t < J_STOP + 0.4:
        x = JG.XT.at(t)
        for k in range(3):
            O.draw_smoke_puff(cr, x - 120 - 60 * k, FLOOR_Y + JG_Y - 20, 50 + 30 * (t - J_STOP + 0.2), alpha=0.6)
    if J_GO <= t < J1:
        x = JG.XT.at(t)
        for k in range(4):
            yy = FLOOR_Y + JG_Y - 300 - k * 120
            cr.move_to(x - 200, yy); cr.line_to(x - 200 - 500, yy)
        cr.set_source_rgba(0.1, 0.1, 0.12, 0.5); cr.set_line_width(6); cr.stroke()

# --- the friend (blue beanie)
FX_STOP = PG + 560
FD = NPC(PG + 1900, "stand", "deadpan", s=1.0, turn=-0.4, look=(-0.3, -1.0))
FD.move(F0, FX_STOP, F1 - F0, ease="out")
FD.key(F0, "stand", "deadpan", dur=0.1, turn=0.2, look=(-0.3, -1.0), lid=0.3)
FD.key(F1 + 0.05, "stand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -0.1), lid=0.35)
FD.key(F_POINT, "point_up", "deadpan", dur=0.25, turn=-0.3, look=(-0.4, -1.0), lid=0.35)
FD.key(F_AT, "stand", "deadpan", dur=0.25, turn=-0.6, look=(-1.0, 0.0), lid=0.35, lelb=(420, 900), lhand=(300, 860), lhand_t="point")
FD.key(T_NOD + 0.4, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.35)
FD.key(NOTE0 + 1.3, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.5), lid=0.35)
FD.key(F_TAP - 0.3, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.6), lid=0.35, lean=-0.06, lelb=(400, 880), lhand=(250, 870), lhand_t="point")
FD.key(F_TAP + 0.35, "stand", "deadpan", dur=0.3, turn=-0.6, look=(-1.0, 0.0), lid=0.3)
FD.key(BUMP0, "stand", "deadpan", dur=0.35, turn=-0.6, look=(-1.0, 0.0), lid=0.3, lelb=(400, 930), lhand=(265, 900), lhand_t="fist")
FD.key(BUMP + 0.3, "stand", "deadpan", dur=0.4, turn=-0.6, look=(-1.0, 0.0), lid=0.3)
FD.key(SMILE + 0.25, "stand", "happy", dur=0.5, turn=-0.5, look=(-1.0, 0.0), smile=0.55, eyes="normal", lid=0.15)
# the bench (after the cut)
FB_X = BEN + 190
FD.move(CUT_BENCH - FR, FB_X, 0.001, walk=False)
FD.key(CUT_BENCH - FR, "sit_bench", "happy", dur=0.0, turn=-0.4, look=(-0.6, 0.0), smile=0.4, lid=0.15)
FD.key(BR0, "sit_bench", "deadpan", dur=0.3, turn=0.2, look=(0.3, 0.9), lid=0.3, lelb=(470, 1100), lhand=(470, 1150))
FD.key(BR_POP - 0.05, "sit_bench", "deadpan", dur=0.2, ease="back", turn=-0.4, look=(-0.6, 0.0), lid=0.3, lelb=(430, 980), lhand=(330, 960), lhand_t="grip")
FD.key(BR_ON + 0.2, "sit_bench", "deadpan", dur=0.35, turn=-0.5, look=(-1.0, 0.4), lid=0.3)
FD.key(T_US4 + 0.15, "sit_bench", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.3)
FD.key(CUT_ASK - FR, "sit_bench", "deadpan", dur=0.0, turn=-0.5, look=(-1.0, 0.2), lid=0.3, smile=0.4)
FD.blinks = [F1 + 0.6, BUMP + 0.6, BLINK2, CUT_ASK + 3.0, CUT_ASK + 8.0, CUT_ASK + 12.5]
FD.done()

def fd_dig(t):
    """friend's left hand digs at his own hip before the bracelet pop."""
    return BR0 + 0.25 <= t < BR_POP - 0.05

def draw_friend(cr, t):
    if t < F0: return
    def extra(c, tt, p):
        draw_beanie(c, p)
        if tt >= BR_POP - 0.05 and tt < BR_ON and tt >= CUT_BENCH:
            hx, hy = p["lhand"]
            draw_bracelet(c, hx, hy - 50, ang=0.2, s=1.0)
        draw_tag(c, p, written=1.0, sid=63600, s=0.95)
    # dig wiggle
    if fd_dig(t):
        pass
    FD.draw(cr, t, extra)
    if BR_POP <= t < BR_POP + 0.35:
        p, x = FD.pose_at(t)
        hx, hy = FD.world_pt(t, p["lhand"])
        L.burst_lines(cr, hx, hy - 60, (t - BR_POP) / 0.4, r0=80, r1=150, n=10, sid=9)

# ================================================================ HIM: helpers
def dig_pull(t0, hold_pose, look=(0.4, -0.2), body0="stand", deep=False, dur=1.4, **kw):
    """the signature gag: eyes down, hand digs around at his hip (no pocket), POP - it's in his hand."""
    S.set(t0, body0, "deadpan", dur=0.35, look=(0.35, 0.9), tilt=0.05, **kw)
    td = dur
    def hk(tt, p):
        if t0 + 0.2 <= tt < t0 + td - 0.05:
            hip = p["hip"]
            POCK = (hip[0] + 55, hip[1] - 20 + (60 if deep else 0))
            u = ramp(tt, t0 + 0.2, t0 + 0.45)
            dig = ramp(tt, t0 + 0.45, t0 + 0.55) * (1 - ramp(tt, t0 + td - 0.25, t0 + td - 0.15))
            amp = 2.0 if deep else 1.0
            p["rhand"] = lerp(p["rhand"], (POCK[0] + 14 * amp * math.sin(tt * 24) * dig, POCK[1] + 6 * amp * math.sin(tt * 31) * dig), u)
            if deep:
                p["lean"] = p.get("lean", 0.0) + 0.10 * dig
        return p
    S.hook(hk)
    S.sfx(t0 + 0.5, "rummage", 0.04, dur=td - 0.7)
    S.set(t0 + td - 0.05, hold_pose, "deadpan", dur=0.2, ease="back", look=look, **kw)
    S.sfx(t0 + td, "pop", 0.07)
    return t0 + td

def burst_at(t0, getpt, r0=90, r1=160):
    def pr(cr, tt, p, ly):
        if ly == "front" and t0 <= tt < t0 + 0.35:
            x, y = getpt(tt, p)
            L.burst_lines(cr, x, y, (tt - t0) / 0.4, r0=r0, r1=r1, n=10, sid=9)
    S.prop(pr)

# ================================================================ poses (him)
def P_(name, **kw): L.POSES[name] = kw
P_("offer_hand", lelb=(420, 940), lhand=(300, 960), lhand_t="open")
P_("hold_tag", relb=(640, 940), rhand=(660, 820), rhand_t="grip")
P_("slap_tag", relb=(560, 960), rhand=(492, 905), rhand_t="flat")
P_("write_tag", relb=(600, 980), rhand=(520, 930), rhand_t="grip", lelb=(470, 960), lhand=(480, 940))
P_("hold_pole", relb=(670, 820), rhand=(760, 620), rhand_t="grip")
P_("plant", relb=(720, 860), rhand=(890, 840), rhand_t="grip")
P_("arms_wide", lelb=(380, 820), lhand=(240, 740), relb=(700, 820), rhand=(840, 740), lhand_t="open", rhand_t="open")
P_("hold_match", relb=(640, 900), rhand=(690, 820), rhand_t="grip")
P_("light", relb=(640, 960), rhand=(675, 1085), rhand_t="grip")
P_("ears", lelb=(400, 800), lhand=(418, 650), relb=(680, 800), rhand=(662, 650), lhand_t="flat", rhand_t="flat")
P_("hold_note", relb=(680, 900), rhand=(820, 850), rhand_t="grip")
P_("bump", relb=(680, 920), rhand=(815, 900), rhand_t="fist")
P_("sit_give", **dict(SIT, relb=(640, 1040), rhand=(730, 1010), rhand_t="open"))
P_("sit_admire", **dict(SIT, relb=(650, 1000), rhand=(600, 860), rhand_t="mitt"))

# ================================================================ scene
HX0 = KX - 20                     # his body centre in the warehouse
S = M.Scene(start_body="stand", start_face="deadpan", x0=HX0 - 540)
S.auto_blinks = True
S.floor = False
S.card("parrothaircut", "He tries to make a friend.", "0", t0=0.3)
CAM_W = cam(KX - 20, 0.56)
S.camkeys[0] = (0.0, CAM_W, 0); S.cam = CAM_W

def world(cr, t):
    if in_wh(t): wh_world(cr, t)
    else: pg_world(cr, t)
S.background(world)

# ---------------------------------------------------------------- A: the warehouse
S.read_card(T_READ, react="deadpan", lines=1, dur=1.15, face="deadpan")
S.sfx(CAT_A, "squeak", 0.03)
S.set(CAT_A + 0.2, "stand", "deadpan", dur=0.25, turn=-0.5, look=(-1.0, -0.2), lid=0.35)
S.set(T_OFFER, "offer_hand", "deadpan", dur=0.3, turn=-0.5, look=(-1.0, -0.2), lid=0.3)
S.sfx(CATR_A, "squeak", 0.025)
S.sfx(CAT_IN + 0.12, "tok", 0.05); S.sfx(CAT_IN + 0.3, "tok", 0.05)
S.set(CAT_IN + 0.15, "offer_hand", "deadpan", dur=0.2, turn=-0.5, look=(-1.0, 0.0), lid=0.45)
S.set(T_LOOKR, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, -0.1), lid=0.35)
S.camera(RUN0, *cam(KX + 1500, 0.5), 0.9, "smooth")
S.run_to(RUN0, DOOR_X - 540 - 200, RUN_D)
S.sfx(RUN0, "whoosh", 0.04)
S.sfx(DOOR_UP, "slide_up", 0.04, dur=0.4)

# ---------------------------------------------------------------- B: the playground
HXP = PG - 200
CAM_P = cam(PG + 150, 0.56)
S.cut(CUT_PG - FR, cam=CAM_P, x=PG - 1500 - 540)
S.set(CUT_PG - FR, "stand", "deadpan", dur=0.0, run=1.0, turn=0.5, look=(1.0, 0.0), lean=0.1)
S.xkeys.append((CUT_PG, HXP - 540, 0.55, "out")); S.x = HXP - 540
S.set(CUT_PG + 0.4, "stand", "deadpan", dur=0.15, nowalk=1.0, lean=-0.1, turn=0.4, look=(1.0, 0.0))
S.sfx(CUT_PG + 0.35, "skid", 0.06, dur=0.35)
S.set(CUT_PG + 0.62, "stand", "deadpan", dur=0.3, ease="back", turn=0.0, look=(-0.8, -0.2), lid=0.3)
S.sfx(CUT_PG + 0.7, "squeak", 0.02)
S.set(CUT_PG + 0.95, "stand", "deadpan", dur=0.3, turn=0.3, look=(0.9, 0.0), lid=0.35)
def skid_puffs(cr, t, p, ly):
    if ly == "front" and CUT_PG + 0.3 <= t < CUT_PG + 1.1:
        u = (t - CUT_PG - 0.3) / 0.8
        for k in range(3):
            O.draw_smoke_puff(cr, p["lfoot"][0] - 80 - 70 * k - 100 * u, FLOOR_Y - 30, 40 + 50 * u, alpha=0.6 * (1 - u))
S.prop(skid_puffs)

# the sticker
TAG_POP = dig_pull(TAG0, "hold_tag", look=(0.6, -0.1))
burst_at(TAG_POP, lambda tt, p: (p["rhand"][0], p["rhand"][1] - 40))
S.set(TAG_POP + 0.3, "hold_tag", "deadpan", dur=0.2, look=(0.5, -0.1), lid=0.35)
S.set(T_SLAP - 0.15, "slap_tag", "deadpan", dur=0.15, ease="snap", look=(0.0, 0.8), lid=0.3, tilt=0.05)
S.sfx(T_SLAP, "pat", 0.08)
S.set(T_WRITE, "write_tag", "deadpan", dur=0.2, look=(0.0, 0.9), lid=0.35, tilt=0.08)
S.sfx(T_WRITE + 0.05, "scribble", 0.03, dur=0.35)
S.set(T_US1, "stand", "dead_stare", dur=0.25, look=(0.0, 0.0), lid=0.3)

def tag_state(t):
    return t >= T_SLAP

def him_tag(cr, t, p, ly):
    if ly != "front": return
    if TAG_POP <= t < T_SLAP:
        hx, hy = p["rhand"]; tag_card(cr, hx - 10, hy - 50)
    if tag_state(t):
        # the ask: the clipboard covers his chest while it's up front; sticker always drawn (the clipboard draws after)
        draw_tag(cr, p, written=ramp(t, T_WRITE + 0.05, T_WRITE + 0.4, "linear"))
S.prop(him_tag)

# the bench
SIT_X0 = BEN - 260
S.set(WALK0 - 0.1, "stand", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.0), lid=0.35)
S.xkeys.append((WALK0, SIT_X0 - 540, WALK_D, "smooth")); S.x = SIT_X0 - 540
S.camera(WALK0, *cam(BEN - 20, 0.62), 1.2, "smooth")
S.set(T_SIT - 0.2, "sit_bench", "deadpan", dur=0.3, turn=0.3, look=(0.9, 0.0), lid=0.4)
S.sfx(T_SIT + 0.05, "thud", 0.05)
for i, (ts, dx) in enumerate(((SC1, 100), (SC2, 90))):
    S.xkeys.append((ts, SIT_X0 + dx * (i + 1) - 540, 0.18, "snap"))
    S.set(ts, "sit_bench", "deadpan", dur=0.08, ease="snap", turn=0.5, look=(1.0, -0.2), lid=0.35, hop=18)
    S.set(ts + 0.12, "sit_bench", "deadpan", dur=0.12, turn=0.5, look=(1.0, -0.2), lid=0.35)
    S.sfx(ts + 0.1, "squeak", 0.03)
    S.sfx(ts + 0.35, "flip", 0.03)
S.x = SIT_X0 + 190 - 540
S.set(PEEK, "sit_bench", "deadpan", dur=0.35, turn=0.7, look=(1.0, -0.6), lid=0.3, lean=0.16)
S.set(G_LOWER + 0.1, "sit_bench", "deadpan", dur=0.25, turn=0.6, look=(1.0, -0.1), lid=0.35, lean=0.06)
S.set(G_LOWER + 0.4, "sit_bench", "dead_stare", dur=0.2, turn=0.6, look=(1.0, 0.0), lid=0.3, lean=0.04)
S.sfx(G_FOLD + 0.05, "flip", 0.05)
S.set(T_WATCH, "sit_bench", "deadpan", dur=0.6, turn=0.7, look=(1.0, 0.0), lid=0.4)
for k in range(4): S.sfx(G_WALK0 + 0.1 + 0.36 * k, "step", 0.04)
S.set(T_US2, "sit_bench", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.35)

# FREE HUGS
HUG_X = PG + 240
S.set(STAND - 0.1, "stand", "deadpan", dur=0.25, ease="back", turn=-0.3, look=(-0.8, 0.0), lid=0.35)
S.xkeys.append((STEP0, HUG_X - 540, 0.6, "smooth")); S.x = HUG_X - 540
S.camera(STEP0, *cam(PG + 520, 0.56), 0.8, "smooth")
SIGN_POP = dig_pull(HUG0, "hold_pole", look=(0.5, -0.6))
burst_at(SIGN_POP, lambda tt, p: (p["rhand"][0], p["rhand"][1] - 200), r0=150, r1=260)
SIGN_X = HUG_X + 350
S.set(T_PLANT - 0.2, "plant", "deadpan", dur=0.2, ease="snap", turn=0.4, look=(0.8, 0.6), lid=0.35, tilt=0.04)
S.sfx(T_PLANT, "thud", 0.07)
S.set(T_ARMS, "arms_wide", "deadpan", dur=0.4, ease="back", look=(0.0, 0.0), lid=0.3)
S.set(J_SEE - 0.25, "arms_wide", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.1), lid=0.3)
S.sfx(J0, "step", 0.03); S.sfx(J0 + 0.25, "step", 0.03); S.sfx(J0 + 0.5, "step", 0.03)
S.sfx(J_STOP - 0.1, "skid", 0.06, dur=0.35)
S.sfx(J_GO, "whoosh", 0.08, dur=0.5)
S.set(J_GO + 0.3, "arms_wide", "deadpan", dur=0.4, turn=-0.5, look=(-1.0, -0.1), lid=0.4)
S.sfx(SIGN_FLAT, "thud", 0.06)
S.set(SIGN_FLAT + 0.15, "arms_wide", "deadpan", dur=0.3, turn=0.4, look=(0.8, 0.7), lid=0.45)
S.set(T_LOWER, "stand", "deadpan", dur=0.6, turn=0.0, look=(0.0, 0.0), lid=0.45)

def sign_state(t):
    """(x, yb, ang) of the FREE HUGS sign or None."""
    if t < SIGN_POP: return None
    if t < T_PLANT: return ("hand",)
    if t < SIGN_SPIN: return (SIGN_X, FLOOR_Y, 0.0)
    if t < SIGN_FLAT:
        u = ramp(t, SIGN_SPIN, SIGN_FLAT, "inn")
        return (SIGN_X, FLOOR_Y, 1.57 * u + 0.12 * math.sin(u * 18))
    return (SIGN_X, FLOOR_Y, 1.57)

def hug_sign(cr, t, p, ly):
    st = sign_state(t)
    if st is None: return
    if st[0] == "hand":
        if ly != "front": return
        hx, hy = p["rhand"]
        draw_hug_sign(cr, hx, hy + 780, 0.0)
        return
    if ly != "back": return
    x, yb, ang = st
    if t >= SIGN_FLAT:
        # lying flat on the ground (seen edge-on): the stick + the board as a thin slab
        sketch_line(cr, [(SIGN_X, FLOOR_Y - 8), (SIGN_X + 840, FLOOR_Y - 8)], 12, sid=63050, amp=0.3, color=(0.55, 0.38, 0.22))
        sk_rect(cr, SIGN_X + 840, FLOOR_Y - 34, SIGN_X + 1180, FLOOR_Y - 2, 4, sid=63051, fill=(0.99, 0.97, 0.90))
        return
    draw_hug_sign(cr, SIGN_X, yb, ang)
S.prop(hug_sign)

# the rocket
S.set(T_SKY, "stand", "deadpan", dur=0.4, turn=0.0, look=(0.2, -1.0), lid=0.3)
S.set(T_US3, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, 0.0), lid=0.3)
ROCK_POP = dig_pull(ROCK0, "stand", look=(0.6, -0.4), deep=True, dur=1.6)
burst_at(ROCK_POP, lambda tt, p: (ROCK_X, FLOOR_Y - 1000), r0=300, r1=520)
S.shake(ROCK_POP, 0.3, 8)
S.camera(ROCK_POP, *cam(PG + 330, 0.5), 0.8, "smooth")
S.set(T_LOOKUP, "stand", "deadpan", dur=1.0, turn=0.5, look=(0.8, -1.0), lid=0.3)
MATCH_POP = dig_pull(MATCH0, "hold_match", look=(0.5, -0.2), dur=1.0)
S.sfx(MATCH_POP + 0.1, "zip", 0.03, dur=0.15)
S.set(LIGHT - 0.25, "light", "deadpan", dur=0.25, turn=0.5, look=(1.0, 0.3), lid=0.35)
S.sfx(FUSE0, "simmer", 0.05, dur=FUSE1 - FUSE0)
S.xkeys.append((BACK0, PG - 20 - 540, 0.6, "smooth")); S.x = PG - 20 - 540
S.set(BACK0, "stand", "deadpan", dur=0.25, turn=0.6, look=(1.0, 0.4), lid=0.3)
S.set(T_EARS, "ears", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.3), lid=0.2)
for k in range(4): S.sfx(T_EARS + 0.3 + 0.2 * k, "tick", 0.03)
S.sfx(LAUNCH, "whoosh", 0.1, dur=0.9); S.sfx(LAUNCH, "slide_up", 0.04, dur=0.9)
S.set(LAUNCH + 0.15, "ears", "deadpan", dur=0.4, turn=0.3, look=(0.3, -1.0), lid=0.1)
CAM_SKY = cam(PG + 250, 0.42, up=2070)
S.camera(LAUNCH + 0.05, *CAM_SKY, 0.9, "smooth")
S.sfx(BURST, "kaboom", 0.45, dur=2.2); S.shake(BURST, 0.6, 16)
S.sfx(BURST + 0.4, "twinkle", 0.05); S.sfx(BURST + 1.0, "twinkle", 0.04)
S.camera(CAM_DN, *cam(PG + 200, 0.56), 0.45, "smooth")
S.set(CAM_DN, "stand", "dead_stare", dur=0.3, turn=0.0, look=(0.0, -1.0), lid=0.2)
S.sfx(BONK, "bonk", 0.12)
S.set(BONK, "stand", "deadpan", dur=0.06, ease="snap", squash=0.35, look=(0.0, -0.4), lid=0.5)
S.set(BONK + 0.25, "stand", "deadpan", dur=0.4, ease="back", squash=0.0, look=(0.0, 0.0), lid=0.45)
S.sfx(BONK + 0.4, "tok", 0.04)
S.set(HOLD0, "stand", "dead_stare", dur=0.4, look=(0.0, 0.0), lid=0.4)

def rocket_dy(t):
    if t < LAUNCH: return 0.0
    u = t - LAUNCH
    return -(1800 * u * u + 600 * u)

def rocket_prop(cr, t, p, ly):
    if t < ROCK_POP or t >= BURST:
        pass
    if ly == "back" and ROCK_POP <= t < BURST:
        dy = rocket_dy(t)
        cr.save()
        if t < ROCK_POP + 0.25:
            s = 0.3 + 0.7 * min(1.0, (t - ROCK_POP) / 0.25)
            cr.translate(ROCK_X, FLOOR_Y); cr.scale(s, s); cr.translate(-ROCK_X, -FLOOR_Y)
        if t >= LAUNCH:
            # exhaust trail: runs from the rocket down off the bottom of the frame, tapering
            for k in range(14):
                f = k / 14
                y = ROCK_BOT + dy + 60 + f * (abs(dy) + 600)
                cr.arc(ROCK_X + 20 * math.sin(k * 1.7 + t * 9), y, 70 * (1 - f) + 18, 0, 2 * math.pi)
                cr.set_source_rgba(1.0, 0.75 - 0.4 * f, 0.3, 0.85 * (1 - f)); cr.fill()
        draw_rocket(cr, ROCK_X, dy)
        cr.restore()
        if t < LAUNCH:
            # the fuse
            u = ramp(t, FUSE0, FUSE1, "linear") if t >= FUSE0 else 0.0
            pts = FUSE_PTS[::-1]
            vis = [fuse_pt(v / 20) for v in range(21) if v / 20 >= u]
            if len(vis) > 1:
                sketch_line(cr, vis, 5, sid=63700, amp=0.3, color=(0.25, 0.22, 0.18))
            if t >= FUSE0:
                sx, sy = fuse_pt(u)
                rr = random.Random(int(t * 30))
                for k in range(8):
                    a = rr.uniform(0, 2 * math.pi); r = rr.uniform(20, 60)
                    cr.move_to(sx, sy); cr.line_to(sx + r * math.cos(a), sy + r * math.sin(a))
                cr.set_source_rgb(1.0, 0.8, 0.3); cr.set_line_width(5); cr.stroke()
                cr.arc(sx, sy, 16, 0, 2 * math.pi); cr.set_source_rgb(1.0, 0.95, 0.7); cr.fill()
        if LAUNCH <= t < LAUNCH + 1.0:
            u = (t - LAUNCH) / 1.0
            for k in range(5):
                d = -1 if k % 2 else 1
                O.draw_smoke_puff(cr, ROCK_X + d * (100 + 160 * u + 50 * k), FLOOR_Y - 60 - 40 * k * u, 80 + 120 * u, alpha=0.8 * (1 - u))
    # the empty stick falls back down and bonks him, then lies on the ground
    if ly == "front" and t >= BONK - 0.45:
        hx, hy = p["head"]
        if t < BONK:
            u = ramp(t, BONK - 0.45, BONK, "inn")
            x = hx + 20; ytop = lerp(hy - 2600, hy - C.HEAD_R - 900, u)
            cr.save(); cr.translate(x, ytop + 900); cr.rotate(0.15)
            sketch_line(cr, [(0, -900), (0, 0)], 16, sid=63710, amp=0.3, color=(0.55, 0.38, 0.22)); cr.restore()
        else:
            u = ramp(t, BONK, BONK + 0.5, "out")
            x0 = hx + 20; x1 = hx - 380
            ang = lerp(0.15, -1.53, u)
            yb = lerp(hy - C.HEAD_R, FLOOR_Y - 10, u)
            if t >= BONK + 0.5: yb = FLOOR_Y - 10
            cr.save(); cr.translate(lerp(x0, x1, u), yb); cr.rotate(ang)
            sketch_line(cr, [(0, -900 * (1 - 0.5 * u)), (0, 900 * 0.5 * u)], 16, sid=63710, amp=0.3, color=(0.55, 0.38, 0.22)); cr.restore()
            if t < BONK + 0.3:
                L.draw_impact(cr, hx + 30, hy - C.HEAD_R - 20, (t - BONK) / 0.3, r=70, sid=7)
S.prop(rocket_prop)

def match_prop(cr, t, p, ly):
    if ly == "front" and MATCH_POP <= t < FUSE0 + 0.4:
        hx, hy = p["rhand"]
        draw_match(cr, hx + 5, hy - 30, lit=t >= MATCH_POP + 0.12, t=t)
S.prop(match_prop)

# the sky message
def sky_letters(cr, t):
    """world space, drawn last in the back layer so the stars/sky are behind."""
    if t < BURST: return
    u = t - BURST
    cx, cy = PG + 250, FLOOR_Y - 3500
    rr = random.Random(7)
    # burst rays
    if u < 1.2:
        g = ramp(u, 0, 0.5, "out"); a = 1 - ramp(u, 0.6, 1.2)
        for k in range(28):
            ang = k / 28 * 2 * math.pi + rr.uniform(-0.05, 0.05)
            r0, r1 = 200 + 900 * g * 0.6, 300 + 1400 * g
            bx = ROCK_X
            cr.move_to(bx + r0 * math.cos(ang), cy + r0 * math.sin(ang)); cr.line_to(bx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
            col = (GOLD, PINK, (0.6, 0.9, 1.0))[k % 3]
            cr.set_source_rgba(*col, a); cr.set_line_width(18); cr.stroke()
    al = ramp(u, 0.15, 0.5) * (1 - ramp(u, 4.0, 6.0))
    if al <= 0.01: return
    drift = 60 * ramp(u, 0.5, 6.0)
    for line, yy in (("BE MY", cy - 260), ("FRIEND?", cy + 260)):
        cr.save()
        cr.select_font_face("sans-serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(470)
        xb, yb_, tw, th, _, _ = cr.text_extents(line)
        cr.move_to(cx - tw / 2 - xb, yy + drift + th / 2)
        cr.text_path(line)
        cr.set_source_rgba(1.0, 0.55, 0.80, 0.35 * al); cr.set_line_width(60); cr.stroke_preserve()
        cr.set_source_rgba(1.0, 0.92, 0.55, al); cr.set_line_width(16); cr.set_dash([2, 30]); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke(); cr.set_dash([])
        cr.restore()
    for k in range(40):
        sx = cx + rr.uniform(-1300, 1300); sy = cy + rr.uniform(-700, 700) + drift * 3
        if (int(t * 8) + k) % 3 == 0:
            O.draw_star(cr, sx, sy, 22, color=GOLD, alpha=al)

def sky_prop(cr, t, p, ly):
    if ly == "back": sky_letters(cr, t)
S.props.insert(1, sky_prop)

# the friend
S.sfx(F0, "step", 0.04)
for k in range(5): S.sfx(F0 + 0.3 * k, "step", 0.04)
S.set(F0 + 0.35, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.3)
S.set(F1 + 0.3, "stand", "deadpan", dur=0.4, turn=0.5, look=(1.0, -0.15), lid=0.25)
S.set(F_AT + 0.2, "stand", "deadpan", dur=0.2, turn=0.5, look=(1.0, -0.1), lid=0.3)
S.set(T_NOD, "stand", "deadpan", dur=0.15, turn=0.5, look=(1.0, 0.3), lid=0.4, tilt=0.06)
S.set(T_NOD + 0.2, "stand", "deadpan", dur=0.2, turn=0.5, look=(1.0, -0.1), lid=0.3)
NOTE_POP = dig_pull(NOTE0, "hold_note", look=(1.0, -0.1), dur=1.2, turn=0.5)
burst_at(NOTE_POP, lambda tt, p: (p["rhand"][0], p["rhand"][1] - 60))
S.set(F_TAP - 0.2, "hold_note", "deadpan", dur=0.25, turn=0.5, look=(0.7, 0.5), lid=0.35)
S.sfx(F_TAP, "tap", 0.06); S.sfx(CHECK, "scribble", 0.04, dur=0.3)
S.set(CHECK + 0.35, "hold_note", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.1), lid=0.25)
S.set(T_PUTAWAY, "stand", "deadpan", dur=0.3, turn=0.5, look=(1.0, -0.1), lid=0.3)
S.sfx(T_PUTAWAY + 0.25, "zip", 0.03, dur=0.15)
S.set(BUMP0, "bump", "deadpan", dur=0.4, turn=0.5, look=(1.0, 0.1), lid=0.3)
S.sfx(BUMP, "tok", 0.1)
S.set(BUMP + 0.3, "stand", "deadpan", dur=0.4, turn=0.5, look=(1.0, -0.1), lid=0.3)
S.set(SMILE, "stand", "happy", dur=0.6, turn=0.4, look=(0.8, 0.0), smile=0.55, lid=0.15, eyes="normal")

def note_prop(cr, t, p, ly):
    if ly != "front": return
    if NOTE_POP <= t < T_PUTAWAY + 0.25:
        hx, hy = p["rhand"]
        if t >= T_PUTAWAY:
            u = ramp(t, T_PUTAWAY, T_PUTAWAY + 0.25)
            s = 1 - 0.8 * u
        else: s = 1.0
        draw_note(cr, hx + 110 * s, hy - 40, s=0.85 * s, check=ramp(t, CHECK, CHECK + 0.3, "linear"))
    if BUMP <= t < BUMP + 0.35:
        hx, hy = p["rhand"]
        L.burst_lines(cr, hx + 50, hy, (t - BUMP) / 0.4, r0=50, r1=110, n=8, sid=11)
S.prop(note_prop)

# ---------------------------------------------------------------- C: the bench (button)
HB_X = BEN - 200
CAM_B = cam(BEN, 0.66)
S.cut(CUT_BENCH - FR, cam=CAM_B, x=HB_X - 540)
S.set(CUT_BENCH - FR, "sit_bench", "happy", dur=0.0, turn=0.3, look=(0.6, 0.0), smile=0.45, lid=0.15)
S.set(BR0 + 0.2, "sit_bench", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.5), lid=0.3)
S.sfx(BR0 + 0.3, "rummage", 0.035, dur=0.6)
S.sfx(BR_POP, "pop", 0.07)
S.set(BR_POP + 0.15, "sit_give", "deadpan", dur=0.3, turn=0.5, look=(1.0, 0.0), lid=0.35)
S.sfx(BR_ON, "tok", 0.04)
S.set(T_ADMIRE, "sit_admire", "deadpan", dur=0.35, turn=0.2, look=(0.6, 0.6), lid=0.35)
S.set(T_US4, "sit_admire", "dead_stare", dur=0.35, turn=0.0, look=(0.0, 0.0), lid=0.3)
S.set(BLINK2 + 0.3, "sit_bench", "happy", dur=0.4, turn=0.0, look=(0.0, 0.0), smile=0.45, lid=0.2)
S.blink(BLINK2)

def bracelet_on(cr, t, p, ly):
    if ly == "front" and t >= BR_ON:
        el, hd = p["relb"], p["rhand"]
        x, y = lerp(el, hd, 0.8)
        ang = math.atan2(hd[1] - el[1], hd[0] - el[0])
        draw_bracelet(cr, x, y, ang=ang + math.pi / 2, s=0.8)
S.prop(bracelet_on)

# friend's dig wiggle (pose-level) handled through his keys; NPC drawn in the back layer
def npcs(cr, t, p, ly):
    if in_wh(t):
        wh_props(cr, t, p, ly); return
    if ly == "back":
        draw_ng(cr, t)
        draw_jogger(cr, t)
        draw_friend(cr, t)
S.prop(npcs)

# ---------------------------------------------------------------- the ask
AX = BEN - 520
S.cut(CUT_ASK - FR, cam=cam(BEN - 260, 0.58), x=AX - 540)
S.set(CUT_ASK - FR, "stand", "deadpan", dur=0.0, nowalk=0.0)
S.t = T_ASK
S.x = AX - 540
S.the_ask(T_ASK, hold=ASK_HOLD, push=False)
S.camera(T_ASK + 6.9, *cam(BEN - 300, 0.64), 3.0)
S.blink(1.4, 5.5, 8.4, 15.0, 22.8, 31.2, 34.0, 39.5)
S.overlays.insert(0, flash_ov)
S.camkeys.sort(key=lambda k: k[0])
S.keys.sort(key=lambda k: k[0])
S.xkeys.sort(key=lambda k: k[0])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--still":
        S.build(T_END)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for a in sys.argv[2:]:
            tt = float(a); L.render_frame(tt, surf); surf.write_to_png(os.path.join(HERE, "still_%05.2f.png" % tt))
        print("dur", T_END, S.t)
    else:
        S.render("day063.mp4", T_END)

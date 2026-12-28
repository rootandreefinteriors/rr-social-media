"""The wind-up alarm clock (D79-82): a small tagged gift ("for nigel") with two bells and a hammer on top.
draw_clock(cr, x, base_y, ...) draws it standing with its feet on base_y (world space), face toward us.
Angles are clock angles in radians (0 = 12 o'clock, clockwise). ring 0..1 shakes the hammer and the clock.
Use from draw_hook / under_hook. Ticks, ringing and winding are engine SFX: "clock_tick", "ring", "wind"."""
import math
import nigel as N


def hand_ang(hours):
    """Clock angle for a time in hours (e.g. 4.5 = half past four) for the hour hand."""
    return (hours % 12) / 12 * 2 * math.pi


def ticked(t, ticks, ease=0.07):
    """How many ticks have happened by time t (a float: each step eases over `ease` s, like a real second hand)."""
    import bisect
    i = bisect.bisect_right(ticks, t)
    if i and t - ticks[i - 1] < ease:
        return i - 1 + (t - ticks[i - 1]) / ease
    return float(i)


def hands(secs):
    """(hour, minute, second) angles for a clock time in seconds since midnight; every hand moves with the others."""
    s = secs % 43200
    return s / 43200 * 2 * math.pi, (s % 3600) / 3600 * 2 * math.pi, (s % 60) / 60 * 2 * math.pi


def draw_clock(cr, x, base_y, t=0.0, scale=1.0, hour=0.0, minute=0.0, alarm=None, ring=0.0, alpha=1.0,
               tag=True, tag_flip=1.0, tilt=0.0, sid=300, second=None):
    if alpha < 0.01:
        return
    s = scale
    shake = ring * 3.5 * s * math.sin(t * 2 * math.pi * 19)
    R = 62 * s
    cx, cy = x + shake, base_y - 22 * s - R
    cr.save()
    cr.translate(cx, cy); cr.rotate(tilt + ring * 0.03 * math.sin(t * 2 * math.pi * 11)); cr.translate(-cx, -cy)
    # feet
    for sx_ in (-1, 1):
        path_ = [(cx + sx_ * R * 0.55, cy + R * 0.78), (cx + sx_ * R * 0.78, base_y)]
        N.path(cr, N.sketch_pts(path_, amp=0.6, sid=sid + 1 + sx_, step=6)); N.stroke_ink(cr, 4.0 * s, alpha=0.9 * alpha)
    # bells (two domes) and their stems, the hammer between them
    for k, sx_ in enumerate((-1, 1)):
        bx, by = cx + sx_ * R * 0.62, cy - R * 0.92
        cr.save(); cr.translate(bx, by); cr.rotate(sx_ * 0.55)
        cr.move_to(-24 * s, 6 * s); cr.curve_to(-24 * s, -26 * s, 24 * s, -26 * s, 24 * s, 6 * s); cr.close_path()
        cr.set_source_rgba(0.96, 0.95, 0.91, alpha); cr.fill_preserve()
        cr.set_source_rgba(*N.INK, 0.9 * alpha); cr.set_line_width(3.0 * s); cr.stroke()
        cr.restore()
    hx = cx + ring * 9 * s * math.sin(t * 2 * math.pi * 19)
    N.path(cr, [(cx, cy - R * 0.98), (hx, cy - R * 1.32)]); N.stroke_ink(cr, 2.4 * s, alpha=0.9 * alpha)
    cr.arc(hx, cy - R * 1.34, 5 * s, 0, 2 * math.pi); cr.set_source_rgba(*N.INK, 0.9 * alpha); cr.fill()
    # case and face
    cr.arc(cx, cy, R, 0, 2 * math.pi); cr.set_source_rgba(0.97, 0.96, 0.93, alpha); cr.fill()
    N.path(cr, N.circle_pts(cx, cy, R, sid=sid + 5)); N.stroke_ink(cr, 5.0 * s, alpha=0.92 * alpha)
    N.path(cr, N.circle_pts(cx, cy, R * 0.86, sid=sid + 6)); N.stroke_ink(cr, 1.8 * s, alpha=0.55 * alpha)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        r0 = R * (0.66 if i % 3 == 0 else 0.73)
        N.path(cr, [(cx + r0 * math.sin(a), cy - r0 * math.cos(a)), (cx + R * 0.8 * math.sin(a), cy - R * 0.8 * math.cos(a))])
        N.stroke_ink(cr, (3.2 if i % 3 == 0 else 1.8) * s, alpha=0.85 * alpha)
    # the alarm arrow: thin, with a small arrowhead
    if alarm is not None:   # the alarm arrow: thin, reaching right to the rim, a clear arrowhead at the end
        ax, ay = math.sin(alarm), -math.cos(alarm)
        N.path(cr, [(cx, cy), (cx + ax * R * 0.70, cy + ay * R * 0.70)]); N.stroke_ink(cr, 2.0 * s, alpha=0.85 * alpha)
        tip = (cx + ax * R * 0.84, cy + ay * R * 0.84)
        px, py = -ay, ax
        cr.move_to(*tip)
        cr.line_to(cx + ax * R * 0.64 + px * 9 * s, cy + ay * R * 0.64 + py * 9 * s)
        cr.line_to(cx + ax * R * 0.64 - px * 9 * s, cy + ay * R * 0.64 - py * 9 * s)
        cr.close_path(); cr.set_source_rgba(*N.INK, 0.85 * alpha); cr.fill()
    # hour and minute hands
    for ang, ln, w in ((hour, 0.42, 5.0), (minute, 0.68, 3.4)):
        N.path(cr, [(cx - 0.08 * R * math.sin(ang), cy + 0.08 * R * math.cos(ang)),
                    (cx + ln * R * math.sin(ang), cy - ln * R * math.cos(ang))])
        N.stroke_ink(cr, w * s, alpha=0.95 * alpha)
    if second is not None:   # the second hand: thin, long, a short tail past the centre
        N.path(cr, [(cx - 0.18 * R * math.sin(second), cy + 0.18 * R * math.cos(second)),
                    (cx + 0.76 * R * math.sin(second), cy - 0.76 * R * math.cos(second))])
        N.stroke_ink(cr, 1.5 * s, alpha=0.9 * alpha)
    cr.arc(cx, cy, 4.5 * s, 0, 2 * math.pi); cr.set_source_rgba(*N.INK, alpha); cr.fill()
    cr.restore()
    if tag:   # a paper tag on a string from the right foot, lying on the floor
        fx, fy = cx + R * 0.74, base_y - 4 * s
        N.path(cr, N.sketch_pts([(fx, fy), (fx + 30 * s, base_y - 2 * s)], amp=0.5, sid=sid + 9, step=6))
        N.stroke_ink(cr, 1.5, alpha=0.75 * alpha)
        N.draw_tag(cr, fx + 30 * s + 40 * s, base_y - 12 * s, ang=0.06, scale=0.85 * s, flip=tag_flip, alpha=alpha,
                   string=False, squash=0.6, sid=sid + 10)

"""The falling star (D75-78): a short bright streak across the window, top middle to the right edge, clear of the glare lines.
Use from an episode's window_hook(c, t, env, ww, wh): falling_star(c, t, t0, ww, wh)."""
import math


def falling_star(c, t, t0, ww, wh, dur=1.1, alpha=1.0, p0=(0.40, 0.07), p1=(0.94, 0.42)):
    """Draw the star if t0 <= t < t0 + dur + 0.6 (the trail fades after the head has gone)."""
    u = (t - t0) / dur
    if u < 0 or u > 1.7 or alpha <= 0.01:
        return
    x0, y0 = p0[0] * ww, p0[1] * wh
    x1, y1 = p1[0] * ww, p1[1] * wh
    head = min(u, 1.0)
    hx, hy = x0 + (x1 - x0) * head, y0 + (y1 - y0) * head
    fade = 1.0 if u <= 1.0 else max(0.0, 1.0 - (u - 1.0) / 0.7)
    tail = max(0.0, head - 0.45)                      # the trail is about half the path long
    tx, ty = x0 + (x1 - x0) * tail, y0 + (y1 - y0) * tail
    n = 18
    for i in range(n):                                # tapering trail: thin and faint at the back
        a0, a1 = i / n, (i + 1) / n
        ax, ay = tx + (hx - tx) * a0, ty + (hy - ty) * a0
        bx, by = tx + (hx - tx) * a1, ty + (hy - ty) * a1
        c.set_source_rgba(1, 0.97, 0.86, alpha * fade * (0.08 + 0.85 * a1 ** 1.6))
        c.set_line_width(1.0 + 5.0 * a1)
        c.move_to(ax, ay); c.line_to(bx, by); c.stroke()
    if u <= 1.0:                                      # the bright head with a soft glow
        import cairo
        gl = cairo.RadialGradient(hx, hy, 0, hx, hy, 26)
        gl.add_color_stop_rgba(0, 1, 0.98, 0.9, 0.85 * alpha); gl.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(gl); c.arc(hx, hy, 26, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 0.95, alpha); c.arc(hx, hy, 4.0, 0, 2 * math.pi); c.fill()

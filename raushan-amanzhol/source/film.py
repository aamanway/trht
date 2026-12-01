import cairo, math, sys, numpy as np

W, H, FPS = 1280, 720, 24
SANS, SERIF = "DejaVu Sans", "DejaVu Serif"

# ---------------------------------------------------------------- helpers
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / (b - a))
def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def mix(c1, c2, t):
    a, b = hexc(c1), hexc(c2); return tuple(lerp(a[i], b[i], t) for i in range(4))
def src(ctx, c, a=None):
    if isinstance(c, str): c = hexc(c)
    if a is not None: c = (c[0], c[1], c[2], a)
    ctx.set_source_rgba(*c)

def vgrad(ctx, stops, y0=0, y1=H, x0=0, x1=W):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, c in stops: g.add_color_stop_rgba(o, *(hexc(c) if isinstance(c, str) else c))
    ctx.set_source(g); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()

def glow(ctx, x, y, r, c, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    cc = hexc(c)
    g.add_color_stop_rgba(0, cc[0], cc[1], cc[2], a)
    g.add_color_stop_rgba(1, cc[0], cc[1], cc[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def circle(ctx, x, y, r, c, a=None):
    src(ctx, c, a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def ellipse(ctx, x, y, rx, ry, c, a=None, rot=0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); src(ctx, c, a); ctx.fill()

def line(ctx, pts, w, c, a=None, cap=cairo.LINE_CAP_ROUND):
    src(ctx, c, a); ctx.set_line_width(w); ctx.set_line_cap(cap); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.stroke()

def poly(ctx, pts, c, a=None):
    src(ctx, c, a); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.fill()

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def heart(ctx, x, y, s, c, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 0.35)
    ctx.curve_to(-1.0, -0.3, -0.5, -1.05, 0, -0.45)
    ctx.curve_to(0.5, -1.05, 1.0, -0.3, 0, 0.35)
    ctx.restore(); src(ctx, c, a); ctx.fill()

def text(ctx, s, x, y, size, c, a=1.0, font=SANS, bold=False, italic=False, anchor='c'):
    ctx.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    if anchor == 'c': px = x - e.x_advance / 2
    elif anchor == 'l': px = x
    else: px = x - e.x_advance
    src(ctx, c, a); ctx.move_to(px, y); ctx.show_text(s)
    return e.x_advance

def text_w(ctx, s, size, font=SANS, bold=False):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size); return ctx.text_extents(s).x_advance

# ------------------------------------------------- deterministic particles
rng = np.random.default_rng(7)
RAIN = rng.random((420, 4))
SNOW = rng.random((320, 5))
PETALS = rng.random((50, 5))
STARS = rng.random((220, 4))
LEAVES = rng.random((60, 5))
CONF = rng.random((220, 6))
SPARKS = rng.random((40, 4))
CONF_COLORS = ['#e63946', '#f4a261', '#e9c46a', '#2a9d8f', '#ffffff', '#ff8fab', '#8ecae6']

def rain(ctx, t, amount=1.0, slant=0.18):
    n = int(len(RAIN) * amount)
    src(ctx, '#dfe9ff', 0.45); ctx.set_line_width(1.6)
    for x0, ph, sp, ln in RAIN[:n]:
        y = (ph * (H + 120) + t * (900 + 500 * sp)) % (H + 120) - 60
        x = (x0 * (W + 200) - 100 + slant * y)
        l = 14 + 18 * ln
        ctx.move_to(x, y); ctx.line_to(x + slant * l, y + l)
    ctx.stroke()

def snow(ctx, t, amount=1.0, speed=1.0, x0=0, x1=W):
    n = int(len(SNOW) * amount)
    for sx, ph, sp, sz, dr in SNOW[:n]:
        y = (ph * (H + 40) + t * (40 + 50 * sp) * speed) % (H + 40) - 20
        x = x0 + (sx * (x1 - x0) + 18 * math.sin(t * (0.6 + dr) + ph * 9)) % (x1 - x0)
        circle(ctx, x, y, 1.2 + 2.6 * sz, '#ffffff', 0.55 + 0.4 * sz)

def stars(ctx, t, ymax=H * 0.6, a=1.0):
    for sx, sy, sz, ph in STARS:
        tw = 0.5 + 0.5 * math.sin(t * (1.5 + 2 * ph) + ph * 20)
        circle(ctx, sx * W, sy * ymax, 0.6 + 1.6 * sz, '#ffffff', a * (0.3 + 0.7 * tw))

def mountains(ctx, base, amp, color, phase, snowcap=None, freq=0.0045):
    pts = [(0, H)]
    for x in range(0, W + 21, 20):
        v = abs(math.sin(x * freq + phase)) * 0.65 + abs(math.sin(x * freq * 2.7 + phase * 1.7)) * 0.35
        pts.append((x, base - amp * v))
    pts.append((W, H))
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()
    if snowcap:
        path = ctx.copy_path()
        src(ctx, color); ctx.fill()
        ctx.save(); ctx.append_path(path); ctx.clip()
        src(ctx, snowcap, 0.9); ctx.rectangle(0, 0, W, base - amp * 0.62); ctx.fill()
        ctx.restore()
    else:
        src(ctx, color); ctx.fill()

def tree(ctx, x, y, s, kind='blossom', t=0):
    r = np.random.default_rng(int(x * 7 + y))
    line(ctx, [(x, y), (x - 3 * s, y - 70 * s), (x, y - 120 * s)], 14 * s, '#5b3a29')
    for ang, l in [(-0.9, 55), (0.8, 60), (-0.3, 45), (0.3, 50)]:
        bx, by = x, y - 80 * s
        line(ctx, [(bx, by), (bx + math.sin(ang) * l * s, by - math.cos(ang) * l * s)], 6 * s, '#5b3a29')
    if kind == 'bare':
        for i in range(10):
            a = r.uniform(-1.4, 1.4); l = r.uniform(30, 70) * s
            line(ctx, [(x, y - 100 * s), (x + math.sin(a) * l, y - 100 * s - math.cos(a) * l)], 2.5 * s, '#4a3326')
        return
    cols = {'blossom': ['#ffe3ec', '#ffc7d9', '#ffffff', '#f7a9c4'],
            'autumn': ['#f4a300', '#e76f00', '#ffcf40', '#c45500'],
            'green': ['#5c9e45', '#77b255', '#4b8a3a', '#8cc66a'],
            'apple': ['#4f8f3a', '#68a84b', '#3f7a2f', '#7dbb5a']}[kind]
    for i in range(34):
        cx = x + r.normal(0, 48) * s; cy = y - 130 * s + r.normal(0, 30) * s
        circle(ctx, cx, cy, r.uniform(18, 32) * s, cols[i % 4], 0.92)
    if kind == 'apple':
        for i in range(14):
            circle(ctx, x + r.normal(0, 45) * s, y - 125 * s + r.normal(0, 26) * s, 6 * s, '#d62828')

def yurt(ctx, x, y, s, door='#b5302a'):
    w = 150 * s; h = 70 * s
    src(ctx, '#f3ead8'); ctx.rectangle(x - w / 2, y - h, w, h); ctx.fill()
    ctx.move_to(x - w / 2 - 6 * s, y - h)
    ctx.curve_to(x - w / 3, y - h - 70 * s, x + w / 3, y - h - 70 * s, x + w / 2 + 6 * s, y - h)
    ctx.close_path(); src(ctx, '#fbf5e8'); ctx.fill()
    src(ctx, '#b5302a'); ctx.rectangle(x - w / 2, y - h + 8 * s, w, 9 * s); ctx.fill()
    for i in range(7):
        poly(ctx, [(x - w / 2 + (i + 0.5) * w / 7 - 6 * s, y - h + 17 * s), (x - w / 2 + (i + 0.5) * w / 7 + 6 * s, y - h + 17 * s),
                   (x - w / 2 + (i + 0.5) * w / 7, y - h + 26 * s)], '#b5302a')
    src(ctx, door); rrect(ctx, x - 16 * s, y - 50 * s, 32 * s, 50 * s, 4 * s); ctx.fill()
    line(ctx, [(x - 10 * s, y - 40 * s), (x + 10 * s, y - 40 * s)], 2 * s, '#e9c46a')
    circle(ctx, x, y - h - 50 * s, 8 * s, '#c9a227')

def dombra(ctx, cx, cy, s, ang):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang)
    src(ctx, '#3d2414'); ctx.rectangle(0, -4 * s, 120 * s, 8 * s); ctx.fill()
    ellipse(ctx, 0, 0, 34 * s, 22 * s, '#a0582a')
    ellipse(ctx, 0, 0, 29 * s, 17 * s, '#c47a3c')
    circle(ctx, -8 * s, 0, 5 * s, '#3d2414')
    line(ctx, [(-24 * s, -2 * s), (120 * s, -2 * s)], 0.8, '#f0e0c0')
    line(ctx, [(-24 * s, 2 * s), (120 * s, 2 * s)], 0.8, '#f0e0c0')
    ctx.restore()

def umbrella(ctx, hx, hy, cx, cy, s, c='#151a24', tilt=0):
    line(ctx, [(hx, hy), (cx, cy)], 3 * s, '#2b2b2b')
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt)
    r = 82 * s
    ctx.move_to(-r, 0); ctx.arc(0, 0, r, math.pi, 2 * math.pi)
    n = 6
    for i in range(n, 0, -1):
        x1 = -r + (i - 1) * 2 * r / n; xm = (x1 + x1 + 2 * r / n) / 2
        ctx.curve_to(x1 + 2 * r / n, 0, xm, 12 * s, x1, 0) if False else ctx.line_to(x1, 0)
    ctx.close_path(); src(ctx, c); ctx.fill()
    for i in range(1, n):
        line(ctx, [(0, -r), (-r + i * 2 * r / n, 0)], 1.2 * s, '#3a4256')
    circle(ctx, 0, -r - 4 * s, 4 * s, '#2b2b2b')
    ctx.restore()

def sparkle(ctx, x, y, r, a=1.0):
    src(ctx, '#ffffff', a)
    ctx.move_to(x, y - r); ctx.line_to(x + r * 0.25, y - r * 0.25); ctx.line_to(x + r, y); ctx.line_to(x + r * 0.25, y + r * 0.25)
    ctx.line_to(x, y + r); ctx.line_to(x - r * 0.25, y + r * 0.25); ctx.line_to(x - r, y); ctx.line_to(x - r * 0.25, y - r * 0.25)
    ctx.close_path(); ctx.fill()
    glow(ctx, x, y, r * 2, '#fff6c8', 0.5 * a)

def rose(ctx, x, y, s, ang=0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    line(ctx, [(0, 0), (0, 46 * s)], 3 * s, '#2d6a2d')
    ellipse(ctx, 6 * s, 26 * s, 7 * s, 3.5 * s, '#3c8a3c', rot=-0.5)
    circle(ctx, 0, 0, 10 * s, '#c1121f'); circle(ctx, -2 * s, -2 * s, 6 * s, '#e5383b'); circle(ctx, 1 * s, -1 * s, 3 * s, '#9d0208')
    ctx.restore()

def notes(ctx, x, y, t, a=1.0):
    for i in range(4):
        p = (t * 0.45 + i * 0.25) % 1.0
        nx = x + 40 * math.sin(p * 5 + i) + i * 12; ny = y - p * 160
        text(ctx, '♪' if i % 2 else '♫', nx, ny, 26, '#fff4d6', a * (1 - p) * 0.9)

def rising_hearts(ctx, x, y, t, a=1.0, n=6, spread=80, col='#ff4d6d'):
    for i in range(n):
        p = (t * 0.35 + i / n) % 1.0
        heart(ctx, x + spread * math.sin(i * 2.3 + p * 4), y - p * 200, 9 + 5 * (i % 3), col, a * (1 - p) * math.sin(min(1, p * 6) * math.pi / 2))

# --------------------------------------------------------------- people
BASE = {
    'A': dict(skin='#d9a37a', hair='#18181b', top='#2c4470', inner='#f5f5f5', pants='#3b3f46', shoes='#6b4428',
              sw=56, hw=36, r=27, h=1.0),
    'R': dict(skin='#f2cfb3', hair='#141414', top='#d98c95', inner='#f3e6d3', skirt='#2f5d4a', pants='#2f5d4a',
              shoes='#ffffff', sw=46, hw=32, r=26, h=0.93),
    'C': dict(skin='#f0c9a8', hair='#141414', top='#d62828', inner='#d62828', skirt='#d62828', pants='#d62828',
              shoes='#ffffff', sw=40, hw=30, r=30, h=0.52),
    'G': dict(skin='#d8a882', hair='#dddddd', top='#2e5e3e', inner='#f2f2f2', skirt='#3b2f3a', pants='#3b2f3a',
              shoes='#3b2f3a', sw=48, hw=40, r=26, h=0.85),
}

def person(ctx, x, y, s, who='A', t=0.0, sit=0.0, kneel=0.0, look=0.0, talk=False, armL=None, armR=None,
           head_dx=0.0, head_dy=0.0, walk=0.0, eyes_closed=False, blink=0.0, smile=1.0, **outfit):
    o = dict(BASE[who]); o.update(outfit)
    s = s * o['h']
    hip_y = y - s * (100 - 48 * sit - 38 * kneel)
    sh_y = hip_y - 88 * s
    r = o['r'] * s
    sw, hw = o['sw'] * s, o['hw'] * s
    stand_w = 1 - sit - kneel
    skirted = who in ('R', 'C', 'G') or o.get('dress')

    # legs: (hip, knee, foot) per side
    legs = []
    for k in (-1, 1):
        hp = (x + k * 10 * s, hip_y)
        fx = x + k * 11 * s + (walk if k == 1 else -walk) * 16 * s
        st = [hp, ((hp[0] + fx) / 2, (hip_y + y) / 2), (fx, y)]
        si = [hp, (x + k * 17 * s, hip_y + 4 * s), (x + k * 19 * s, y)]
        if k == -1: kn = [hp, (x - 12 * s, y - 6 * s), (x - 26 * s, y - 2 * s)]
        else: kn = [hp, (x + 26 * s, hip_y + 2 * s), (x + 28 * s, y)]
        pts = [(st[i][0] * stand_w + si[i][0] * sit + kn[i][0] * kneel,
                st[i][1] * stand_w + si[i][1] * sit + kn[i][1] * kneel) for i in range(3)]
        legs.append(pts)
    for pts in legs:
        line(ctx, pts, 15 * s, o['pants'])
        ellipse(ctx, pts[2][0], pts[2][1] - 3 * s, 10 * s, 5.5 * s, o['shoes'])

    # skirt / dress
    if skirted:
        waist = hip_y - 12 * s
        if o.get('dress'):
            hem = y - 2 * s; hwid = 58 * s
        else:
            hem = lerp(y - 26 * s, hip_y + 24 * s, max(sit, kneel)); hwid = 36 * s
        poly(ctx, [(x - hw / 2, waist), (x + hw / 2, waist), (x + hwid, hem), (x - hwid, hem)], o['skirt'])
        if o.get('trim'):
            line(ctx, [(x - hwid, hem - 6 * s), (x + hwid, hem - 6 * s)], 4 * s, o['trim'])

    # torso
    coat_len = o.get('coat', 26 if who == 'R' else 8)
    tb = hip_y + coat_len * s
    torso = [(x - sw / 2, sh_y + 6 * s), (x - sw / 2 + 4 * s, sh_y), (x + sw / 2 - 4 * s, sh_y), (x + sw / 2, sh_y + 6 * s),
             (x + hw / 2 + coat_len * 0.5 * s, tb), (x - hw / 2 - coat_len * 0.5 * s, tb)]
    poly(ctx, torso, o['top'])
    if o.get('trim'):
        line(ctx, [(x, sh_y + 4 * s), (x, tb)], 3 * s, o['trim'])
        line(ctx, [(x - hw / 2 - coat_len * 0.5 * s, tb - 3 * s), (x + hw / 2 + coat_len * 0.5 * s, tb - 3 * s)], 4 * s, o['trim'])
    if o.get('inner') and who == 'A':
        poly(ctx, [(x - 9 * s, sh_y), (x + 9 * s, sh_y), (x, sh_y + 26 * s)], o['inner'])
    if o.get('apron'):
        poly(ctx, [(x - 16 * s, sh_y + 20 * s), (x + 16 * s, sh_y + 20 * s), (x + 22 * s, tb), (x - 22 * s, tb)], o['apron'])
    if o.get('scarf'):
        src(ctx, o['scarf']); rrect(ctx, x - 20 * s, sh_y - 6 * s, 40 * s, 14 * s, 6 * s); ctx.fill()
        line(ctx, [(x + 10 * s, sh_y + 6 * s), (x + 14 * s, sh_y + 40 * s)], 9 * s, o['scarf'])

    # neck
    src(ctx, o['skin']); ctx.rectangle(x - 6 * s, sh_y - 10 * s, 12 * s, 12 * s); ctx.fill()

    hx, hy = x + head_dx * s, sh_y - (8 * s + r) + head_dy * s

    # arms
    hands = {}
    for side, spec in (('L', armL), ('R', armR)):
        k = -1 if side == 'L' else 1
        sx, sy = x + k * (sw / 2 - 5 * s), sh_y + 8 * s
        L = 62 * s
        if spec is None: spec = 8
        if isinstance(spec, tuple):
            dx, dy = spec[0] - sx, spec[1] - sy
            d = math.hypot(dx, dy) or 1
            ln = min(d, L)
            ex, ey = sx + dx / d * ln, sy + dy / d * ln
            # bend elbow if target close
            mx, my = (sx + ex) / 2, (sy + ey) / 2
            bend = math.sqrt(max(0, (L / 2) ** 2 - (ln / 2) ** 2))
            nx, ny = -dy / d * k, dx / d * k
            if ny < 0: nx, ny = -nx, -ny
            el = (mx + nx * bend, my + ny * bend)
            pts = [(sx, sy), el, (ex, ey)]
        else:
            a = math.radians(spec)
            ex, ey = sx + k * math.sin(a) * L, sy + math.cos(a) * L
            pts = [(sx, sy), (ex, ey)]
        line(ctx, pts, 13 * s, o.get('sleeve', o['top']))
        if o.get('trim'): circle(ctx, ex, ey, 7.5 * s, o['trim'])
        circle(ctx, ex, ey, 6.5 * s, o['skin'])
        hands[side] = (ex, ey)

    # hair back / braid
    if who in ('R', 'C'):
        circle(ctx, hx, hy - 2 * s, r * 1.1, o['hair'])
        braids = [(-1,)] if who == 'R' else [(-1,), (1,)]
        for (k,) in braids:
            bx0, by0 = hx + k * r * 0.85, hy + r * 0.3
            bx1, by1 = x + k * (sw / 2 - 12 * s), sh_y + (48 if who == 'R' else 30) * s
            n = 7 if who == 'R' else 4
            for i in range(n):
                f = i / (n - 1)
                ellipse(ctx, lerp(bx0, bx1, f), lerp(by0, by1, f), (7.5 - 2.5 * f) * s, 7 * s, o['hair'])
            if who == 'R' and not o.get('nobraidtip'):
                circle(ctx, bx1, by1 + 7 * s, 4 * s, '#c0c7d0')
            if who == 'C':
                ellipse(ctx, bx1, by1 + 6 * s, 6 * s, 4 * s, '#e63946')
    if who == 'G' or o.get('headscarf'):
        ellipse(ctx, hx, hy + 2 * s, r * 1.25, r * 1.3, '#f4f1ea')
        line(ctx, [(hx - r * 1.1, hy + 6 * s), (hx + r * 1.1, hy + 6 * s)], 2 * s, '#b5302a')

    # face
    circle(ctx, hx, hy, r, o['skin'])

    # hair front
    if who == 'A':
        ctx.move_to(hx - r * 1.02, hy - r * 0.05)
        ctx.curve_to(hx - r * 1.1, hy - r * 1.3, hx + r * 0.9, hy - r * 1.45, hx + r * 1.05, hy - r * 0.2)
        ctx.curve_to(hx + r * 0.6, hy - r * 0.75, hx - r * 0.1, hy - r * 0.55, hx - r * 0.75, hy - r * 0.45)
        ctx.close_path(); src(ctx, o['hair']); ctx.fill()
        ellipse(ctx, hx + r * 0.25, hy - r * 0.98, r * 0.55, r * 0.22, o['hair'], rot=0.25)
    elif who in ('R', 'C'):
        ctx.move_to(hx - r * 1.05, hy + r * 0.1)
        ctx.curve_to(hx - r * 1.05, hy - r * 1.2, hx, hy - r * 1.2, hx + r * 0.05, hy - r * 0.55)
        ctx.curve_to(hx - r * 0.4, hy - r * 0.6, hx - r * 0.8, hy - r * 0.3, hx - r * 1.05, hy + r * 0.1)
        src(ctx, o['hair']); ctx.fill()
        ctx.move_to(hx + r * 1.05, hy + r * 0.1)
        ctx.curve_to(hx + r * 1.05, hy - r * 1.2, hx, hy - r * 1.2, hx - r * 0.05, hy - r * 0.55)
        ctx.curve_to(hx + r * 0.4, hy - r * 0.6, hx + r * 0.8, hy - r * 0.3, hx + r * 1.05, hy + r * 0.1)
        ctx.fill()

    # eyes
    ex_off = look * 0.14 * r
    blinking = eyes_closed or blink > 0.5 or ((t * 1.0 + x * 0.013) % 3.9) < 0.11
    for k in (-1, 1):
        exx, eyy = hx + k * 0.37 * r + ex_off, hy + 0.06 * r
        if blinking or who == 'G':
            src(ctx, '#1a1a1a'); ctx.set_line_width(2.2 * s)
            ctx.arc(exx, eyy - 0.02 * r, 0.12 * r, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        else:
            ellipse(ctx, exx, eyy, 0.12 * r, 0.17 * r, '#1a1414')
            circle(ctx, exx + 0.04 * r, eyy - 0.06 * r, 0.045 * r, '#ffffff')
        bw = 3.2 * s if who == 'A' else 2.0 * s
        line(ctx, [(exx - 0.14 * r, eyy - 0.32 * r - (0.03 * r if k == -1 else 0)), (exx + 0.14 * r, eyy - 0.34 * r)], bw, o['hair'] if who != 'G' else '#888888')
    if who == 'A':  # small scar on his LEFT eyebrow (viewer right)
        line(ctx, [(hx + 0.47 * r + ex_off, hy - 0.36 * r), (hx + 0.52 * r + ex_off, hy - 0.22 * r)], 1.2 * s, '#f0d2b5')
    if who in ('R', 'C'):  # beauty mark under her LEFT eye (viewer right)
        circle(ctx, hx + 0.42 * r + ex_off, hy + 0.32 * r, 0.03 * r + 0.6, '#5a3a2a')
    # blush
    circle(ctx, hx - 0.55 * r, hy + 0.35 * r, 0.16 * r, '#ff8a8a', 0.35 if who != 'A' else 0.15)
    circle(ctx, hx + 0.55 * r, hy + 0.35 * r, 0.16 * r, '#ff8a8a', 0.35 if who != 'A' else 0.15)
    # mouth
    my = hy + 0.45 * r
    if talk:
        op = 0.05 * r + 0.09 * r * abs(math.sin(t * 13))
        ellipse(ctx, hx + ex_off * 0.5, my, 0.12 * r, op, '#7a2e2e')
    else:
        src(ctx, '#7a2e2e'); ctx.set_line_width(2.0 * s)
        if smile >= 0:
            ctx.arc(hx + ex_off * 0.5, my - 0.12 * r, 0.18 * r * (0.6 + 0.4 * smile), 0.2 * math.pi, 0.8 * math.pi)
        else:
            ctx.arc(hx + ex_off * 0.5, my + 0.12 * r, 0.14 * r, 1.2 * math.pi, 1.8 * math.pi)
        ctx.stroke()
    if who == 'A' and smile > 0.5 and not talk:  # dimple on his RIGHT cheek (viewer left)
        circle(ctx, hx - 0.38 * r, hy + 0.42 * r, 0.03 * r + 0.5, '#b07a55')

    # hats
    hat = o.get('hat')
    if hat == 'beanie':
        ctx.move_to(hx - r * 1.08, hy - r * 0.3)
        ctx.curve_to(hx - r * 1.1, hy - r * 1.5, hx + r * 1.1, hy - r * 1.5, hx + r * 1.08, hy - r * 0.3)
        ctx.close_path(); src(ctx, o.get('hatc', '#f7f7f7')); ctx.fill()
        src(ctx, o.get('hatc', '#f7f7f7')); rrect(ctx, hx - r * 1.12, hy - r * 0.5, r * 2.24, r * 0.32, 4 * s); ctx.fill()
        circle(ctx, hx, hy - r * 1.18, r * 0.22, o.get('hatc', '#f7f7f7'))
    elif hat == 'hood':
        ctx.set_line_width(r * 0.38); src(ctx, o['top'])
        ctx.arc(hx, hy, r * 1.15, 0.85 * math.pi, 2.15 * math.pi); ctx.stroke()
    elif hat == 'skullcap':
        ctx.move_to(hx - r * 0.95, hy - r * 0.45)
        ctx.curve_to(hx - r * 0.9, hy - r * 1.35, hx + r * 0.9, hy - r * 1.35, hx + r * 0.95, hy - r * 0.45)
        ctx.close_path(); src(ctx, '#1d3557'); ctx.fill()
        line(ctx, [(hx - r * 0.95, hy - r * 0.5), (hx + r * 0.95, hy - r * 0.5)], 3 * s, '#e9c46a')
    elif hat == 'festive':
        ctx.move_to(hx - r * 0.95, hy - r * 0.5)
        ctx.curve_to(hx - r * 0.9, hy - r * 1.45, hx + r * 0.9, hy - r * 1.45, hx + r * 0.95, hy - r * 0.5)
        ctx.close_path(); src(ctx, '#7b1e3a'); ctx.fill()
        src(ctx, '#f2efe8'); rrect(ctx, hx - r * 1.05, hy - r * 0.68, r * 2.1, r * 0.28, 5 * s); ctx.fill()
        line(ctx, [(hx + r * 0.2, hy - r * 1.2), (hx + r * 0.5, hy - r * 1.75)], 2 * s, '#ffffff')
    elif hat == 'saukele':
        poly(ctx, [(hx - r * 0.85, hy - r * 0.6), (hx + r * 0.85, hy - r * 0.6), (hx + r * 0.25, hy - r * 3.1), (hx - r * 0.25, hy - r * 3.1)], '#c99a2e')
        for i in range(5):
            yy = hy - r * (0.85 + i * 0.45)
            line(ctx, [(hx - r * (0.75 - i * 0.1), yy), (hx + r * (0.75 - i * 0.1), yy)], 2 * s, '#fff1b8')
            circle(ctx, hx, yy - r * 0.2, 2.6 * s, '#e63946')
        circle(ctx, hx, hy - r * 3.25, r * 0.22, '#ffffff')
        src(ctx, '#f2efe8'); rrect(ctx, hx - r * 1.0, hy - r * 0.75, r * 2.0, r * 0.3, 5 * s); ctx.fill()
        for k in (-1, 1):
            line(ctx, [(hx + k * r * 0.9, hy - r * 0.5), (hx + k * r * 1.0, hy + r * 0.9)], 2 * s, '#d9d9d9')
            circle(ctx, hx + k * r * 1.0, hy + r * 0.95, 3 * s, '#e9c46a')
        # long white veil behind
        poly(ctx, [(hx - r * 0.3, hy - r * 2.8), (hx + r * 0.3, hy - r * 2.8), (hx + r * 2.2, y - 10 * s), (hx + r * 0.9, y - 10 * s)], '#ffffff', 0.35)
    veil = o.get('veil', 0)
    if veil > 0:
        ellipse(ctx, hx, hy + r * 0.2, r * 1.15, r * 1.25, '#ffffff', 0.82 * veil)
    return hands, (hx, hy, r)

# --------------------------------------------------------------- captions
def wrap(ctx, s, size, maxw):
    words = s.split(' '); lines = ['']
    for w_ in words:
        trial = (lines[-1] + ' ' + w_).strip()
        if text_w(ctx, trial, size) > maxw and lines[-1]: lines.append(w_)
        else: lines[-1] = trial
    return lines

def caption(ctx, speaker, s, a):
    if a <= 0: return
    size = 25
    lines = wrap(ctx, s, size, 900)
    nm = speaker + ':  ' if speaker else ''
    nw = text_w(ctx, nm, size, bold=True) if speaker else 0
    widths = [text_w(ctx, l, size) for l in lines]
    bw = max(widths) + nw + 48
    bh = 22 + 36 * len(lines)
    bx = W / 2 - bw / 2; by = H - 34 - bh
    src(ctx, '#05070d', 0.55 * a); rrect(ctx, bx, by, bw, bh, 14); ctx.fill()
    for i, l in enumerate(lines):
        yy = by + 38 + 36 * i
        if i == 0 and speaker:
            text(ctx, nm, bx + 24, yy, size, '#f2c46d', a, bold=True, anchor='l')
        text(ctx, l, bx + 24 + nw, yy, size, '#ffffff', a, anchor='l')

def run_captions(ctx, t, caps):
    talking = None
    for (a, b, who, s) in caps:
        if a <= t < b:
            al = min(1, (t - a) / 0.25, (b - t) / 0.25)
            caption(ctx, who, s, al)
            if b - t > 0.35 and t - a > 0.1: talking = who
    return talking

def chapter(ctx, t, num, title):
    a = clamp(min((t - 0.4) / 0.6, (3.4 - t) / 0.6))
    if a <= 0: return
    src(ctx, '#000000', 0.35 * a); rrect(ctx, 30, 26, text_w(ctx, title, 24, SERIF, True) + 90, 50, 12); ctx.fill()
    text(ctx, num, 52, 60, 24, '#f2c46d', a, SERIF, True, anchor='l')
    text(ctx, title, 88, 60, 24, '#ffffff', a, SERIF, True, anchor='l')

def vignette(ctx, strength=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.95)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, strength)
    ctx.set_source(g); ctx.paint()

NAMES = {'A': 'Аманжол', 'R': 'Раушан', 'G': 'Күләш әже', 'C': 'Айару', 'J': 'Жыршы'}
def caps_of(lst): return [(a, b, NAMES.get(w, w), s) for a, b, w, s in lst]
def who_talks(t, lst):
    for a, b, w, s in lst:
        if a + 0.1 <= t < b - 0.35: return w
    return None

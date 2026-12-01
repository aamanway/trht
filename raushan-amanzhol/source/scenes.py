from film import *

R_COAT = dict(top='#d98c95', skirt='#2f5d4a')
A_JKT = dict(top='#2c4470', pants='#3b3f46')

# ===================================================================== TITLE
def s_title(ctx, t, d):
    vgrad(ctx, [(0, '#070b1e'), (0.6, '#1d2350'), (1, '#4a3a6b')])
    stars(ctx, t, H * 0.7)
    glow(ctx, 640, 470, 420, '#ff9fb2', 0.18)
    mountains(ctx, 600, 230, '#22264a', 0.6, '#c9d2ee')
    mountains(ctx, 660, 120, '#151833', 2.1)
    a1 = seg(t, 0.8, 2.4); a2 = seg(t, 2.0, 3.4)
    text(ctx, 'Раушан мен Аманжол', 640, 300 - 10 * a1, 68, '#f2c46d', a1, SERIF, True)
    text(ctx, 'Екі жүрек, бір тағдыр', 640, 365, 34, '#ffffff', a2, SERIF, False, True)
    for i in range(2):
        heart(ctx, 640 + (i * 2 - 1) * 26 * a2, 420, 16, '#ff4d6d', a2 * 0.9)

# ===================================================================== SCENE 1
S1C = [(8.0, 10.6, 'A', 'Кешіріңіз... Мына жігіт маған қатты ұқсайды екен.'),
       (10.6, 12.6, 'R', 'Ой... Ол жай ғана эскиз. Кешіріңіз.'),
       (12.6, 15.0, 'A', 'Жаңбыр басылғанша қолшатырым — сіздікі.'),
       (15.0, 16.4, 'R', 'Атыңыз кім?'),
       (16.4, 17.4, 'A', 'Аманжол!'),
       (17.4, 18.6, 'R', 'Раушан!')]

def busstop(ctx, x0, x1, ground, roof, winter=False):
    src(ctx, '#9fb3c8', 0.22); ctx.rectangle(x0, roof, x1 - x0, ground - roof - 8); ctx.fill()
    line(ctx, [(x0, ground), (x0, roof)], 6, '#3d4a5c'); line(ctx, [(x1, ground), (x1, roof)], 6, '#3d4a5c')
    src(ctx, '#2f3b4c'); ctx.rectangle(x0 - 20, roof - 14, x1 - x0 + 40, 16); ctx.fill()
    if winter:
        src(ctx, '#ffffff'); rrect(ctx, x0 - 22, roof - 22, x1 - x0 + 44, 10, 5); ctx.fill()
    src(ctx, '#5b4636'); ctx.rectangle(x0 + 20, ground - 55, x1 - x0 - 40, 9); ctx.fill()
    line(ctx, [(x0 + 40, ground - 46), (x0 + 40, ground)], 4, '#3d4a5c'); line(ctx, [(x1 - 40, ground - 46), (x1 - 40, ground)], 4, '#3d4a5c')
    src(ctx, '#e9c46a'); rrect(ctx, x1 - 70, roof + 20, 50, 30, 4); ctx.fill()
    text(ctx, 'А', x1 - 45, roof + 43, 20, '#1d3557', 1, SANS, True)

def street(ctx, ground, wet=True, winter=False):
    vgrad(ctx, [(0, '#ffffff' if winter else '#4a4f5c'), (1, '#e6ecf5' if winter else '#2a2d36')], ground, H)
    if wet and not winter:
        for i in range(6):
            src(ctx, '#ffd59a', 0.08); ctx.rectangle(80 + i * 220, ground + 30 + (i % 2) * 40, 120, 3); ctx.fill()

def s1(ctx, t, d):
    vgrad(ctx, [(0, '#5f6f9a'), (0.55, '#c99a8a'), (1, '#f2b880')])
    glow(ctx, 900, 330, 360, '#ffd9a0', 0.35)
    mountains(ctx, 470, 220, '#6a7397', 0.9, '#f4f6ff')
    mountains(ctx, 520, 90, '#4f5878', 2.6)
    ground = 600
    for tx in (110, 1010, 1220): tree(ctx, tx, ground - 10, 1.05, 'blossom')
    street(ctx, ground)
    busstop(ctx, 300, 580, ground, 360)
    talk = who_talks(t, S1C)

    # Raushan sitting, sketching
    page_fly = seg(t, 4.6, 7.2)
    rarm = ('to'), None
    hands, (rhx, rhy, rr) = person(ctx, 440, ground, 1.0, 'R', t, sit=1.0, look=0.6 if t > 7.5 else 0.2,
                                   talk=(talk == 'R'), armL=(430, ground - 70), armR=(458, ground - 72) if t < 4.6 else (520, ground - 150) if t < 6 else (470, ground - 70),
                                   **R_COAT)
    if t < 4.6:  # sketchbook
        src(ctx, '#fdf6e3'); rrect(ctx, 420, ground - 80, 50, 34, 3); ctx.fill()
        line(ctx, [(458 + 3 * math.sin(t * 9), ground - 70), (452, ground - 62)], 2, '#333333')
    else:
        src(ctx, '#fdf6e3'); rrect(ctx, 420, ground - 80, 50, 34, 3); ctx.fill()

    # Amanzhol walks in
    ax = lerp(1380, 780, seg(t, 2.4, 6.6))
    ax = lerp(ax, 600, seg(t, 9.6, 11.4))
    moving = (2.4 < t < 6.6) or (9.6 < t < 11.4)
    walk = math.sin(t * 9) if moving else 0
    over_her = seg(t, 12.6, 13.6)
    canopy = (lerp(ax - 10, 470, over_her), lerp(ground - 300, ground - 275, over_her))
    page_in_hand = t >= 7.2
    hands_a, (ahx, ahy, ar) = person(ctx, ax, ground, 1.0, 'A', t, walk=walk, look=-0.8 if t > 4 else -0.4,
                                     talk=(talk == 'A'), armL=(canopy[0] + 30 * (1 - over_her), ground - 175 - 20 * over_her),
                                     armR=(ax + 25, ground - 140) if page_in_hand else None,
                                     smile=1.0, **A_JKT)
    umbrella(ctx, hands_a['L'][0], hands_a['L'][1], canopy[0], canopy[1], 1.0, tilt=-0.15 * over_her)
    # flying page
    if 4.6 <= t < 7.2:
        px = lerp(480, hands_a['R'][0] if False else ax + 25, page_fly) + 60 * math.sin(page_fly * 6)
        py = lerp(ground - 90, ground - 140, page_fly) - 160 * math.sin(page_fly * math.pi)
        ctx.save(); ctx.translate(px, py); ctx.rotate(t * 7)
        src(ctx, '#fdf6e3'); ctx.rectangle(-14, -10, 28, 20); ctx.fill(); ctx.restore()
    if page_in_hand and t < 12:
        src(ctx, '#fdf6e3'); ctx.rectangle(ax + 14, ground - 158, 26, 20); ctx.fill()
        line(ctx, [(ax + 20, ground - 150), (ax + 34, ground - 146)], 1.3, '#444444')

    rain(ctx, t, amount=seg(t, 1.5, 4.0))
    for px0, ph, sp, sz, rot in PETALS:
        x = (px0 * W + t * 40 * (0.5 + sp)) % W; y = (ph * H + t * 50 * (0.4 + sp)) % H
        ellipse(ctx, x, y, 4 + 3 * sz, 2.5, '#ffd1df', 0.9, rot=t * 2 + rot * 6)
    if t > 17:
        rising_hearts(ctx, 530, ground - 280, t, seg(t, 17, 18), n=5, spread=70)
    vignette(ctx)
    chapter(ctx, t, '1', 'Алғашқы кездесу')
    run_captions(ctx, t, caps_of(S1C))

# ===================================================================== SCENE 2
S2C = [(1.0, 3.8, 'R', 'Бұл әуеннің аты бар ма?'),
       (3.8, 7.4, 'A', 'Әзірге жоқ. Сені көрген күні ойыма келді.'),
       (7.4, 10.0, 'R', 'Онда атын «Екі жүрек» деп қойшы.'),
       (10.0, 13.0, 'R', 'Әжем айтады: тұмар иесінің жолын сақтайды дейді.'),
       (13.0, 16.0, 'A', 'Ендеше менің жолым енді саған қарай ғана жүреді.')]

def s2(ctx, t, d):
    vgrad(ctx, [(0, '#3b2a5c'), (0.45, '#c2577a'), (0.75, '#f39c6b'), (1, '#ffd27f')])
    sy = lerp(400, 470, t / d)
    glow(ctx, 640, sy, 380, '#ffb36b', 0.55)
    circle(ctx, 640, sy, 72, '#ffe0a3')
    mountains(ctx, 480, 160, '#6b3a66', 1.3)
    # skyline
    r = np.random.default_rng(3)
    for i in range(26):
        bx = i * 52 - 10; bh = r.uniform(40, 150)
        src(ctx, '#3a2340'); ctx.rectangle(bx, 560 - bh, 46, bh); ctx.fill()
        for j in range(int(bh // 22)):
            if r.random() < seg(t, 2, 12):
                src(ctx, '#ffd27f', 0.8); ctx.rectangle(bx + 8 + (j % 2) * 18, 560 - bh + 8 + j * 20, 8, 8); ctx.fill()
    src(ctx, '#24152b'); ctx.rectangle(0, 560, W, H - 560); ctx.fill()
    src(ctx, '#3d2a45'); ctx.rectangle(0, 556, W, 10); ctx.fill()
    talk = who_talks(t, S2C)
    lean = seg(t, 13.2, 14.4)
    tie = 10.0 <= t < 13.0
    hb = person(ctx, 740, 640, 1.0, 'A', t, sit=1.0, look=-0.6 if t > 3.5 else 0.1, talk=(talk == 'A'),
                armL=(705, 590) if t < 7.4 else (720, 600), armR=(800, 560), eyes_closed=(t < 3.5),
                top='#b8bcc6', pants='#2f3f5c', inner=None)
    # dombra on lap
    strum = 0 if t > 7.4 else 1
    dombra(ctx, 735, 595, 0.85, -0.45)
    if strum:
        notes(ctx, 760, 520, t, 1.0)
    person(ctx, 590, 640, 1.0, 'R', t, sit=1.0, look=0.7, talk=(talk == 'R'), head_dx=12 * lean, head_dy=6 * lean,
           armL=None if not tie else (700, 560), armR=(620, 600) if not tie else (705, 548),
           top='#f3e6d3', skirt='#2f5d4a', coat=10)
    # charm
    if t >= 11.0:
        cx, cy = 712, 552
        circle(ctx, cx, cy, 6, '#c0c7d0'); circle(ctx, cx, cy, 3, '#8d99a6')
        if t < 13.5: sparkle(ctx, cx + 4, cy - 4, 12 * (1 - abs(math.sin((t - 11) * 2))), 0.9)
    if t > 13.5:
        rising_hearts(ctx, 665, 480, t, seg(t, 13.5, 14.5), n=5, spread=60)
    vignette(ctx, 0.5)
    chapter(ctx, t, '2', 'Алғашқы сезімдер')
    run_captions(ctx, t, caps_of(S2C))

# ===================================================================== SCENE 3
S3C = [(1.0, 5.2, 'R', 'Әжем айтады: алтыбақанда бірге тербелген жүректер бір-бірін ешқашан жоғалтпайды.'),
       (5.2, 8.0, 'A', 'Онда тоқтамай тербелейік.'),
       (9.0, 12.0, 'A', 'Раушан... Астанадан шақыру келді. Бір жылға.'),
       (12.0, 15.0, 'R', 'Бір жыл... Ол небәрі үш жүз алпыс бес күн ғой.')]

def s3(ctx, t, d):
    vgrad(ctx, [(0, '#070b24'), (0.7, '#232457'), (1, '#4b2f5a')])
    stars(ctx, t, H * 0.65)
    circle(ctx, 1080, 120, 34, '#fff5d6'); glow(ctx, 1080, 120, 120, '#fff5d6', 0.25)
    if 11.4 < t < 12.6:
        p = (t - 11.4) / 1.2
        line(ctx, [(300 + 500 * p, 60 + 120 * p), (300 + 500 * p - 90, 60 + 120 * p - 22)], 3, '#ffffff', 1 - p)
    mountains(ctx, 520, 110, '#1b1c3d', 0.4)
    src(ctx, '#1f2a1d'); ctx.rectangle(0, 610, W, H - 610); ctx.fill()
    yurt(ctx, 170, 615, 1.2); yurt(ctx, 1150, 615, 1.0); yurt(ctx, 1010, 615, 0.7)
    # lantern string
    for i in range(14):
        lx = 40 + i * 92; ly = 200 + 22 * math.sin(i * 0.7)
        glow(ctx, lx, ly, 26, '#ffb347', 0.5); circle(ctx, lx, ly, 6, '#ffcf70')
    # bonfire
    fx, fy = 870, 615
    glow(ctx, fx, fy - 30, 260, '#ff8c2a', 0.35)
    for i in range(5):
        h = 60 + 25 * math.sin(t * 11 + i * 1.7)
        poly(ctx, [(fx - 30 + i * 15 - 14, fy), (fx - 30 + i * 15 + 14, fy), (fx - 30 + i * 15 + 3 * math.sin(t * 9 + i), fy - h)],
             '#ffb703' if i % 2 else '#fb5607', 0.9)
    for px, ph, sp, sz in SPARKS:
        p = (t * (0.4 + sp * 0.4) + ph) % 1
        circle(ctx, fx + (px - 0.5) * 80 + 20 * math.sin(p * 6 + ph * 9), fy - 60 - p * 260, 1.5 + sz * 1.5, '#ffd27f', 1 - p)
    # altybakan
    top = (520, 290)
    line(ctx, [(380, 615), top], 9, '#6b4a2e'); line(ctx, [(660, 615), top], 9, '#6b4a2e')
    line(ctx, [(400, 615), (520, 296)], 9, '#7b5636'); line(ctx, [(640, 615), (520, 296)], 9, '#7b5636')
    for i in range(5):
        circle(ctx, top[0] - 40 + i * 20, top[1] - 4, 4, ['#e63946', '#e9c46a', '#2a9d8f', '#ffffff', '#f4a261'][i])
    amp = 0.32 if t < 8.5 else lerp(0.32, 0.06, seg(t, 8.5, 10))
    th = amp * math.sin(t * 1.9)
    L = 225
    ctx.save(); ctx.translate(*top); ctx.rotate(-th)
    line(ctx, [(-70, 0), (-70, L)], 2.5, '#d9c7a1'); line(ctx, [(70, 0), (70, L)], 2.5, '#d9c7a1')
    src(ctx, '#8a5a35'); ctx.rectangle(-85, L, 170, 9); ctx.fill()
    talk = who_talks(t, S3C)
    sad = seg(t, 9, 10.5)
    person(ctx, -38, L + 50, 0.78, 'R', t, sit=1.0, look=0.6, talk=(talk == 'R'), armL=(-70, L - 40), armR=(-10, L + 10),
           head_dx=6, top='#7b1e3a', skirt='#f2efe8', hat='festive', smile=1 - 0.8 * sad)
    person(ctx, 38, L + 50, 0.78, 'A', t, sit=1.0, look=-0.6, talk=(talk == 'A'), armR=(70, L - 40), armL=(10, L + 10),
           top='#2f5d3a', pants='#d8c9a6', smile=1 - sad)
    ctx.restore()
    if t > 13.5:
        rising_hearts(ctx, 520, 360, t, seg(t, 13.5, 14.5) * 0.8, n=4, spread=50)
    vignette(ctx, 0.6)
    chapter(ctx, t, '3', 'Бақытты сәттер')
    run_captions(ctx, t, caps_of(S3C))

# ===================================================================== SCENE 4
S4C = [(1.0, 5.2, 'R', 'Бүгін алма ағаштары жапырағын түсірді. Сен кеткелі қырық екінші күн.'),
       (5.2, 9.2, 'A', 'Мұнда жел сенің атыңды айтып тұрғандай. Тұмарың әлі жылы.'),
       (9.8, 13.6, 'R', 'Айға қарашы. Мен де қазір соған қарап тұрмын.')]

def s4(ctx, t, d):
    # LEFT — Almaty autumn
    ctx.save(); ctx.rectangle(0, 0, W / 2, H); ctx.clip()
    vgrad(ctx, [(0, '#5a3d6b'), (0.5, '#e07a4f'), (1, '#f6c177')], 0, H, 0, W / 2)
    circle(ctx, 150, 110, 30, '#fff1d0'); glow(ctx, 150, 110, 90, '#fff1d0', 0.3)
    mountains(ctx, 470, 150, '#8a4f5a', 0.7, '#ffe9dc')
    src(ctx, '#7a4b2a'); ctx.rectangle(0, 600, W / 2, H - 600); ctx.fill()
    tree(ctx, 110, 600, 1.1, 'autumn'); tree(ctx, 520, 600, 0.9, 'autumn')
    for lx, ph, sp, sz, rot in LEAVES:
        x = (lx * W / 2 + 30 * math.sin(t + ph * 7)) % (W / 2); y = (ph * H + t * (40 + 40 * sp)) % H
        ellipse(ctx, x, y, 6 + 3 * sz, 3, ['#f4a300', '#e76f00', '#ffcf40'][int(sz * 3) % 3], 0.95, rot=t * 2 + rot * 6)
    text(ctx, 'Алматы', 160, 60, 26, '#ffffff', 0.9, SERIF, True)
    ctx.restore()
    # RIGHT — Astana winter
    ctx.save(); ctx.rectangle(W / 2, 0, W / 2, H); ctx.clip()
    vgrad(ctx, [(0, '#060d24'), (0.6, '#1c3563'), (1, '#3f6aa3')], 0, H, W / 2, W)
    circle(ctx, 1080, 110, 30, '#e8f0ff'); glow(ctx, 1080, 110, 90, '#e8f0ff', 0.3)
    r = np.random.default_rng(5)
    for i in range(12):
        bx = W / 2 + i * 56; bh = r.uniform(120, 320)
        src(ctx, '#0f1d3a'); ctx.rectangle(bx, 600 - bh, 50, bh); ctx.fill()
        for j in range(int(bh // 26)):
            if r.random() < 0.5:
                src(ctx, '#9fd3ff', 0.6); ctx.rectangle(bx + 10 + (j % 2) * 20, 600 - bh + 10 + j * 24, 9, 9); ctx.fill()
    line(ctx, [(1180, 600), (1180, 210), (960, 210)], 5, '#e9c46a'); line(ctx, [(1180, 230), (1230, 210)], 4, '#e9c46a')
    line(ctx, [(1010, 210), (1010, 300)], 1.5, '#e9c46a')
    src(ctx, '#e8eef8'); ctx.rectangle(W / 2, 600, W / 2, H - 600); ctx.fill()
    snow(ctx, t, 1.0, 2.2, W / 2, W)
    text(ctx, 'Астана', 1120, 60, 26, '#ffffff', 0.9, SERIF, True)
    ctx.restore()
    # people
    talk = who_talks(t, S4C)
    come = seg(t, 8.6, 11.0)
    rx = lerp(330, 565, come); ax = lerp(950, 715, come)
    reach = seg(t, 11.0, 12.0)
    walkR = math.sin(t * 8) if 8.6 < t < 11 else 0
    person(ctx, rx, 640, 1.0, 'R', t, look=0.6, talk=(talk == 'R'), walk=walkR,
           armR=(lerp(rx + 30, 634, reach), lerp(570, 470, reach)), scarf='#7b1e3a', **R_COAT)
    person(ctx, ax, 640, 1.0, 'A', t, look=-0.6, talk=(talk == 'A'), walk=walkR,
           armL=(lerp(ax - 30, 646, reach), lerp(560, 460, reach)) if t > 9 else (ax - 10, 520),
           top='#141821', pants='#2b2f38', inner=None, hat='hood', scarf='#555c66')
    if t < 9 and t > 5:
        sparkle(ctx, ax - 12, 518, 8, 0.6 + 0.4 * math.sin(t * 5))
    # divider
    line(ctx, [(640, 0), (640, H)], 3, '#ffffff', 0.7)
    glow(ctx, 640, 465, 60 + 30 * reach, '#fff2c0', 0.7 * reach)
    if reach > 0.9:
        heart(ctx, 640, 465, 16 + 3 * math.sin(t * 6), '#ff4d6d', seg(t, 12, 12.6))
    vignette(ctx, 0.5)
    chapter(ctx, t, '4', 'Алыстық')
    run_captions(ctx, t, caps_of(S4C))

# ===================================================================== SCENE 5
S5C = [(0.6, 3.6, 'R', 'Көрмеме келемін деп уәде бердің. Бір рет те хабарласпадың.'),
       (3.6, 6.0, 'A', 'Раушан, мұнда бәрі құлап жатыр, мен...'),
       (6.0, 9.2, 'R', 'Ал мен ше? Мен де құлап жатырмын, Аманжол.'),
       (10.0, 14.0, 'G', 'Шырағым, жел соққан сайын терек сынбайды. Жүрегің не дейді?'),
       (14.0, 16.4, 'R', 'Жүрегім... әлі соны күтіп отыр.')]

def broken_heart(ctx, x, y, s, split, a=1.0):
    for k in (-1, 1):
        ctx.save(); ctx.translate(x + k * split, y); ctx.rotate(k * split * 0.01)
        ctx.rectangle(-s * 1.2 if k < 0 else 0, -s * 1.2, s * 1.2, s * 2.4)
        ctx.clip(); heart(ctx, 0, 0, s, '#e63946', a); ctx.restore()
    if split > 0.5:
        pts = [(x, y - s * 0.45)] + [(x + (6 if i % 2 else -6), y - s * 0.45 + i * s * 0.16) for i in range(1, 5)] + [(x, y + s * 0.35)]
        line(ctx, pts, 2, '#2b0a0a', a * 0.6)

def s5(ctx, t, d):
    talk = who_talks(t, S5C)
    if t < 10.0:
        # LEFT — Raushan's dim room
        ctx.save(); ctx.rectangle(0, 0, W / 2, H); ctx.clip()
        vgrad(ctx, [(0, '#1b2030'), (1, '#2e3445')], 0, H, 0, W / 2)
        src(ctx, '#3a465e'); ctx.rectangle(90, 120, 240, 200); ctx.fill()
        ctx.save(); ctx.rectangle(90, 120, 240, 200); ctx.clip(); rain(ctx, t, 0.6); ctx.restore()
        line(ctx, [(210, 120), (210, 320)], 6, '#1b2030'); line(ctx, [(90, 220), (330, 220)], 6, '#1b2030')
        src(ctx, '#232838'); ctx.rectangle(0, 610, W / 2, H - 610); ctx.fill()
        h, _ = person(ctx, 360, 640, 1.05, 'R', t, look=-0.2, talk=(talk == 'R'), armL=(345, 455), smile=-1,
                      top='#efe3cf', skirt='#5c5c6e', coat=20, eyes_closed=(t > 8.6))
        src(ctx, '#bfe3ff'); rrect(ctx, h['L'][0] - 6, h['L'][1] - 14, 12, 22, 3); ctx.fill()
        glow(ctx, h['L'][0], h['L'][1], 40, '#bfe3ff', 0.4)
        ctx.restore()
        # RIGHT — Amanzhol's office
        ctx.save(); ctx.rectangle(W / 2, 0, W / 2, H); ctx.clip()
        vgrad(ctx, [(0, '#0b1020'), (1, '#18203a')], 0, H, W / 2, W)
        for i in range(3):
            mx = 760 + i * 150
            src(ctx, '#222a3c'); ctx.rectangle(mx, 300, 130, 90); ctx.fill()
            src(ctx, '#d62828', 0.55 + 0.35 * math.sin(t * 6 + i)); ctx.rectangle(mx + 6, 306, 118, 78); ctx.fill()
        glow(ctx, 975, 360, 300, '#ff3b3b', 0.18)
        h, _ = person(ctx, 930, 640, 1.05, 'A', t, look=0.2, talk=(talk == 'A'), armR=(948, 450), smile=-1,
                      top='#f2f2f2', pants='#2b2f38', inner=None, scarf=None)
        line(ctx, [(930, 460), (936, 520)], 6, '#333a4a')  # loosened tie
        src(ctx, '#bfe3ff'); rrect(ctx, h['R'][0] - 6, h['R'][1] - 14, 12, 22, 3); ctx.fill()
        src(ctx, '#3a2f2a'); ctx.rectangle(W / 2, 560, W / 2, 20); ctx.fill()
        ctx.restore()
        line(ctx, [(640, 0), (640, H)], 3, '#000000', 0.8)
        split = seg(t, 6.2, 7.2) * 14
        broken_heart(ctx, 640, 200, 46, split)
    else:
        lt = t - 10.0
        vgrad(ctx, [(0, '#3a2318'), (1, '#6b3f26')])
        # wall carpet with oyu
        src(ctx, '#8d1c1c'); rrect(ctx, 300, 70, 680, 330, 10); ctx.fill()
        src(ctx, '#e9c46a'); ctx.set_line_width(4); rrect(ctx, 320, 90, 640, 290, 8); ctx.stroke()
        for i in range(6):
            for j in range(3):
                cx, cy = 380 + i * 105, 140 + j * 90
                poly(ctx, [(cx, cy - 26), (cx + 26, cy), (cx, cy + 26), (cx - 26, cy)], '#e9c46a', 0.85)
                circle(ctx, cx, cy, 7, '#8d1c1c')
        glow(ctx, 1080, 300, 380, '#ffc46b', 0.45)
        line(ctx, [(1080, 640), (1080, 330)], 5, '#3a2a1a')
        poly(ctx, [(1040, 330), (1120, 330), (1100, 280), (1060, 280)], '#f7d79a')
        src(ctx, '#4a2c1c'); ctx.rectangle(0, 610, W, H - 610); ctx.fill()
        src(ctx, '#a33b2b'); ctx.rectangle(420, 600, 440, 40); ctx.fill()
        person(ctx, 700, 640, 1.05, 'G', t, sit=1.0, talk=(talk == 'G'), armL=(625, 520), armR=(730, 560))
        person(ctx, 570, 660, 1.0, 'R', t, kneel=1.0, look=0.7, talk=(talk == 'R'), head_dx=26, head_dy=14,
               eyes_closed=(talk != 'R'), armR=(640, 560), top='#efe3cf', skirt='#5c5c6e', coat=20)
        if lt > 5.6:
            a = seg(lt, 5.6, 6.4)
            split = 14 * (1 - seg(lt, 6.2, 7.0))
            glow(ctx, 640, 200, 90, '#ffd27f', 0.6 * a)
            broken_heart(ctx, 640, 200, 40, split, a)
    vignette(ctx, 0.65)
    chapter(ctx, t, '5', 'Сынақтар')
    run_captions(ctx, t, caps_of(S5C))

# ===================================================================== SCENE 6
S6C = [(3.0, 5.6, 'A', 'Кешіріңіз... Қолшатырым сізге керек шығар?'),
       (5.6, 7.6, 'R', 'Сен... Астанада емес пе едің?'),
       (7.6, 10.6, 'A', 'Мен ең маңызды жобамды ешқашан тоқтатпаймын. Ол — сенсің.'),
       (11.0, 14.0, 'A', 'Менімен бір шаңырақтың астында қартаюға келісесің бе?'),
       (14.2, 16.0, 'R', 'Иә. Мың рет иә!')]

def s6(ctx, t, d):
    vgrad(ctx, [(0, '#0f1834'), (0.6, '#2e4373'), (1, '#6b7fae')])
    stars(ctx, t, H * 0.35, 0.5)
    mountains(ctx, 470, 220, '#3a4a78', 0.9, '#f4f6ff')
    mountains(ctx, 520, 90, '#2a375e', 2.6, '#e8eeff')
    ground = 600
    for tx in (80, 900, 1180): tree(ctx, tx, ground - 10, 1.05, 'bare')
    street(ctx, ground, winter=True)
    # streetlight
    line(ctx, [(700, ground), (700, 250), (660, 240)], 7, '#2b3346')
    glow(ctx, 655, 250, 320, '#ffd38a', 0.4); circle(ctx, 655, 250, 10, '#fff1c8')
    busstop(ctx, 300, 580, ground, 360, winter=True)
    talk = who_talks(t, S6C)
    stand = seg(t, 4.6, 5.6)
    rx = lerp(440, 500, stand)
    hug = seg(t, 15.8, 16.8)
    ax = lerp(1380, 640, seg(t, 0.4, 3.0))
    kneel = seg(t, 10.6, 11.2) * (1 - seg(t, 15.4, 15.9))
    ax = lerp(ax, 600, hug); rx = lerp(rx, 540, hug)
    moving = 0.4 < t < 3.0
    cover = 12.6 < t < 14.2
    rose_given = t >= 8.6
    rh, (rhx, rhy, rr) = person(ctx, rx, ground, 1.0, 'R', t, sit=1 - stand, look=0.7 if t > 4.4 else 0.0,
                                talk=(talk == 'R'), smile=1.0 if t > 7.6 else 0.2,
                                armL=(rx - 10, ground - 150) if not cover else (rx - 8, ground - 192),
                                armR=(rx + 40, ground - 130) if hug < 0.5 else (ax + 10, ground - 160),
                                hat='beanie', scarf='#7b1e3a', **R_COAT)
    if 3 < t < 5.5: pass
    canopy_on = t < 10.4
    fall = seg(t, 10.4, 11.2)
    ah, _ = person(ctx, ax, ground, 1.0, 'A', t, walk=math.sin(t * 9) if moving else 0, kneel=kneel, look=-0.8,
                   talk=(talk == 'A'),
                   armL=(lerp(ax - 30, rx + 30, 1), ground - 200) if canopy_on else ((ax - 40, ground - 120 + 40 * kneel) if hug < 0.5 else (rx - 10, ground - 160)),
                   armR=(ax + 30, ground - 140) if not rose_given else ((ax - 10, ground - 130 + 30 * kneel) if 10.6 < t < 15.5 else None),
                   top='#3a3f4a', pants='#2b2f38', inner=None, scarf='#8a8f99', coat=20)
    if canopy_on:
        cx = lerp(ax, rx + 10, seg(t, 2.6, 3.2))
        umbrella(ctx, ah['L'][0], ah['L'][1], cx, ground - 290, 1.0)
    else:
        gx = lerp(rx + 30, 760, fall); gy = lerp(ground - 290, ground - 20, fall)
        ctx.save(); ctx.translate(gx, gy); ctx.rotate(lerp(0, 2.2, fall)); ctx.translate(-gx, -gy)
        umbrella(ctx, gx, gy + 90, gx, gy, 1.0); ctx.restore()
    # rose
    if not rose_given:
        rose(ctx, ah['R'][0], ah['R'][1] - 10, 1.0, -0.2)
    elif t < 15.8:
        rose(ctx, rh['R'][0], rh['R'][1] - 10, 1.0, 0.3)
    # ring
    if 10.9 < t < 14.8:
        hx, hy = ah['R'] if ah.get('R') else (ax - 10, ground - 100)
        src(ctx, '#7b1e3a'); rrect(ctx, hx - 10, hy - 18, 20, 14, 3); ctx.fill()
        circle(ctx, hx, hy - 20, 5, '#d9dee6'); sparkle(ctx, hx + 2, hy - 24, 7 + 4 * math.sin(t * 6), 0.95)
    snow(ctx, t, 1.0, 1.0)
    if t > 14.4:
        rising_hearts(ctx, 570, ground - 260, t, seg(t, 14.4, 15.2), n=7, spread=90)
    vignette(ctx, 0.55)
    chapter(ctx, t, '6', 'Кездесу')
    run_captions(ctx, t, caps_of(S6C))

# ===================================================================== SCENE 7a
S7aC = [(0.6, 4.2, 'J', '«Келін келді ақ жүзді, ата-енеге сәлем де!»'),
        (5.4, 8.4, 'R', 'Бұл біздің әуеніміз.'),
        (8.6, 12.0, 'A', 'Енді ол — біздің өміріміз.')]

def s7a(ctx, t, d):
    vgrad(ctx, [(0, '#5aa9e6'), (0.7, '#bfe3ff'), (1, '#fff3d6')])
    glow(ctx, 1100, 90, 200, '#fff6d0', 0.6)
    mountains(ctx, 470, 150, '#8fb0d6', 0.9, '#ffffff')
    src(ctx, '#7fb35a'); ctx.rectangle(0, 560, W, H - 560); ctx.fill()
    vgrad(ctx, [(0, '#8cc66a'), (1, '#5c9e45')], 560, H)
    yurt(ctx, 640, 565, 2.4); yurt(ctx, 200, 570, 1.3); yurt(ctx, 1090, 570, 1.3)
    # bunting
    for row in range(2):
        for i in range(22):
            x0 = i * 60; yb = 60 + row * 40 + 18 * math.sin(i * 0.5)
            poly(ctx, [(x0, yb), (x0 + 40, yb + 3), (x0 + 20, yb + 34)], CONF_COLORS[(i + row) % 7], 0.95)
    # waltz
    talk = who_talks(t, S7aC)
    dance = seg(t, 4.8, 5.6)
    ph = (t - 4.8) * 1.4 if t > 4.8 else 0
    off = 75
    sway = 30 * math.sin(ph) * dance
    rx = 640 - 80 + sway
    axx = 640 + 80 + sway
    veil = 1 - seg(t, 2.6, 4.0)
    bow = math.sin(min(t, 2.6) * 2.4) if t < 2.6 else 0
    order = [('R', rx), ('A', axx)]
    for who, x in order:
        if who == 'R':
            person(ctx, x, 690, 1.15, 'R', t, look=0.6, talk=(talk == 'R'), head_dy=8 * max(bow, 0),
                   armR=(axx - 20, 520) if dance > 0.5 else (x + 30, 560), armL=(x - 30, 560),
                   top='#ffffff', skirt='#ffffff', dress=True, trim='#e9c46a', coat=10, hat='saukele', veil=veil,
                   nobraidtip=False)
        else:
            person(ctx, x, 690, 1.15, 'A', t, look=-0.6, talk=(talk == 'A'),
                   armL=(rx + 20, 520) if dance > 0.5 else (x - 30, 570),
                   top='#1d3a8a', pants='#1d2b4a', inner='#ffffff', trim='#e9c46a', coat=40, hat='skullcap')
    # shashu
    if t > 4.0:
        for cx0, ph0, sp, sz, rot, col in CONF:
            y = (ph0 * H + (t - 4.0) * (120 + 140 * sp)) % (H + 40) - 20
            x = cx0 * W + 20 * math.sin(t * 2 + ph0 * 9)
            ctx.save(); ctx.translate(x, y); ctx.rotate(t * 3 + rot * 6)
            src(ctx, CONF_COLORS[int(col * 7) % 7], 0.95 * seg(t, 4.0, 4.6))
            if sz > 0.5: ctx.rectangle(-5, -3, 10, 6)
            else: ctx.arc(0, 0, 4, 0, 2 * math.pi)
            ctx.fill(); ctx.restore()
    if t > 9:
        rising_hearts(ctx, 640, 380, t, seg(t, 9, 10), n=6, spread=90)
    vignette(ctx, 0.35)
    chapter(ctx, t, '7', 'Болашақ')
    run_captions(ctx, t, caps_of(S7aC))

# ===================================================================== SCENE 7b
S7bC = [(4.4, 6.8, 'C', 'Әке! Мама! Сендер қалай таныстыңдар?'),
        (6.8, 9.0, 'R', 'Бір күні жаңбыр жауды...'),
        (9.0, 11.8, 'A', '...ал мен жаңбырға қарсы болмадым.')]

def shanyrak(ctx, x, y, r, c, a=1.0, prog=1.0, w=4):
    src(ctx, c, a); ctx.set_line_width(w)
    ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(prog * 1.5)); ctx.stroke()
    p2 = clamp(prog * 1.5 - 0.5) / 1.0
    if p2 > 0:
        for k in (-1, 1):
            for off in (-0.28, 0.28):
                ctx.save(); ctx.translate(x, y)
                ctx.move_to(-r * math.cos(off) * k, -r * math.sin(off) + 0)
                ctx.curve_to(-r * 0.3 * k, -r * 0.9 + 0, r * 0.3 * k, r * 0.9, r * math.cos(off) * k, r * math.sin(off))
                ctx.restore()
                src(ctx, c, a * clamp(p2 * 2)); ctx.stroke()
        for i in range(32):
            ang = i / 32 * 2 * math.pi
            line(ctx, [(x + math.cos(ang) * (r + 8), y + math.sin(ang) * (r + 8)),
                       (x + math.cos(ang) * (r + 8 + 26 * clamp(p2 * 2)), y + math.sin(ang) * (r + 8 + 26 * clamp(p2 * 2)))], 2.5, c, a * 0.8)

def s7b(ctx, t, d):
    vgrad(ctx, [(0, '#5b3a73'), (0.45, '#e86a5c'), (0.8, '#ffb36b'), (1, '#ffe0a3')])
    sy = lerp(400, 450, t / d)
    glow(ctx, 640, sy, 420, '#ffcf70', 0.55)
    circle(ctx, 640, sy, 105, '#ffe7a8')
    shanyrak(ctx, 640, sy, 105, '#e8a33d', 0.85, 1.0, 4)
    mountains(ctx, 500, 120, '#8c4a5c', 1.6)
    vgrad(ctx, [(0, '#c9a24a'), (1, '#7f8f3a')], 590, H)
    tree(ctx, 900, 600, 1.5, 'apple')
    tree(ctx, 160, 600, 1.0, 'apple')
    talk = who_talks(t, S7bC)
    hug = seg(t, 11.0, 12.0)
    cx = lerp(-60, 700, seg(t, 0.3, 4.2))
    running = 0.3 < t < 4.2
    # easel
    ex = 470
    line(ctx, [(ex - 30, 620), (ex, 470)], 5, '#6b4a2e'); line(ctx, [(ex + 30, 620), (ex, 470)], 5, '#6b4a2e')
    src(ctx, '#fff8ea'); ctx.rectangle(ex - 40, 480, 80, 70); ctx.fill()
    heart(ctx, ex, 515, 18, '#e63946'); circle(ctx, ex - 20, 500, 6, '#ffb36b')
    rx = lerp(560, 640, hug)
    person(ctx, rx, 640, 1.0, 'R', t, look=0.5 if t > 4 else -0.4, talk=(talk == 'R'),
           armL=(ex + 30, 520) if t < 4.2 else None, armR=(cx, 590) if hug > 0.5 else None,
           top='#d64550', skirt='#d64550', coat=40, dress=False)
    asit = 1 - seg(t, 10.4, 11.4)
    axx = lerp(850, 765, hug)
    person(ctx, axx, 640, 1.0, 'A', t, sit=asit, look=-0.6, talk=(talk == 'A'),
           armL=(axx - 50, 590) if asit > 0.5 else (cx, 590), armR=(axx + 20, 590) if asit > 0.5 else None,
           top='#f5f5f5', pants='#6b5a45', inner=None)
    if asit > 0.5:
        dombra(ctx, axx - 5, 595, 0.85, -0.4)
        notes(ctx, axx + 30, 520, t, 0.9)
    person(ctx, cx, 640, 1.0, 'C', t, walk=math.sin(t * 12) if running else 0, look=0.3 if t > 4.2 else 0.6,
           talk=(talk == 'C'), armL=(cx - 30, 560) if running else None, armR=(cx + 30, 560) if running else None)
    if t > 11.2:
        rising_hearts(ctx, 700, 440, t, seg(t, 11.2, 12), n=7, spread=110)
    vignette(ctx, 0.45)
    run_captions(ctx, t, caps_of(S7bC))

# ===================================================================== FINAL
POEM = [('Жаңбырда басталған бір кездейсоқ сәт', 'бір өмірлік әнге айналды.'),
        ('Қашықтық та, қыс та, күмән да', 'екі жүректі бөле алмады.'),
        ('Өйткені махаббат — бір күнгі ұшқын емес,', 'күн сайын қайта жасалатын таңдау.')]

def s_final(ctx, t, d):
    vgrad(ctx, [(0, '#05050a'), (1, '#120c18')])
    glow(ctx, 640, 360, 420, '#3a2a10', 0.6)
    shanyrak(ctx, 640, 340, 230, '#c99a2e', 0.35 + 0.15 * seg(t, 13, 14), seg(t, 0.2, 2.6), 2.5)
    for i, (l1, l2) in enumerate(POEM):
        a0 = 1.6 + i * 3.2
        a = seg(t, a0, a0 + 1.0) * (1 - seg(t, 11.2, 12.2))
        y = 230 + i * 100
        text(ctx, l1, 640, y, 30, '#f5efe0', a, SERIF, False, True)
        text(ctx, l2, 640, y + 40, 30, '#f5efe0', a, SERIF, False, True)
    a1 = seg(t, 12.6, 14.0); a2 = seg(t, 14.0, 15.2)
    text(ctx, 'Раушан мен Аманжол.', 640, 290, 60, '#f2c46d', a1, SERIF, True)
    text(ctx, 'Екі жүрек, бір тағдыр.', 640, 360, 40, '#ffffff', a2, SERIF)
    full = 'Біздің ең әдемі оқиғамыз әлі алда'
    n = int(len(full) * seg(t, 15.6, 18.0) + 0.0001) if t > 15.6 else 0
    s = full[:n]
    if t > 18.0:
        dots = int(clamp((t - 18.0) / 0.35, 0, 3)); s = full + '.' * dots
    if s:
        ctx.select_font_face(SERIF, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(32)
        wfull = ctx.text_extents(full + '...').x_advance
        text(ctx, s, 640 - wfull / 2, 440, 32, '#f5efe0', 1.0, SERIF, False, True, anchor='l')
    if 19.0 < t:
        p = (t - 19.0)
        glow(ctx, 640, 340, 60 + 40 * math.sin(min(p, 1) * math.pi), '#ffd27f', 0.6 * math.sin(min(p, 1) * math.pi))
    heart(ctx, 640, 500, 14, '#ff4d6d', a2 * 0.9)

TIMELINE = [(s_title, 6.0), (s1, 19.0), (s2, 16.0), (s3, 15.0), (s4, 16.0), (s5, 17.0),
            (s6, 18.0), (s7a, 12.0), (s7b, 12.5), (s_final, 22.0)]
TOTAL = sum(d for _, d in TIMELINE)

def render(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    acc = 0
    for fn, d in TIMELINE:
        if t < acc + d or fn is TIMELINE[-1][0]:
            lt = t - acc
            fn(ctx, lt, d)
            fade = max(0, 1 - lt / 0.6, 1 - (d - lt) / 0.6) if fn is not s_title else max(0, 1 - lt / 1.2, 1 - (d - lt) / 0.6)
            if fn is s_final: fade = max(0, 1 - lt / 0.6, 1 - (d - lt) / 1.5)
            if fade > 0:
                ctx.set_source_rgba(0, 0, 0, clamp(fade)); ctx.paint()
            break
        acc += d
    surf.flush()
    return bytes(surf.get_data())

if __name__ == '__main__':
    # preview mode: python scenes.py t1 t2 ... -> png
    for a in sys.argv[1:]:
        tt = float(a)
        surf = cairo.ImageSurface.create_for_data(bytearray(render(tt)), cairo.FORMAT_ARGB32, W, H)
        surf.write_to_png(f'prev_{tt:06.2f}.png')

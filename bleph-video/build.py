"""Generates index.html and compositions/*.html for the bleph-video HyperFrames project.
Run: python3 build.py
"""
import json, pathlib

ROOT = pathlib.Path(__file__).parent
COMP = ROOT / "compositions"

FONTS = """
@font-face { font-family: 'Montserrat'; src: url('assets/fonts/Montserrat.ttf') format('truetype'); font-weight: 100 900; }
@font-face { font-family: 'Inter'; src: url('assets/fonts/Inter.ttf') format('truetype'); font-weight: 100 900; }
"""

CSS = """
#root { position: absolute; inset: 0; overflow: hidden; }
.cap { position: absolute; left: 60px; right: 60px; top: 1230px; text-align: center;
  font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 64px; line-height: 1.18;
  letter-spacing: -0.01em; color: var(--color-ink); text-transform: uppercase; }
.cap .w { display: inline-block; margin: 0 0.12em; }
.cap .hl { position: relative; padding: 0 0.22em; color: #fff; }
.cap .hl .box { position: absolute; left: 0; right: 0; top: 0.04em; bottom: 0.02em; background: var(--color-accent);
  border-radius: 12px; transform-origin: left center; }
.cap .hl .t { position: relative; }
.sub { position: absolute; left: 80px; right: 80px; top: 1480px; text-align: center; font-family: 'Inter', sans-serif;
  font-weight: 500; font-size: 32px; line-height: 1.35; color: #7A6158; }
.sect { position: absolute; left: 90px; top: 250px; font-family: 'Inter', sans-serif; font-weight: 800;
  font-size: 42px; color: var(--color-ink); letter-spacing: -0.01em; }
.sect .n { font-weight: 600; color: var(--color-accent); margin-right: 14px; }
.card { position: absolute; left: 60px; width: 960px; top: 340px; background: #FFFFFF; border-radius: 36px;
  box-shadow: 0 30px 70px rgba(110,60,40,0.14); overflow: hidden; font-family: 'Inter', sans-serif; color: #2A1D1A;
  padding: 48px 50px; }
.k { font-family: 'Inter', sans-serif; font-weight: 700; font-size: 28px; letter-spacing: 0.12em; text-transform: uppercase;
  color: #A08479; margin-bottom: 26px; }
.row { display: flex; align-items: center; border-radius: 22px; background: #FBF5F1; padding: 26px 28px; margin-bottom: 18px;
  font-size: 34px; font-weight: 600; line-height: 1.25; }
.row .ic { width: 60px; height: 60px; border-radius: 50%; flex: none; margin-right: 26px; display: flex; align-items: center;
  justify-content: center; font-weight: 800; font-size: 30px; color: #fff; background: var(--color-accent); }
.row .ic.no { background: #E9DDD7; color: #8B5E50; }
.row .ic svg { width: 32px; height: 32px; }
.row small { display: block; font-size: 28px; font-weight: 500; color: #8A7268; margin-top: 4px; }
"""

CHECK = '<svg viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CROSS = '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="#8B5E50" stroke-width="3.4" stroke-linecap="round"/></svg>'

# ---------- eye illustration (viewBox 0 0 800 520) ----------
LASH = "M180 300 Q400 170 620 300"
LOWER = "M180 300 Q400 390 620 300"
HOOD_BEFORE = "M168 292 Q400 150 632 292 Q400 214 168 292 Z"
HOOD_AFTER = "M176 286 Q400 92 624 286 Q400 150 176 286 Z"
CREASE_BEFORE = "M168 292 Q400 150 632 292"
CREASE_AFTER = "M176 286 Q400 92 624 286"
BROW_BEFORE = "M140 150 Q400 78 690 168"
BROW_AFTER = "M140 140 Q400 56 690 140"


def eye_svg(p, before=True, threads=False, w=760):
    hood = HOOD_BEFORE if before else HOOD_AFTER
    crease = CREASE_BEFORE if before else CREASE_AFTER
    brow = BROW_BEFORE if before else BROW_AFTER
    lashes = "".join(
        f'<line x1="{x}" y1="{y}" x2="{x + dx}" y2="{y - 26}" stroke="#2A1D1A" stroke-width="5" stroke-linecap="round"/>'
        for x, y, dx in [(230, 270, -14), (290, 244, -8), (350, 230, -3), (410, 227, 2), (470, 233, 6), (530, 248, 10), (585, 272, 15)]
    )
    th = ""
    if threads:
        paths = ["M660 196 Q470 150 250 196", "M650 236 Q460 196 300 226", "M640 158 Q470 118 220 160"]
        th = "".join(
            f'<path id="{p}-th{i}" d="{d}" pathLength="1" fill="none" stroke="var(--color-accent)" stroke-width="5" '
            f'stroke-linecap="butt" stroke-dasharray="1" stroke-dashoffset="1"/>'
            for i, d in enumerate(paths)
        )
        th += "".join(
            f'<g id="{p}-ar{i}" opacity="0"><path d="M{x} {y} l0 -46 M{x - 14} {y - 32} l14 -14 l14 14" fill="none" '
            f'stroke="var(--color-accent)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>'
            for i, (x, y) in enumerate([(300, 120), (400, 102), (500, 112)])
        )
    return f'''<svg id="{p}-eye" viewBox="0 0 800 520" width="{w}" style="display:block;margin:0 auto">
  <defs><clipPath id="{p}-clip"><path d="{LASH} Q400 390 180 300 Z"/></clipPath>
  <radialGradient id="{p}-sk" cx="50%" cy="45%" r="65%"><stop offset="0" stop-color="#F6DCCB"/><stop offset="1" stop-color="#EDC8B2"/></radialGradient></defs>
  <rect x="0" y="0" width="800" height="520" rx="40" fill="url(#{p}-sk)"/>
  <path id="{p}-brow" d="{brow}" fill="none" stroke="#6B4A3F" stroke-width="30" stroke-linecap="round"/>
  <path d="{LASH} Q400 390 180 300 Z" fill="#FFFDFB"/>
  <g clip-path="url(#{p}-clip)"><circle cx="400" cy="292" r="74" fill="#8A6A4E"/><circle cx="400" cy="292" r="34" fill="#1E1412"/>
  <circle cx="422" cy="270" r="13" fill="#fff" opacity="0.9"/></g>
  <path d="{LASH}" fill="none" stroke="#2A1D1A" stroke-width="7" stroke-linecap="round"/>
  {lashes}
  <path d="{LOWER}" fill="none" stroke="#B88C79" stroke-width="4" stroke-linecap="round"/>
  <path id="{p}-hood" d="{hood}" fill="#EBC3AC"/>
  <path id="{p}-crease" d="{crease}" fill="none" stroke="#B9826C" stroke-width="5" stroke-linecap="round"/>
  {th}
</svg>'''


# ---------- helpers ----------
class TL:
    def __init__(self):
        self.lines = []

    def add(self, s):
        self.lines.append(s)

    def rise(self, sel, t, y=26, d=0.3, ease="power2.out"):
        self.add(f'tl.fromTo("{sel}", {{opacity:0, y:{y}}}, {{opacity:1, y:0, duration:{d}, ease:"{ease}"}}, {t:.2f});')

    def pop(self, sel, t):
        self.add(f'tl.fromTo("{sel}", {{scale:0}}, {{scale:1, duration:0.24, ease:"back.out(2.4)"}}, {t:.2f});')

    def js(self):
        return "\n".join(self.lines)


def caption(p, parts, tl, t0, step=0.22):
    """parts: list of (text, kind) where kind in '', 'hl', 'br'."""
    html, i, t = [], 0, t0
    for text, kind in parts:
        if kind == "br":
            html.append("<br>")
            continue
        wid = f"{p}-w{i}"
        if kind == "hl":
            html.append(f'<span id="{wid}" class="w hl"><span class="box"></span><span class="t">{text}</span></span>')
            tl.rise(f"#{wid}", t, d=0.22)
            tl.add(f'tl.fromTo("#{wid} .box", {{scaleX:0}}, {{scaleX:1, duration:0.25, ease:"power3.out"}}, {t:.2f});')
        else:
            html.append(f'<span id="{wid}" class="w">{text}</span>')
            tl.rise(f"#{wid}", t, d=0.22)
        i += 1
        t += step
    return f'<div id="{p}-cap" class="cap">{"".join(html)}</div>'


def words(s, hl=()):
    """'Тонкие нити | приподнимают кожу' -> parts; '|' = line break, words in hl highlighted."""
    out = []
    for tok in s.split():
        if tok == "|":
            out.append(("", "br"))
        else:
            out.append((tok.replace("_", " "), "hl" if tok in hl else ""))
    return out


def section(p, n, title, tl):
    tl.add(f'tl.fromTo("#{p}-sect", {{opacity:0, x:-30}}, {{opacity:1, x:0, duration:0.3, ease:"power3.out"}}, 0);')
    return f'<div id="{p}-sect" class="sect"><span class="n">{n:02d} /</span>{title}</div>'


def card_in(p, tl, t=0.05):
    tl.add(f'tl.fromTo("#{p}-card", {{opacity:0, y:70}}, {{opacity:1, y:0, duration:0.4, ease:"power3.out"}}, {t});')


def rows(p, items, tl, t0, gap=0.32, icon="check"):
    out = []
    for i, it in enumerate(items):
        text, note = (it if isinstance(it, tuple) else (it, ""))
        if icon == "num":
            ic = f'<span id="{p}-i{i}" class="ic">{i + 1}</span>'
        elif icon == "cross":
            ic = f'<span id="{p}-i{i}" class="ic no">{CROSS}</span>'
        else:
            ic = f'<span id="{p}-i{i}" class="ic">{CHECK}</span>'
        sm = f"<small>{note}</small>" if note else ""
        out.append(f'<div id="{p}-r{i}" class="row">{ic}<div>{text}{sm}</div></div>')
        tl.rise(f"#{p}-r{i}", t0 + i * gap, y=24)
        tl.pop(f"#{p}-i{i}", t0 + i * gap + 0.18)
    return "".join(out)


def write_comp(cid, dur, body, tl, extra_css=""):
    html = f"""<template>
  <style>
{FONTS}
{CSS}
{extra_css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-duration="{dur}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{tl.js()}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
    (COMP / f"{cid}.html").write_text(html, encoding="utf-8")


# ---------- scenes ----------
SCENES = []  # (id, start, dur)


def scene(cid, dur):
    start = sum(d for _, _, d in SCENES)
    SCENES.append((cid, round(start, 2), dur))
    return cid


# HOOK
cid = scene("hook", 4.4)
tl = TL()
body = f'''<div id="hook-k" style="position:absolute;left:0;right:0;top:270px;text-align:center;font-family:Inter;font-weight:700;
font-size:30px;letter-spacing:0.22em;color:var(--color-accent)">КОСМЕТОЛОГИЯ</div>
<div id="hook-ill" style="position:absolute;left:60px;right:60px;top:360px;border-radius:40px;overflow:hidden;
box-shadow:0 30px 70px rgba(110,60,40,0.16)">{eye_svg("hook", before=True, w=960)}</div>'''
tl.add('tl.to("#hook-hood", {attr:{d:"%s"}, duration:0.9, ease:"power2.inOut"}, 2.6);' % HOOD_AFTER)
tl.add('tl.to("#hook-crease", {attr:{d:"%s"}, duration:0.9, ease:"power2.inOut"}, 2.6);' % CREASE_AFTER)
tl.add('tl.to("#hook-brow", {attr:{d:"%s"}, duration:0.9, ease:"power2.inOut"}, 2.6);' % BROW_AFTER)
body += caption("hook", words("Нитевая | блефаропластика | верхних век", hl={"блефаропластика"}), tl, 0.35)
body += '<div id="hook-sub" class="sub">Подтяжка века без скальпеля: как это работает</div>'
tl.rise("#hook-sub", 2.3, y=16)
write_comp(cid, 4.4, body, tl)

# S1 — что это
cid = scene("s1", 6.88)
tl = TL()
body = section(cid, 1, "Что это", tl)
body += f'''<div id="s1-card" class="card" style="padding:0;top:330px">{eye_svg("s1", before=True, threads=True, w=960)}
<div style="padding:34px 50px 40px;font-size:32px;line-height:1.4;font-weight:500;color:#5B4640">
<div id="s1-t0">Через микропроколы под кожу вводят <b style="color:#2A1D1A">рассасывающиеся нити</b> (PDO).</div>
<div id="s1-t1" style="margin-top:14px">Они натягивают ткани и запускают выработку <b style="color:#2A1D1A">коллагена</b>.</div></div></div>'''
card_in(cid, tl)
for i, t in enumerate([0.9, 1.15, 1.4]):
    tl.add(f'tl.to("#s1-th{i}", {{attr:{{"stroke-dashoffset":0}}, duration:0.6, ease:"power2.out"}}, {t});')
for i, t in enumerate([2.2, 2.3, 2.4]):
    tl.add(f'tl.fromTo("#s1-ar{i}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.3, ease:"power2.out"}}, {t});')
tl.add('tl.to("#s1-hood", {attr:{d:"%s"}, duration:1.0, ease:"power2.inOut"}, 2.3);' % HOOD_AFTER)
tl.add('tl.to("#s1-crease", {attr:{d:"%s"}, duration:1.0, ease:"power2.inOut"}, 2.3);' % CREASE_AFTER)
tl.add('tl.to("#s1-brow", {attr:{d:"%s"}, duration:1.0, ease:"power2.inOut"}, 2.3);' % BROW_AFTER)
tl.rise("#s1-t0", 0.6, y=16)
tl.rise("#s1-t1", 1.6, y=16)
body += caption(cid, words("Нити | приподнимают кожу века", hl={"приподнимают"}), tl, 2.4).replace('class="cap"', 'class="cap" style="top:1480px"')
write_comp(cid, 6.88, body, tl)

# S2 — кому подходит
cid = scene("s2", 5.23)
tl = TL()
body = section(cid, 2, "Кому подходит", tl)
body += f'''<div id="s2-card" class="card"><div class="k">Показания</div>{rows(cid, [
    ("Лёгкое нависание верхнего века", "начальные возрастные изменения"),
    ("Опущение бровей и «усталый» взгляд", ""),
    ("Потеря упругости кожи вокруг глаз", ""),
    ("Нет готовности к операции", "или есть противопоказания к наркозу"),
], tl, 0.55, gap=0.4)}</div>'''
card_in(cid, tl)
body += caption(cid, words("При начальном | нависании века", hl={"нависании"}), tl, 1.7)
write_comp(cid, 5.23, body, tl)

# S3 — как проходит
cid = scene("s3", 5.81)
tl = TL()
body = section(cid, 3, "Как проходит", tl)
body += f'''<div id="s3-card" class="card"><div class="k">Процедура</div>{rows(cid, [
    ("Консультация и разметка", "врач оценивает кожу и подбирает схему"),
    ("Местная анестезия", "крем или инъекция"),
    ("Введение нитей канюлей", "через несколько микропроколов"),
    ("Готово за 30–60 минут", "без разрезов и швов"),
], tl, 0.55, gap=0.42, icon="num")}</div>'''
card_in(cid, tl)
body += caption(cid, words("30–60_минут | без разрезов", hl={"30–60_минут"}), tl, 1.9)
write_comp(cid, 5.81, body, tl)

# S4 — результат (шкала времени)
cid = scene("s4", 5.58)
tl = TL()
body = section(cid, 4, "Результат", tl)
steps = [
    ("Сразу", "лёгкий лифтинг века"),
    ("1–3 месяца", "растёт свой коллаген, эффект усиливается"),
    ("6–9 месяцев", "нити полностью рассасываются"),
    ("До 1–1,5 лет", "сохраняется результат"),
]
items = []
for i, (h, d) in enumerate(steps):
    items.append(f'''<div id="s4-r{i}" style="position:relative;padding:0 0 46px 96px">
<span id="s4-i{i}" style="position:absolute;left:14px;top:4px;width:40px;height:40px;border-radius:50%;
background:var(--color-accent);box-shadow:0 0 0 10px #F6E4DB"></span>
<div style="font-size:40px;font-weight:800;color:#2A1D1A">{h}</div>
<div style="font-size:30px;font-weight:500;color:#7A6158;margin-top:6px">{d}</div></div>''')
    tl.rise(f"#s4-r{i}", 0.6 + i * 0.45, y=20)
    tl.pop(f"#s4-i{i}", 0.6 + i * 0.45)
body += f'''<div id="s4-card" class="card"><div class="k">Как меняется эффект</div>
<div style="position:relative;margin-top:10px"><div id="s4-line" style="position:absolute;left:32px;top:20px;width:4px;height:560px;
background:#EAD3C8;transform-origin:top center"></div>{"".join(items)}</div>
<div style="font-size:28px;color:#A08479;margin-top:-6px">Сроки индивидуальны и зависят от кожи, возраста и вида нитей.</div></div>'''
card_in(cid, tl)
tl.add('tl.fromTo("#s4-line", {scaleY:0}, {scaleY:1, duration:1.6, ease:"power1.inOut"}, 0.6);')
body += caption(cid, words("Эффект | до 1,5_лет", hl={"1,5_лет"}), tl, 2.2)
write_comp(cid, 5.58, body, tl)

# S5 — восстановление
cid = scene("s5", 5.65)
tl = TL()
body = section(cid, 5, "Восстановление", tl)
body += f'''<div id="s5-card" class="card"><div class="k">Первые 2 недели</div>{rows(cid, [
    ("Отёк и синяки — 3–7 дней", "проходят самостоятельно"),
    ("Без сауны, бани и спортзала", ""),
    ("Без массажа лица и активной мимики", ""),
    ("Не спать лицом в подушку", ""),
], tl, 0.55, gap=0.4)}</div>'''
card_in(cid, tl)
body += caption(cid, words("Обычная жизнь | через неделю", hl={"неделю"}), tl, 1.8)
write_comp(cid, 5.65, body, tl)

# S6 — противопоказания
cid = scene("s6", 6.83)
tl = TL()
body = section(cid, 6, "Противопоказания", tl)
body += f'''<div id="s6-card" class="card"><div class="k">Процедура не проводится</div>{rows(cid, [
    ("Сильный избыток кожи и грыжи", "здесь поможет только хирургия"),
    ("Беременность и лактация", ""),
    ("Воспаления и инфекции в зоне", ""),
    ("Нарушения свёртываемости крови", ""),
    ("Онкология, аутоиммунные болезни", ""),
], tl, 0.5, gap=0.34, icon="cross")}</div>'''
card_in(cid, tl)
body += caption(cid, [("Подходит", ""), ("", "br"), ("не всем", "hl")], tl, 2.0)
write_comp(cid, 6.83, body, tl)

# S7 — сравнение с хирургией
cid = scene("s7", 6.41)
tl = TL()
body = section(cid, 7, "Нити или операция?", tl)
cmp_rows = [
    ("Разрезы", "нет", "да"),
    ("Наркоз", "не нужен", "часто"),
    ("Реабилитация", "3–7 дней", "2–3 недели"),
    ("Убирает грыжи", "нет", "да"),
    ("Эффект", "1–1,5 года", "5–10 лет"),
]
cells = []
for i, (a, b, c) in enumerate(cmp_rows):
    bg = "#FBF5F1" if i % 2 == 0 else "#FFFFFF"
    cells.append(f'''<div id="s7-r{i}" style="display:grid;grid-template-columns:1.25fr 1fr 1fr;align-items:center;background:{bg};
border-radius:18px;padding:24px 26px;font-size:31px">
<div style="font-weight:600;color:#7A6158">{a}</div><div style="font-weight:800;color:var(--color-accent)">{b}</div>
<div style="font-weight:800;color:#2A1D1A">{c}</div></div>''')
    tl.rise(f"#s7-r{i}", 0.6 + i * 0.3, y=20)
body += f'''<div id="s7-card" class="card">
<div style="display:grid;grid-template-columns:1.25fr 1fr 1fr;padding:0 26px 18px;font-size:28px;font-weight:700;
letter-spacing:0.1em;text-transform:uppercase;color:#A08479"><div></div><div>Нити</div><div>Хирургия</div></div>
{"".join(cells)}</div>'''
card_in(cid, tl)
body += caption(cid, [("Нити", ""), ("—", ""), ("мягкая", ""), ("", "br"), ("альтернатива", "hl")], tl, 2.2)
write_comp(cid, 6.41, body, tl)

# OUTRO
cid = scene("outro", 5.21)
tl = TL()
body = f'''<div id="outro-ill" style="position:absolute;left:160px;right:160px;top:330px;border-radius:40px;overflow:hidden;
box-shadow:0 30px 70px rgba(110,60,40,0.16)">{eye_svg("outro", before=False, w=760)}</div>
<div id="outro-k" style="position:absolute;left:0;right:0;top:880px;text-align:center;font-family:Inter;font-weight:700;
font-size:30px;letter-spacing:0.22em;color:var(--color-accent)">ГЛАВНОЕ</div>
<div id="outro-cap" style="position:absolute;left:70px;right:70px;top:950px;text-align:center;font-family:Montserrat;
font-weight:900;font-size:66px;line-height:1.18;text-transform:uppercase;color:var(--color-ink)">
<span id="outro-w0" style="display:inline-block">Сначала —</span><br>
<span id="outro-w1" style="display:inline-block;position:relative;padding:0 0.22em;color:#fff">
<span class="box" style="position:absolute;inset:0.04em 0 0.02em 0;background:var(--color-accent);border-radius:12px;transform-origin:left center"></span>
<span style="position:relative">консультация</span></span><br>
<span id="outro-w2" style="display:inline-block">врача</span></div>
<div id="outro-sub" class="sub" style="top:1290px">Метод подбирает косметолог или пластический хирург после осмотра</div>
<div id="outro-dis" style="position:absolute;left:90px;right:90px;top:1440px;text-align:center;font-family:Inter;font-size:28px;
line-height:1.4;color:#7A6158">Видео носит ознакомительный характер и не заменяет консультацию специалиста.
Имеются противопоказания.</div>'''
tl.add('tl.fromTo("#outro-ill", {opacity:0, scale:0.94}, {opacity:1, scale:1, duration:0.5, ease:"power3.out"}, 0);')
tl.rise("#outro-k", 0.3, y=16)
tl.rise("#outro-w0", 0.5)
tl.rise("#outro-w1", 0.75)
tl.add('tl.fromTo("#outro-w1 .box", {scaleX:0}, {scaleX:1, duration:0.25, ease:"power3.out"}, 0.75);')
tl.rise("#outro-w2", 1.0)
tl.rise("#outro-sub", 1.2, y=16)
tl.rise("#outro-dis", 1.4, y=10)
write_comp(cid, 5.21, body, tl)

# CHROME: progress bar over s1..s7
first = SCENES[1][1]
last_end = SCENES[-2][1] + SCENES[-2][2]
chrome_dur = round(last_end - first, 2)
tl = TL()
dots = []
for i, (sid, st, d) in enumerate(SCENES[1:-1]):
    dots.append(f'<span id="ch-d{i}" style="flex:1;height:8px;border-radius:4px;background:#EAD8CF;position:relative;overflow:hidden">'
                f'<span id="ch-f{i}" style="position:absolute;inset:0;background:var(--color-accent);transform-origin:left center;transform:scaleX(0)"></span></span>')
    tl.add(f'tl.fromTo("#ch-f{i}", {{scaleX:0}}, {{scaleX:1, duration:{d}, ease:"none"}}, {round(st - first, 2)});')
body = f'<div id="ch-bar" style="position:absolute;left:90px;right:90px;top:200px;display:flex;gap:12px">{"".join(dots)}</div>'
write_comp("chrome", chrome_dur, body, tl)

# ---------- index ----------
total = round(sum(d for _, _, d in SCENES), 2)
subs = "\n".join(
    f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" '
    f'data-duration="{d}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:2"></div>'
    for sid, st, d in SCENES
)
subs += '\n      <audio id="vo" src="assets/voiceover.mp3" data-start="0" data-duration="50.05" data-track-index="3" data-has-audio="true" data-volume="1"></audio>'
subs += (f'\n      <div id="chrome" data-composition-id="chrome" data-composition-src="compositions/chrome.html" data-start="{first}" '
         f'data-duration="{chrome_dur}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:3"></div>')
variables = json.dumps([
    {"id": "color-ground", "type": "color", "label": "Фон", "default": "#FBF3EE"},
    {"id": "color-ink", "type": "color", "label": "Текст", "default": "#2A1D1A"},
    {"id": "color-accent", "type": "color", "label": "Акцент", "default": "#A9573B"},
], ensure_ascii=False)
index = f"""<!doctype html>
<html lang="ru" data-composition-variables='{variables}'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
{FONTS}
      :root {{ --color-ground: #FBF3EE; --color-ink: #2A1D1A; --color-accent: #A9573B; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #F3E4DA; }}
      #root {{ width: 100%; height: 100%; position: relative; }}
      #bg {{ position: absolute; inset: 0; z-index: 0;
        background:
          radial-gradient(ellipse 800px 700px at 85% 10%, rgba(232,176,152,0.35), rgba(232,176,152,0) 70%),
          radial-gradient(ellipse 900px 800px at 10% 90%, rgba(214,160,140,0.28), rgba(214,160,140,0) 70%),
          linear-gradient(180deg, var(--color-ground), #F3E4DA); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
      <div id="bg" data-layout-ignore></div>
{subs}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
(ROOT / "index.html").write_text(index, encoding="utf-8")
(ROOT / "meta.json").write_text(json.dumps({"id": "bleph-video", "name": "bleph-video", "createdAt": "2026-12-01T00:00:00.000Z"}, indent=2))
print("total", total, SCENES)

import json
import math
import random
from pathlib import Path

import uharfbuzz as hb

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)
GALLOP = json.loads((HERE / "gallop.json").read_text())
FACE = hb.Face(hb.Blob.from_file_path(str(HERE / "archivo.ttf")))

THEMES = {
    "light": dict(bg="#F2EBDD", cell="#E9DFCB", text="#15110F", muted="#6E645A",
                  l=["#F5CDB9", "#F4A084", "#F36E4C", "#F2441D"]),
    "dark": dict(bg="#15110F", cell="#211B18", text="#F2EBDD", muted="#A89C8E",
                 l=["#4A1D12", "#8A2C16", "#C23A1A", "#F2441D"]),
}
C = 8
FRAME = 0.07


class Type:
    def __init__(self):
        self.defs = {}

    def font(self, wght, wdth):
        f = hb.Font(FACE)
        f.set_variations({"wght": wght, "wdth": wdth})
        return f

    def shape(self, text, size, wght, wdth):
        f = self.font(wght, wdth)
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(f, buf)
        s = size / FACE.upem
        x, out = 0, []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            key = f"{wght}{wdth}{info.codepoint}"
            if key not in self.defs:
                self.defs[key] = (f"g{len(self.defs)}", self.outline(f, info.codepoint))
            out.append((self.defs[key][0], (x + pos.x_offset) * s, bool(self.defs[key][1])))
            x += pos.x_advance
        return out, x * s

    def outline(self, f, gid):
        d = []
        n = lambda *v: " ".join(str(round(k)) for k in v)
        fn = hb.DrawFuncs()
        fn.set_move_to_func(lambda x, y, u: d.append("M" + n(x, -y)))
        fn.set_line_to_func(lambda x, y, u: d.append("L" + n(x, -y)))
        fn.set_quadratic_to_func(lambda a, b, x, y, u: d.append("Q" + n(a, -b, x, -y)))
        fn.set_cubic_to_func(lambda a, b, c, e, x, y, u: d.append("C" + n(a, -b, c, -e, x, -y)))
        fn.set_close_path_func(lambda u: d.append("Z"))
        f.draw_glyph(gid, fn)
        return "".join(d)

    def line(self, text, x, y, size, wght=500, wdth=100, cls="t", each=None):
        glyphs, w = self.shape(text, size, wght, wdth)
        s = size / FACE.upem
        body = "".join(
            f'<use href="#{i}" x="{gx / s:.0f}"{each(x + gx) if each else ""}/>'
            for i, gx, ink in glyphs if ink)
        return f'<g class="{cls}" transform="translate({x:g} {y:g}) scale({s:g})">{body}</g>'

    def width(self, text, size, wght=500, wdth=100):
        return self.shape(text, size, wght, wdth)[1]

    def wrap(self, words, size, width, wght=500, wdth=100, sep=" "):
        lines, cur = [], ""
        for w in words:
            t = cur + sep + w if cur else w
            if cur and self.width(t, size, wght, wdth) > width:
                lines.append(cur)
                cur = w
            else:
                cur = t
        return lines + [cur]

    def markup(self):
        return "<defs>" + "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.defs.values() if d) + "</defs>"


def runs(cells):
    levels = {}
    rows = {}
    for (x, y), l in cells.items():
        if l:
            rows.setdefault((y, l), []).append(x)
    for (y, l), xs in sorted(rows.items()):
        xs.sort()
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x != prev + 1 if x is not None else True:
                w = prev - start + 1
                levels.setdefault(l, []).append(f"M{start} {y}h{w}v1h-{w}z")
                start = x
            prev = x
    return "".join(f'<path class="l{l}" d="{"".join(p)}"/>' for l, p in sorted(levels.items()))


def film(frames, dur, name):
    n = len(frames)
    keys = set().union(*frames)
    still = {k: frames[0].get(k, 0) for k in keys if len({f.get(k, 0) for f in frames}) == 1}
    css = (f"@keyframes {name}{{0%{{visibility:visible}}{100 / n:.4f}%,to{{visibility:hidden}}}}"
           f".{name}{{visibility:hidden;animation:{name} {dur:g}s step-end infinite}}"
           f".{name}.z{{visibility:visible}}")
    body = runs(still)
    for i, f in enumerate(frames):
        moving = {k: v for k, v in f.items() if k not in still}
        z = " z" if i == n - 1 else ""
        body += f'<g class="{name}{z}" style="animation-delay:{-(n - i) * dur / n if i else 0:.3f}s">{runs(moving)}</g>'
    return css, body


def page(w, h, theme, css, under, over, type_, label):
    t = THEMES[theme]
    base = (f".b{{fill:{t['bg']}}}.t{{fill:{t['text']}}}.m{{fill:{t['muted']}}}.v{{fill:{t['l'][3]}}}"
            + "".join(f".l{i + 1}{{fill:{c}}}" for i, c in enumerate(t["l"])))
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f"<title>{label}</title><style>{base}{css}{still}</style>{type_.markup()}"
            f'<defs><pattern id="grid" width="{C}" height="{C}" patternUnits="userSpaceOnUse">'
            f'<path class="b" d="M0 0h{C}v.75h-{C}zM0 {C - .75}h{C}v.75h-{C}zM0 0h.75v{C}h-.75zM{C - .75} 0h.75v{C}h-.75z"/></pattern></defs>'
            f'<rect width="{w}" height="{h}" fill="{t["cell"]}"/>'
            f'<g transform="scale({C})">{under}</g><rect width="{w}" height="{h}" fill="url(#grid)"/>{over}</svg>')


def horse(size, ox, oy):
    out = []
    for f in GALLOP[size]:
        out.append({(x + ox, y + oy): int(c) for y, row in enumerate(f) for x, c in enumerate(row) if c != "0"})
    return out


def track(cols, top, rows, seed, length=144, step=4):
    r = random.Random(seed)
    cells = {}
    for y in range(rows):
        x = 0
        while x < length:
            gap = r.randint(1, 4 + y * 6)
            run = r.randint(3, 15)
            lvl = max(1, r.choice([3, 2, 2]) - y // 2)
            for k in range(x + gap, min(x + gap + run, length)):
                cells[(k, top + y)] = lvl
            x += gap + run
    n = length // step
    wide = dict(cells)
    reps = math.ceil(cols / length)
    for k in range(1, reps + 1):
        wide.update({(x + k * length, y): v for (x, y), v in cells.items()})
    css = (f"@keyframes road{{to{{transform:translateX(-{length}px)}}}}"
           f".road{{animation:road {n * FRAME:g}s steps({n}) infinite}}")
    return css, f'<g class="road">{runs(wide)}</g>'


def hero(theme, small):
    ty = Type()
    if small:
        w, h, size, ox, oy = 600, 720, "small", 9, 45
        name, x, y0, fs, lead, wash_to = ["Aarshdeep", "Singh", "Chadha"], 32, 122, 128, 104, 75
    else:
        w, h, size, ox, oy = 1200, 504, "large", 59, 4
        name, x, y0, fs, lead, wash_to = ["Aarshdeep", "Singh", "Chadha"], 40, 128, 124, 101, 150
    cols, ground = w // C, (h // C) - 7 + (1 if small else 0)
    oy = ground - len(GALLOP[size][0]) + 1
    frames = horse(size, ox, oy)
    css, body = film(frames, FRAME * 12, "g")
    travel, stride = ox + len(GALLOP[size][0][0]) + 8, 5
    n = math.ceil(travel / stride)
    enter = n * FRAME
    css += (f"@keyframes enter{{from{{transform:translateX(-{n * stride}px)}}}}"
            f".enter{{animation:enter {enter:.2f}s steps({n}) both}}")
    road_css, road = track(cols, ground, h // C - ground, 7)
    css += road_css

    r = random.Random(3)
    streaks = ""
    reach = 52 if not small else 40
    hh = len(GALLOP[size][0])
    for i in range(16):
        ln, row = r.randint(3, 12), oy + round(hh * (.28 + .66 * i / 16))
        dur = r.choice([12, 14, 18, 22]) * FRAME
        at = ox + r.randint(8, 22) if row < oy + hh * .55 else ox + r.randint(20, 40)
        streaks += (f'<path class="s l{r.choice([1, 2, 2])}" style="animation-duration:{dur:.2f}s;'
                    f'animation-delay:{enter + r.random() * 1.5:.2f}s" d="M{at} {row}h{ln}v1h-{ln}z"/>')
    css += (f"@keyframes s{{0%{{opacity:1;transform:none}}60%{{opacity:.7}}to{{opacity:0;transform:translateX(-{reach}px)}}}}"
            f".s{{opacity:0;animation:s 1s steps({reach // 2}) infinite}}")

    css += (f"@keyframes in{{0%{{opacity:0}}1%,45%{{opacity:1;fill:{THEMES[theme]['l'][3]}}}}}"
            ".n use{animation:in .7s both}@keyframes up{from{opacity:0}}.u{animation:up .5s both}")
    speed = stride * C / FRAME
    body_mid = (ox - n * stride) * C + len(GALLOP[size][0][0]) * C * .14

    def each(px):
        return f' style="animation-delay:{max(0, (px - body_mid) / speed):.2f}s"'

    over = ""
    for i, part in enumerate(name):
        over += ty.line(part, x, y0 + i * lead, fs, 900, 62, "t n", each)
    ly = y0 + (len(name) - 1) * lead + (52 if not small else 50)
    d = f"{enter:.2f}"
    fs2 = 25 if not small else 27
    over += f'<g class="u" style="animation-delay:{d}s">' + ty.line("Senior Full-Stack Software Engineer", x, ly, fs2, 650, 88, "t")
    if not small:
        over += ty.line("I build the systems behind the screen.", x, ly + 34, fs2, 450, 88, "m")
    over += "</g>"
    under = streaks + f'<g class="enter">{body}</g>' + road
    return page(w, h, theme, css, under, over, ty,
                "Aarshdeep Singh Chadha, Senior Full-Stack Software Engineer. A horse made of contribution squares gallops past and leaves the name behind it.")


def rect(c, x, y, w, h, l, fill=True):
    for i in range(x, x + w):
        for j in range(y, y + h):
            if fill or i in (x, x + w - 1) or j in (y, y + h - 1):
                c[(i, j)] = l


W, H = 72, 21


def breakpoint_(n=36):
    out = []
    top = [(13, 10), (22, 10), (22, 10), (31, 10), (35, 10), (35, 4), (40, 4)]
    for t in range(n):
        c = {}
        down = 20 <= t < 32
        hline = lambda a, b, y: rect(c, a, y, b - a, 1, 1)
        hline(12, 23, 10)
        hline(32, 36, 10)
        rect(c, 35, 4, 1, 13, 1)
        hline(35, 41, 4)
        hline(35, 41, 16)
        hline(50, 55, 4)
        hline(50, 55, 16)
        rect(c, 54, 4, 1, 13, 1)
        hline(54, 60, 10)
        for k in range(0, 60, 6):
            p = (k + t * 2) % 60
            low = (k // 6) % 2 or down
            path = ([(a, 10) for a in range(12, 23)] + [(a, 10) for a in range(32, 35)]
                    + [(35, y) for y in (range(10, 17) if low else range(10, 3, -1))]
                    + [(a, 16 if low else 4) for a in range(36, 41)]
                    + [(a, 16 if low else 4) for a in range(50, 54)]
                    + [(54, y) for y in (range(16, 9, -1) if low else range(4, 11))]
                    + [(a, 10) for a in range(55, 60)])
            if p < len(path):
                c[path[p]] = 4
        for x in (3, 23, 60):
            rect(c, x, 7, 9, 7, 2)
            rect(c, x + 1, 8, 7, 5, 1)
        rect(c, 24, 11, 7, 2, 2)
        rect(c, 61, 10, 7, 3, 2)
        load = min(5, t // 4)
        if down:
            if t % 4 < 2:
                rect(c, 41, 1, 9, 7, 4, False)
            for k in range(5):
                c[(43 + k, 2 + k)] = c[(47 - k, 2 + k)] = 4
        else:
            rect(c, 41, 1, 9, 7, 3 if load > 3 else 2)
            rect(c, 42, 2, 7, 5, 1)
            if load:
                rect(c, 42, 7 - load, 7, load, 4 if load > 3 else 3)
        other = 4 if down else 2
        rect(c, 41, 13, 9, 7, 2)
        rect(c, 42, 14, 7, 5, 1)
        rect(c, 42, 19 - other, 7, other, 3)
        out.append(c)
    return out, 4.3


def hue(n=24):
    out = []
    for t in range(n):
        p = 2 * math.pi * t / n
        c = {}
        for x in range(W):
            for y in range(H + 1):
                a, b = x // 2 * 2, y // 2 * 2
                v = math.sin(a * .13 + math.sin(b * .22 + p) * 1.3 - p) + .7 * math.sin(b * .3 + a * .06 + p)
                c[(x, y)] = max(0, min(4, round((v + 1.5) / 3 * 4)))
        out.append(c)
    return out, 3.6


def toolbox(n=36):
    out = []
    ease = lambda u: u * u * (3 - 2 * u)
    for t in range(n):
        u = ease(min(1, max(0, (t - 6) / 10))) if t < 30 else 1 - ease((t - 30) / 6)
        w, h = round(34 - 20 * u), round(19 - 8 * u)
        x, y = 21 - w // 2, 1 + (19 - h) // 2
        c = {}
        rect(c, x, y, w, h, 1)
        for i in range(w):
            peak = max(0, 1 - abs(i / w - .36) / .34) * .62
            peak = max(peak, max(0, 1 - abs(i / w - .74) / .26) * .42)
            for j in range(round(peak * h)):
                c[(x + i, y + h - 1 - j)] = 3 if i / w < .5 else 2
        s = max(2, round(h * .22))
        rect(c, x + round(w * .72), y + max(1, round(h * .14)), s, s, 4)
        for a, b, dx, dy in ((x - 1, y - 1, 1, 1), (x + w, y - 1, -1, 1), (x - 1, y + h, 1, -1), (x + w, y + h, -1, -1)):
            for k in range(3):
                c[(a + dx * k, b)] = c[(a, b + dy * k)] = 4
        for k, full in enumerate((26, 26, 26)):
            rect(c, 43, 4 + k * 5, full, 2, 1)
        rect(c, 43, 4, round(26 - 17 * u), 2, 4)
        rect(c, 43, 9, round(26 - 13 * u), 2, 3)
        rect(c, 43, 14, round(26 - 20 * u), 2, 2)
        out.append({k: v for k, v in c.items() if 0 <= k[1] <= H})
    return out, 4.4


def margin(n=40):
    lines = [(3, 24, 4, 2), (8, 47, 2, 1), (11, 52, 2, 1), (14, 39, 2, 1), (17, 45, 2, 1)]
    total = sum(l[1] for l in lines)
    out = []
    for t in range(n):
        c = {}
        rect(c, 9, 0, 1, H + 1, 3)
        left = min(total, round(total * t / (n - 9)))
        cur = (12, 3, 2)
        for y, ln, lvl, th in lines:
            k = min(left, ln)
            for i in range(k):
                if lvl == 4 or (i + y * 3) % 9:
                    rect(c, 12 + i, y, 1, th, lvl)
            if k:
                cur = (12 + k + 1, y - (lvl != 4), 2 if lvl == 4 else 3)
            left -= k
            if left <= 0:
                break
        if t < n - 9 or t % 4 < 2:
            rect(c, cur[0], cur[1], 1, cur[2], 4)
        out.append(c)
    return out, 5.2


def walls(n=24):
    out = []
    for t in range(n):
        c = {}
        def screen(x, y, w, h, cx, cy, k):
            rect(c, x - 1, y - 1, w + 2, h + 2, 2, False)
            for i in range(w):
                for j in range(h):
                    d = math.hypot(i - cx, j - cy)
                    band = (d - t * 12 / n) % 12
                    c[(x + i, y + j)] = 4 if d < k else (3 if band < 3 else 2 if band < 6 else 1 if band < 9 else 0)
        screen(9, 2, 34, 15, 17, 15, 4.6)
        rect(c, 5, 18, 42, 1, 3)
        screen(54, 2, 10, 17, 5, 13, 3.2)
        out.append(c)
    return out, 2.4


def rentbook(n=40):
    r = random.Random(11)
    cells = [(a, b) for b in range(3) for a in range(10)]
    order = cells[:]
    r.shuffle(order)
    order.sort(key=lambda p: p[0] // 4)
    late = order[-4]
    order.remove(late)
    out = []
    for t in range(n):
        c = {}
        paid = order[: round(len(order) * min(1, t / 26))]
        for a, b in cells:
            x, y = 6 + a * 6, 2 + b * 6
            if (a, b) == late and t > 27:
                if t > 35:
                    rect(c, x, y, 5, 5, 3)
                else:
                    rect(c, x, y, 5, 5, 4 if t // 2 % 2 else 1, False)
            else:
                rect(c, x, y, 5, 5, 3 if (a, b) in paid else 1, (a, b) in paid)
        out.append(c)
    return out, 5.6


TILES = [
    ("breakpoint", "Breakpoint", "Load a system until it breaks", breakpoint_),
    ("hue", "Hue", "Generative wallpaper studio, exports up to 5K", hue),
    ("toolbox", "Toolbox", "Photo and PDF tools, nothing uploaded", toolbox),
    ("margin", "Margin", "Offline notes, saved as plain Markdown", margin),
    ("walls", "Walls", "Free wallpapers for phone and laptop", walls),
    ("rentbook", "Rentbook", "Rent and tenant demo app with sample data", rentbook),
]


def tile(theme, title, line, scene):
    ty = Type()
    w, h, cut = W * C, 304, (H + 1) * C
    frames, dur = scene()
    css, body = film(frames, dur, "f")
    over = f'<rect class="b" y="{cut}" width="{w}" height="{h - cut}"/>'
    over += ty.line(title, 24, cut + 66, 68, 900, 62, "t")
    for i, l in enumerate(ty.wrap(line.split(), 28, w - 44, 500, 88)):
        over += ty.line(l, 24, cut + 106 + i * 34, 28, 500, 88, "m")
    return page(w, h, theme, css, body, over, ty, f"{title}: {line}")


STACK = [
    ("Client", ["Angular", "React", "Next.js", "Blazor", "TypeScript", "Tailwind CSS"]),
    ("Edge", ["Ocelot Gateway", "Cloudflare", "Stripe", "PayPal", "DocuSign"]),
    ("Services", ["C#", ".NET Core", "CQRS", "AWS Lambda", "Azure Functions", "Python"]),
    ("Messaging", ["Kafka", "RabbitMQ", "AWS SNS", "Service Bus", "WebSockets"]),
    ("Data", ["PostgreSQL", "MS SQL", "MongoDB", "Redis", "AWS S3", "Elasticsearch"]),
    ("Intelligence", ["TensorFlow", "Hugging Face", "LlamaIndex", "Prophet", "Power BI"]),
    ("Platform", ["AWS", "Azure", "Docker", "Git", "LaunchDarkly"]),
]


def stack(theme, small):
    ty = Type()
    t = THEMES[theme]
    w = 600 if small else 1200
    lane = 128 if small else 80
    h = lane * len(STACK) + (24 if small else 16)
    m, cols = (24, 69) if small else (40, 140)
    loop, each_, start = 10.0, 1.12, .3
    css, under, over = "", "", f'<rect class="b" width="{w}" height="{h}"/>'
    strips = ""
    steps = cols // 4 if not small else 23
    for i, (label, tools) in enumerate(STACK):
        y = i * lane + (lane - 24)
        a = (start + i * each_) / loop * 100
        b = a + each_ / loop * 100
        css += (f"@keyframes r{i}{{0%,{a:.2f}%{{transform:scaleX(0);animation-timing-function:steps({steps})}}"
                f"{b:.2f}%{{transform:none;fill:{t['l'][3]}}}{b + 5:.2f}%,90%{{transform:none;opacity:1;fill:{t['l'][1]}}}"
                f"95%,to{{transform:none;opacity:0;fill:{t['l'][1]}}}}}"
                f".r{i}{{animation:r{i} {loop:g}s infinite;transform-origin:{m}px 0}}"
                f"@keyframes n{i}{{0%,{a:.2f}%{{fill:{t['text']}}}{a + .1:.2f}%,{b:.2f}%{{fill:{t['l'][3]}}}{b + 5:.2f}%,to{{fill:{t['text']}}}}}"
                f".n{i}{{fill:{t['text']};animation:n{i} {loop:g}s infinite}}")
        rows = 2 * C
        strips += (f'<rect x="{m}" y="{y}" width="{cols * C}" height="{rows}" fill="{t["cell"]}"/>'
                   f'<rect class="r{i} l2" x="{m}" y="{y}" width="{cols * C}" height="{rows}"/>')
        if small:
            over += ty.line(label, m, y - 48, 44, 900, 62, f"n{i}")
            line = ty.wrap(tools, 25, w - 2 * m, 500, 84, "  ")[0]
            over += ty.line(line, m, y - 14, 25, 500, 84, "m")
        else:
            over += ty.line(label, m, y - 14, 42, 900, 62, f"n{i}")
            over += ty.line("    ".join(tools), 270, y - 15, 24, 500, 88, "m")
    svg = page(w, h, theme, css, "", over + f"{strips}@", ty,
               "One request moving through seven layers: " + ", ".join(l for l, _ in STACK))
    return svg.replace("@</svg>", f'<rect width="{w}" height="{h}" fill="url(#grid)" mask="url(#lanes)"/></svg>').replace(
        "</pattern></defs>",
        '</pattern><mask id="lanes">' + "".join(
            f'<rect x="{m}" y="{i * lane + lane - 24}" width="{cols * C}" height="16" fill="#fff"/>' for i in range(len(STACK)))
        + "</mask></defs>")


for theme in THEMES:
    (OUT / f"hero-{theme}.svg").write_text(hero(theme, False))
    (OUT / f"hero-small-{theme}.svg").write_text(hero(theme, True))
    (OUT / f"stack-{theme}.svg").write_text(stack(theme, False))
    (OUT / f"stack-small-{theme}.svg").write_text(stack(theme, True))
    for slug, title, line, scene in TILES:
        (OUT / f"{slug}-{theme}.svg").write_text(tile(theme, title, line, scene))

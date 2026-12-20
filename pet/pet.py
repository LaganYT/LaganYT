#!/usr/bin/env python3
"""The tiny pixel Fuzzy Bee at the top of github.com/LaganYT.

Reads my public GitHub contribution graph and draws two pure-CSS animated SVGs,
pet-light.svg and pet-dark.svg. The README picks whichever matches your GitHub theme.

The Fuzzy Bee naps with just its fluffy crown peeking up until a golden honey commit
drops in. It pops up, flutters its wings, gulps the next commit, and speaks word by
word in a pixel speech bubble: "hi, i'm logan / full stack dev / + fuzzy macro".
Its glasses drop on, it hops happily, blinks while you read, then settles back down
for a nap.

No JavaScript: fonts and pixel sprites are inlined directly into the SVGs, and the
story loops every 12 seconds. Reduced motion shows the finished picture with glasses
on and speech bubble visible. A GitHub Action runs this every six hours and commits
when the numbers change. Standard library only.
"""
import base64
import datetime as dt
import json
import os
import re
import urllib.request

USER = "LaganYT"
JOINED = dt.date(2021, 11, 30)
HERE = os.path.dirname(os.path.abspath(__file__))

# Forest green + honey amber palette matching loganlatham.me
SKY = "#122B1E"
DOT = "#1E3F2D"
CLOUD = "#1D402E"
GRASS = "#1A3E2A"
BLADE = "#2E6A44"
BLADE_HI = "#448F5D"

HONEY = "#F4B63A"
HONEY_HI = "#FFE599"
HONEY_DK = "#D67D10"
WHITE = "#FFFFFF"
BUB_BG = "#F7FAF7"
BUB_INK = "#102418"
BUB_SHADE = "#07130C"
BUB_HI = "#1B7D44"

THEMES = {
    "light": {
        "card": "#F3F8F4",
        "edge": "#CFE0D4",
        "accent": "#1B7D44",
        "text": "#0D1D14",
        "soft": "#536B5C",
        "empty": "#B5CEBD",
        "bezel": "#0D1D14",
    },
    "dark": {
        "card": "#0D1611",
        "edge": "#27402F",
        "accent": "#5BE38A",
        "text": "#E6F2E9",
        "soft": "#8EA597",
        "empty": "#27402F",
        "bezel": "#355640",
    },
}


# ------------------------------------------------------------------ data
def from_api(token):
    """Inside GitHub Actions: GraphQL API."""
    query = (
        "query($login:String!){user(login:$login){contributionsCollection{"
        "contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    )
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
        headers={
            "Authorization": f"bearer {token}",
            "User-Agent": "fuzzy-bee-pet/1.0",
        },
    )
    weeks = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"][
        "contributionsCollection"
    ]["contributionCalendar"]["weeks"]
    return {
        d["date"]: d["contributionCount"]
        for w in weeks
        for d in w["contributionDays"]
    }


def from_page():
    """Anywhere else: public contribution calendar HTML."""
    req = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions",
        headers={"User-Agent": "fuzzy-bee-pet/1.0"},
    )
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    ids = {
        i: d
        for d, i in re.findall(
            r'data-date="(\d{4}-\d\d-\d\d)" id="(contribution-day-component-[\d-]+)"',
            html,
        )
    }
    days = {}
    for i, text in re.findall(
        r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>',
        html,
    ):
        if i in ids:
            m = re.match(r"\s*(\d[\d,]*)", text)
            days[ids[i]] = int(m.group(1).replace(",", "")) if m else 0
    return days


def calendar():
    token = os.environ.get("GITHUB_TOKEN")
    days = from_api(token) if token else from_page()
    if len(days) < 300:
        raise SystemExit(
            f"read only {len(days)} days from the contribution graph, keeping last pet"
        )
    return sorted(days.items())


def stats(cal):
    today = dt.date.fromisoformat(cal[-1][0])
    streak = 0
    for k, (_, c) in enumerate(reversed(cal)):
        if c:
            streak += 1
        elif k:
            break
    return {
        "week": sum(c for _, c in cal[-7:]),
        "streak": streak,
        "age": (today - JOINED).days,
    }


def plural(n, word):
    return f"{n:,} {word}" + ("" if n == 1 else "s")


# ------------------------------------------------------------------ art & fonts
ART = os.path.join(HERE, "art")
with open(os.path.join(ART, "geometry.json"), encoding="utf-8") as _f:
    GEO = json.load(_f)


def inline(name, kind):
    with open(os.path.join(HERE, name), "rb") as f:
        return f"data:{kind};base64," + base64.b64encode(f.read()).decode()


# 9-row pixel font (2 ascender, 5 x-height, 2 descender)
GLYPHS = {
    "a": ["....", "....", ".##.", "...#", ".###", "#..#", ".###", "....", "...."],
    "c": ["....", "....", ".###", "#...", "#...", "#...", ".###", "....", "...."],
    "d": ["...#", "...#", ".###", "#..#", "#..#", "#..#", ".###", "....", "...."],
    "e": ["....", "....", ".##.", "#..#", "####", "#...", ".###", "....", "...."],
    "f": [".##", "#..", "###", "#..", "#..", "#..", "#..", "...", "..."],
    "g": ["....", "....", ".###", "#..#", "#..#", "#..#", ".###", "...#", ".##."],
    "h": ["#...", "#...", "###.", "#..#", "#..#", "#..#", "#..#", "....", "...."],
    "i": ["#", ".", "#", "#", "#", "#", "#", ".", "."],
    "k": ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#", "....", "...."],
    "l": ["#.", "#.", "#.", "#.", "#.", "#.", ".#", "..", ".."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#", ".....", "....."],
    "n": ["....", "....", "###.", "#..#", "#..#", "#..#", "#..#", "....", "...."],
    "o": ["....", "....", ".##.", "#..#", "#..#", "#..#", ".##.", "....", "...."],
    "r": ["....", "....", "#.##", "##..", "#...", "#...", "#...", "....", "...."],
    "s": ["....", "....", ".###", "#...", ".##.", "...#", "###.", "....", "...."],
    "t": ["...", ".#.", "###", ".#.", ".#.", ".#.", ".##", "...", "..."],
    "u": ["....", "....", "#..#", "#..#", "#..#", "#..#", ".###", "....", "...."],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#..", ".....", "....."],
    "y": ["....", "....", "#..#", "#..#", "#..#", "#..#", ".###", "...#", "###."],
    "z": ["....", "....", "####", "...#", "..#.", ".#..", "####", "....", "...."],
    "+": [".....", ".....", "..#..", "..#..", "#####", "..#..", "..#..", ".....", "....."],
    "1": [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###", "...", "..."],
    ",": [".", ".", ".", ".", ".", ".", "#", "#", "."],
    "'": ["#", "#", ".", ".", ".", ".", ".", ".", "."],
}

U, SPACE, PITCH = 3, 3, 11
CLOUDS = ["...##...", ".#####..", "########"]


def wordw(w):
    return sum(len(GLYPHS[c][0]) for c in w) + len(w) - 1


def pixword(w, x0, y0, u=U):
    out, col = [], 0
    for ch in w:
        gl = GLYPHS[ch]
        gw = len(gl[0])
        for r, row in enumerate(gl):
            c = 0
            while c < gw:
                if row[c] != "#":
                    c += 1
                    continue
                s = c
                while c < gw and row[c] == "#":
                    c += 1
                out.append(
                    f'<rect x="{x0 + (col + s) * u}" y="{y0 + r * u}" '
                    f'width="{(c - s) * u}" height="{u}"/>'
                )
        col += gw + 1
    return "".join(out)


def bubble(fw, fh, tail=4):
    L = tail + 1
    fill = {(c, r) for r in range(1, fh + 1) for c in range(L, L + fw)}
    fill -= {(L, 1), (L + fw - 1, 1), (L, fh), (L + fw - 1, fh)}
    rt = fh - 5
    for i in range(tail):
        fill |= {(c, rt + i) for c in range(L - 1 - i, L)}
    edge = {
        (c + dc, r + dr)
        for (c, r) in fill
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
    } - fill
    return fill, edge, L, rt + tail - 1


def rects(cellset, x0, y0, col=None, u=U):
    rows = {}
    for (c, r) in cellset:
        rows.setdefault(r, []).append(c)
    fill = f' fill="{col}"' if col else ""
    out = []
    for r, cs in sorted(rows.items()):
        cs.sort()
        s = prev = cs[0]
        for c in cs[1:] + [None]:
            if c is not None and c == prev + 1:
                prev = c
                continue
            out.append(
                f'<rect x="{x0 + s * u}" y="{y0 + r * u}" '
                f'width="{(prev - s + 1) * u}" height="{u}"{fill}/>'
            )
            if c is not None:
                s = prev = c
    return "".join(out)


FONTS = (
    "@font-face{font-family:GM;src:url(%s) format('woff2');font-weight:100 900}"
    "@font-face{font-family:GS;src:url(%s) format('woff2');font-weight:100 900}"
    % (
        inline("fonts/GeistMono-var.woff2", "font/woff2"),
        inline("fonts/Geist-var.woff2", "font/woff2"),
    )
)

SPRITE_KEYS = (
    "wings_up",
    "wings_dn",
    "body",
    "flowers",
    "talk",
    "lenses",
    "eyes",
    "happy",
    "blink",
    "glasses",
)
IMG = {n: inline(f"art/{n}.png", "image/png") for n in SPRITE_KEYS}

CYCLE = 12.0

CSS = """
.lbl{font:600 11px GM,ui-monospace,Menlo,monospace;letter-spacing:.14em;fill:@ACCENT}
.k{font:500 10.5px GM,ui-monospace,Menlo,monospace;letter-spacing:.1em;fill:@ACCENT}
.v{font:400 13px GM,ui-monospace,Menlo,monospace;fill:@TEXT}
.cap{font:400 14px GS,system-ui,-apple-system,sans-serif;fill:@SOFT}
@keyframes hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-@PIXpx)}}
.hv{animation:hover 1.5s steps(1,end) infinite}
@keyframes flbob{0%,100%{transform:translateY(0)}50%{transform:translateY(-@HALFpx)}}
.fb{animation:flbob 1.8s steps(1,end) infinite}
@keyframes flapup{0%,49.9%{opacity:1}50%,100%{opacity:0}}
@keyframes flapdn{0%,49.9%{opacity:0}50%,100%{opacity:1}}
.wu{animation:flapup .22s step-end infinite}
.wd{animation:flapdn .22s step-end infinite}
.z{opacity:0;animation:z 1.5s ease-out infinite}
@keyframes z{0%{opacity:0;transform:translate(0,0)}25%{opacity:1}100%{opacity:0;transform:translate(12px,-30px)}}
@keyframes drift{from{transform:translateX(-12px)}to{transform:translateX(12px)}}
.cl{animation:drift 6.5s ease-in-out infinite alternate}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

POP = "animation-timing-function:cubic-bezier(.3,1.5,.5,1)"
SPRING = "animation-timing-function:cubic-bezier(.3,1.6,.5,1)"
BOUNCE = "animation-timing-function:cubic-bezier(.3,0,.4,1)"
SWAY = "animation-timing-function:cubic-bezier(.45,0,.55,1)"
FALL = "animation-timing-function:cubic-bezier(.5,0,.9,.6)"
DUCK = "animation-timing-function:cubic-bezier(.5,0,.85,.4)"
OUT = "animation-timing-function:ease-out"
AWAY = "animation-timing-function:cubic-bezier(.55,0,1,.45)"


def draw(theme, st):
    W, H = 830, 330
    sx, sy, sw, sh = 28, 54, 470, 250
    ground = sy + sh
    g = GEO
    P = g["pix"]
    # Standing/hovering position: bottom fuzzy tufts float slightly above the meadow strip
    hx, hy = sx + 8, ground - g["stand_h"] - 14
    mouth = (hx + g["mouth"][0], hy + g["mouth"][1])
    crown = hx + g["top"][0]
    pivot = f"transform-origin:{crown:g}px {hy + g['stand_h']}px"
    # Napping: slide down so the top fuzzy crown, spikes, and blossoms peek over the grass
    DOWN = 136

    T_WAKE, T_BUB, T_GLASS, T_HOP, T_OUT, T_SLEEP = 1.4, 2.35, 4.15, 6.6, 10.9, 11.3
    T_DOWN = T_SLEEP + 0.45
    FALLS = [(0.85, -34), (1.55, 42)]
    LINES = [
        [("hi,", 2.55, 1), ("i'm", 2.9, 1), ("logan", 3.25, 2)],
        [("full", 4.7, 1), ("stack", 5.02, 1), ("dev", 5.34, 1)],
        [("+", 5.7, 1), ("fuzzy", 6.02, 2), ("macro", 6.38, 2)],
    ]
    asleep, awake = [(0, T_WAKE), (T_SLEEP, CYCLE)], [(T_WAKE, T_SLEEP)]
    chatter = [(1.8, 2.04)] + [
        (t + 0.04 + j * 0.12, t + 0.04 + j * 0.12 + 0.085)
        for line in LINES
        for _, t, n in line
        for j in range(n)
    ]
    blinks = [(0, 1.62), (4.0, 4.12), (8.4, 8.52), (9.9, 10.02), (11.2, CYCLE)]
    happy = [(2.06, 2.5), (3.25, 3.75), (T_HOP, T_HOP + 0.72)]

    kf = {}

    def track(*stops):
        body = "".join(f"{t / CYCLE * 100:.3f}%{{{css}}}" for t, css in stops)
        return f"animation:{kf.setdefault(body, f'k{len(kf)}')} {CYCLE:g}s linear infinite"

    def shown(*spans):
        cuts = {0: 0}
        for a, b_ in spans:
            cuts[a] = 1
            if b_ < CYCLE:
                cuts[b_] = 0
        pts = sorted(cuts.items())
        pts.append((CYCLE, pts[-1][1]))
        return track(
            *[(t, f"opacity:{v};animation-timing-function:step-end") for t, v in pts]
        )

    def between(spans):
        out, t = [], 0
        for a, b_ in sorted(spans):
            if a > t:
                out.append((t, a))
            t = max(t, b_)
        return out + ([(t, CYCLE)] if t < CYCLE else [])

    def ty(px, ease=""):
        return f"transform:translateY({px}px)" + (f";{ease}" if ease else "")

    def rot(deg, ease=""):
        return f"transform:rotate({deg}deg)" + (f";{ease}" if ease else "")

    def img(key, style="", cls=""):
        x, y, w_, h_ = g[key] if len(g[key]) == 4 else (0, 0, *g[key])
        c_attr = f' class="{cls}"' if cls else ""
        s_attr = f' style="image-rendering:pixelated;{style}"' if style else ' style="image-rendering:pixelated"'
        return (
            f'<image xlink:href="{IMG[key]}" x="{hx + x:g}" y="{hy + y:g}" '
            f'width="{w_:g}" height="{h_:g}"{c_attr}{s_attr}/>'
        )

    css = CSS
    for k in ("accent", "text", "soft"):
        css = css.replace("@" + k.upper(), theme[k])
    css = css.replace("@PIX", str(P)).replace("@HALF", str(P // 2)).replace("\n", "")

    notch = 6
    frame = (
        f"M{sx + notch} {sy}H{sx + sw - notch}V{sy + notch}H{sx + sw}"
        f"V{sy + sh - notch}H{sx + sw - notch}V{sy + sh}H{sx + notch}"
        f"V{sy + sh - notch}H{sx}V{sy + notch}H{sx + notch}Z"
    )
    b = [
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{theme["card"]}" stroke="{theme["edge"]}"/>',
        '<text class="lbl" x="28" y="38">FUZZY BEE</text>',
        f'<defs><pattern id="sd" width="16" height="16" patternUnits="userSpaceOnUse" x="{sx + 7}" y="{sy + 7}">'
        f'<rect width="2" height="2" fill="{DOT}"/></pattern>'
        f'<clipPath id="scr"><path d="{frame}"/></clipPath></defs>',
        f'<path d="{frame}" fill="{SKY}"/>',
        f'<g clip-path="url(#scr)"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#sd)"/>',
    ]

    # Drifting sage clouds
    cloud = {
        (i, j)
        for j, row in enumerate(CLOUDS)
        for i, ch in enumerate(row)
        if ch == "#"
    }
    for cx, cy, dl in [(sx + 20, sy + 14, 0), (sx + 332, sy + 10, -3.2)]:
        b.append(
            f'<g class="cl" style="animation-delay:{dl}s" shape-rendering="crispEdges">'
            f"{rects(cloud, cx, cy, CLOUD, 6)}</g>"
        )

    # Tiny distant star / pollen specks in the night meadow sky
    for px, py, col in [
        (sx + 168, sy + 28, "#2C593F"),
        (sx + 216, sy + 52, "#F4B63A"),
        (sx + 292, sy + 22, "#2C593F"),
        (sx + 432, sy + 36, "#3D7353"),
        (sx + 64, sy + 64, "#F4B63A"),
        (sx + 452, sy + 188, "#2C593F"),
    ]:
        b.append(
            f'<rect x="{px}" y="{py}" width="3" height="3" fill="{col}" opacity=".65" shape-rendering="crispEdges"/>'
        )

    # Subtle grassy pixel horizon behind the bee (clean, low profile)
    b.append(
        f'<g shape-rendering="crispEdges">'
        f'<rect x="{sx}" y="{ground - 12}" width="{sw}" height="12" fill="{GRASS}"/>'
        f'<rect x="{sx}" y="{ground - 15}" width="{sw}" height="3" fill="{BLADE}"/>'
        f'<rect x="{sx + 24}" y="{ground - 18}" width="3" height="3" fill="{BLADE_HI}"/>'
        f'<rect x="{sx + 30}" y="{ground - 18}" width="3" height="3" fill="{BLADE}"/>'
        f'<rect x="{sx + 258}" y="{ground - 18}" width="3" height="3" fill="{BLADE}"/>'
        f'<rect x="{sx + 312}" y="{ground - 18}" width="3" height="3" fill="{BLADE_HI}"/>'
        f'<rect x="{sx + 394}" y="{ground - 18}" width="3" height="3" fill="{BLADE}"/>'
        f'<rect x="{sx + 412}" y="{ground - 18}" width="3" height="3" fill="{BLADE_HI}"/>'
        f'<rect x="{sx + 340}" y="{ground - 16}" width="3" height="3" fill="{HONEY}" opacity=".85"/>'
        f'<rect x="{sx + 286}" y="{ground - 11}" width="3" height="3" fill="{WHITE}" opacity=".45"/>'
        f'<rect x="{sx + 436}" y="{ground - 10}" width="3" height="3" fill="{HONEY}" opacity=".65"/>'
        f"</g>"
    )

    # Falling golden honey commit tiles
    def commit(t, dx, x, y):
        fall = track(
            (0, f"opacity:0;transform:translate({dx}px,-155px)"),
            (t, f"opacity:0;transform:translate({dx}px,-155px);{FALL}"),
            (t + 0.033, f"opacity:1;{FALL}"),
            (t + 0.4675, f"opacity:1;transform:translate(0,0);{FALL}"),
            (t + 0.55, "opacity:0;transform:translate(0,4px)"),
            (CYCLE, "opacity:0;transform:translate(0,4px)"),
        )
        return (
            f'<g style="opacity:0;{fall}" shape-rendering="crispEdges">'
            f'<rect x="{round(x - 7)}" y="{round(y - 14)}" width="14" height="14" fill="{HONEY}"/>'
            f'<rect x="{round(x - 7)}" y="{round(y - 14)}" width="14" height="2" fill="{HONEY_HI}"/>'
            f'<rect x="{round(x - 3)}" y="{round(y - 8)}" width="6" height="2" fill="{HONEY_DK}"/>'
            f"</g>"
        )

    def plus(t, x, y):
        s = t + 0.47
        rise = track(
            (0, "opacity:0;transform:translateY(4px)"),
            (s, f"opacity:0;transform:translateY(4px);{OUT}"),
            (s + 0.18, f"opacity:1;{OUT}"),
            (s + 0.9, "opacity:0;transform:translateY(-22px)"),
            (CYCLE, "opacity:0;transform:translateY(-22px)"),
        )
        return (
            f'<g fill="{HONEY_HI}" shape-rendering="crispEdges" style="opacity:0;{rise}">'
            f'{pixword("+1", round(x), round(y) - 14, 2)}</g>'
        )

    # Pixel z's while napping (resting opacity:0 so reduced-motion sees awake bee)
    zx, zy = round(crown + 28), ground - 54
    zs = "".join(
        f'<g class="z" style="animation-delay:{k * 0.5:.1f}s" fill="{WHITE}" shape-rendering="crispEdges">'
        f'{pixword("z", zx + k * 3, zy - k * 4, 2)}</g>'
        for k in range(3)
    )
    b.append(
        f'<g style="opacity:0;{shown((0, T_WAKE - 0.3), (T_DOWN, CYCLE))}">{zs}</g>'
    )

    def bumps(*ts):
        return [
            s
            for t in ts
            for s in ((t, ty(0, BOUNCE)), (t + 0.1, ty(-P, BOUNCE)), (t + 0.22, ty(0)))
        ]

    # Resting state (reduced-motion) has bee standing/hovering, glasses on, eyes open!
    moves = track(
        (0, ty(DOWN)),
        (T_WAKE, ty(DOWN, POP)),
        (T_WAKE + 0.5, ty(0)),
        (2.02, ty(0, BOUNCE)),
        (2.14, ty(-2 * P, BOUNCE)),
        (2.32, ty(0)),
        *bumps(2.55, 2.9, 3.25),
        (T_GLASS + 0.42, ty(0, BOUNCE)),
        (T_GLASS + 0.52, ty(P, BOUNCE)),
        (T_GLASS + 0.72, ty(0)),
        *bumps(5.02, 5.34, 5.7, 6.02, 6.38),
        (T_HOP, ty(0, BOUNCE)),
        (T_HOP + 0.24, ty(-5 * P, BOUNCE)),
        (T_HOP + 0.6, ty(0, BOUNCE)),
        (T_HOP + 0.74, ty(-2 * P, BOUNCE)),
        (T_HOP + 0.95, ty(0)),
        (T_SLEEP, ty(0, DUCK)),
        (T_DOWN, ty(DOWN)),
        (CYCLE, ty(DOWN)),
    )
    sway = track(
        (0, rot(0)),
        (2.45, rot(0, SWAY)),
        (2.74, rot(-3, SWAY)),
        (3.03, rot(3, SWAY)),
        (3.32, rot(-3, SWAY)),
        (3.61, rot(3, SWAY)),
        (3.9, rot(0)),
        (7.8, rot(0, SWAY)),
        (8.5, rot(-2, SWAY)),
        (9.2, rot(2, SWAY)),
        (9.9, rot(-2, SWAY)),
        (10.6, rot(0)),
        (CYCLE, rot(0)),
    )
    drop = track(
        (0, "opacity:0;" + ty(-80)),
        (T_GLASS, "opacity:0;" + ty(-80)),
        (T_GLASS + 0.001, "opacity:1;" + ty(-80, POP)),
        (T_GLASS + 0.45, "opacity:1;" + ty(0)),
        (T_DOWN, "opacity:1;" + ty(0)),
        (T_DOWN + 0.001, "opacity:0;" + ty(-80)),
        (CYCLE, "opacity:0;" + ty(-80)),
    )

    # Wings flutter when awake, rest on wings_up under reduced motion
    b.append(
        f'<g style="{moves}"><g style="{pivot};{sway}"><g class="hv">'
        + img("wings_up", cls="wu")
        + img("wings_dn", "opacity:0", cls="wd")
        + img("body")
        + f'<g class="fb">{img("flowers")}</g>'
        + img("talk", "opacity:0;" + shown(*chatter))
        + f'<g style="{drop}">{img("lenses")}</g>'
        + img("eyes", shown(*between(blinks + happy)))
        + img("happy", "opacity:0;" + shown(*happy))
        + img("blink", "opacity:0;" + shown(*blinks))
        + f'<g style="{drop}">{img("glasses")}</g>'
        + "</g></g></g>"
    )

    # First commit drops beside the bee to wake it; second lands straight in its mouth
    t1, dx1 = FALLS[0]
    t2, dx2 = FALLS[1]
    b.append(commit(t1, dx1, crown + 128, ground - 10))
    b.append(commit(t2, dx2, mouth[0], mouth[1]))
    b.append(plus(t1, crown + 138, ground - 30))
    b.append(plus(t2, mouth[0] + 40, mouth[1] - 12))

    # Crisp foreground grass lip right over bottom-most frame edge when napping
    b.append(
        f'<rect x="{sx}" y="{ground - 4}" width="{sw}" height="4" fill="#133020" shape-rendering="crispEdges"/>'
    )
    b.append("</g>")

    # Speech bubble (word-by-word pop, resting visible for reduced motion)
    widths = [
        sum(wordw(w) for w, _, _ in line) + SPACE * (len(line) - 1) for line in LINES
    ]
    padx, padt, padb = 4, 4, 2
    fw, fh = max(widths) + 2 * padx, padt + PITCH * (len(LINES) - 1) + 9 + padb
    fill, edge, L, tip_row = bubble(fw, fh)
    bw = (L + fw + 1) * U
    bx, by = sx + sw - 10 - bw, sy + 30
    wx, wy = bx + (L + padx) * U, by + (1 + padt) * U
    words = []
    for k, line in enumerate(LINES):
        col = 0
        for w, t, _ in line:
            pop = track(
                (0, "opacity:0;transform:translateY(6px)"),
                (t, f"opacity:0;transform:translateY(6px);{SPRING}"),
                (t + 0.24, "opacity:1;transform:translateY(0)"),
                (CYCLE, "opacity:1;transform:translateY(0)"),
            )
            wcol = BUB_HI if w == "logan" else BUB_INK
            words.append(
                f'<g fill="{wcol}" style="{pop}">'
                f"{pixword(w, wx + col * U, wy + k * PITCH * U)}</g>"
            )
            col += wordw(w) + SPACE
    bub = track(
        (0, "opacity:0;transform:scale(.25)"),
        (T_BUB, f"opacity:0;transform:scale(.25);{POP}"),
        (T_BUB + 0.36, "opacity:1;transform:scale(1)"),
        (T_OUT, f"opacity:1;transform:scale(1);{AWAY}"),
        (T_OUT + 0.22, "opacity:0;transform:scale(.25)"),
        (CYCLE, "opacity:0;transform:scale(.25)"),
    )
    b.append(
        f'<g style="transform-origin:{bx + 2 * U}px {by + tip_row * U}px;{bub}" shape-rendering="crispEdges">'
        f'<g fill="{BUB_SHADE}" fill-opacity=".45">{rects(fill | edge, bx, by + U)}</g>'
        f'{rects(fill, bx, by, BUB_BG)}{rects(edge, bx, by, BUB_INK)}{"".join(words)}</g>'
    )
    b.append(
        f'<path d="{frame}" fill="none" stroke="{theme["bezel"]}" stroke-width="3" shape-rendering="crispEdges"/>'
    )

    # Status panel
    rx, vx = sx + sw + 28, sx + sw + 28 + 108
    rows = [
        ("MOOD", None),
        ("FED THIS WEEK", plural(st["week"], "contribution")),
        ("STREAK", plural(st["streak"], "day")),
        ("AGE", plural(st["age"], "day")),
    ]
    for j, (k, v) in enumerate(rows):
        y = 92 + j * 28
        b.append(f'<text class="k" x="{rx}" y="{y}">{k}</text>')
        if v:
            b.append(f'<text class="v" x="{vx}" y="{y}">{v}</text>')
    b.append(
        f'<text class="v" x="{vx}" y="92" style="opacity:0;{shown(*asleep)}">sleepy</text>'
    )
    b.append(
        f'<text class="v" x="{vx}" y="92" style="{shown(*awake)}">happy</text>'
    )
    ly_ = 92 + 4 * 28
    b.append(f'<text class="k" x="{rx}" y="{ly_}">LOVE</text>')
    fills = {7: FALLS[0][0] + 0.47, 8: FALLS[1][0] + 0.47, 9: T_HOP + 0.25}
    for s in range(10):
        x = vx + s * 16
        b.append(
            f'<rect x="{x + 0.5}" y="{ly_ - 9.5}" width="11" height="11" fill="none" stroke="{theme["empty"]}"/>'
        )
        anim = f' style="{shown((fills[s], T_SLEEP))}"' if s in fills else ""
        b.append(
            f'<rect{anim} x="{x}" y="{ly_ - 10}" width="12" height="12" fill="{theme["accent"]}"/>'
        )
    b.append(
        f'<text class="cap" x="{rx}" y="{sy + sh - 34}">turns commits into honey</text>'
    )
    b.append(
        f'<text class="cap" x="{rx}" y="{sy + sh - 12}">no commits, it naps</text>'
    )

    title = (
        f"a tiny pixel fuzzy bee pops up when a golden honey commit drops in, flutters its wings "
        f"and says hi, i'm logan, full stack dev + fuzzy macro, then puts on its glasses. "
        f"it ate {plural(st['week'], 'contribution')} this week and is on a {st['streak']} day streak"
    )
    keyframes = "".join(f"@keyframes {name}{{{body}}}" for body, name in kf.items())
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">'
        f"<title>{title}</title><style>{FONTS}{css}{keyframes}</style>{''.join(b)}</svg>"
    )


if __name__ == "__main__":
    st = stats(calendar())
    for name, theme in THEMES.items():
        with open(os.path.join(HERE, f"pet-{name}.svg"), "w", encoding="utf-8") as f:
            f.write(draw(theme, st))
    print(f"this week {st['week']}, streak {st['streak']}, age {st['age']} days")

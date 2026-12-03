#!/usr/bin/env python3
"""ダークモード用の夜景 *-night.svg を，昼の mont.svg / venice.svg / chambord.svg から作る。
建物を暗い色にし，窓の明かりをともす（7割ほど，黄色く滲ませる）。空に星を瞬かせ，
モンサンミッシェルの太陽は三日月に替えて水面に月明かりの筋を引く。
昼の SVG を作り直したら，このスクリプトも実行する。"""
import random
import re
from pathlib import Path

HERE = Path(__file__).parent
LIT, UNLIT, MOON = "#ffd27a", "#2a2927", "#ece6cf"
# 昼の色 → 夜の色（建物を暗く沈める）
COLORS = {"#6f6c66": "#4d4b47", "#33312d": "#262523", "#b2afa7": "#77746d", "#a5a29a": "#6a6862",
          "#3f3d39": "#2c2b28", "#65625d": "#46443f", "#857f77": "#5a5751"}
EXTRA_STYLE = ".tw{animation:tw 3.8s ease-in-out infinite}@keyframes tw{50%{opacity:.25}}\n"
DEFS = ('<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>\n')


def split_lights(d, rnd):
    """窓のパス（M…z の並び）を点灯と消灯に分ける。"""
    parts = re.findall(r'M[^M]*', d)
    lit = [p for p in parts if rnd.random() < .72]
    off = [p for p in parts if p not in lit]
    return "".join(lit), "".join(off)


def light_path(m, rnd):
    lit, off = split_lights(m.group(1), rnd)
    out = f'<path fill="{LIT}" filter="url(#glow)" d="{lit}"/>'
    return out + (f'<path fill="{UNLIT}" d="{off}"/>' if off else "")


def stars(rnd, n, avoid):
    out = []
    while len(out) < n:
        x, y = rnd.uniform(20, 1180), rnd.uniform(14, 230)
        if any(x0 < x < x1 and y > y0 for x0, x1, y0 in avoid):
            continue
        r = rnd.choice((.9, 1.1, 1.3, 1.7))
        out.append(f'<circle class="tw" style="animation-delay:{-rnd.uniform(0, 4):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{r}"/>')
    return f'<g fill="{MOON}" opacity=".8">' + "".join(out) + "</g>\n"


def night(name, avoid, n_stars, extra=None):
    rnd = random.Random(name)
    s = (HERE / f"{name}.svg").read_text(encoding="utf-8")
    s = s.replace("</style>", EXTRA_STYLE + "</style>", 1)
    s = s.replace("<defs>", "<defs>\n" + DEFS, 1)
    # 窓：<path fill="#f6f5f1" d="…"/>（venice, chambord）
    s = re.sub(r'<path fill="#f6f5f1" d="([^"]*)"/>', lambda m: light_path(m, rnd), s)
    # 窓：<g fill="#f6f5f1"> … </g>（mont）。パスは分け，矩形と円は個別に点灯を決める
    def group(m):
        body = re.sub(r'<path d="([^"]*)"/>', lambda p: light_path(p, rnd).replace(' filter="url(#glow)"', ''), m.group(1))
        body = re.sub(r'<(rect|circle) ', lambda e: f'<{e.group(1)} ' + ("" if rnd.random() < .72 else f'fill="{UNLIT}" '), body)
        return f'<g fill="{LIT}" filter="url(#glow)">{body}</g>'
    s = re.sub(r'<g fill="#f6f5f1">(.*?)</g>', group, s, flags=re.S)
    # 残りの白（控え壁の溝，杭の縞）は夜の地に沈める
    s = s.replace('stroke="#f6f5f1"', f'stroke="{UNLIT}"').replace('fill="#f6f5f1"', 'fill="#8a877f"')
    for a, b in COLORS.items():
        s = s.replace(a, b)
    if extra:
        s = extra(s)
    s = s.replace("</defs>", "</defs>\n" + stars(rnd, n_stars, avoid), 1)
    s = s.replace("-->", "（夜景：make_night.py で生成）-->", 1)
    (HERE / f"{name}-night.svg").write_text(s, encoding="utf-8")
    print(f"{name}-night.svg")


def moon(s):
    """同心円の太陽を，暈をまとった三日月に替え，水面に月明かりの筋を引く。"""
    sun = re.search(r'<circle cx="840" cy="170" r="62"[^>]*/>\s*<circle[^>]*r="78"[^>]*/>\s*<circle[^>]*r="96"[^>]*/>', s)
    assert sun, "太陽が見つからない"
    s = s[:sun.start()] + s[sun.end():]
    defs = (f'<radialGradient id="halo"><stop offset="0" stop-color="{MOON}" stop-opacity=".32"/>'
            f'<stop offset="1" stop-color="{MOON}" stop-opacity="0"/></radialGradient>\n'
            '<mask id="crescent"><circle cx="840" cy="170" r="34" fill="#fff"/><circle cx="824" cy="160" r="31" fill="#000"/></mask>\n')
    s = s.replace("</defs>", defs + "</defs>", 1)
    sky = (f'<circle cx="840" cy="170" r="120" fill="url(#halo)"/>\n'
           f'<circle cx="840" cy="170" r="34" fill="{MOON}" mask="url(#crescent)" filter="url(#glow)"/>\n')
    path = (f'<g class="shimmer" stroke="{MOON}" stroke-linecap="round" fill="none">'
            + "".join(f'<path d="M{840+dx-w/2:.0f},{y}h{w}" stroke-width="{1.6 - i*.12:.2f}" opacity="{.55 - i*.05:.2f}"/>'
                      for i, (y, w, dx) in enumerate(((440, 76, -6), (449, 30, 22), (458, 52, -14), (471, 64, 8),
                                                      (486, 26, -20), (502, 46, 14), (522, 22, -4), (546, 34, 10))))
            + "</g>\n")
    s = s.replace("</defs>", "</defs>\n" + sky, 1)
    return s.replace("</svg>", path + "</svg>")


night("mont", avoid=[(560, 640, 0), (700, 980, 40)], n_stars=34, extra=moon)
night("venice", avoid=[(860, 1200, 150)], n_stars=30)
night("chambord", avoid=[(800, 860, 170), (510, 1150, 205)], n_stars=30)

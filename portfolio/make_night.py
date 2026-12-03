#!/usr/bin/env python3
"""ダークモード用の夜景 *-night.svg を，昼の mont.svg / venice.svg / chambord.svg から作る。
建物を暗い色にし，窓の明かりをともす（7割ほど，黄色く滲ませる）。空に星を瞬かせ，
モンサンミッシェルの太陽は三日月に替えて水面に月明かりの筋を引く。
船の人はランタンを持ち（光が船の影を浮かばせ，水面に映る），飛ぶ鳥は水辺の灯の下で休ませる。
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
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>\n'
        f'<radialGradient id="lamp"><stop offset="0" stop-color="{LIT}" stop-opacity=".6"/>'
        f'<stop offset=".45" stop-color="{LIT}" stop-opacity=".16"/><stop offset="1" stop-color="{LIT}" stop-opacity="0"/></radialGradient>\n')
GULL = "#b3b0a6"   # 灯に照らされたカモメ
BOAT = "#57534b"   # 夜の船・白鳥・杭（地に沈まないよう建物と同じくらいの明るさ）


LK, GS = 2.4, 2.2   # ランタンとカモメの倍率（ページでは場面が 0.6〜0.8 倍に縮むので大きめに描く）


def lantern(x, y, r=70, k=LK):
    """ランタン：暈，笠，光る火袋。(x, y) は火袋の中心。"""
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#lamp)"/>'
            f'<path d="M{x-3*k:.1f},{y-3.5*k:.1f}h{6*k:.1f}l{-3*k:.1f},{-3*k:.1f}z" fill="#33312d"/>'
            f'<rect x="{x-2.2*k:.1f}" y="{y-3.5*k:.1f}" width="{4.4*k:.1f}" height="{6.5*k:.1f}" rx="{k:.1f}" fill="{LIT}" filter="url(#glow)"/>')


def ripple(x, y, n=4):
    """水面に映るランタンの光：下へ行くほど短く淡い横筋。"""
    return "".join(f'<path d="M{x-(12-i*2.4):.1f},{y+i*8+i*i}h{24-i*4.8:.1f}" stroke="{LIT}" stroke-width="2" '
                   f'stroke-linecap="round" opacity="{.55-i*.11:.2f}"/>' for i in range(n))


def held(hx, hy, lx, ly, water):
    """手 (hx, hy) から棒を伸ばして吊ったランタンと，その映り込み。"""
    top = ly - 6.5 * LK
    return (f'<path d="M{hx},{hy}L{lx},{top-5:.1f}" stroke="#33312d" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="M{lx},{top-5:.1f}v5" stroke="#33312d" stroke-width="1"/>' + lantern(lx, ly) + ripple(lx, water))


def gull(x, y, d=1, k=GS):
    """羽を畳んで休むカモメ。d=1 で右向き。(x, y) は足元。"""
    return (f'<ellipse cx="{x}" cy="{y-3.2*k:.1f}" rx="{5.6*k:.1f}" ry="{3*k:.1f}"/>'
            f'<circle cx="{x+4.4*d*k:.1f}" cy="{y-6.8*k:.1f}" r="{2.3*k:.1f}"/>'
            f'<path d="M{x-5*d*k:.1f},{y-4*k:.1f}l{-3.5*d*k:.1f},{-1.6*k:.1f}l{1.2*d*k:.1f},{3.4*k:.1f}z"/>'
            f'<path d="M{x+6.4*d*k:.1f},{y-7*k:.1f}l{2.2*d*k:.1f},{.6*k:.1f}l{-2.2*d*k:.1f},{.6*k:.1f}z" fill="#c9a24a"/>'
            f'<circle cx="{x+5*d*k:.1f}" cy="{y-7.4*k:.1f}" r="{.5*k:.1f}" fill="#2a2927"/>')


def lamppost(x, ground, h, water, birds, d=-1):
    """水辺の街灯と，その下で休むカモメ（birds は (x, y, 向き) の並び）。d は腕を伸ばす向き。"""
    top, lx = ground - h, x + 16 * d
    return ('<g>'
            f'<path d="M{x},{ground}V{top}M{x-6},{ground}h12M{x-3},{ground-6}h6M{x},{top}c0,-8 {12*d},-10 {16*d},-4v5" '
            'fill="none" stroke="#33312d" stroke-width="2.4"/>'
            + lantern(lx, top + 1 + 6.5 * LK, r=80) + ripple(lx, water, 5)
            + f'<g fill="{GULL}">' + "".join(gull(*b) for b in birds) + '</g></g>\n')


# 船に足す明かり：(昼の SVG の目印の文字列, 目印の直前に入れる要素)
BOATS = {
    "mont": [  # 帆船：舳先に立つ人がランタンを差し出す
        ('</g></g>\n</svg>', '<circle cx="1020" cy="433" r="3"/><rect x="1017" y="436" width="6" height="10"/>'
         + held(1019, 439, 998, 430, 462))],
    "venice": [
        # ゴンドラ：漕ぎ手が後ろ手にランタンを提げる
        ('</g></g><g class="go-left">', held(248, 446, 226, 444, 484)),
        # 水上タクシー：前の客がランタンを掲げる
        ('<circle cx="828" cy="468" r="3.4"/>', held(813, 476, 794, 460, 512)),
        # 水上バス：船室の窓
        ('</g><g class="go-right">', "".join(f'<rect x="{x}" y="420" width="3" height="3" fill="{LIT}" filter="url(#glow)"/>' for x in (575, 581, 587, 593))
         + f'<circle cx="584" cy="421" r="30" fill="url(#lamp)"/>' + ripple(584, 436, 3)),
        # 沖のボート：船室の灯と船首灯
        ('<rect x="940" y="440" width="12" height="6"/>', f'<circle cx="946" cy="442" r="22" fill="url(#lamp)"/>'
         f'<rect x="942" y="441" width="8" height="3" fill="{LIT}" filter="url(#glow)"/>'),
        ('<path d="M1050,442h40c-3,5 -8,7 -14,7h-16c-5,0 -8,-3 -10,-7z"/>', f'<circle cx="1053" cy="439" r="20" fill="url(#lamp)"/>'
         f'<circle cx="1053" cy="439" r="2.6" fill="{LIT}" filter="url(#glow)"/>'),
    ],
    "chambord": [  # 小舟：漕ぎ手の脇に立てたランタン
        ('<path d="M820,466L800,480M840,466L862,480"', held(834, 463, 854, 446, 488)),
    ],
}
# 水辺の街灯と休む鳥
LAMPS = {
    "mont": lamppost(1150, 431, 74, 444, [(1108, 431, 1), (1178, 431, -1)]),
    "venice": lamppost(1158, 431, 92, 444, [(1114, 404, -1), (1136, 404, 1)]),
    "chambord": lamppost(548, 431, 74, 444, [(512, 431, 1), (580, 431, -1)]),
}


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
    # 船の明かり（色を夜に替える前に，昼の SVG の文字列を目印にして入れる）
    for anchor, add in BOATS[name]:
        assert s.count(anchor) == 1, f"{name}: 目印が一つに決まらない {anchor}"
        s = s.replace(anchor, add + anchor)
    # 船・白鳥・杭を夜の地から浮かせる
    s = re.sub(r'<g class="go-[a-z]+">.*?</g></g>', lambda m: m.group(0).replace("#33312d", BOAT), s)
    s = re.sub(r'<g fill="#33312d"><rect x="352".*', lambda m: m.group(0).replace("#33312d", BOAT), s)
    # 水上タクシーの引き波は，夜は船より目立たないよう淡くする
    s = s.replace('<path d="M860,506C930,520', '<path opacity=".3" d="M860,506C930,520')
    # 飛ぶ鳥は消し，水辺の灯の下で休ませる
    s = re.sub(r'<g class="flock2?"[^>]*>.*?</g>', '', s)
    s = s.replace("</svg>", LAMPS[name] + "</svg>")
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

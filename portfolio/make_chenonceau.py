#!/usr/bin/env python3
"""シュノンソー城（シェール川に架かるフランス・ルネサンスの城）のシルエット chenonceau.svg を生成する。
水面は mont.svg と同じ y=431（viewBox 1200×600）。光は右から当たる。
構図：左岸にマルクの塔，中央に本館（角の小塔，急な屋根，屋根窓，煙突），右へ川を渡るアーチの回廊。"""
from pathlib import Path
from scene_anim import STYLE, flock

B, D, L, W = "#6f6c66", "#33312d", "#b2afa7", "#f6f5f1"
WATER = 431
body, shade, light, win = [], [], [], []


def rect_win(x, y, w=10, h=20):
    return f'M{x},{y}h{w}v{h}h{-w}z'


def arches(x0, x1, n, spring, rise):
    """x0〜x1 を n 連の半円アーチで抜く（evenodd 用の部分パス）。橋脚の幅は 16。"""
    pier = 16
    span = (x1 - x0 - pier * (n + 1)) / n
    d, piers = "", []
    for k in range(n):
        a = x0 + pier + k * (span + pier)
        r = span / 2
        d += f'M{a:.1f},{WATER}V{spring}A{r:.1f},{rise} 0 0 1 {a+span:.1f},{spring}V{WATER}Z'
        piers.append(a - pier)
    piers.append(x1 - pier)
    return d, piers, span


# ── 両岸の木立（遠景として淡く）──
trees = []
for cx, cy, r in ((40, 410, 34), (90, 398, 40), (150, 404, 34), (196, 414, 24),
                  (1040, 412, 28), (1090, 398, 40), (1150, 404, 36), (1196, 414, 26)):
    trees.append(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>')
trees.append('<rect x="0" y="410" width="215" height="21"/><rect x="1020" y="410" width="180" height="21"/>')

# ── 左岸：テラスとマルクの塔 ──
body.append('<rect x="210" y="414" width="160" height="17"/>')
body.append('<rect x="256" y="322" width="40" height="92"/><path d="M252,322L276,262L300,322Z"/>'
            '<rect x="271" y="250" width="10" height="12"/><path d="M276,250V236" stroke="#6f6c66" stroke-width="1.6"/>')
win.append(rect_win(270, 340, 8, 16) + rect_win(270, 376, 8, 16))
shade.append('<rect x="256" y="322" width="13" height="92"/><path d="M252,322L276,262V322Z"/>')

# ── 本館：二連アーチの上の方形の館，角の小塔，急な寄棟屋根，屋根窓，煙突 ──
d, piers, _ = arches(410, 540, 2, 412, 20)
body.append(f'<path fill-rule="evenodd" d="M410,{WATER}V284H540V{WATER}Z{d}"/>')
body.append('<path d="M404,284L428,226H522L546,284Z"/>')
for cx in (440, 475, 510):  # 屋根窓（尖った破風）
    body.append(f'<rect x="{cx-7}" y="244" width="14" height="22"/><path d="M{cx-9},244L{cx},226L{cx+9},244Z"/>')
    win.append(rect_win(cx - 4, 249, 8, 13))
for cx in (436, 512):       # 高い煙突
    body.append(f'<rect x="{cx}" y="196" width="10" height="34"/><rect x="{cx-2}" y="192" width="14" height="5"/>')
for tx in (398, 536):       # 角の小塔
    body.append(f'<rect x="{tx}" y="272" width="16" height="70"/><path d="M{tx-3},272L{tx+8},238L{tx+19},272Z"/>')
    shade.append(f'<rect x="{tx}" y="272" width="6" height="70"/><path d="M{tx-3},272L{tx+8},238V272Z"/>')
for row in (298, 344):
    for cx in (424, 456, 488, 520):
        win.append(rect_win(cx - 5, row, 10, 26))
shade.append('<rect x="410" y="284" width="34" height="128"/><path d="M404,284L428,226H446V284Z"/>')
for p in piers:
    shade.append(f'<path d="M{p-3},{WATER}L{p+8},{WATER-12}L{p+19},{WATER}Z"/>')

# ── 回廊：川を渡る6連アーチの上の2階建ての長い館 ──
d, piers, span = arches(540, 1020, 6, 404, 26)
body.append(f'<path fill-rule="evenodd" d="M540,{WATER}V306H1020V{WATER}Z{d}"/>')
body.append('<path d="M536,306L548,276H1012L1024,306Z"/>')
for cx in range(572, 1000, 48):   # 屋根窓
    body.append(f'<rect x="{cx-6}" y="282" width="12" height="16"/><path d="M{cx-8},282L{cx},270L{cx+8},282Z"/>')
    win.append(rect_win(cx - 3, 286, 6, 9))
for cx in (620, 780, 940):        # 煙突
    body.append(f'<rect x="{cx}" y="254" width="9" height="24"/><rect x="{cx-2}" y="250" width="13" height="5"/>')
for p in piers[:-1]:               # 各スパンの上に窓を二つずつ
    a = p + 16
    for k in (0.28, 0.62):
        win.append(rect_win(a + span * k - 5, 322, 10, 22))
    win.append(rect_win(a + span * 0.45 - 4, 356, 8, 16))
for p in piers:                    # 橋脚の水切り（上流側に尖る）
    shade.append(f'<path d="M{p-3},{WATER}L{p+8},{WATER-14}L{p+19},{WATER}Z"/>')
light.append('<path d="M548,276H1012" stroke="#b2afa7" stroke-width="1.4"/><path d="M546,284H1018" stroke="#b2afa7" stroke-width="1"/>')
# アーチ裏の影
arc_shadow = []
for p in piers[:-1]:
    a = p + 16
    arc_shadow.append(f'M{a:.1f},{WATER}V404A{span/2:.1f},26 0 0 1 {a+span:.1f},404V{WATER}')
shade.append(f'<path d="{"".join(arc_shadow)}" fill="none" stroke="#33312d" stroke-width="3" opacity=".55"/>')

# ── 水上：白鳥，小舟，海鳥 ──
swans = ('<g class="go-right"><g class="bob" fill="#33312d">'
         '<path d="M300,456c6,-6 22,-6 30,0c-6,5 -22,6 -30,0z"/><path d="M326,455c2,-8 0,-14 -4,-16c3,-1 6,0 7,3" fill="none" stroke="#33312d" stroke-width="2.4" stroke-linecap="round"/>'
         '<path d="M344,462c5,-5 18,-5 24,0c-5,4 -18,5 -24,0z"/><path d="M364,461c2,-6 0,-11 -3,-13c2,-1 5,0 6,2" fill="none" stroke="#33312d" stroke-width="2" stroke-linecap="round"/>'
         '</g></g>')
rowboat = ('<g class="go-slow"><g class="bob2" fill="#33312d">'
           '<path d="M760,470h56c-4,7 -12,10 -22,10h-14c-9,0 -16,-4 -20,-10z"/>'
           '<circle cx="790" cy="458" r="3.4"/><rect x="787" y="461" width="7" height="10"/>'
           '<path d="M780,466L760,480M800,466L822,480" stroke="#33312d" stroke-width="1.6"/></g></g>')
ripples = ('<g class="shimmer"><path d="M60,470H220M420,490H600M700,520H900M980,470H1150M200,560H420M760,580H980" '
           'fill="none" stroke="#6f6c66" stroke-width="1" stroke-linecap="round" opacity=".45"/></g>')
birds = (flock([(700, 150, 1.0, 0), (752, 172, .8, -.5), (668, 190, .7, -.9)])
         + flock([(300, 170, .9, -.3), (344, 190, .7, -1.1)], cls="flock2"))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600">
<!-- シュノンソー城とシェール川。make_chenonceau.py で生成 -->
{STYLE}
<defs>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="refl"><rect x="0" y="{WATER}" width="1200" height="{600-WATER}" fill="url(#fade)"/></mask>
<g id="c">
<g fill="{B}" opacity=".55">{"".join(trees)}</g>
<g fill="{B}">{"".join(body)}</g>
<g fill="{D}">{"".join(shade)}</g>
<g>{"".join(light)}</g>
<path fill="{W}" d="{"".join(win)}"/>
</g>
</defs>
<use href="#c"/>
<g mask="url(#refl)"><use href="#c" transform="translate(0,{2*WATER}) scale(1,-1)"/></g>
<path d="M0,{WATER}H1200" stroke="{B}" stroke-width="1.2"/>
{ripples}
{birds}
{swans}
{rowboat}
</svg>
'''
Path(__file__).with_name("chenonceau.svg").write_text(svg, encoding="utf-8")
print("chenonceau.svg")

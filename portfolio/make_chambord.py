#!/usr/bin/env python3
"""シャンボール城（フランス・ルネサンス）のシルエット chambord.svg を生成する。
水面は mont.svg と同じ y=431（viewBox 1200×600）。光は右から当たる。
構図：長い翼棟と両端の大円塔，中央の本館（キープ）と前面の二塔，
屋根の上の煙突・小塔・屋根窓の林，中央の多段の頂塔（二重らせん階段の上の塔）。正面が運河に映る。"""
from pathlib import Path
from scene_anim import STYLE, flock

B, D, L, W = "#6f6c66", "#33312d", "#b2afa7", "#f6f5f1"
WATER = 431
# 城は x=178–1022 で描き，水面を基準に縮めて右へ寄せる（他の二場面と大きさと位置を揃える）
S, CX = .72, 830
PLACE = f"translate({CX - 600 * S:.1f},{WATER - WATER * S:.2f}) scale({S})"
body, shade, light, win = [], [], [], []


def rect_win(x, y, w=10, h=22):
    return f'M{x},{y}h{w}v{h}h{-w}z'


def round_tower(x, w, top, apex, lantern=True):
    """円塔：円筒（グラデーションで丸み）と円錐屋根，頂部の小さな頂塔。"""
    body.append(f'<rect x="{x}" y="{top}" width="{w}" height="{WATER-top}" fill="url(#cyl)"/>')
    body.append(f'<path d="M{x-4},{top}L{x+w/2},{apex}L{x+w+4},{top}Z" fill="url(#cyl)"/>')
    light.append(f'<path d="M{x},{top+1}H{x+w}M{x},{top+44}H{x+w}" stroke="{L}" stroke-width="1.2"/>')
    if lantern:
        c = x + w / 2
        body.append(f'<rect x="{c-5}" y="{apex-14}" width="10" height="14"/>'
                    f'<path d="M{c-7},{apex-14}L{c},{apex-26}L{c+7},{apex-14}Z"/>'
                    f'<path d="M{c},{apex-26}V{apex-38}" stroke="{B}" stroke-width="1.6"/>')
    y = top + 16
    while y + 22 < WATER - 8:
        win.append(rect_win(x + w / 2 - 4, y, 8, 18))
        y += 46


# ── 両岸の木立（淡く）──
trees = []
for cx, cy, r in ((440, 412, 24), (476, 404, 30), (514, 410, 24),
                  (1146, 410, 24), (1180, 402, 30)):
    trees.append(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>')
trees.append('<rect x="416" y="414" width="120" height="17"/><rect x="1122" y="414" width="78" height="17"/>')

# ── 翼棟：低い2層の長い館と屋根，屋根窓 ──
body.append('<rect x="210" y="332" width="780" height="99"/>')
body.append('<path d="M206,332L216,314H984L994,332Z"/>')
for cx in range(250, 980, 56):
    if 400 < cx < 800:
        continue
    body.append(f'<rect x="{cx-6}" y="300" width="12" height="16"/><path d="M{cx-8},300L{cx},288L{cx+8},300Z"/>')
    win.append(rect_win(cx - 3, 304, 6, 9))
for x in range(232, 980, 30):
    if 415 < x < 785:
        continue
    win.append(rect_win(x, 346, 10, 22) + rect_win(x, 392, 10, 22))
light.append('<path d="M210,333H990M210,382H990" stroke="#b2afa7" stroke-width="1.2"/>')

# ── 両端の大円塔 ──
round_tower(178, 64, 300, 238)
round_tower(958, 64, 300, 238)

# ── 本館（キープ）：3層，水平の帯と縦の付柱，屋上テラス ──
body.append('<rect x="440" y="252" width="320" height="179"/>')
body.append('<path d="M436,252L450,234H750L764,252Z"/>')
for row in (266, 316, 366):
    for x in range(494, 712, 26):
        win.append(rect_win(x, row, 10, 26))
light.append('<path d="M440,253H760M440,303H760M440,353H760" stroke="#b2afa7" stroke-width="1.2"/>'
             + "".join(f'<path d="M{x},256V428" stroke="#b2afa7" stroke-width=".9"/>' for x in range(489, 720, 26)))
shade.append('<rect x="440" y="252" width="40" height="179" opacity=".75"/>')

# ── 屋根の上の林：煙突，小塔，尖った屋根窓 ──
for cx, h in ((474, 56), (504, 70), (534, 48), (666, 48), (696, 70), (726, 56)):
    body.append(f'<rect x="{cx-5}" y="{234-h}" width="10" height="{h}"/><rect x="{cx-8}" y="{230-h}" width="16" height="5"/>'
                f'<path d="M{cx-4},{230-h}L{cx},{220-h}L{cx+4},{230-h}Z"/>')
    shade.append(f'<rect x="{cx-5}" y="{234-h}" width="4" height="{h}"/>')
for cx in (519, 681):  # 小塔
    body.append(f'<rect x="{cx-7}" y="196" width="14" height="38"/><path d="M{cx-10},196L{cx},164L{cx+10},196Z"/>'
                f'<path d="M{cx},164V152" stroke="{B}" stroke-width="1.4"/>')
for cx in (553, 647):  # 尖った屋根窓
    body.append(f'<rect x="{cx-8}" y="206" width="16" height="28"/><path d="M{cx-10},206L{cx},184L{cx+10},206Z"/>')
    win.append(rect_win(cx - 4, 212, 8, 16))

# ── 中央の頂塔：多段の塔と小ドーム，百合の花の尖塔 ──
body.append('<rect x="568" y="200" width="64" height="34"/>'
            '<rect x="578" y="164" width="44" height="38"/><path d="M574,166H626L622,160H578Z"/>'
            '<rect x="588" y="132" width="24" height="34"/>'
            '<path d="M584,134A16,16 0 0 1 616,134Z"/>'
            '<path d="M600,118V92" stroke="#6f6c66" stroke-width="2"/>'
            '<path d="M600,86c-3,4 -3,7 0,9c3,-2 3,-5 0,-9zM600,93c-5,-3 -8,0 -6,3M600,93c5,-3 8,0 6,3"/>')
for x in (584, 597, 610):
    win.append(f'M{x},{196}v-20a3,3 0 0 1 6,0v20z')
for x in (593, 603):
    win.append(f'M{x},{160}v-18a2.5,2.5 0 0 1 5,0v18z')
shade.append('<rect x="568" y="200" width="16" height="34"/><rect x="578" y="164" width="12" height="38"/><rect x="588" y="132" width="7" height="34"/>')

# ── 本館前面の二つの塔（キープの角）──
round_tower(414, 60, 232, 170)
round_tower(726, 60, 232, 170)

# ── 水上：白鳥，小舟，海鳥 ──
swans = ('<g class="go-right"><g class="bob" fill="#33312d" transform="translate(140,0)">'
         '<path d="M300,456c6,-6 22,-6 30,0c-6,5 -22,6 -30,0z"/><path d="M326,455c2,-8 0,-14 -4,-16c3,-1 6,0 7,3" fill="none" stroke="#33312d" stroke-width="2.4" stroke-linecap="round"/>'
         '<path d="M344,462c5,-5 18,-5 24,0c-5,4 -18,5 -24,0z"/><path d="M364,461c2,-6 0,-11 -3,-13c2,-1 5,0 6,2" fill="none" stroke="#33312d" stroke-width="2" stroke-linecap="round"/>'
         '</g></g>')
rowboat = ('<g class="go-slow"><g class="bob2" fill="#33312d" transform="translate(180,4)">'
           '<path d="M800,470h56c-4,7 -12,10 -22,10h-14c-9,0 -16,-4 -20,-10z"/>'
           '<circle cx="830" cy="458" r="3.4"/><rect x="827" y="461" width="7" height="10"/>'
           '<path d="M820,466L800,480M840,466L862,480" stroke="#33312d" stroke-width="1.6"/></g></g>')
ripples = ('<g class="shimmer"><path d="M60,470H220M420,490H600M700,520H900M980,470H1150M200,560H420M760,580H980" '
           'fill="none" stroke="#6f6c66" stroke-width="1" stroke-linecap="round" opacity=".45"/></g>')
birds = (flock([(1010, 150, 1.0, 0), (1060, 172, .8, -.5), (978, 188, .7, -.9)])
         + flock([(420, 200, .9, -.3), (462, 220, .7, -1.1)], cls="flock2"))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600">
<!-- シャンボール城と運河。make_chambord.py で生成 -->
{STYLE}
<defs>
<linearGradient id="cyl" x1="0" x2="1"><stop offset="0" stop-color="#3f3d39"/><stop offset=".55" stop-color="#6f6c66"/><stop offset="1" stop-color="#a5a29a"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="refl"><rect x="0" y="{WATER}" width="1200" height="{600-WATER}" fill="url(#fade)"/></mask>
<g id="c">
<g fill="{B}" opacity=".55">{"".join(trees)}</g>
<g transform="{PLACE}">
<g fill="{B}">{"".join(body)}</g>
<g fill="{D}">{"".join(shade)}</g>
<g>{"".join(light)}</g>
<path fill="{W}" d="{"".join(win)}"/>
</g>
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
Path(__file__).with_name("chambord.svg").write_text(svg, encoding="utf-8")
print("chambord.svg")

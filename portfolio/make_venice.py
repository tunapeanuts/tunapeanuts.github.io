#!/usr/bin/env python3
"""ヴェネツィア（サンタ・マリア・デッラ・サルーテ聖堂，リアルト橋，大運河）のシルエット venice.svg を生成する。
水面は mont.svg と同じ y=431（viewBox 1200×600）。光は右から当たる。
構図：右に聖堂と運河沿いの館，中央にリアルト橋。手前の舟は橋へ向かう。"""
from pathlib import Path
from scene_anim import STYLE, flock

B, D, L, W = "#6f6c66", "#33312d", "#b2afa7", "#f6f5f1"  # 基本，影，明部，窓（地の色）
WATER = 431
DX = 150          # 聖堂と館の一帯を右へ寄せる量
out, win, shade, light = [], [], [], []      # 右岸（聖堂と館）
bout, bwin, bshade, blight = [], [], [], []  # リアルト橋


def arch_win(x, y, w=6, h=12):
    r = w / 2
    return f'M{x:.1f},{y+h:.1f}v{-(h-r):.1f}a{r},{r} 0 0 1 {w},0v{h-r:.1f}z'


def palazzo(x, w, top, roof=8, cols=14, row=26, chimney=()):
    out.append(f'<rect x="{x}" y="{top}" width="{w}" height="{WATER-top}"/>')
    out.append(f'<path d="M{x-3},{top}L{x+w/2},{top-roof}L{x+w+3},{top}Z"/>')
    for c in chimney:  # ヴェネツィア特有の漏斗形の煙突
        cx = x + c
        out.append(f'<rect x="{cx}" y="{top-roof-12}" width="5" height="14"/>'
                   f'<path d="M{cx-3},{top-roof-12}h11l-2,-6h-7z"/>')
    shade.append(f'<rect x="{x}" y="{top}" width="{w*0.3:.1f}" height="{WATER-top}"/>'
                 f'<path d="M{x-3},{top}L{x+w/2},{top-roof}V{top}Z"/>')
    y = top + 14
    while y + 12 < WATER - 10:
        cx = x + 8
        while cx + 6 < x + w - 6:
            win.append(arch_win(cx, y))
            cx += cols
        y += row


# ── 遠景：低い木立と沖の船 ──
far = ['<path d="M0,431C40,424 90,426 140,423C190,426 240,422 300,425C330,423 360,426 390,428L390,431Z"/>',
       '<rect x="160" y="414" width="44" height="9"/><rect x="170" y="408" width="22" height="6"/>']

# ── 右岸：サルーテ聖堂（DX だけ右へ移す）──
out.append('<rect x="700" y="318" width="210" height="113"/>')
out.append('<rect x="735" y="262" width="120" height="58"/>')
for vx in (712, 736, 854, 878):  # 大ドームを支える渦巻きの控え（オレッキオーニ）
    out.append(f'<circle cx="{vx}" cy="314" r="9"/>')
out.append('<path d="M725,262A70,62 0 0 1 865,262Z" fill="url(#dome)"/>')
out.append('<rect x="782" y="180" width="26" height="22"/><path d="M779,180A16,13 0 0 1 811,180Z"/>'
           '<path d="M795,167V146" stroke="#6f6c66" stroke-width="2"/><circle cx="795" cy="144" r="3.2"/>')
for sx in (738, 852):  # 鼓胴上の彫像
    out.append(f'<path d="M{sx-2},262l2,-12l2,12z"/>')
out.append('<rect x="905" y="300" width="64" height="30"/><path d="M900,300A37,33 0 0 1 974,300Z" fill="url(#dome)"/>'
           '<rect x="930" y="256" width="14" height="12"/><path d="M928,256A9,7 0 0 1 946,256Z"/>'
           '<path d="M937,249V236" stroke="#6f6c66" stroke-width="1.6"/>')
for tx, ty in ((985, 248), (1014, 262)):  # 二本の鐘楼
    out.append(f'<rect x="{tx}" y="{ty}" width="20" height="{360-ty}"/>'
               f'<path d="M{tx-2},{ty}A12,10 0 0 1 {tx+22},{ty}Z"/>'
               f'<path d="M{tx+10},{ty-10}V{ty-22}" stroke="#6f6c66" stroke-width="1.6"/>')
    win.append(arch_win(tx + 7, ty + 14, 6, 14))
    shade.append(f'<rect x="{tx}" y="{ty}" width="7" height="{360-ty}"/>')
for wx in range(745, 850, 16):  # 鼓胴の窓
    win.append(arch_win(wx, 278, 6, 16))
light.append('<path d="M752,262Q760,220 795,208M776,262Q780,222 795,208M814,262Q810,222 795,208M838,262Q830,220 795,208" '
             'fill="none" stroke="#b2afa7" stroke-width="1.2"/>')
shade.append('<rect x="735" y="262" width="34" height="58"/><rect x="782" y="180" width="8" height="22"/>'
             '<rect x="905" y="300" width="18" height="30"/>')
# 運河沿いの館の列
for x, w, top, ch in ((610, 60, 352, (12,)), (670, 50, 366, ()), (720, 70, 346, (14, 48)),
                      (790, 55, 372, ()), (845, 60, 350, (20,)), (905, 70, 340, (10, 50)),
                      (975, 55, 362, (24,))):
    palazzo(x, w, top, chimney=ch)

# ── 中央：リアルト橋（石の一連アーチ，両側の商店のアーケード，中央の門）──
P0, P1, P2 = (406, 414), (585, 346), (764, 414)   # 橋の上面（2次ベジェ）


def deck_y(x):
    t = (x - P0[0]) / (P2[0] - P0[0])
    return (1 - t) ** 2 * P0[1] + 2 * t * (1 - t) * P1[1] + t ** 2 * P2[1]


bout.append(f'<path fill-rule="evenodd" d="M398,431L{P0[0]},{P0[1]}Q{P1[0]},{P1[1]} {P2[0]},{P2[1]}L772,431Z'
            f'M440,431Q585,358 730,431Z"/>')
bout.append('<rect x="380" y="420" width="34" height="11"/><rect x="756" y="420" width="34" height="11"/>')
for x0, x1 in ((440, 560), (610, 730)):          # 商店の棟（斜面に沿って並ぶ）
    y0, y1 = deck_y(x0), deck_y(x1)
    bout.append(f'<path d="M{x0},{y0:.1f}L{x1},{y1:.1f}V{y1-22:.1f}L{x0},{y0-22:.1f}Z"/>'
                f'<path d="M{x0-4},{y0-21:.1f}L{x1+4},{y1-21:.1f}L{x1},{y1-27:.1f}L{x0},{y0-27:.1f}Z"/>')
    x = x0 + 6
    while x + 7 < x1:
        bwin.append(arch_win(x, deck_y(x) - 17, 7, 13))
        x += 15
    bshade.append(f'<path d="M{x0},{y0-22:.1f}L{x1},{y1-22:.1f}V{y1-18:.1f}L{x0},{y0-18:.1f}Z"/>')
top = deck_y(585)
bout.append(f'<rect x="562" y="{top-36:.1f}" width="46" height="36"/>'
            f'<path d="M558,{top-36:.1f}L585,{top-50:.1f}L612,{top-36:.1f}Z"/>')
bwin.append(arch_win(577, top - 28, 16, 26))
bshade.append(f'<rect x="562" y="{top-36:.1f}" width="12" height="36"/>')
blight.append(f'<path d="M{P0[0]},{P0[1]-1}Q{P1[0]},{P1[1]-1} {P2[0]},{P2[1]-1}" fill="none" stroke="{L}" stroke-width="1.2"/>')
bshade.append('<path d="M440,431Q585,358 730,431" fill="none" stroke="#33312d" stroke-width="5"/>')

# ── 水上（映り込みの上に描く）：杭，橋へ向かう舟，海鳥。動きは scene_anim.STYLE ──
poles = []
for px, h in ((352, 40), (370, 46), (800, 36), (822, 36), (1112, 34), (1134, 34)):
    poles.append(f'<rect x="{px}" y="404" width="4" height="{h}"/>')
    for k in range(3):
        poles.append(f'<rect x="{px}" y="{410+k*12}" width="4" height="5" fill="{W}"/>')
# 橋の下をくぐって遠ざかる水上バス
vaporetto = '<g class="bob"><rect x="566" y="424" width="36" height="7"/><rect x="571" y="419" width="26" height="5"/></g>'
# 左から橋へ向かうゴンドラ（舳先を右へ）と漕ぎ手
gondola = ('<g class="go-right"><g class="bob2">'
           '<path d="M236,458C250,470 300,474 352,468C346,474 334,478 318,478H262C248,476 240,468 236,458Z"/>'
           '<path d="M250,464V442" stroke="#33312d" stroke-width="3" stroke-linecap="round"/>'
           '<circle cx="250" cy="437" r="3.5"/><path d="M254,448L280,486" stroke="#33312d" stroke-width="1.6"/></g></g>')
# 手前右から橋へ向かう水上タクシー（舳先を左上へ）と引き波
taxi = ('<g class="go-left"><g class="bob"><g transform="rotate(6 760 494)">'
        '<path d="M690,486H860V506H744C720,504 700,497 690,486Z"/>'
        '<rect x="726" y="473" width="74" height="13"/><path d="M726,473h74l-4,-5h-64z"/>'
        '<circle cx="814" cy="470" r="3.4"/><rect x="811" y="473" width="7" height="13"/>'
        '<circle cx="828" cy="468" r="3.4"/><rect x="825" y="471" width="7" height="15"/>'
        '<circle cx="842" cy="471" r="3.4"/><rect x="839" y="474" width="7" height="12"/></g></g>'
        '<path d="M860,506C930,520 1030,540 1180,566M858,516C930,540 1000,566 1080,598" '
        'fill="none" stroke="#b2afa7" stroke-width="1.4" stroke-linecap="round"/></g>')
# 聖堂前のモーターボート（揺れるだけ）
motor = ('<g class="bob2"><path d="M1050,442h40c-3,5 -8,7 -14,7h-16c-5,0 -8,-3 -10,-7z"/></g>'
         '<g class="bob"><path d="M930,446h34c-3,5 -7,7 -12,7h-14c-4,0 -7,-3 -8,-7z"/><rect x="940" y="440" width="12" height="6"/></g>')
ripples = ('<g class="shimmer"><path d="M40,520H220M420,470H540M480,540H640M60,575H300M960,505H1160" '
           'fill="none" stroke="#6f6c66" stroke-width="1" stroke-linecap="round" opacity=".45"/></g>')
birds = (flock([(330, 150, 1.0, 0), (380, 176, .8, -.5), (300, 196, .7, -.9)])
         + flock([(560, 120, .9, -.3), (604, 140, .7, -1.1)], cls="flock2"))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600">
<!-- ヴェネツィア：サンタ・マリア・デッラ・サルーテ聖堂とリアルト橋。make_venice.py で生成 -->
{STYLE}
<defs>
<linearGradient id="dome" x1="0" x2="1"><stop offset="0" stop-color="#3f3d39"/><stop offset=".55" stop-color="#6f6c66"/><stop offset="1" stop-color="#a5a29a"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="refl"><rect x="0" y="{WATER}" width="1200" height="{600-WATER}" fill="url(#fade)"/></mask>
<g id="v">
<g fill="{B}" opacity=".5">{"".join(far)}</g>
<g transform="translate({DX},0)">
<g fill="{B}">{"".join(out)}</g>
<g fill="{D}">{"".join(shade)}</g>
<g>{"".join(light)}</g>
<path fill="{W}" d="{"".join(win)}"/>
</g>
<g fill="{B}">{"".join(bout)}</g>
<g fill="{D}">{"".join(bshade)}</g>
<g>{"".join(blight)}</g>
<path fill="{W}" d="{"".join(bwin)}"/>
</g>
</defs>
<use href="#v"/>
<g mask="url(#refl)"><use href="#v" transform="translate(0,{2*WATER}) scale(1,-1)"/></g>
<path d="M0,{WATER}H1200" stroke="{B}" stroke-width="1.2"/>
{ripples}
{birds}
<g fill="{D}">{"".join(poles)}{vaporetto}{gondola}{taxi}{motor}</g>
</svg>
'''
Path(__file__).with_name("venice.svg").write_text(svg, encoding="utf-8")
print("venice.svg")

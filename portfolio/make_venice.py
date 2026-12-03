#!/usr/bin/env python3
"""ヴェネツィア（サンタ・マリア・デッラ・サルーテ聖堂と大運河）のシルエット venice.svg を生成する。
水面は mont.svg と同じ y=431（viewBox 1200×600）。光は右から当たる。"""
from pathlib import Path

B, D, L, W = "#6f6c66", "#4c4944", "#908d85", "#f6f5f1"  # 基本，影，明部，窓（地の色）
WATER = 431
out = []          # 水面より上の建物（映り込みにも使う）
win = []          # 窓
shade = []        # 影
light = []        # 明部


def arch_win(x, y, w=6, h=12):
    r = w / 2
    return f'M{x},{y+h}v{-(h-r)}a{r},{r} 0 0 1 {w},0v{h-r}z'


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


# ── 左手前の館 ──
palazzo(0, 150, 240, roof=24, cols=24, row=30, chimney=(40, 100))
palazzo(150, 60, 300, roof=12, cols=18, row=30)
palazzo(210, 50, 330, roof=10, cols=20, row=30)
palazzo(260, 40, 380, roof=8, cols=16, row=24)
# 旗
out.append('<path d="M150,300l22,-16M150,330l22,-16" stroke="#6f6c66" stroke-width="1.5"/>'
           '<path d="M170,285l12,4l-9,8zM170,315l12,4l-9,8z"/>')

# ── 遠景：木立と税関岬（金の球と運命の女神像）──
far = ['<path d="M300,431C320,423 360,425 400,422C440,425 470,421 515,424L515,431Z"/>',
       '<rect x="500" y="402" width="92" height="29"/>',
       '<rect x="532" y="364" width="24" height="38"/><rect x="528" y="356" width="32" height="8"/>',
       '<circle cx="544" cy="348" r="7"/><path d="M544,341v-12M544,334l6,-4"/>',
       '<rect x="420" y="416" width="44" height="9"/><rect x="430" y="410" width="22" height="6"/>']

# ── 右岸：サルーテ聖堂 ──
out.append('<rect x="700" y="318" width="210" height="113"/>')
# 大ドームの鼓胴と渦巻きの控え（オレッキオーニ）
out.append('<rect x="735" y="262" width="120" height="58"/>')
for vx in (712, 736, 854, 878):
    out.append(f'<circle cx="{vx}" cy="314" r="9"/>')
out.append('<path d="M725,262A70,62 0 0 1 865,262Z" fill="url(#dome)"/>')
out.append('<rect x="782" y="180" width="26" height="22"/><path d="M779,180A16,13 0 0 1 811,180Z"/>'
           '<path d="M795,167V146" stroke="#6f6c66" stroke-width="2"/><circle cx="795" cy="144" r="3.2"/>')
for sx in (738, 852):  # 鼓胴上の彫像
    out.append(f'<path d="M{sx-2},262l2,-12l2,12z"/>')
# 小ドームと二本の鐘楼
out.append('<rect x="905" y="300" width="64" height="30"/><path d="M900,300A37,33 0 0 1 974,300Z" fill="url(#dome)"/>'
           '<rect x="930" y="256" width="14" height="12"/><path d="M928,256A9,7 0 0 1 946,256Z"/>'
           '<path d="M937,249V236" stroke="#6f6c66" stroke-width="1.6"/>')
for tx, ty in ((985, 248), (1014, 262)):
    out.append(f'<rect x="{tx}" y="{ty}" width="20" height="{360-ty}"/>'
               f'<path d="M{tx-2},{ty}A12,10 0 0 1 {tx+22},{ty}Z"/>'
               f'<path d="M{tx+10},{ty-10}V{ty-22}" stroke="#6f6c66" stroke-width="1.6"/>')
    win.append(arch_win(tx + 7, ty + 14, 6, 14))
    shade.append(f'<rect x="{tx}" y="{ty}" width="7" height="{360-ty}"/>')
# 鼓胴の窓とドームの肋
for wx in range(745, 850, 16):
    win.append(arch_win(wx, 278, 6, 16))
light.append('<path d="M752,262Q760,220 795,208M776,262Q780,222 795,208M814,262Q810,222 795,208M838,262Q830,220 795,208" '
             'fill="none" stroke="#908d85" stroke-width="1.2"/>')
shade.append('<rect x="735" y="262" width="34" height="58"/><rect x="782" y="180" width="8" height="22"/>'
             '<rect x="905" y="300" width="18" height="30"/>')

# ── 右岸：運河沿いの館の列 ──
for x, w, top, ch in ((610, 60, 352, (12,)), (670, 50, 366, ()), (720, 70, 346, (14, 48)),
                      (790, 55, 372, ()), (845, 60, 350, (20,)), (905, 70, 340, (10, 50)),
                      (975, 80, 362, ()), (1055, 70, 348, (30,)), (1125, 80, 375, (16, 56))):
    palazzo(x, w, top, chimney=ch)

# ── 水上：杭，舟（映り込みの上に描く）──
boats = []
for px in (30, 70, 110, 190, 230, 950, 972, 1172):
    boats.append(f'<rect x="{px}" y="404" width="4" height="{50 if px < 300 else 36}"/>')
    for k in range(3):
        boats.append(f'<rect x="{px}" y="{410+k*12}" width="4" height="5" fill="{W}"/>')
# 係留された小舟
boats.append('<path d="M20,440h70c-4,7 -10,10 -18,10h-40c-6,0 -10,-4 -12,-10z"/>'
             '<path d="M120,444h60c-3,6 -8,9 -15,9h-33c-6,0 -10,-4 -12,-9z"/>')
# ゴンドラとゴンドリエーレ
boats.append('<path d="M168,468C210,476 270,476 312,460C308,469 296,476 280,478H190C178,476 170,472 168,468Z"/>'
             '<path d="M298,462V440" stroke="#4c4944" stroke-width="3" stroke-linecap="round"/>'
             '<circle cx="298" cy="435" r="3.5"/><path d="M302,446L276,484" stroke="#4c4944" stroke-width="1.6"/>')
# 手前の水上タクシーと引き波
boats.append('<path d="M330,486H500C495,499 478,507 456,509H352C340,507 333,497 330,486Z"/>'
             '<rect x="362" y="473" width="78" height="13"/><path d="M362,473h78l-6,-5h-66z"/>'
             '<circle cx="452" cy="470" r="3.4"/><rect x="449" y="473" width="7" height="13"/>'
             '<circle cx="466" cy="468" r="3.4"/><rect x="463" y="471" width="7" height="15"/>'
             '<circle cx="480" cy="471" r="3.4"/><rect x="477" y="474" width="7" height="12"/>')
wake = ('<path d="M500,494C570,484 650,468 740,456M496,504C590,502 690,480 790,462M505,488C540,480 570,474 600,470" '
        'fill="none" stroke="#908d85" stroke-width="1.4" stroke-linecap="round"/>')
# 中景の水上バスとモーターボート
boats.append('<rect x="560" y="436" width="56" height="8"/><rect x="566" y="430" width="44" height="6"/>'
             '<path d="M690,452h34c-3,5 -7,7 -12,7h-14c-4,0 -7,-3 -8,-7z"/><rect x="700" y="446" width="12" height="6"/>'
             '<path d="M880,442h40c-3,5 -8,7 -14,7h-16c-5,0 -8,-3 -10,-7z"/>'
             '<path d="M1080,444h50c-3,6 -9,8 -16,8h-20c-6,0 -10,-3 -14,-8z"/>')
ripples = ('<path d="M60,520H240M560,530H760M860,505H1060M980,560H1160M120,575H330" '
           'fill="none" stroke="#6f6c66" stroke-width="1" stroke-linecap="round" opacity=".45"/>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600">
<!-- ヴェネツィア大運河とサンタ・マリア・デッラ・サルーテ聖堂。make_venice.py で生成 -->
<defs>
<linearGradient id="dome" x1="0" x2="1"><stop offset="0" stop-color="#55524d"/><stop offset=".55" stop-color="#6f6c66"/><stop offset="1" stop-color="#8a877f"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="refl"><rect x="0" y="{WATER}" width="1200" height="{600-WATER}" fill="url(#fade)"/></mask>
<g id="v">
<g fill="{B}" opacity=".6">{"".join(far)}</g>
<g fill="{B}">{"".join(out)}</g>
<g fill="{D}" opacity=".8">{"".join(shade)}</g>
<g opacity=".8">{"".join(light)}</g>
<path fill="{W}" d="{"".join(win)}"/>
</g>
</defs>
<use href="#v"/>
<g mask="url(#refl)"><use href="#v" transform="translate(0,{2*WATER}) scale(1,-1)"/></g>
<path d="M0,{WATER}H1200" stroke="{B}" stroke-width="1.2"/>
{ripples}
{wake}
<g fill="{D}">{"".join(boats)}</g>
</svg>
'''
Path(__file__).with_name("venice.svg").write_text(svg, encoding="utf-8")
print("venice.svg")

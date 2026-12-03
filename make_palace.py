#!/usr/bin/env python3
"""Tips の見出しの背景に敷く，横長のバロック宮殿 palace.svg を生成する。
紺の地に金の線で描き，窓には明かりを灯す。中央棟のドームが題字の後ろに立ち，
左右へ翼棟・張り出し棟・端の館・オランジュリーが続く。両端は地に溶かす。
左半分を描いて鏡に映し，中央棟だけは一つ描く。viewBox は 2400×120，地面は y=112。"""
from pathlib import Path

G = 112                      # 地面
GOLD, BODY, ROOF = "#d8c08a", "#1d2440", "#141a2e"
body, roof, line, win = [], [], [], []


def block(x0, x1, top):
    """壁：地面から top まで。上端に軒の線，中ほどに胴蛇腹。"""
    body.append(f'<rect x="{x0}" y="{top}" width="{x1-x0}" height="{G-top}"/>')
    line.append(f'M{x0-2},{top}H{x1+2}M{x0},{top+3}H{x1}M{x0},{(top+G)//2+4}H{x1}')


def balustrade(x0, x1, y, urns=0):
    """屋上の手すり：笠木と束，一定間隔に壺飾り。"""
    line.append(f'M{x0},{y}H{x1}')
    line.append("".join(f'M{x},{y}v6' for x in range(x0 + 3, x1, 6)))
    if urns:
        for x in range(x0 + urns // 2, x1, urns):
            roof.append(f'<path d="M{x-3},{y}h6l-1,-4a3,3 0 1 0 -4,0z"/>')


def windows(x0, x1, step, top):
    """二層の窓：上は矩形，下は半円アーチ。窓の間に付柱。"""
    mid = (top + G) // 2 + 4
    for x in range(x0 + step // 2, x1 - step // 4, step):
        win.append(f'M{x-4},{top+8}h8v{mid-top-12}h-8z')
        win.append(f'M{x-5},{G-4}v-{G-mid-12}a5,5 0 0 1 10,0v{G-mid-12}z')
        line.append(f'M{x+step/2:.0f},{top+4}V{G}')


def pediment(cx, w, base, h):
    roof.append(f'<path d="M{cx-w/2},{base}L{cx},{base-h}L{cx+w/2},{base}Z"/>')
    line.append(f'M{cx-w/2},{base}L{cx},{base-h}L{cx+w/2},{base}Z')


# ── 左半分 ──
# オランジュリー：低い連続アーチ
block(40, 330, 84)
balustrade(40, 330, 78, urns=58)
for x in range(53, 320, 26):
    win.append(f'M{x-7},{G-4}v-14a7,7 0 0 1 14,0v14z')
# 端の館：マンサード屋根と丸窓
block(330, 432, 60)
roof.append('<path d="M326,60L340,40H422L436,60Z"/>')
line.append('M326,60L340,40H422L436,60ZM381,40V30')
win.append('M381,52m-5,0a5,5 0 1 0 10,0a5,5 0 1 0 -10,0z')
windows(330, 432, 34, 60)
# 翼棟
block(432, 1064, 64)
balustrade(432, 1064, 56, urns=64)
windows(432, 640, 30, 64)
windows(760, 1064, 30, 64)
# 張り出し棟：三角破風と円柱
block(640, 760, 58)
pediment(700, 128, 58, 22)
line.append("".join(f'M{x},{62}V{G}' for x in (646, 664, 736, 754)))
windows(668, 732, 32, 58)

# ── 中央棟（題字の後ろ）：円柱，破風，ドラムとドーム，頂塔 ──
center_body = ('<rect x="1064" y="48" width="272" height="64"/>'
               '<rect x="1140" y="30" width="120" height="18"/>')
center_roof = ('<path d="M1134,30C1134,4 1266,4 1266,30Z"/>'
               '<rect x="1193" y="0" width="14" height="9"/><path d="M1191,1h18l-9,-6z"/>')
center_line = ('M1060,48H1340M1064,51H1336M1064,84H1336'
               + "".join(f'M{x},52V{G}' for x in range(1076, 1330, 22))
               + 'M1140,30H1260M1134,30C1134,4 1266,4 1266,30'
               + "".join(f'M{1200+d},9C{1200+d*1.6:.0f},14 {1200+d*2.3:.0f},22 {1200+d*2.6:.0f},30' for d in (-18, -8, 8, 18))
               + 'M1150,48V30M1250,48V30')
center_win = ("".join(f'M{x-5},{G-4}v-14a5,5 0 0 1 10,0v14z' for x in range(1087, 1330, 22))
              + "".join(f'M{x-4},58h8v18h-8z' for x in range(1087, 1330, 22))
              + "".join(f'M{x-3},44v-8a3,3 0 0 1 6,0v8z' for x in range(1160, 1250, 20)))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 120" preserveAspectRatio="xMidYMax meet">
<!-- バロック宮殿（Tips の見出しの背景）。make_palace.py で生成 -->
<defs>
<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="fade"><rect width="2400" height="120" fill="url(#edge)"/></mask>
<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<g id="half">
<g fill="{BODY}">{"".join(body)}</g>
<g fill="{ROOF}" stroke="{GOLD}" stroke-width=".8" stroke-opacity=".55">{"".join(roof)}</g>
<path d="{"".join(line)}" fill="none" stroke="{GOLD}" stroke-width=".8" stroke-opacity=".34"/>
<path d="{"".join(win)}" fill="{GOLD}" fill-opacity=".3" filter="url(#glow)"/>
</g>
</defs>
<g mask="url(#fade)" opacity=".72">
<use href="#half"/>
<use href="#half" transform="translate(2400,0) scale(-1,1)"/>
<g fill="{BODY}">{center_body}</g>
<g fill="{ROOF}" stroke="{GOLD}" stroke-width=".8" stroke-opacity=".6">{center_roof}</g>
<path d="{center_line}" fill="none" stroke="{GOLD}" stroke-width=".8" stroke-opacity=".4"/>
<path d="{center_win}" fill="{GOLD}" fill-opacity=".3" filter="url(#glow)"/>
<path d="M0,{G}H2400" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1"/>
</g>
</svg>
'''
Path(__file__).with_name("palace.svg").write_text(svg, encoding="utf-8")
print("palace.svg")

#!/usr/bin/env python3
"""articles/*.html の <title> と meta description から index.html を生成する。"""
import datetime
import re
from pathlib import Path

root = Path(__file__).parent
# 既存の日付は index.html から引き継ぐ（記事を編集しても変わらない）
old = re.findall(r'<a href="articles/([^"]+)">[^<]*</a><time>([^<]*)</time>',
                 (root / "index.html").read_text(encoding="utf-8")
                 if (root / "index.html").exists() else "")
dates = {n: d for n, d in old}
order = {n: i for i, (n, _) in enumerate(old)}
items = []
for p in (root / "articles").glob("*.html"):
    s = p.read_text(encoding="utf-8")
    t = re.search(r"<title>(.*?)</title>", s, re.S)
    d = re.search(r'<meta\s+name="description"\s+content="(.*?)"', s, re.S)
    day = dates.get(p.name) or str(datetime.date.fromtimestamp(p.stat().st_mtime))
    items.append(((day, -order.get(p.name, -1)), p.name,
                  t.group(1).strip() if t else p.stem,
                  d.group(1).strip() if d else ""))
items.sort(reverse=True)  # 日付が新しい順（同日は新規が先，既存は元の順）


def roman(n):
    out = ""
    for v, s in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += s
            n -= v
    return out


# 古い記事ほど小さいブロック番号（ブロックチェーンの高さ）にする
total = len(items)
rows = "\n".join(
    f'<li><span class="no"><small>BLOCK</small>{roman(total - i)}</span>'
    f'<a href="articles/{n}">{t}</a>'
    f'<time>{m[0]}</time>'
    f'<p>{d}</p></li>'
    for i, (m, n, t, d) in enumerate(items))


def facade():
    """バロックの正面：分断されたセグメント・ペディメント，カルトゥーシュ，壺飾り，
    歯飾り付きのコーニス，対になった溝彫りの付柱，両脇の渦巻き（スクロール），基壇。
    題字は付柱の間に重ねる。"""
    w = 26
    g = ['<path d="M20,284H580M10,292H590"/>']
    for x in (74, 112, 462, 500):
        g.append(f'<rect x="{x-5}" y="266" width="{w+10}" height="18" class="st"/>')
        g.append(f'<rect x="{x}" y="140" width="{w}" height="126" class="st"/>')
        g.append("".join(f'<path d="M{x+d},147V259"/>' for d in (6.5, 13, 19.5)))
        g.append(f'<rect x="{x-5}" y="126" width="{w+10}" height="14" class="st"/>')
        g.append(f'<rect x="{x-8}" y="120" width="{w+16}" height="6"/>')
        g.append(f'<circle cx="{x-2}" cy="133" r="3.5"/><circle cx="{x+w+2}" cy="133" r="3.5"/>')
    g.append('<path d="M60,120H540M60,112H540M60,102H540"/>')
    g.append("".join(f'<rect x="{x}" y="96" width="6" height="6" class="dn"/>' for x in range(62, 538, 10)))
    g.append('<path d="M54,96H546M50,90H550M46,86H554" class="thick"/>')
    g.append('<path d="M52,84Q300,-14 548,84M74,84Q300,6 526,84" class="thick"/>')
    g.append('<ellipse cx="300" cy="40" rx="30" ry="34" class="bg"/>'
             '<ellipse cx="300" cy="40" rx="21" ry="25"/>'
             '<path d="M300,28L309,40L300,52L291,40Z" class="dn"/>'
             '<path d="M270,50q-14,2 -10,-10M330,50q14,2 10,-10"/>')
    scroll = ('<path d="M60,122C36,130 44,172 34,200C26,224 14,248 26,261'
              'C34,268 44,258 37,251C33,247 28,252 31,255" class="thick"/>'
              '<path d="M60,130C44,140 50,176 42,202C36,222 28,240 34,252"/>')
    g.append(scroll + f'<g transform="translate(600,0) scale(-1,1)">{scroll}</g>')
    urn = ('<path d="M-6,0h12v-3h-3c4,-3 5,-9 0,-13h-6c-5,4 -4,10 0,13h-3z" class="st"/>'
           '<circle cy="-19" r="2.5"/>')
    g.append(f'<g transform="translate(62,86)">{urn}</g><g transform="translate(538,86)">{urn}</g>')
    return ('<svg class="facade-svg" viewBox="0 0 600 300" aria-hidden="true">'
            '<defs><linearGradient id="stone" x1="0" x2="1">'
            '<stop offset="0" stop-color="#d8c08a" stop-opacity=".3"/>'
            '<stop offset=".5" stop-color="#d8c08a" stop-opacity=".08"/>'
            '<stop offset="1" stop-color="#d8c08a" stop-opacity=".2"/></linearGradient></defs>'
            '<g>' + "".join(g) + '</g></svg>')


TEMPLATE = r"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tips</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
:root{
  --vellum:#efe8d8;--ivory:#fbf8f1;--night:#151a2b;--night2:#232b45;
  --gold:#b4924c;--gold2:#d8c08a;--wine:#7a1f2b;--shu:#c2402d;--ai:#1f3a5f;
  --ink:#1d2030;--mute:#5d6170;
  --font:"Noto Sans JP",system-ui,sans-serif;
}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);font:16px/1.8 var(--font);background-color:var(--vellum);
  /* コンパスで描いたような円の重なり（ルネサンスの幾何学） */
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64'%3E%3Cg fill='none' stroke='%23b4924c' stroke-opacity='.13'%3E%3Ccircle cx='0' cy='0' r='32'/%3E%3Ccircle cx='64' cy='0' r='32'/%3E%3Ccircle cx='0' cy='64' r='32'/%3E%3Ccircle cx='64' cy='64' r='32'/%3E%3Ccircle cx='32' cy='32' r='32'/%3E%3C/g%3E%3C/svg%3E")}
a{color:var(--ai)}

/* 見出し：夜の石造りの正面。上から光が当たる */
header{position:relative;overflow:hidden;color:var(--ivory);text-align:center;padding:34px 16px 0;
  background:radial-gradient(ellipse 60% 75% at 50% 18%,#33406a,var(--night) 72%)}
/* 歯飾りの帯 */
header::before{content:"";position:absolute;left:0;right:0;top:0;height:14px;
  border-bottom:1px solid rgba(216,192,138,.6);
  background:linear-gradient(rgba(216,192,138,.6),rgba(216,192,138,.6)) top/100% 2px no-repeat,
    repeating-linear-gradient(90deg,rgba(216,192,138,.45) 0 8px,transparent 8px 14px) 0 5px/100% 9px no-repeat}
.facade{position:relative;width:min(640px,100%);aspect-ratio:2/1;margin:0 auto}
.facade-svg{position:absolute;inset:0;width:100%;height:100%}
.facade-svg g{fill:none;stroke:var(--gold2);stroke-width:1;stroke-opacity:.8}
.facade-svg .st{fill:url(#stone)}
.facade-svg .dn{fill:var(--gold2);fill-opacity:.55;stroke:none}
.facade-svg .bg{fill:var(--night2)}
.facade-svg .thick{stroke-width:1.6}
.facade .title{position:absolute;left:24%;right:24%;top:42%;bottom:12%;display:grid;place-items:center}
h1{margin:0;font:900 clamp(2rem,8vw,3.6rem)/1 var(--font);letter-spacing:.28em;padding-left:.28em;
  text-shadow:0 2px 12px rgba(0,0,0,.45)}
.lead{margin:10px 0 18px;font:500 .9rem/1.7 var(--font);letter-spacing:.24em;color:rgba(251,248,241,.82)}
/* 手すり（バラスター）の列 */
.balustrade{height:46px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='32' height='46'%3E%3Cg fill='%23d8c08a' fill-opacity='.08' stroke='%23d8c08a' stroke-opacity='.75'%3E%3Cpath d='M0,4H32M0,8H32M0,40H32M0,44H32' fill='none'/%3E%3Cpath d='M10,8h12v3h-3v2c6,3 7,12 2,19l3,3v5h-16v-5l3,-3c-5,-7 -4,-16 2,-19v-2h-3z'/%3E%3C/g%3E%3C/svg%3E") repeat-x center bottom}

/* 和の帯（青海波）と鎖の区切り */
.wave{height:14px;background:var(--ai) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='28' height='14'%3E%3Cg fill='none' stroke='%23d8c08a' stroke-opacity='.55'%3E%3Ccircle cx='14' cy='14' r='13'/%3E%3Ccircle cx='14' cy='14' r='9'/%3E%3Ccircle cx='14' cy='14' r='5'/%3E%3C/g%3E%3C/svg%3E") repeat-x bottom}
.chain{height:18px;background:var(--ivory) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='36' height='18'%3E%3Cg fill='none' stroke-width='2'%3E%3Crect x='2' y='3' width='28' height='12' rx='6' stroke='%23b4924c'/%3E%3Crect x='20' y='3' width='28' height='12' rx='6' stroke='%23151a2b'/%3E%3Crect x='-16' y='3' width='28' height='12' rx='6' stroke='%23151a2b'/%3E%3C/g%3E%3C/svg%3E") repeat-x center;
  border-bottom:1px solid rgba(21,26,43,.3)}

main{max-width:760px;margin:0 auto;padding:56px 24px 24px}
ul.blocks{list-style:none;margin:0;padding:0}
/* ブロック：細い罫一本と淡い影 */
.blocks li{position:relative;display:grid;grid-template-columns:72px 1fr auto;column-gap:18px;
  align-items:baseline;margin:0 0 36px;padding:20px 24px 20px 16px;background:var(--ivory);
  border:1px solid rgba(180,146,76,.6);box-shadow:0 2px 8px rgba(21,26,43,.06);transition:border-color .2s}
.blocks li:hover{border-color:var(--shu)}
.blocks li:last-child{margin-bottom:0}
/* 次のブロックへつながる鎖の輪（カードの背後を通る） */
.blocks li:not(:last-child)::after{content:"";position:absolute;z-index:-1;left:43px;bottom:-30px;
  width:15px;height:46px;border:2px solid var(--gold);border-radius:8px}
.no{grid-row:1/span 2;align-self:center;text-align:center;font:700 1.45rem/1 var(--font);
  letter-spacing:.06em;color:var(--wine);padding-right:4px}
.no small{display:block;font:500 .55rem/1 var(--font);letter-spacing:.24em;color:var(--mute);margin-bottom:.7em}
.blocks a{font:700 1.15rem/1.5 var(--font);color:var(--night);text-decoration:none}
.blocks a::after{content:"";position:absolute;inset:0}
.blocks a:hover{color:var(--wine)}
time{font:400 .8rem var(--font);letter-spacing:.08em;color:var(--mute);white-space:nowrap}
.blocks p{grid-column:2/-1;margin:.35em 0 0;color:var(--mute);font-size:.9rem;line-height:1.75}

.note{margin:68px 0 0;padding:24px 28px;font-size:.88rem;color:#3d4150;position:relative;
  border-top:1px solid var(--gold);border-bottom:1px solid var(--gold)}
.note::before,.note::after{content:"";position:absolute;left:50%;width:22px;height:22px;transform:translateX(-50%);
  background:var(--vellum) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='22' height='22'%3E%3Cg fill='none' stroke='%23b4924c'%3E%3Ccircle cx='11' cy='7' r='4'/%3E%3Ccircle cx='11' cy='15' r='4'/%3E%3Ccircle cx='7' cy='11' r='4'/%3E%3Ccircle cx='15' cy='11' r='4'/%3E%3C/g%3E%3C/svg%3E") no-repeat center}
.note::before{top:-11px}.note::after{bottom:-11px}
.note h2{margin:0 0 .5em;font:700 1rem var(--font);letter-spacing:.24em;color:var(--night)}
.note ul{margin:0;padding-left:1.2em;list-style:"◆ "}
.note li{padding:0;margin:.2em 0}
.note li::marker{color:var(--gold);font-size:.7em}
footer{max-width:760px;margin:0 auto;padding:30px 24px 48px;text-align:center;font:500 .72rem var(--font);
  letter-spacing:.3em;color:var(--mute)}

@media(max-width:560px){
  header{padding:26px 8px 0}.lead{font-size:.78rem;letter-spacing:.14em}
  .blocks li{grid-template-columns:52px 1fr;padding:18px 18px 18px 12px;column-gap:12px}
  time{grid-column:2;grid-row:2;font-size:.75rem}
  .blocks p{grid-row:3}
  .no{grid-row:1/span 3;font-size:1.05rem;padding-right:8px}
  .blocks li:not(:last-child)::after{left:30px}
}

</style></head><body>
<header>
<div class="facade">
@@FACADE@@
<div class="title"><h1>Tips</h1></div>
</div>
<p class="lead">ブロックチェーンとデータの覚え書き</p>
<div class="balustrade" aria-hidden="true"></div>
</header>
<div class="wave" aria-hidden="true"></div>
<div class="chain" aria-hidden="true"></div>
<main>
<ul class="blocks">
@@ROWS@@
</ul>
<div class="note">
<h2>留意事項</h2>
<ul>
<li>これは筆者のメモであり，内容の正確性を保証しているわけではありません．</li>
<li>予告なく内容を変更したり，公開をやめたりする場合があります．</li>
<li>誤りや不備があれば <a href="https://github.com/tunapeanuts/tunapeanuts.github.io/issues/new">こちら</a> で報告いただけると喜びます．</li>
</ul>
</div>
</main>
<footer>TIPS</footer>
</body></html>
"""

html_out = TEMPLATE.replace("@@FACADE@@", facade()).replace("@@ROWS@@", rows)
(root / "index.html").write_text(html_out, encoding="utf-8")
print(f"index.html: {len(items)} articles")

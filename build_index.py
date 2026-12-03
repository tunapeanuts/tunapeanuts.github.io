#!/usr/bin/env python3
"""articles/*.html の <title> と meta description から index.html を生成する。"""
import datetime
import math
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


def f(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def rose():
    """バラ窓：同心円，12弁の花弁，放射状の桟，六芒星，四つ葉を組み合わせた幾何学図形。"""
    e = []
    for r in (118, 112, 60, 55):
        e.append(f'<circle r="{r}"/>')
    for k in range(12):
        a = math.radians(k * 30 - 90)
        b = math.radians(k * 30 - 75)
        e.append(f'<circle cx="{f(84*math.cos(a))}" cy="{f(84*math.sin(a))}" r="22"/>')
        e.append(f'<circle cx="{f(84*math.cos(a))}" cy="{f(84*math.sin(a))}" r="9"/>')
        e.append(f'<path d="M{f(60*math.cos(b))},{f(60*math.sin(b))}L{f(112*math.cos(b))},{f(112*math.sin(b))}"/>')
    for k in range(24):
        a = math.radians(k * 15)
        e.append(f'<circle cx="{f(115*math.cos(a))}" cy="{f(115*math.sin(a))}" r="2" class="dot"/>')
    for off in (-90, 90):
        pts = " ".join(f"{f(55*math.cos(math.radians(off+120*k)))},{f(55*math.sin(math.radians(off+120*k)))}"
                       for k in range(3))
        e.append(f'<polygon points="{pts}"/>')
    e.append('<circle r="27"/>')
    for cx, cy in ((0, -10), (0, 10), (-10, 0), (10, 0)):
        e.append(f'<circle cx="{cx}" cy="{cy}" r="10"/>')
    return ('<svg class="rose" viewBox="-124 -124 248 248" aria-hidden="true"><g>'
            + "".join(e) + "</g></svg>")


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

/* 見出し：夜色の聖堂。中央にバラ窓，下端に尖頭アーチの列柱 */
header{position:relative;overflow:hidden;color:var(--ivory);text-align:center;
  background:radial-gradient(ellipse at 50% 45%,var(--night2),var(--night) 70%);padding:58px 24px 92px}
.rose{position:absolute;left:50%;top:50%;width:330px;height:330px;transform:translate(-50%,-58%)}
.rose g{fill:none;stroke:var(--gold);stroke-width:.8;stroke-opacity:.42}
.rose .dot{fill:var(--gold);stroke:none;opacity:.6}
header::after{content:"";position:absolute;left:0;right:0;bottom:0;height:56px;
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='56'%3E%3Cg fill='none' stroke='%23b4924c' stroke-opacity='.7' stroke-width='1'%3E%3Cpath d='M4,56V30Q4,10 22,3Q40,10 40,30V56'/%3E%3Cpath d='M9,56V31Q9,15 22,9Q35,15 35,31V56'/%3E%3Ccircle cx='22' cy='25' r='5'/%3E%3Cpath d='M22,30V56'/%3E%3C/g%3E%3C/svg%3E") repeat-x bottom center}
header .in{position:relative}
h1{margin:0;font:900 3.6rem/1 var(--font);letter-spacing:.32em;padding-left:.32em;
  text-shadow:0 2px 0 rgba(0,0,0,.35)}
.rule{display:flex;align-items:center;justify-content:center;gap:12px;margin:18px auto 12px;color:var(--gold2)}
.rule::before,.rule::after{content:"";width:70px;height:1px;background:linear-gradient(90deg,transparent,var(--gold2))}
.rule::after{transform:scaleX(-1)}
.rule i{width:8px;height:8px;border:1px solid var(--gold2);transform:rotate(45deg)}
.lead{margin:0;font:500 .9rem/1.7 var(--font);letter-spacing:.24em;color:rgba(251,248,241,.82)}

/* 和の帯（青海波）と鎖の区切り */
.wave{height:14px;background:var(--ai) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='28' height='14'%3E%3Cg fill='none' stroke='%23d8c08a' stroke-opacity='.55'%3E%3Ccircle cx='14' cy='14' r='13'/%3E%3Ccircle cx='14' cy='14' r='9'/%3E%3Ccircle cx='14' cy='14' r='5'/%3E%3C/g%3E%3C/svg%3E") repeat-x bottom}
.chain{height:18px;background:var(--ivory) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='36' height='18'%3E%3Cg fill='none' stroke-width='2'%3E%3Crect x='2' y='3' width='28' height='12' rx='6' stroke='%23b4924c'/%3E%3Crect x='20' y='3' width='28' height='12' rx='6' stroke='%23151a2b'/%3E%3Crect x='-16' y='3' width='28' height='12' rx='6' stroke='%23151a2b'/%3E%3C/g%3E%3C/svg%3E") repeat-x center;
  border-bottom:1px solid rgba(21,26,43,.3)}

main{max-width:760px;margin:0 auto;padding:56px 24px 24px}
ul.blocks{list-style:none;margin:0;padding:0}
/* ブロック：二重罫の枠，四隅に四つ葉 */
.blocks li{position:relative;display:grid;grid-template-columns:72px 1fr auto;column-gap:18px;
  align-items:baseline;margin:0 0 36px;padding:22px 26px 22px 18px;
  background:
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14'%3E%3Cg fill='none' stroke='%23b4924c'%3E%3Ccircle cx='7' cy='4' r='3'/%3E%3Ccircle cx='7' cy='10' r='3'/%3E%3Ccircle cx='4' cy='7' r='3'/%3E%3Ccircle cx='10' cy='7' r='3'/%3E%3C/g%3E%3C/svg%3E") no-repeat 3px 3px,
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14'%3E%3Cg fill='none' stroke='%23b4924c'%3E%3Ccircle cx='7' cy='4' r='3'/%3E%3Ccircle cx='7' cy='10' r='3'/%3E%3Ccircle cx='4' cy='7' r='3'/%3E%3Ccircle cx='10' cy='7' r='3'/%3E%3C/g%3E%3C/svg%3E") no-repeat right 3px top 3px,
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14'%3E%3Cg fill='none' stroke='%23b4924c'%3E%3Ccircle cx='7' cy='4' r='3'/%3E%3Ccircle cx='7' cy='10' r='3'/%3E%3Ccircle cx='4' cy='7' r='3'/%3E%3Ccircle cx='10' cy='7' r='3'/%3E%3C/g%3E%3C/svg%3E") no-repeat left 3px bottom 3px,
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14'%3E%3Cg fill='none' stroke='%23b4924c'%3E%3Ccircle cx='7' cy='4' r='3'/%3E%3Ccircle cx='7' cy='10' r='3'/%3E%3Ccircle cx='4' cy='7' r='3'/%3E%3Ccircle cx='10' cy='7' r='3'/%3E%3C/g%3E%3C/svg%3E") no-repeat right 3px bottom 3px,
    var(--ivory);
  border:1px solid var(--night);
  box-shadow:inset 0 0 0 5px var(--ivory),inset 0 0 0 6px var(--gold),4px 4px 0 rgba(21,26,43,.14);
  transition:box-shadow .2s}
.blocks li:hover{box-shadow:inset 0 0 0 5px var(--ivory),inset 0 0 0 6px var(--shu),4px 4px 0 rgba(122,31,43,.25)}
.blocks li:last-child{margin-bottom:0}
/* 次のブロックへつながる鎖の輪（カードの背後を通る） */
.blocks li:not(:last-child)::after{content:"";position:absolute;z-index:-1;left:43px;bottom:-30px;
  width:15px;height:46px;border:2px solid var(--gold);border-radius:8px}
.no{grid-row:1/span 2;align-self:center;text-align:center;font:700 1.45rem/1 var(--font);
  letter-spacing:.06em;color:var(--wine);border-right:1px solid rgba(180,146,76,.6);padding-right:14px}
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
  header{padding:46px 16px 80px}
  h1{font-size:2.6rem}.rose{width:260px;height:260px}
  .blocks li{grid-template-columns:52px 1fr;padding:18px 18px 18px 12px;column-gap:12px}
  time{grid-column:2;grid-row:2;font-size:.75rem}
  .blocks p{grid-row:3}
  .no{grid-row:1/span 3;font-size:1.05rem;padding-right:8px}
  .blocks li:not(:last-child)::after{left:30px}
}
@media(prefers-reduced-motion:reduce){.blocks li{transition:none}}
</style></head><body>
<header>
@@ROSE@@
<div class="in">
<h1>Tips</h1>
<div class="rule" aria-hidden="true"><i></i></div>
<p class="lead">ブロックチェーンとデータの覚え書き</p>
</div>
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

html_out = TEMPLATE.replace("@@ROSE@@", rose()).replace("@@ROWS@@", rows)
(root / "index.html").write_text(html_out, encoding="utf-8")
print(f"index.html: {len(items)} articles")

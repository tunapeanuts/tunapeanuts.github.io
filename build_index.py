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


# 古い記事ほど小さいブロック番号（ブロックチェーンの高さ）にする
total = len(items)
rows = "\n".join(
    f'<li><span class="no"><small>BLOCK</small>{total - i:02d}</span>'
    f'<a href="articles/{n}">{t}</a>'
    f'<time>{m[0]}</time>'
    f'<p>{d}</p></li>'
    for i, (m, n, t, d) in enumerate(items))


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
  --gold:#b4924c;--gold2:#d8c08a;--wine:#7a1f2b;--ai:#1f3a5f;
  --ink:#1d2030;--mute:#5d6170;
  --font:"Noto Sans JP",system-ui,sans-serif;
}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);font:16px/1.8 var(--font);background-color:var(--vellum);
  /* コンパスで描いたような円の重なり（ルネサンスの幾何学） */
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64'%3E%3Cg fill='none' stroke='%23b4924c' stroke-opacity='.13'%3E%3Ccircle cx='0' cy='0' r='32'/%3E%3Ccircle cx='64' cy='0' r='32'/%3E%3Ccircle cx='0' cy='64' r='32'/%3E%3Ccircle cx='64' cy='64' r='32'/%3E%3Ccircle cx='32' cy='32' r='32'/%3E%3C/g%3E%3C/svg%3E")}
a{color:var(--ai)}

/* 見出し：題字と，その下のバロックの飾り（渦巻きとカルトゥーシュ） */
header{color:var(--ivory);background:var(--night);text-align:center;padding:16px 16px 10px}
h1{margin:0 0 4px;font:900 2.2rem/1 var(--font);letter-spacing:.28em;padding-left:.28em}
.flourish{display:block;width:250px;height:25px;margin:0 auto}

/* 歯飾りのコーニスと鎖の区切り */
.cornice{height:12px;background:var(--night) repeating-linear-gradient(90deg,rgba(216,192,138,.6) 0 7px,transparent 7px 12px) 0 3px/100% 6px no-repeat;
  border-top:1px solid rgba(216,192,138,.6);border-bottom:1px solid rgba(216,192,138,.6)}
.chain{height:18px;background:var(--ivory) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='36' height='18'%3E%3Cg fill='none' stroke-width='2'%3E%3Crect x='2' y='3' width='28' height='12' rx='6' stroke='%23b4924c'/%3E%3Crect x='20' y='3' width='28' height='12' rx='6' stroke='%23151a2b'/%3E%3Crect x='-16' y='3' width='28' height='12' rx='6' stroke='%23151a2b'/%3E%3C/g%3E%3C/svg%3E") repeat-x center;
  border-bottom:1px solid rgba(21,26,43,.3)}

main{max-width:760px;margin:0 auto;padding:28px 24px 16px}
ul.blocks{list-style:none;margin:0;padding:0}
/* ブロック：二重罫と四隅の鉤 */
.blocks li{--k:var(--gold);position:relative;display:grid;grid-template-columns:56px 1fr auto;column-gap:14px;
  align-items:baseline;margin:0 0 10px;padding:12px 20px 12px 12px;
  border:1px solid rgba(180,146,76,.7);
  background:
    linear-gradient(var(--k),var(--k)) left 4px top 4px/10px 2px,
    linear-gradient(var(--k),var(--k)) left 4px top 4px/2px 10px,
    linear-gradient(var(--k),var(--k)) right 4px top 4px/10px 2px,
    linear-gradient(var(--k),var(--k)) right 4px top 4px/2px 10px,
    linear-gradient(var(--k),var(--k)) left 4px bottom 4px/10px 2px,
    linear-gradient(var(--k),var(--k)) left 4px bottom 4px/2px 10px,
    linear-gradient(var(--k),var(--k)) right 4px bottom 4px/10px 2px,
    linear-gradient(var(--k),var(--k)) right 4px bottom 4px/2px 10px,
    var(--ivory);
  background-repeat:no-repeat;
  box-shadow:inset 0 0 0 4px var(--ivory),inset 0 0 0 5px rgba(180,146,76,.3),0 2px 8px rgba(21,26,43,.06);
  transition:border-color .2s}
.blocks li:hover{--k:var(--wine);border-color:var(--wine)}
.blocks li:last-child{margin-bottom:0}
.no{grid-row:1/span 2;align-self:center;text-align:center;font:700 1.15rem/1 var(--font);
  letter-spacing:.06em;color:var(--wine);padding-right:4px}
.no small{display:block;font:500 .55rem/1 var(--font);letter-spacing:.24em;color:var(--mute);margin-bottom:.45em}
.blocks a{font:700 1.05rem/1.45 var(--font);color:var(--night);text-decoration:none}
.blocks a::after{content:"";position:absolute;inset:0}
.blocks a:hover{color:var(--wine)}
time{font:400 .8rem var(--font);letter-spacing:.08em;color:var(--mute);white-space:nowrap}
.blocks p{grid-column:2/-1;margin:.15em 0 0;color:var(--mute);font-size:.86rem;line-height:1.6}

.note{margin:40px 0 0;padding:24px 28px;font-size:.88rem;color:#3d4150;position:relative;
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
  .blocks li{grid-template-columns:44px 1fr;padding:10px 12px 10px 8px;column-gap:10px}
  time{grid-column:2;grid-row:2;font-size:.75rem}
  .blocks p{grid-row:3}
  .no{grid-row:1/span 3;font-size:.95rem;padding-right:4px}
}

</style></head><body>
<header><h1>Tips</h1>
<svg class="flourish" viewBox="0 0 300 30" aria-hidden="true"><g fill="none" stroke="#d8c08a" stroke-width="1.1" stroke-linecap="round">
<g id="fl"><path d="M138,15H46"/><path d="M138,15C126,15 122,5 112,7C104,9 105,19 113,18C118,17 117,11 113,12"/><path d="M138,15C128,19 120,25 108,23"/><path d="M76,15C68,15 64,22 58,21C53,20 54,14 59,15"/><path d="M46,15L40,12L34,15L40,18Z" fill="#d8c08a"/><circle cx="26" cy="15" r="1.6" fill="#d8c08a" stroke="none"/></g>
<use href="#fl" transform="translate(300,0) scale(-1,1)"/>
<ellipse cx="150" cy="15" rx="8" ry="11"/><path d="M150,9L154,15L150,21L146,15Z" fill="#d8c08a" stroke="none"/></g></svg>
</header>
<div class="cornice" aria-hidden="true"></div>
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

html_out = TEMPLATE.replace("@@ROWS@@", rows)
(root / "index.html").write_text(html_out, encoding="utf-8")
print(f"index.html: {len(items)} articles")

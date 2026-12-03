#!/usr/bin/env python3
"""profile.yaml（名前・実績・プロジェクト）と template.html（デザイン）から
ポートフォリオの index.html（日本語）と en/index.html（英語）を作る。

    python3 build_portfolio.py

profile.yaml は git に載せない（.gitignore）。初めて使うときは見本から作る：
    cp profile.example.yaml profile.yaml

PyYAML が必要（pip install pyyaml）。"""
import html
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML が見つからない：pip install pyyaml")

HERE = Path(__file__).parent

UI = {
    "ja": dict(nav_label="サイト", dark_label="ダークモード", root="", site="../", alt_lang="en", alt_href="en/",
               lang_switch='<b>JA</b>/<a href="en/" hreflang="en" lang="en">EN</a>', tips_hreflang="",
               focus="現在取り組んでいること", interests="研究関心",
               research=("研究実績", "Research"), projects=("プロジェクト", "Projects"), tips=("Tips", "Notes"),
               refereed="査読あり", sep="，", end="．", interest_sep="，",
               links=dict(doi="DOI", url="リンク", pdf="PDF", slides="スライド", code="コード")),
    "en": dict(nav_label="Site", dark_label="Dark mode", root="../", site="../../", alt_lang="ja", alt_href="../",
               lang_switch='<a href="../" hreflang="ja" lang="ja">JA</a>/<b>EN</b>', tips_hreflang=' hreflang="ja"',
               focus="Current focus", interests="Research interests",
               research=("Research", "Publications"), projects=("Projects", "Works"), tips=("Tips", "Notes"),
               refereed="Refereed", sep=", ", end=".", interest_sep=", ",
               links=dict(doi="DOI", url="Link", pdf="PDF", slides="Slides", code="Code")),
}
MONTHS_EN = "Jan. Feb. Mar. Apr. May Jun. Jul. Aug. Sep. Oct. Nov. Dec.".split()
PUB_KEYS = {"category", "title", "authors", "venue", "volume", "number", "pages", "year", "month",
            "location", "refereed", "award", "note", "doi", "url", "pdf", "slides", "code"}


def loc(v, lang):
    """{ja: …, en: …} ならその言語の値（なければもう一方），文字列などはそのまま。"""
    if isinstance(v, dict):
        return v.get(lang, v.get("ja" if lang == "en" else "en"))
    return v


def esc(v):
    return html.escape(str(v), quote=True)


def cite(p, lang, me):
    """著者．掲載先，巻，号，ページ，開催地，年月．"""
    u = UI[lang]
    head = []
    authors = loc(p.get("authors"), lang)
    if authors:
        names = [f'<em class="me">{esc(a)}</em>' if a in me else esc(a) for a in authors]
        head.append(u["sep"].join(names))
    rest = []
    if p.get("venue"):
        rest.append(esc(loc(p["venue"], lang)))
    if p.get("volume"):
        rest.append(f'Vol.{p["volume"]}' if lang == "ja" else f'vol. {p["volume"]}')
    if p.get("number"):
        rest.append(f'No.{p["number"]}' if lang == "ja" else f'no. {p["number"]}')
    if p.get("pages"):
        pg = str(p["pages"]).replace("--", "–").replace("-", "–")
        dot = "" if lang == "ja" else " "
        rest.append(("pp." if "–" in pg else "p.") + dot + esc(pg))
    if p.get("location"):
        rest.append(esc(loc(p["location"], lang)))
    if p.get("year"):
        m = p.get("month")
        if lang == "ja":
            rest.append(f'{p["year"]}年{m}月' if m else f'{p["year"]}年')
        else:
            rest.append(f'{MONTHS_EN[int(m) - 1]} {p["year"]}' if m else str(p["year"]))
    parts = head + ([u["sep"].join(rest)] if rest else [])
    return (u["end"] if lang == "ja" else ". ").join(parts) + u["end"] if parts else ""


def pub_item(p, lang, me):
    u = UI[lang]
    tags = ""
    if p.get("refereed"):
        tags += f'<span class="tag">{u["refereed"]}</span>'
    if p.get("award"):
        tags += f'<span class="tag award">{esc(loc(p["award"], lang))}</span>'
    if p.get("note"):
        tags += f'<span class="tag">{esc(loc(p["note"], lang))}</span>'
    links = []
    for key, label in u["links"].items():
        if p.get(key):
            href = f'https://doi.org/{p[key]}' if key == "doi" else p[key]
            links.append(f'<a href="{esc(href)}">{label}</a>')
    out = f'<li><b>{esc(loc(p["title"], lang))}{tags}</b>'
    c = cite(p, lang, me)
    if c:
        out += f'<span>{c}</span>'
    if links:
        out += f'<span class="links">{"".join(links)}</span>'
    return out + "</li>"


def check(data):
    cats = {c["key"] for c in data.get("categories", [])}
    for i, p in enumerate(data.get("publications") or [], 1):
        where = f'publications の {i} 件目（{loc(p.get("title"), "ja")}）'
        if "title" not in p or "category" not in p:
            sys.exit(f"{where}：title と category は必須")
        if p["category"] not in cats:
            sys.exit(f'{where}：category "{p["category"]}" が categories にない')
        unknown = set(p) - PUB_KEYS
        if unknown:
            sys.exit(f'{where}：知らない項目 {", ".join(sorted(unknown))}（使える項目は profile.yaml の説明を参照）')


def main_html(data, lang):
    u, pr = UI[lang], data["profile"]
    me = set(pr.get("me") or [])
    h2 = lambda num, label, scene="": (f'<h2>{scene}<span class="num">{num}</span>{label[0]}<small>{label[1]}</small></h2>')
    out = ['<div class="hero">', '<div class="mont" aria-hidden="true"></div>', '<section class="intro">',
           f'<h1>{esc(loc(pr["name"], lang))}</h1>']
    if pr.get("affiliation"):
        out.append(f'<p class="aff">{esc(loc(pr["affiliation"], lang))}</p>')
    if pr.get("intro"):
        out.append(f'<p>{esc(loc(pr["intro"], lang))}</p>')
    dl = []
    if pr.get("focus"):
        dl.append(f'<dt>{u["focus"]}</dt><dd>{esc(loc(pr["focus"], lang))}</dd>')
    if pr.get("interests"):
        dl.append(f'<dt>{u["interests"]}</dt><dd>{u["interest_sep"].join(esc(k) for k in loc(pr["interests"], lang))}</dd>')
    if dl:
        out += ['<dl class="now">', *dl, '</dl>']
    out += ['</section>', '', h2("01", u["research"]), '</div>']

    pubs = sorted(data.get("publications") or [], key=lambda p: (p.get("year", 0), p.get("month", 0)), reverse=True)
    for c in data.get("categories", []):
        items = [p for p in pubs if p["category"] == c["key"]]
        if items:
            out += [f'<h3>{esc(loc(c["label"], lang))}</h3>', '<ul class="items">',
                    *(pub_item(p, lang, me) for p in items), '</ul>']

    out += ['', h2("02", u["projects"], '<span class="scene venice" aria-hidden="true" data-op=".26"></span>'), '<ul class="items">']
    for pj in data.get("projects") or []:
        name = esc(loc(pj["name"], lang))
        if pj.get("url"):
            name = f'<a href="{esc(pj["url"])}">{name}</a>'
        desc = f'<span>{esc(loc(pj["description"], lang))}</span>' if pj.get("description") else ""
        out.append(f'<li><b>{name}</b>{desc}</li>')
    out.append('</ul>')

    out += ['', h2("03", u["tips"], '<span class="scene chambord" aria-hidden="true" data-op=".26"></span>'), '<ul class="items">',
            f'<li><b><a href="{u["site"]}"{u["tips_hreflang"]}>Tips</a></b><span>{esc(loc(data.get("tips", ""), lang))}</span></li>',
            '</ul>']
    return "\n".join(out)


def build():
    src = HERE / "profile.yaml"
    if not src.exists():
        # 見本で黙って作り直すと，公開中のページの名前や実績が仮の値に戻ってしまうので止める
        sys.exit("profile.yaml がない：cp profile.example.yaml profile.yaml で見本から作り，自分の内容を書く")
    data = yaml.safe_load(src.read_text(encoding="utf-8"))
    check(data)
    template = (HERE / "template.html").read_text(encoding="utf-8")
    template = re.sub(r'<!-- ポートフォリオの雛形。.*?-->\n', '', template, count=1)
    pr = data["profile"]
    for lang, path in (("ja", HERE / "index.html"), ("en", HERE / "en" / "index.html")):
        name = loc(pr["name"], lang)
        values = dict(UI[lang], lang=lang, handle=esc(pr["handle"]), github_url=esc(pr.get("github", "")),
                      title=esc(f"{name} | Portfolio"),
                      description=esc(f"{name}のポートフォリオ．" if lang == "ja" else f"Portfolio of {name}."),
                      main=main_html(data, lang))
        page = re.sub(r'\{\{(\w+)\}\}', lambda m: str(values[m.group(1)]), template)
        path.parent.mkdir(exist_ok=True)
        path.write_text(page, encoding="utf-8")
        print(path.relative_to(HERE))


if __name__ == "__main__":
    build()

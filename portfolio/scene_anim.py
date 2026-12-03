"""背景の場面（SVG）に共通の小さな動き：鳥の羽ばたき，群れの漂い，舟の上下と移動，波の揺れ。
SVG を背景画像として読み込んでも CSS アニメーションは動く。視差効果を減らす設定では止める。"""

STYLE = """<style>
.bird{transform-box:fill-box;transform-origin:center;animation:flap 1.5s ease-in-out infinite}
@keyframes flap{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.3)}}
.flock{animation:wander 24s ease-in-out infinite alternate}
@keyframes wander{to{transform:translate(-46px,-10px)}}
.flock2{animation:wander2 30s ease-in-out infinite alternate}
@keyframes wander2{to{transform:translate(40px,-6px)}}
.bob{animation:bob 4s ease-in-out infinite}
.bob2{animation:bob 5.5s ease-in-out -2s infinite}
@keyframes bob{50%{transform:translateY(1.8px)}}
.shimmer{animation:shimmer 10s ease-in-out infinite}
@keyframes shimmer{50%{transform:translateX(14px)}}
.go-left{animation:goleft 28s linear -11s infinite}
@keyframes goleft{0%{transform:translate(80px,18px);opacity:0}12%,88%{opacity:1}100%{transform:translate(-80px,-18px);opacity:0}}
.go-right{animation:goright 36s linear -15s infinite}
@keyframes goright{0%{transform:translate(-50px,2px);opacity:0}12%,88%{opacity:1}100%{transform:translate(60px,-4px);opacity:0}}
.go-slow{animation:goslow 44s linear -20s infinite}
@keyframes goslow{0%{transform:translate(40px,0);opacity:0}10%,90%{opacity:1}100%{transform:translate(-60px,0);opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def bird(x, y, s=1.0, delay=0.0):
    """翼を広げた海鳥（翼幅 40×s）。羽ばたきの位相を delay でずらす。"""
    return (f'<path class="bird" style="animation-delay:{delay}s" '
            f'd="M{x-20*s:.1f},{y}q{10*s:.1f},{-10*s:.1f} {20*s:.1f},0q{10*s:.1f},{-10*s:.1f} {20*s:.1f},0"/>')


def flock(birds, cls="flock", color="#6f6c66", width=2.4):
    return (f'<g class="{cls}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round">' + "".join(bird(*b) for b in birds) + "</g>")

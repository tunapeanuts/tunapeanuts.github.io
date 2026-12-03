# 記事の文体
新しい記事は `articles/permit2.html` の口調と読点に合わせる．

読点「，」の方針:
- 打つ: 話の切り出し（まず，例えば，ただし）／並列／主節の前の節の後ろ（〜していると，〜する場合，〜ため，）／主題の「では，」の後ろ
- 打たない: 修飾語の間（「Uniswapが開発したERC-20」など）

# 記事の体裁
- 見出し上の分類ラベル（eyebrow）は付けない．
- フッターは次の定型文にする: 本記事は筆者の理解に基づく整理であり，内容の正確性を保証するものではない．実装の詳細は参考資料や公式ドキュメントで確認してほしい．
- 記事の装飾は共通の `articles/theme.css` で行う．新しい記事も `</style>` の直後に `<link rel="stylesheet" href="theme.css">` を入れる．
- 新しい記事は上記の読点・体裁を適用して仕上げる．

# ポートフォリオ
- `portfolio/index.html` と `portfolio/en/index.html` は生成物．名前・実績・プロジェクトは `portfolio/profile.yaml`（git に載せない．見本は `profile.example.yaml`），デザインは `portfolio/template.html` を直し，`portfolio/` で `python3 build_portfolio.py` を実行する．

# typst-fletcher-diagram

IBM Bob 用のスキルです。[Typst](https://github.com/typst/typst) と [Fletcher](https://typst.app/universe/package/fletcher) パッケージを使って、コンポーネントの配置や間隔を精密に制御した **アーキテクチャ図・システム構成図・フロー図** を、余白を自動トリミングしたベクター PDF として生成し、PNG 化して視覚的に検証します。

- グリッド座標による配置制御と、グループ枠（VPC・サーバ境界など）の正しい記述
- コンポーネントボックス・詳細リスト付きボックス・矢印スタイルのヘルパー関数
- スライドと調和するカラーパレット

単独でも使えますが、スライド生成スキル [latex-ppt-slide](https://github.com/matsumon-development/latex-ppt-slide) から図のパーツ作成として呼び出されることを想定しています。

## インストール

プロジェクトの `.bob/skills/` 配下に配置します。

```bash
# git submodule で導入する場合
git submodule add https://github.com/matsumon-development/typst-fletcher-diagram.git .bob/skills/typst-fletcher-diagram

# 単純にコピーする場合
git clone https://github.com/matsumon-development/typst-fletcher-diagram.git .bob/skills/typst-fletcher-diagram
```

## 必要なツール

| ツール | 用途 |
| --- | --- |
| [Typst](https://github.com/typst/typst) | 図のコンパイル（Fletcher は初回コンパイル時に自動ダウンロード） |
| Poppler（`pdftoppm`） | PDF → PNG 変換（視覚チェック） |
| 日本語フォント | ヒラギノ角ゴ（macOS）/ Noto Sans CJK JP（Linux）/ Yu Gothic（Windows）のいずれか |

```bash
# macOS
brew install typst poppler

# Ubuntu / Debian
sudo apt install -y poppler-utils fonts-noto-cjk
# Typst: https://github.com/typst/typst/releases
```

## 使い方

Bob に次のように依頼すると、このスキルが使われます。

- 「アーキテクチャ図を描いて」
- 「Typst でシステム構成図を作って」

成果物は `figures/<diagram_name>.typ` と `figures/<diagram_name>.pdf` です。

## License

[MIT](LICENSE)

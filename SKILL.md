---
name: typst-fletcher-diagram
description: Typst と Fletcher パッケージを用いて、コンポーネント配置や間隔を精密に制御したアーキテクチャ図・システム構成図・フロー図（ベクターPDF / PNG）を生成・視覚検証する。他のスキル（LaTeXスライド生成など）から図のパーツ作成として呼び出された場合や、「アーキテクチャ図を描いて」「Typstでシステム構成図を作って」と依頼されたときに使用する。
allowed-tools: Read Write Edit Bash(python3 */typst-fletcher-diagram/scripts/*) Bash(python */typst-fletcher-diagram/scripts/*) Bash(py -3 */typst-fletcher-diagram/scripts/*) Bash(typst *) Bash(rm *)
---

# Typst (Fletcher) アーキテクチャ図生成スキル

システムのアーキテクチャ図、コンポーネント図、ネットワーク構成図、処理フロー図を **Typst (`@preview/fletcher:0.5.8`)** で記述し、余白が自動トリミングされた高品質なベクターPDFとして出力する。

## 0. スキルのファイル構成

以下、この `SKILL.md` があるディレクトリを `<skill_dir>` と書く（Claude Code ではスキル読み込み時に示されるベースディレクトリ。分からない場合は `.bob/skills/typst-fletcher-diagram`、`~/.bob/skills/typst-fletcher-diagram`、`~/.claude/skills/typst-fletcher-diagram` の順に探す）。

| パス | 内容 | 使い方 |
| --- | --- | --- |
| `<skill_dir>/assets/fletcher-base.typ` | ページ設定・色・ヘルパー関数・矢印スタイル | `init.py` が図と同じディレクトリにコピーする。`#import` して使う。**編集しない** |
| `<skill_dir>/assets/diagram-template.typ` | 図の雛形（クライアント・アプリ・DB・VPC の例） | `init.py` が `figures/<diagram_name>.typ` としてコピーする。それを書き換える |
| `<skill_dir>/scripts/init.py` | テンプレートのコピー（既存の図は上書きしない） | 「4. 実行ワークフロー」の手順 1 で実行する |
| `<skill_dir>/scripts/build.py` | コンパイル → 寸法・実効文字サイズの報告 → PNG 化（PNG も Typst で出力） | 「4. 実行ワークフロー」で実行する |
| `<skill_dir>/scripts/doctor.py` | 依存ツール・日本語フォントの確認と雛形の試しビルド | コンパイルが環境の問題で失敗したときに実行する |

スクリプトは Python 3.9 以降（標準ライブラリのみ）で動く。**Python の仮想環境は用意しない**。仮想環境の作成や `pip install` は不要なので行わず、PATH にある Python でそのまま実行する。以下のコマンド例の `python3` は、Windows では `python`（見つからない場合は `py -3`）に読み替える。

---

## 1. レイアウト・作図の設計原則

1. **余白自動フィット（LaTeX / 資料埋め込み対応）**
   - `fletcher-base.typ` の `#show: diagram-page` が `#set page(width: auto, height: auto, margin: 8pt)` を設定し、図のサイズにぴったり合ったPDFを出力する。
2. **グリッド座標による精密な距離制御**
   - `diagram(spacing: (横間隔, 縦間隔))` で全体の疎密を制御し、各 `node((x, y), ...)` の座標値（小数指定可）でコンポーネント同士の距離を意図通りに近づけたり離したりする。
3. **グループ枠（VPC・サーバ・境界）の正しい記述**
   - 複数ノードを囲む外枠は `node(enclose: (<node1>, <node2>), ..group-style, ...)` を使用する。
   - **重要**: `group-style` を使わずに書く場合も `snap: false` を必ず指定すること（省略すると内部ノードへの矢印が外枠に吸われて接続が崩れる）。
4. **ラベルと枠線の衝突回避**
   - 矢印上のラベルが境界線やノード枠に重なる場合は、`edge(..., label-pos: 0.65, label-side: left)` のように `label-pos`（`0.0〜1.0`）と `label-side`（`left` / `right` / `center`）を数値で微調整する。
5. **スライドと調和するカラーパレット**
   - 枠線・文字: ダークスレート（`#1E293B` / `#334155`）
   - コンポーネント背景: ソフトブルーグレー（`#D8E2EC`）
   - グループ境界背景: ライトスレート（`#E5E9F0`）
   - アクセント強調: ビジネスブルー（`#1D4ED8`）。呼び出し元から別の色を指定された場合は、`#import` の後で `#let c-accent = rgb("#XXXXXX")` と上書きする。

---

## 2. テンプレート（`assets/`）

新規作図時は、テンプレートを `figures/` にコピーして始める。ヘルパー関数を自分で書き起こさない。

```bash
python3 <skill_dir>/scripts/init.py figures/<diagram_name>.typ
```

- `figures/` が無ければ作る。`fletcher-base.typ` は常に最新版になり（古ければ置き換える）、`<diagram_name>.typ` が既にある場合は上書きしない。

- 図の `.typ` の冒頭は次の2行でよい。fletcher の `diagram` / `node` / `edge` も `fletcher-base.typ` 経由で読み込まれる。
  ```typst
  #import "fletcher-base.typ": *
  #show: diagram-page
  ```
- **`fletcher-base.typ` は編集しない**。1つの図だけで使う部品や色の上書きは、図の `.typ` 側に書く。
- `fletcher-base.typ` が提供するもの:

| 名前 | 用途 |
| --- | --- |
| `diagram-page` | ページ・文字の設定（`#show: diagram-page` で使う。本文 `8.5pt`） |
| `comp-box(stereotype, title, width: auto, fill: c-comp-bg)` | 汎用コンポーネントボックス。`stereotype` は `"<<component>>"` などか `none` |
| `detail-box(header-sub, title, items, width: 13em)` | 見出しと箇条書きの2段構成ボックス。`items` は `([項目1], [項目2])` |
| `edge-label(main, sub: none)` | 矢印ラベル（2行目を `sub` に） |
| `group-style` / `group-label(body)` | グループ枠のスタイル（`snap: false` を含む）と、枠内の見出し |
| `solid-arrow` / `offers-arrow` / `use-arrow` | 実線の矢印 / 白抜き三角の矢印 / 破線の矢印 |
| `c-border` / `c-comp-bg` / `c-group-bg` / `c-iface-head` / `c-iface-body` / `c-accent` | 色の定義 |

---

## 3. 作図パターン（記述例）

`diagram-template.typ` の `#diagram(...)` を書き換える（以下は雛形と同じ内容）。ノードには `name: <ラベル>` を付け、矢印・グループ枠はラベルで参照する。

```typst
#diagram(
  spacing: (34pt, 26pt),
  node-stroke: none,

  // コンポーネント（横並びは x 座標、階層は y 座標で表す。小数も可）
  // スライドの配置枠（横長）に合わせて横一列に並べ、矢印ラベルの入る区間は x を1つ空けて広げている
  node((0, 0), comp-box("<<client>>", [Web ブラウザ]), name: <client>),
  node((2, 0), comp-box("<<component>>", [アプリサーバ]), name: <app>),
  node((3, 0), detail-box("<<component>>", [データベース], ([PostgreSQL 16], [日次バックアップ])), name: <db>),

  // グループ枠（group-style に snap: false が含まれる）
  node(enclose: (<app>, <db>), ..group-style, align(top + left, group-label[VPC])),

  // 矢印（ラベルがグループ枠と重なる場合は label-pos / label-side で逃がす）
  edge(<client>, <app>, edge-label([HTTPS], sub: [REST API]), ..solid-arrow, label-side: left, label-pos: 0.45),
  edge(<app>, <db>, edge-label([SQL]), ..use-arrow, label-side: left),
)
```

- 横並びのコンポーネントは `x` 座標、階層（クライアント → アプリ → DB など）は `y` 座標で表現する。
- 呼び出し元から配置枠（例：`135mm × 47mm`、`85mm × 47mm`）を指定された場合は、その**縦横比**に合うようにノードの配置（横長 / 縦長）と `spacing` を決める。縦横比が大きく異なると、スライドに埋め込んだときに文字が小さくなる。`build.py --target` で実効サイズを確認できる。

---

## 4. 実行ワークフロー（ビルド・視覚セルフチェック）

作図後は、**必ず以下の全ステップを実行してから完了報告（または呼び出し元への返却）を行うこと**。

1. **ソースの作成**
   - 「2. テンプレート」の `init.py` で `figures/fletcher-base.typ` と `figures/<diagram_name>.typ` を用意する。
   - 呼び出し元から渡されたコンポーネント・インタフェース・矢印ラベル・グループ枠・凡例をすべて反映する。
2. **ビルド**
   ```bash
   python3 <skill_dir>/scripts/build.py --target 135x47 figures/<diagram_name>.typ
   ```
   - `--target` には呼び出し元から指定された配置枠（mm）を渡す。指定が無い単独利用の場合は省略してよい。
   - コンパイル、寸法の報告、`figures/<diagram_name>_preview.png` の生成までを行う。フォールバック候補の `unknown font family` 警告は自動で除外される。
   - 終了コード `1`（コンパイル失敗）: 表示された `error:` を修正して再実行する。`typst` が見つからない、パッケージを取得できないなど環境の問題に見える場合は `python3 <skill_dir>/scripts/doctor.py` を実行して原因を確かめ、ユーザーに伝える。
   - スクリプトが `Operation not permitted` で読めない場合は、Antigravity CLI などのサンドボックスで外部のパスへのアクセスが遮断されている。回避策を探し続けず、`~/.bob/skills` を許可して起動し直すよう（Antigravity CLI では `agy --add-dir ~/.bob/skills`）ユーザーに伝える。初回に Fletcher をダウンロードできない場合はネットワークが遮断されているので、1回だけサンドボックス外での実行を許可してもらう。
   - 終了コード `2`（警告あり）: 内容に応じて修正する。
     - 「文字が小さすぎます」: 配置枠に収めると本文が 7pt 未満になる。ノードの配置を枠の縦横比に近づける（横に長すぎるなら2段に折り返す）、`spacing` を詰める、ノードを減らす。
     - 「日本語フォントが1つも見つかりません」: ユーザーにフォントの導入を依頼する。
3. **視覚レイアウト検査（必須）**
   - `Read` ツールで `figures/<diagram_name>_preview.png` を開き、以下をチェックする：
     - 矢印ラベルがノード枠・グループ枠と重なっていないか
     - グループ枠が内部のノードをすべて囲んでいるか、矢印が枠ではなく目的のノードに接続しているか
     - 日本語が豆腐（□）になっていないか
   - 問題があれば `.typ` を修正し、手順 2 から繰り返して解消を確認する。
4. **クリーンアップと返却**
   ```bash
   python3 <skill_dir>/scripts/build.py --clean figures/<diagram_name>.typ
   ```
   - プレビュー PNG を削除し、`figures/fletcher-base.typ`・`figures/<diagram_name>.typ`・`figures/<diagram_name>.pdf` を残す。
   - 呼び出し元には、生成したファイルのパスと、`build.py` が報告した寸法・配置枠での実効文字サイズを伝える。

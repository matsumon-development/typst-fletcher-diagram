---
name: typst-fletcher-diagram
description: Typst と Fletcher パッケージを用いて、コンポーネント配置や間隔を精密に制御したアーキテクチャ図・システム構成図・フロー図（ベクターPDF / PNG）を生成・視覚検証する。他のスキル（LaTeXスライド生成など）から図のパーツ作成として呼び出された場合や、「アーキテクチャ図を描いて」「Typstでシステム構成図を作って」と依頼されたときに使用する。
allowed-tools: Read Write Edit Bash(typst *) Bash(pdftoppm *) Bash(mkdir *) Bash(rm *)
---

# Typst (Fletcher) アーキテクチャ図生成スキル

システムのアーキテクチャ図、コンポーネント図、ネットワーク構成図、処理フロー図を **Typst (`@preview/fletcher:0.5.8`)** で記述し、余白が自動トリミングされた高品質なベクターPDFとして出力する。

## 1. レイアウト・作図の設計原則

1. **余白自動フィット（LaTeX / 資料埋め込み対応）**
   - 必ず `#set page(width: auto, height: auto, margin: 8pt)` を指定し、図のサイズにぴったり合ったPDFを出力する。
2. **グリッド座標による精密な距離制御**
   - `diagram(spacing: (横間隔, 縦間隔))` で全体の疎密を制御し、各 `node((x, y), ...)` の座標値（小数指定可）でコンポーネント同士の距離を意図通りに近づけたり離したりする。
3. **グループ枠（VPC・サーバ・境界）の正しい記述**
   - 複数ノードを囲む外枠は `node(enclose: (<node1>, <node2>), snap: false, layer: -1, ...)` を使用する。
   - **重要**: `snap: false` を必ず指定すること（省略すると内部ノードへの矢印が外枠に吸われて接続が崩れる）。
4. **ラベルと枠線の衝突回避**
   - 矢印上のラベルが境界線やノード枠に重なる場合は、`edge(..., label-pos: 0.65, label-side: left)` のように `label-pos`（`0.0〜1.0`）と `label-side`（`left` / `right` / `center`）を数値で微調整する。
5. **スライドと調和するカラーパレット**
   - 枠線・文字: ダークスレート（`#1E293B` / `#334155`）
   - コンポーネント背景: ソフトブルーグレー（`#D8E2EC`）
   - グループ境界背景: ライトスレート（`#E5E9F0`）
   - アクセント強調: ビジネスブルー（`#1D4ED8`）

---

## 2. ベーステンプレート（Fletcher 標準構成）

新規作図時は以下のヘルパー関数群をベースとして `.typ` ファイルを作成する。

```typst
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge

#set page(width: auto, height: auto, margin: 8pt)
#set text(
  font: ("Hiragino Kaku Gothic ProN", "Noto Sans CJK JP", "Yu Gothic"),
  size: 8.5pt,
  fill: rgb("#1E293B"),
)

// カラー定義
#let c-border = rgb("#334155")
#let c-comp-bg = rgb("#D8E2EC")
#let c-group-bg = rgb("#E5E9F0")
#let c-iface-head = rgb("#CBD5E1")
#let c-iface-body = rgb("#F8FAFC")
#let c-accent = rgb("#1D4ED8")

// 汎用コンポーネントボックス
#let comp-box(stereotype, title, width: auto, fill: c-comp-bg, inset: (x: 11pt, y: 7pt)) = {
  box(
    width: width,
    fill: fill,
    stroke: 0.75pt + c-border,
    radius: 2pt,
    inset: inset,
    align(center)[
      #if stereotype != none [
        #text(size: 7pt, fill: rgb("#475569"))[#stereotype]\
        #v(1pt)
      ]
      #text(size: 9pt, weight: "bold")[#title]
    ],
  )
}

// 2段構成ボックス（インタフェース・詳細リスト付きノード用）
#let detail-box(header-sub, title, items, width: 13em) = {
  box(
    width: width,
    stroke: 0.75pt + c-border,
    radius: 2pt,
    clip: true,
    stack(
      dir: ttb,
      block(
        width: 100%,
        fill: c-iface-head,
        inset: (x: 6pt, y: 4.5pt),
        align(center)[
          #if header-sub != none [
            #text(size: 7pt)[#header-sub]\
            #v(1pt)
          ]
          #text(size: 8.5pt, weight: "bold")[#title]
        ],
      ),
      line(length: 100%, stroke: 0.75pt + c-border),
      block(
        width: 100%,
        fill: c-iface-body,
        inset: (x: 7pt, y: 5.5pt),
        align(left)[
          #set text(size: 7.5pt)
          #set par(leading: 0.42em)
          #list(marker: [・], tight: true, body-indent: 0.25em, ..items)
        ],
      ),
    ),
  )
}

// 矢印ラベル整形
#let edge-label(main, sub: none) = align(center)[
  #set text(size: 7.5pt)
  #set par(leading: 0.35em)
  #main
  #if sub != none [\ #sub]
]

// 代表的な矢印スタイル
#let solid-arrow = (stroke: (paint: c-border, thickness: 0.8pt), marks: (none, ">"))
#let offers-arrow = (stroke: (paint: c-border, thickness: 0.8pt), marks: (none, "|>"))
#let use-arrow = (stroke: (paint: c-border, thickness: 0.8pt, dash: "dashed"), marks: (none, ">"))
```

---

## 3. 作図パターン（記述例）

ベーステンプレートの後ろに `#diagram(...)` を記述する。ノードには `name: <ラベル>` を付け、矢印・グループ枠はラベルで参照する。

```typst
#diagram(
  spacing: (34pt, 26pt),
  node-stroke: none,

  // コンポーネント
  node((0, 0), comp-box("<<client>>", [Web ブラウザ]), name: <client>),
  node((2, 0), comp-box("<<component>>", [アプリサーバ]), name: <app>),
  node((2, 1.3), detail-box("<<component>>", [データベース], ([PostgreSQL 16], [日次バックアップ])), name: <db>),

  // グループ枠（snap: false 必須）
  node(
    enclose: (<app>, <db>), snap: false, layer: -1,
    fill: c-group-bg,
    stroke: (paint: c-border, thickness: 0.6pt, dash: "dashed"),
    inset: 10pt, corner-radius: 3pt,
    align(top + right, text(size: 7.5pt, weight: "bold")[VPC]),
  ),

  // 矢印（ラベルがグループ枠と重なる場合は label-pos で逃がす）
  edge(<client>, <app>, edge-label([HTTPS], sub: [REST API]), ..solid-arrow, label-side: left, label-pos: 0.4),
  edge(<app>, <db>, edge-label([SQL]), ..use-arrow, label-side: right),
)
```

- 横並びのコンポーネントは `x` 座標、階層（クライアント → アプリ → DB など）は `y` 座標で表現する。
- 呼び出し元から目標サイズ（例：`135mm × 54mm`、`88mm × 54mm`）を指定された場合は、その**縦横比**に合うようにノードの配置（横長 / 縦長）と `spacing` を決める。縦横比が大きく異なると、スライドに埋め込んだときに文字が小さくなる。

---

## 4. 実行ワークフロー（ビルド・視覚セルフチェック）

作図後は、**必ず以下の全ステップを実行してから完了報告（または呼び出し元への返却）を行うこと**。

1. **ソースの作成**
   - 出力先ディレクトリを作成し（`mkdir -p figures`）、`figures/<diagram_name>.typ` を作成する。
   - 呼び出し元から渡されたコンポーネント・インタフェース・矢印ラベル・グループ枠・凡例をすべて反映する。
2. **コンパイル**
   ```bash
   typst compile figures/<diagram_name>.typ figures/<diagram_name>.pdf
   ```
   - `error:` が出た場合は修正して再コンパイルする。
   - `warning: unknown font family` は、フォールバック候補のうち未インストールのフォントへの警告なので、いずれか1つが使えていれば無視してよい。
3. **画像化と視覚レイアウト検査（必須）**
   ```bash
   pdftoppm -png -r 200 -singlefile figures/<diagram_name>.pdf figures/<diagram_name>_preview
   ```
   - `Read` ツールで `figures/<diagram_name>_preview.png` を開き、以下をチェックする：
     - 矢印ラベルがノード枠・グループ枠と重なっていないか
     - グループ枠が内部のノードをすべて囲んでいるか、矢印が枠ではなく目的のノードに接続しているか
     - 日本語が豆腐（□）になっていないか
     - 縦横比が目標サイズと大きく乖離していないか
   - 問題があれば `.typ` を修正し、再コンパイル・再画像化して解消を確認する。
4. **クリーンアップと返却**
   - `figures/<diagram_name>_preview.png` を削除し、`figures/<diagram_name>.typ` と `figures/<diagram_name>.pdf` を残す。
   - 呼び出し元には、生成したファイルのパスと図の実寸（縦横比）を伝える。

// fletcher-base.typ — 図の共通定義（typst-fletcher-diagram スキル）
//
// 使い方（図の .typ と同じディレクトリにこのファイルを置く）:
//   #import "fletcher-base.typ": *
//   #show: diagram-page
//   #diagram(...)
//
// fletcher の diagram / node / edge もこのファイル経由で読み込まれる。
// アクセント色を変える場合は、import の後で `#let c-accent = rgb("#0F766E")` のように上書きする。

#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge

// ページ・文字の設定（余白を自動トリミングした PDF にする）
#let diagram-page(body) = {
  set page(width: auto, height: auto, margin: 8pt)
  set text(
    font: ("Hiragino Kaku Gothic ProN", "Noto Sans CJK JP", "Yu Gothic"),
    size: 8.5pt,
    fill: rgb("#1E293B"),
  )
  body
}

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

// グループ枠（VPC・サーバ境界など）の標準スタイル。
// node(enclose: (...), ..group-style, align(top + right, group-label[VPC])) のように使う。
// snap: false を含む（省略すると内部ノードへの矢印が外枠に吸われる）
#let group-style = (
  snap: false,
  layer: -1,
  fill: c-group-bg,
  stroke: (paint: c-border, thickness: 0.6pt, dash: "dashed"),
  inset: 10pt,
  corner-radius: 3pt,
)
#let group-label(body) = text(size: 7.5pt, weight: "bold", body)

// 代表的な矢印スタイル
#let solid-arrow = (stroke: (paint: c-border, thickness: 0.8pt), marks: (none, ">"))
#let offers-arrow = (stroke: (paint: c-border, thickness: 0.8pt), marks: (none, "|>"))
#let use-arrow = (stroke: (paint: c-border, thickness: 0.8pt, dash: "dashed"), marks: (none, ">"))

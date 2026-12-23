// diagram-template.typ — typst-fletcher-diagram スキルの雛形
// figures/<diagram_name>.typ としてコピーし、内容に合わせて書き換える。
// 同じディレクトリに fletcher-base.typ が必要。
#import "fletcher-base.typ": *
#show: diagram-page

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

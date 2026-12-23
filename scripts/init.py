#!/usr/bin/env python3
"""図のテンプレートをコピーする（typst-fletcher-diagram スキル）。

使い方:
  python3 init.py <figures/name.typ>
  （Windows では python3 の代わりに python または py -3）

- 出力先ディレクトリ（例: figures/）が無ければ作る。
- fletcher-base.typ: 同じディレクトリにコピーする。既にあって内容が古い場合は最新版で置き換える
  （fletcher-base.typ は編集しない前提のファイル）。
- <name>.typ: diagram-template.typ をコピーする。既にある場合は上書きしない。
"""
from __future__ import annotations

import filecmp
import io
import os
import shutil
import sys

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper) and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 2 or sys.argv[1].startswith("-") or not sys.argv[1].endswith(".typ"):
        print(__doc__)
        return 64
    typ = os.path.abspath(sys.argv[1])
    work = os.path.dirname(typ)
    os.makedirs(work, exist_ok=True)

    base_src, base = os.path.join(ASSETS, "fletcher-base.typ"), os.path.join(work, "fletcher-base.typ")
    if not os.path.exists(base):
        shutil.copyfile(base_src, base)
        print(f"コピーしました: {base}")
    elif not filecmp.cmp(base_src, base, shallow=False):
        shutil.copyfile(base_src, base)
        print(f"最新版で置き換えました: {base}")
    else:
        print(f"最新です: {base}")

    if os.path.exists(typ):
        print(f"既にあるので上書きしません: {typ}")
    else:
        shutil.copyfile(os.path.join(ASSETS, "diagram-template.typ"), typ)
        print(f"コピーしました: {typ}（雛形。内容に合わせて書き換える）")
    return 0


if __name__ == "__main__":
    sys.exit(main())

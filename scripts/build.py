#!/usr/bin/env python3
"""図の .typ をコンパイルし、寸法の報告と PNG 化を行う（typst-fletcher-diagram スキル）。

使い方:
  python3 build.py [--target WxH] [--dpi N] [--no-preview] <figures/name.typ>
  python3 build.py --clean <figures/name.typ>      プレビュー PNG を削除
  （Windows では python3 の代わりに python または py -3）

  --target 135x47  配置枠（mm）。枠に収めたときの倍率と、本文 8.5pt の実効サイズを表示する

終了コード:
  0  成功・警告なし
  1  コンパイル失敗（エラー内容を表示）
  2  成功・要確認の警告あり（Typst の警告、日本語フォントなし、枠に収めると文字が小さすぎる/大きすぎる）
  64 引数の誤り

Python 3.9 以降の標準ライブラリだけで動く（macOS / Windows / Linux）。PNG 化も Typst で行う。
"""
from __future__ import annotations

import argparse
import io
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

BODY_PT = 8.5        # fletcher-base.typ の本文サイズ
MIN_PT, MAX_PT = 7.0, 11.0
JP_FONTS = 3         # fletcher-base.typ のフォールバック候補の数


def setup_stdout() -> None:
    # パイプ出力（エージェントが読む場合）は UTF-8 にする。Windows の既定（cp932）だと文字化けするため
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper) and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors="replace")


def typst(*args: str) -> tuple[int, str]:
    p = subprocess.run(["typst", *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", errors="replace")


def png_size(path: str) -> tuple[int, int]:
    """PNG の IHDR から幅・高さ（px）を読む。"""
    with open(path, "rb") as f:
        head = f.read(24)
    w, h = struct.unpack(">II", head[16:24])
    return int(w), int(h)


def parse_target(s: str | None) -> tuple[float, float] | None:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)", s or "")
    return (float(m.group(1)), float(m.group(2))) if m else None


def main() -> None:
    setup_stdout()
    ap = argparse.ArgumentParser(description="図の .typ をコンパイルし、寸法の報告と PNG 化を行う")
    ap.add_argument("src", help="コンパイルする .typ ファイル")
    ap.add_argument("--target", help="配置枠（mm）。例: 135x47")
    ap.add_argument("--dpi", type=int, default=200, help="プレビュー PNG の解像度（既定 200）")
    ap.add_argument("--no-preview", action="store_true", help="プレビュー PNG を残さない")
    ap.add_argument("--clean", action="store_true", help="プレビュー PNG を削除する")
    try:
        args = ap.parse_args()
    except SystemExit as e:
        sys.exit(0 if e.code == 0 else 64)

    if not os.path.isfile(args.src):
        print(f"ファイルが見つかりません: {args.src}", file=sys.stderr)
        sys.exit(64)
    target = None
    if args.target:
        target = parse_target(args.target)
        if target is None:
            print("--target は 135x47 のように「幅x高さ」（mm）で指定してください", file=sys.stderr)
            sys.exit(64)

    src = os.path.abspath(args.src)
    stem = os.path.splitext(src)[0]
    pdf, png = stem + ".pdf", stem + "_preview.png"

    if args.clean:
        if os.path.exists(png):
            os.remove(png)
        print(f"削除しました: {png}")
        sys.exit(0)

    if not shutil.which("typst"):
        print("typst が見つかりません（macOS: brew install typst / Windows: winget install --id Typst.Typst）",
              file=sys.stderr)
        sys.exit(1)

    print(f"== コンパイル: {os.path.basename(src)}")
    code, out = typst("compile", src, pdf)
    if code != 0:
        print("!! コンパイル失敗:")
        print("\n".join(out.splitlines()[:60]))
        sys.exit(1)
    print(f"OK: {pdf}")
    result = 0

    # 警告を段落（空行区切り）ごとに分け、フォントのフォールバック候補に関する警告は除く
    blocks = [b for b in re.split(r"\n\s*\n", out) if "warning:" in b]
    other = [b for b in blocks if "unknown font family" not in b]
    missing = set(re.findall(r"unknown font family: ([^\n]+)", out))
    if other:
        print("!! Typst の警告:")
        print("\n\n".join(other))
        result = 2
    if len(missing) >= JP_FONTS:
        print("!! 日本語フォント（Hiragino / Noto Sans CJK JP / Yu Gothic）が1つも見つかりません。日本語が豆腐（□）になります")
        result = 2

    # PNG も Typst で出力し、その画素数から寸法を求める
    tmpdir = None
    out_png = png
    if args.no_preview:
        tmpdir = tempfile.mkdtemp()
        out_png = os.path.join(tmpdir, "size.png")
    code, msg = typst("compile", src, out_png, "--ppi", str(args.dpi))
    if code != 0:
        print("!! PNG 化に失敗しました:")
        print(msg)
        sys.exit(1)
    wpx, hpx = png_size(out_png)
    if tmpdir:
        shutil.rmtree(tmpdir, ignore_errors=True)

    w, h = wpx / args.dpi * 25.4, hpx / args.dpi * 25.4
    print(f"寸法: {w:.0f}mm × {h:.0f}mm（縦横比 {w / h:.2f} : 1）")
    if target:
        tw, th = target
        s = min(tw / w, th / h)
        eff = BODY_PT * s
        print(f"配置枠 {args.target.replace('x', 'mm × ')}mm に収めた場合: 倍率 {s:.2f}、本文 {BODY_PT}pt → 約 {eff:.1f}pt")
        if eff < MIN_PT:
            print(f"!! 文字が小さすぎます。ノードを減らす・配置を枠の縦横比（{tw / th:.2f} : 1）に近づける・spacing を詰めるなどで調整してください")
            result = 2
        elif eff > MAX_PT:
            print(f"!! 文字が大きすぎます。spacing を広げるか、枠の縦横比（{tw / th:.2f} : 1）に近づけてください")
            result = 2

    if not args.no_preview:
        print("== プレビュー（開いて視覚チェックする）:")
        print(f"  {png}")
    sys.exit(result)


if __name__ == "__main__":
    main()

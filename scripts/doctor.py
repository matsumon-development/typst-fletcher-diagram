#!/usr/bin/env python3
"""typst-fletcher-diagram スキルの依存ツールを確認し、雛形を試しにビルドする。

使い方: python3 doctor.py（Windows では python doctor.py または py -3 doctor.py）
終了コード: 0 すべて OK / 1 不足あり（インストール方法を表示）
確認するだけで、インストールや設定の変更は行わない。
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tempfile

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP_FONTS = ("Hiragino Kaku Gothic ProN", "Noto Sans CJK JP", "Yu Gothic")
HINTS: dict[str, dict[str, str]] = {
    "typst": {"darwin": "brew install typst", "win32": "winget install --id Typst.Typst",
              "linux": "https://github.com/typst/typst/releases"},
    "font": {"darwin": "ヒラギノ角ゴシックは macOS 標準", "win32": "Yu Gothic は Windows 標準",
             "linux": "sudo apt install fonts-noto-cjk"},
}


def setup_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper) and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors="replace")


def hint(key: str) -> str:
    table = HINTS[key]
    return table.get(sys.platform, table["linux"])


def output(cmd: list[str]) -> str:
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.stdout.decode("utf-8", errors="replace")


def main() -> int:
    setup_stdout()
    missing: list[str] = []
    print("== typst-fletcher-diagram: 依存ツール")
    print(f"  OK  {'python':<10} {sys.version.split()[0]}")
    if shutil.which("typst"):
        print(f"  OK  {'typst':<10} {output(['typst', '--version']).strip()}")
        fonts = set(output(["typst", "fonts"]).splitlines())
        jp = next((f for f in JP_FONTS if f in fonts), None)
        if jp:
            print(f"  OK  {'font':<10} {jp}")
        else:
            print(f"  NG  {'font':<10} 日本語フォントなし（{hint('font')}）")
            missing.append("font")
    else:
        print(f"  NG  {'typst':<10} 未導入（{hint('typst')}）")
        missing.append("typst")

    if missing:
        print("!! 不足: " + " ".join(missing))
        return 1

    print("== typst-fletcher-diagram: 雛形のビルド")
    tmp = tempfile.mkdtemp()
    try:
        for f in ("fletcher-base.typ", "diagram-template.typ"):
            shutil.copy(os.path.join(SKILL_DIR, "assets", f), tmp)
        p = subprocess.run([sys.executable, os.path.join(SKILL_DIR, "scripts", "build.py"), "--no-preview",
                            os.path.join(tmp, "diagram-template.typ")],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if p.returncode == 0:
            print("  OK  assets/diagram-template.typ をビルドできました")
            return 0
        for line in p.stdout.decode("utf-8", errors="replace").splitlines():
            print(f"      {line}")
        print("!! 雛形のビルドに失敗しました（初回は Fletcher のダウンロードに packages.typst.org への接続が必要）")
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())

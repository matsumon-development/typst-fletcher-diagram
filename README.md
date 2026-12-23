# typst-fletcher-diagram

IBM Bob / Claude Code / Antigravity CLI 用のスキルです。[Typst](https://github.com/typst/typst) と [Fletcher](https://typst.app/universe/package/fletcher) パッケージを使って、コンポーネントの配置や間隔を精密に制御した **アーキテクチャ図・システム構成図・フロー図** を、余白を自動トリミングしたベクター PDF として生成し、PNG 化して視覚的に検証します。

- グリッド座標による配置制御と、グループ枠（VPC・サーバ境界など）の正しい記述
- コンポーネントボックス・詳細リスト付きボックス・矢印スタイルのヘルパー関数
- スライドと調和するカラーパレット

単独でも使えますが、スライド生成スキル [latex-ppt-slide](https://github.com/matsumon-development/latex-ppt-slide) から図のパーツ作成として呼び出されることを想定しています。

## インストール

スライドと組み合わせて使う場合は、親スキル [latex-ppt-slide](https://github.com/matsumon-development/latex-ppt-slide) も同じ場所に導入してください。

### Claude Code / IBM Bob にセットアップを任せる

このリポジトリには、セットアップ手順をエージェント向けに書いた `AGENTS.md`（IBM Bob と Antigravity CLI が自動で読み込む）と `CLAUDE.md`（Claude Code が自動で読み込む。中身は `AGENTS.md` を取り込むだけ）があります。

```bash
git clone https://github.com/matsumon-development/typst-fletcher-diagram.git
cd typst-fletcher-diagram
claude   # Claude Code の場合。IBM Bob の場合はこのフォルダを Bob で開く
```

開いたら「セットアップして」と依頼すると、エージェントが以下を行います。既存ファイルの上書き、ツールのインストール、削除の前には確認を求めます。

1. `~/.bob/skills/` への clone と、`~/.claude/skills/` へのシンボリックリンク作成
2. 依存ツール（Python / Typst）の確認と、不足している場合のインストール提案
3. 一時ディレクトリでのビルドによる動作確認
4. （任意）全プロジェクト共通の指示ファイルへの、スキルを使う場面の登録（Bob: `~/.bob/rules/<スキル名>.md`、Claude Code: `~/.claude/CLAUDE.md` から `@~/.bob/rules/<スキル名>.md` で取り込み）

clone したこのフォルダは、セットアップが終われば削除してかまいません（実体は `~/.bob/skills/` にあります）。
手動で導入する場合は、以下の手順を参照してください。

### グローバルに導入する（全プロジェクト共通・IBM Bob + Claude Code + Antigravity CLI）

macOS / Windows のすべてのプロジェクトで、IBM Bob・Claude Code・Antigravity CLI から使えるようにする手順です。Windows では `~` を `%USERPROFILE%`（PowerShell では `$HOME`）に読み替えてください。

| ツール | グローバルなスキル置き場 |
| --- | --- |
| IBM Bob | `~/.bob/skills/<スキル名>/SKILL.md` |
| Claude Code | `~/.claude/skills/<スキル名>/SKILL.md` |
| Antigravity CLI（`agy`） | `~/.gemini/config/skills/<スキル名>/SKILL.md` |

実体は `~/.bob/skills/` に clone し、Claude Code と Antigravity CLI 側にはそこへのシンボリックリンク（Windows ではジャンクション）を張ります（Claude Code はスキルディレクトリのシンボリックリンクに対応しています）。
実体が1か所なので、更新は `git pull` 1回ですべてに反映されます。

#### 1. 導入

macOS:

```bash
mkdir -p ~/.bob/skills ~/.claude/skills ~/.gemini/config/skills

for s in typst-fletcher-diagram; do
  # IBM Bob: 実体を clone
  [ -d ~/.bob/skills/$s ] || git clone https://github.com/matsumon-development/$s.git ~/.bob/skills/$s
  # Claude Code / Antigravity CLI: シンボリックリンクを作成
  for d in ~/.claude/skills ~/.gemini/config/skills; do
    [ -e $d/$s ] || ln -s ~/.bob/skills/$s $d/$s
  done
done
```

Windows（PowerShell）。Git Bash の `ln -s` はリンクではなくコピーを作るため、管理者権限が不要なジャンクションを使います。

```powershell
$links = "$HOME\.claude\skills", "$HOME\.gemini\config\skills"
New-Item -ItemType Directory -Force "$HOME\.bob\skills", $links[0], $links[1] | Out-Null
foreach ($s in "typst-fletcher-diagram") {
  # IBM Bob: 実体を clone
  if (-not (Test-Path "$HOME\.bob\skills\$s")) { git clone "https://github.com/matsumon-development/$s.git" "$HOME\.bob\skills\$s" }
  # Claude Code / Antigravity CLI: ジャンクションを作成
  foreach ($d in $links) {
    if (-not (Test-Path "$d\$s")) { New-Item -ItemType Junction -Path "$d\$s" -Target "$HOME\.bob\skills\$s" | Out-Null }
  }
}
```

#### 2. 確認

```bash
ls -l ~/.bob/skills ~/.claude/skills
cat ~/.claude/skills/typst-fletcher-diagram/SKILL.md | head -5   # リンク経由で読めること
python3 ~/.bob/skills/typst-fletcher-diagram/scripts/doctor.py  # 依存ツールの確認と試しビルド（Windows: python "$HOME\.bob\skills\typst-fletcher-diagram\scripts\doctor.py"）
```

- **IBM Bob**: 任意のプロジェクトで新しいタスクを開始し、「使い方」にある依頼をして `typst-fletcher-diagram` スキルが使われることを確認します（使われない場合は Bob を再起動）。
- **Claude Code**: 新しいセッションを開始し、`/typst-fletcher-diagram` が補完候補に出ることを確認します。起動中のセッションで反映されない場合は `/reload-skills` を実行します。

- **Antigravity CLI**: 新しいセッションを開始します。サンドボックスがワークスペースの外を読み書きできないため、スキルのスクリプト（`~/.bob/skills`）を `--add-dir` で許可して起動してください。毎回指定するのが手間なら、シェルのエイリアス（PowerShell では `$PROFILE` の関数）にします。初回の図のビルドでは Fletcher のダウンロードにネットワークが必要なので、1回だけサンドボックス外での実行を許可するか、先に `doctor.py` を実行しておきます。

```bash
agy --add-dir ~/.bob/skills   # macOS
```

```powershell
agy --add-dir "$HOME\.bob\skills"   # Windows（未検証）
```

#### 3. 更新

Windows（PowerShell）では `git -C "$HOME\.bob\skills\<スキル名>" pull --ff-only` です。

```bash
for s in typst-fletcher-diagram; do git -C ~/.bob/skills/$s pull --ff-only; done
```

#### 4. アンインストール

Windows の場合のコマンド（ジャンクションの安全な削除方法を含む）は [AGENTS.md](AGENTS.md) の「更新・アンインストール」を参照してください。

```bash
for s in typst-fletcher-diagram; do
  rm ~/.claude/skills/$s ~/.gemini/config/skills/$s   # シンボリックリンクのみ削除
  rm -rf ~/.bob/skills/$s
done
```

#### 5. 共通指示ファイルへの登録（任意）

スキルが確実に選ばれるよう、全プロジェクト共通の指示ファイルに、スキルを使う場面を書いておけます。IBM Bob は `~/.bob/rules/` 配下の `.md` を、Claude Code は `~/.claude/CLAUDE.md` を、すべてのプロジェクトで読み込みます。
実体を `~/.bob/rules/<スキル名>.md` に置き、`~/.claude/CLAUDE.md` に `@~/.bob/rules/<スキル名>.md` の1行を追記すると、両方から同じ内容が読み込まれます。
具体的なコマンドとファイルの内容は、[AGENTS.md](AGENTS.md) の「5. 共通指示ファイルの設定」を参照してください。

#### 補足

- **プロジェクトにも同じ名前のスキルがある場合**: IBM Bob はプロジェクト（`.bob/skills/`）側を、Claude Code は個人（`~/.claude/skills/`）側を優先します。プロジェクトで submodule として固定したバージョンを使いたい場合は、Claude Code ではグローバル側が使われる点に注意してください。
- **会社支給の Mac で GitHub に接続できない場合**: プロキシ設定（`git config --global http.proxy ...`）が必要か、社内の情報システム部門に確認してください。公開リポジトリなので、clone に GitHub の認証は不要です。
- **シンボリックリンクを使えない・使いたくない場合**: Claude Code 側にも直接 clone してください（`git clone https://github.com/matsumon-development/<スキル名>.git ~/.claude/skills/<スキル名>`）。この場合、更新はそれぞれで `git pull` します。

### プロジェクト単位で導入する（IBM Bob）

特定のプロジェクトでだけ使う場合は、プロジェクトの `.bob/skills/` に配置します。Claude Code で使う場合は `.bob` を `.claude` に読み替えてください。

```bash
git submodule add https://github.com/matsumon-development/typst-fletcher-diagram.git .bob/skills/typst-fletcher-diagram
```

## 必要なツール

| ツール | 用途 |
| --- | --- |
| [Typst](https://github.com/typst/typst) | 図のコンパイル（Fletcher は初回コンパイル時に自動ダウンロード） |
| Python 3.9 以降 | スクリプト（ビルド・検査・テンプレートのコピー）の実行。標準ライブラリのみ使用し、仮想環境や `pip install` は不要 |
| 日本語フォント | ヒラギノ角ゴ（macOS）/ Noto Sans CJK JP（Linux）/ Yu Gothic（Windows）のいずれか |

PNG 化も Typst で行うため、Poppler は不要です。

```bash
# macOS
brew install typst
```

```powershell
# Windows（PowerShell）
winget install --id Python.Python.3.12
winget install --id Typst.Typst
```

```bash
# Ubuntu / Debian
sudo apt install -y fonts-noto-cjk
# Typst: https://github.com/typst/typst/releases
```

## 使い方

IBM Bob / Claude Code に次のように依頼すると、このスキルが使われます。

- 「アーキテクチャ図を描いて」
- 「Typst でシステム構成図を作って」

成果物は `figures/<diagram_name>.typ` / `figures/<diagram_name>.pdf` / `figures/fletcher-base.typ`（共通定義。`.typ` のコンパイルに必要）です。

## ファイル構成

```
typst-fletcher-diagram/
├── SKILL.md                  # スキル本体（原則・ワークフロー・判断基準）
├── assets/
│   ├── fletcher-base.typ     # ページ設定・色・ヘルパー関数・矢印スタイル（#import して使う）
│   └── diagram-template.typ  # 図の雛形
└── scripts/
    ├── init.py               # テンプレートのコピー（既存の図は上書きしない）
    ├── build.py              # コンパイル → 寸法・実効文字サイズの報告 → PNG 化（--clean で後片付け）
    └── doctor.py             # 依存ツール・日本語フォントの確認と雛形の試しビルド
```

`build.py --target 135x47` のように配置枠（mm）を渡すと、スライドなどに埋め込んだときの本文の実効サイズを表示し、7pt 未満なら警告します。環境の確認は次のコマンドで行えます。

```bash
python3 ~/.bob/skills/typst-fletcher-diagram/scripts/doctor.py                 # macOS / Linux
python "$HOME\.bob\skills\typst-fletcher-diagram\scripts\doctor.py"     # Windows（PowerShell）
```

## License

[MIT](LICENSE)

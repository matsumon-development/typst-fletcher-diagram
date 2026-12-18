# typst-fletcher-diagram

IBM Bob / Claude Code 用のスキルです。[Typst](https://github.com/typst/typst) と [Fletcher](https://typst.app/universe/package/fletcher) パッケージを使って、コンポーネントの配置や間隔を精密に制御した **アーキテクチャ図・システム構成図・フロー図** を、余白を自動トリミングしたベクター PDF として生成し、PNG 化して視覚的に検証します。

- グリッド座標による配置制御と、グループ枠（VPC・サーバ境界など）の正しい記述
- コンポーネントボックス・詳細リスト付きボックス・矢印スタイルのヘルパー関数
- スライドと調和するカラーパレット

単独でも使えますが、スライド生成スキル [latex-ppt-slide](https://github.com/matsumon-development/latex-ppt-slide) から図のパーツ作成として呼び出されることを想定しています。

## インストール

スライドと組み合わせて使う場合は、親スキル [latex-ppt-slide](https://github.com/matsumon-development/latex-ppt-slide) も同じ場所に導入してください。

### Claude Code / IBM Bob にセットアップを任せる

このリポジトリには、セットアップ手順をエージェント向けに書いた `AGENTS.md`（IBM Bob が自動で読み込む）と `CLAUDE.md`（Claude Code が自動で読み込む。中身は `AGENTS.md` を取り込むだけ）があります。

```bash
git clone https://github.com/matsumon-development/typst-fletcher-diagram.git
cd typst-fletcher-diagram
claude   # Claude Code の場合。IBM Bob の場合はこのフォルダを Bob で開く
```

開いたら「セットアップして」と依頼すると、エージェントが以下を行います。既存ファイルの上書き、ツールのインストール、削除の前には確認を求めます。

1. `~/.bob/skills/` への clone と、`~/.claude/skills/` へのシンボリックリンク作成
2. 依存ツール（Typst / Poppler）の確認と、不足している場合のインストール提案
3. 一時ディレクトリでのビルドによる動作確認
4. （任意）全プロジェクト共通の指示ファイルへの、スキルを使う場面の登録（Bob: `~/.bob/rules/<スキル名>.md`、Claude Code: `~/.claude/CLAUDE.md` から `@~/.bob/rules/<スキル名>.md` で取り込み）

clone したこのフォルダは、セットアップが終われば削除してかまいません（実体は `~/.bob/skills/` にあります）。
手動で導入する場合は、以下の手順を参照してください。

### グローバルに導入する（全プロジェクト共通・IBM Bob + Claude Code）

Mac 上のすべてのプロジェクトで、IBM Bob と Claude Code の両方から使えるようにする手順です。

| ツール | グローバルなスキル置き場 |
| --- | --- |
| IBM Bob | `~/.bob/skills/<スキル名>/SKILL.md` |
| Claude Code | `~/.claude/skills/<スキル名>/SKILL.md` |

実体は `~/.bob/skills/` に clone し、Claude Code 側にはそこへのシンボリックリンクを張ります（Claude Code はスキルディレクトリのシンボリックリンクに対応しています）。
実体が1か所なので、更新は `git pull` 1回で両方に反映されます。

#### 1. 導入

```bash
mkdir -p ~/.bob/skills ~/.claude/skills

for s in typst-fletcher-diagram; do
  # IBM Bob: 実体を clone
  [ -d ~/.bob/skills/$s ] || git clone https://github.com/matsumon-development/$s.git ~/.bob/skills/$s
  # Claude Code: シンボリックリンクを作成
  [ -e ~/.claude/skills/$s ] || ln -s ~/.bob/skills/$s ~/.claude/skills/$s
done
```

#### 2. 確認

```bash
ls -l ~/.bob/skills ~/.claude/skills
cat ~/.claude/skills/typst-fletcher-diagram/SKILL.md | head -5   # リンク経由で読めること
```

- **IBM Bob**: 任意のプロジェクトで新しいタスクを開始し、「使い方」にある依頼をして `typst-fletcher-diagram` スキルが使われることを確認します（使われない場合は Bob を再起動）。
- **Claude Code**: 新しいセッションを開始し、`/typst-fletcher-diagram` が補完候補に出ることを確認します。起動中のセッションで反映されない場合は `/reload-skills` を実行します。

#### 3. 更新

```bash
for s in typst-fletcher-diagram; do git -C ~/.bob/skills/$s pull --ff-only; done
```

#### 4. アンインストール

```bash
for s in typst-fletcher-diagram; do
  rm ~/.claude/skills/$s        # シンボリックリンクのみ削除
  rm -rf ~/.bob/skills/$s
done
```

#### 5. 共通指示ファイルへの登録（任意）

スキルが確実に選ばれるよう、全プロジェクト共通の指示ファイルに、スキルを使う場面を書いておけます。IBM Bob は `~/.bob/rules/` 配下の `.md` を、Claude Code は `~/.claude/CLAUDE.md` を、すべてのプロジェクトで読み込みます。
実体を `~/.bob/rules/<スキル名>.md` に置き、`~/.claude/CLAUDE.md` に `@~/.bob/rules/<スキル名>.md` の1行を追記すると、両方から同じ内容が読み込まれます。
具体的なコマンドとファイルの内容は、[AGENTS.md](AGENTS.md) の「6. 共通指示ファイルの設定」を参照してください。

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

IBM Bob / Claude Code に次のように依頼すると、このスキルが使われます。

- 「アーキテクチャ図を描いて」
- 「Typst でシステム構成図を作って」

成果物は `figures/<diagram_name>.typ` と `figures/<diagram_name>.pdf` です。

## License

[MIT](LICENSE)

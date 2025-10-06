# Text-to-Image ツール

テキストから画像を生成するPython CLIツールです。日本語を含むUnicode対応で、設定ファイルベースの柔軟な画像生成を提供します。

## 特徴

- ✅ **日本語対応**: ひらがな、カタカナ、漢字を含むUnicode文字に対応
- ✅ **フォント自動検索**: フォント名による検索、システムフォントの自動発見
- ✅ **自動サイズ調整**: テキストが画像内に収まる最適なフォントサイズを自動計算  
- ✅ **複数行対応**: 改行を含むテキストの適切な描画
- ✅ **設定ファイル**: TOML形式での柔軟な設定管理
- ✅ **CLI**: コマンドラインから簡単操作

## インストール

```bash
# リポジトリをクローン
git clone <repository-url>
cd text-to-titleimage

# 依存関係をインストール
uv sync
```

## クイックスタート

### 1. 設定ファイルを生成

```bash
uv run python main.py generate-config
```

### 2. 基本的な使用

```bash
# シンプルな例
uv run python main.py \"こんにちは\n世界\"

# 設定ファイルを使用
uv run python main.py \"テストテキスト\" --config config.toml

# 出力ファイル指定
uv run python main.py \"サンプル\" --config config.toml --output sample.png
```

## コマンドリファレンス

### メインコマンド

```bash
uv run python main.py [テキスト] [オプション]
```

**オプション:**
- `--config, -c`: 設定ファイルのパス
- `--output, -o`: 出力ファイルのパス
- `--font-family`: フォントファミリー名
- `--width`: 画像の幅
- `--height`: 画像の高さ
- `--background-color`: 背景色 (#RRGGBB)
- `--text-color`: テキスト色 (#RRGGBB)
- `--alignment`: テキスト配置 (left/center/right)
- `--margin`: 余白サイズ

### サブコマンド

#### フォント一覧表示

```bash
uv run python main.py list-fonts
```

システム内の利用可能な日本語フォントを一覧表示します。

#### 設定ファイル生成

```bash
uv run python main.py generate-config --output myconfig.toml
```

設定ファイルのテンプレートを生成します。

#### フォントテスト

```bash
uv run python main.py test-font --config config.toml
```

設定されたフォントが正常に動作するかテストします。

## 設定ファイル

設定ファイルはTOML形式です。`generate-config`コマンドでテンプレートを生成できます。

### 基本設定例

```toml
[font]
family = \"ヒラギノ角ゴシック W3\"
color = \"#000000\"
fallback_to_system = true

[image]
width = 800
height = 600
background_color = \"#FFFFFF\"
margin = 20

[text]
line_spacing = 1.2
alignment = \"center\"
max_font_size = 200
min_font_size = 10
```

### フォント指定方法

#### 1. 単一フォント指定

```toml
[font]
family = \"Noto Sans CJK JP\"
```

#### 2. 優先順位リスト

```toml
[font]
families = [
    \"Noto Sans CJK JP\",
    \"ヒラギノ角ゴシック W3\",
    \"Yu Gothic\"
]
```

#### 3. 直接パス指定

```toml
[font]
path = \"/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc\"
```

## 使用例

### 基本的な使用例

```bash
# 日本語テキスト
uv run python main.py \"おはようございます\"

# 複数行テキスト  
uv run python main.py \"タイトル\nサブタイトル\n詳細説明\"

# カスタム設定
uv run python main.py \"カスタム\" --width 1200 --height 800 --font-family \"Noto Sans CJK JP\"
```

### 設定ファイルを使った例

```bash
# config.tomlを作成後
uv run python main.py \"プレゼンテーション\nタイトル\" --config config.toml --output presentation.png
```

### バッチ処理例

```bash
# 複数の画像を一括生成
uv run python main.py \"画像1\" --config config.toml --output image1.png
uv run python main.py \"画像2\" --config config.toml --output image2.png
```

## トラブルシューティング

### よくある問題

1. **フォントが見つからない**
   ```bash
   # 利用可能なフォントを確認
   uv run python main.py list-fonts
   ```

2. **テキストが収まらない**
   - 画像サイズを大きくする
   - テキストを短くする  
   - マージンを小さくする

3. **日本語が表示されない**
   ```bash
   # フォントテストを実行
   uv run python main.py test-font --config config.toml
   ```

### デバッグ情報

設定やフォントの詳細情報を確認するには:

```bash
# フォント情報を表示
uv run python main.py list-fonts

# フォントテストを実行
uv run python main.py test-font
```

## システム要件

- Python 3.12以上
- Pillow 10.0.0以上
- Click 8.0.0以上

## 対応OS

- macOS (推奨)
- Windows
- Linux

各OSで利用可能な日本語フォントが自動検索されます。

## カラーパレット例

```toml
# モノクロ
background_color = \"#FFFFFF\"
color = \"#000000\"

# ダークテーマ
background_color = \"#1a1a1a\"
color = \"#FFFFFF\"

# ブルー系
background_color = \"#f0f9ff\"
color = \"#1e3a8a\"
```

## ライセンス

MIT License

## 開発者向け情報

### プロジェクト構造

```
text-to-titleimage/
├── pyproject.toml           # プロジェクト設定
├── main.py                  # エントリーポイント
├── config-template.toml     # 設定テンプレート
├── SPECIFICATION.md         # 詳細仕様書
└── src/text_to_image/
    ├── cli.py              # CLI処理
    ├── config.py           # 設定管理
    ├── font_finder.py      # フォント検索
    └── renderer.py         # 画像生成
```

### 開発セットアップ

```bash
# 開発依存関係をインストール
uv sync --dev

# コード品質チェック
uv run black src/
uv run ruff check src/
```
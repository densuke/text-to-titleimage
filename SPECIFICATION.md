# Text-to-Image ツール仕様書

## 概要

テキストから画像を生成するPython CLIツール。日本語を含むUnicode対応で、設定ファイルベースの柔軟な画像生成を提供する。

## EARS分析

### Event (何が起きたときに)
- ユーザーがテキストと設定ファイルを指定してCLIコマンドを実行したとき
- フォント一覧の表示が要求されたとき
- 設定ファイルのテンプレート生成が要求されたとき

### Actor (誰が、もしくは関与するもの)
- **CLI利用者**: コマンド実行、テキスト・設定指定
- **設定ファイル**: フォント、色、サイズ等の描画パラメータ提供
- **フォントシステム**: OS標準フォント、ユーザーインストール済フォント
- **ファイルシステム**: 画像出力、設定ファイル読み込み

### Response (どのように反応するか)
1. 設定ファイル読み込みと検証
2. フォント自動検索・選択
3. テキスト解析(改行処理、文字数計算)
4. 最適フォントサイズ自動計算
5. 画像生成・テキスト描画
6. ファイル出力・完了通知

### System (どのシステムが関与するか)
- **Python/uv環境**: パッケージ管理、仮想環境
- **Pillowライブラリ**: 画像生成、テキスト描画、フォント処理
- **Clickライブラリ**: CLI引数解析、コマンド処理
- **OSフォントシステム**: システムフォント検索、フォントファイル読み込み

## 完了条件

### 主要機能
1. ✅ **Unicode/日本語対応**: 任意のUnicodeテキストが正しく描画される
2. ✅ **設定ファイル連携**: TOML形式設定でフォント、色、サイズが適用される
3. ✅ **フォント自動検索**: フォント名またはファミリー名による自動検索
4. ✅ **自動フォントサイズ調整**: テキストが画像サイズに収まる最適サイズを計算
5. ✅ **複数行対応**: 改行を含むテキストが適切に処理される
6. ✅ **エラーハンドリング**: 分かりやすいエラーメッセージと適切な例外処理

### 追加機能
1. ✅ **フォント一覧表示**: 利用可能な日本語対応フォントの一覧表示
2. ✅ **設定テンプレート生成**: デフォルト設定ファイルの自動生成
3. ✅ **CLIオプション**: コマンドラインでの設定上書き機能
4. ✅ **OS対応**: Windows/macOS/Linux でのフォント自動検索

## 技術仕様

### 依存関係
- **Python**: 3.11以上
- **Pillow**: 画像生成・テキスト描画
- **click**: CLI フレームワーク
- **tomli**: TOML読み込み(Python 3.11未満向け)

### ファイル構成
```
text-to-titleimage/
├── pyproject.toml              # プロジェクト設定
├── README.md                   # 使用方法ドキュメント
├── SPECIFICATION.md            # 本仕様書
├── config-template.toml        # 設定ファイルテンプレート
├── main.py                     # エントリーポイント
└── src/
    └── text_to_image/
        ├── __init__.py
        ├── cli.py              # CLI処理
        ├── config.py           # 設定読み込み
        ├── font_finder.py      # フォント検索
        └── renderer.py         # 画像生成・描画
```

### 設定ファイル形式 (TOML)
```toml
[font]
# フォント指定方式
family = "ヒラギノ角ゴシック W3"           # 単一フォント
families = ["Noto Sans CJK JP", "Yu Gothic"]  # 優先順リスト
path = "/path/to/font.ttc"                # 直接パス指定
color = "#000000"                          # テキスト色
fallback_to_system = true                  # システムフォント自動検索

[image]
width = 800                    # 画像幅
height = 600                   # 画像高さ
background_color = "#FFFFFF"   # 背景色
margin = 20                    # 余白

[text]
line_spacing = 1.2            # 行間
alignment = "center"          # テキスト配置 (left/center/right)
max_font_size = 200          # 最大フォントサイズ
min_font_size = 10           # 最小フォントサイズ
```

### CLI仕様
```bash
# 基本実行
uv run main.py "テキスト内容" --config config.toml --output image.png

# フォント一覧表示
uv run main.py --list-fonts

# 設定テンプレート生成
uv run main.py --generate-config

# 設定上書き
uv run main.py "テスト" --font-family "Noto Sans CJK JP" --width 1200
```

### フォント検索仕様
1. **検索順序**:
   - 設定ファイル指定フォント
   - OS別デフォルト日本語フォント
   - システム全体フォントスキャン

2. **OS別フォントパス**:
   - **Windows**: `C:/Windows/Fonts/`, `~/AppData/Local/Microsoft/Windows/Fonts/`
   - **macOS**: `/System/Library/Fonts/`, `/Library/Fonts/`, `~/Library/Fonts/`
   - **Linux**: `/usr/share/fonts/`, `~/.fonts/`, `~/.local/share/fonts/`

3. **日本語対応テスト**:
   - テスト文字列: `"あいうえお漢字ひらがなカタカナ"`
   - Pillowでの実描画テスト実行

### フォントサイズ自動調整アルゴリズム
```python
def find_optimal_font_size(text_lines, font_path, max_width, max_height):
    """二分探索による最適フォントサイズ計算"""
    low, high = min_font_size, max_font_size
    while low < high:
        mid = (low + high + 1) // 2
        if text_fits(text_lines, font_path, mid, max_width, max_height):
            low = mid
        else:
            high = mid - 1
    return low
```

### エラーハンドリング
1. **設定ファイルエラー**: 形式不正、必須項目不足
2. **フォントエラー**: フォント未発見、日本語非対応
3. **テキストエラー**: 画像サイズに収まらない
4. **ファイルI/Oエラー**: 読み込み/書き込み権限、ディスク容量
5. **画像生成エラー**: メモリ不足、不正パラメータ

## テスト項目

### 基本機能テスト
- [ ] 日本語テキスト描画
- [ ] 英数字テキスト描画  
- [ ] 改行を含む複数行テキスト
- [ ] 特殊文字・記号描画

### フォント機能テスト
- [ ] フォント名による検索
- [ ] フォントファミリーリスト処理
- [ ] システムフォント自動検索
- [ ] 日本語対応フォント判定

### 設定機能テスト
- [ ] TOML設定ファイル読み込み
- [ ] デフォルト値適用
- [ ] CLIオプション上書き
- [ ] 不正設定値処理

### OS対応テスト
- [ ] Windows環境でのフォント検索
- [ ] macOS環境でのフォント検索
- [ ] Linux環境でのフォント検索

### エラーハンドリングテスト
- [ ] 設定ファイル不在・不正
- [ ] フォント未発見
- [ ] 出力権限なし
- [ ] 不正パラメータ
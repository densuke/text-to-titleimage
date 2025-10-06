"""フォント検索・管理モジュール"""

import os
import platform
from pathlib import Path
from typing import List, Optional, Dict, Any

from PIL import Image, ImageDraw, ImageFont


class FontFinder:
    """フォント検索・管理クラス"""
    
    # OS別デフォルト日本語フォントの優先順
    DEFAULT_JAPANESE_FONTS = {
        "Darwin": [
            "ヒラギノ角ゴシック W3",
            "ヒラギノ角ゴシック W6",
            "ヒラギノ明朝 ProN W3",
            "Noto Sans CJK JP",
            "Source Han Sans JP",
        ],
        "Windows": [
            "Yu Gothic",
            "Yu Gothic UI",
            "Meiryo",
            "MS Gothic",
            "Noto Sans CJK JP",
            "Source Han Sans JP",
        ],
        "Linux": [
            "Noto Sans CJK JP",
            "Source Han Sans JP",
            "IPAexGothic",
            "IPAGothic",
            "TakaoGothic",
            "VL Gothic",
        ],
    }
    
    def __init__(self, debug: bool = False):
        """フォントファインダーを初期化する
        
        Args:
            debug: デバッグ出力を有効にするかどうか
        """
        self.system = platform.system()
        self.debug = debug
        self._font_cache: Dict[str, Optional[str]] = {}
        self._system_fonts: Optional[List[Dict[str, Any]]] = None
    
    def get_system_font_paths(self) -> List[Path]:
        """システムフォントディレクトリのパスを取得する
        
        Returns:
            フォントディレクトリのパスリスト
        """
        paths = []
        
        if self.system == "Darwin":  # macOS
            paths.extend([
                Path("/System/Library/Fonts/"),
                Path("/System/Library/Fonts/Helvetica.ttc"),  # システムフォント
                Path("/Library/Fonts/"),
                Path.home() / "Library" / "Fonts",
            ])
        elif self.system == "Windows":
            paths.extend([
                Path("C:/Windows/Fonts/"),
                Path.home() / "AppData" / "Local" / "Microsoft" / "Windows" / "Fonts",
            ])
        else:  # Linux
            paths.extend([
                Path("/usr/share/fonts/"),
                Path("/usr/local/share/fonts/"),
                Path.home() / ".fonts",
                Path.home() / ".local" / "share" / "fonts",
            ])
        
        # 存在するパスのみを返す
        return [path for path in paths if path.exists()]
    
    def test_japanese_support(self, font_path: str) -> bool:
        """フォントが日本語をサポートしているかテストする
        
        Args:
            font_path: フォントファイルのパス
            
        Returns:
            日本語サポートしているかどうか
        """
        test_chars = "あいうえお漢字ひらがなカタカナ画像"
        
        if self.debug:
            print(f"\n[DEBUG] フォントテスト開始: {font_path}")
        
        try:
            font = ImageFont.truetype(font_path, 20)
            # ダミー画像で描画テスト
            dummy_img = Image.new('RGB', (100, 100), color='white')
            draw = ImageDraw.Draw(dummy_img)
            draw.text((0, 0), test_chars, font=font, fill='black')
            
            # 特定の文字（画）の描画をテスト
            glyph_test = self._test_specific_character(font_path, '画')
            
            if self.debug:
                print(f"[DEBUG] フォント読み込み成功: {font_path}")
                print(f"[DEBUG] '画'文字テスト結果: {'成功' if glyph_test else '失敗'}")
            
            return glyph_test  # 画文字のテスト結果を重視
        except Exception as e:
            if self.debug:
                print(f"[DEBUG] フォント読み込み失敗: {font_path}, エラー: {e}")
            return False
    
    def _test_specific_character(self, font_path: str, char: str) -> bool:
        """特定の文字がフォントで正しく描画できるかテストする
        
        Args:
            font_path: フォントファイルのパス
            char: テストする文字
            
        Returns:
            正しく描画できるかどうか
        """
        try:
            font = ImageFont.truetype(font_path, 40)
            # より大きな画像で詳細テスト
            test_img = Image.new('RGB', (100, 100), color='white')
            draw = ImageDraw.Draw(test_img)
            
            # 文字の境界ボックスを取得
            bbox = font.getbbox(char)
            width = bbox[2] - bbox[0]
            height = bbox[3] - bbox[1]
            
            if self.debug:
                print(f"[DEBUG] 文字 '{char}' の境界ボックス: 幅={width}, 高さ={height}")
            
            if width < 5 or height < 5:  # 幅や高さが極端に小さい場合は描画失敗
                if self.debug:
                    print(f"[DEBUG] 警告: フォント {font_path} で文字 '{char}' の描画に問題 (幅:{width}, 高さ:{height})")
                return False
            
            # 実際にテスト画像を保存してデバッグ
            if self.debug:
                draw.text((10, 10), char, font=font, fill='black')
                test_filename = f"font_test_{char}_debug.png"
                test_img.save(test_filename)
                print(f"[DEBUG] テスト画像保存: {test_filename}")
                
            return True
        except Exception as e:
            if self.debug:
                print(f"[DEBUG] 文字 '{char}' のテスト中にエラー: {e}")
            return False
    
    def find_font_files(self, directory: Path, extensions: List[str] = None) -> List[Path]:
        """ディレクトリからフォントファイルを検索する
        
        Args:
            directory: 検索ディレクトリ
            extensions: 検索対象の拡張子
            
        Returns:
            フォントファイルのパスリスト
        """
        if extensions is None:
            extensions = ['.ttf', '.ttc', '.otf', '.woff', '.woff2']
        
        font_files = []
        
        try:
            for item in directory.rglob('*'):
                if item.is_file() and item.suffix.lower() in extensions:
                    font_files.append(item)
        except (PermissionError, OSError):
            # アクセス権限のないディレクトリはスキップ
            pass
        
        return font_files
    
    def scan_system_fonts(self) -> List[Dict[str, Any]]:
        """システムフォントをスキャンしてリスト化する
        
        Returns:
            フォント情報のリスト [{'path': str, 'name': str, 'japanese': bool}, ...]
        """
        if self._system_fonts is not None:
            return self._system_fonts
        
        font_list = []
        font_paths = self.get_system_font_paths()
        
        for font_dir in font_paths:
            font_files = self.find_font_files(font_dir)
            
            for font_file in font_files:
                font_path_str = str(font_file)
                
                # フォント名を取得（簡易版）
                font_name = font_file.stem
                # .ttc ファイルの場合、複数のフォント名を生成
                font_names = [font_name]
                if font_file.suffix.lower() == '.ttc':
                    # 一般的なパターンを追加
                    if 'ヒラギノ角ゴシック' in font_name:
                        # W3, W4, W6 などのウェイト情報を含む名前も追加
                        for weight in ['W0', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', 'W8', 'W9']:
                            if weight in font_name:
                                font_names.append(f"ヒラギノ角ゴシック {weight}")
                                break
                
                # 日本語サポートチェック
                japanese_support = self.test_japanese_support(font_path_str)
                
                # 各フォント名に対してエントリを作成
                for name in font_names:
                    font_info = {
                        'path': font_path_str,
                        'name': name,
                        'japanese': japanese_support,
                    }
                    font_list.append(font_info)
        
        self._system_fonts = font_list
        return font_list
    
    def find_font_by_family(self, family_name: str) -> Optional[str]:
        """フォントファミリー名でフォントを検索する
        
        Args:
            family_name: フォントファミリー名
            
        Returns:
            フォントファイルのパス（見つからない場合はNone）
        """
        if self.debug:
            print(f"\n[DEBUG] フォント検索開始: '{family_name}'")
        
        # キャッシュをチェック
        if family_name in self._font_cache:
            if self.debug:
                print(f"[DEBUG] キャッシュからフォント取得: {self._font_cache[family_name]}")
            return self._font_cache[family_name]
        
        system_fonts = self.scan_system_fonts()
        
        if self.debug:
            print(f"[DEBUG] システムフォント総数: {len(system_fonts)}")
            japanese_count = sum(1 for font in system_fonts if font['japanese'])
            print(f"[DEBUG] 日本語対応フォント数: {japanese_count}")
        
        # 部分一致検索（大文字小文字を無視）
        family_lower = family_name.lower()
        
        for font in system_fonts:
            font_name_lower = font['name'].lower()
            
            # 完全一致または部分一致
            if (family_lower == font_name_lower or 
                family_lower in font_name_lower or
                font_name_lower in family_lower):
                
                if self.debug:
                    print(f"[DEBUG] マッチしたフォント: {font['name']} -> {font['path']}")
                    print(f"[DEBUG] 日本語サポート: {'あり' if font['japanese'] else 'なし'}")
                
                # 日本語サポートを優先
                if font['japanese']:
                    result = font['path']
                    self._font_cache[family_name] = result
                    if self.debug:
                        print(f"[DEBUG] 日本語対応フォントを選択: {result}")
                    return result
        
        # 日本語非サポートでも部分一致するものがある場合
        for font in system_fonts:
            font_name_lower = font['name'].lower()
            
            if (family_lower == font_name_lower or 
                family_lower in font_name_lower or
                font_name_lower in family_lower):
                
                result = font['path']
                self._font_cache[family_name] = result
                if self.debug:
                    print(f"[DEBUG] 非日本語対応フォントを選択: {result}")
                return result
        
        # 見つからない場合
        self._font_cache[family_name] = None
        if self.debug:
            print(f"[DEBUG] フォントが見つかりませんでした: '{family_name}'")
        return None
    
    def get_default_japanese_font(self) -> Optional[str]:
        """システムのデフォルト日本語フォントを取得する
        
        Returns:
            デフォルト日本語フォントのパス（見つからない場合はNone）
        """
        default_fonts = self.DEFAULT_JAPANESE_FONTS.get(self.system, [])
        
        for font_family in default_fonts:
            font_path = self.find_font_by_family(font_family)
            if font_path:
                return font_path
        
        # デフォルトにない場合、日本語サポートフォントを検索
        system_fonts = self.scan_system_fonts()
        japanese_fonts = [font for font in system_fonts if font['japanese']]
        
        if japanese_fonts:
            return japanese_fonts[0]['path']
        
        return None
    
    def find_font(self, config: Dict[str, Any]) -> str:
        """設定に基づいてフォントを検索する
        
        Args:
            config: フォント設定辞書
            
        Returns:
            フォントファイルのパス
            
        Raises:
            FileNotFoundError: フォントが見つからない場合
        """
        if self.debug:
            print(f"\n[DEBUG] フォント検索設定: {config}")
        
        # 1. 直接パス指定
        if config.get('path'):
            font_path = config['path']
            if self.debug:
                print(f"[DEBUG] 直接パス指定を確認: {font_path}")
            if Path(font_path).exists():
                if self.test_japanese_support(font_path):
                    if self.debug:
                        print(f"[DEBUG] 直接パス指定フォントを使用: {font_path}")
                    return font_path
                else:
                    raise ValueError(f"フォント {font_path} は日本語をサポートしていません")
            else:
                raise FileNotFoundError(f"フォントファイルが見つかりません: {font_path}")
        
        # 2. ファミリー名で検索
        if config.get('family'):
            font_path = self.find_font_by_family(config['family'])
            if font_path:
                if self.debug:
                    print(f"[DEBUG] ファミリー名検索で見つかったフォント: {font_path}")
                return font_path
        
        # 3. ファミリー名リストで検索
        if config.get('families'):
            for family in config['families']:
                font_path = self.find_font_by_family(family)
                if font_path:
                    if self.debug:
                        print(f"[DEBUG] ファミリーリスト検索で見つかったフォント: {font_path}")
                    return font_path
        
        # 4. システムデフォルトへのフォールバック
        if config.get('fallback_to_system', True):
            if self.debug:
                print(f"[DEBUG] システムデフォルトフォントを検索中...")
            font_path = self.get_default_japanese_font()
            if font_path:
                if self.debug:
                    print(f"[DEBUG] システムデフォルトフォント: {font_path}")
                return font_path
        
        # 5. 最終手段: システムの任意の日本語フォント
        if self.debug:
            print(f"[DEBUG] 最終手段: システムの日本語フォントを検索中...")
        system_fonts = self.scan_system_fonts()
        japanese_fonts = [font for font in system_fonts if font['japanese']]
        
        if japanese_fonts:
            if self.debug:
                print(f"[DEBUG] 最終手段フォント: {japanese_fonts[0]['path']}")
            return japanese_fonts[0]['path']
        
        # どうしても見つからない場合
        error_msg = (
            f"日本語サポートフォントが見つかりません。\n"
            f"設定: {config}\n"
            f"システム: {self.system}\n"
            f"検索パス: {[str(p) for p in self.get_system_font_paths()]}"
        )
        if self.debug:
            print(f"[DEBUG] エラー: {error_msg}")
        raise FileNotFoundError(error_msg)
    
    def list_japanese_fonts(self) -> List[Dict[str, Any]]:
        """利用可能な日本語フォントをリスト化する
        
        Returns:
            日本語フォント情報のリスト
        """
        system_fonts = self.scan_system_fonts()
        return [font for font in system_fonts if font['japanese']]
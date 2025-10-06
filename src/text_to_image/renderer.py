"""画像生成・テキスト描画モジュール"""

import math
from pathlib import Path
from typing import List, Tuple, Dict, Any

from PIL import Image, ImageDraw, ImageFont

from .font_finder import FontFinder


class TextRenderer:
    """テキスト描画・画像生成クラス"""
    
    def __init__(self, config: Dict[str, Any], debug: bool = False):
        """テキストレンダラーを初期化する
        
        Args:
            config: 設定辞書
            debug: デバッグ出力を有効にするかどうか
        """
        self.config = config
        self.debug = debug
        self.font_finder = FontFinder(debug=debug)
    
    def parse_color(self, color_str: str) -> Tuple[int, int, int]:
        """カラー文字列をRGBタプルに変換する
        
        Args:
            color_str: カラー文字列 ("#RRGGBB" 形式)
            
        Returns:
            (R, G, B) タプル
            
        Raises:
            ValueError: 不正なカラー形式の場合
        """
        if not color_str.startswith('#') or len(color_str) != 7:
            raise ValueError(f"不正なカラー形式です: {color_str} ('#RRGGBB' 形式で指定してください)")
        
        try:
            r = int(color_str[1:3], 16)
            g = int(color_str[3:5], 16)
            b = int(color_str[5:7], 16)
            return (r, g, b)
        except ValueError:
            raise ValueError(f"不正なカラー形式です: {color_str}")
    
    def split_text_lines(self, text: str) -> List[str]:
        """テキストを行に分割する
        
        Args:
            text: 入力テキスト
            
        Returns:
            行のリスト
        """
        lines = text.split('\n')
        # 空行も保持する
        return lines
    
    def measure_text_size(self, lines: List[str], font: ImageFont.FreeTypeFont, 
                         line_spacing: float) -> Tuple[int, int]:
        """テキストのサイズを測定する
        
        Args:
            lines: テキスト行のリスト
            font: フォントオブジェクト
            line_spacing: 行間倍率
            
        Returns:
            (width, height) タプル
        """
        max_width = 0
        total_height = 0
        
        # 各行の幅と高さを測定
        line_heights = []
        
        for line in lines:
            # 空行の場合も高さを考慮
            if not line.strip():
                line_height = font.size
                line_width = 0
            else:
                bbox = font.getbbox(line)
                line_width = bbox[2] - bbox[0]
                line_height = bbox[3] - bbox[1]
                max_width = max(max_width, line_width)
            
            line_heights.append(line_height)
        
        # 総高さを計算（最初の行は行間を適用しない）
        if line_heights:
            total_height = line_heights[0]
            for i in range(1, len(line_heights)):
                total_height += int(line_heights[i] * line_spacing)
        
        return (max_width, total_height)
    
    def text_fits_in_size(self, lines: List[str], font_path: str, font_size: int,
                         max_width: int, max_height: int, line_spacing: float) -> bool:
        """テキストが指定サイズに収まるかチェックする
        
        Args:
            lines: テキスト行のリスト
            font_path: フォントファイルのパス
            font_size: フォントサイズ
            max_width: 最大幅
            max_height: 最大高さ
            line_spacing: 行間倍率
            
        Returns:
            収まるかどうか
        """
        try:
            font = ImageFont.truetype(font_path, font_size)
            text_width, text_height = self.measure_text_size(lines, font, line_spacing)
            return text_width <= max_width and text_height <= max_height
        except Exception:
            return False
    
    def find_optimal_font_size(self, lines: List[str], font_path: str,
                              max_width: int, max_height: int, 
                              line_spacing: float, min_size: int = 10,
                              max_size: int = 200, step: int = 1) -> int:
        """最適なフォントサイズを二分探索で見つける
        
        Args:
            lines: テキスト行のリスト
            font_path: フォントファイルのパス
            max_width: 最大幅
            max_height: 最大高さ
            line_spacing: 行間倍率
            min_size: 最小フォントサイズ
            max_size: 最大フォントサイズ
            step: フォントサイズのステップ
            
        Returns:
            最適フォントサイズ
            
        Raises:
            ValueError: テキストが最小フォントサイズでも収まらない場合
        """
        # 最長行を取得（フォントサイズ算定の基準とする）
        longest_line = max(lines, key=len) if lines else ""
        
        # 最小サイズでも収まらないかチェック
        if not self.text_fits_in_size(lines, font_path, min_size, max_width, max_height, line_spacing):
            raise ValueError(
                f"テキストが最小フォントサイズ {min_size} でも画像サイズ ({max_width}x{max_height}) に収まりません。\n"
                f"テキストを短くするか、画像サイズを大きくしてください。\n"
                f"最長行: '{longest_line}' ({len(longest_line)}文字)"
            )
        
        # 二分探索
        low, high = min_size, max_size
        optimal_size = min_size
        
        while low <= high:
            mid = (low + high) // 2
            
            if self.text_fits_in_size(lines, font_path, mid, max_width, max_height, line_spacing):
                optimal_size = mid
                low = mid + 1
            else:
                high = mid - 1
        
        return optimal_size
    
    def calculate_text_position(self, text_width: int, text_height: int,
                               image_width: int, image_height: int,
                               margin: int, alignment: str) -> Tuple[int, int]:
        """テキストの描画位置を計算する
        
        Args:
            text_width: テキスト幅
            text_height: テキスト高さ
            image_width: 画像幅
            image_height: 画像高さ
            margin: 余白
            alignment: 配置 (left, center, right)
            
        Returns:
            (x, y) 座標タプル
        """
        available_width = image_width - 2 * margin
        available_height = image_height - 2 * margin
        
        # Y座標は常に中央寄せ
        y = margin + (available_height - text_height) // 2
        
        # X座標は配置に応じて計算
        if alignment == "left":
            x = margin
        elif alignment == "right":
            x = margin + (available_width - text_width)
        else:  # center
            x = margin + (available_width - text_width) // 2
        
        return (x, y)
    
    def render_text_to_image(self, text: str, output_path: str) -> None:
        """テキストを画像に描画して保存する
        
        Args:
            text: 描画するテキスト
            output_path: 出力ファイルパス
            
        Raises:
            ValueError: 設定エラーまたはテキストが収まらない場合
            FileNotFoundError: フォントが見つからない場合
            OSError: ファイル保存エラー
        """
        # 設定取得
        font_config = self.config.get('font', {})
        image_config = self.config.get('image', {})
        text_config = self.config.get('text', {})
        output_config = self.config.get('output', {})
        
        # フォントを検索
        font_path = self.font_finder.find_font(font_config)
        
        # 設定値の取得
        image_width = image_config.get('width', 800)
        image_height = image_config.get('height', 600)
        margin = image_config.get('margin', 20)
        
        bg_color = self.parse_color(image_config.get('background_color', '#FFFFFF'))
        text_color = self.parse_color(font_config.get('color', '#000000'))
        
        line_spacing = text_config.get('line_spacing', 1.2)
        alignment = text_config.get('alignment', 'center')
        min_font_size = text_config.get('min_font_size', 10)
        max_font_size = text_config.get('max_font_size', 200)
        font_size_step = text_config.get('font_size_step', 1)
        
        # テキストを行に分割
        lines = self.split_text_lines(text)
        
        # 利用可能な描画領域を計算
        available_width = image_width - 2 * margin
        available_height = image_height - 2 * margin
        
        # 最適フォントサイズを探索
        font_size = self.find_optimal_font_size(
            lines, font_path, available_width, available_height,
            line_spacing, min_font_size, max_font_size, font_size_step
        )
        
        # フォントオブジェクトを作成
        font = ImageFont.truetype(font_path, font_size)
        
        # テキストサイズを測定
        text_width, text_height = self.measure_text_size(lines, font, line_spacing)
        
        # テキストの描画位置を計算
        start_x, start_y = self.calculate_text_position(
            text_width, text_height, image_width, image_height, margin, alignment
        )
        
        # 画像を作成
        image = Image.new('RGB', (image_width, image_height), color=bg_color)
        draw = ImageDraw.Draw(image)
        
        # テキストを行ごとに描画
        current_y = start_y
        
        for i, line in enumerate(lines):
            if line.strip():  # 空行ではない場合
                # 行の幅を測定してX座標を計算
                bbox = font.getbbox(line)
                line_width = bbox[2] - bbox[0]
                line_height = bbox[3] - bbox[1]
                
                if alignment == "left":
                    line_x = start_x
                elif alignment == "right":
                    line_x = start_x + (text_width - line_width)
                else:  # center
                    line_x = start_x + (text_width - line_width) // 2
                
                draw.text((line_x, current_y), line, font=font, fill=text_color)
            else:
                # 空行の場合は高さだけ応用
                line_height = font.size
            
            # 次の行のY座標を計算
            if i < len(lines) - 1:  # 最後の行ではない場合
                current_y += int(line_height * line_spacing)
        
        # 画像を保存
        try:
            # 出力ディレクトリを作成
            output_path_obj = Path(output_path)
            output_path_obj.parent.mkdir(parents=True, exist_ok=True)
            
            # フォーマットと品質を設定
            image_format = output_config.get('format', 'PNG').upper()
            quality = output_config.get('quality', 9)
            
            if image_format in ['JPEG', 'JPG']:
                # JPEGの場合、RGBモードに変換（透明度を除去）
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                image.save(output_path, format='JPEG', quality=quality, optimize=True)
            else:
                # PNGの場合
                image.save(output_path, format='PNG', optimize=True)
            
        except Exception as e:
            raise OSError(f"画像の保存に失敗しました: {e}") from e
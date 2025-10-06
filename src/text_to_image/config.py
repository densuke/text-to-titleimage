"""設定ファイル読み込み・管理モジュール"""

import sys
from pathlib import Path
from typing import Dict, List, Optional, Any

if sys.version_info >= (3, 11):
    import tomllib
else:
    try:
        import tomli as tomllib
    except ImportError:
        raise ImportError(
            "Python 3.11未満の環境では tomli パッケージが必要です: uv add tomli"
        )


class Config:
    """設定管理クラス"""
    
    def __init__(self, config_path: Optional[Path] = None):
        """設定を初期化する
        
        Args:
            config_path: 設定ファイルのパス。Noneの場合はデフォルト設定を使用
        """
        self.config = self._load_default_config()
        
        if config_path and config_path.exists():
            self._load_config_file(config_path)
    
    def _load_default_config(self) -> Dict[str, Any]:
        """デフォルト設定を返す"""
        return {
            "font": {
                "family": None,
                "families": [],
                "path": None,
                "color": "#000000",
                "fallback_to_system": True,
            },
            "image": {
                "width": 800,
                "height": 600,
                "background_color": "#FFFFFF",
                "margin": 20,
            },
            "text": {
                "line_spacing": 1.2,
                "alignment": "center",
                "max_font_size": 200,
                "min_font_size": 10,
                "font_size_step": 1,
            },
            "output": {
                "default_filename": "output.png",
                "quality": 9,
                "format": "PNG",
            },
        }
    
    def _load_config_file(self, config_path: Path) -> None:
        """設定ファイルを読み込む
        
        Args:
            config_path: 設定ファイルのパス
            
        Raises:
            FileNotFoundError: 設定ファイルが見つからない場合
            tomllib.TOMLDecodeError: TOML形式が不正な場合
        """
        try:
            with open(config_path, "rb") as f:
                file_config = tomllib.load(f)
            
            # 設定をマージ（ファイル設定が優先）
            self._merge_config(self.config, file_config)
            
        except Exception as e:
            raise ValueError(f"設定ファイルの読み込みに失敗しました: {e}") from e
    
    def _merge_config(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """設定をマージする（再帰的）
        
        Args:
            base: ベース設定（変更される）
            override: 上書き設定
        """
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value
    
    def get(self, section: str, key: Optional[str] = None) -> Any:
        """設定値を取得する
        
        Args:
            section: セクション名
            key: キー名（Noneの場合はセクション全体を返す）
            
        Returns:
            設定値
            
        Raises:
            KeyError: セクションまたはキーが存在しない場合
        """
        if section not in self.config:
            raise KeyError(f"設定セクション '{section}' が見つかりません")
        
        if key is None:
            return self.config[section]
        
        if key not in self.config[section]:
            raise KeyError(f"設定キー '{section}.{key}' が見つかりません")
        
        return self.config[section][key]
    
    def set(self, section: str, key: str, value: Any) -> None:
        """設定値を設定する（ランタイム上書き用）
        
        Args:
            section: セクション名
            key: キー名
            value: 設定値
        """
        if section not in self.config:
            self.config[section] = {}
        
        self.config[section][key] = value
    
    def validate(self) -> List[str]:
        """設定の妥当性をチェックする
        
        Returns:
            エラーメッセージのリスト（空の場合は問題なし）
        """
        errors = []
        
        # 画像サイズの検証
        try:
            width = self.get("image", "width")
            height = self.get("image", "height")
            if not isinstance(width, int) or width <= 0:
                errors.append("image.width は正の整数である必要があります")
            if not isinstance(height, int) or height <= 0:
                errors.append("image.height は正の整数である必要があります")
        except KeyError as e:
            errors.append(str(e))
        
        # フォントサイズの検証
        try:
            min_size = self.get("text", "min_font_size")
            max_size = self.get("text", "max_font_size")
            if not isinstance(min_size, int) or min_size <= 0:
                errors.append("text.min_font_size は正の整数である必要があります")
            if not isinstance(max_size, int) or max_size <= 0:
                errors.append("text.max_font_size は正の整数である必要があります")
            if min_size >= max_size:
                errors.append("text.min_font_size は text.max_font_size より小さい必要があります")
        except KeyError as e:
            errors.append(str(e))
        
        # 配置の検証
        try:
            alignment = self.get("text", "alignment")
            if alignment not in ["left", "center", "right"]:
                errors.append("text.alignment は 'left', 'center', 'right' のいずれかである必要があります")
        except KeyError as e:
            errors.append(str(e))
        
        return errors
"""CLIインターフェースモジュール"""

import sys
from pathlib import Path
from typing import Optional

import click

from .config import Config
from .renderer import TextRenderer
from .font_finder import FontFinder


@click.command()
@click.argument('text', required=False)
@click.option('--config', '-c', 'config_path', 
              type=click.Path(exists=True, path_type=Path),
              help='設定ファイルのパス')
@click.option('--output', '-o', 'output_path',
              type=click.Path(path_type=Path),
              help='出力ファイルのパス')
@click.option('--font-family', 'font_family',
              help='フォントファミリー名')
@click.option('--width', type=int, help='画像の幅')
@click.option('--height', type=int, help='画像の高さ')
@click.option('--background-color', 'bg_color', help='背景色 (#RRGGBB)')
@click.option('--text-color', help='テキスト色 (#RRGGBB)')
@click.option('--alignment', type=click.Choice(['left', 'center', 'right']),
              help='テキスト配置')
@click.option('--margin', type=int, help='余白サイズ')
@click.option('--list-fonts', is_flag=True, help='利用可能なフォント一覧を表示')
@click.option('--generate-config', 'gen_config', is_flag=True, help='設定ファイルテンプレートを生成')
@click.option('--debug', is_flag=True, help='デバッグ出力を有効にする')
def main(text: Optional[str], config_path: Optional[Path], 
         output_path: Optional[Path], font_family: Optional[str],
         width: Optional[int], height: Optional[int], 
         bg_color: Optional[str], text_color: Optional[str],
         alignment: Optional[str], margin: Optional[int],
         list_fonts: bool, gen_config: bool, debug: bool):
    """テキストから画像を生成するツール
    
    TEXT: 描画するテキスト（\nで改行）
    """
    # フラグ処理
    if list_fonts:
        show_fonts()
        return
        
    if gen_config:
        generate_config_file()
        return
        
    if not text:
        click.echo("エラー: テキストを指定してください")
        click.echo("使用例: uv run python main.py 'こんにちは世界'")
        click.echo("または: uv run python main.py --help")
        return
    
    # テキスト内のエスケープ文字を変換（\nを実際の改行に）
    text = text.replace('\\n', '\n').replace('\\t', '\t')
    
    try:
        # 設定ファイル自動検索: config.toml が存在する場合は使用
        if not config_path:
            default_config_path = Path("config.toml")
            if default_config_path.exists():
                config_path = default_config_path
                click.echo(f"設定ファイル {config_path} を自動的に読み込みました")
        
        # 設定を読み込み
        config = Config(config_path)
        
        # コマンドライン引数で設定を上書き
        if font_family:
            config.set('font', 'family', font_family)
        if width:
            config.set('image', 'width', width)
        if height:
            config.set('image', 'height', height)
        if bg_color:
            config.set('image', 'background_color', bg_color)
        if text_color:
            config.set('font', 'color', text_color)
        if alignment:
            config.set('text', 'alignment', alignment)
        if margin:
            config.set('image', 'margin', margin)
        
        # 設定を検証
        errors = config.validate()
        if errors:
            click.echo("設定エラー:", err=True)
            for error in errors:
                click.echo(f"  - {error}", err=True)
            ctx.exit(1)
        
        # 出力パスを決定
        if not output_path:
            output_path = Path(config.get('output', 'default_filename'))
        
        # テキストを画像に描画
        renderer = TextRenderer(config.config, debug=debug)
        renderer.render_text_to_image(text, str(output_path))
        
        click.echo(f"画像を生成しました: {output_path}")
        
    except Exception as e:
        click.echo(f"エラー: {e}", err=True)
        sys.exit(1)


def show_fonts():
    """利用可能な日本語フォントを一覧表示する"""
    try:
        finder = FontFinder()
        fonts = finder.list_japanese_fonts()
        
        if not fonts:
            click.echo("日本語サポートフォントが見つかりませんでした。")
            return
        
        click.echo(f"利用可能な日本語フォント ({len(fonts)}個):")
        click.echo()
        
        for font in fonts:
            click.echo(f"  フォント名: {font['name']}")
            click.echo(f"  パス:     {font['path']}")
            click.echo()
        
        click.echo("使用例:")
        click.echo(f"  uv run text-to-image 'テスト' --font-family '{fonts[0]['name']}'")
        
    except Exception as e:
        click.echo(f"エラー: {e}", err=True)


def generate_config_file():
    """設定ファイルのテンプレートを生成する"""
    output_path = Path('config.toml')
    try:
        # テンプレートファイルのパスを取得
        template_path = Path(__file__).parent.parent.parent / 'config-template.toml'
        
        if not template_path.exists():
            click.echo("テンプレートファイルが見つかりません", err=True)
            return
        
        # 既存ファイルの上書き確認
        if output_path.exists():
            if not click.confirm(f'"{output_path}" は既に存在します。上書きしますか?'):
                click.echo("キャンセルしました")
                return
        
        # テンプレートをコピー
        import shutil
        shutil.copy2(template_path, output_path)
        
        click.echo(f"設定ファイルテンプレートを生成しました: {output_path}")
        click.echo()
        click.echo("編集後、以下のように使用できます:")
        click.echo(f"  uv run text-to-image 'こんにちは\\n世界' --config {output_path}")
        
    except Exception as e:
        click.echo(f"エラー: {e}", err=True)


# フォントテスト機能は省略（シンプル化のため）


if __name__ == '__main__':
    main()
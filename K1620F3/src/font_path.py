from pathlib import Path
import os
def font_path(italic=False):
    style='Italic' if italic else 'Regular'
    name=f'LiberationSans-{style}.ttf'
    win='ariali.ttf' if italic else 'arial.ttf'
    places=[Path(os.getenv('KURS26_FONTS',str(Path(__file__).parent/'fonts')))/name,
            Path('/usr/share/fonts/truetype/liberation')/name,Path('/usr/share/fonts/truetype/liberation2')/name,
            Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/win,
            Path('/Library/Fonts')/name]
    for f in places:
        if f.is_file():return str(f)
    raise FileNotFoundError(f'Set KURS26_FONTS to the directory containing {name}')

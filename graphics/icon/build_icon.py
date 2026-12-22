#!/usr/bin/env python3
"""Erzeugt das App-Symbol in allen Größen aus einer einzigen Zeichnung.

Aufruf: python3 graphics/icon/build_icon.py <pfad zu chrome-headless-shell>
Die Zeichnung liegt in der 108er-Fläche des adaptiven Symbols, alles innerhalb der sicheren
Zone (Kreis mit Radius 33 um die Mitte), damit kein Launcher etwas abschneidet.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "app/src/main/res"
BACKGROUND, SHIELD = "#07110B", "#4ADE80"  # dieselben Werte wie surface_page und action_primary in values-night

OUTLINE = "M34,37.5L54,30L74,37.5V53C74,66 66,74.5 54,79C42,74.5 34,66 34,53Z"
# "Pu", das Zeichen für Plutonium im Periodensystem
LETTERS = "M35,70V39H43.5A8.5,8.5 0,0 1,43.5 56H35M61,50V62.5A6.25,6.25 0,0 0,73.5 62.5V50M73.5,61V69.5"
LETTER_SCALE, LETTER_SHIFT = 0.68, -1.5


def vector(shield, letters, size=108, viewport=108, shift=0, scale=1.0, outline=False):
    """outline: einfarbige Fassung. Dort trägt der Schild nur eine Kontur, sonst verschwänden die Buchstaben."""
    fill = "" if outline else f'''
            android:fillColor="{shield}"'''
    return f'''<?xml version="1.0" encoding="utf-8"?>
<!-- Erzeugt von graphics/icon/build_icon.py -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="{size}dp"
    android:height="{size}dp"
    android:viewportWidth="{viewport}"
    android:viewportHeight="{viewport}">
    <group
        android:scaleX="{scale}"
        android:scaleY="{scale}"
        android:translateX="{shift}"
        android:translateY="{shift}">
        <path{fill}
            android:pathData="{OUTLINE}"
            android:strokeWidth="{4 if outline else 3}"
            android:strokeColor="{shield}"
            android:strokeLineJoin="round" />
        <group
            android:pivotX="54"
            android:pivotY="54"
            android:scaleX="{LETTER_SCALE}"
            android:scaleY="{LETTER_SCALE}"
            android:translateY="{LETTER_SHIFT}">
            <path
                android:pathData="{LETTERS}"
                android:strokeWidth="6.5"
                android:strokeColor="{letters}"
                android:strokeLineCap="round"
                android:strokeLineJoin="round" />
        </group>
    </group>
</vector>
'''


def svg(box, clip):
    x, y, size = box
    mask = {"none": f'<rect x="{x}" y="{y}" width="{size}" height="{size}"/>',
            "round": f'<circle cx="54" cy="54" r="{size / 2}"/>',
            "square": f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size * .2}"/>'}[clip]
    offset = 54 - 54 * LETTER_SCALE
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {size} {size}" style="display:block;width:100vw;height:100vh">
<clipPath id="c">{mask}</clipPath><g clip-path="url(#c)"><rect width="108" height="108" fill="{BACKGROUND}"/>
<path d="{OUTLINE}" fill="{SHIELD}" stroke="{SHIELD}" stroke-width="3" stroke-linejoin="round"/>
<path transform="translate({offset} {offset + LETTER_SHIFT}) scale({LETTER_SCALE})" d="{LETTERS}" fill="none" stroke="{BACKGROUND}" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/></g></svg>'''


def render(chrome, target, pixels, clip):
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder, "icon.html")
        page.write_text(f'<!doctype html><body style="margin:0">{svg((18, 18, 72), clip)}')
        subprocess.run([chrome, "--headless", "--hide-scrollbars", "--default-background-color=00000000",
                        f"--window-size={pixels},{pixels}", f"--screenshot={target}", page.as_uri()],
                       check=True, capture_output=True)


def main(chrome):
    (RES / "drawable/ic_launcher_foreground.xml").write_text(vector(SHIELD, BACKGROUND))
    # Einfarbige Fassung für "Symbole mit Design": Das System färbt sie ein.
    (RES / "drawable/ic_launcher_monochrome.xml").write_text(vector("#FFFFFF", "#FFFFFF", outline=True))
    # Marke für den ersten Start, ohne den Rand des Launcher-Symbols
    (RES / "drawable/brand_mark.xml").write_text(vector(SHIELD, BACKGROUND, size=72, viewport=54, shift=-27))
    # Statusleiste: 24er-Fläche, Zeichnung (53 hoch, Mitte 54) auf 22 Einheiten verkleinert.
    scale = round(22 / 53, 4)
    (RES / "drawable/ic_notification.xml").write_text(
        vector("#FFFFFF", "#FFFFFF", size=24, viewport=24, shift=round(12 - 54 * scale, 4), scale=scale, outline=True))
    (RES / "values/ic_launcher_background.xml").write_text(
        f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">{BACKGROUND}</color>\n</resources>\n')
    for density, pixels in {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}.items():
        render(chrome, RES / f"mipmap-{density}/ic_launcher.png", pixels, "square")
        render(chrome, RES / f"mipmap-{density}/ic_launcher_round.png", pixels, "round")
    # Google Play rundet selbst ab und verlangt ein volles Quadrat.
    for target in ("app/src/main/ic_launcher-playstore.png", "fastlane/metadata/android/en-US/images/icon.png"):
        render(chrome, ROOT / target, 512, "none")
        # Play verlangt ein 32-Bit-PNG mit Alphakanal.
        Image.open(ROOT / target).convert("RGBA").save(ROOT / target, optimize=True)


if __name__ == "__main__":
    main(sys.argv[1])

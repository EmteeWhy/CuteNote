"""Run after rebuilding the fonts with sources/build.py."""
from pathlib import Path
import unittest
from unicodedata import lookup

from fontTools.ttLib import TTFont


class MathTests(unittest.TestCase):
    def test_greek(self):
        fonts = Path(__file__).parents[1] / "fonts"
        for name in (
            "CuteNote-Regular.ttf", "CuteNote-Bold.ttf", "CuteNoteSC-Regular.ttf",
            "CuteNote-Regular.woff2", "CuteNote-Bold.woff2",
        ):
            with self.subTest(font=name), TTFont(fonts / name) as f:
                self.check_font(f)

    def check_font(self, f):
        cmap = f.getBestCmap()

        def points(code):
            return f["glyf"][cmap[code]].coordinates

        for style in ("BOLD", "ITALIC", "BOLD ITALIC", "SANS-SERIF BOLD", "SANS-SERIF BOLD ITALIC"):
            prefix = f"MATHEMATICAL {style} "
            self.assertIn(ord(lookup(prefix + "CAPITAL THETA SYMBOL")), cmap)
            for letter in ("EPSILON", "THETA", "PHI"):
                plain = ord(lookup(prefix + "SMALL " + letter))
                variant = ord(lookup(prefix + letter + " SYMBOL"))
                self.assertNotEqual(points(plain), points(variant), prefix + letter)


if __name__ == "__main__":
    unittest.main()

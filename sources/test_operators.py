"""Run after rebuilding the fonts with sources/build.py."""
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont


class MathTests(unittest.TestCase):
    def test_operators(self):
        fonts = Path(__file__).parents[1] / "fonts"
        for name in (
            "CuteNote-Regular.ttf", "CuteNote-Bold.ttf", "CuteNoteSC-Regular.ttf",
            "CuteNote-Regular.woff2", "CuteNote-Bold.woff2",
        ):
            with self.subTest(font=name), TTFont(fonts / name) as f:
                self.check_font(f)

    def check_font(self, f):
        math = f["MATH"].table
        variants = math.MathVariants
        groups = dict(zip(variants.VertGlyphCoverage.glyphs, variants.VertGlyphConstruction))
        cmap = f.getBestCmap()

        def sizes(ch):
            return [r.AdvanceMeasurement for r in groups[cmap[ord(ch)]].MathGlyphVariantRecord]

        threshold = math.MathConstants.DisplayOperatorMinHeight
        for ch in "∐⨁⨂⨀":
            with self.subTest(operator=ch):
                heights = sizes(ch)
                self.assertEqual(heights, sizes("∏"))
                self.assertLess(heights[0], threshold)
                self.assertGreaterEqual(heights[-1], threshold)


if __name__ == "__main__":
    unittest.main()

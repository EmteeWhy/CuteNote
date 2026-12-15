"""Run after rebuilding the fonts with sources/build.py."""
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont


class MathTests(unittest.TestCase):
    def test_scripts(self):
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
        info = math.MathGlyphInfo
        extended = set(info.ExtendedShapeCoverage.glyphs)
        corrections = set(info.MathItalicsCorrectionInfo.Coverage.glyphs)
        for base, group in groups.items():
            for record in group.MathGlyphVariantRecord:
                self.assertIn(record.VariantGlyph, extended, base)
        integrals = "∫∬∭⨌∮∯∰∱∲∳"
        for ch in integrals + "∑∏⋃⋂⋀⋁":
            group = groups[f.getBestCmap()[ord(ch)]]
            sizes = [r.AdvanceMeasurement for r in group.MathGlyphVariantRecord]
            self.assertLess(sizes[0], math.MathConstants.DisplayOperatorMinHeight, ch)
            self.assertGreaterEqual(sizes[-1], math.MathConstants.DisplayOperatorMinHeight, ch)
            self.assertEqual(sizes, sorted(set(sizes)), ch)
            if ch in integrals:
                for r in group.MathGlyphVariantRecord:
                    self.assertIn(r.VariantGlyph, corrections, ch)


if __name__ == "__main__":
    unittest.main()

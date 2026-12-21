"""Regression checks for the paired CuteNote and CuteNote Text TTFs."""

import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parents[1] / "fonts"


def stretch_glyphs(font):
    variants = font["MATH"].table.MathVariants
    return {
        record.VariantGlyph
        for group in variants.VertGlyphConstruction
        for record in group.MathGlyphVariantRecord
    } - set(font.getBestCmap().values())


def encoded_glyphs(font):
    # Read the compiled outlines directly, including the large SC character set.
    data = font.reader["glyf"]
    offsets = font["loca"].locations
    for cp, name in sorted(font.getBestCmap().items()):
        i = font.getGlyphID(name)
        yield cp, font["hmtx"][name], data[offsets[i] : offsets[i + 1]]


class TextTest(unittest.TestCase):
    def test_pairs(self):
        for suffix in ("-Regular", "-Bold", "SC-Regular"):
            with (
                self.subTest(face=suffix),
                TTFont(FONTS / f"CuteNote{suffix}.ttf") as full,
                TTFont(FONTS / f"CuteNoteText{suffix}.ttf") as text,
            ):
                self.assertNotEqual(full["name"].getDebugName(1), text["name"].getDebugName(1))
                self.assertEqual(text["name"].getDebugName(6), f"CuteNoteText{suffix}")
                self.assertTrue(stretch_glyphs(full))
                self.assertFalse(stretch_glyphs(text))
                # The complete font box must fit inside a two-em input field.
                head = text["head"]
                self.assertLess(head.yMax - head.yMin, 2 * head.unitsPerEm)
                for a, b in zip(encoded_glyphs(full), encoded_glyphs(text), strict=True):
                    self.assertEqual(a, b, f"Character, metrics or outline at U+{a[0]:04X}")


if __name__ == "__main__":
    unittest.main()

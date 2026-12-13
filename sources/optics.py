"""Optical sizes for scripts and nested fractions."""

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import pathops as po, unicodedata as ud


def graded(shape, grade, shift):
    p = shape.transform(1, 0, 0, 1, shift, 0)
    edge = p.transform()
    edge.stroke(grade, po.LineCap.ROUND_CAP, po.LineJoin.ROUND_JOIN, 3)
    edge.convertConicsToQuads(0.25)
    edge.simplify(clockwise=True)
    q = po.op(p, edge, po.PathOp.UNION, clockwise=True)
    pen = TTGlyphPen(None)
    q.draw(Cu2QuPen(pen, 0.65))
    g = pen.glyph()
    g.recalcBounds(None)
    return g


def apply_grades(f, bold):
    cmap = f.getBestCmap()
    gs = f.getGlyphSet()
    features = ["", "", ""]
    for cp, k in sorted(cmap.items()):
        ch = chr(cp)
        if not (
            (cp < 128 and ch.isalnum())
            or ch in ".,!:;+-=±−÷×∙·⋅∓≈≠≤≥<>∞∂∇ℓℎℕℤℝℂℚ%"
            or 0x391 <= cp <= 0x3D6
            or 0x1D400 <= cp <= 0x1D7FF
        ):
            continue
        if "BOLD" in ud.name(ch, "") and cp > 0x1D400:
            continue
        if (k + ".cn1") in f["glyf"]:
            continue
        p = po.Path()
        gs[k].draw(p.getPen(glyphSet=gs))
        if not p.points:
            continue
        normal = ud.normalize("NFKC", ch)
        # Preserve white space in small counters, especially for the dotted zero.
        factor = (
            0.72 if normal in "0e8gB68θβΦδ" else (0.86 if normal in "sfa945πρ" else 1)
        )
        if ch in ".,;:⋅∙·":
            factor = 0.68
        adv = f["hmtx"][k][0]
        variants = []
        for level, amount in enumerate([26, 42] if not bold else [24, 36], 1):
            grade = round(amount * factor)
            spacing = round(grade * 0.58)
            alt = k + ".cn" + str(level)
            for adjust in [0, 0.2, -0.2, 0.5, -0.5, 1, -1, 2, -2]:
                try:
                    g = graded(p, grade + adjust, spacing)
                    break
                except po.PathOpsError:
                    print("retry", k, adjust)
            else:
                raise RuntimeError(k)
            f["glyf"][alt] = g
            f["hmtx"][alt] = (adv + 2 * spacing, g.xMin)
            features[level] += f"sub {k} by {alt};\n"
            variants.append(alt)
        features[0] += f"sub {k} from [{' '.join(variants)}];\n"
    f["maxp"].numGlyphs = len(f.getGlyphOrder())
    fea = "languagesystem DFLT dflt;\nlanguagesystem math dflt;\n"
    for tag, body in zip(["ssty", "ss01", "ss02"], features):
        fea += f"feature {tag} {{\n{body}}} {tag};\n"
    addOpenTypeFeaturesFromString(f, fea)

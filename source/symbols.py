"""Display the project's shared sign using each family's own Om form."""
from fontTools.ttLib import TTFont
from profiles import source

SVASTI = '࿗'  # U+0FD7, right-facing with dots
OM_FORMS = {
    'Nagari-Brahmi': 'ॐ', 'Gujarati-Brahmi': 'ૐ', 'Tamil-Brahmi': 'ௐ',
    'Tibetan-Brahmi': 'ༀ', 'Grandhi-Brahmi': '𑍐', 'Tirhuta-Brahmi': '𑓇',
    'Warang-Citi-Brahmi': '𑣿', 'Gunjala-Gondi-Brahmi': '𑶘',
}


def install_symbols(font, family):
    if family in OM_FORMS:
        # Alias the native glyph; keep its original character available too.
        name = font.getBestCmap()[ord(OM_FORMS[family])]
    else:
        # Use the dotted sign from the bundled Tibetan face at the same scale.
        with TTFont(source('Tibetan-Brahmi')) as donor:
            assert donor['head'].unitsPerEm == font['head'].unitsPerEm
            original = donor.getBestCmap()[ord(SVASTI)]
            glyph = donor['glyf'][original]
            assert not glyph.isComposite()
            glyph.removeHinting()
            name = 'uni0FD7'
            font['glyf'][name] = glyph
            font['hmtx'][name] = donor['hmtx'][original]
        font.setGlyphOrder(font['glyf'].glyphOrder)
        font['maxp'].numGlyphs = len(font.getGlyphOrder())
    for sub in font['cmap'].tables:
        if sub.isUnicode() and sub.format in (4, 12):
            sub.cmap[ord(SVASTI)] = name

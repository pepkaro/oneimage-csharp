# Tf resize preserves text state

Original MIT raster integration for ISO32000-1:2008 §9.3.1/Table105 Tf, §9.3.2 Tc and §9.4.4 text-space advancement. Tf selects a font and size; it does not reset character spacing or accumulated text position. Tc is not multiplied by font size. A one-em Type3 square follows §9.6.5/Table112/Table113 d1 metrics and contains only shape painting.

The subject shows three glyphs in one BT/ET with positive sizes20,40,20 and Tc6. Independent origins16,42,88 follow advances26 and46. Two control panels use individually positioned glyphs and filled rectangles. One1353-byte PDF1.7,384×128, six objects, two streams and38 disjoint inset guards. No external fonts, annotations, transparency, malformed inputs or borrowed assets.

Six pinned reference views at72/144 DPI passed344,760 literal interior checks, zero wrong. Eighteen counterfactual comparisons reject clearing Tc, scaling Tc with font size and restarting at the line origin. Two focused OneImage rows passed114,920 saved-product interior checks, zero wrong. Standalone compilation used SDK10.0.403/runtime10.0.14, five hash-verified analyzers and warnings as errors, with zero diagnostics. Normal project build and full CI remain unverified.

References: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438 build0a4153349/Canvas1.1.1/Node24.22.3; native MuPDF1.26.11/PyMuPDF1.26.6. CropBox, opaque white, annotations off, display intent. Loaded OneImage/OneImage.Pdf1.11.1 and OnePDF/Fonts1.18 hashes are recorded. Agreement covers declared interiors and dimensions, not antialiased edges or encoded PNG equality.

The exact seven-source audit distinguishes this sequence from stock fixed-size CharacterSpacing/TextMatrixScalesWithFontSize, BT reset, Form font restoration, negative-size spacing, Type3 FontMatrix and initial corpus controls. No basic spacing, font-size, parser or glyph re-credit; no verified upstream visual mapping, full-row or suite claim. Original authoring headers and manifest remain immutable preflight records; qualification-summary.json records completed execution.

Replay node author.mjs and node self-test.mjs, then python strict-structure.py. Verify loaded pins before references.py with PDFJS_ROOT; score using verify-captures.py and verify-wrong-models.py. Run FontResizeTextStateTests and independently score saved RGBA with verify-product-captures.py. The numbered asset folder includes verify-assets.py for the selected expected images.

Test only; no production change, merge or release.

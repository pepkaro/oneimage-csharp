# Balanced literal parentheses in text painting

Original MIT raster integration for ISO 32000-2:2020 amended §7.3.4.2 and §9.4.3. The literal ((X)) delivers character data bytes 28 58 29; outer delimiters are removed, balanced inner parentheses remain. The declared PDF version is 2.0 and the original uses ordinary Type3 glyph procedures with valid widths/bounds.

The raw text panel, ordinary L/X/R aliases to identical authored glyphs, explicit-position text and independent flat rectangles define the same geometry. Fifty-seven disjoint inset guards score exact black/white with opaque alpha. Original geometric font only; no external or copied assets.

Validation: six reference views at 72/144 DPI, 839,520 guarded visits, zero wrong pixels. Eighteen omission-model comparisons fail by their frozen analytic counts. Two focused OneImage rows passed, 279,840 product guarded visits, zero wrong pixels. Standalone compilation used SDK 10.0.403/runtime 10.0.14, five verified analyzers and warnings as errors, with zero diagnostics. Normal project build and full CI are unverified. OneImage/OneImage.Pdf 1.11.1 use OnePDF/Fonts 1.18; this is not a separate OnePDF 1.22 result.

References: PDFium 153.0.7999.0/pypdfium2 5.13.0; native MuPDF 1.26.11/PyMuPDF 1.26.6; PDF.js 6.5.438 build 0a4153349, Canvas 1.1.1, Node 24.22.3. Opaque white background, CropBox, annotations off. Receipts preserve dimensions, hashes and settings. Agreement covers declared interiors, not every edge or encoded PNG equality.

The exact existing OnePDF lexer assertion already checks nested literal parsing. This adds raster integration only. No upstream visual mapping, full-row coverage or suite parity is claimed; the bounded exact-source audit does not assert absence in unseen history. Original preflight comments and manifest status are immutable authoring records; qualification-summary.json records actual execution.

Replay node author.mjs and node self-test.mjs; then python strict-structure.py. With the exact verified dependencies, set PDFJS_ROOT to pdfjs-dist and run references.py, verify-captures.py and verify-wrong-models.py. Run the focused xUnit class BalancedLiteralParenthesesPaintTests; saved RGBA can be checked with verify-product-captures.py. verify-assets.py in the clause folder independently checks the selected images and original hashes.

Test-only addition. No production change, merge or release.

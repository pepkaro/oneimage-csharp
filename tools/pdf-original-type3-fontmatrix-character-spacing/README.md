# Type3 FontMatrix and unscaled character spacing

Original MIT PDF 1.7 and focused regression for ISO 32000-1:2008 §9.3.2, §9.4.4 and §9.6.5/Table 112. A nonuniform Type3 FontMatrix `[.002 0 0 .001 0 0]` converts a 500-unit glyph width to one text-space unit. At font size 20 with Tc=8, the advance is `500 × .002 × 20 + 8 = 28` points. Glyph origins are 16,44,72. Character spacing does not acquire the glyph-space FontMatrix scale.

The original glyph is a 400×400-unit rectangle, painting 16×8 points. It uses a complete ordinary Encoding, CharProcs, Resources, indirect Widths, matching d1 metrics and accurate glyph/font bounds. Four panels show the subject, zero-Tc control, separately positioned glyphs and independently filled flat rectangles. Tz=100, Tw=0, Ts=0; no external fonts or annotation layers.

All 149 frozen opaque black/white regions and dimensions pass in six captures: PDFium 153.0.7999.0/pypdfium2 5.13.0, MuPDF 1.26.11/PyMuPDF 1.26.6, PDF.js 6.5.438 build 0a4153349 with Node24.22.3 and Canvas1.1.1, at72/144DPI. White background, visible CropBox, annotations off, display intent. Expected PNGs are the two PDFium captures selected after agreement. This is interior agreement, not byte-identical PNG or antialiased-edge parity. Glyph-outline clearance is at least1.25points; 5764/23056pixel visits per view.

Two unique xUnit rows were discovered and each executed once, both passing. One focused compilation used five pinned analyzers with warnings as errors and zero diagnostics. Actual loaded OneImage/OneImage.Pdf1.11.1 commit eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12, OnePDF/Fonts1.18.0 commit7dfb0e36ef830358c9d854328564e4e7cdd4a924. Inspected OnePDF1.22 source is distinct from the executed dependency. Normal project build and full CI remain pending.

The incorrectly scaled-Tc model fails96/384interior pixels at72/144DPI. OmittingTc, normalizingType3width or omitting the subject also fails. Exact clean-source replay reproduces the PDF, oracle and C# without extra captures or executions. Six successful reference captures were retained; one initial PDF.js module-location setup failure produced no image. Only the missing views were then captured; no successful capture was repeated. See reference-invocation-accounting.json.

The source audit distinguishes existing normalized-matrix spacing, nonuniform matrix withTc0, rotated FontMatrix advance, translated font origin and negative font-size/word-spacing assertions. Only nonuniform FontMatrix versus unscaledTc is new. No exact upstream scene mapping is verified; this is an ISO-only original with no suite-parity claim.

## Files and replay

Fixture, oracle, expected images and provenance: `tests/testdata/pdf-original-v2/09-Text/09.03-Text-state-parameters-and-operators/09.03.02-Character-spacing/type3-fontmatrix-character-spacing`. Self-contained regression: `tests/OneImage.Pdf.Tests/Type3FontMatrixCharacterSpacingTests.cs`. This directory retains the generator/template, flat analytic model, exact source audit, pins, all six captures and grading receipts.

For source replay, copy author.py and author-template.cs.txt to an empty directory and run Python author.py. For reference replay, colocate the generated original.pdf,oracle.json and C# beside the tools, install the exact versions in pdfjs-package-lock.json and runtime-public-pins.json, set PDFJS_ROOT to the installed pdfjs-dist package directory (not its npm parent), then run references.py and verify-captures.py. The 13 frozen files must be colocated. The C# test embeds hash-checked input/oracle bytes and uses the repository test project. grade-product.py additionally expects locally configured runtime-pins.json plus focused runner logs; it is a grader, not an installer.

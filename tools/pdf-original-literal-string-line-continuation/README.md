# Literal string line continuation reaches text painting

Original MIT raster integration for ISO32000-1:2008 §7.3.4.2. A writer may split a literal string using a reverse solidus followed by an end-of-line marker. A reader disregards both, obtaining the same bytes as the unsplit string. This fixture exercises ordinary LF, CR and CRLF separately. No decoded newline, space or extra glyph is expected.

Three subject rows each decode to code65 three times. An original one-em Type3 square at size16 with Tc8 yields origins16,40,64. Each row has an independent hex-string control and filled-rectangle control. One1708-byte PDF1.7,400×192, six objects, two streams and74 disjoint inset guards. All references use white background, visible CropBox, annotations off and display intent. No external fonts, malformed streams, copied or private assets.

The frozen PDF, literal decoded-string oracle and exact executable source precede captures. Strict structure checks verify all six text strings decode to414141, font metrics, every physical line-ending form, xref offsets and page bounds. Independently generated synthetic arrays test wrong origin, dimensions, altered interior and missing engine detection; those arrays are scorer tests, not PDF evidence.

Six pinned reference views at72/144 DPI passed375,360 literal interior checks, zero wrong. Eighteen comparisons reject three frozen incorrect continuation models. Two focused OneImage rows passed125,120 saved-product checks, zero wrong. Standalone compilation used SDK10.0.403/runtime10.0.14, five hash-verified analyzers and warnings as errors, with zero diagnostics. Normal project build and full CI remain unverified.

References: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438 build0a4153349/Canvas1.1.1/Node24.22.3; native MuPDF1.26.11/PyMuPDF1.26.6. Loaded OneImage/OneImage.Pdf1.11.1 and OnePDF/Fonts1.18 hashes are recorded. Agreement covers declared interiors and dimensions, not antialiased edges or encoded PNG equality.

The exact OnePDF StringsNamesAndOperators test already covers CRLF continuation at the lexer layer. Existing Type3 raster assertions use plain strings; the balanced-parenthesis case tests a different literal-string rule. The original catalog has no explicit continued-string witness. This adds only the LF/CR/CRLF raster integration, with no lexer, basic glyph/advance, upstream visual-row or suite re-credit. This is a bounded exact-source audit, not an exhaustive unavailable-history absence claim.

Replay python author.py, python self-test.py and python strict-structure.py. Verify loaded pins before references.py with PDFJS_ROOT; score using verify-captures.py and verify-wrong-models.py. Run LiteralStringLineContinuationTests and independently score saved RGBA with verify-product-captures.py. The numbered asset folder contains verify-assets.py for selected expected images. Original manifest authoring status is immutable; qualification-summary.json records completed measurements.

Test only; no production change, merge or release.

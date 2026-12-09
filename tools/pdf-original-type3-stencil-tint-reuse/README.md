# Type3 stencil glyphs retint at every invocation

Original MIT raster integration for ISO 32000-1:2008 §9.6.5/Table113 and §8.9.6.2. A d1 Type3 glyph describes shape rather than color. Its color is supplied by graphics state each time text shows it. An image with own colors is not allowed in a d1 description; an image mask is expressly acceptable. This fixture has a legal font-owned stencil and no glyph color-setting operators.

One glyph is shown by three Tj operators in one text object, with red, blue and red caller fills. It uses the same font, glyph procedure and two-byte2x2 mask on every invocation. Two other panels use direct calls to the same stencil and independently filled flat quadrants. Mask bytes40/80, BPC1, Decode[0 1], no ColorSpace and Interpolate false produce colored top-left/bottom-right quadrants and untouched white gaps. FontMatrix .001, font size32, width1000 and Tc8 give glyph origins16,56,96. The original is a1558-byte PDF1.7,400x160, seven objects, three streams and53 disjoint inset guards. No external fonts, copied/private artwork, alpha, soft masks, patterns or recursive resources.

All six pinned reference views at72/144 DPI passed187,680 literal interior visits with zero wrong. Eighteen saved-reference/model comparisons reject cached-first-tint, inverted stencil and opaque-stencil models. Two focused OneImage rows passed62,560 independently scored saved-product visits with zero wrong. Standalone focused compilation used SDK10.0.403/runtime10.0.14, five hash-verified analyzers and warnings as errors, producing zero diagnostics. Normal project build and full CI remain unverified.

References: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438 build0a4153349/Canvas1.1.1/Node24.22.3; native MuPDF1.26.11/PyMuPDF1.26.6. Loaded OneImage/OneImage.Pdf1.11.1 and OnePDF/Fonts1.18 identities are recorded. Opaque white, visible CropBox, annotations off, display intent. Agreement concerns declared interiors and dimensions, not antialiased edges or encoded-PNG equality.

Exact prior assertions: baseline D1GlyphUsesTheCurrentFillColor paints a single path-only glyph in blue; direct ImageMaskPaintsWithTheFillColor has no glyph reuse. OnePDF FontJoinTests records ordinary path-based d1/d0 glyph behavior. PR187 uses a colored d0 glyph with an8-bit RGB image on two pages. Their generic d1, stencil decode/padding, font metrics, resource-owner and two-page coverage retain existing credit. This case adds only uncolored glyph-stencil tint reuse through red-blue-red.

The pinned PDF.js canvas source supplies an inspected ordinary Type3/mask route, but no exact upstream visual-manifest correspondence is established. The related simpletype3font label and basic support history do not prove this narrower assertion. No upstream PDF/image was retrieved or executed; no visual-row, full-row or suite parity credit is claimed.

Replay python author.py, python strict-structure.py and python self-test.py. Verify loaded pins before references.py with PDFJS_ROOT, then score verify-captures.py and verify-wrong-models.py. Run Type3StencilTintReuseTests and score its saved RGBA with verify-product-captures.py. The numbered asset folder includes verify-assets.py. Frozen manifest status records authoring; qualification-summary.json records measured qualification.

Test only; no production change, merge or release.

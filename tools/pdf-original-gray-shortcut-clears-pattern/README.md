# Gray shortcut replaces an active pattern

Original MIT raster regression for ISO 32000-1:2008 §8.6.8/Table 74 g, with §8.7.2–8.7.3 coloured tiling controls. The complete 0 g shortcut selects DeviceGray and gray zero. Since no DefaultGray override exists, the following fill is solid black. A later explicit Pattern selection restores stripes.

Five panels show pattern before, solid after, pattern reselection, flat solid and flat stripes. Cell and flat artwork use explicit DeviceGray cs/sc, independently of the single page-level g under test. The 1,024-byte PDF 1.7 has one 640×160 page, five objects, two streams and 85 disjoint inset guards. No fonts, images, masks, transparency, annotation synthesis or borrowed assets.

Six reference views at 72/144 DPI passed 604,200 guarded pixel checks with zero wrong. Twelve counterfactual comparisons failed by their frozen expected counts. Two focused OneImage rows passed 201,400 independently scored product checks, zero wrong. Standalone compilation used SDK 10.0.403/runtime 10.0.14, five verified analyzers and warnings as errors, with zero diagnostics. Normal project build and full CI remain unverified. OneImage/OneImage.Pdf 1.11.1 use OnePDF/Fonts 1.18; no separate OnePDF 1.22 result is claimed.

References: PDFium 153.0.7999.0/pypdfium2 5.13.0; native MuPDF 1.26.11/PyMuPDF 1.26.6; PDF.js 6.5.438 build 0a4153349/Canvas 1.1.1/Node 24.22.3. CropBox, opaque white, annotations off. Exact identities, hashes and settings are retained. Agreement covers declared interiors and dimensions, not every edge or encoded PNG equality.

Exact prior assertions cover basic Gray, standalone tiling patterns, color/pattern interpretation, the original 40-case corpus and direct-sh caller-color preservation. This adds only the shortcut transition raster assertion. No new basic-color, parser, standalone-pattern, upstream visual-row or suite credit is claimed. The immutable preflight manifest/header remain authoring records; standard-verification.json and qualification-summary.json record actual completed checks.

Replay node author.mjs, node self-test.mjs and python strict-structure.py. Verify exact loaded pins, then run references.py with PDFJS_ROOT, verify-captures.py and verify-wrong-models.py. Run GrayShortcutClearsPatternTests; grade saved product RGBA with verify-product-captures.py. The numbered clause folder includes verify-assets.py for the selected images.

Tests only; no production change, merge or release.

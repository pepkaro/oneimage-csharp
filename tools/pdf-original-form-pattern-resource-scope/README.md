# Form local Pattern resource selection

Original MIT raster integration test for ISO32000-1:2008 §7.8.3/Table33 Pattern, §8.10.2/Table95 Resources and §8.6.8/Table74 scn, with §8.7.2–8.7.3 colored tiling controls. An independent Form has its own complete resources, and scn selects a pattern from that current dictionary.

FormA and FormB contain identical Pattern/P selection and rectangle fill bytes, but their local Pattern dictionaries point to distinct objects7/8. The page's P points to object9. Eight panels show page-before, A, B, A-repeat, page-after and independent flat A/B/C controls. All cells explicitly set DeviceGray with cs/sc. One2912-byte PDF1.7,656×128, nine objects, six streams and92 disjoint inset guards. No fonts, images, masks, transparency, recursive Forms, missing resources, annotation synthesis or borrowed assets.

Six pinned reference views at72/144DPI passed432,960 literal interior checks, zero wrong. Eighteen counterfactual comparisons rejected the frozen wrong-scope models. Two focused OneImage rows passed144,320 independent product checks, zero wrong. Standalone compilation used SDK10.0.403/runtime10.0.14, five hash-verified analyzers and warnings as errors, with zero diagnostics. Normal project build and full CI remain unverified. Loaded OneImage/OneImage.Pdf1.11.1 and OnePDF/Fonts1.18 identities are recorded.

References: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438 build0a4153349/Canvas1.1.1/Node24.22.3; native MuPDF1.26.11/PyMuPDF1.26.6. CropBox, opaque white, annotations off, declared page transform. Agreement covers declared interiors and dimensions, not every edge or encoded PNG equality.

The closest source test, PatternsSelectedInAFormAreAnchoredToTheForm, uses the same pattern object on page and Form and checks anchoring. Existing scoped Shading and Font tests use different resource categories. This adds only contrasting Form-local Pattern selection, not general Form isolation, basic tiling, anchoring, name decoding, upstream visual-row or suite credit. Source inspection does not establish a defect. Original preflight headers/manifest remain immutable authoring records; standard-verification.json and qualification-summary.json record completed checks.

Replay node author.mjs and node self-test.mjs, then python strict-structure.py. Verify loaded pins before references.py with PDFJS_ROOT; score with verify-captures.py and verify-wrong-models.py. Run FormPatternResourceScopeTests and independently score saved RGBA with verify-product-captures.py. The numbered asset folder includes verify-assets.py for the selected PDFium images.

Test only; no production change, merge or release.

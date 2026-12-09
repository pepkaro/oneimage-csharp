# Line continuation after closepath

Original MIT regression for ISO32000-1:2008 §8.5.2.1/Table59 h and l. The exact primary text permits the finite sequence used here: h reaches the contour's starting point and terminates that subpath; a subsequent l begins from that current point on a new subpath. No synthesized annotation appearances are involved.

The subject closes a rectangular contour then appends a line without m. An explicit-move control and independently filled flat rectangles define the expected geometry. Guards distinguish continuation from the closed start versus the preclose endpoint, a dropped continuation and a lost closed contour. Existing closure, butt-cap, miter-join and parser behavior are controls, not new credit.

Validation: six pinned reference views at72/144DPI, 36240 guarded pixel visits and zero wrong pixels;18 wrong-result comparisons failed by frozen predicted amounts. Two focused OneImage rows passed,12080 guarded visits and zero wrong pixels. Standalone compilation used SDK10.0.403/runtime10.0.14, five verified analyzers and warnings as errors, with zero diagnostics. Normal project build and full CI have not run. The product route uses OneImage/OneImage.Pdf1.11.1 with OnePDF/Fonts1.18; it is not a separate OnePDF1.22 runtime result.

Pins: PDFium153.0.7999.0/pypdfium2 5.13.0; nativeMuPDF1.26.11/PyMuPDF1.26.6; PDF.js6.5.438 build0a4153349, Canvas1.1.1, Node24.22.3. CropBox, opaque white, annotations off. measured-pins.json records actual loaded identities; reference-renders.json gives exact per-view hashes/settings. Agreement applies to declared interiors and dimensions, not every edge or whole PNG bytes.

The source-scoped audit checked17 exact relevant source records and125 published PR metadata claims through195. No pinned upstream correspondence was established; no upstream assets were used and no full-row/suite parity is claimed. The immutable source header and manifest status preserve the original preflight authoring state; actual execution status is recorded in the qualification receipts here.

Replay: node author.mjs replay, compare five frozen golden outputs, then python strict-structure.py. With the pinned dependencies available, set PDFJS_ROOT to the verified pdfjs-dist package and run python references.py, python verify-captures.py and python verify-wrong-models.py. The focused xUnit class is OneImage.Pdf.Tests.ClosePathContinuationTests. Saved product RGBA can be graded with verify-product-captures.py. The selected fixture images have an independent verify-assets.py in their clause directory. No external assets or credentials are required by the fixture.

Test-only addition. No production change, merge or release.

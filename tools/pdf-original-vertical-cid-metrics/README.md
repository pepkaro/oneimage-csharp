# Vertical CID origin and displacement geometry

Original MIT rendering integration case for ISO 32000-1:2008 §9.7.4.3, with §9.2.4/Figure40 and §9.7.5. A Type0 Identity-V font shares an embedded CIDFontType2 with an Identity-H control. Newly authored rectangular glyphs have 1000 units/em. CID1 has width600 and defaults DW2[800 -1000]; CID2 has width800 and explicit W2[2 [-600 100 500]]. No external font, substitute-font, repair, extraction or hinting behavior is tested. Original font data and rights/provenance are retained. As required for CIDFont embedding, FontFile2 has no cmap; no vhea/vmtx are supplied or used. Font inspection records the exact FontBuilder-default OS/2 Preview & Print embedding flag; the original authored source and assets have the accompanying MIT license.

## Independent geometry

At font size40 and text origin(72,132), the vertical origins are(72,132),(72,92),(72,68). The horizontal-outline origins are O minus40v: (60,100),(68,72),(60,36). Original glyph rectangles become8×12,12×6,8×12 points. A second panel paints the same glyphs through Identity-H using those explicit Tm positions. A third panel uses only flat page rectangles. No font-derived raster image supplies the oracle.

Thirty-six black/white interior regions distinguish default placement, both position-vector components, the explicit W2 displacement and the subsequent CID1 default. They score6,024/24,096 pixel visits per frame at72/144 DPI. Guards avoid glyph boundaries. Independent wrong models ignore W2, omit the position vectors, substitute half-width for the explicit W2 x component, or ignore W2's advance; they fail96/384,108/432,32/128 and64/256 visits respectively in the vertical panel.

## Coverage scope and actual checks

OnePDF PdfFontTests.VerticalWritingModeCarriesW2AndDw2 already tests decoded metrics semantically. This addition checks their painted integration with independently specified shapes; it grants no new semantic-parser credit. The exact source audit also checks OneImage text-position assertions and accessible canonical metadata. No exhaustive unavailable-history absence, upstream equivalence or reading-order correctness is claimed.

Six fresh references pass every frozen interior: PDFium153.0.7999.0/pypdfium2 5.13.0; native MuPDF1.26.11/PyMuPDF1.26.6; PDF.js6.5.438/build0a4153349 with Canvas1.1.1 and Node24.22.3. Two expected PNGs use PDFium after agreement on the declared regions. Output hashes, settings and all six captures are preserved; whole-image byte equality is not required.

Two unique focused rows/two actual executions pass using shipping OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and bundled OnePDF1.18. Actual loaded hashes are retained. One focused compile ran all five pinned analyzers with warnings as errors and zero diagnostics on SDK10.0.403/.NET10.0.14. Normal project build/full CI remains pending and was not retried. No production code or previous hold changed.

## Replay

VerticalCidMetricsTests.cs embeds SHA-256-checked PDF/oracle bytes and uses the public renderer API. For clean author replay, run author.py beside author-template.cs.txt with already-authorized FontTools4.61.1. The template is the previously authored MIT public-API harness, not another registered case. clean-source-replay.json verifies identical font, PDF, oracle, manifest, font provenance and C# output. All twelve frozen inputs must match before capture. Restore pinned SDK/npm packages only where authorized; references.py uses PDFJS_ROOT for pdfjs-dist, followed by verify-captures.py. Only after agreement run focused compilation/execution and grade-product.py. Runtime receipts/response files preserve actual machine paths; rebase them for another authorized workspace. The separate durable packet retains product/analyzer binaries and raw RGBA, which are not committed here.

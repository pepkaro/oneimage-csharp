# Interior stitching boundary to raster

This original MIT PDF checks flat tint painting at an interior stitching-function boundary, under ISO32000-1:2008 §7.10.4/Table41 and the Separation alternate-color route (§8.6.6.4). With Domain[0 1], Bounds[0.5] and constant white/black child functions, the half-open interval rule selects white below0.5 and black at or above0.5. Exact tints0.25,0.5,0.75 are independently expected to paint white,black,black.

The first panel uses the stitching function; the second uses direct constant functions; the third paints literal flat colors. Opposite-color underpaint catches skipped painting. All38 black/white guards are interior rectangles, independently checked at72/144 DPI before capture. Four frozen wrong models exercise equality assigned to the lower child, unconditional first/last child and omitted patch. No threshold or antialiasing tolerance is used.

OnePDF FunctionTests blob98d33b87f2bfaa39486fbdb03a08db03874eaa3c already asserts that Eval(f,0.5) uses the upper child. That numeric rule receives no new credit. Stock ShadingTests renders its Bounds0.25 ramp on20×20 pixel centers, so it does not paint an exactly-bound constant patch. Draft#136 has no interior bound and#137 tests the final zero-width Domain1 interval. Exact sources are recorded in coverage-preflight.json. This case adds only serialized flat-tint raster integration; no upstream visual association was verified, and no upstream PDF was retrieved.

The generator reproduces the original PDF, literal oracle and self-contained two-DPI executable test. Pinned reference captures are scored individually with verify-captures.py; selected expected PNGs come from PDFium. Loaded versions/hashes and exact view settings accompany the receipts.

Focused OneImage execution uses the recorded controlled source build and five pinned analyzers, warnings as errors. Reference qualification, product rows and compilation are reported separately. A focused pass is not a normal-project/full-CI pass; the separate project build failure remains unresolved. No production change, merge, release, full-image equality or upstream-suite parity is claimed.

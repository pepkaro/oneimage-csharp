# Sheared tiling-pattern matrix

This original MIT fixture checks ISO 32000-1:2008 §8.7.2, supported by §8.7.3.1/Table75. Matrix `[1 0 0.5 1 0 0]` transforms both the black cell artwork and the lattice basis: the 16-unit pattern steps become page vectors (16,0) and (8,16).

The left panel paints a coloured tiling pattern. The middle independently enumerates flat parallelograms under an immediate rectangular clip. The right uses an identity pattern as a negative control. The pattern cell paints an 8×8 black rectangle inside BBox [0 0 16 16], with positive steps16 and TilingType2. There are no fonts, images, profiles or transparency.

The expected result is constructed before capture from the inverse map `u=x-y/2, v=y`: a point is black when both modulo16 coordinates lie in [0,8). All140 guards are opaque literal black or white interiors, checked analytically at72 and144 DPI. The four frozen wrong models (ignore shear, wrong sign, double shear and missing pattern) each fail independent subject guards; they do not calibrate the oracle to an engine.

Related source assertions cover translation, diagonal scaling, reflection (#135), step sign (#109), a BBox wider than its step (#143), nonzero BBox caller restoration (#208) and page-pattern phase in rotated glyphs (#226). Their exact source identities and observed matrices are recorded in `coverage-preflight.json`. This adds only the off-diagonal tiling-matrix raster assertion, with no new generic matrix arithmetic, decoder or font credit. No exact pinned upstream visual correspondence was verified, and no upstream asset was retrieved.

Run `python author.py` to reproduce the original PDF, oracle and standalone test. A prepared pinned runner can execute `references.py` with `PDFJS_ROOT` pointing to PDF.js6.5.438; `verify-captures.py` checks each of six captures independently. The stored versions, loaded native/module hashes, settings, captures and guard results are in the accompanying receipts. Selected expected PNGs come from PDFium; agreement is limited to the declared interiors, not whole-image equality.

The two-DPI `TilingPatternShearTests.cs` uses public OneImage PDF frame APIs and embeds the exact original and oracle. Focused execution uses a controlled OneImage source build at the recorded main pin and five pinned analyzers, with warnings treated as errors. The receipts separately report reference captures, focused product execution and compilation. These results do not establish a normal-project, full-CI, merge-readiness or upstream-suite pass. The separately documented normal-project failure remains unresolved.

No production changes, merge or release are included.

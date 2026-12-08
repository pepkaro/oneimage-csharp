# Close only the current subpath

Original MIT rendering assertion for ISO 32000-1:2008 §8.5.3.1 Table60 and §8.5.2.1 Table59. Two open U-shaped contours are followed by b*. Only the current (last) contour gains a closing stroke. The earlier contour retains its butt caps. h B* and independently enumerated filled stroke rectangles provide controls. White fill deliberately keeps the assertion about stroke closure separate from fill-rule coverage.

Exact prior assertions and hashes are in source-audit.json and audited-source-hashes.json. Existing b* tests use already closed rectangles; recent open-fill/clip tests have one contour; the earlier two-open-subpath test uses S with neither contour closed. Generic parser operator mapping is already covered separately.

The standalone test ../../tests/OneImage.Pdf.Tests/CurrentSubpathCloseTests.cs embeds the exact PDF/oracle and checks their SHA-256. Original PDF, oracle, license and two selected expected images are under ../../tests/testdata/pdf-original-v2/08-Graphics/08.05-Path-construction-and-painting/08.05.03-Path-painting/current-subpath-close.

Copy author.py, author_support.py and author-template.cs.txt into an empty scratch directory and run python author.py. Clean-source-replay.json verifies all five regenerated outputs. No external input, font or SDK is required for generation.

For reference replay, copy the original.pdf, oracle.json, manifest.json, frozen-before-capture.json and all listed frozen inputs into the scratch directory. With the exact existing runtime from runtime-pins.json, run PDFJS_ROOT=/path/to/pdfjs-dist python references.py and python verify-captures.py. Six measured captures and per-engine settings/hashes are retained here. Selected expected PNGs use PDFium; the agreement concerns all frozen interiors, not whole-image equality.

Focused-compile.rsp and product-commands.json preserve the actual CSC compile, five analyzers, discovery and two-row execution. Absolute dependency paths must be mapped to independently verified existing packages for replay. SDK/product binaries are not committed. Normal project/full CI remains pending. One shipping OneImage raster path with bundled OnePDF was measured; no standalone OnePDF semantic or upstream parity claim.

Frozen wrong models close every contour, leave the current contour open, or close the earlier contour instead. Each is rejected by the actual captures away from antialiased boundaries. The separate sampled12 shading trial is held and contributes no product or passing-case credit; all other earlier holds remain unchanged.

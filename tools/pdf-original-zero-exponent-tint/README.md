# Zero-exponent Separation tint

Original MIT raster integration assertion for ISO 32000-1:2008 §7.10.3/Table40, with §8.6.6.4 Separation alternate rendering. For positive inputs .25, .5 and .75, N0 gives x^0=1 and the result C1. C0 is white and C1 black. An explicit constant N1 function and independently filled black patches provide controls. No zero-to-zero convention is exercised.

Existing OnePDF Exponential tests already cover N0 arithmetic; they retain separate parser-semantic credit. Exact OneImage Separation tests use N1, and shading tests use a nonzero exponent. See source-audit.json and audited-source-hashes.json for exact scope and identities. No claim that all inaccessible historical sources were audited.

The standalone test ../../tests/OneImage.Pdf.Tests/ZeroExponentTintTests.cs embeds and SHA-256 checks the exact PDF/oracle. Original PDF, oracle, MIT license and two selected expected PNGs are under ../../tests/testdata/pdf-original-v2/07-Syntax/07.10-Functions/07.10.03-Type-2-exponential-interpolation-functions/zero-exponent-tint.

Copy author.py, author_support.py and author-template.cs.txt to an empty scratch directory, then run python author.py. Clean-source-replay.json verifies all six resulting files. No external asset, font or SDK is required for generation.

For reference replay, copy original.pdf, oracle.json, manifest.json, frozen-before-capture.json and every listed frozen input into that scratch directory. With the exact existing runtime in runtime-pins.json, run PDFJS_ROOT=/path/to/pdfjs-dist python references.py and python verify-captures.py. All six measured captures, settings and output hashes are preserved here. Selected expected PNGs use PDFium; agreement concerns frozen endpoint interiors, not whole images.

Focused-compile.rsp and product-commands.json record the actual CSC compile with five analyzers, exact discovery and two-row execution. Absolute runtime paths must be mapped to separately verified existing dependencies. SDK/product binaries are not committed. Normal project/full CI remains pending. One shipping OneImage raster path with bundled OnePDF was tested, not standalone current OnePDF semantics.

Pre-capture counterfactuals replacing N0 with N1, using tint directly or returning C0 are rejected by every actual reference capture. All probes use opaque black/white interiors. The separate inline-RGB collision trial and all earlier reference holds remain ungraded and excluded.

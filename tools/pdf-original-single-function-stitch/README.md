# Single-child stitching with empty Bounds

Original MIT rendering assertion for ISO 32000-1:2008 §7.10.4. A legal one-child Type3 function uses an empty Bounds array and Encode across its full closed parent domain. Endpoint and interior tints are compared with a direct function and flat endpoint patches. Stock ShadingDomainRescalesT already covers non-unit Type2 input semantics; that proposal was dropped with zero new credit.

The exact standard basis, inspected prior assertions, duplicate disposition and hashes are in source-audit.json and audited-source-hashes.json. Canonical-index metadata is explicitly distinguished from exact assertion source. Existing held sampled-shading and inline-RGB trials remain unchanged and ungraded.

The standalone executable test ../../tests/OneImage.Pdf.Tests/SingleFunctionStitchTests.cs embeds the exact PDF and oracle and checks both SHA-256 identities. Original PDF, oracle, MIT license and two selected expected images are under ../../tests/testdata/pdf-original-v2/07-Syntax/07.10-Functions/07.10.04-Type-3-stitching-functions/single-function-stitch.

Copy author.py, author_support.py and author-template.cs.txt into an empty scratch directory and run python author.py. Clean-source-replay.json verifies all six generated outputs. No external asset, font or SDK is required for generation.

For reference replay, copy original.pdf, oracle.json, manifest.json, frozen-before-capture.json and every listed frozen input into that scratch directory. With the exact existing runtime from runtime-pins.json, run PDFJS_ROOT=/path/to/pdfjs-dist python references.py and python verify-captures.py. This packet preserves six measured captures and settings/output hashes. Selected expected PNGs use PDFium; agreement concerns all frozen interiors, not whole-image equality.

Focused-compile.rsp and product-commands.json preserve the actual CSC compile with five analyzers, exact discovery and two-row execution. Absolute dependency paths must be mapped to separately verified software pins. Runtime-setup.json, sdk-download.json and the npm lock record the exact restored dependencies. SDK/product binaries are not committed. Normal project/full CI remains pending. One shipping OneImage raster path with bundled OnePDF was tested; no standalone current OnePDF semantic or upstream-suite claim.

Pre-capture counterfactual models are rejected by every actual reference capture, as recorded in captured-wrong-model-evidence.json. All acceptance probes are opaque endpoint interiors; no antialiased boundaries or gradient-channel rounding are scored. Each case has its own independent run and receipts; sums are not an additional combined gate.

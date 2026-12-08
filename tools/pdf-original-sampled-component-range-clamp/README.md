# Sampled per-component output Range clipping

Original MIT rendering assertion for ISO 32000-1:2008 §7.10.2. A complete ordinary two-sample RGB table is decoded to red/yellow, then each output is clipped to its declared Range. Equal red/blue bounds legally force blue/cyan, while an otherwise matching broad-Range control stays red/yellow. Direct constant functions and independent flat controls distinguish ignoring Range, sharing the first component interval and clipping before Decode.

Exact standard basis and inspected prior assertion sources: source-audit.json and audited-source-hashes.json. The singleton-dimension and earlier reference holds remain frozen and ungraded; no old input was rerun.

Executable test: ../../tests/OneImage.Pdf.Tests/SampledComponentRangeClampTests.cs. It embeds the exact PDF/oracle and verifies SHA-256 identity. Canonical original, oracle, license and selected expected images: ../../tests/testdata/pdf-original-v2/07-Syntax/07.10-Functions/07.10.02-Type-0-sampled-functions/sampled-component-range-clamp.

Generation: copy author.py, author_support.py, author-template.cs.txt and config.json into an empty directory and run python author.py. clean-source-replay.json verifies all six generated files. No external font or image asset is required.

Reference replay requires every frozen input named by frozen-before-capture.json plus that file. Use the exact separately verified pins with PDFJS_ROOT=/path/to/pdfjs-dist python references.py, then python verify-captures.py. Six saved captures pass every declared interior; this is not full-image equality. The two selected expected PNGs use PDFium. Captured-wrong-model-evidence.json rejects the frozen counterfactuals using actual images.

focused-compile.rsp and product-commands.json record the actual CSC compile with five analyzers, two-row discovery and two executions. Absolute dependency paths must be remapped to separately verified software pins. SDK, analyzer and product binaries are not committed. Normal project/full CI remains pending. This is one shipping OneImage raster path with bundled OnePDF; no separate current-OnePDF semantic or suite-parity claim.

Each fixture has its own original, source audit, capture receipt, product result and recovery checkpoint. Totals across cases are not another combined test run. All acceptance pixels lie inside opaque flat areas; antialiased boundaries are not scored.

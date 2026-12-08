# Text object retains general graphics state changes

Original MIT rendering assertion for ISO 32000-1:2008 §9.4.1. Legal color and line-width changes inside visible and empty BT/ET objects persist into following page fill/stroke painting. Explicit outside-text state-setting controls and independently filled flat rectangles distinguish restoring color, width or both at ET. The original d1 font has consistent metrics, an accurate BBox and an explicit empty Resources dictionary.

Exact standard basis and inspected prior assertion sources: source-audit.json and audited-source-hashes.json. The separate null-CropBox trial, singleton-dimension and earlier reference holds remain frozen and ungraded; no old input was rerun.

Executable test: ../../tests/OneImage.Pdf.Tests/TextObjectGraphicsStatePersistenceTests.cs. It embeds the exact PDF/oracle and verifies SHA-256 identity. Canonical original, oracle, license and selected expected images: ../../tests/testdata/pdf-original-v2/09-Text/09.04-Text-objects/09.04.01-General/text-object-graphics-state-persistence.

Generation: copy author.py, author_support.py, author-template.cs.txt and config.json into an empty directory and run python author.py. clean-source-replay.json verifies all six generated files. No external font or image asset is required.

Reference replay requires every frozen input named by frozen-before-capture.json plus that file. Use the exact separately verified pins with PDFJS_ROOT=/path/to/pdfjs-dist python references.py, then python verify-captures.py. Six saved captures pass every declared interior; this is not full-image equality. The two selected expected PNGs use PDFium. Captured-wrong-model-evidence.json rejects the frozen counterfactuals using actual images.

focused-compile.rsp and product-commands.json record the actual CSC compile with five analyzers, two-row discovery and two executions. Absolute dependency paths must be remapped to separately verified software pins. SDK, analyzer and product binaries are not committed. Normal project/full CI remains pending. This is one shipping OneImage raster path with bundled OnePDF; no separate current-OnePDF semantic or suite-parity claim.

Each fixture has its own original, source audit, capture receipt, product result and recovery checkpoint. Totals across cases are not another combined test run. All acceptance pixels lie inside opaque flat areas; antialiased boundaries are not scored.

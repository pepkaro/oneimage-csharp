# Type3 rotated FontMatrix horizontal advance

Original MIT assertion for ISO 32000-1:2008 §9.6.5. A rotated Type3 FontMatrix transforms the glyph shape with the full matrix but uses only the horizontal transformed width for simple-font advance. Three glyphs have literal origins (24,48), (48,48), (72,48), compared with explicit Tm positioning and independent flat rectangles. Glyph widths, d1 metrics and bounding boxes are valid and consistent. This is separate from rotating Tm or using a diagonal FontMatrix.

The exact standard basis and inspected prior source assertions are in source-audit.json and audited-source-hashes.json. Existing reference holds remain frozen and ungraded.

Executable test: ../../tests/OneImage.Pdf.Tests/Type3FontMatrixHorizontalAdvanceTests.cs. It embeds the exact PDF and oracle and verifies their SHA-256 hashes. Original PDF, oracle, MIT license and selected PDFium expected images: ../../tests/testdata/pdf-original-v2/09-Text/09.06-Font-types/09.06.05-Type-3-fonts/type3-fontmatrix-horizontal-advance.

For generation, copy author.py, author_support.py, author-template.cs.txt and config.json into an empty directory and run python author.py. clean-source-replay.json verifies all six generated outputs. No font or external asset is needed. For reference replay, copy all frozen inputs named by frozen-before-capture.json plus that file. Use the exact separately verified runtime pins with PDFJS_ROOT=/path/to/pdfjs-dist python references.py, then python verify-captures.py. Six saved captures pass every frozen interior; this is not whole-image identity.

focused-compile.rsp and product-commands.json preserve the one actual CSC compile with five analyzers, exact two-row discovery and execution. Absolute dependency paths require remapping to separately verified pins. SDK, product and analyzer binaries are not committed. Normal project/full CI remains pending. One shipping raster path with bundled OnePDF was tested; no standalone current OnePDF semantic or suite-parity claim.

Pre-capture counterfactuals fail the actual reference interiors, as recorded in captured-wrong-model-evidence.json. All acceptance pixels are well inside flat opaque regions. This case has its own receipts and is not a combined gate with other drafts.

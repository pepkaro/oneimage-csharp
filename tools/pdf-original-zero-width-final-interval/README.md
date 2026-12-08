# Final zero-width stitching interval

Original MIT assertion for ISO 32000-1:2008 §7.10.4. At a legal final Bounds value equal to Domain1, the closed endpoint selects the final child and uses that interval’s Encode start. Inputs .25/.75/1 produce black/black/white through two ordinary Type2 children, compared with direct constant functions and independent flat controls. This is distinct from #136’s single-child empty-Bounds case.

The exact standard basis and inspected prior source assertions are in source-audit.json and audited-source-hashes.json. Existing reference holds remain frozen and ungraded.

Executable test: ../../tests/OneImage.Pdf.Tests/ZeroWidthFinalIntervalTests.cs. It embeds the exact PDF and oracle and verifies their SHA-256 hashes. Original PDF, oracle, MIT license and selected PDFium expected images: ../../tests/testdata/pdf-original-v2/07-Syntax/07.10-Functions/07.10.04-Type-3-stitching-functions/zero-width-final-interval.

For generation, copy author.py, author_support.py, author-template.cs.txt and config.json into an empty directory and run python author.py. clean-source-replay.json verifies all six generated outputs. No font or external asset is needed. For reference replay, copy all frozen inputs named by frozen-before-capture.json plus that file. Use the exact separately verified runtime pins with PDFJS_ROOT=/path/to/pdfjs-dist python references.py, then python verify-captures.py. Six saved captures pass every frozen interior; this is not whole-image identity.

focused-compile.rsp and product-commands.json preserve the one actual CSC compile with five analyzers, exact two-row discovery and execution. Absolute dependency paths require remapping to separately verified pins. SDK, product and analyzer binaries are not committed. Normal project/full CI remains pending. One shipping raster path with bundled OnePDF was tested; no standalone current OnePDF semantic or suite-parity claim.

Pre-capture counterfactuals fail the actual reference interiors, as recorded in captured-wrong-model-evidence.json. All acceptance pixels are well inside flat opaque regions. This case has its own receipts and is not a combined gate with other drafts.

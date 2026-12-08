# Tiling artwork beyond one horizontal step

Original MIT rendering assertion for ISO 32000-1:2008 §8.7.3.1. Stock ColoredPatternRepeats/matrix cases use step=width4; StepLargerThanBBoxLeavesGaps and BBoxClipsTheCell use steps5/4 exceeding width2. #109 uses abs steps24/20 with BBox12; #135 reflection uses step32/BBox32. Ordinary OnePDF tiling tests record equal step/BBox and metadata; they do not grade periodic artwork beyond the first step. New assertion is BBox wider than XStep with disjoint artwork past XStep, including the neighboring cell required at the paint boundary.

The exact standard basis and inspected prior sources are in source-audit.json and audited-source-hashes.json. This is a conforming writer fixture; required resource dictionaries are explicit. Existing reference and writer-conformance holds are unchanged and ungraded.

Executable test: ../../tests/OneImage.Pdf.Tests/TilingBBoxWiderThanStepTests.cs. It embeds and verifies the exact PDF and oracle. Canonical original, oracle, license and selected expected images: ../../tests/testdata/pdf-original-v2/08-Graphics/08.07-Patterns/08.07.03-Tiling-patterns/08.07.03.01-General/tiling-bbox-wider-than-step.

Generation: copy author.py, author_support.py, author-template.cs.txt and config.json to an empty directory and run python author.py. clean-source-replay.json verifies seven byte-identical generated outputs. all-probe-model-proof.json validates every subject/control/guard before capture. pattern-proof.json explains the independent geometry; wrong-model-proof.json freezes the counterfactuals and captured-wrong-model-evidence.json rejects them with actual captures.

Reference replay requires all frozen inputs named by frozen-before-capture.json plus that file, using the exact separately verified runtime pins: PDFJS_ROOT=/path/to/pdfjs-dist python references.py, then python verify-captures.py. All six captures pass the declared opaque interiors at 72/144 DPI. The two selected expected PNGs use PDFium. No antialiased edge or full-image equality is asserted.

focused-compile.rsp and product-commands.json record one actual focused CSC compilation with five analyzers, two discovered rows and two passing executions. SDK/product/analyzer binaries are separately pinned and not committed; remap absolute dependency paths for replay. Normal project/full CI remains pending. One shipping OneImage raster path with bundled OnePDF was executed; current OnePDF was not independently graded. Aggregate counts across cases are not another combined test run.

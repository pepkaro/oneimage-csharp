# Vertical text rise without advance change

Original MIT regression for ISO 32000-1:2008 §9.3.7. See `source-audit.json` for the exact narrow assertion, standard basis and prior-source distinctions.

The original PDF, literal oracle, retained original geometric font and selected PDFium images live in `../../tests/testdata/pdf-original-v2/09-Text/09.03-Text-state-parameters-and-operators/09.03.07-Text-rise/vertical-rise-advance`. The standalone executable test is `../../tests/OneImage.Pdf.Tests/VerticalRiseAdvanceTests.cs` and embeds the exact input and oracle with SHA-256 checks. This packet also keeps six reference captures and their individual hashes/settings. All three engines agree on every frozen interior at 72/144 DPI; whole PNGs may differ away from those samples.

`author.py` with `author_support.py`, `author-template.cs.txt` and the exact `original-font.ttf` regenerates the PDF, oracle, manifest and C# source. `clean-source-replay.json` verifies all five resulting files. Copy those inputs into an isolated directory before invoking the author; no repository mutation is needed.

`references.py` and `render-pdfjs.mjs` require the exact pinned runtime in `runtime-pins.json`. Run `PDFJS_ROOT=/path/to/pdfjs-dist python references.py`, then `python verify-captures.py`. The manifest uses `original.pdf` relative to the scratch directory. `focused-compile.rsp` records the actual isolated CSC invocation and five analyzer assemblies; absolute paths describe the measured run and must be mapped to separately verified dependencies for replay. Product assemblies/SDK are not committed. `product-commands.json`, discovery, execution and grading receipts distinguish two unique rows and two actual executions.

The wrong-result models were specified before capture; `captured-wrong-model-evidence.json` proves each fails the subject probes in every actual reference capture. Exact black/white interiors avoid antialiased boundaries.

This is test-only. One shipping OneImage raster path was measured; bundled OnePDF is identified without claiming independent semantic coverage. Normal project CI is pending. Earlier holds remain unchanged; no upstream suite parity claim.

All authored assets and tooling are MIT. No third-party PDF fixture or external font was used.

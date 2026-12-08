# Explicit ExtGState line-join zero

After prior bevel state, /Miter gs with /LJ 0 selects a miter join while retaining the line width set by /Width gs. A width-only dictionary omitting LJ retains bevel. This tests ISO 32000-1:2008 8.4.5/Table 58: specified graphics-state parameters override prior values, while other values persist cumulatively.

The original MIT page contains the explicit-zero subject, omission control, direct 0j control, independently filled miter rectangles and a flat bevel polygon. General join geometry, omission retention, width state, caps, miter-limit thresholds and q/Q are already-covered controls. This is distinct from draft161's LC0 cap assertion and draft157's D replacement; no broad resource/state or upstream-suite parity claim.

## Fresh validation

All six reference captures pass 50 frozen literal black/white regions and exact dimensions: PDFium 153.0.7999.0 (pypdfium2 5.13.0), PDF.js 6.5.438/build 0a4153349 with Canvas 1.1.1, and MuPDF 1.26.11 (PyMuPDF 1.26.6), at 72/144 DPI. Opaque-white CropBox views have annotations off and dimensions 640x128/1280x256. Each capture scores 10,400/41,600 pixel visits. Unscored edges and full-image equality are not acceptance claims.

Captured flat controls confirm that ignoring explicit zero and treating omission as default each fail 16/64 pixels. Probe centers remain more than 3.18 PDF points from the finite outline. The right-angle M10 construction is far from a miter threshold. These wrong-result models do not attribute any internal implementation behavior.

Exactly two unique focused DPI rows were discovered, started and passed with pinned OneImage 1.11.1/main eb47d5a and loaded OnePDF/Fonts 1.18. One compile with five pinned analyzers produced zero diagnostics. Separate clean generation reproduced the exact PDF/oracle/C# bytes without another test execution. Normal project build/full CI was not run and remains pending; inspected OnePDF 1.22 source is not a current-fork runtime result.

The two expected PNGs are PDFium captures selected only after all-three reference agreement. All new original sources, PDF and captures are MIT. Tests-only; no production change, merge or release.

## Reproduce

In a new scratch directory, place original.pdf and oracle.json from the fixture folder, ExtGStateJoinZeroTests.cs from tests/OneImage.Pdf.Tests, and these tools. Run python author.py and python model-check.py and require the recorded identities.

Use the exact public reference packages from pdfjs-package-lock.json and runtime-public-pins.json. Set PDFJS_ROOT to the installed pdfjs-dist directory; run python references.py and python verify-captures.py against the unchanged manifest, literal oracle and frozen input hashes.

The standalone xUnit source embeds and verifies the PDF/oracle bytes and is included by the existing test project glob. Run only ExtGStateJoinZeroTests at the two DPIs. ORIGINAL_PDF_CASE_CAPTURE_DIR optionally preserves product RGBA. grade-product.py checks discovery/execution/compile logs, capture bytes and a locally resolved runtime-pins.json matching runtime-public-pins.json. Verify actual loaded hashes and execution events.

capture-plan.json and model-proof.json preserve authoring intent; execution-receipt.json and captured-wrong-model-evidence.json record measured results. Current README/source-audit metadata are excluded from the unchanged pre-capture subset as documented by public-evidence-derivation.json.

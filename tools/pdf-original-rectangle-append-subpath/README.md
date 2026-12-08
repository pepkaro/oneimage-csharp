# Rectangle append subpath - original MIT case

A writer can append a rectangle to an unfinished path and stroke the whole path once. ISO32000-1:2008 section8.5.2.1 Table59 defines re as a complete rectangle subpath with an initial move. The earlier open L must remain paintable; the rectangle must neither connect to it nor close it.

The subject uses m/l/l/re/S. Controls expand the rectangle explicitly with m/l/l/l/h, fill independently enumerated L/ring rectangles, and add separate connector or closure-edge strokes as valid negative controls. All state is selected before path construction. This earns one re append integration assertion, not new general m/h, cap/join, rectangle, path-lifetime or fill-rule credit. The closure negative is a separately stroked edge; it does not claim a complete hypothetical h-path endpoint-join silhouette.

## Verified evidence

The original generator reproduced the exact PDF, oracle and embedded C# bytes. Independent static JavaScript and Python models match every declared probe and reject a connector, dropped prior contour and added closure edge. All6 fresh captures from pinned PDFium153.0.7999.0, PDF.js6.5.438/build0a4153349 and native MuPDF1.26.11 match the65 frozen exact black/white interiors and dimensions at72/144DPI (11,040/44,160 scored pixels per capture). Whole scored cells are interior; antialiasing boundaries and other pixels are unscored. Two expected PNGs are selected PDFium captures after agreement, not a whole-image equality oracle.

Two unique focused rows executed once each and passed on OneImage1.11.1 at eb47d5a with shipping OnePDF/Fonts1.18. One focused compile used5pinned analyzers with zero diagnostics. The separate OnePDF1.22 source audit is not a runtime qualification. Normal project CI was not run; existing project-build and reference holds remain unchanged.

## Reproduce

Use the exact versions and hashes in runtime-public-pins.json, including pypdfium2 5.13.0, PyMuPDF1.26.6, Node24.22.3 and Canvas1.1.1. Restore the locked pdfjs-package.json/pdfjs-package-lock.json dependencies in isolation. Run `python author.py` first to regenerate original.pdf, oracle.json and RectangleAppendSubpathTests.cs. Set PDFJS_ROOT to the exact pdfjs-dist package directory; run `python references.py`, then `python verify-captures.py`. The supplied frozen models/audit/helper files must remain beside them. capture-plan.json preserves the pre-execution plan; the actual execution-receipt.json records the completed runs.

The original18-input private capture freeze remains unchanged. Its public derivative retains16 original content hashes; only original README and source-audit operational metadata are replaced by current case-only notes. Neither replacement is claimed frozen before capture. public-evidence-derivation.json records this metadata-only minimization. PDF, oracle, test, generator, model and capture hashes are unchanged.

The standalone `tests/OneImage.Pdf.Tests/RectangleAppendSubpathTests.cs` embeds and SHA-verifies both exact inputs. Normal project selection is `dotnet test tests/OneImage.Pdf.Tests/OneImage.Pdf.Tests.csproj --filter FullyQualifiedName~RectangleAppendSubpathTests`. This command is for review; only the recorded focused harness was run. grade-product.py verifies that harness's discovery, loaded assemblies and captures when those are supplied.

All new source, PDF geometry and controls are MIT licensed. No external PDF/font assets, production changes or suite-parity claims.

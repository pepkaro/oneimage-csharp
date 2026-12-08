# Open-contour fill closure versus stroke closure

This independently authored MIT fixture tests ISO 32000-1:2008 §8.5.3.1 Table60. B gives the result of two identical paths painted with f and S: the fill implicitly closes the contour, while the stroke follows its existing segments. b instead closes first, as h B.

The first two panels paint the same open three-sided rectangle with B and b, using opaque red fill and black stroke. The long missing left edge remains red/white for B and becomes a black stroke for b. The other two panels are independent flat controls made entirely from filled rectangles. Fifty-four exact red/black/white interior and exterior probes avoid path boundaries. Generic cap/join, alpha, paint-order and fill-rule behavior are controls, not additional new claims.

Models that incorrectly close B's stroke or leave b's stroke open each fail 168/672 scored pixels at 72/144 DPI. Omitting B's implicit fill fails 1,824/7,296. The literal model has zero mismatches.

## Measured checks

Six fresh reference captures pass all 12,784/51,136 pixel visits per frame: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438/build0a4153349 with Canvas1.1.1 and Node24.22.3; native MuPDF1.26.11 through PyMuPDF1.26.6. Expected PNGs use PDFium after all three engines agree on declared interiors. No whole-image equality claim.

Two unique focused product rows executed once each and passed. Loaded hashes verify OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and bundled OnePDF1.18.0 at 7dfb0e36ef830358c9d854328564e4e7cdd4a924. One focused compilation enabled five exact analyzers with warnings as errors and zero diagnostics. This is not a separate current OnePDF semantic grade. Normal project build/full CI remain pending and were not rerun.

After cloud temporary storage was cleared, exact product/analyzer support was recovered from the verified #115 private archive. SDK10.0.403 was restored from its recorded official archive and SHA512 checked. PDF.js/Canvas were restored in a fresh isolated directory; the two PDF.js code hashes match the prior pins and the actual Canvas native module is recorded. Runtime/code paths in runtime-pins.json refer to files that actually existed and were hash-checked.

The source audit identifies why existing f-only open-fill, S/s closure and B/b on already closed re tests do not establish this combined distinction. This is an exact accessible-source claim, not proof about unseen history or upstream suite parity. The sheared-shading-BBox and all other reference holds remain unchanged, ungraded and excluded.

## Files and replay

[Original, oracle and expected images](https://github.com/pepkaro/oneimage-csharp/tree/review/open-fill-stroke/tests/testdata/pdf-original-v2/08-Graphics/08.05-Path-construction-and-painting/08.05.03.01-Path-painting-operators/open-fill-stroke) · [Standalone executable](https://github.com/pepkaro/oneimage-csharp/blob/review/open-fill-stroke/tests/OneImage.Pdf.Tests/OpenContourFillStrokeTests.cs).

The test embeds and SHA-256 checks both original inputs, uses existing public APIs/namespace and SDK source inclusion, and needs no new helper or package reference. When the normal lane is available: `dotnet test tests/OneImage.Pdf.Tests --filter FullyQualifiedName~OpenContourFillStrokeTests`.

For isolated replay put original.pdf, oracle.json and the test source beside these tools. author.py deterministically reproduces the authored bytes; compare hashes before replacing retained inputs. Set PDFJS_ROOT to the exact pinned installation and run references.py then verify-captures.py. The scorer verifies all frozen hashes first. Rebase the historical response-file paths to the exact SDK, product and analyzer inputs before compilation. focused-commands.json records discovery and automated execution; grade-product.py verifies loaded hashes, unique IDs, diagnostics, embedded bytes and RGBA pixels. Product/analyzer runtime support is retained privately, not published as Git binaries. SDK/native renderer installations are identified by exact hashes and package lock, not redistributed here.

[Primary standard](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf), PDF page143 / printed135, SHA-256 9de0ca9e8570d6209e8bd48a355be8eb6ec376acfc3fc3ae97cd8730351417ff.

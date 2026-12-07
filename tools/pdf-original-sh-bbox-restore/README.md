# Shading BBox restores the prior clip — original MIT test

ISO 32000-1:2008 §8.7.4.3 Table78 makes a shading's BBox an additional temporary clipping boundary while shading is painted. The left panel begins with a page clip [16,24]-[176,136], paints a bounded black axial shading with BBox [48,56]-[144,104], then paints ordinary fill, stroke and vertical rectangle before any Q. The later marks lie outside the shading BBox but inside the original clip; their geometry extends beyond the original clip too. This distinguishes leaving the smaller clip in effect from incorrectly resetting to the entire page.

The right panel consists only of independently enumerated filled rectangles. There is no alpha, pattern, group, transformed image or gradient-precision issue. Thirty frozen black/white interior regions avoid edges and assert shading, later paint, original clip exterior and paper/orientation guards. A permanent-BBox model fails 2,608/10,432 scored pixels at 72/144 DPI; a full-page-reset model fails 208/832. The literal model has zero mismatches.

## Exact evidence

Six fresh pinned reference captures pass all 13,648/54,592 pixel visits per DPI: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438/build0a4153349, Canvas1.1.1/Node24.22.3; MuPDF1.26.11/PyMuPDF1.26.6. The two selected expected images use PDFium after all three engines agree on declared interiors. Cross-engine full-image equality is not claimed.

Two unique focused product rows executed once each and passed. One focused compilation enabled five pinned analyzers, warnings as errors, with zero diagnostics. Loaded hashes identify OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and bundled OnePDF1.18.0; there is no separate current OnePDF-fork semantic result. Normal project build and full CI remain pending and were not rerun. No production code changes.

The source audit distinguishes the stock ShHonorsTheShadingBBox test (one paint) and #113's caller-color test (following paint stays inside its shading BBox). Generic clipping, basic shading bounds, alpha and upstream suite parity receive no additional credit. Existing held cases remain separate; the unresolved pattern-opacity expectation has no product grade.

## Assets and replay

[Canonical original, oracle and expected images](https://github.com/pepkaro/oneimage-csharp/tree/review/sh-bbox-restore/tests/testdata/pdf-original-v2/08-Graphics/08.07-Patterns/08.07.04.03-Shading-dictionaries/sh-bbox-restore). [Standalone executable](https://github.com/pepkaro/oneimage-csharp/blob/review/sh-bbox-restore/tests/OneImage.Pdf.Tests/ShadingBBoxClipRestoreTests.cs) embeds and SHA-256 verifies the exact inputs. It uses existing namespace, public APIs and SDK file inclusion; no new helper or package reference.

When the normal build lane is available: `dotnet test tests/OneImage.Pdf.Tests --filter FullyQualifiedName~ShadingBBoxClipRestoreTests`.

For isolated replay, copy this tools directory, the canonical original.pdf/oracle.json and standalone C# source into one scratch directory. author.py deterministically regenerates the PDF/oracle; compare hashes before replacing any retained byte. Use the recorded native/code hashes and versions, set PDFJS_ROOT to the pinned installation's node_modules/pdfjs-dist, then run references.py and verify-captures.py. The scorer verifies the frozen source/input identities first. Actual reference paths may point to a shared isolated installation; runtime-pins.json retains verified real paths and does not fabricate a case-local runtime.

The focused response file retains actual historical isolated paths. Rebase them and supply the recorded exact SDK/product/analyzer inputs before use; binaries are excluded from Git. The private recovery packet retains focused replay support. grade-product.py verifies loaded hashes, discovery, diagnostics, embedded bytes and RGBA output. A missing pin is not a pass.

[Primary ISO32000-1 source](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf), PDF p191 / printed p183. SHA-256 9de0ca9e8570d6209e8bd48a355be8eb6ec376acfc3fc3ae97cd8730351417ff. [Browsable clause](https://hellowac.github.io/pdf-std-zh-cn/iso32000/c8/s7/).

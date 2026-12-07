# Direct sh preserves caller colors — original MIT test

ISO 32000-1:2008 §8.7.4.2 Table77 states that direct `sh` uses its shading colors and leaves the graphics state's current color unchanged. The top band sets DeviceRGB red fill and blue stroke, paints a bounded constant-black DeviceGray shading, then fills red and strokes blue without any intervening q/Q or color reselection. The bottom band uses independent explicitly colored flat rectangles. Current stroke width/caps remain ordinary; no pattern, ExtGState, alpha, soft mask or group is used.

The 26 frozen interior regions include black shading, following red/blue paint, local black guards, white exterior and an orientation marker. At 72/144 DPI there are 9,552/38,208 exact RGBA visits per frame. Models using caller fill for sh or leaking the shading color/color space into later paint fail the frozen probes. Only this caller-color-preservation contract is new here; no generic color, BBox, gradient-precision, or upstream-suite parity credit.

## Verified evidence

Six fresh pinned references satisfy every frozen region: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438/build0a4153349 with Canvas1.1.1/Node24.22.3; MuPDF1.26.11/PyMuPDF1.26.6. Exact binaries/code and output hashes are recorded. Selected expected images use PDFium after agreement on the declared interiors; full-image cross-engine equality is not asserted.

Two unique focused product rows executed once each and passed. A single focused compilation enabled five pinned analyzers and warnings as errors, with zero diagnostics. A transport disconnect prevented an earlier compiler process from being created; that was not a compiler execution or failure. Reconnection verified unchanged inputs before the successful compile. Actual loaded OneImage/OneImage.Pdf1.11.1 and bundled OnePDF1.18.0 hashes are in product-grading.json. This is not a separate OnePDF1.22 semantic grade. Normal project build/full CI remain pending and were not retried.

There were twelve reference captures in total: six initial ungraded captures under pre-freeze-attempt, plus six fresh qualifying captures. The preparation regex error and complete accounting are preserved. The PDF/oracle did not change. Do not count the first attempt as six extra qualifying passes.

## Assets and replay

[Canonical input/oracle/expected images](https://github.com/pepkaro/oneimage-csharp/tree/review/sh-caller-colors/tests/testdata/pdf-original-v2/08-Graphics/08.07-Patterns/08.07.04.02-Shading-operator/sh-caller-colors). [Standalone test](https://github.com/pepkaro/oneimage-csharp/blob/review/sh-caller-colors/tests/OneImage.Pdf.Tests/ShadingPreservesCallerColorsTests.cs) embeds and verifies exact input/oracle bytes and uses existing public APIs, namespace and SDK inclusion; no new project/package reference is required.

Normal invocation when the full build lane is available: `dotnet test tests/OneImage.Pdf.Tests --filter FullyQualifiedName~ShadingPreservesCallerColorsTests`.

For isolated reference replay, copy this tools directory, the canonical original.pdf/oracle.json and the standalone C# source into one scratch directory. Verify the frozen hashes first. `author.py` deterministically regenerates the two data files; compare hashes rather than replacing a retained input silently. Use the pinned native dependencies and PDF.js/Canvas versions, set PDFJS_ROOT to the installation's node_modules/pdfjs-dist, and run references.py followed by verify-captures.py. The latter intentionally verifies every frozen source/input hash before grading.

The focused response file retains actual historical isolated paths. Rebase to the new scratch root and supply the exact SDK/product/analyzer prerequisites before using it. These binaries are excluded from Git; the private recovery packet retains replay support. grade-product.py verifies discovery, loaded hashes, diagnostics, embedded bytes and captured RGBA frames. A missing prerequisite is not a pass.

The exact-source audit distinguishes existing shading evaluation/CTM/clip tests and snapshot q/sh/Q sequences from a post-sh caller-color assertion. It does not prove inaccessible historical absence. The separate pattern-opacity oracle hold is unchanged and excluded.

[Primary standard](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf), PDF page190 / printed page182; SHA-256 9de0ca9e8570d6209e8bd48a355be8eb6ec376acfc3fc3ae97cd8730351417ff. [Browsable clause](https://hellowac.github.io/pdf-std-zh-cn/iso32000/c8/s7/).

# Image colors and subsequent caller paint colors

This original MIT PDF exercises ISO 32000-1:2008 §8.9.3 with §8.6.8 Table74 and §8.8.1 Table87. A normal non-stencil image interprets its samples using its own dictionary ColorSpace, independently of the caller's paint colors. The caller colors remain selected for subsequent paths unless a color-setting operation changes them.

The upper row prepares DeviceGray white fill and DeviceRGB blue stroke, then paints a 2×2 DeviceRGB Image XObject. The four samples are red, green, blue and yellow. Before any Q or color reselection, a white rectangle and a blue stroke are painted. A black backdrop makes the white rectangle visible and gives exact gap guards. The lower row consists entirely of independently positioned flat fills. All samples and scored paints use exact endpoint colors, avoiding color-management rounding, image boundaries and antialiasing.

Thirty-six literal interior/exterior regions make the distinction observable. Models using caller white for image samples fail 1,024/4,096 scored pixels at 72/144 DPI. Leaking the last sample color into the fill fails 1,600/6,400; leaking it into both colors fails 1,824/7,296. Reinterpreting the old white operand through an image RGB space also fails 1,600/6,400. These are discriminating hypothetical outcomes, not claims about renderer internals.

## Measured verification

Six fresh captures agree on all 9,296/37,184 pixel visits per frame: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438/build0a4153349 with Canvas1.1.1/Node24.22.3; native MuPDF1.26.11 through PyMuPDF1.26.6. The two selected expected images use PDFium after all three engines agree on declared interiors. No full-image equality claim.

Two unique focused product rows executed once each and passed with hash-verified OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and bundled OnePDF1.18.0 at 7dfb0e36ef830358c9d854328564e4e7cdd4a924. One focused compile used five pinned analyzers, warnings as errors, with zero compiler/analyzer diagnostics. Normal project build/full CI remain pending and were not rerun. No separate current OnePDF-fork semantic grade.

The source audit records duplicate leads that were rejected without execution: GsKeepsUnnamedParameters already asserts partial graphics-state merge, and ContentLexerTests already asserts legal odd-digit hex padding. Existing image tests and #111 place images inside q/cm/Do/Q; the new post-image paints occur before restoration. #113 checks direct sh, a different operation/route. This is a bounded inspected-source claim, not a global history or upstream parity claim. All held cases, including sheared shading BBox, remain unchanged and excluded.

## Review and replay

[Original, oracle, provenance and selected PNGs](https://github.com/pepkaro/oneimage-csharp/tree/review/image-caller-colors/tests/testdata/pdf-original-v2/08-Graphics/08.09-Images/08.09.03-Image-samples/image-caller-colors) · [Executable source](https://github.com/pepkaro/oneimage-csharp/blob/review/image-caller-colors/tests/OneImage.Pdf.Tests/ImagePreservesCallerColorsTests.cs).

The standalone test embeds and SHA-256 checks exact PDF/oracle bytes, uses existing namespace/public APIs/SDK source inclusion and adds no helper or project dependency. In the normal lane when available: `dotnet test tests/OneImage.Pdf.Tests --filter FullyQualifiedName~ImagePreservesCallerColorsTests`.

For isolated replay put original.pdf, oracle.json and the test source beside these tools. author.py deterministically reproduces the original bytes; compare hashes before replacing any retained input. Use the recorded exact runtime hashes/versions, set PDFJS_ROOT to the pinned pdfjs-dist installation, run references.py then verify-captures.py. All frozen source/input/scorer hashes are checked. runtime-pins.json records actual verified shared reference/Canvas paths; no case-local installation is invented.

Rebase the actual historical focused-response paths to the exact SDK/product/analyzer inputs before use. Focused commands, discovery, runtime hashes and measured RGBA outputs are retained. The private recovery packet keeps focused binaries/analyzer support; SDK, native renderer and node_modules bulk are not published. grade-product.py verifies loaded pins, unique test IDs, diagnostics, embedded input identity and captured interiors. A missing pin is not a pass.

[Primary ISO source](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf), PDF pages179–180/210/212, printed171–172/202/204, SHA-256 9de0ca9e8570d6209e8bd48a355be8eb6ec376acfc3fc3ae97cd8730351417ff. Image samples are interpreted independently of graphics-state colors; the color-operator table defines selection of caller colors.

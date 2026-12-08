# Parent image component Decode with Matte — calibrated revision02

This original MIT PDF tests ISO 32000-1:2008 §8.9.5.2 and §11.6.5.3. Parent RGB samples 16/48 with Decode[1 0 1 0 1 0] become preblended 239/207. White Matte and mask alpha 32/96 give an original source component of exactly 1/2. A predecoded parent using the same mask is the first control; flat patches on white/black are the independent output controls. The mask uses default Decode, unlike #118.

The rational expected RGB outputs are 239/207 on white and 16/48 on black. Applying preblend inversion to encoded parent components against the actual Matte, clamping, and then Decode instead gives 255/255 and 32/96. Ignoring parent Decode or Matte also fails the unchanged probes. Each wrong model fails 2,304/9,216 scored pixels at 72/144 DPI. Mathematically equivalent correct implementations are allowed; no internal operation-order claim is made.

## A separate calibration revision

[Revision01 remains held](https://github.com/pepkaro/oneimage-csharp/issues/6#issuecomment-7501839966). All image probes agreed there, but MuPDF emitted RGB 15 for one flat control whose literal components were 0.062745098039 and whose exact-byte expectation was 16. Its original PDF, source, oracle, six captures and measured receipt remain byte-preserved in the recovery packet; it receives no retroactive pass.

Revision02 changes only that flat control's rg operand triple to 0.063725490196, independently specified as the decimal approximation of 13/204. This equals 16.25 in 8-bit code units: an interior point of the bin where both truncation and nearest-integer rounding yield 16. The finite decimal remains strictly inside [16,16.5). This is a calibrated output patch, not a claim that its continuous color equals 16/255 or that the standard mandates a universal quantizer.

Before the first new capture, prepare-revision.py verified that replacing exactly this one operand triple explains the entire PDF byte difference. Every other PDF byte is identical, including image/mask data, Decode/Matte entries, geometry and xref offsets. All 41 probe rectangles, expected RGB values, zero tolerances and wrong-model checks are identical. Normalized C# assertion bodies are identical; only input constants/hashes, class identity and capture prefix differ. revision-proof.json records the hashes and full before/after operator text. The quarter-code calibration does not approach the 16–48-level wrong-model differences.

## Fresh measured results

Six new captures pass all 9,968/39,872 pixel visits per frame at 72/144 DPI: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438/build0a4153349 with Canvas1.1.1/Node24.22.3; native MuPDF1.26.11 through PyMuPDF1.26.6. Two expected PNGs use PDFium after agreement on every frozen region. Prior revision01's six captures are separate and were not rerun. No full-image equality claim.

Two unique focused product rows executed once each and passed. Loaded hashes verify OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and bundled OnePDF1.18.0. One focused compile enabled five exact analyzers, warnings as errors, zero compiler/analyzer diagnostics. Full project build/CI remain pending and were not rerun; no separate current OnePDF semantic grade or validation of held #103 fix.

The source audit distinguishes basic component Decode, basic Matte and #118's mask-Decode assertions. Only this combined parent-Decode/Matte behavior is counted, once, through its qualified revision. No upstream parity, global historical-absence or general device-color precision claim. Other reference holds remain unchanged.

## Review and replay

[Original, oracle and selected images](https://github.com/pepkaro/oneimage-csharp/tree/review/component-decode-calibrated/tests/testdata/pdf-original-v2/11-Transparency/11.06-Specifying-transparency/11.06.05.03-Soft-mask-images/component-decode-calibrated) · [Executable](https://github.com/pepkaro/oneimage-csharp/blob/review/component-decode-calibrated/tests/OneImage.Pdf.Tests/ImageComponentDecodeMatteCalibrationTests.cs).

The test embeds and SHA-256 checks the exact input bytes, uses existing public APIs/namespace/SDK inclusion and adds no helper or dependency. Normal lane when available: `dotnet test tests/OneImage.Pdf.Tests --filter FullyQualifiedName~ImageComponentDecodeMatteCalibrationTests`.

For isolated replay, place original.pdf, oracle.json and the C# source beside these tools, supply the exact recorded runtimes, and rebase historical paths. author.py deterministically creates revision02. Use PDFJS_ROOT to select the recorded pinned pdfjs-dist, then references.py and verify-captures.py. Frozen identities are checked first; grade-product.py verifies loaded hashes, discovered IDs, diagnostics, embedded bytes and RGBA output. prepare-revision.py is the retained preparation/proof script and requires the exact prior-held recovery inputs plus historical runtime support; it is not required to run the published standalone test. The private recovery contains those inputs and focused binary/analyzer support. SDK/native renderer/node_modules bulk is identified by hashes/lockfile, not published. A missing pin is not a pass.

[Primary standard](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf), PDF pages356–357 / printed348–349, SHA-256 9de0ca9e8570d6209e8bd48a355be8eb6ec376acfc3fc3ae97cd8730351417ff. Preblend inversion uses actual color components after Decode.

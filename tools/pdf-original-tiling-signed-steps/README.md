# Original signed tiling-step regression

ISO 32000-1:2008 §8.7.3.1, Table 75 permits positive or negative nonzero XStep/YStep and places cells at integer multiples of those steps. This original MIT case checks that a negative horizontal or vertical step preserves an asymmetric L-shaped cell, positive spacing magnitude and paper gaps.

One original PDF contains negative-X and negative-Y subjects, a positive-step control and independently placed flat L polygons. The 81 frozen regions score only exact opaque black/white interiors: 660 pixels at 72 DPI and 2,640 at 144 DPI. Reflecting the motif fails 112/448 probes; substituting BBox dimensions for the negative step fails 70/280. This is distinct from the inspected positive-step, pattern matrix and gap assertions; see source-audit.json for exact source pins and limits. There is no upstream-suite parity claim.

## Saved assets and executable assertion

- [Original and expected images](../../tests/testdata/pdf-original-v2/08-Graphics/08.07-Patterns/08.07.03-Tiling-patterns/08.07.03.01-General/tiling-signed-steps) are organized under the governing PDF clause. The two expected PNGs are exact PDFium reference captures selected after all three references passed the frozen interiors. Product captures remain separate evidence.
- [TilingSignedStepTests.cs](../../tests/OneImage.Pdf.Tests/TilingSignedStepTests.cs) embeds and SHA-256 checks the exact PDF and oracle, then executes two DPI rows with the public raster API. Existing project globs include the file; no project or production change.

## Actual validation

Six fresh captures passed the declared interiors: PDFium 153.0.7999.0 / pypdfium2 5.13.0; PDF.js 6.5.438 build 0a4153349 / Canvas 1.1.1 / Node 24.22.3; native MuPDF 1.26.11 / PyMuPDF 1.26.6. Display/view, page 0, visible CropBox, white opaque background, 72/144 DPI; no annotations in this PDF.

Two unique product rows passed in two actual executions. The focused standalone compile ran five pinned analyzers with warnings treated as errors and produced zero diagnostics. Loaded OneImage/OneImage.Pdf are 1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12, with bundled OnePDF/Fonts 1.18.0; exact loaded hashes are recorded. This is not a fresh build of the OnePDF fork head or a baseline/candidate fix comparison.

The normal project build and full CI remain pending under the existing build hold; they were not retried. No merge or production change.

## Focused replay

The committed response file records the actual scratch compile paths and requires rebasing to a new temporary root. Restore the pinned SDK from sdk-download.json, the exact product/analyzer DLLs listed in runtime-pins.json, and the four test/harness .cs files; replace its old scratch prefix. Compile with csc.dll /noconfig @focused-compile.rsp, discover with -list full/json -preEnumerateTheories, and execute with -preEnumerateTheories -automated async. The existing project may also run the class once normal builds are available.

For reference replay, copy this tools directory into scratch and copy the canonical original.pdf and oracle.json into that same scratch root. Restore exact reference versions; set PDFJS_ROOT to pdfjs-dist and run references.py followed by verify-captures.py. author.py independently regenerates the frozen original and oracle in scratch. Compare against frozen-before-capture.json before accepting any replay. Reference seams, antialiasing boundaries and full-image equality are outside the assertion.

The Separate /None reference disagreement is [held in tracker #6](https://github.com/pepkaro/oneimage-csharp/issues/6#issuecomment-7495771197) and is not included in this passing batch.

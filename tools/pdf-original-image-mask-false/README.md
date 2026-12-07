# Explicit ImageMask false

ISO 32000-1:2008 §8.9.2 and §8.9.5 Table 89 define ImageMask as a boolean with default false. Explicit false and omission both select normal opaque image color samples; the current nonstroking color does not tint those samples.

This one original MIT PDF compares two image dictionaries differing only by the presence of /ImageMask false. Both hold the same authored 2x2 RGB samples: red/blue above white/black. The current nonstroking color and underlying panel are green. A third panel uses independent flat rectangles. Opaque white covering green, original image colors and exterior guards make mistaken stencil dispatch or skipped paint observable.

Scope is the explicit-default-presence equivalence only. Existing RGB decoding, placement and true-stencil coverage are not credited again. source-audit.json records exact normal-image/stencil helpers, the retained generator and published RGB batch106; no global absence or upstream-suite parity claim is made.

## Actual validation

Six fresh captures passed all 31 frozen regions at 72/144 DPI: 4,804 / 19,216 exact opaque RGB pixels per view. The analytic wrong model that substitutes caller-color stencil paint fails 1,024 / 4,096 pixels in the explicit-false subject.

Pins: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438 build0a4153349/Canvas1.1.1/Node24.22.3; native MuPDF1.26.11/PyMuPDF1.26.6. Page0, visible CropBox fallback, opaque white, display/view, no annotations. The selected expected images are exact PDFium captures after consensus; product frames remain separate.

Two unique product rows passed in four actual executions: an initial two-row run and a two-row final-source replay after a copied comment was corrected to say RGB. Assertions and embedded inputs did not change. Both standalone compiles ran five pinned analyzers under warnings-as-errors with zero diagnostics. Execution accounting and both run logs are retained. No duplicate coverage credit.

Loaded OneImage/OneImage.Pdf are1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 with bundled OnePDF/Fonts1.18.0. Exact hashes are recorded. This is not a current OnePDF fork-head semantic pass, a baseline/candidate fix comparison or full-image parity.

Normal project build and full CI remain unverified under the existing hold and were not retried. No production change or merge. The two logged ExtGState reference holds remain untouched.

## Saved assets and replay

- [Canonical original, oracle and expected images](../../tests/testdata/pdf-original-v2/08-Graphics/08.09-Images/08.09.05-Image-dictionaries/image-mask-false)
- [Executable regression](../../tests/OneImage.Pdf.Tests/ImageMaskFalseTests.cs)

For reference replay, copy this tools directory into scratch with canonical original.pdf and oracle.json. Restore the exact references, set PDFJS_ROOT to pdfjs-dist and run references.py followed by verify-captures.py. author.py independently regenerates the frozen input and oracle in scratch; compare hashes before accepting a replay.

For focused replay, restore the exact SDK, product and analyzer DLLs from recorded versions/hashes. Rebase the response file's test and SDK roots; compile with csc.dll /noconfig @focused-compile.rsp. Discover with -list full/json -preEnumerateTheories and execute with -preEnumerateTheories -automated async. Existing project globs include the new test when normal builds are available.

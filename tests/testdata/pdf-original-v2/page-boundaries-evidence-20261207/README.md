# Original page-boundary display regressions

ISO32000-1:2008 §14.11.2.1 and §7.7.3.3/Table30. Two ordinary subject use cases:
- An explicit CropBox remains the screen viewport when smaller legal Trim/Bleed/Art boxes are present.
- An omitted CropBox defaults to MediaBox, not to any populated print-oriented box.

Three original MIT PDFs include these two subjects and an independently positioned origin-zero flat control. All boxes have positive area and are contained in MediaBox. There are no fonts, external assets, annotations, ViewerPreferences or interactive print settings. The standalone four-row test embeds/hash-checks the exact inputs and frozen oracle and uses the documented default PdfRenderOptions.Box=CropBox. SDK test discovery requires no project changes.

Normative definitions and default: https://hellowac.github.io/pdf-std-zh-cn/iso32000/c14/s11/ . The existing exact catalog/stock audit is retained in audit.json; generic CropBox, rotation and UserUnit assertions are not re-credited. This is narrow supplemental static rendering coverage, not upstream suite parity or historical case recovery.

## Measured before publication

18 reference captures:3PDFs ×72/144DPI ×PDFium153.0.7999.0/pypdfium2 5.13.0, PDF.js6.5.438 build0a4153349/Canvas1.1.1/Node24.22.3 and nativeMuPDF1.26.11/PyMuPDF1.26.6. Page0, default visible CropBox falling back to MediaBox, white, Rotate0, annotations off; output192×96/384×192. All413,460 declared opaque black/white interior visits match.12captures belong to the two subjects;6to their control. Six selected PDFium PNGs are checked in; all18 captured PNG identities and results are retained. Whole-image byte equivalence is not claimed.

Final OneImage focused result:4unique rows,4passed,8actual render calls (subject and control per row),6unique input/DPI views,183,760 interior visits, zero mismatches. Loaded OneImage1.11.1+6882e774ac702b3937c9749340c6bc9866c2dd8f and bundled OnePDF/Fonts1.18.0+7dfb0e36ef830358c9d854328564e4e7cdd4a924; DLL hashes are in the receipt. This product head differs from the main base only in tests/assets, not production source.

A separate OnePDF1.22 semantic lane passed2rows on these same subjects. It verifies literal box metadata/display dimensions and is published in the OnePDF fork, not included in this project's row count. OnePDF is not an additional reference raster engine.

Each focused test/harness compile used SDK10.0.403/.NET10.0.14, five analyzers, warnings as errors and zero final diagnostics. Normal project/full CI remains pending. A scratch support-path compile error was corrected before tests; a receipt parser error was corrected from saved output without rerunning tests. PDFs, oracle and C# assertions were unchanged. The separate OnePDF core CA1305/full-build status remains unqualified.

Frozen negative models fail at72/144: trim-only clipping1,008/4,032; wrong origin1,600/6,400; omitted content1,168/4,672 wrong interior visits. Perfect synthetic flat control passes. Synthetic controls are scorer tests, not PDF evidence.

## Review and replay

The numbered14DocumentInterchange/14.11Prepress/14.11.02PageBoundaries folders contain the two subjects and flat control, six selected expected images, original oracles and provenance. Only original fixture/test/generator content is MIT; runtime dependencies retain their own licensing.

source-only-replay.json records byte-equal independent regeneration of all four input assets and exact embedded-data decoding, with no test or reference repeats. Copy generate.py into its own empty temporary directory to reproduce the exact PDFs/oracle. publication-manifest.json records every added file except itself. Run python verify-assets.py to verify the checked-in bytes without a renderer or dependency install.

The receipt counters describe the validation pass before publication. No production change, decoder-draft edit, historical47/48 reopening or new canonical/upstream credit.

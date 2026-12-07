# Supplemental Flate predictor regression pair

Two original MIT fixtures in one test-only review batch. These are supplemental decoder cases, not recovery or credit for historical cases47/48.

| Case | Ordinary contract | Executable test |
|---|---|---|
| Indirect PNG-Up DecodeParms | Serialized indirect nonempty parameters reconstruct the same samples as direct parameters, raw samples and flat geometry. | IndirectFlateUpDecodeParmsSupplementTests.IndirectDictionaryMatchesDirectRawAndFlat |
| PNG Sub BPC grouping | Filter BitsPerComponent16/Columns3 groups bytes independently of image BitsPerComponent8/Width6. Compare independently encoded BPC8, raw samples and flat geometry. | PngSubPredictorBpcGroupingSupplementTests.PredictorGroupingIsIndependentOfImageBitDepth |

Both standalone sources embed and hash-check their exact PDF and frozen oracle. SDK source discovery includes both without project changes. Companion PDFs/oracles and four selected PDFium PNGs are under the numbered07Syntax/07.04Filters/07.04.04.03 folders. Original samples, geometry, PDF construction, tests and generators are MIT; no borrowed font/image/PDF inputs.

ISO32000 §7.3.8.2/7.3.10 and §7.4.4.3–4 govern these filter constructs; image sample consumption is §8.9.3. The independent filter/image bit-depth rule is explicit in the ISO-approved Table8 correction: https://pdf-issues.pdfa.org/32000-2-2020/clause07.html . No whole-row upstream or parity claim. Existing catalog RGB8 predictors1/2/11/12 are not re-credited; exact audit scope is in audit.json.

## Measured validation

12 unique reference captures:2PDFs ×72/144DPI ×PDFium153.0.7999.0, PDF.js6.5.438 build0a4153349/Canvas1.1.1, nativeMuPDF1.26.11. Bindings pypdfium2 5.13.0/PyMuPDF1.26.6; Node24.22.3. Page0,240×96pt CropBox=MediaBox, Rotate0, annotations off, white; output240×96/480×192. All178,920 declared opaque black/white interior visits match. Whole-image byte identity is not claimed.

Final combined focused product run:4unique rows,4passed,59,640 interior visits and zero mismatches. OneImage1.11.1 at6882e774ac702b3937c9749340c6bc9866c2dd8f loaded OnePDF/Fonts1.18.0+7dfb0e36ef830358c9d854328564e4e7cdd4a924; exact loaded hashes and versions are in product-execution-summary.json. Focused compile:SDK10.0.403/.NET10.0.14, five analyzers, warnings as errors, exit0 and zero diagnostics. Normal project/full CI remains pending.

The initial four-row attempt had2anchor passes and2new-test synthetic-control failures before the new PDF rendered: an omitted-image count copied as252 instead of frozen324. Only that C# assertion constant was corrected; PDF/oracle/references unchanged. Across both attempts8executions:6passed and2draft-control failures; final4/4. The separate earlier anchor-only2executions are excluded from these8 and from unique coverage. Historical baseline/candidate binaries were unavailable, so no two-pin result is asserted. Saved receipts describe pre-publication validation; their repositoryWrites=0 is not this publication's counter.

reference-evidence.json retains settings, input/output hashes, dimensions, controls and probe results for all12 captures. Four selected PDFium images are checked in; other eight PNGs remain in the verified source packet. source-only-replay.json records byte-equal independent generation of12 input assets and decoding both embedded PDFs/oracles. Copy each generator into its own empty temporary directory before running it.

publication-manifest.json hashes every added file except itself. source-packet.json identifies the retained complete archive, including all captured PNGs and failed-attempt logs. No production files, other drafts or main are changed.
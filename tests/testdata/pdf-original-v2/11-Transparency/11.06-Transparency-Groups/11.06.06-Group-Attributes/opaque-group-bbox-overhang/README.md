# Opaque isolated-group BBox overhang — original case 51

Original MIT fixture **ISO-GROUP-OPAQUE-BBOX-OVERHANG-01**, recovered byte-for-byte.
This is test-only preservation of an already-qualified original, separate from the Form bounds cases and partial-alpha/group holds. No new fixture, canonical/upstream coverage or broad parity credit is claimed.

## Observable contract

ISO 32000-1:2008 §8.10.1 (invocation), §8.10.2/Table 95 and §11.6.6/Table 147.
An ordinary Form has `/Group << /Type /Group /S /Transparency /CS /DeviceRGB /I true /K false >>` and BBox `[8 12 48 44]`. Its fully opaque black child rectangle crosses all four bounds. A plain Form with identical bounds/artwork and independently filled flat geometry are controls.
A following page-content witness is painted **after each Do and before the caller Q**: a leaked group clip must not hide it.

[The unchanged executable test](../../../../../../OneImage.Pdf.Tests/OpaqueGroupBBoxTests.cs) embeds the exact PDF and frozen oracle. Existing SDK source glob and test dependencies suffice; no new package, project registration or reference-renderer dependency is required.
19 opaque black/white interior rectangles score 3,760 visits at 72 DPI and 15,040 at 144 DPI. Edges and undeclared pixels are unscored.

| Wrong output model | Failing visits at 72 DPI | At 144 DPI |
| --- | ---: | ---: |
| Ignore group BBox | 352 | 1,408 |
| Group clip leaks into following page paint | 32 | 128 |
| Omit group | 560 | 2,240 |

The independently constructed correct flat model passes.

## Separation from adjacent cases

[scope-audit.json](evidence/scope-audit.json) records exact source and PDF hashes for the retained sheared/reflected Form tests. Those fixtures have no `/Group` dictionary and exercise transformed plain-Form BBox geometry.
This fixture shares the general bounds rule but adds an opaque isolated transparency-group route with overhanging child paint and a following-paint witness.
There is no fractional alpha, soft mask, color-management comparison, font or annotation. Existing partial-alpha/group reference holds were not rerun, relaxed or promoted.

## Fresh reference evidence

**Six fresh captures**, three engines × two DPIs:
- PDFium 153.0.7999.0 / pypdfium2 5.13.0.
- PDF.js 6.5.438 build 0a4153349 / @napi-rs/canvas 1.1.1 / Node 24.22.3, Node Canvas with no browser DOM.
- Native MuPDF 1.26.11 through PyMuPDF 1.26.6.

Page 0, CropBox=MediaBox, rotation 0, opaque white background, annotations off. Dimensions 240×112 / 480×224.
**56,400 scored reference probe visits, zero mismatches**, plus eight verifier control checks.
Each fresh PNG hash equals its historical receipt counterpart; these are newly acquired captures, not recovered old PNG bytes.
The selected [72 DPI](expected-72.png) and [144 DPI](expected-144.png) expected images are exact fresh PDFium outputs. All six captures remain in the saved archive, and their hashes/settings/results are preserved here.

## Fresh focused product evidence

**Two distinct theory rows / two executions / one invocation passed**, zero failures/skips/not-run.
The unchanged source asserts 3,760×scale² visits in each product score, giving 18,800 declared product probe visits total. The test logs loaded binary hashes but does not emit per-view visit counts; the receipt distinguishes that source-asserted accounting from emitted output.
Exact-source focused compilation with the same five analyzer/generator assemblies and warnings-as-errors configuration as JPEG49/50 and cases 52–53 passed with zero diagnostics.

Measured product: OneImage/OneImage.Pdf `1.11.1+6882e774ac702b3937c9749340c6bc9866c2dd8f`, shared OnePDF/Fonts `1.18.0+7dfb0e36ef830358c9d854328564e4e7cdd4a924`; SDK 10.0.403 / .NET 10.0.14.
Actual loaded hashes are recorded. The tested head has no production-source differences from main eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12; the measured binaries are not represented as a later publication commit's CI build.
The historical source leaves its annotation option unchanged; the exact PDF has no annotations.
Historical baseline/candidate results remain separate; unavailable old binaries were not retried or relabeled.
**Normal project/full analyzer CI and platform gates remain unresolved.** The unchanged normal-build blocker was not retried. Focused checks are a separate lane.

## Exact identity and replay

- Source: 7,527 bytes; SHA-256 `fafe7af4c3d4971657416a13594ca0a2e2e10d5bcf2282b97db009bd20a7dc5a`.
- Original PDF: 1,098 bytes; SHA-256 `3b1063c54db0a3d5d1842f6d061121e43c9e2d1aff24d05e05aa1fdeceff573a`.
- Oracle: 1,013 bytes; SHA-256 `e18e929d0af69f75cda26a280e37c9558b82ff95519681e2259afc2bc94f9819`.
- Exact recovery gzip: 7,021 bytes; SHA-256 `989d9647c5a355d2d222ecfda5024c9c73c3bced37deb9ffdb0a49c8c082b6be`.
- Full locally verified validation archive: 7,275,949 bytes; SHA-256 `4221bae57cd5a78841c5302ee25a0ccd45d40cbba3940d766f3401c7048751e8`, 65 verified members. Library save succeeded; readback remains unverified.

[manifest.json](manifest.json) lists publication hashes. [Fresh reference verification](evidence/fresh-reference-verification.json), [fresh product results](evidence/product-execution-summary.json) and [historical receipt](evidence/receipt.json) retain separate provenance.
Run `python verify-assets.py` with Python/Pillow to hash-check publication assets and rescore the two expected PNGs without rendering.
Archived capture scripts and compile response retain the approved environment's paths as evidence; full replay requires the complete archive and matching pin hashes.
No production changes, existing-draft changes, merge or release.

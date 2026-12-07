# Original JPEG regression cases49–50
Two exact independently authored MIT cases, separate from the eight-case PR95 batch. No production code, package or project changes. The two self-contained xUnit classes are included by the existing OneImage.Pdf.Tests project and each runs at 72 and 144 DPI.

| Original | Source assertion | PDF | Selected expected images |
| --- | --- | --- | --- |
| Explicit JPEG image mask | [JpegExplicitMaskTests.cs](../../OneImage.Pdf.Tests/JpegExplicitMaskTests.cs) — ISO32000-1:2008§8.9.6.2–3,§7.4.5,§8.9.5 | [PDF](8.9-images/jpeg-explicit-mask/fixture.pdf) | [72DPI](8.9-images/jpeg-explicit-mask/expected-72.png), [144DPI](8.9-images/jpeg-explicit-mask/expected-144.png) |
| Adobe APP14 color-transform precedence | [App14PrecedenceTests.cs](../../OneImage.Pdf.Tests/App14PrecedenceTests.cs) — ISO32000-1:2008§7.4.8 Table13,§8.9.5 | [PDF](7.4-filters/app14-precedence/fixture.pdf) | [72DPI](7.4-filters/app14-precedence/expected-72.png), [144DPI](7.4-filters/app14-precedence/expected-144.png) |

Each directory contains the recovered exact PDF, original embedded JPEG, unchanged frozen oracle and per-case provenance. JPEG bytes were extracted unchanged from the historical original; no re-encoding, marker manipulation, replacement fixture or oracle edit occurred. Sources and original receipts were independently SHA-256 verified against the recovered capsules.

## Fresh reference evidence
12 views: 2 PDFs × 3 engines × 2 DPIs. All 140,910 declared interior probe visits passed, zero mismatches. Pins:PDFium153.0.7999.0/pypdfium2 5.13.0; native MuPDF1.26.11 through PyMuPDF1.26.6; PDF.js6.5.438 build0a4153349,Node24.22.3,@napi-rs/canvas1.1.1. Settings:page0,visible CropBox/MediaBox fallback,declared rotation0,opaque white,annotations off. PDF.js uses Node Canvas, not browser DOM.
The four expected PNGs are the measured PDFium selections after three-engine interior agreement. Unscored boundaries and other pixels are not a universal raster oracle; full-image cross-engine equality is not claimed.
[Fresh verification and wrong-model checks](jpeg-evidence/fresh-reference-verification.json), [all12 capture hashes/settings](jpeg-evidence/reference-renders.json), [runtime artifact hashes](jpeg-evidence/runtime-preflight.json), [loaded native library hashes](jpeg-evidence/loaded-native-libraries.json).

## Fresh focused product evidence
Four unique rows, four total executions, four passed, zero failed/skipped/not-run, one invocation. The unchanged sources compiled with five analyzer/generator assemblies, warnings as errors and no diagnostics. Product DLLs were the verified available direct build at source head6882e774ac702b3937c9749340c6bc9866c2dd8f,with OnePDF/Fonts1.18.0; exact loaded hashes are in the [product receipt](jpeg-evidence/product-execution-summary.json). This is not a normal project build or complete product analyzer pass. [Focused compile details](jpeg-evidence/focused-compile-receipt.json), [discovery](jpeg-evidence/product-discovery.json), [machine events](jpeg-evidence/product-execution.stdout).
Historical baselineeb47d5a and candidate23db582 qualification remains [historical49](jpeg-evidence/historical-case49-receipt.json) / [historical50](jpeg-evidence/historical-case50-receipt.json). Those exact binaries were unavailable for a new two-pin run. Repeated historical executions are not additional coverage.
**Normal project/analyzer CI and platform gates remain pending. Keep this review draft.** The existing MSBuild named-pipe permission blocker was not retried during this JPEG pass. No production change, general parity or new canonical/upstream-suite credit is claimed. Prior reference holds remain unchanged.

## Review and recovery
[Manifest](jpeg-review-manifest.json), [recovery identities](jpeg-evidence/recovery-receipt.json), [MIT notice](LICENSE-jpeg-originals-MIT.txt).
Verified full evidence archive SHA-256:84ce1ace580cce8da77e9477560ea02064a1324014692cf127b82c648cbf6612 (7,325,722bytes), saved to Library and read back byte-identically before publication.
Run the standalone selected-asset checker with Pillow installed:
```sh
python tests/testdata/pdf-original-v2/verify-jpeg-assets.py
```
This checks saved files and declared probes; it does not render PDFs or run product tests.

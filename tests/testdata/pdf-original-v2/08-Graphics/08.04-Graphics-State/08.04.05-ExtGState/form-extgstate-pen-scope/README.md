# Form-local ExtGState line-width isolation

Original MIT fixture **ISO-FORM-EXTGSTATE-PEN-SCOPE-01**, historical local case 53.
This is a test-only review packet. It changes no production code and does not assert broad renderer or upstream-suite parity.

## Observable contract

ISO 32000-1:2008 §7.8.3/Table 33, §8.4.5/Table 58 (`LW`), and §8.10.2/Table 95 (`Resources`).
Two ordinary Form XObjects have complete local resource dictionaries binding the same `/Pen` name to legal widths 4 and 16. The page binds `/Pen` to width 10.
A→B→A→page painting must select widths **4, 16, 4, 10**. Independent flat rectangles, clear exterior/end guards, and a later page marker supply the controls. This black-box assertion does not attribute internal caching or parser mechanisms.

[The unchanged executable test](../../../../../../OneImage.Pdf.Tests/FormExtGStatePenScopeTests.cs) embeds the exact original PDF and frozen oracle. No fixture generator is executed by the test and no external/native reference renderer is a test dependency.
74 black/white opaque interior rectangles score 6,096 pixel visits at 72 DPI and 24,384 at 144 DPI. Antialiased boundaries and undeclared pixels are not scored.
Each wrong-binding model (page binding for all, first binding captured, stale B binding after B) fails 408/1,632 visits at 72/144 DPI.

## Fresh measured validation

These results belong to this one fixture only, separately from drafts #95 and #96.
- **Six fresh reference captures**, three engines × two DPIs: PDFium 153.0.7999.0 with pypdfium2 5.13.0; PDF.js 6.5.438 build 0a4153349 with @napi-rs/canvas 1.1.1 on Node 24.22.3; native MuPDF 1.26.11 through PyMuPDF 1.26.6.
- Page 0; CropBox=MediaBox; rotation 0; opaque white background; annotations disabled. 256×224 pixels at 72 DPI; 512×448 at 144 DPI.
- **91,440 reference probe visits, zero mismatches**. Eight verifier checks (flat and three wrong models × two DPIs) passed. Fresh PNG and decoded RGB hashes equal corresponding historical receipt values; these are new captures, not recovered old PNG files.
- The selected expected PNGs are the exact fresh PDFium captures, one per DPI. All six captures remain in the saved validation archive; every capture hash/settings/result is recorded here.
- Exact-source focused compilation with the same five analyzer/generator assemblies and warnings-as-errors configuration as the JPEG lane: **zero diagnostics**.
- **Two distinct product rows / two executions / one invocation passed**, zero failures/skips/not-run; 30,480 product probe visits. Actual discovery, loaded binary hashes and xUnit events are retained.

Product under test: OneImage/OneImage.Pdf 1.11.1+6882e774ac702b3937c9749340c6bc9866c2dd8f; shared OnePDF/Fonts 1.18.0+7dfb0e36ef830358c9d854328564e4e7cdd4a924. SDK 10.0.403 and .NET 10.0.14.
The tested head has no production-source changes relative to main eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12; the measured binaries are not presented as a build of this later publication commit.
Historical baseline and candidate passes are preserved as historical only; unavailable old binaries were not retried or relabeled.

**Normal project/full analyzer CI and platform gates remain unresolved.** The unchanged normal-build blocker was not retried. Focused test compilation/execution is a separate lane; no new product build or full CI pass is claimed.

## Identity and recovery

- Original source: 6,999 bytes, SHA-256 `2341fa29925fb86f1581487954948fc58bb51b0571e1b7a1bac974722c9dd1c9`.
- Original PDF: 1,402 bytes, SHA-256 `1f63c6767b2ffb28d311c86e832bfdf1adc828bffb240fd7d1fb61bed8b03257`.
- Frozen oracle: 5,879 bytes, SHA-256 `c8111e031aa43df81d804e8e70d0bcd496dea357f4ed4c427f26792a9a272831`.
- Exact historical source/receipt gzip: 7,705 bytes, SHA-256 `4f53dcba4df5c84854388544a2c70331093a1e55ced2dbbeaa7c110d72700792`.
- Complete locally verified validation archive: 7,280,260 bytes, SHA-256 `467477a40b8e2456a762389c96f49da305e3b02dea1f1fd9926cff6cb22468d0`, 64 verified members. Library save succeeded; durable Library readback was not verified and was not retried.

The historical local commit `118540ae6e2843486b9859306b566277126a64e2` is a recorded identity, not the remote publication commit.
[manifest.json](manifest.json) gives exact publication file hashes. [evidence/fresh-reference-verification.json](evidence/fresh-reference-verification.json) and [evidence/product-execution-summary.json](evidence/product-execution-summary.json) keep references and product results separate.
Run `python verify-assets.py` with Python/Pillow to verify committed assets and score the two selected expected images without rendering.

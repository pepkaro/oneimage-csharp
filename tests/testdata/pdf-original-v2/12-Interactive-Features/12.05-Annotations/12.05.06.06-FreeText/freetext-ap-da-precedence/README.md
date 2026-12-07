# FreeText explicit appearance precedence — original case 52

Original MIT fixture **ISO-ANNOT-FREETEXT-AP-DA-PRECEDENCE-01**, recovered exactly.
Two unrotated normal FreeText annotations have explicit red normal appearances but conflicting blue/green `/DA` colors. Explicit appearance paint must remain red. A third identical flat red L and an independent blue page marker are page-content controls.
ISO 32000-1:2008 §12.5.6.6/Table 174 (`DA`), §12.5.5 (appearance streams), and §9.6.5 (original Type3 vector glyph).

[The unchanged executable test](../../../../../../OneImage.Pdf.Tests/FreeTextAppearancePrecedenceTests.cs) embeds the exact PDF and frozen oracle. It uses existing public APIs and xUnit dependencies, with no reference-engine or new package dependency.
The normal SDK source glob includes it without project-registration changes.
23 opaque exact-RGB interior rectangles score 1,712 visits at 72 DPI and 6,848 at 144 DPI. Antialiased boundaries and undeclared pixels are not scored.

## Separate annotation views

| Setting | Selected expected images | Expected annotation paint |
| --- | --- | --- |
| On: `PdfAnnotationRendering.View` | [72 DPI](expected-72-annotations-on.png), [144 DPI](expected-144-annotations-on.png) | Red explicit appearances, regardless of blue/green DA |
| Off: `PdfAnnotationRendering.None` | [72 DPI](expected-72-annotations-off.png), [144 DPI](expected-144-annotations-off.png) | White in the four declared annotation-paint regions |

Page-content flat shapes and the blue marker have unchanged expected values in both settings.
Wrong DA blue/green models fail 208/832 visits at 72/144 DPI. Omitted-on and still-visible-off models fail 416/1,664.
No missing-appearance synthesis, popup, browser DOM composite or NoRotate behavior is claimed.

## Fresh reference qualification

**12 captures** = three pinned engines × two DPIs × two explicitly labeled settings:
- PDFium 153.0.7999.0 / pypdfium2 5.13.0, `draw_annots=true/false`.
- PDF.js 6.5.438 build 0a4153349 / @napi-rs/canvas 1.1.1 / Node 24.22.3, `AnnotationMode.ENABLE/DISABLE`. This measures Node Canvas static explicit appearances, not a browser DOM layer.
- Native MuPDF 1.26.11 through PyMuPDF 1.26.6, `annots=true/false`.

Page 0, CropBox=MediaBox, rotation 0, opaque white. Dimensions 240×120 / 480×240 at 72/144 DPI.
Annotations on: six views, 25,680 probe visits, zero mismatches.
Annotations off: six views, 25,680 visits, zero mismatches.
Total **51,360 reference visits, zero mismatches**, plus 12 verifier control checks.
All 12 fresh PNG hashes equal the corresponding historical values; these are fresh acquisitions, not recovered historical PNG files.
The four selected expected images are exact fresh PDFium captures, separately labeled on/off.
All 12 captures remain in the saved validation archive, and their hashes/settings/results are recorded here.

## Fresh focused product checks

**Two distinct theory rows / two executions / one invocation passed**, zero failures/skips/not-run.
Each row internally renders both settings: **four product render calls**, separately enumerated in [the product receipt](evidence/product-execution-summary.json), not four test rows.
17,120 product probe visits, zero mismatches.
Exact-source focused compilation with the same five analyzer/generator assemblies and warnings-as-errors configuration used for JPEG49/50 and case53 passed with zero diagnostics.

Measured binaries: OneImage/OneImage.Pdf `1.11.1+6882e774ac702b3937c9749340c6bc9866c2dd8f`, shared OnePDF/Fonts `1.18.0+7dfb0e36ef830358c9d854328564e4e7cdd4a924`; SDK 10.0.403 / .NET 10.0.14.
Actual loaded hashes are recorded. The tested head has no production-source differences from main eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12. These measured binaries are not represented as a later publication commit's CI build.
Historical baseline/candidate results remain historical only; unavailable old binaries were not retried or relabeled.
**Normal project/full analyzer CI and platform gates remain unresolved.** The unchanged normal-build blocker was not retried. This focused lane is separate.

## Exact identity and provenance

- C# source: 11,002 bytes; SHA-256 `4e8fe025667eebdd65c85ae8a1849024ca26c21368dd6c40265e82ebefc2ac44`.
- Original PDF: 1,690 bytes; SHA-256 `623f6cdbec217e42fafb0497d712ddf98eef2d2f6c95a18e94af7cb58c54c7f8`.
- Oracle: 2,506 bytes; SHA-256 `db797bd1cdbc83de11f21ef994d3be7699b5bfc0ea84fd12398717db8e6538f6`.
- Exact source/receipt gzip: 9,128 bytes; SHA-256 `5c3741460ba3082f729d27b60b21ae2a8343b0ee3fa6814b06c8108cf111658d`.
- Locally verified full validation archive: 7,289,114 bytes; SHA-256 `16068f6839ad196a0fcfdf439d4214e56011a851b188ba156efcafba063e1348`, 74 verified members. Library save succeeded; readback was not attempted.
- Historical local commit `386cba0499f6cc6d16b16b839e99f28773c6a6ee` is a recorded identity, not this remote publication commit.

[manifest.json](manifest.json) records publication hashes. [Reference verification](evidence/fresh-reference-verification.json) and [historical receipt](evidence/receipt.json) preserve their distinct measurement provenance.
Run `python verify-assets.py` with Python/Pillow to check all publication hashes and rescore the four expected images without rendering.
The archived capture scripts and compile response retain their original environment paths as evidence; replaying the full six-engine-setting pairs requires the complete validation archive and matching pin hashes.

This is test-only preservation of an already-qualified original. No new PDF, local/canonical/upstream coverage credit, production change or broad parity claim. All prior holds, including NoRotate, remain separate.

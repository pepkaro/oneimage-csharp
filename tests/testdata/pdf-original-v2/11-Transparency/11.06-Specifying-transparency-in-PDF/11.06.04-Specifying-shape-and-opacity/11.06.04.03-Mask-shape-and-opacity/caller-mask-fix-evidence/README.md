# Current head: reconciled and untested — merge hold

The results below are historical evidence for prior head `2d87b3d5090bedd44a4b3f63e8659f44c18ecf8b`, not a pass for the reconciled source. [Read the reconciliation, retained test groups, JPX limits and required validation](RECONCILIATION.md). The source patch and compiler/runtime receipts below remain unchanged as historical records.

# Caller soft-mask override regression

Fixes [OneImage #102](https://github.com/pepkaro/oneimage-csharp/issues/102).

An image carrying its own mask must override the caller graphics-state soft mask for that image (ISO 32000-1:2008 §11.6.4.3). The caller state remains active for the next object. Stencil coverage is intrinsic shape (§11.6.4.2), so stencil images still combine with the caller mask.

The original image fixture is unchanged (SHA-256 8d980ac4a9984cd2d944db154b6382f889134d21647f422a686a4580c10e27d8). Its four panels are: image plus caller mask, image alone, plain image plus caller mask, and independent flat controls. Immediately following each image, vector paint checks caller-state preservation without a Q or gs in between. The additional original stencil guard prevents dropping caller masks for all image alpha.

## Before and after, 72 DPI

Before: ![baseline](../image-smask-overrides-gstate/before-72.png)

After: ![fixed](../image-smask-overrides-gstate/after-72.png)

The upper-left image should agree with the second and fourth panels. The lower strip verifies the caller mask still affects subsequent paint. 144 DPI evidence is beside these images.

## Ownership and change

OnePDF 1.18 supplies the expected eight image-alpha samples and the active caller mask, as measured through public IPdfDevice callbacks on the exact original. OneImage already incorporates image alpha in Raster.FromData, then PaintBrush applies the caller mask again. DrawImage now uses an image-local state copy with SoftMaskId zero for non-stencil images with image alpha. Fill alpha, blend mode, clip and subsequent caller state remain unchanged. No OnePDF production change is included.

## Validation

- Original fixture: six retained pinned reference captures; new stencil guard: six fresh captures. PDFium 153.0.7999.0, PDF.js 6.5.438 build 0a4153349 / Canvas 1.1.1, native MuPDF 1.26.11. Opaque white CropBox, annotations off, page 0, 72/144 DPI.
- Five focused rows: four raster rows (two PDFs × two DPI) plus one parser/device-boundary row. Baseline: three pass, original-image rows fail with 400/1,600 wrong interior pixels. Candidate: five pass, zero wrong interior pixels.
- Fifteen selected existing image-mask, alpha and mask-restoration rows pass on both baseline and candidate.
- Clean-source replay: exact main bridge inputs, apply-checked patch and exact embedded PDFs/oracles; five pass.
- Focused test and bridge compile with recommended .NET analysis; the test also uses xUnit analyzers. Zero compiler/analyzer diagnostics. This direct compiler lane does not qualify normal MSBuild/CI.
- Twenty distinct final rows, forty baseline/candidate executions plus five replay executions. Ten earlier development executions are logged separately; they add no coverage.
- Normal project CI remains pending. The recorded baseline normal build exited 1 with zero tests and no reported warning/error cause; it was not retried.

The passing image-soft-mask-versus-explicit-mask case is excluded from this fix. No whole-image parity, upstream suite or canonical coverage claim is made. Inputs, expected images, oracles and additions here are original MIT work.

Run from a normal SDK-enabled checkout:

    dotnet run --project tests/OneImage.Pdf.Tests/OneImage.Pdf.Tests.csproj -c Release -- -class OneImage.Pdf.Tests.ImageCallerSoftMaskTests

The self-contained test embeds and hash-checks both PDFs and oracles. Review fixture directories and validation.json record exact source, fixture, runtime and capture hashes.

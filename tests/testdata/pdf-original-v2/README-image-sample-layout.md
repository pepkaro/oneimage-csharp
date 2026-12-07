# Original image sample layout cases

Two independently authored MIT PDF 1.7 fixtures exercise ISO 32000-1:2008 image sample representation. Both pass all declared interior probes on PDFium153.0.7999.0, PDF.js6.5.438/build0a4153349 and native MuPDF1.26.11 at72/144 DPI. These are twelve reference captures, separate from four unique focused product rows (eight actual executions across initial and final-source replay). Full CI remains pending.

| Case | Original input | Expected72 | Expected144 | Provenance |
|---|---|---|---|---|
| Unequal-byte RGB16 words | [PDF](08-Graphics/08.09-Images/08.09.03-Sample-representation/rgb16-unequal-byte-order/original.pdf) | [PNG](08-Graphics/08.09-Images/08.09.03-Sample-representation/rgb16-unequal-byte-order/expected-72.png) | [PNG](08-Graphics/08.09-Images/08.09.03-Sample-representation/rgb16-unequal-byte-order/expected-144.png) | [Receipt](08-Graphics/08.09-Images/08.09.03-Sample-representation/rgb16-unequal-byte-order/PROVENANCE.json) |
| Packed RGB1 components | [PDF](08-Graphics/08.09-Images/08.09.03-Sample-representation/rgb1-interleaved/original.pdf) | [PNG](08-Graphics/08.09-Images/08.09.03-Sample-representation/rgb1-interleaved/expected-72.png) | [PNG](08-Graphics/08.09-Images/08.09.03-Sample-representation/rgb1-interleaved/expected-144.png) | [Receipt](08-Graphics/08.09-Images/08.09.03-Sample-representation/rgb1-interleaved/PROVENANCE.json) |

[Executable assertions](../../OneImage.Pdf.Tests/ImageSampleRepresentationInteriorTests.cs) use literal opaque interior RGB and paper guards with independent RGB8/flat-path controls. [Replay, exact runtime identities and measured evidence](../../../tools/pdf-original-image-sample-layout/README.md) retain reference and product results separately. No whole-image equality, current OnePDF-fork result, exact upstream equivalence, platform parity or complete clause coverage is implied. Existing Indexed endpoint disagreement remains held in tracker41 and is excluded.

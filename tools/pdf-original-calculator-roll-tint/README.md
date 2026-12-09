# Signed calculator roll tint painting

Original MIT fixture for ISO 32000-1:2008 §7.10.5/Table 42, with Separation tint-transform integration under §8.6.6.4.

The programs `{ 1 exch sub 1 exch dup 3 1 roll }` and `{ 1 exch sub 1 exch dup 3 -1 roll }` return `[1-t,1,1-t]` and `[1-t,1-t,1]`. They use ordinary bounded numeric operands: tint 0–1, count 3, signed shift ±1, peak stack depth 5, and exactly three outputs. There are no fonts, images, loops or external inputs.

At tint zero both subjects are white; at tint one they are green and blue. Each endpoint row has a Type 4 subject, an independent linear Type 2 Separation control, and a direct flat-path control over red underpaint. Eighty-six frozen interior guards also check red borders, white exterior and page position. The ignored-roll and reversed-sign models each fail 1,920/7,680 subject visits at 72/144 DPI. No edge pixels are scored.

Measured validation: six reference captures (PDFium 153.0.7999.0 with pypdfium2 5.13.0, PDF.js 6.5.438 build 0a4153349 with Canvas 1.1.1, native MuPDF 1.26.11 through PyMuPDF 1.26.6) pass 237,360 literal opaque pixel visits. Two focused product rows using OneImage/OneImage.Pdf 1.11.1 and OnePDF 1.18.0 pass; independent grading of their saved RGBA passes 79,120 visits. The focused .NET 10.0.403 compiler build passed with five analyzers and warnings as errors. Full project/analyzer CI remains pending. Inspected OnePDF 1.22 source and executed 1.18 runtime are separately pinned.

Correspondence is limited to PDF.js `test/unit/postscript_spec.js` at `45a902c03843b5300dc799d535ad8f4fcdac0b30`, assertion `compiles roll with more than two values`, lines 594–606. This is unit-assertion correspondence, not visual-manifest or suite-parity credit. Existing numeric roll assertions receive no duplicate credit.

Reproduce authored outputs with `node author.mjs <clean-directory>`. Restore the exact public npm lock as `package-lock.json` and package file as `package.json` in an isolated dependency directory, then run `npm ci --ignore-scripts --no-audit --no-fund`. With matching Python bindings, set `PDFJS_ROOT` to that directory's `node_modules/pdfjs-dist`, then run `python references.py`, `python verify-captures.py`, and `python verify-wrong-models.py`. The saved captures can be checked without rendering by running only the two verifiers. `strict-structure.py` checks the valid original structure.

`CalculatorRollTintTests.cs` is self-contained in the existing OneImage.Pdf.Tests project and embeds the exact original and oracle. Authoring manifest/model status labels describe the prepared snapshot; measured receipts document actual execution. `measured-pins.json` records the actual single-page route, correcting a two-page label inherited in the private preparation contract without changing inputs or pixel assertions.

Expected PNGs in the clause folder are the unchanged selected PDFium captures; all six independent reference outputs and per-region results are retained here. Agreement applies to the declared interiors, not every image pixel. No production change or merge is included.

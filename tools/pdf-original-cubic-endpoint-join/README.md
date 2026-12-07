# Cubic endpoint-tangent join

ISO 32000-1:2008 §8.5.2.2 defines the cubic. Its derivative at P3 is 3(P3-P2). Under §8.5.3.2 and §8.4.3.4 Table 55, the configured join connects the adjoining stroke edges. This original MIT fixture distinguishes the cubic's endpoint tangent from the chord joining its endpoints.

One PDF contains a cubic-to-line miter subject, an orthogonal straight miter control, an independent flat miter polygon, a cubic-to-line bevel contrast, an independent flat bevel polygon, and a chord-based negative control. With P0=(0,0), P1=(0,24), P2=(24,48), P3=(48,48), the endpoint derivative is (72,0). A 20-point stroke has the miter outer corner (58,38). The chord's lower offset is y=x-10*sqrt(2). The frozen witnesses distinguish those results without comparing the cubic silhouette or flattened edge.

## Probe revision and actual capture counts

The first oracle mistakenly included a white-control pixel square crossing the chord's diagonal antialias band. All six initial captures had that single nonwhite boundary pixel; they did not qualify. The complete rejected author/oracle, receipts and PNGs remain under rejected-probe-revision1. They are a probe-design rejection, not a confirmed product defect or a clean three-engine reference pass.

Only the chord-negative/miter-only probe changed from local [55,39,2,2] to [56,39,1,2]. The new pixel squares satisfy y<=41 < 56-10*sqrt(2)=41.8578. Revision 2 was frozen before six fresh captures. The PDF bytes were unchanged. No product was graded against revision 1.

Actual accounting: 12 reference captures total; 6 rejected probe captures plus 6 qualifying fresh captures. Revision 2 has 43 regions, scoring 1,034 pixels at 72 DPI and 4,136 at 144 DPI. A chord-for-tangent or bevel-for-miter wrong model fails 4 / 16 pixels. The negative control is visibly white at that witness. No antialias band is an acceptance criterion.

## Assets and results

[Canonical original, oracle, expected images and provenance](../../tests/testdata/pdf-original-v2/08-Graphics/08.05-Path-construction-and-painting/08.05.03-Path-painting-operators/08.05.03.02-Stroking/cubic-endpoint-tangent-join) are organized by the governing clause. [CubicEndpointTangentJoinTests.cs](../../tests/OneImage.Pdf.Tests/CubicEndpointTangentJoinTests.cs) embeds and hash-checks the original and revision-2 oracle, then uses the public raster API.

Qualifying references: PDFium 153.0.7999.0 / pypdfium2 5.13.0; PDF.js 6.5.438 build 0a4153349 / Canvas 1.1.1 / Node 24.22.3; native MuPDF 1.26.11 / PyMuPDF 1.26.6. Page 0, visible CropBox fallback to MediaBox, display/view, opaque white, 72/144 DPI, no annotations. Expected images are exact PDFium captures selected after all three engines pass the frozen interiors. Full-image equality is not claimed.

Product: 2 unique focused rows / 2 actual executions passed with zero wrong pixels. Five pinned analyzers ran with warnings as errors and zero diagnostics in the standalone compile. Loaded OneImage/OneImage.Pdf are 1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12; bundled OnePDF/Fonts are 1.18.0. Actual assembly, analyzer and reference hashes are in runtime-pins.json. This is not a current OnePDF fork-head semantic result or a baseline/candidate fix comparison.

The normal project build and full CI remain pending under the earlier build hold. They were not retried. Test-only draft; no production change, merge, or upstream-suite parity credit. Source-audit.json identifies the exact prior straight-join, circle and isolated-cubic assertions and their limits.

## Replay

Use a new temporary root. Copy this tools directory and the canonical original.pdf/oracle.json there. Restore the exact references; set PDFJS_ROOT to pdfjs-dist and run references.py followed by verify-captures.py. author.py regenerates revision 2; compare all frozen identities before accepting a replay. Do not substitute the rejected revision's oracle.

For the focused test, restore the verified product/analyzer DLLs and SDK from the recorded hashes. The response file records the actual compile paths; rebase both its test root and the previous SDK root. Compile with csc.dll /noconfig @focused-compile.rsp; discover with -list full/json -preEnumerateTheories; execute with -preEnumerateTheories -automated async. Existing project globs include the new test source when normal project builds are available.

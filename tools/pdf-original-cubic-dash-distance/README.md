# Cubic dash distance — original MIT PDF

ISO 32000-1:2008 §8.4.3.6 defines dash lengths/phase in user-space units along a path, including curves. §8.5.2.2 defines the cubic. This ordinary strictly monotone collinear cubic has x(t)=24t+24t²+72t³ and constant y; its geometric distance from the start is exactly x(t), regardless of nonuniform parameter t.

The middle row is `24 72 m 32 72 48 72 144 72 c S`; top is the corresponding straight stroke; bottom is independent filled rectangles. Width 12, butt caps, `[24 16] 8 d` produce on-distance intervals [0,16], [32,56], [72,96], [112,120]. The 35 frozen black/white regions avoid boundaries by at least 2 pt and include gap, exterior, side, and orientation guards. A uniform-t wrong-result model fails 448/1776 scored pixels at 72/144 DPI. No general curved-edge accuracy or upstream-suite parity claim.

## Inputs and execution

Canonical PDF, oracle, selected expected PNGs and provenance: [`tests/testdata/pdf-original-v2/08-Graphics/08.04-Graphics-state/08.04.03.06-Line-dash-pattern/cubic-dash-distance`](https://github.com/pepkaro/oneimage-csharp/tree/review/cubic-dash-distance/tests/testdata/pdf-original-v2/08-Graphics/08.04-Graphics-state/08.04.03.06-Line-dash-pattern/cubic-dash-distance).

Executable: [`CubicDashDistanceTests.cs`](https://github.com/pepkaro/oneimage-csharp/blob/review/cubic-dash-distance/tests/OneImage.Pdf.Tests/CubicDashDistanceTests.cs). It embeds and SHA-256 verifies the exact PDF/oracle; no runtime file dependency or new project/package reference. The existing SDK test project automatically includes the file. Normal project invocation when the build lane is available: `dotnet test tests/OneImage.Pdf.Tests --filter FullyQualifiedName~CubicDashDistanceTests`.

Fresh evidence: six pinned reference captures passed the unchanged literal oracle; two unique focused product rows executed once each and passed. One focused C# compilation used five pinned analyzers with warnings as errors and zero diagnostics. Logs, discovery IDs, actual loaded library hashes and per-frame grades are retained here. OneImage/OneImage.Pdf 1.11.1 at main eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 uses bundled OnePDF 1.18.0; this is a raster-path grade, not a separate current OnePDF-fork semantic result. Normal project/analyzer build and full CI remain pending; no production code changed.

Selected expected images use PDFium after PDFium/PDF.js/MuPDF agreed on all declared interiors. Cross-engine full-image equality is not asserted. The two recent ExtGState reference holds and all earlier held work are unchanged and excluded.

## Replay

Copy this tools directory and the canonical `original.pdf`/`oracle.json` into one isolated scratch directory. `python author.py` deterministically regenerates the original PDF and oracle; verify their frozen hashes before replacing any retained input. The C# source is authoritative for the executable assertion. For reference replay install only the exact `pdfjs-dist@6.5.438` and `@napi-rs/canvas@1.1.1` runtime with Node24.22.3 and use the recorded native versions/hashes. Set `PDFJS_ROOT` to that installation's `node_modules/pdfjs-dist`, then run `python references.py` followed by `python verify-captures.py`. The frozen manifest includes the test source, so place `CubicDashDistanceTests.cs` beside these files before scoring.

The historical focused compile response file contains the actual isolated execution paths. Rebase them to the new scratch root and restore the recorded exact SDK/product/analyzer inputs before using it; these binaries are excluded from Git. `grade-product.py` verifies exact loaded hashes, discovery, analyzer diagnostics, embedded bytes and RGBA frames. The private recovery packet retains the vetted runtime support; public receipts identify each pin. Do not interpret missing prerequisites as a pass.

Source audit links exact blobs and assertions: existing dash tests are straight/polyline and the inspected cubic tests are solid. PR #110's endpoint-tangent join is a distinct solid-stroke assertion. This bounded audit does not claim unseen historical work is absent.

Standards sources: [graphics state](https://hellowac.github.io/pdf-std-zh-cn/iso32000/c8/s4/), [cubic geometry](https://hellowac.github.io/pdf-std-zh-cn/iso32000/c8/s5/).

# Calculator-function branches painted by an axial shading

This original MIT PDF exercises ISO 32000-1:2008 §7.10.5/Table42 in a §8.7.4.5.3 Type2 axial shading. A bounded Type4 function stream uses only dup, lt, pop and nested ifelse. It consumes one input and returns one output in Domain/Range[0,1]. The result is black below t=1/4, white from1/4 to3/4, and black thereafter. A separate Type3 stitching shading with three constant Type2 functions and an independent flat-rectangle panel give the same bands.

The 672×128-point page has three224-point panels. Each paint region is(16,24)–(208,88); shading coordinates run from(16,24) to(208,24). The independent flat bands change at x64 and160. Twenty-one interior regions score only exact black/white, excluding transition and clip edges. They visit29,184/116,736 pixels per frame at72/144 DPI. Constant-black, constant-white and inverted-branch wrong models fail3,456/13,824,2,880/11,520 and6,336/25,344 visits respectively in the calculator panel alone.

## Scope and prior assertions

The exact source audit records OneImage stock Type0/2/3 shading-function tests and canonical metadata. OnePDF FunctionTests.IfAndIfElse already tests nested conditional evaluation semantically. This addition checks the page-rendering integration with an executable pixel oracle; it does not re-credit that parser obligation. Odd-length dash repetition was inspected and rejected as a duplicate of stock DashPattern. The title screen is metadata corroboration only. No exhaustive unavailable-history absence or upstream-suite parity is claimed.

## Actual validation

All six fresh reference captures pass every declared interior: PDFium153.0.7999.0/pypdfium2 5.13.0; native MuPDF1.26.11 through PyMuPDF1.26.6; PDF.js6.5.438/build0a4153349, Canvas1.1.1 and Node24.22.3. Two expected PNGs are selected from PDFium after agreement. Every capture's dimensions, settings and hash are preserved. This does not require whole-image equality.

Two unique focused product rows, two executions, pass at72/144 on shipping OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 with bundled OnePDF1.18. Actual loaded hashes are logged. One focused compile ran all five pinned analyzers with warnings as errors and zero diagnostics on SDK10.0.403/.NET10.0.14. Normal project build/full CI remains pending and was not retried. No current OnePDF1.22 semantic execution, production change or change to prior reference holds is included.

## Replay inputs

CalculatorShadingBranchTests.cs is a standalone normal-project test with embedded SHA-256-checked PDF/oracle bytes and public rendering APIs. Its two InlineData rows are72 and144. Author.py plus author-template.cs.txt reproduce the exact PDF/oracle/manifest/test in clean scratch storage; clean-source-replay.json verifies identity. The template is previously authored MIT harness source, not another registered test or fixture. Freeze all listed inputs before rendering, restore the pinned SDK/npm dependencies only where authorized, run references.py with PDFJS_ROOT pointing at pdfjs-dist, then verify-captures.py. Only on agreement run the focused compile/execution and grade-product.py. The response file and runtime receipts preserve actual execution paths; rebase machine paths when replaying. Product/analyzer binaries and raw RGBA are retained in the separate durable replay packet, not committed here.

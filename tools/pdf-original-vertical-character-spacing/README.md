# Signed character spacing in vertical writing

Original MIT rendering assertion for ISO 32000-1:2008 §9.3.2 and §9.4.4. At normal horizontal scaling, character spacing is added to the vertical glyph displacement in unscaled text-space units. The original font's displacement is -1000/1000 × 40 = -40 points. Tc +6 therefore advances -34 points; Tc -6 advances -46 points. Positive spacing reduces the ordinary downward gap; negative spacing expands it.

The seven panels compare both signed subjects with separate explicit Identity-H positions, independently filled black rectangles, and a Tc 0 vertical control. Each subject uses a single Tj containing three two-byte CID1 codes. Tz is 100, Tw is 0, and there are no TJ numbers. The glyph's known position-vector shift is (-12,-32), so a starting text origin (72,144) paints at x60 and y112. Subsequent painted y origins are 78/44 for +6 and 66/20 for -6; the zero control uses 72/32. Each glyph paints an 8×12-point original rectangle. These literal positions were chosen independently of the vertical text interpreter.

All 138 black/white regions lie at least two points clear of glyph outlines. They score 36,240/144,960 exact RGBA pixel visits per frame at 72/144 DPI, with zero tolerance and no edge or antialias-only scoring. Before capture, analytic models proved that ignoring Tc, reversing its sign, applying it on x, or multiplying it by font size fail 80/320, 80/320, 96/384 and 64/256 subject-region visits respectively. wrong-model-evidence.json compares these predictions with the actual captured interiors without rerendering or changing the oracle.

## Original font and prior assertions

The exact 840-byte MIT font from draft122 is retained, SHA-256 3b84fed754260e6ff2febebca17848ca39adc2840675cef8525e3a7f7b0ee3eb. All outlines, metrics and names were authored originally; no borrowed font is used. Its bytes and original provenance were checked against the complete durable recovery manifest. The outline was inspected read-only, not regenerated or repaired. font-author.py preserves the earlier authoring source for provenance; do not run it as the current case generator. Current author.py consumes the exact retained font and needs no font-author execution.

Exact draft122 author source uses zero Tc while testing DW2/W2 metrics. Draft123 uses zero Tc and signed numeric TJ at Tz100. Stock character-spacing tests are horizontal; the OnePDF baseline vertical test has no Tc. Source hashes, pins and exact assertion distinctions are in source-audit.json and audited-source-hashes.json. Source-checkpoint.md preserves the earlier disconnected, source-only checkpoint as historical context; the measured receipts in this packet supersede its pending execution status. This is a scoped inspected-source distinction, not an exhaustive unavailable-history absence claim.

The earlier nondefault-Tz vertical reference hold remains unchanged: this fixture uses only Tz100 and cannot resolve that horizontal-placement disagreement. The odd-length ASCIIHex hold is untouched. Existing font metrics, font generation, signed TJ, horizontal spacing, extraction and reading-order assertions receive no duplicate credit.

## Actual validation

All six fresh reference captures pass every frozen region at 72/144 DPI: PDFium 153.0.7999.0/pypdfium2 5.13.0; native MuPDF 1.26.11/PyMuPDF 1.26.6; PDF.js 6.5.438/build 0a4153349, Canvas 1.1.1 and Node 24.22.3. The two selected expected PNGs are PDFium captures only after all three pass the same independent oracle. Settings, output dimensions and hashes for all captures are retained. Whole-image byte equality is not asserted.

Two unique focused product rows/two actual executions pass on shipping OneImage/OneImage.Pdf 1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 with bundled OnePDF 1.18. Actual loaded assembly hashes are recorded. One focused compile ran all five pinned analyzers with warnings as errors and zero diagnostics on SDK 10.0.403/.NET 10.0.14. Normal project build/full CI remains pending and was not retried. No production change, current OnePDF 1.22 semantic grade, merge/release or upstream-suite parity claim.

## Replay

VerticalCharacterSpacingTests.cs is standalone and embeds SHA-256-checked original PDF/oracle bytes. Clean replay of author.py, the prior MIT harness template, and the exact original-font.ttf reproduces PDF, oracle, manifest and test byte-for-byte. The template is not another registered test. Verify all 15 frozen inputs, restore SDK/npm pins only in authorized scratch storage, set PDFJS_ROOT, and run references.py then verify-captures.py. Only after agreement run focused compilation/execution and grade-product.py. Response/runtime files retain actual machine paths and require rebasing on a different runner. The durable recovery archive also includes product/analyzer binaries and raw RGBA, intentionally excluded from GitHub.

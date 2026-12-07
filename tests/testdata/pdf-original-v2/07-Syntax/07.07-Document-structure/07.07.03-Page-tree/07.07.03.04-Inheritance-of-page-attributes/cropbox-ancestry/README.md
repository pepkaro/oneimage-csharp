# CropBox ancestry and sibling isolation

Original MIT use case for ISO 32000 §§7.7.3.3–7.7.3.4 and 14.11.2.1. Four pages exercise root inheritance before a subtree, a nearer ancestor override, an explicit leaf override, and a later root sibling. The boxes deliberately do not nest: the nearer CropBox replaces the inherited value rather than intersecting all ancestor CropBoxes. A separately authored normalized flat-control PDF and frozen interior/exterior probes distinguish wrong origin, omitted paint, root-only selection, cumulative clipping and leaked leaf state.

`original.pdf` and `flat-control.pdf` are byte-identical to the qualified originals. The 16 selected expected PNGs use PDFium: four pages × two DPIs × two PDFs. The complete recovery archive preserves all 48 captures from PDFium 153.0.7999.0, PDF.js 6.5.438 build 0a4153349 / Canvas 1.1.1 and native MuPDF 1.26.11. All dimensions and frozen interiors passed (23,640 visits, zero wrong). This is interior agreement, not full-image equality.

The unchanged executable source is `tests/OneImage.Pdf.Tests/CropBoxAncestryTests.cs`. It embeds and hash-checks the same PDF/oracle bytes, runs eight page/DPI raster rows against subject and flat controls, and one OnePDF nearest-box metadata row. It does not compare PNG edges. Nine rows pass in each of baseline, mask candidate and clean replay (27 executions, nine distinct rows). OnePDF is the bridge's exact 1.18.0 package; no new OnePDF 1.22 validation is implied.

This draft starts from main eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and has no product change or dependency on the mask fix. The test already passed the exact main baseline in the execution-only path. The normal project/analyzer build failed separately after restore with exit 1 and no compiler diagnostics. Full normal CI remains pending; this publication is not another test execution, new fixture qualification, upstream parity or canonical-count credit.

See `provenance.json`, `oracle.json`, `oracle-model-checks.json` and `evidence/`. The immutable recovery archive is 457,051 bytes, SHA-256 eb5179d9525ddc5092fe6e7d5236fb3d56da029d8b17c9761bc68c013de2d339.

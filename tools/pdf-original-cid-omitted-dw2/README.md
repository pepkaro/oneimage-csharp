# Omitted default CID vertical metrics

This independently authored MIT fixture checks ISO32000-1:2008 §9.7.4.3 and Table117. If DW2 is omitted, the default is [880 -1000]. If W2 is omitted, it uses those defaults for every glyph. The horizontal component of the position vector is half the per-CID horizontal width.

At font size50, CID widths600 and800 give horizontal offsets15 and20, vertical offset44 and a50-point downward advance. From the initial vertical origin(72,218), the three horizontal glyph origins are (57,174),(52,124),(57,74). The square and upright outlines occupy independent rectangles at those locations. The four panels use omitted DW2/W2, explicit default DW2, explicitly positioned Identity-H glyphs, and independently filled flat paths. All86 exact black/white interior and paper guards are checked analytically at72/144 DPI before capture. Five frozen wrong models detect vy800, advance800, zero-vx, global-DW/2 and horizontal-width advance substitution.

The owned unhinted geometric TrueType font contains ordinary closed clockwise contours and all mandatory tables, including cmap. All CID widths, including unused .notdef, match its hmtx advances. No borrowed font, image or PDF is used. This font receives no new outline-decoder or design-feature coverage credit.

Exact-source auditing distinguishes #122's explicit DW2[800 -1000] and W2 override, the same explicit800 value in #123/#129/#130, and OnePDF's explicit900 test dictionaries. The existing CompositeFont source already initializes880/-1000; this is a regression for that contract, not a missing-implementation claim. General vertical layout, W2 override, TJ/Tc/rise and width arithmetic retain their existing credit. No exact pinned upstream visual mapping was verified and no upstream asset was retrieved.

The generator reproduces the original, font, literal oracle and self-contained two-DPI test. Pinned PDFium, PDF.js and native MuPDF captures are scored independently; selected expected PNGs are PDFium outputs. Loaded versions/hashes, settings, captured images and measurements accompany the receipts. Agreement is limited to declared interiors, not whole-image equality.

Focused product compilation uses the controlled recorded source cohort with five pinned analyzers and warnings as errors. Focused execution is separate from the normal-project/full-CI status, which remains unverified because the earlier project build failure is unresolved. No production change, merge, release or upstream-suite parity is claimed.

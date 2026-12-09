# Marked-content line-width persistence

Original MIT raster integration for ISO32000-1:2008 §14.6.1/Table320 with §8.4.2 and Table57. EMC ends marked content and does not pop graphics state. A12-unit width set inside Artifact BMC/EMC therefore reaches a following stroke; a q/Q control restores width4.

The subject, unmarked strokes, q/Q scope and two independent flat controls give five panels. The801-byte PDF1.7 has one640×160 page, empty resources and70 disjoint inset guards. No fonts, images, optional content, annotations, private or borrowed assets.

Six pinned reference views passed748,320 guarded visits with zero wrong. Twelve model comparisons fail by frozen expected counts. Two focused OneImage rows passed249,440 product visits with zero wrong. Standalone compilation used SDK10.0.403/runtime10.0.14, five analyzers and warnings as errors, zero diagnostics. Normal project build and full CI remain unverified. OneImage/OneImage.Pdf1.11.1 use OnePDF/Fonts1.18; no separate1.22 result is claimed.

References: PDFium153.0.7999.0/pypdfium2 5.13.0; nativeMuPDF1.26.11/PyMuPDF1.26.6; PDF.js6.5.438 build0a4153349/Canvas1.1.1/Node24.22.3. CropBox, opaque white, annotations off. Agreement covers declared interiors and dimensions, not all edges or encoded PNG equality. Exact identities/settings/hashes are retained.

Prior parser balancing/properties, q/Q straddling, optional-content state and ActualText glyph painting are existing coverage. Only the line-width raster boundary is added; no new parser, general q/Q, ActualText, upstream row or suite credit is claimed. Immutable preflight manifest/header are authoring records; qualification-summary.json gives actual results.

Replay node author.mjs, node self-test.mjs and python strict-structure.py. Verify exact loaded pins, then references.py with PDFJS_ROOT, verify-captures.py and verify-wrong-models.py. Run MarkedContentLineWidthPersistenceTests; grade saved product RGBA with verify-product-captures.py. The clause folder includes verify-assets.py for selected images.

Tests only; no production change, merge or release.

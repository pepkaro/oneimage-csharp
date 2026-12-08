# Word spacing in rotated horizontal text

Original MIT PDF1.7 and focused regression for ISO32000-1:2008 §9.3.3 and §9.4.4, with §9.6.5/Table112 controls. Tw belongs to horizontal text-space displacement before Tm maps it into user space. Tf32, widthsA500/space250, FontMatrix.001, Tc0 and Tw8 place the second A of(A A)32text-space points after the first. Tm[0 1 -1 0 64 16] therefore gives origins(64,16) and(64,48). ZeroTw gives(64,40). This remains horizontal WMode0 text despite the rotated page-space baseline.

Four panels show subject, identical zeroTw string, explicitly positioned rotated glyphs and independent flat rotated-L rectangles. The original Type3 letter and blank-space programs have accurate glyph/font bounds, matching d1/Widths, complete Encoding/Resources and indirect Widths. No external font or extraction contract. Basic code32 eligibility, glyph design and zeroTw are controls, not extra cases.

All181frozen opaque black/white regions and dimensions pass in six successful captures: PDFium153.0.7999.0/pypdfium2 5.13.0, MuPDF1.26.11/PyMuPDF1.26.6, PDF.js6.5.438/build0a4153349 with Node24.22.3/Canvas1.1.1, at72/144DPI. White background, visible CropBox, annotations off, display intent. Expected PNGs are the two PDFium captures selected after agreement. This is interior agreement, not identical PNG bytes or antialiased-edge parity. Dimensions512×112/1024×224;9732/38928scored pixel visits per view; minimum finite-outline clearance1.25points.

Two unique xUnit rows were discovered and each executed once, both passing. One focused compilation used five pinned analyzers with warnings as errors and zero diagnostics. Actual loaded OneImage/OneImage.Pdf1.11.1 commit eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and OnePDF/Fonts1.18.0 commit7dfb0e36ef830358c9d854328564e4e7cdd4a924. Inspected OnePDF1.22 source is distinct from the executed dependency. Normal project build and full CI remain pending.

Applying word spacing along pagex instead predicts origin(72,40) and fails32/128interior pixels at72/144DPI. OmittingTw, reversing its sign or applying it after every glyph also fails. Exact clean-source replay recreates PDF,oracle,C# without extra captures or product executions.

Exact source audit separates unrotated Tw/Tz/quote/invisible tests, rotated Tm withTw0 and rotated signed-leading assertions. No exact upstream scene mapping was established by the bounded official metadata search; this is an ISO-only original with no suite-parity claim.

## Files and replay

Fixture/provenance: `tests/testdata/pdf-original-v2/09-Text/09.03-Text-state-parameters-and-operators/09.03.03-Word-spacing/word-spacing-rotated-text`. Executable: `tests/OneImage.Pdf.Tests/RotatedWordSpacingTests.cs`. This directory retains the generator/template, exact source audit, analytic controls, all six captures and pinned receipts.

For source replay copy author.py and author-template.cs.txt to an empty directory and run Python author.py. For reference replay colocate original.pdf,oracle.json and generated C# beside these tools, install exact versions from pdfjs-package-lock.json/runtime-public-pins.json, and set PDFJS_ROOT to the installed pdfjs-dist package directory. Run references.py and verify-captures.py with all13frozen files colocated. The C# test embeds hash-checked input/oracle bytes and uses the repository test project. grade-product.py additionally expects locally configured runtime-pins.json and focused runner logs; it is a grader, not an installer.

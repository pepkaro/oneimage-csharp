# Text fill, stroke and glyph-interior clipping

Original MIT PDF1.7 and focused regression for ISO32000-1:2008 §9.3.6/Table106 mode6, with §8.5.3–8.5.4 controls. Mode6 fills then strokes the ordinary glyph; at ET its interior intersects the prior clip after painting. A later partial green repaint therefore leaves both a blue fill witness and exterior red stroke.

Four panels show Tr6, Tr2 followed by an explicit glyph path clip, independent flat layers, and valid Tr2 without clipping. An owned unhinted TrueType rectangle is reused exactly from draft159 (font SHA-256 f24cf6e412c758e3b3a3aba281c91b127d8fbcaf14b66601e7b4b1f9c8c32148); it is not another font-design case. The complete deterministic font author and font-table readback are included. No system or third-party font data.

Glyph box[48,32,24,32], line width8 and ordinary miter join give outer stroke box[44,28,32,40] and blue core[52,36,16,24]. Later green paint[32,20,28,60] is clipped to[48,32,12,32]. All93 frozen opaque literal RGB regions and dimensions pass in six captures at72/144DPI: PDFium153.0.7999.0/pypdfium2 5.13.0, MuPDF1.26.11/PyMuPDF1.26.6, PDF.js6.5.438/build0a4153349 with Node24.22.3/Canvas1.1.1. White background, visible CropBox, annotations off, display intent. Expected PNGs are the two PDFium captures selected after agreement. This is interior agreement, not identical PNG bytes or edge parity. Dimensions640×112/1280×224;9840/39360 scored pixel visits per view, at least1.25point boundary clearance.

Two unique xUnit rows were discovered and each executed once, both passing. One focused compilation used five pinned analyzers with warnings as errors and zero diagnostics. Actual loaded OneImage/OneImage.Pdf1.11.1 commit eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and OnePDF/Fonts1.18.0 commit7dfb0e36ef830358c9d854328564e4e7cdd4a924. Inspected OnePDF1.22 source is distinct from the executed dependency. Normal project build and full CI remain pending.

Five independently specified wrong models fail actual capture probes at72/144DPI: omit fill48/192; omit stroke112/448; omit clip124/496; use expanded stroke as clip44/176; clip before stroke72/288. Exact clean-source replay reproduces the PDF, oracle, C# test and original font/proof without extra captures or product executions.

Nine exact source files distinguish Tr5 stroke-only, Tr7 clip-only/onset/separate-object clips and Tr1 state restoration from this retained fill/stroke partial-repaint assertion. No exact upstream scene mapping was established: the related official PDF.js metadata concerns an SVG route, whereas these adapters use Canvas. This is an ISO-only original with no upstream-suite parity claim.

## Files and replay

Fixture/provenance: tests/testdata/pdf-original-v2/09-Text/09.03-Text-state-parameters-and-operators/09.03.06-Text-rendering-mode/text-fill-stroke-clip. Executable: tests/OneImage.Pdf.Tests/FillStrokeTextClipTests.cs. This tools directory retains the complete original generator, font author, exact source audit, analytic controls, six captures and pinned receipts.

For source replay copy author.py, author-template.cs.txt and font-author.py into an empty directory. Use fonttools4.61.1, run font-author.py, then author.py. For reference replay colocate original.pdf, oracle.json, the generated C# and all16 unchanged frozen files beside these tools. Use the exact versions in pdfjs-package-lock.json/runtime-public-pins.json and set PDFJS_ROOT to the installed pdfjs-dist package directory; run references.py then verify-captures.py. The C# embeds hash-checked input/oracle bytes and uses the repository test project. grade-product.py additionally expects locally configured runtime-pins.json and focused runner logs; it is a grader, not an installer.

# Form-local Font resource names

Original MIT PDF1.7 and focused regression for ISO32000-1:2008 §7.8.3/Table33 Font, §8.10.2/Table95 Resources, §9.3.1 and §9.6.5. Two independent Forms use identical content bytes and complete local dictionaries, binding the same /Glyph name to different original Type3 font objects. A→B→A invocation followed by explicit page /Glyph selection must paint A-B-A-C. Every font selection uses Tf explicitly; caller-font restoration is not the subject. No internal cache implementation or call-count claim.

Three font dictionaries share encoding code65 and1000unit widths, but own different rectangle CharProcs. Accurate glyph/font bounds, complete resources, indirect Widths and matching d1 metrics. No external fonts, images, annotations or optional content. Unique page font aliases selecting the identical fonts and independently filled flat glyph paths are controls.

Six captures from PDFium153.0.7999.0/pypdfium2 5.13.0, MuPDF1.26.11/PyMuPDF1.26.6, and PDF.js6.5.438/build0a4153349 with Node24.22.3/Canvas1.1.1 agree on all137frozen literal opaque regions and dimensions at72/144DPI. White background, visible CropBox, annotations off, display intent. The two expected PNGs are PDFium captures selected after agreement. This is interior agreement, not identical PNG bytes or antialiased-edge parity. Dimensions1152×96/2304×192;5412/21648scored pixel visits; minimum finite-outline clearance1.25points.

Two unique focused xUnit rows were discovered and each executed once, both passing. One focused compile used five pinned analyzers with warnings as errors and zero diagnostics. Loaded OneImage/OneImage.Pdf1.11.1 commit eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and OnePDF/Fonts1.18.0 commit7dfb0e36ef830358c9d854328564e4e7cdd4a924. Inspected OnePDF1.22 source is distinct from the executed dependency. Normal project build and full CI remain pending.

Using the page font for all subject invocations fails76/304interior pixels at72/144DPI. Reusing the first font, reusing the second Form font for the third invocation, or using the page font for only the second Form also fails. Models are observable alternatives, not attribution to implementation internals. Clean-source replay recreates the exact PDF, oracle and C# without extra captures or test execution.

Source audit distinguishes canonical XObject-name scope, earlier Form font restoration with distinct /FA and /Inner aliases, and Type3 absent-resource image fallback. Only Font-category name selection across independent Form/page dictionaries is new. No exact upstream scene mapping or suite-parity claim.

## Files and replay

Fixture, oracle and selected images: `tests/testdata/pdf-original-v2/07-Syntax/07.08-Content-streams-and-resources/07.08.03-Resource-dictionaries/form-font-resource-scope`. Executable: `tests/OneImage.Pdf.Tests/FormFontResourceScopeTests.cs`. This directory retains the generator/template, source audit, analytic controls, all six captures and pinned receipts.

For source replay copy author.py and author-template.cs.txt to an empty directory, then run Python author.py. For reference replay colocate original.pdf,oracle.json and generated C# beside these tools; install the exact versions in pdfjs-package-lock.json/runtime-public-pins.json and set PDFJS_ROOT to the installed pdfjs-dist package directory. Run references.py and verify-captures.py with all13frozen files colocated. The self-contained C# test embeds hash-checked input/oracle bytes and uses the repository test project. grade-product.py additionally needs locally configured runtime-pins.json and focused runner logs; it is a grader, not an installer.

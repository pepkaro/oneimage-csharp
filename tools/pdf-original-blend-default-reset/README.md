# Omitted blend mode versus explicit Normal reset

Original MIT PDF for ISO 32000-1:2008 section 8.4.5. A graphics-state parameter dictionary updates only the parameters it names; previous values persist until explicitly overridden. After Screen is active, an update containing only ca1 leaves Screen active. An update explicitly naming BM Normal resets that parameter even though Normal is its initial value. Section 11.3.5/Table136 independently determines the endpoints: opaque black over white is white under Screen and black under Normal.

The six cells compare Screen then ca1-only, Screen then explicit Normal, direct Screen, direct Normal, flat white and flat black. Every cell has opaque endpoint paint, independent exterior guards, and q/Q isolation. No unknown mode names, aliases, groups, masks, patterns or fractional colors are used. Thirty-five regions score11,488/45,952 exact RGBA pixel visits at72/144 DPI. Interiors and gaps are away from boundaries; no antialiasing edge score. Missing BM incorrectly resetting, explicit Normal incorrectly ignored, and all blend updates ignored fail768/3072,768/3072 and1536/6144 target visits respectively. These model calculations are independent predictions, not modified malformed fixtures.

## Prior assertions

Exact stock TransparencyTests.GsKeepsUnnamedParameters and draft95 cover sparse alpha, not a nondefault blend-mode update versus explicit default. Stock formulas select modes from fresh state. CompatibleIsNormal is already covered and was dropped as a new target. The proposed normal-annotation-appearance lead was an exact duplicate of draft107 and was also dropped without a new PDF or run. source-audit.json records exact pins, source/blob and embedded-PDF hashes where inspected, and the narrow remaining assertion. This is not an exhaustive absence claim about unavailable histories or upstream-suite equivalence.

## Actual validation

All six fresh reference captures pass every frozen interior: PDFium153.0.7999.0/pypdfium2 5.13.0, native MuPDF1.26.11/PyMuPDF1.26.6, and PDF.js6.5.438/build0a4153349 with Canvas1.1.1/Node24.22.3, each at72 and144 DPI. Selected expected PNGs are PDFium outputs after all three pass the same literal oracle. Dimensions, settings and actual output hashes are retained. Whole-image byte equality is not claimed.

Two unique focused product rows and two actual executions pass using OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and its bundled OnePDF1.18. Loaded library hashes are recorded. The focused compile used all five pinned analyzers with warnings as errors and zero diagnostics on SDK10.0.403/.NET10.0.14. One discovery invocation used an invalid list option and executed no test rows; its separate log is retained. Corrected full/json discovery found exactly two rows. The normal project build/full CI remains pending and was not rerun. No current OnePDF1.22 semantic or Skylark grade, production change, merge or release. Existing reference holds are untouched.

## Replay

BlendModeDefaultResetTests.cs is standalone and embeds hash-checked PDF/oracle bytes. Clean source replay of author.py plus the original MIT harness template exactly reproduces all four generated outputs. The template is not a second registered test. Verify all ten frozen inputs, restore the recorded SDK/npm pins in authorized scratch storage, set PDFJS_ROOT and run references.py then verify-captures.py. Only after agreement compile/run the focused test and grade-product.py. Response files record the actual machine paths and require rebasing on another authorized runner. The Library recovery packet additionally retains product/analyzer binaries and raw RGBA, which are intentionally excluded from GitHub.

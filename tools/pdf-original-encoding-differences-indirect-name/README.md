# Indirect glyph name in Encoding Differences

One original MIT regression for ISO32000-1:2008 9.6.6.1/Table114,9.6.6.3 and7.3.10. The Type3 subject Differences[65 9 0 R /I] resolves object9=/L and must paint the same L as direct[65 /L /I]. Independent flat L/I and valid B/I glyph controls distinguish skipping the name reference without incrementing the code index. Glyph metrics, complete resources and shape-only d1 programs are ordinary and finite. No external fonts, font repair or invalid entry types.

Original/expected images: [clause folder](../../tests/testdata/pdf-original-v2/09-Text/09.06-Font-types/09.06.06-Character-encoding/09.06.06.01-General/encoding-differences-indirect-name). Executable: [EncodingDifferencesIndirectNameTests](../../tests/OneImage.Pdf.Tests/EncodingDifferencesIndirectNameTests.cs). The original PDF, oracle and C# retain their exact frozen identities.

Validation:
- Six fresh captures at72/144DPI pass all34 exact opaque regions and dimensions: PDFium153.0.7999.0/pypdfium2 5.13.0, native MuPDF1.26.11/PyMuPDF1.26.6, PDF.js6.5.438/build0a4153349 with Canvas1.1.1/Node24.22.3. Total28,800 pixel visits. The two selected expected PNGs are unchanged PDFium outputs.
- Both frozen models fail all12 captured comparisons: wrong I selection128/512 subject visits and omitted glyph160/640 at72/144DPI. No extra model renders.
- Two unique focused xUnit DPI rows executed once each and passed, independently confirmed against saved outputs over9,600 visits. Loaded OneImage/OneImage.Pdf1.11.1 and bundled OnePDF/Fonts1.18 identities were verified. This is not a standalone current-OnePDF extraction result.
- Clean Node replay matched all five authored outputs; strict parsing verified the terminal name, code range, streams and metrics. Five analyzers and warnings as errors produced zero compiler/analyzer diagnostics. Normal project build/full CI was not run.

Narrow correspondence: [PDF.js maintainer4c2ad3bc](https://github.com/mozilla/pdf.js/commit/4c2ad3bc7b5ca872ea256d43d3224ff00c94c0e8), canonical row175 franz at45a902c03843b5300dc799d535ad8f4fcdac0b30. Upstream uses Type1; this original covers only shared name-element indirection via Type3. No Type1 program, full scene/row, whole-raster or suite-parity claim. General references, existing encoding semantics and glyph construction receive no duplicate credit.

Reproduce in isolated scratch storage with runtime-pins.json: node author.mjs to a clean output; python strict-structure.py; PDFJS_ROOT pointing to isolated pinned pdfjs-dist python references.py; python verify-captures.py and python verify-wrong-models.py. The public verifier changes only its metadata manifest filename to a sanitized frozen-input subset; pixel predicates are unchanged. Prepared-stage manifest/model labels remain authoring provenance; measured results are separate receipts. Tests-only addition, no production change or merge.

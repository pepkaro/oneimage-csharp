# Shared Type3 image across pages

One original MIT rendering regression for ISO32000-1:2008 9.6.5/Table112/Table113. One colored Type3 font owns an opaque original3x2RGB image. Both pages use the same font; each engine and the product keep a single open document while painting page0 thenpage1. Direct image and independent flat cells, magenta underpaint, exterior white and distinct page placement/markers are controls.

The original PDF, frozen oracle and executable C# are unchanged from their pre-capture identities. The fixture folder is [type3-shared-image-resource](../../tests/testdata/pdf-original-v2/09-Text/09.06-Font-types/09.06.05-Type-3-fonts/type3-shared-image-resource). The registered test is [Type3SharedImageResourceTests](../../tests/OneImage.Pdf.Tests/Type3SharedImageResourceTests.cs).

Validation for this case:
- Twelve reference page captures in six sessions: PDFium153.0.7999.0/pypdfium2 5.13.0; MuPDF1.26.11/PyMuPDF1.26.6; PDF.js6.5.438/build0a4153349 with Canvas1.1.1/Node24.22.3. Both pages at72/144DPI pass all29 literal regions per page, totaling33,720 pixel visits. The four selected expected PNGs are byte-identical PDFium outputs.
- The omitted second-page font-image model fails216/864 pixels in all six relevant captures. Reversed image rows fail the corresponding guards in all twelve captures. First-page-content reuse has analytic proof only. No extra renders for model checks.
- Two unique xUnit DPI rows executed once each and passed, producing four separately graded page outputs and11,240 pixel visits. Loaded OneImage/OneImage.Pdf1.11.1 and bundled OnePDF/Fonts1.18 identities were verified.
- Focused CSC build used five analyzers and warnings as errors, with zero diagnostics. Clean Node author replay matched all five outputs. Strict pypdf parsing verified shared font7, CharProc8 and image9. Normal project build/full CI was not run.

Narrow upstream correspondence: [PDF.js maintainer change be604bd](https://github.com/mozilla/pdf.js/commit/be604bd195b18320bc8b73c0e3e2e47b75a444b5), canonical manifest row393 issue10717 at45a902c03843b5300dc799d535ad8f4fcdac0b30. The maintainer makes Type3 image resources document-available across pages. This does not reproduce its emoji scene or claim whole-row/suite parity. Draft140's one-page resource fallback, vector glyph and generic ordered-session pattern assertions receive no duplicate credit.

Reproduce with the pinned runtimes in runtime-pins.json: node author.mjs in a clean scratch output; python strict-structure.py; PDFJS_ROOT pointing to isolated pdfjs-dist python references.py; python verify-captures.py. The C# test uses only the normal product/xUnit references. Author-generated manifest/model files and C# preparation comments describe their frozen authoring stage; measured validation is recorded separately here.

Public-input-hashes.json is a sanitized reproducibility subset derived from frozen input identities. The public verifier only changes the metadata manifest filename; its literal pixel predicates are unchanged. No tolerance relaxation, whole-image/edge claim, standalone current-OnePDF semantic result, production change or merge.

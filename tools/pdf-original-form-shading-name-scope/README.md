# Form-local shading name selection

The page and two independent Form XObjects each bind /Sh0 in their own complete Shading resource dictionaries. The A, B, A, page sequence must paint left, right, left and middle black bands. Four independently authored flat rectangles provide the lower control row.

ISO 32000-1:2008 7.8.3/Table 33 gives content-stream-local resource scope; 8.7.4.2/Table 77 makes sh select from the current Shading dictionary; 8.10.2/Table 95 keeps independent Form resources local. This assertion covers that operator/category interaction. Existing XObject/ColorSpace/ExtGState scope, Form bounds and axial painting are controls, not newly credited general behavior. No upstream fixture or exact upstream correspondence is claimed.

## Fresh validation

All six captures passed 88 literal black/white regions and exact dimensions: PDFium 153.0.7999.0 (pypdfium2 5.13.0), PDF.js 6.5.438/build 0a4153349 with Canvas 1.1.1, and MuPDF 1.26.11 (PyMuPDF 1.26.6), at 72/144 DPI. Views use opaque white, CropBox and annotations off; dimensions are 448x160 and 896x320. There are 14,848/59,392 scored pixel visits per capture. Unscored edges and full-image equality are not acceptance claims.

Captured flat controls confirm all four wrong-binding models fail: page dictionary everywhere (1,344/5,376 subject pixels), first binding everywhere (1,216/4,864), B reused for third A (768/3,072), and the last Form binding used for the page (448/1,792). These are observable wrong-result models, not claims about implementation internals. Minimum probe clearance from the finite shading rectangles is 4.25 PDF points.

One focused compile with five pinned analyzers produced zero diagnostics. Exactly two unique DPI rows were discovered, started and passed with pinned OneImage 1.11.1/main eb47d5a and loaded OnePDF/Fonts 1.18. Clean generation reproduced the PDF, literal oracle and C# source byte-for-byte. Normal project build and full CI were not run and remain pending. Inspected OnePDF 1.22 source is not a current-fork runtime result.

The two expected PNGs are PDFium captures selected only after full three-engine agreement. The fixture and all new sources/captures are MIT. This is tests-only, with no product change, merge or release.

## Reproduce

In a new scratch directory, place original.pdf and oracle.json from the fixture folder, FormShadingNameScopeTests.cs from tests/OneImage.Pdf.Tests, and these tools. Run python author.py and python model-check.py and require the recorded identities.

Use exactly the public reference packages from pdfjs-package-lock.json and runtime-public-pins.json; set PDFJS_ROOT to the installed pdfjs-dist directory. Run python references.py and python verify-captures.py against the unchanged manifest, literal oracle and frozen input hashes.

The standalone xUnit source embeds and verifies the original PDF/oracle bytes and is included by the existing test-project glob. Run only FormShadingNameScopeTests at the two DPIs. ORIGINAL_PDF_CASE_CAPTURE_DIR optionally retains product RGBA. grade-product.py verifies focused discovery/execution/compile logs, capture bytes and a locally resolved runtime-pins.json matching runtime-public-pins.json. Verify assembly hashes and actual execution events.

capture-plan.json and model-proof.json retain pre-capture intent; execution-receipt.json and captured-wrong-model-evidence.json report measured results. Current README/source-audit metadata are excluded from the unmodified pre-capture input subset, as recorded in public-evidence-derivation.json.

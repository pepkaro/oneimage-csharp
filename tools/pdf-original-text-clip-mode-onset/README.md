# Text clipping mode onset — original MIT case

ISO32000-1:2008§9.3.6 permits selecting a clipping text mode inside a text object. Outlines begin accumulating at that selection. The subject first shows an ordinary rectangular glyph with Tr3, then selects Tr7 and shows the separately positioned glyph; ET commits only the later outline. It never returns to a nonclipping mode before ET.

Independent path-clip, flat-rectangle and visible-glyph controls isolate the expected geometry. A valid flat union is a negative control. This earns one onset integration assertion, not new invisible-text, font, positioning, same-mode union, successive-ET, extraction or suite-parity credit.

The exact prior assertions and source hashes are in source-audit.json. The original font is reused unchanged from the independently authored MIT draft159 font, with no new font-design credit. No system or external font is needed.

Six fresh reference captures passed all50 frozen exact opaque interiors at72/144DPI:22,080 and88,320 scored pixels per capture. Expected PNGs are selected PDFium captures after three-engine agreement. This does not assert equality outside the declared interiors. Negative models fail subject interiors in all six captures.

Two unique focused OneImage rows executed once each and passed. One focused compilation used five pinned analyzers with zero compiler/analyzer diagnostics. Nine clean authoring outputs reproduced byte-for-byte. Normal project CI was not run; existing build and reference holds are unchanged. Loaded product versions are OneImage1.11.1 at eb47d5a with shipping OnePDF/Fonts1.18. The separate OnePDF1.22 source audit is not a runtime claim.

## Reproduce references

Install the exact locked pdfjs-package.json/pdfjs-package-lock.json dependencies in an isolated directory, and use PDFium153.0.7999.0 with pypdfium2 5.13.0 and native MuPDF1.26.11 via PyMuPDF1.26.6. Node24.22.3 and Canvas1.1.1 are recorded. Match runtime-public-pins.json. Do not grade with different versions.

Run `python author.py` in this directory first; it regenerates original.pdf, oracle.json, the embedded C# source and model proofs with fontTools4.61.1. The generated behavioral inputs match the18-file public frozen-before-capture.json derivative. The original19-input private manifest is unchanged; public-evidence-derivation.json records metadata-only omission of unrelated preflight status. The public case-only source-audit.json is a later sanitized copy, not a changed oracle. Set PDFJS_ROOT to the exact pdfjs-dist package directory, run `python references.py`, then `python verify-captures.py`. The existing grade-product.py file is retained unchanged to satisfy the pre-capture freeze; grade-product-onset.py explicitly adapts only its source filename and case label for the recorded focused harness. That product verifier requires the recorded harness logs and product capture files; normal repository execution uses the standalone C# test instead.

## Repository test

The standalone tests/OneImage.Pdf.Tests/TextClipModeOnsetTests.cs embeds and SHA-verifies the exact PDF and oracle, needs no external font or fixture loader, and has theory rows72/144. A normal focused invocation is `dotnet test tests/OneImage.Pdf.Tests/OneImage.Pdf.Tests.csproj --filter FullyQualifiedName~TextClipModeOnsetTests`. This command is supplied for review; no full project build/CI pass is claimed here.

All new authored sources, font geometry and PDFs are MIT licensed. Production code is unchanged.

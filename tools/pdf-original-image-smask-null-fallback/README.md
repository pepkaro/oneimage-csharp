# Null image soft-mask fallback - original MIT case

ISO32000-1:2008 section7.3.7 treats a dictionary entry whose value is null as absent. The subject is an ordinary4x2 DeviceGray image with a valid1bit explicit Mask and SMask null. It must paint like the otherwise identical image with SMask omitted. This is an image-mask selection integration assertion, not new general null parsing or decoder coverage.

Controls show the same image with SMask omitted, the authored stencil directly, and independently enumerated flat black rectangles. All48 probes lie inside opaque black/white regions; no edge or cross-engine hue comparison is used. The dictionary/stream references, explicit mask, ASCIIHex samples and all7 xref offsets are ordinary and well formed. No private/upstream PDF, external font, malformed stream, unusual codec or stress case is involved.

## Verified results

author.py reproduced the original PDF, oracle and embedded C# hashes without edits (three byte-identical outputs). Six fresh captures from pinned PDFium153.0.7999.0, PDF.js6.5.438/build0a4153349 and native MuPDF1.26.11 agree on dimensions and all48 predeclared interiors at72/144DPI:17,408 and69,632 scored pixels per capture. Two expected PNGs are selected PDFium captures only after this agreement. Agreement is not a whole-image equality claim. Ignored-mask, all-transparent and inverted-mask models fail meaningful subject interiors in each actual capture.

Two unique focused OneImage theory rows executed once each and passed. One focused compile ran five pinned analyzers with zero compiler/analyzer diagnostics. The loaded product is OneImage1.11.1 at eb47d5a with shipping OnePDF/Fonts1.18; the inspected OnePDF1.22 source is not a runtime claim. Normal project build/full CI was not run; existing build and reference holds remain unchanged. execution-receipt.json separates those results.

## Original draft and public layout

capture-plan.json and README-authoring-draft.md retain the original pre-execution plan as phase evidence; their zero-run statements do not replace the fresh execution receipt. The original17-input capture freeze is unchanged privately. The public derivative retains16 original content hashes and aliases the original README path; operational status is removed from the separate case-only source audit and retention bookkeeping is omitted. PDF/oracle/test/probe hashes are unchanged. public-evidence-derivation.json records this metadata-only derivation.

## Reproduce

Use the exact engine/binding/Canvas/Node versions and hashes in runtime-public-pins.json. Restore the locked dependencies from pdfjs-package.json and pdfjs-package-lock.json in an isolated directory. Run `python author.py` first to regenerate original.pdf, oracle.json and NullImageSoftMaskFallbackTests.cs. Keep the supplied frozen audit/proof files beside them. Set PDFJS_ROOT to the pinned pdfjs-dist package directory, run `python references.py`, then `python verify-captures.py`.

The standalone `tests/OneImage.Pdf.Tests/NullImageSoftMaskFallbackTests.cs` embeds and SHA-verifies the exact PDF and oracle and needs no external fixture loader. Normal repository selection is `dotnet test tests/OneImage.Pdf.Tests/OneImage.Pdf.Tests.csproj --filter FullyQualifiedName~NullImageSoftMaskFallbackTests`. This command is supplied for review; only the recorded focused harness was run here. grade-product.py checks that harness's discovery, loaded assemblies and product captures when those are supplied.

All original fixture/source geometry and samples are MIT licensed. Production code is unchanged. No upstream mapping or suite-parity credit is promoted.

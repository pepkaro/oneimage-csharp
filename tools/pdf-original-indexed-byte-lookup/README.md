# Indexed lookup preserves binary prefix bytes

One original MIT PDF exercises ISO 32000-1:2008 §8.6.6.3 and §7.9.2.4. The complete 12-byte DeviceRGB palette begins FE FF 00, followed by blue, red and green entries. Those first two bytes are ordinary color components. The UTF-16 text-string convention does not apply to a binary lookup byte string.

A 4×2 Indexed image uses only valid indices 0..3. A separate uncompressed RGB image contains the explicitly expanded color samples, and a third panel consists of independently painted flat RGB rectangles. All are placed at integer magnification. Thirty-eight stable interior and exterior guards avoid image edges; no interpolation, decoding recovery, font or malformed-data obligation is involved.

The wrong model that drops the first two lookup bytes fails 2,048/8,192 scored pixels at 72/144 DPI. Reversing palette entries fails the same number. The literal model has zero mismatches. Colors are exact RGB8, including 254 in the first red component; no channel tolerance is used.

## Verification

Six fresh captures agreed on all 8,720/34,880 pixel visits: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438/build0a4153349 with Canvas1.1.1/Node24.22.3; native MuPDF1.26.11 through PyMuPDF1.26.6. The two selected expected PNGs are PDFium captures after three-engine agreement. Full-image equality is not claimed.

Two unique product data rows executed once each and passed against OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 with bundled OnePDF1.18.0. One focused compile used five pinned analyzers, warnings as errors, and produced zero compiler/analyzer diagnostics. Normal project build/full CI remain pending; no separate current OnePDF-fork semantic result.

An initial discovery call listed the theory without data pre-enumeration; no test executed. A subsequent unsupported reporter option was rejected before executing tests. Both logs are retained separately. The successful automated run contains exactly two test-starting and two test-passed events; case-finished events are not additional executions.

The exact-source audit compares stock IndexedImage, ImageSemanticsTests, and #108's raw/filtered DeviceGray lookup assertion. They do not contain a FE FF prefix. This is a bounded claim about inspected sources, not proof concerning inaccessible historical records or upstream parity. Existing reference holds are unchanged.

## Review and replay

- [Original, literal oracle and selected images](https://github.com/pepkaro/oneimage-csharp/tree/review/indexed-byte-lookup/tests/testdata/pdf-original-v2/08-Graphics/08.06-Color-spaces/08.06.06.03-Indexed/byte-lookup-prefix).
- [Standalone public-API regression](https://github.com/pepkaro/oneimage-csharp/blob/review/indexed-byte-lookup/tests/OneImage.Pdf.Tests/IndexedByteLookupTests.cs), with embedded fixture/oracle SHA-256 checks. Existing namespace and SDK inclusion; no helper or project dependency added.
- Normal lane when available: `dotnet test tests/OneImage.Pdf.Tests --filter FullyQualifiedName~IndexedByteLookupTests`.

For isolated replay put original.pdf, oracle.json and the standalone source beside this tools directory's scripts. author.py reproduces the authored bytes; verify hashes before replacing retained inputs. Set PDFJS_ROOT to the exact pinned pdfjs-dist installation, run references.py then verify-captures.py. Frozen input/source/scorer hashes are checked. runtime-pins.json retains actual verified shared reference paths.

The response file contains actual historical isolated paths. Rebase them to the supplied exact SDK, product and analyzer binaries. The private recovery packet retains the focused support; no SDK, native renderer or library binaries are published in Git. grade-product.py checks discovery, loaded hashes, embedded bytes and captured RGBA interiors. A missing pin is not a pass.

[Primary ISO source](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf), PDF pages95/164, printed87/156, SHA-256 9de0ca9e8570d6209e8bd48a355be8eb6ec376acfc3fc3ae97cd8730351417ff. The lookup has exactly m×(hival+1) bytes; no special text decoding is specified for it.

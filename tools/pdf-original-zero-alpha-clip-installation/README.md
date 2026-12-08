# Clip installation is independent of paint opacity

Original MIT fixture for ISO 32000-1:2008 §8.5.4, with §11.6.4.4 as supporting alpha semantics. `W n` installs the clip under CA=ca=0; a later opaque fill must still be clipped. General state is changed only before construction or after a terminating path operator.

Four panels distinguish the subject, ordinary opaque clip, omitted clip, and independently calculated flat intersection. The omitted-clip negative fails 2,432 subject pixels at 72 DPI and 9,728 at 144 DPI. Other frozen wrong models are also rejected. All 37 declared regions are opaque interiors away from boundaries.

`source-audit.json` identifies exact related stock/canonical/draft assertions and their narrower scope. No prior unseen history or upstream-suite parity claim is made. Basic clipping, zero-alpha endpoints, path consumption and q/Q restoration are not re-credited.

Six fresh reference captures pass all declared interiors: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438 build0a4153349/Canvas1.1.1; MuPDF1.26.11/PyMuPDF1.26.6. At 72/144 DPI dimensions are848×160/1696×320, white background, visible CropBox, display intent, annotation view (none present). Two selected expected PNGs are the actual PDFium captures. Full images are not asserted equal across engines.

Focused CSC compilation uses SDK10.0.403/.NET10.0.14 and five recorded analyzers with zero diagnostics. Two unique executable DPI rows pass against the exact loaded OneImage/OneImage.Pdf1.11.1 and bundled OnePDF1.18 pins, separately from six reference renders. Normal project/full CI remains pending.

Run `author.py` for deterministic original/source/oracle generation; run `references.py` with the pinned PDFJS_ROOT, then `verify-captures.py`. `focused-compile.rsp` and product receipts document the isolated focused route; absolute paths must be relocated on a new runner. SDK/dependency binaries are not checked into this packet. `tests/testdata/pdf-original-v2/08-Graphics/08.05-Path-construction-and-painting/08.05.04-Clipping-path-operators/zero-alpha-clip-installation` contains the canonical PDF/oracle/selected images; `tests/OneImage.Pdf.Tests/ZeroAlphaClipInstallationTests.cs` is the executable regression. No production changes or merge.

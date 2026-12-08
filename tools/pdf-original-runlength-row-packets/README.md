# RunLength packets crossing image rows

Original MIT rendering integration assertion for ISO 32000-1:2008 §7.4.5, with §8.9.3 sample placement. A 3×3 RGB image uses two repeat runs spanning row boundaries. Row-split RunLength, raw samples and independently filled cells provide controls. Both complete encoded streams produce exactly 27 bytes and terminate with EOD. This does not add credit for generic RunLength parsing, already asserted by OnePDF's baseline.

`source-audit.json`, `audited-source-hashes.json` and `prior-packet-audit.json` document the exact scope and prior comparison. The independent stitching-function candidate was dropped as already covered; it has no new fixture or execution credit. Earlier holds remain unchanged.

The original PDF, literal oracle, MIT license and two selected expected PNGs live under `../../tests/testdata/pdf-original-v2/07-Syntax/07.04-Filters/07.04.05-RunLengthDecode-filter/runlength-row-packets`. The standalone test is `../../tests/OneImage.Pdf.Tests/RunLengthRowPacketTests.cs`. It embeds exact PDF/oracle bytes and verifies their SHA-256 identities.

Copy author.py, author_support.py and author-template.cs.txt into an empty scratch directory, then run `python author.py`. `clean-source-replay.json` verifies all six generated files: PDF, oracle, manifest, test, packet proof and wrong-model proof. No SDK or font is required for generation.

For reference replay, also copy original.pdf, oracle.json, manifest.json, frozen-before-capture.json and the frozen audit/source/support inputs into that scratch directory. The three engines must match runtime-pins.json. Run `PDFJS_ROOT=/path/to/pdfjs-dist python references.py`, then `python verify-captures.py`. This packet retains all six measured captures and per-engine settings/hashes. Selected PNGs use PDFium; agreement concerns all frozen interiors, not whole-image equality.

The focused compile response and product-commands.json preserve the actual five-analyzer CSC path and two-row execution. Absolute runtime paths must be mapped to separately verified existing dependencies. Product/SDK binaries are not committed. Normal project/full CI is pending. One shipping OneImage raster path was tested with its bundled OnePDF, not independent OnePDF semantic APIs.

The pre-capture literal model matches every scored subject pixel; hypothetical row clipping and a repeat count one short disagree by 1024 pixels at 72 DPI and 4096 at 144 DPI in every actual reference capture. These are counterfactual controls, not malformed input PDFs.

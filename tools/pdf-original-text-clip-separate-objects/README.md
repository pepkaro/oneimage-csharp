# Successive text objects intersect glyph clips

An original MIT PDF tests ISO 32000-1:2008 §9.3.6, final clipping paragraph. Each ET intersects that text object's accumulated nonempty glyph outlines with the existing clip. Two separate text objects therefore leave only the glyph overlap paintable.

The ordinary embedded TrueType marker is an independently authored 600×800 rectangle in a 1000-unit em, shown at80 points. Glyph rectangles are [16,24,48,64] and [40,48,48,64]; the literal intersection is [40,48,24,40]. The exact original MIT font from draft159 is reused, with zero new font-design credit. There are no external fonts or upstream fixture assets.

Independent controls use two explicit path clips, a flat overlap rectangle and a valid union path. The union, first-only and replacement models fail720/2880,384/1536 and336/1344 subject pixels at72/144 DPI. No boundary pixels are scored.

All six pinned captures pass43 frozen regions:12,176 and48,704 pixel visits. Selected expected PNGs use PDFium. Agreement concerns declared interiors and dimensions; PNG bytes differ across engines. Settings are opaque white, visible CropBox and annotations off.

Two unique focused product rows ran once each and passed. One focused compilation enabled five pinned analyzers with warnings as errors and produced zero diagnostics. See execution-receipt.json and runtime-public-pins.json for versions and hashes. The renderer's shipping OnePDF1.18 dependency is distinguished from audited OnePDF1.22 source. Normal project build/full CI remain pending.

## Placement and replay

Canonical assets: tests/testdata/pdf-original-v2/09-Text/09.03-Text-state-parameters-and-operators/09.03.06-Text-rendering-mode/text-clip-separate-objects
Executable source: tests/OneImage.Pdf.Tests/SeparateTextObjectClipTests.cs

The test embeds the exact PDF/oracle with hashes and has no extra helper dependency. Normal project discovery includes the C# file; no registration or production change is required.

For author replay, run python author.py with author_support.py, author-template.cs.txt and config.json present. Nine outputs, including the original font and font proof, were independently reproduced exactly. Run author replay before the reference verifier so its local PDF, oracle and generated C# paths exist.

For reference replay, restore the exact package lock in an isolated directory, set PDFJS_ROOT to its node_modules/pdfjs-dist, run python references.py, then python verify-captures.py. Native renderer and JS hashes are recorded in runtime-public-pins.json. Frozen-before-capture.json validates the behavioral inputs. Reference renders and grading are recorded independently of focused product results.

Source-audit.json limits the new assertion to separate ET commits. Existing same-object accumulation, one-glyph clipping, generic path intersections, glyph shapes and text matrices are controls or prior coverage. No upstream parity, extraction, merge or full-CI claim.

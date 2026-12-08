# Open clip enclosure versus stroke closure

This original MIT fixture tests ISO 32000-1:2008 §8.5.4 with §8.5.3.2 and §8.5.3.3. An open three-sided rectangular path ends with W S. Its implicit left edge bounds the new clipping region, but S paints only the three constructed segments. A following red fill is confined by that new clip. The stroke itself uses the old page clip. A second panel explicitly closes the path with h W S; its exterior left stroke must be black. Two independent panels use only filled rectangles to model the final visible geometry.

The page is480×128 points. The path runs(24,24)→(96,24)→(96,88)→(24,88), with width12, butt caps, miter joins and limit10, translated120 points per panel. The oracle scores44 red, black and white interior rectangles away from stroke/clip boundaries. At72/144 DPI there are21,900/87,600 pixel visits per frame. No antialiased edge, fractional conversion or font expectations are used. Independently evaluated wrong models add a closing stroke (147/588 wrong visits), clip the stroke before painting (1,131/4,524), or ignore the new clip (4,422/17,688).

## Audit and measured results

source-audit.json pins exact accessible stock, canonical and recent tests. Stock ClipAppliesAfterThePaintingOperator uses closed re. Draft#116 tests B/b open fill/stroke, without W. Existing interpreter S/s assertions have no clipping. The narrow new assertion is that clipping's implicit enclosure does not mutate the open stroked contour; old-clip timing, butt caps and explicit closure are controls. This is not an exhaustive historical or upstream-suite equivalence claim.

Six fresh references pass every frozen interior: PDFium153.0.7999.0/pypdfium2 5.13.0; native MuPDF1.26.11/PyMuPDF1.26.6; PDF.js6.5.438/build0a4153349, Canvas1.1.1 and Node24.22.3. The two selected expected PNGs are PDFium captures, selected after all three agree on the declared interiors. Output hashes and exact settings are retained for all six. Full images need not be byte-identical across engines.

Two unique focused rows/two actual executions pass using shipping OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12, with bundled OnePDF1.18. Actual loaded hashes are in runtime-pins.json and the execution log. The focused compile used five pinned analyzers, warnings as errors and zero diagnostics on SDK10.0.403/.NET10.0.14. Normal project build/full CI remains pending; it was not retried. No separate current OnePDF semantic grade or production change is claimed.

## Replay

ClipImplicitClosureStrokeTests.cs is standalone in the normal test-project namespace and uses only public rendering APIs plus standard BCL/xUnit. It embeds and SHA-256 checks its exact PDF and oracle. Source-generator/analyzer and product dependencies for the focused path are listed in the response file and runtime receipt; machine paths record actual execution locations rather than portable installation locations.

For clean author replay, copy author.py and author-template.cs.txt to scratch, copy the latter to ImageComponentDecodeMatteCalibrationTests.cs, and run author.py. The template is independently authored MIT C# from the previously verified#119 recovery; it supplies the existing public API harness, not a new fixture identity or test to register. clean-source-replay.json records exact regenerated PDF/oracle/test hashes. Reference rendering uses PDFJS_ROOT pointing at the pinned pdfjs-dist package and references.py, followed by verify-captures.py. All frozen files must match first. Restore SDK and npm pins only where authorized. The portable recovery packet additionally retains product/analyzer binaries and raw captures; those bulk inputs are not committed here.

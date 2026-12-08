# Negative integer exponent in a Separation tint function

Original MIT PDF1.7, organized under ISO32000-1:2008 §7.10.3/Table40. A Type2 function with N=-1 and strictly positive Domain[.25,1] computes clip(-1+1/x,0,1). Tints .25,.5,1 produce white,white,black. Negative N is lawful because Domain excludes zero; each actual operand lies inside Domain and [0,1].

Three columns contain the reciprocal tint, independent constant white/black Separation transforms, and flat DeviceGray rectangles. Opposite-color underpaint detects omitted painting. Fifty exact RGB0/255 regions and exterior guards avoid antialiased edges; 13520/54080pixel visits at72/144DPI all passed. Wrong positive/zero exponents, C0-only output, missing paint, white fallback and direct tint each fail measured subject interiors. No shading operator or special All/None colorant is used.

Six fresh captures passed with PDFium153.0.7999.0/pypdfium2 5.13.0, PDF.js6.5.438 build0a4153349/Canvas1.1.1, and native MuPDF1.26.11 through PyMuPDF1.26.6. The two expected images are selected PDFium captures after three-engine agreement on the declared regions; unscored pixels are not a parity claim.

The standalone NegativeExponentTintTests has two unique rows, two actual executions and two passes at72/144DPI. Focused compilation used SDK10.0.403/runtime10.0.14 and five pinned analyzers with zero diagnostics. Product assemblies were OneImage1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and its loaded OnePDF/Fonts1.18 dependencies. Inspected OnePDF1.22 source is separate. Normal project build and full CI remain pending.

Only reciprocal Type2 tint painting is newly asserted. Existing negative-power helper arithmetic, positive/zero Type2 exponents, Range clipping, basic Separation and geometry remain controls. One fixture is not eight cases because it has six reference views and two product rows.

Replay author.py beside author-template.cs.txt to reproduce original.pdf, oracle.json and the standalone C# file with asserted hashes; model-check.py checks the independent analytic model. references.py and render-pdfjs.mjs consume manifest.json with PDFJS_ROOT pointing to the pinned pdfjs-dist installation. verify-captures.py requires the original frozen inputs and grades the literal oracle. grade-product.py consumes execution logs, captures and locally verified runtime-pins.json from the focused harness. Public runtime-public-pins.json records version/binary hashes. No binaries are redistributed. A clean source replay reproduced all three outputs without additional renders, compilation or product executions.

# Miter threshold under shear

ISO 32000-1:2008 section8.4.3.5 defines the miter-length/line-width ratio as 1/sin(phi/2), where phi is the angle between segments in user space. A right-angle L has ratio sqrt2. Limit2 therefore keeps a miter, while limit1.1 changes it to a bevel. All graphics-state operators precede construction of the path.

The fixture applies CTM[1,0,-2,1] to a positive-width48 open L. Its device-space interior angle is atan(.5), whose ratio is approximately4.3525. Incorrectly selecting from that device angle would bevel even at limit2. The complete user-space outline must be transformed instead. A direct bevel, M10 control and two independent filled polygons specify the geometry; every scored rectangle has a conservative2point constant-colour surround. All joins and cap endpoints are finite and nondegenerate.

One original879byte PDF1.7 has four objects and one exact-length stream, empty resources, no fonts/images/annotations/patterns, determinant1, balanced q/Q and only ordinary conforming operators. The author.py generates the original, frozen194-guard oracle and completed self-contained C# regression deterministically. Three counterfactual models distinguish device-angle selection, ignored low limit and omitted shear; they are independently generated pixel models, not extra PDF fixtures.

Six fresh reference captures agree on29,745 guarded visits at72/144DPI: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438 build0a4153349/Canvas1.1.1; native MuPDF1.26.11/PyMuPDF1.26.6. Visible CropBox, page0, display intent, opaque white, annotations off. Selected expected PNGs are the exact PDFium captures after agreement. Antialiased edges and whole-image parity are not scored.

Two unique focused OneImage rows pass9,915 independently rescored saved-RGBA visits; five pinned analyzers with warnings as errors report zero diagnostics. Product cohort is the recorded controlled main-base OneImage/bridge source build with bundled OnePDF/Fonts1.18.0. This is not a separate current-OnePDF-fork semantic result. Normal-project MSBuild/Microsoft.Testing.Platform/full CI remains unverified; the previously recorded normal-project limitation was not retried.

Exact overlap: stock StrokeTests.MiterLimit covers identity-CTM ratios around sqrt2, while NonUniformScaleWidensTheStroke uses isolated lines. The original v2 join generator uses identity CTM and M10. Draft171 covers sheared butt caps without joins;173 covers explicit LJ0 at M10;233 covers glyph join selection at M10. Only user-angle threshold selection under shear receives additional raster coverage. No new generic miter math, basic join, stroke-transform, font, decoder or verified upstream visual credit. An independent shading-function-array lead was skipped because stock FunctionArrayGivesOneComponentEach already asserts it.

All fixture and control geometry is original MIT. Tests and evidence only; no production/settings/CI changes, merge or release.

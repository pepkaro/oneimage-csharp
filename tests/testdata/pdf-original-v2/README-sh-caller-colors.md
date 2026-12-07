# Original direct-sh caller-color preservation

ISO 32000-1:2008 §8.7.4.2 Table77: direct shading uses its own colors and leaves caller fill/stroke colors unchanged.

- [Original PDF, oracle and two expected PNGs](08-Graphics/08.07-Patterns/08.07.04.02-Shading-operator/sh-caller-colors/).
- [Executable test](../../OneImage.Pdf.Tests/ShadingPreservesCallerColorsTests.cs): 72/144 DPI, 26 exact interior regions.
- [Pinned evidence, source audit, attempt accounting and replay](../../../tools/pdf-original-sh-caller-colors/README.md).

One original MIT PDF; six qualifying reference captures plus six retained ungraded preparation captures; two unique product rows and two actual passing executions. Five focused analyzers, zero diagnostics. Full CI pending. No upstream equivalence or opacity-pattern claim.

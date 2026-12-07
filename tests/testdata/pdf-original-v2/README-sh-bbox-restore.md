# Original temporary shading-BBox clip restoration

ISO 32000-1:2008 §8.7.4.3 Table78 BBox: later page painting retains the clip that preceded direct sh.

- [Original MIT PDF, oracle and selected expected PNGs](08-Graphics/08.07-Patterns/08.07.04.03-Shading-dictionaries/sh-bbox-restore/).
- [Executable test](../../OneImage.Pdf.Tests/ShadingBBoxClipRestoreTests.cs): 72/144 DPI, 30 exact interior regions.
- [Source audit, measured references/product and replay](../../../tools/pdf-original-sh-bbox-restore/README.md).

One PDF, six agreeing reference captures, two unique passing product rows/two executions. Five focused analyzers, zero diagnostics. Full CI pending. Earlier holds and upstream mappings remain separate.

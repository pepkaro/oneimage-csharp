# Original Decode-before-Matte test

ISO 32000-1:2008 §8.9.5.2 and §11.6.5.3: invert Matte preblending with decoded mask alpha.

[Original MIT PDF, oracle and PNGs](11-Transparency/11.06-Specifying-transparency/11.06.05.03-Soft-mask-images/matte-decode/) · [Executable](../../OneImage.Pdf.Tests/SoftMaskMatteDecodeTests.cs) · [Audit and measured evidence](../../../tools/pdf-original-smask-matte-decode/README.md).

One PDF, six agreeing reference captures, two unique passing product rows/two executions. Five focused analyzers, zero diagnostics. Full CI pending. Existing holds excluded; no upstream parity credit.

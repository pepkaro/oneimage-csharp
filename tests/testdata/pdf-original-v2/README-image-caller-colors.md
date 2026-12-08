# Original image/caller paint-color isolation

ISO 32000-1:2008 §8.9.3 with §8.6.8: image samples have their own color space; following caller fills/strokes keep their selected colors.

[Original MIT PDF, oracle and expected images](08-Graphics/08.09-Images/08.09.03-Image-samples/image-caller-colors/) · [Executable](../../OneImage.Pdf.Tests/ImagePreservesCallerColorsTests.cs) · [Audit and exact evidence](../../../tools/pdf-original-image-caller-colors/README.md).

One PDF, six agreeing reference captures, two unique passing product rows/two executions. Five focused analyzers, zero diagnostics. Full CI pending; reference holds excluded. No upstream parity claim.

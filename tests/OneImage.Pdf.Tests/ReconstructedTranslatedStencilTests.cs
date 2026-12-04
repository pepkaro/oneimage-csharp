// SPDX-License-Identifier: MIT
using System.Security.Cryptography;

namespace OneImage.Pdf.Tests;

// Reconstructed corroboration of the lost 899db5f stencil/pattern obligation.
// ISO 32000-1:2008 8.9.6.2 and 8.7.3.1; not recovered fixture bytes or new coverage.
// Mask rows are 01/10, image CTM [48 0 0 32 11 5], pattern Matrix [1 0 0 1 3 5].
// The right-hand panel is a flat vector control, translated by 80 = 5 pattern cells.
public class ReconstructedTranslatedStencilTests
{
    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void StencilUsesPageAnchoredTranslatedPattern(int dpi)
    {
        byte[] pdf = Convert.FromBase64String(
            "JVBERi0xLjcKJeLjz9MKJSBPcmlnaW5hbCBNSVQgdmVjdG9yL3N0ZW5jaWwgYXJ0d29yawoxIDAgb2JqCjw8IC9UeXBlIC9DYXRhbG9nIC9QYWdlcyAyIDAg" +
            "UiA+PgplbmRvYmoKMiAwIG9iago8PCAvVHlwZSAvUGFnZXMgL0tpZHMgWzMgMCBSXSAvQ291bnQgMSA+PgplbmRvYmoKMyAwIG9iago8PCAvVHlwZSAvUGFn" +
            "ZSAvUGFyZW50IDIgMCBSIC9NZWRpYUJveCBbMCAwIDE3NiA2NF0gL1Jlc291cmNlcyA8PCAvUGF0dGVybiA8PCAvUCA1IDAgUiA+PiAvWE9iamVjdCA8PCAv" +
            "SW0gNiAwIFIgPj4gPj4gL0NvbnRlbnRzIDQgMCBSID4+CmVuZG9iago0IDAgb2JqCjw8ICAvTGVuZ3RoIDI4NyA+PgpzdHJlYW0KMSAxIDAgcmcgMTEgNSA0" +
            "OCAzMiByZSBmIDkxIDUgNDggMzIgcmUgZgpxIC9QYXR0ZXJuIGNzIC9QIHNjbiA0OCAwIDAgMzIgMTEgNSBjbSAvSW0gRG8gUQoxIDAgMCByZyA5MSAyMSAy" +
            "NCA4IHJlIGYKMCAxIDAgcmcgOTEgMjkgOCA4IHJlIGYKMCAwIDEgcmcgOTkgMjkgOCA4IHJlIGYKMCAxIDAgcmcgMTA3IDI5IDggOCByZSBmCjEgMCAwIHJn" +
            "IDExNSA1IDI0IDggcmUgZgowIDAgMSByZyAxMTUgMTMgOCA4IHJlIGYKMCAxIDAgcmcgMTIzIDEzIDggOCByZSBmCjAgMCAxIHJnIDEzMSAxMyA4IDggcmUg" +
            "ZgoKZW5kc3RyZWFtCmVuZG9iago1IDAgb2JqCjw8IC9UeXBlIC9QYXR0ZXJuIC9QYXR0ZXJuVHlwZSAxIC9QYWludFR5cGUgMSAvVGlsaW5nVHlwZSAxIC9C" +
            "Qm94IFswIDAgMTYgMTZdIC9YU3RlcCAxNiAvWVN0ZXAgMTYgL01hdHJpeCBbMSAwIDAgMSAzIDVdIC9SZXNvdXJjZXMgPDwgPj4gL0xlbmd0aCA2NyA+Pgpz" +
            "dHJlYW0KMSAwIDAgcmcgMCAwIDE2IDggcmUgZiAwIDAgMSByZyAwIDggOCA4IHJlIGYgMCAxIDAgcmcgOCA4IDggOCByZSBmCgplbmRzdHJlYW0KZW5kb2Jq" +
            "CjYgMCBvYmoKPDwgL1R5cGUgL1hPYmplY3QgL1N1YnR5cGUgL0ltYWdlIC9XaWR0aCAyIC9IZWlnaHQgMiAvSW1hZ2VNYXNrIHRydWUgL0JpdHNQZXJDb21w" +
            "b25lbnQgMSAvRGVjb2RlIFswIDFdIC9JbnRlcnBvbGF0ZSBmYWxzZSAvTGVuZ3RoIDIgPj4Kc3RyZWFtCkCACmVuZHN0cmVhbQplbmRvYmoKeHJlZgowIDcK" +
            "MDAwMDAwMDAwMCA2NTUzNSBmIAowMDAwMDAwMDUzIDAwMDAwIG4gCjAwMDAwMDAxMDIgMDAwMDAgbiAKMDAwMDAwMDE1OSAwMDAwMCBuIAowMDAwMDAwMzEx" +
            "IDAwMDAwIG4gCjAwMDAwMDA2NTAgMDAwMDAgbiAKMDAwMDAwMDkwMSAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDcgL1Jvb3QgMSAwIFIgPj4Kc3RhcnR4" +
            "cmVmCjEwNzEKJSVFT0YK");
        Assert.Equal("349ea81661838cd130163ed0e8947c3aa32b34abe3b7508580d0fc423ffbd44c",
            Convert.ToHexString(SHA256.HashData(pdf)).ToLowerInvariant());
        var image = RenderTests.Load(pdf, new PdfRenderOptions
        {
            Dpi = dpi, Annotations = PdfAnnotationRendering.None
        });
        int scale = dpi / 72;
        Assert.Equal(176 * scale, image.Width);
        Assert.Equal(64 * scale, image.Height);
        Rgb24[] pixels = image.ToArray<Rgb24>();
        (int X, int Y, int W, int H, Rgb24 Colour)[] regions =
        [
            (11, 21, 24, 8, new(255, 0, 0)),
            (11, 29, 8, 8, new(0, 255, 0)),
            (19, 29, 8, 8, new(0, 0, 255)),
            (27, 29, 8, 8, new(0, 255, 0)),
            (35, 5, 24, 8, new(255, 0, 0)),
            (35, 13, 8, 8, new(0, 0, 255)),
            (43, 13, 8, 8, new(0, 255, 0)),
            (51, 13, 8, 8, new(0, 0, 255)),
            (35, 21, 24, 16, new(255, 255, 0)),
            (11, 5, 24, 16, new(255, 255, 0))
        ];
        int checkedPixels = 0;
        foreach (int dx in new[] { 0, 80 })
            foreach (var region in regions)
                for (int y = (64 - region.Y - region.H + 2) * scale; y < (64 - region.Y - 2) * scale; y++)
                    for (int x = (region.X + dx + 2) * scale; x < (region.X + dx + region.W - 2) * scale; x++)
                    {
                        Assert.True(pixels[y * image.Width + x] == region.Colour,
                            $"Region ({region.X + dx},{region.Y}), {dpi} DPI at ({x},{y})");
                        checkedPixels++;
                    }
        Assert.Equal(1472 * scale * scale, checkedPixels);
    }
}

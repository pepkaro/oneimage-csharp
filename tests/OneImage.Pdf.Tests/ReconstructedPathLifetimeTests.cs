// SPDX-License-Identifier: MIT
using System.Security.Cryptography;

namespace OneImage.Pdf.Tests;

// RECON-PATH-CURRENT-PATH-Q-01: reconstructed visual corroboration, not new coverage.
// ISO 32000-1:2008 8.5.2: q/Q does not save/restore the current path.
// Original MIT stream: blue rectangle; append another inside q with red selected;
// Q then f must paint both blue. The last two blue rectangles are bare controls.
public class ReconstructedPathLifetimeTests
{
    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void CurrentPathSurvivesQWhileColourIsRestored(int dpi)
    {
        byte[] pdf = Convert.FromBase64String(
            "JVBERi0xLjcKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9LaWRzIFsz" +
            "IDAgUl0gL0NvdW50IDEgPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA5NiA2NF0gL1Jlc291" +
            "cmNlcyA8PCA+PiAvQ29udGVudHMgNCAwIFIgPj4KZW5kb2JqCjQgMCBvYmoKPDwgL0xlbmd0aCA5MCA+PgpzdHJlYW0KMCAwIDEgcmcgOCA4IDE2IDMyIHJl" +
            "IHEgMSAwIDAgcmcgMzIgOCAxNiAzMiByZSBRIGYKMCAwIDEgcmcgNTYgOCAxNiAzMiByZSA3NiA4IDE2IDMyIHJlIGYKZW5kc3RyZWFtCmVuZG9iagp4cmVm" +
            "CjAgNQowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwMDkgMDAwMDAgbiAKMDAwMDAwMDA1OCAwMDAwMCBuIAowMDAwMDAwMTE1IDAwMDAwIG4gCjAwMDAw" +
            "MDAyMTcgMDAwMDAgbiAKdHJhaWxlcgo8PCAvU2l6ZSA1IC9Sb290IDEgMCBSID4+CnN0YXJ0eHJlZgozNTYKJSVFT0YK");
        Assert.Equal("1e054ea79fd06b4ee0055116148218fd011a13913b9591562fd41a3a48e819fc",
            Convert.ToHexString(SHA256.HashData(pdf)).ToLowerInvariant());
        var image = RenderTests.Load(pdf, new PdfRenderOptions
        {
            Dpi = dpi, Annotations = PdfAnnotationRendering.None
        });
        int scale = dpi / 72;
        Assert.Equal(96 * scale, image.Width);
        Assert.Equal(64 * scale, image.Height);
        Rgb24[] pixels = image.ToArray<Rgb24>();
        (int X, int Y, int W, int H, Rgb24 Colour)[] regions =
        [
            (8, 8, 16, 32, new(0, 0, 255)),
            (32, 8, 16, 32, new(0, 0, 255)),
            (56, 8, 16, 32, new(0, 0, 255)),
            (76, 8, 16, 32, new(0, 0, 255)),
            (24, 8, 8, 32, new(255, 255, 255))
        ];
        int checkedPixels = 0;
        foreach (var region in regions)
            for (int y = (64 - region.Y - region.H + 2) * scale; y < (64 - region.Y - 2) * scale; y++)
                for (int x = (region.X + 2) * scale; x < (region.X + region.W - 2) * scale; x++)
                {
                    Assert.True(pixels[y * image.Width + x] == region.Colour,
                        $"Region ({region.X},{region.Y}), {dpi} DPI at ({x},{y})");
                    checkedPixels++;
                }
        Assert.Equal(1456 * scale * scale, checkedPixels);
    }
}

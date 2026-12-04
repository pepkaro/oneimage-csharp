// SPDX-License-Identifier: MIT
using System.Security.Cryptography;

namespace OneImage.Pdf.Tests;

// ISO-IMAGE-ROW-PADDING-INVARIANCE-01; original MIT, ISO-only visual check.
// ISO 32000-1:2008 8.9.3: unused row-padding bits are ignored.
// Gray1 rows: 010,101,110. Bytes 40/A0/C0 versus 5F/B5/CA have identical
// three sample bits and padding tails 0/0/0 versus 31/21/10. Third panel: flat cells.
// Exact 12x12-point cell interiors and white exterior guards; no edge scoring.
public class ImageRowPaddingInvarianceTests
{
    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void UnusedTrailingBitsDoNotAlterSamplesOrNextRow(int dpi)
    {
        byte[] pdf = Convert.FromBase64String(
            "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgdW51c2VkIGltYWdlLXJvdyBwYWRkaW5nIGNvbXBhcmlzb24KMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxv" +
            "ZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9LaWRzIFszIDAgUl0gL0NvdW50IDEgPj4KZW5kb2JqCjMg" +
            "MCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCAxOTIgODBdIC9SZXNvdXJjZXMgPDwgL1hPYmplY3QgPDwg" +
            "L0NsZWFuIDUgMCBSIC9EaXJ0eSA2IDAgUiA+PiA+PiAvQ29udGVudHMgNCAwIFIgPj4KZW5kb2JqCjQgMCBvYmoKPDwgIC9MZW5ndGggMjYzID4+" +
            "CnN0cmVhbQpxIDQ4IDAgMCA0OCA4IDE2IGNtIC9DbGVhbiBEbyBRIHEgNDggMCAwIDQ4IDcyIDE2IGNtIC9EaXJ0eSBEbyBRCjAgZyAxMzYgNDgg" +
            "MTYgMTYgcmUgZgoxIGcgMTUyIDQ4IDE2IDE2IHJlIGYKMCBnIDE2OCA0OCAxNiAxNiByZSBmCjEgZyAxMzYgMzIgMTYgMTYgcmUgZgowIGcgMTUy" +
            "IDMyIDE2IDE2IHJlIGYKMSBnIDE2OCAzMiAxNiAxNiByZSBmCjEgZyAxMzYgMTYgMTYgMTYgcmUgZgoxIGcgMTUyIDE2IDE2IDE2IHJlIGYKMCBn" +
            "IDE2OCAxNiAxNiAxNiByZSBmCgplbmRzdHJlYW0KZW5kb2JqCjUgMCBvYmoKPDwgL1R5cGUgL1hPYmplY3QgL1N1YnR5cGUgL0ltYWdlIC9XaWR0" +
            "aCAzIC9IZWlnaHQgMyAvQ29sb3JTcGFjZSAvRGV2aWNlR3JheSAvQml0c1BlckNvbXBvbmVudCAxIC9EZWNvZGUgWzAgMV0gL0ludGVycG9sYXRl" +
            "IGZhbHNlIC9MZW5ndGggMyA+PgpzdHJlYW0KQKDACmVuZHN0cmVhbQplbmRvYmoKNiAwIG9iago8PCAvVHlwZSAvWE9iamVjdCAvU3VidHlwZSAv" +
            "SW1hZ2UgL1dpZHRoIDMgL0hlaWdodCAzIC9Db2xvclNwYWNlIC9EZXZpY2VHcmF5IC9CaXRzUGVyQ29tcG9uZW50IDEgL0RlY29kZSBbMCAxXSAv" +
            "SW50ZXJwb2xhdGUgZmFsc2UgL0xlbmd0aCAzID4+CnN0cmVhbQpftcoKZW5kc3RyZWFtCmVuZG9iagp4cmVmCjAgNwowMDAwMDAwMDAwIDY1NTM1" +
            "IGYgCjAwMDAwMDAwNjAgMDAwMDAgbiAKMDAwMDAwMDEwOSAwMDAwMCBuIAowMDAwMDAwMTY2IDAwMDAwIG4gCjAwMDAwMDAzMTAgMDAwMDAgbiAK" +
            "MDAwMDAwMDYyNSAwMDAwMCBuIAowMDAwMDAwODA0IDAwMDAwIG4gCnRyYWlsZXIKPDwgL1NpemUgNyAvUm9vdCAxIDAgUiA+PgpzdGFydHhyZWYK" +
            "OTgzCiUlRU9GCg==");
        Assert.Equal("e91b7ea5e6179f909c6a2758613127fbad433b05f3066795abc7e02b8cfdb72f",
            Convert.ToHexString(SHA256.HashData(pdf)).ToLowerInvariant());
        var image = RenderTests.Load(pdf, new PdfRenderOptions
        {
            Dpi = dpi, Annotations = PdfAnnotationRendering.None
        });
        int scale = dpi / 72;
        Assert.Equal(192 * scale, image.Width);
        Assert.Equal(80 * scale, image.Height);
        Rgb24[] pixels = image.ToArray<Rgb24>();
        int[][] samples = [[0, 1, 0], [1, 0, 1], [1, 1, 0]];
        int checkedPixels = 0;
        foreach (int panel in new[] { 8, 72, 136 })
        {
            for (int row = 0; row < 3; row++)
                for (int col = 0; col < 3; col++)
                    Check(panel + col * 16 + 2, 16 + (2 - row) * 16 + 2,
                        12, 12, (byte)(samples[row][col] * 255));
            Check(panel + 50, 20, 4, 40, 255);
        }
        Assert.Equal(4368 * scale * scale, checkedPixels);

        void Check(int left, int bottom, int width, int height, byte gray)
        {
            Rgb24 expected = new(gray, gray, gray);
            for (int y = (80 - bottom - height) * scale; y < (80 - bottom) * scale; y++)
                for (int x = left * scale; x < (left + width) * scale; x++)
                {
                    Assert.True(pixels[y * image.Width + x] == expected,
                        $"Region ({left},{bottom}), {dpi} DPI at ({x},{y})");
                    checkedPixels++;
                }
        }
    }
}

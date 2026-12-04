// SPDX-License-Identifier: MIT
using System.Security.Cryptography;

namespace OneImage.Pdf.Tests;

// ISO-GSTATE-SPARSE-INDEPENDENT-ALPHA-B-01; ISO 32000-1:2008 8.4.5, 11.6.4.4.
// Original endpoint-alpha visual corroboration. No upstream/new parser rule credit.
// Sparse top row, explicit middle row, independent flat coupons bottom row.
// Only disjoint fill/stroke/paper interiors; overlap and edges intentionally unscored.
public class IndependentAlphaSparseStateTests
{
    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void SparseAlphaUpdatesRemainIndependentForCombinedPainting(int dpi)
    {
        byte[] pdf = Convert.FromBase64String("JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgaW5kZXBlbmRlbnQgYWxwaGEgY29uc3RhbnRzIGFuZCBzcGFyc2UgZ3MKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9LaWRzIFszIDAgUl0gL0NvdW50IDEgPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCAyMDggMjA4XSAvUmVzb3VyY2VzIDw8IC9FeHRHU3RhdGUgPDwgL1plcm8gPDwgL0NBIDAgL2NhIDAgL0JNIC9Ob3JtYWwgL0FJUyBmYWxzZSA+PiAvRmlsbCA8PCAvY2EgMSA+PiAvU3Ryb2tlIDw8IC9DQSAxID4+IC9EMCA8PCAvQ0EgMCAvY2EgMSAvQk0gL05vcm1hbCAvQUlTIGZhbHNlID4+IC9EMSA8PCAvQ0EgMSAvY2EgMSAvQk0gL05vcm1hbCAvQUlTIGZhbHNlID4+IC9EMiA8PCAvQ0EgMSAvY2EgMCAvQk0gL05vcm1hbCAvQUlTIGZhbHNlID4+IC9EMyA8PCAvQ0EgMSAvY2EgMSAvQk0gL05vcm1hbCAvQUlTIGZhbHNlID4+ICA+PiA+PiAvQ29udGVudHMgNCAwIFIgPj4KZW5kb2JqCjQgMCBvYmoKPDwgL0xlbmd0aCA1MjIgPj4Kc3RyZWFtCjEgMSAxIHJnIDAgMCAyMDggMjA4IHJlIGYKcSAxIDAgMCByZyAwIDAgMSBSRyA4IHcgMCBqCi9aZXJvIGdzIC9GaWxsIGdzIDEyIDE0OCAyNCAyNCByZSBCCi9TdHJva2UgZ3MgNjAgMTQ4IDI0IDI0IHJlIEIKL1plcm8gZ3MgL1N0cm9rZSBncyAxMDggMTQ4IDI0IDI0IHJlIEIKL0ZpbGwgZ3MgMTU2IDE0OCAyNCAyNCByZSBCClEKcSAxIDAgMCByZyAwIDAgMSBSRyA4IHcgMCBqCi9EMCBncyAxMiA4NCAyNCAyNCByZSBCCi9EMSBncyA2MCA4NCAyNCAyNCByZSBCCi9EMiBncyAxMDggODQgMjQgMjQgcmUgQgovRDMgZ3MgMTU2IDg0IDI0IDI0IHJlIEIKUQoxIDAgMCByZyAxNiAyNCAxNiAxNiByZSBmCjEgMCAwIHJnIDY0IDI0IDE2IDE2IHJlIGYKMCAwIDEgcmcgNTYgMjAgNCAyNCByZSBmIDg0IDIwIDQgMjQgcmUgZgowIDAgMSByZyAxMDQgMjAgNCAyNCByZSBmIDEzMiAyMCA0IDI0IHJlIGYKMSAwIDAgcmcgMTYwIDI0IDE2IDE2IHJlIGYKMCAwIDEgcmcgMTUyIDIwIDQgMjQgcmUgZiAxODAgMjAgNCAyNCByZSBmCmVuZHN0cmVhbQplbmRvYmoKeHJlZgowIDUKMDAwMDAwMDAwMCA2NTUzNSBmIAowMDAwMDAwMDY2IDAwMDAwIG4gCjAwMDAwMDAxMTUgMDAwMDAgbiAKMDAwMDAwMDE3MiAwMDAwMCBuIAowMDAwMDAwNTU5IDAwMDAwIG4gCnRyYWlsZXIKPDwgL1NpemUgNSAvUm9vdCAxIDAgUiA+PgpzdGFydHhyZWYKMTEzMQolJUVPRgo=");
        Assert.Equal("ba720319e0b88cdd75ddd384184756c2dcccca2aa073fc899d04b04733f3d933",
            Convert.ToHexString(SHA256.HashData(pdf)).ToLowerInvariant());
        var image = RenderTests.Load(pdf, new PdfRenderOptions
        {
            Dpi = dpi, Annotations = PdfAnnotationRendering.None
        });
        int scale = dpi / 72;
        Assert.Equal(208 * scale, image.Width);
        Assert.Equal(208 * scale, image.Height);
        Rgb24[] pixels = image.ToArray<Rgb24>();
        Rgb24 white = new(255, 255, 255);
        int checkedPixels = 0;
        foreach (int row in new[] { 148, 84, 20 })
            for (int cell = 0; cell < 4; cell++)
            {
                bool stroke = cell != 0;
                bool fill = cell != 2;
                (int X, int Y, int W, int H, Rgb24 Colour)[] regions =
                [
                    (17 + (48 * cell), row + 5, 14, 14, fill ? new(255, 0, 0) : white),
                    (9 + (48 * cell), row + 6, 2, 12, stroke ? new(0, 0, 255) : white),
                    (37 + (48 * cell), row + 6, 2, 12, stroke ? new(0, 0, 255) : white),
                    (2 + (48 * cell), row + 6, 4, 12, white)
                ];
                foreach (var region in regions)
                    for (int y = (208 - region.Y - region.H) * scale; y < (208 - region.Y) * scale; y++)
                        for (int x = region.X * scale; x < (region.X + region.W) * scale; x++)
                        {
                            Assert.True(pixels[(y * image.Width) + x] == region.Colour,
                                $"Row {row}, cell {cell}, {dpi} DPI at ({x},{y})");
                            checkedPixels++;
                        }
            }
        Assert.Equal(3504 * scale * scale, checkedPixels);
    }
}

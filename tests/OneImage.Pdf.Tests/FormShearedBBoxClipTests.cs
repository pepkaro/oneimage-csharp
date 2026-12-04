// SPDX-License-Identifier: MIT
using System.Security.Cryptography;

namespace OneImage.Pdf.Tests;

// ISO-FORM-SHEARED-BBOX-CLIP-01: original MIT visual corroboration, ISO-only.
// ISO 32000-1:2008 8.10.1/8.10.2. BBox [0 0 32 24], matrix [1 .5 .5 1 12 16].
// Independent flat polygon: (12,16),(44,32),(56,56),(24,40), shifted +96.
// Overflowing Form paint must be clipped to that polygon, not its axis-aligned bounds.
// Caller marker proves restoration. All sampled rectangles exclude the painted edges.
public class FormShearedBBoxClipTests
{
    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void FormBBoxRemainsAShearedPolygonAndCallerClipReturns(int dpi)
    {
        byte[] pdf = Convert.FromBase64String(
            "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgc2hlYXJlZCBGb3JtIGNsaXBwaW5nIGFydHdvcmsKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFn" +
            "ZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9LaWRzIFszIDAgUl0gL0NvdW50IDEgPj4KZW5kb2JqCjMgMCBvYmoK" +
            "PDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCAxOTIgOTZdIC9SZXNvdXJjZXMgPDwgL1hPYmplY3QgPDwgL0YgNSAw" +
            "IFIgPj4gPj4gL0NvbnRlbnRzIDQgMCBSID4+CmVuZG9iago0IDAgb2JqCjw8ICAvTGVuZ3RoIDgyID4+CnN0cmVhbQowIGcgL0YgRG8gOCA3MiA1" +
            "MiA4IHJlIGYgMTA4IDE2IG0gMTQwIDMyIGwgMTUyIDU2IGwgMTIwIDQwIGwgaCBmIDEwNCA3MiA1MiA4IHJlIGYKZW5kc3RyZWFtCmVuZG9iago1" +
            "IDAgb2JqCjw8IC9UeXBlIC9YT2JqZWN0IC9TdWJ0eXBlIC9Gb3JtIC9CQm94IFswIDAgMzIgMjRdIC9NYXRyaXggWzEgLjUgLjUgMSAxMiAxNl0g" +
            "L1Jlc291cmNlcyA8PCA+PiAvTGVuZ3RoIDI1ID4+CnN0cmVhbQowIGcgLTQwIC00MCAxMTIgMTA0IHJlIGYKZW5kc3RyZWFtCmVuZG9iagp4cmVm" +
            "CjAgNgowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwNTQgMDAwMDAgbiAKMDAwMDAwMDEwMyAwMDAwMCBuIAowMDAwMDAwMTYwIDAwMDAwIG4g" +
            "CjAwMDAwMDAyODcgMDAwMDAgbiAKMDAwMDAwMDQxOSAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDYgL1Jvb3QgMSAwIFIgPj4Kc3RhcnR4cmVm" +
            "CjU4NAolJUVPRgo=");
        Assert.Equal("c71de83eadaee05d858a6f8a53618167247f2fdd5d3d3019445870144b5af1c1",
            Convert.ToHexString(SHA256.HashData(pdf)).ToLowerInvariant());
        var image = RenderTests.Load(pdf, new PdfRenderOptions
        {
            Dpi = dpi, Annotations = PdfAnnotationRendering.None
        });
        int scale = dpi / 72;
        Assert.Equal(192 * scale, image.Width);
        Assert.Equal(96 * scale, image.Height);
        Rgb24[] pixels = image.ToArray<Rgb24>();
        (int X, int Y, int W, int H, byte Gray)[] regions =
        [
            (20, 24, 2, 2, 0), (46, 46, 2, 2, 0),
            (26, 36, 2, 2, 0), (40, 34, 2, 2, 0), (30, 32, 8, 8, 0),
            (50, 20, 4, 4, 255), (14, 48, 4, 4, 255),
            (4, 20, 4, 32, 255), (60, 20, 4, 32, 255),
            (16, 8, 40, 4, 255), (16, 60, 40, 4, 255),
            (10, 74, 48, 4, 0), (10, 84, 48, 2, 255)
        ];
        int checkedPixels = 0;
        foreach (int dx in new[] { 0, 96 })
            foreach (var region in regions)
                Check(region.X + dx, region.Y, region.W, region.H, region.Gray);
        Check(4, 2, 184, 4, 255);
        Check(4, 90, 184, 4, 255);
        Assert.Equal(3424 * scale * scale, checkedPixels);

        void Check(int left, int bottom, int width, int height, byte gray)
        {
            Rgb24 expected = new(gray, gray, gray);
            for (int y = (96 - bottom - height) * scale; y < (96 - bottom) * scale; y++)
                for (int x = left * scale; x < (left + width) * scale; x++)
                {
                    Assert.True(pixels[y * image.Width + x] == expected,
                        $"Region ({left},{bottom}), {dpi} DPI at ({x},{y})");
                    checkedPixels++;
                }
        }
    }
}

// SPDX-License-Identifier: MIT
using System;
using System.Security.Cryptography;
using Xunit;

namespace OneImage.Pdf.Tests;

// ISO-FORM-NONZERO-BBOX-REFLECTION-01; ISO 32000-1:2008 8.10.1/8.10.2 Table95.
// Original MIT vectors. BBox [6,10,30,26], Matrix [-2,0,0,1,100,12],
// caller translation(8,12): mapped BBox [48,34,96,50]. Flat control offset112.
// Only declared exact interiors; markers are controls, not new restoration credit.
public class NonzeroReflectedFormBBoxTests
{
    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void ReflectedNonzeroBBoxClipsInFormSpace(int dpi)
    {
        byte[] pdf = Convert.FromBase64String("JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgbm9uemVybyBGb3JtIEJCb3ggcmVmbGVjdGlvbgoxIDAgb2JqCjw8IC9UeXBlIC9DYXRhbG9nIC9QYWdlcyAyIDAgUiA+PgplbmRvYmoKMiAwIG9iago8PCAvVHlwZSAvUGFnZXMgL0tpZHMgWzMgMCBSXSAvQ291bnQgMSA+PgplbmRvYmoKMyAwIG9iago8PCAvVHlwZSAvUGFnZSAvUGFyZW50IDIgMCBSIC9NZWRpYUJveCBbMCAwIDI0MCA5Nl0gL1Jlc291cmNlcyA8PCAvWE9iamVjdCA8PCAvRiA1IDAgUiA+PiA+PiAvQ29udGVudHMgNCAwIFIgPj4KZW5kb2JqCjQgMCBvYmoKPDwgIC9MZW5ndGggMTc4ID4+CnN0cmVhbQoxIDEgMSByZyAwIDAgMjQwIDk2IHJlIGYKcSAxIDAgMCAxIDggMTIgY20gL0YgRG8gMCAwIDAgcmcgMTEyIDEwIDggOCByZSBmIFEKMSAwIDAgcmcgMTYwIDM0IDQ4IDE2IHJlIGYKMCAwIDEgcmcgMTkyIDM0IDE2IDE2IHJlIGYKMCAxIDAgcmcgMTYwIDM0IDMyIDQgcmUgZgowIDAgMCByZyA4IDggOCA4IHJlIGYKZW5kc3RyZWFtCmVuZG9iago1IDAgb2JqCjw8IC9UeXBlIC9YT2JqZWN0IC9TdWJ0eXBlIC9Gb3JtIC9Gb3JtVHlwZSAxIC9CQm94IFs2IDEwIDMwIDI2XSAvTWF0cml4IFstMiAwIDAgMSAxMDAgMTJdIC9SZXNvdXJjZXMgPDwgPj4gL0xlbmd0aCA3NyA+PgpzdHJlYW0KMSAwIDAgcmcgLTEwIC0xMCA2MCA2MCByZSBmIDAgMCAxIHJnIDYgMTAgOCAxNiByZSBmIDAgMSAwIHJnIDE0IDEwIDE2IDQgcmUgZgplbmRzdHJlYW0KZW5kb2JqCnhyZWYKMCA2CjAwMDAwMDAwMDAgNjU1MzUgZiAKMDAwMDAwMDA1MyAwMDAwMCBuIAowMDAwMDAwMTAyIDAwMDAwIG4gCjAwMDAwMDAxNTkgMDAwMDAgbiAKMDAwMDAwMDI4NiAwMDAwMCBuIAowMDAwMDAwNTE1IDAwMDAwIG4gCnRyYWlsZXIKPDwgL1NpemUgNiAvUm9vdCAxIDAgUiA+PgpzdGFydHhyZWYKNzQ1CiUlRU9GCg==");
        Assert.Equal("f0b20b31b66f846f3b2ea075a1ab86133976031512aa6a9cd14022511d0cd5fb",
            Convert.ToHexString(SHA256.HashData(pdf)).ToLowerInvariant());
        var config = new ImageConfiguration().Add(new PdfFormat(new PdfRenderOptions
        {
            Dpi = dpi, Annotations = PdfAnnotationRendering.None
        }));
        var image = Image.Load(pdf, new LoadOptions { Configuration = config });
        int scale = dpi / 72;
        Assert.Equal(240 * scale, image.Width);
        Assert.Equal(96 * scale, image.Height);
        Rgb24[] pixels = image.ToArray<Rgb24>();
        (int X, int Y, int W, int H, Rgb24 Colour)[] regions =
        [
            (52, 40, 22, 6, new(255, 0, 0)),
            (84, 38, 8, 8, new(0, 0, 255)),
            (52, 35, 22, 2, new(0, 255, 0)),
            (40, 38, 4, 8, new(255, 255, 255)),
            (100, 38, 4, 8, new(255, 255, 255)),
            (56, 28, 12, 4, new(255, 255, 255)),
            (56, 54, 12, 4, new(255, 255, 255)),
            (164, 40, 22, 6, new(255, 0, 0)),
            (196, 38, 8, 8, new(0, 0, 255)),
            (164, 35, 22, 2, new(0, 255, 0)),
            (152, 38, 4, 8, new(255, 255, 255)),
            (212, 38, 4, 8, new(255, 255, 255)),
            (168, 28, 12, 4, new(255, 255, 255)),
            (168, 54, 12, 4, new(255, 255, 255)),
            (122, 24, 4, 4, new(0, 0, 0)),
            (10, 10, 4, 4, new(0, 0, 0)),
        ];
        int checkedPixels = 0;
        foreach (var region in regions)
            for (int y = (96 - region.Y - region.H) * scale; y < (96 - region.Y) * scale; y++)
                for (int x = region.X * scale; x < (region.X + region.W) * scale; x++)
                {
                    Assert.True(pixels[(y * image.Width) + x] == region.Colour,
                        $"Region ({region.X},{region.Y}), {dpi} DPI at ({x},{y})");
                    checkedPixels++;
                }
        Assert.Equal(832 * scale * scale, checkedPixels);
    }
}

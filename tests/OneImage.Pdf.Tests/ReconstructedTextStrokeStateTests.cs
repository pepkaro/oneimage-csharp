// SPDX-License-Identifier: MIT
using System.IO.Compression;
using System.Security.Cryptography;

namespace OneImage.Pdf.Tests;

// Reconstructed text-stroke-state corroboration; no exact 899db5f fixture/parity claim.
// ISO 32000-1:2008 9.3.6 and 8.4.4. Original unhinted TT: UPEM1000,
// outer square100..900, opposite counter300..700, size80. Vector controls below.
// Temporary blue/24 stroke inside q; Q restores red/8 for the next BT object.
public class ReconstructedTextStrokeStateTests
{
    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void TextStrokeRestoresColourAndUserSpaceWidth(int dpi)
    {
        using var input = new MemoryStream(Convert.FromBase64String(
            "H4sIAAAAAAACA51WzYscRRR/PT2bxMGoAYOQ04s4EJXsTPd8LgnR2U3WjCZuMjPEQxDt7a7t6aSnu1Nd7e6KhxxW1IOQg3gIXjwIIh6EnAQPHkRyEDz4D4hR" +
            "DN4FD8b1VXXtzuzMKmJNV/V7v/dZr6qmunzp7PJJa75VKv907/sfSmVc4YEfRE6IF7sDFGxDVN5grog5Olysx/x6ycIqxqvXSqdPY2WwmTCsLDnCCWMfK5cc" +
            "n6Vok0IPz5wpsciTivaMQa5XeSnwUrxak+qvkpc4iwRaE4a1fQ3lyBmp5nEqF5kXOIvxBl6tEmBX27KTvx5L44y7FEjaL8dkIYmV9QgbOkP5UNxIkLsU61N5" +
            "18fhsXKBRb4Yol2vSo1UcOaMSlWUxeC+epHxC9jGdSKulW4owJKQXSdscZBHbldxsEb4gGsbCy0bLUp6MMITnadxcA3PDfBy6d8MSHvaYiagLUuBzbp8OMNa" +
            "Uz22fIjtU4Qbe7O2rOYeC0sqT5nIyuip6xo1ZpZIFbrSz1aFYgc8Y7lg0UlZLuwxN476gsfXWV84QhoFPBVLQ4djs0G1diaYVwJPDGmbWNVqlVb1XOTGXhD5" +
            "UhB1ojQYA9L5WZa6PEjkfm1OLWdz31QnDBT/sjNi+2YYOn4qS6G0FtV+o5RQ9oW8U3ZdOgiB24n8kFG0Sid15UaV8ooMJJmT0oKOTHKeBf5QC/uCja7ItVbe" +
            "l4OQ2diayr81kX++G2kr1O327t5UzHhzggEAJbgJJuBKv2Kf/7j7HoBxgtDX3ZGTwMPwAfG3iK/74eZaEN5ZIP474p8ZMse72v3kLtGfU28OCTgYmb8R/TP1" +
            "p4YjsVG8QBQY79JwIIxdB44q/hvJj5yNBOYoOhiHiMeIqvrh7V9/If4PADNO4lSsBRscYG5I8mdVrtQ38Z07rz16+ncwzfvS21vlL27uvj3wzC1zi1gTCpA3" +
            "sjG3tj+i8X4uV54mm6GQAhzSNgWYbhSLqjAH/6Xt8f4cNXgeOtDROWxRDroVvlKZosoMNF5QuQM8TqOh3kWpQWNR8Z3t7Xzc/noi0lFluTN7Ew4CtI4cP1I+" +
            "fuS4Z+KDT41bfyVE/PnjXbWY1B6Db3ftq7tZG3CMOENnchBe1LRJ+GVNF+FJuK7pOTgM72v6APm8renDsACfyRkUH5J7Ce5p2oC6saTpAjxirGvaJPxtTRfh" +
            "rPGlpufgmPFA0wcAC09o+jDwQmspTja5OiB21W5ivHMruTFPspRekeDBakbnNj0lryp1YmnnZ65gHuZHF9XZ7TE/Cx2+c6+R7sTBls7/2RS17RXG0yCO0Jqn" +
            "P6Hp/4Zu5LGEzigd7nATnUwMY05+omzEeOBinIkwiOgWciIPR4yydvOM52EJYkhgEzgE4MMQBG0Gm5bIhiZRscYDiMCBkBBXYQlkkGouIhuptUqYUNIUTpHs" +
            "InRhAD1gWitVehlxgjCPNPoKiWmxmeYcJZM2PmmGxHNYmcoh9ztpO7bcyfz/RMWpuFeIk3MJlB8EC+bJu/yNve+fRZckHr0T6jklaxRSlZE0ZJWGqk55PhEh" +
            "IxUrIK+y5pnSlvNlqsqO8oJKS2i9yRrP7/ePsreR3CgUOX1FwewFusHZGn1HtEvV3UbXXqPWwDXcxRp0TytJNMYWFmYwq9Gcwex2bQZrtBozWKs+a7tQa48x" +
            "wR26lri6fvrBm4w+Giq9OBbqK6KX3zv0iajmY9drdqlcPreyXPobwxDjjWAKAAA="));
        using var gzip = new GZipStream(input, CompressionMode.Decompress, leaveOpen: true);
        using var decoded = new MemoryStream();
        gzip.CopyTo(decoded);
        byte[] pdf = decoded.ToArray();
        Assert.Equal(2656, pdf.Length);
        Assert.Equal("babd08793b6d76f30b620bda3b6df878caf3eff54f7d87bce6ede21338347e99",
            Convert.ToHexString(SHA256.HashData(pdf)).ToLowerInvariant());
        var image = RenderTests.Load(pdf, new PdfRenderOptions
        {
            Dpi = dpi, Annotations = PdfAnnotationRendering.None
        });
        int scale = dpi / 72;
        Assert.Equal(208 * scale, image.Width);
        Assert.Equal(208 * scale, image.Height);
        Rgb24[] pixels = image.ToArray<Rgb24>();
        Rgb24 paper = new(255, 255, 255);
        int checkedPixels = 0;
        foreach (var glyph in new[]
        {
            (X: 12, Y: 108, Wide: true), (X: 108, Y: 108, Wide: false),
            (X: 12, Y: 12, Wide: true), (X: 108, Y: 12, Wide: false)
        })
        {
            Rgb24 ink = glyph.Wide ? new(0, 0, 255) : new(255, 0, 0);
            (int X, int Y, int W, int H, Rgb24 Colour)[] regions =
            [
                (4, 28, 8, 24, ink),
                (-4, 28, 8, 24, glyph.Wide ? ink : paper),
                (12, 30, 8, 20, glyph.Wide ? ink : paper),
                (28, 4, 24, 8, ink),
                (36, 36, 8, 8, paper),
                (-12, 28, 8, 24, paper)
            ];
            foreach (var region in regions)
                for (int y = (208 - glyph.Y - region.Y - region.H + 2) * scale;
                    y < (208 - glyph.Y - region.Y - 2) * scale; y++)
                    for (int x = (glyph.X + region.X + 2) * scale;
                        x < (glyph.X + region.X + region.W - 2) * scale; x++)
                    {
                        Assert.True(pixels[y * image.Width + x] == region.Colour,
                            $"Glyph ({glyph.X},{glyph.Y}), region ({region.X},{region.Y}), {dpi} DPI at ({x},{y})");
                        checkedPixels++;
                    }
        }
        Assert.Equal(1600 * scale * scale, checkedPixels);
    }
}

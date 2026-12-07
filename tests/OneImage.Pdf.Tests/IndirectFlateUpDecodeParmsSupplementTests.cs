// SPDX-License-Identifier: MIT
// Newly authored supplemental original; not historical case47.
// ISO 32000-1 7.3.8.2/Table5, 7.3.10, 7.4.4.3-4. No upstream assets.
using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

public sealed class IndirectFlateUpDecodeParmsSupplementTests
{
    private const string PdfHash = "3be017757ce62f4fc866d65ffda9a0ae010aac39fdc7d96d3f6b73a21403b124";
    private const string OracleHash = "006293f15b7c170541a92492ba6eccad66d0121f22ec95044ca658e02dfba343";
    private const string PdfGzip = "H4sIAAAAAAACA9VUzW7TQBBODuXgp5gDEadir/8jVRVqQksEJWlSBFLVw8beuFvZXne9QSlHeCVegLdAvAPPEGZjJ8R1T3AB27J3v29mdv48vcnw9JA8D4wejCVPeE5TOB9dQrksipRlLFcI8DzmkkUKJm/PDt8VUFBJM6aYLA0CFoj5rXF0BOblfcHAHFBUEQmYE5qwEmwUmMLxscHyWAvaLYVKzhyIZa6AgPmaxyVcOVrvek/ReVRRvyV6WZ9jnrOY0xOxgisLAdu1oO9fo3EpijY6FYoqhog5ZaVYygj90OY/jOe3Oly9HoJXWR6BXy2mENQx6Qf9zhU6UIL7IFL3t8NgvmF5om7AJqGWKJVkNDPuwNX+aI8g1Oso0wcOBVw0ON/dkqM2SWxry04r1oLEIIEPno9WQ5AMFoZtWY09CdFmuM+Hjb3WR6tNeatpr7F3bB0C3putzkEdZJ0Nr1W+bZbN2XKuNsgo21T0PY8xVR6YrxhPbhQ4OsmpkLOCRkgP2UcesTNJ78E84aqcMDkQWSFy3QYhWsF6yEKkurQLmpYblUjETFefYNlPeYoS+NUiNVWLYDNlVQ9MJHZSpITEBNfnl7o7HzsR2WWWl+iybohtqb29Sq9+HHzrdjudzmf4uU6+XHx9+ux794X95KCdKP8/SlRY/RF/GXHw70RcR0L2I+ms1/XT6eCn7X+45/+fts3W1kqyBf7AfcPaXeB7nuPBAnYYzoOKyXcYIU4bC6wW5rhBC/NJG+uT1hmE4AB5iDk4NHaYkpSnTG4SMeOfGPT1jBV6qtejsVRUqk2MxLVdo9d7OT41fgE9aebchAYAAA==";
    private const string OracleGzip = "H4sIAAAAAAACA32WTU/jMBCG7/srqpydknG+uSHoSkgLW0E5oT2Y1JRo86UkpVoh/vuOY7skjoOqVokfz/iN5208H05WsGPHO+fy2YnX/jpZ04sdeyl46JBhALzhIsCPL0lyHgjkQJe6w6xknTp/iLNvcpEupgSCAO/zvXPpPD5tt+7PX1e7jfu0dW/vb24fNtc792Zz/ftms716uHt0qUcjoF7seoDJ8kNVt3y/ZS0rec/bR1Y2xaCTEo/QMBy+6mr4BXUHeI/XuHKRZ7zqOC5/d7vDnHWbH/JK5EhIFBBcjEAc4cSGHbjIHHgkFfctO32tN1vNuPLU3fArgvkhr4dVnp193vKsv2i9DDcoJWFMIvygtjHCx4VYsyHHmFIHxxap7xDfX8gbOCSAhUiQgoLUDqUkRb0pk4KWIqWgJSol2fJSJQhsSMmxMiUHbAtSLccaqcTYItlL/c4dgjZJCJoiMPALL+qTwD614YK/9phbILSmSdGEb4hDz+R5NbFLFE7qOqa4H7FvVHbMcU8S+IbjriTpYnbclzRejAalbVriMZfqxkUeU6ltOVpqW+ZSnT071drATpWyBaqUgX1lqpUtRCtd9mjlJ3zpGIY6z1CWwhmGp84zpKuib2wjjQVeZE7B95kyFVCY1F0R8QejqVFzxXBbwI/tDLcEgtCWEbcDQt8WBVrHtMaKKSXj+iqidFijlA4rU0pmGelZB8yIVjEnWgXMVqJnFfMorWEWpYwhjiLDGYIqUwhquEJQaQgAe7mVGSJq0teC6VcMxPGkdhqJx0/MQ0dDsQOpvwBxC6gH1qSBQKk1DrSYaQE1VHLGFdRIibHHKTF2qOTMk9KzGJgjLcWCtBSYr0bPUixxWsg8TpsjjkxzDFi7A7HhjgEre8QLBpD+oJCYuGENb92+bsQRluCwSD6FL3Xf1+VwxGGG6AuXrP3LW0yLh24qsuKjYkvUZXUj2rB7flp1xwYbq5JXPStWsiNjBVlVdb96y7seRzIEGet4ECNfMUTvvOj/XRybrm85K1cZNoY5infe8y7vRacVRvgXoTRIRNt3auvqcF0fq76LqXP5oXpJV78o3UY3lRjqpxE2hmXef+G8HNpBGtLPzx//AQ7g00EiCwAA";
    private static readonly byte[] Samples = [0,255,255,0,255,255,0,255,255,0,0,0,255,0,255];
    private static readonly byte[] IgnoredSamples = [2,0,255,255,0,255,2,255,1,0,255,1,2,1,0];
    private static readonly int[] Origins = [8,64,120,176];

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void IndirectDictionaryMatchesDirectRawAndFlat(int dpi)
    {
        byte[] pdf = Expand(PdfGzip, PdfHash);
        byte[] oracleBytes = Expand(OracleGzip, OracleHash);
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        int scale = dpi / 72, width = 240 * scale, height = 96 * scale;
        JsonElement regions = oracle.RootElement.GetProperty("regions");
        Assert.Equal((0, 5620 * scale * scale), Score(Model(scale, 0), width, height, scale, regions));
        Assert.Equal((396 * scale * scale, 5620 * scale * scale), Score(Model(scale, 1), width, height, scale, regions));
        Assert.Equal((252 * scale * scale, 5620 * scale * scale), Score(Model(scale, 2), width, height, scale, regions));
        var options = new PdfRenderOptions { Dpi = dpi, FirstPage = 0, PageCount = 1, Annotations = PdfAnnotationRendering.None };
        var configuration = new ImageConfiguration().Add(new PdfFormat(options));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        Assert.Equal(width, image.Width);
        Assert.Equal(height, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
        Assert.Equal((0, 5620 * scale * scale), Score(pixels, width, height, scale, regions));
        TestContext.Current.TestOutputHelper!.WriteLine($"GRADED dpi={dpi} pixels={5620 * scale * scale} wrong=0 ignoredModel={396 * scale * scale} omittedModel={252 * scale * scale}");
        foreach (string name in new[] { "OneImage", "OneImage.Pdf", "OnePdf", "OnePdf.Fonts" })
        {
            Assembly assembly = Assembly.Load(name);
            TestContext.Current.TestOutputHelper!.WriteLine($"LOADED {name} {Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(assembly.Location)))}");
        }
    }

    private static Rgba32[] Model(int scale, int wrongModel)
    {
        int width = 240 * scale, height = 96 * scale;
        var pixels = new Rgba32[width * height];
        Array.Fill(pixels, new Rgba32(255, 255, 255, 255));
        for (int panel = 0; panel < Origins.Length; panel++)
        {
            for (int row = 0; row < 3; row++)
            {
                for (int col = 0; col < 5; col++)
                {
                    byte g = panel == 1 && wrongModel == 1 ? IgnoredSamples[row * 5 + col] : Samples[row * 5 + col];
                    if (panel == 1 && wrongModel == 2) g = 255;
                    Paint(pixels, width, height, scale, Origins[panel] + col * 8, 40 + (2 - row) * 8, 8, 8, g);
                }
            }
        }
        Paint(pixels, width, height, scale, 232, 8, 4, 4, 0);
        return pixels;
    }

    private static void Paint(Rgba32[] pixels, int width, int height, int scale, int left, int bottom, int w, int h, byte g)
    {
        for (int y = bottom * scale; y < (bottom + h) * scale; y++)
            for (int x = left * scale; x < (left + w) * scale; x++)
                pixels[(height - 1 - y) * width + x] = new Rgba32(g, g, g, 255);
    }

    private static (int Wrong, int Visits) Score(Rgba32[] pixels, int width, int height, int scale, JsonElement regions)
    {
        Assert.Equal(width * height, pixels.Length);
        int wrong = 0, visits = 0;
        foreach (JsonElement r in regions.EnumerateArray())
        {
            int l = r[1].GetInt32(), b = r[2].GetInt32(), w = r[3].GetInt32(), h = r[4].GetInt32();
            byte g = r[5].GetByte();
            for (int y = b * scale; y < (b + h) * scale; y++)
                for (int x = l * scale; x < (l + w) * scale; x++)
                {
                    Rgba32 p = pixels[(height - 1 - y) * width + x];
                    visits++;
                    if (p.R != g || p.G != g || p.B != g || p.A != 255) wrong++;
                }
        }
        return (wrong, visits);
    }

    private static byte[] Expand(string encoded, string expectedHash)
    {
        using var input = new MemoryStream(Convert.FromBase64String(encoded));
        using var gzip = new GZipStream(input, CompressionMode.Decompress);
        using var output = new MemoryStream();
        gzip.CopyTo(output);
        byte[] bytes = output.ToArray();
        Assert.Equal(expectedHash, Convert.ToHexStringLower(SHA256.HashData(bytes)));
        return bytes;
    }
}

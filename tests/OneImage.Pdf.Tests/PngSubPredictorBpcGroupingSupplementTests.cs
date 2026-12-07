// SPDX-License-Identifier: MIT
// Original supplemental predictor grouping; no historical or upstream coverage credit.
// ISO 32000 7.4.4.3-4: filter BPC is independent of image BPC.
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

public sealed class PngSubPredictorBpcGroupingSupplementTests
{
    private const string PdfHash = "2fc7c0455d397dfe8d95f59f481bdd7b89e1864051fc27f11afdd62a74e67c56";
    private const string OracleHash = "c42427364f276cc6fa8df29ee2fe14c805c1a997963a5f3e7b5990ee99eaf60a";
    private const string PdfGzip = "H4sIAAAAAAACA91UzW7TQBC2OCBk9cIbjIQicQF7/RdHqlopCYEKqpikEqCqEo69cV3ZXne9hpQTSDwBL8CrcOTGGZ6CY29h1nF+HPMAiCTaeL9vZnbmm/F2vOHoEXncVTsw5nEUZ34CpydnUJR5ntCUZgKBnNMwDgTj0PcGEHFW5nEWqQR0YLMr9fAQtLObnII28NGcRaB5fkQLMNBgAkdHKs1CaWi0HFZ22oCVmQAC2vM4LODclH4XO47mXx3lyjHD+hztFLP0+2wB5zoChqVDz7nA4JzlbXTChC8oItqEFqzkAeYhw78ez65oIKpnjzhgr2J7Ljirp4n/Hrp1YfKHyWcCsyjA2ivX2mYN2guaReISDNuWFoXg1E/Va7BcWKUFLmBqQbo6dcjgZYN1rA3ttlli6GtaplfxOmCHuliAg6Fd4BTmKukZjb2h603etWTUhv3u3sDUGjzGx3Ob/vpufLe5Nw1ZJ36rrRSqVqKWzG41et0PbVrORIWcpFXvX8Uh6umA9ozG0aUAU3YiYXya+wHSQ/ouDuhT7t+A1o9F4VE+YGnOMjkwLkbBpvGcJXII5n5SVC4BC6mcE4IDMooTtMB/aVJTtQmOXbqaFm/zZhBSn1/IOW6diMJJukyzAjOVY7MeCHNnHha/gvD2x7fb5fGDz2H4VvlyoLw5uKe0dXL+V53crUxOQybSkun776+f7vcN4+NP5fjh3Tttkbr/jkh1FcTdqUJZKspyWS1KtSzbJSw4neOb7Kr65gOObZs2zGGDOXgLVEy2wYjea2OO08JMeYfsYRi/hfVsso8Rw7K2mOB+nFBeaT2NP1CpyoQxeanXl2IhfC6qeohl9tRO58l4pP4BsNJLF38GAAA=";
    private const string OracleGzip = "H4sIAAAAAAACA31XTW/bOBC9768QeKZSkfr23uIWaQ7bGnGCHoIeZJt2iJVMQaKTLYr89x1KQze2SMGxY/E9zbwZPcnD32RbV6de9GTxTPKbBF7xp8dqU4uCUFxIxoW+DFkEi8VNeROTn5TsWmlOyzllSQLHe1lr0T2oN1j9TW6l7leiW6qmVUdx1GTBMkqWqlYd4Gz4emqO8D2mZNWJndxq1QEC0OaXFubklfxP1GTB/6xAdLLI3imRO7Ig66fVKlx9uwvXT7fh6uHL5/vl4/eH8Ha1DO8evj+t7gHiEc8Yj/Iw4iBeNtVBuOUVqG7dVlugkM/iVW7FXVf9gvO+Cnl40YPWH3KnX0YRNRCOvSH/c/8ILNXJgzQlPRc0SyikpSzPoDXtkPWZJxEtzXFXva2rpq2HvkeUpymN6Pjfvj8eR1dH8GmCiINUQ7Zn0toGsuxTF23hOpU0zWkGr+gnneCMgDBLGKJNKNAtns7FiAmN4zlCQmjC5pOkQCnnKGwsBUh+xlgMUiIHYSxlhjCWMptkLGaWMhbjTcOxFObFsRA/AQthXhHcljJHwVL8abAQb4xqo14FoeDxgibw5+JsRA23KnBi7uXUYq8hFYW7glPupHTDbUfTwksq0O+Zx6wF+j2PfT4r0O4Fm4kAfS3KGRyaWuazGaCrLEpnKAzL8JisQK/nsdtjBVq9YDP4WMZchrGQOQYW4kvCbRnMh2MRXhyLYD4J3JYxw8AyvDlsEb4Q6HF4ivtMXliPA8dn8gI9nkVz/h09ztjkToCfCXQ345fmRMQ8Mfj1AxQx6CKLc9dZ0D2WpC4EusbS2B3PdCxjLoxZhZeuQQw1frQLIqjQgaBCZzzU6MRQ4yQiPytkE8TqmyJWH5tk4meFLswqnEa0+iZnod3MxHDlN4Oi0Qx65TSDjhZjMF657IPmyicO3NeVtu7KL31iIdOa4vqRZUHTnTJ2ngfN4RFzQomBSk9IaA+fzCUjyKzOy+tuQVT68cJbCHW6INTpDolK3SAqnQblZ51sClmVDsiqZNNs/KzTCVqdjqBW5fQ867c8u/bbAFvDAXxluAFGx8Hk7/TUaDnOJ4Zsq1Z0oVat+dUvYNkEvwQ3SmvVDFMBaM/+wE3V/Ss6CAvjTWmiQqkwBPdb1ZoBfH1qYZxuYJKv6mCcw6v672DckwRt1VWNMN8OnTq18ngI5HEnWgEfRx2ofTBsDALYOdwE31TwInt4NMvtECs4tb3uRNUE26oXwdY8ufUNjPuvsoddBMzfWRwVoBPKAUVvnToebtuWXU/459kd3olnJZoybMilOh11n3OzexnUDvuc/rTptdQnLXbhXnXh+XfFoLB1SmHzpBqpww9TVYi7oJgn7+9//Q/xmoOQAw4AAA==";
    private static readonly byte[] Samples = [0,255,0,0,255,255,255,0,0,255,255,0,0,0,255,255,0,255];
    private static readonly byte[] IgnoredSamples = [0,255,255,0,255,254,255,255,0,255,254,255,0,0,255,254,255,255];
    private static readonly int[] Origins = [8,64,120,176];

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void PredictorGroupingIsIndependentOfImageBitDepth(int dpi)
    {
        byte[] pdf = Expand(PdfGzip, PdfHash);
        byte[] oracleBytes = Expand(OracleGzip, OracleHash);
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        int scale = dpi / 72, width = 240 * scale, height = 96 * scale;
        JsonElement regions = oracle.RootElement.GetProperty("regions");
        Assert.Equal((0, 6308 * scale * scale), Score(Model(scale, 0), width, height, scale, regions));
        Assert.Equal((252 * scale * scale, 6308 * scale * scale), Score(Model(scale, 1), width, height, scale, regions));
        Assert.Equal((324 * scale * scale, 6308 * scale * scale), Score(Model(scale, 2), width, height, scale, regions));
        var options = new PdfRenderOptions { Dpi = dpi, FirstPage = 0, PageCount = 1, Annotations = PdfAnnotationRendering.None };
        var configuration = new ImageConfiguration().Add(new PdfFormat(options));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        Assert.Equal(width, image.Width);
        Assert.Equal(height, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
        Assert.Equal((0, 6308 * scale * scale), Score(pixels, width, height, scale, regions));
        TestContext.Current.TestOutputHelper!.WriteLine($"GRADED dpi={dpi} pixels={6308 * scale * scale} wrong=0 ignoredModel={252 * scale * scale} omittedModel={324 * scale * scale}");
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
                for (int col = 0; col < 6; col++)
                {
                    byte g = panel == 0 && wrongModel == 1 ? IgnoredSamples[row * 6 + col] : Samples[row * 6 + col];
                    if (panel == 0 && wrongModel == 2) g = 255;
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

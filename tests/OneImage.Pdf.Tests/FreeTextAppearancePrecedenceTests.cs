// SPDX-License-Identifier: MIT
// Original vector glyph and independent flat controls.
// ISO32000-1:2008 12.5.6.6 Table174: AP takes precedence over DA.
// Narrow PDFium freetext_annotation_with_ap.in association; no suite parity.
using System;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

public sealed class FreeTextAppearancePrecedenceTests
{
    private const string PdfHash = "623f6cdbec217e42fafb0497d712ddf98eef2d2f6c95a18e94af7cb58c54c7f8";
    private const string OracleHash = "db797bd1cdbc83de11f21ef994d3be7699b5bfc0ea84fd12398717db8e6538f6";
    private const string PdfGzip = "H4sIAAAAAAACA61UzW7bMAy++yl4CdAdVku2/BOgKNC09WXpmqUGOiDowY2V1EVjFbKKdXvJHfYG24uMlPyTzRkwDEsCxfxEkR8/kZ4sLrK3/DjxJt9/fP3mcWCg7h+9kxPw88/PEvzzwhRPagv+otjKBgJ0WIJ/ttYqU3oH5JhV8qlsYHUH/sXSIao27oFDak+cnvY/T9Yl5QhGuVwK/11F0UI6hyHP1QsG43sHw4MHadUSXVuKV7Ksipl6hRVDIBAMeMAonlbPB+ClMoWRCPlL2agXvUYmmAAZI4PaYOAGRFt8XSu0VpE1Y8dzoCcGeuDPZb01DxALcmiMlsXOisxAb4EnMRCBGHmAlsCnAdlhgKKhufHIj5Nn2n4tSonaUG3KaKSI5Qj+zcu9sXampczlK0ILCF0ZS7k2sOKWAvKLBaqQYY1DvUfzN3ilZ3BE94he+QY6RrjxgcSaKV1K7cQkGWc39t5v0STpzhbWfA/J0AUd6fjfSU+dbuLvWXOr+H9gnYxYf7y+fyRWe7xpMuxqPTgm6DtOpHjZmPKqMLpCjLeSOiK/9N4fx6jrquRgV81y2K8817SsafkEnOHfF3puYC8z5DsrW/4Il/mB/kpHRVtqQ8UEhqhYsZM2ud0fisYRwx5jVCFtdLUfM+bSdw80ng+FXmi1dgrMYdrV7V/Wa1VW9RYGFj3kX1SbjcTxJ+lWOFb+/M4eyirdGIoJFiz2jNuqNA/oTeTuxmM/XPn0wEBHyb70VJ77dpVCye30itbEwRXWKcU1cMChSX7VksaeM4/1H4ijKIxgAz3GceDtTt1jPAjHWMpGWBhOR5iIxAiLw3GOlCe/Y5zFwQgL8aXSY0YX1ZPUtnduqi84DvSOVcrY1ls6GQttbOVcBMKbTC6vM+8nOMF/CZoGAAA=";
    private const string OracleBase64 = "eyJhbm5vdGF0aW9ucyI6Im9uOyBvZmYgbmVnYXRpdmUgY29udHJvbCBsZWF2ZXMgYW5ub3RhdGVkIHBhaW50IHdoaXRlIGFuZCBwYWdlIGNvbnRyb2xzIHVuY2hhbmdlZCIsImNhc2UiOiJJU08tQU5OT1QtRlJFRVRFWFQtQVAtREEtUFJFQ0VERU5DRS0wMSIsImNsYXVzZXMiOlsiSVNPMzIwMDAtMToyMDA4IDEyLjUuNi42IFRhYmxlMTc0IERBIiwiMTIuNS41IiwiOS42LjUgb3JpZ2luYWwgVHlwZTMiXSwiY29vcmRpbmF0ZXMiOiJQREYgeCByaWdodC95IHVwOyBldmVyeSBwaXhlbCBjZW50ZXIgaW4gZWFjaCBkZWNsYXJlZCBpbnRlcmlvciByZWN0YW5nbGU7IFJHQiBleGFjdCIsImRwaXMiOls3MiwxNDRdLCJsaWNlbnNlIjoiTUlUIiwibmVnYXRpdmVfbW9kZWxzIjpbIlJlcGxhY2UgYmx1ZS1kYSBBUCByZWQgd2l0aCBEQSBibHVlIiwiUmVwbGFjZSBncmVlbi1kYSBBUCByZWQgd2l0aCBEQSBncmVlbiIsIk9taXQgYW5ub3RhdGlvbnMiXSwicGFnZSI6WzI0MCwxMjBdLCJyZWdpb25zIjpbeyJhbm5vdGF0aW9uX3BhaW50Ijp0cnVlLCJpZCI6ImJsdWUtZGEvc3RlbSIsInJlY3QiOlsyMCw0NCw4LDE2XSwicmdiIjpbMjU1LDAsMF19LHsiYW5ub3RhdGlvbl9wYWludCI6dHJ1ZSwiaWQiOiJibHVlLWRhL2Zvb3QiLCJyZWN0IjpbMzYsNDIsMjAsNF0sInJnYiI6WzI1NSwwLDBdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6ImJsdWUtZGEvY291bnRlciIsInJlY3QiOlszNiw1MiwyMCw4XSwicmdiIjpbMjU1LDI1NSwyNTVdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6ImJsdWUtZGEvbGVmdCIsInJlY3QiOlsxMCw0OCwzLDhdLCJyZ2IiOlsyNTUsMjU1LDI1NV19LHsiYW5ub3RhdGlvbl9wYWludCI6ZmFsc2UsImlkIjoiYmx1ZS1kYS9yaWdodCIsInJlY3QiOls2OCw0OCwzLDhdLCJyZ2IiOlsyNTUsMjU1LDI1NV19LHsiYW5ub3RhdGlvbl9wYWludCI6ZmFsc2UsImlkIjoiYmx1ZS1kYS9hYm92ZSIsInJlY3QiOlszMiw2OCwxNiw0XSwicmdiIjpbMjU1LDI1NSwyNTVdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6ImJsdWUtZGEvdW5kZXIiLCJyZWN0IjpbMzIsMzIsMTYsNF0sInJnYiI6WzI1NSwyNTUsMjU1XX0seyJhbm5vdGF0aW9uX3BhaW50Ijp0cnVlLCJpZCI6ImdyZWVuLWRhL3N0ZW0iLCJyZWN0IjpbMTAwLDQ0LDgsMTZdLCJyZ2IiOlsyNTUsMCwwXX0seyJhbm5vdGF0aW9uX3BhaW50Ijp0cnVlLCJpZCI6ImdyZWVuLWRhL2Zvb3QiLCJyZWN0IjpbMTE2LDQyLDIwLDRdLCJyZ2IiOlsyNTUsMCwwXX0seyJhbm5vdGF0aW9uX3BhaW50IjpmYWxzZSwiaWQiOiJncmVlbi1kYS9jb3VudGVyIiwicmVjdCI6WzExNiw1MiwyMCw4XSwicmdiIjpbMjU1LDI1NSwyNTVdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6ImdyZWVuLWRhL2xlZnQiLCJyZWN0IjpbOTAsNDgsMyw4XSwicmdiIjpbMjU1LDI1NSwyNTVdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6ImdyZWVuLWRhL3JpZ2h0IiwicmVjdCI6WzE0OCw0OCwzLDhdLCJyZ2IiOlsyNTUsMjU1LDI1NV19LHsiYW5ub3RhdGlvbl9wYWludCI6ZmFsc2UsImlkIjoiZ3JlZW4tZGEvYWJvdmUiLCJyZWN0IjpbMTEyLDY4LDE2LDRdLCJyZ2IiOlsyNTUsMjU1LDI1NV19LHsiYW5ub3RhdGlvbl9wYWludCI6ZmFsc2UsImlkIjoiZ3JlZW4tZGEvdW5kZXIiLCJyZWN0IjpbMTEyLDMyLDE2LDRdLCJyZ2IiOlsyNTUsMjU1LDI1NV19LHsiYW5ub3RhdGlvbl9wYWludCI6ZmFsc2UsImlkIjoiZmxhdC9zdGVtIiwicmVjdCI6WzE4MCw0NCw4LDE2XSwicmdiIjpbMjU1LDAsMF19LHsiYW5ub3RhdGlvbl9wYWludCI6ZmFsc2UsImlkIjoiZmxhdC9mb290IiwicmVjdCI6WzE5Niw0MiwyMCw0XSwicmdiIjpbMjU1LDAsMF19LHsiYW5ub3RhdGlvbl9wYWludCI6ZmFsc2UsImlkIjoiZmxhdC9jb3VudGVyIiwicmVjdCI6WzE5Niw1MiwyMCw4XSwicmdiIjpbMjU1LDI1NSwyNTVdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6ImZsYXQvbGVmdCIsInJlY3QiOlsxNzAsNDgsMyw4XSwicmdiIjpbMjU1LDI1NSwyNTVdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6ImZsYXQvcmlnaHQiLCJyZWN0IjpbMjI4LDQ4LDMsOF0sInJnYiI6WzI1NSwyNTUsMjU1XX0seyJhbm5vdGF0aW9uX3BhaW50IjpmYWxzZSwiaWQiOiJmbGF0L2Fib3ZlIiwicmVjdCI6WzE5Miw2OCwxNiw0XSwicmdiIjpbMjU1LDI1NSwyNTVdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6ImZsYXQvdW5kZXIiLCJyZWN0IjpbMTkyLDMyLDE2LDRdLCJyZ2IiOlsyNTUsMjU1LDI1NV19LHsiYW5ub3RhdGlvbl9wYWludCI6ZmFsc2UsImlkIjoicGFnZS1ibHVlIiwicmVjdCI6WzEwLDEwLDQsNF0sInJnYiI6WzAsMCwyNTVdfSx7ImFubm90YXRpb25fcGFpbnQiOmZhbHNlLCJpZCI6InBhcGVyIiwicmVjdCI6WzIyOCwxMDAsOCw4XSwicmdiIjpbMjU1LDI1NSwyNTVdfV0sInJvdGF0aW9uIjowLCJ0b2xlcmFuY2UiOjB9Cg==";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void ExplicitNormalAppearanceOverridesConflictingDefaultColors(int dpi)
    {
        byte[] pdf = Inflate(PdfGzip);
        Assert.Equal(1690, pdf.Length);
        Assert.Equal(PdfHash, Hash(pdf));
        byte[] oracleBytes = Convert.FromBase64String(OracleBase64);
        Assert.Equal(OracleHash, Hash(oracleBytes));
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        JsonElement regions = oracle.RootElement.GetProperty("regions");
        Assert.Equal(23, regions.GetArrayLength());
        int scale = dpi / 72, width = 240 * scale, height = 120 * scale;
        int visits = 1712 * scale * scale;
        var flat = new Rgba32[width * height];
        Array.Fill(flat, new Rgba32(255, 255, 255, 255));
        foreach (int x in new[] { 16, 96, 176 })
        {
            PaintL(flat, width, height, scale, x, new Rgba32(255, 0, 0, 255));
        }
        Paint(flat, width, height, scale, 8, 8, 8, 8, new Rgba32(0, 0, 255, 255));
        Assert.Equal((0, visits), Score(flat, width, height, scale, regions, false));

        var blueDefault = (Rgba32[])flat.Clone();
        PaintL(blueDefault, width, height, scale, 16, new Rgba32(0, 0, 255, 255));
        Assert.Equal((208 * scale * scale, visits), Score(blueDefault, width, height, scale, regions, false));
        var greenDefault = (Rgba32[])flat.Clone();
        PaintL(greenDefault, width, height, scale, 96, new Rgba32(0, 255, 0, 255));
        Assert.Equal((208 * scale * scale, visits), Score(greenDefault, width, height, scale, regions, false));

        var omitted = (Rgba32[])flat.Clone();
        PaintL(omitted, width, height, scale, 16, new Rgba32(255, 255, 255, 255));
        PaintL(omitted, width, height, scale, 96, new Rgba32(255, 255, 255, 255));
        Assert.Equal((416 * scale * scale, visits), Score(omitted, width, height, scale, regions, false));
        Assert.Equal((0, visits), Score(omitted, width, height, scale, regions, true));

        foreach (bool annotationsOff in new[] { false, true })
        {
            var options = new PdfRenderOptions
            {
                Dpi = dpi, FirstPage = 0, PageCount = 1,
                Annotations = annotationsOff ? PdfAnnotationRendering.None : PdfAnnotationRendering.View,
            };
            var configuration = new ImageConfiguration().Add(new PdfFormat(options));
            Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
            Assert.Equal(width, image.Width);
            Assert.Equal(height, image.Height);
            Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
            Assert.Equal((0, visits), Score(pixels, width, height, scale, regions, annotationsOff));
            if (annotationsOff)
            {
                Assert.Equal((416 * scale * scale, visits), Score(pixels, width, height, scale, regions, false));
            }
            TestContext.Current.TestOutputHelper!.WriteLine($"GRADED dpi={dpi} annotationsOff={annotationsOff} pixels={visits} wrong=0");
        }

        foreach (string assemblyName in new[] { "OneImage", "OneImage.Pdf", "OnePdf", "OnePdf.Fonts" })
        {
            System.Reflection.Assembly assembly = System.Reflection.Assembly.Load(assemblyName);
            TestContext.Current.TestOutputHelper!.WriteLine($"LOADED {assemblyName} {Hash(File.ReadAllBytes(assembly.Location))}");
        }
    }

    private static (int Wrong, int Visits) Score(Rgba32[] pixels, int width, int height, int scale, JsonElement regions, bool annotationsOff)
    {
        Assert.Equal(width * height, pixels.Length);
        int wrong = 0, visits = 0;
        foreach (JsonElement region in regions.EnumerateArray())
        {
            JsonElement rect = region.GetProperty("rect"), rgb = region.GetProperty("rgb");
            int left = rect[0].GetInt32() * scale, bottom = rect[1].GetInt32() * scale;
            int right = left + (rect[2].GetInt32() * scale), top = bottom + (rect[3].GetInt32() * scale);
            bool blank = annotationsOff && region.GetProperty("annotation_paint").GetBoolean();
            byte r = blank ? (byte)255 : rgb[0].GetByte();
            byte g = blank ? (byte)255 : rgb[1].GetByte();
            byte b = blank ? (byte)255 : rgb[2].GetByte();
            for (int y = bottom; y < top; y++)
            {
                for (int x = left; x < right; x++)
                {
                    Rgba32 p = pixels[((height - 1 - y) * width) + x];
                    visits++;
                    if (p.R != r || p.G != g || p.B != b || p.A != 255)
                    {
                        wrong++;
                    }
                }
            }
        }
        return (wrong, visits);
    }

    private static void PaintL(Rgba32[] pixels, int width, int height, int scale, int x, Rgba32 color)
    {
        Paint(pixels, width, height, scale, x, 40, 16, 24, color);
        Paint(pixels, width, height, scale, x + 16, 40, 32, 8, color);
    }

    private static void Paint(Rgba32[] pixels, int width, int height, int scale, int left, int bottom, int w, int h, Rgba32 color)
    {
        for (int y = bottom * scale; y < (bottom + h) * scale; y++)
        {
            for (int x = left * scale; x < (left + w) * scale; x++)
            {
                pixels[((height - 1 - y) * width) + x] = color;
            }
        }
    }

    private static byte[] Inflate(string encoded)
    {
        using var input = new MemoryStream(Convert.FromBase64String(encoded));
        using var gzip = new GZipStream(input, CompressionMode.Decompress);
        using var output = new MemoryStream();
        gzip.CopyTo(output);
        return output.ToArray();
    }

    private static string Hash(byte[] bytes) => Convert.ToHexStringLower(SHA256.HashData(bytes));
}

// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Original PDF corpus contributors
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// ISO 32000-1:2008 8.5.3.1/8.5.2.1: zero-opacity S still consumes the current path.
// Exact opaque RGB interiors; independent flat geometry; no external assets.
public sealed class ZeroAlphaStrokePathConsumptionTests
{
    private const string Pdf = "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgWmVyby1vcGFjaXR5IHN0cm9rZSBjb25zdW1lcyB0aGUgY3VycmVudCBwYXRoCjEgMCBvYmoKPDwgL1R5cGUgL0NhdGFsb2cgL1BhZ2VzIDIgMCBSID4+CmVuZG9iagoyIDAgb2JqCjw8IC9UeXBlIC9QYWdlcyAvQ291bnQgMSAvS2lkcyBbMyAwIFJdID4+CmVuZG9iagozIDAgb2JqCjw8IC9UeXBlIC9QYWdlIC9QYXJlbnQgMiAwIFIgL01lZGlhQm94IFswIDAgODk2IDEyOF0gL1Jlc291cmNlcyA8PCAvRXh0R1N0YXRlIDw8IC9IaWRkZW5TdHJva2UgNSAwIFIgL09wYXF1ZSA2IDAgUiA+PiA+PiAvQ29udGVudHMgNCAwIFIgPj4KZW5kb2JqCjQgMCBvYmoKPDwgIC9MZW5ndGggNDExID4+CnN0cmVhbQovT3BhcXVlIGdzIDAgRyAwIGcgMTYgdyAwIEogMCBqIDEwIE0gW10gMCBkCi9IaWRkZW5TdHJva2UgZ3MgMjQgNjQgbSA4MCA2NCBsIFMKL09wYXF1ZSBncwoxMjggNjQgbSAxODQgNjQgbCBTCi9PcGFxdWUgZ3MgMCBHIDAgZyAxNiB3IDAgSiAwIGogMTAgTSBbXSAwIGQKL0hpZGRlblN0cm9rZSBncyAyNDggNjQgbSAzMDQgNjQgbCBuCi9PcGFxdWUgZ3MKMzUyIDY0IG0gNDA4IDY0IGwgUwovT3BhcXVlIGdzIDAgRyAwIGcgMTYgdyAwIEogMCBqIDEwIE0gW10gMCBkCi9IaWRkZW5TdHJva2UgZ3MgNDcyIDY0IG0gNTI4IDY0IGwgUwovT3BhcXVlIGdzCi9PcGFxdWUgZ3MgMCBHIDAgZyAxNiB3IDAgSiAwIGogMTAgTSBbXSAwIGQKMCBnIDgwMCA1NiA1NiAxNiByZSBmCi9PcGFxdWUgZ3MgMCBnIDg4MCAxMTIgOCA4IHJlIGYKZW5kc3RyZWFtCmVuZG9iago1IDAgb2JqCjw8IC9UeXBlIC9FeHRHU3RhdGUgL0NBIDAgL2NhIDEgL0JNIC9Ob3JtYWwgL0FJUyBmYWxzZSA+PgplbmRvYmoKNiAwIG9iago8PCAvVHlwZSAvRXh0R1N0YXRlIC9DQSAxIC9jYSAxIC9CTSAvTm9ybWFsIC9BSVMgZmFsc2UgPj4KZW5kb2JqCnhyZWYKMCA3CjAwMDAwMDAwMDAgNjU1MzUgZiAKMDAwMDAwMDA3MCAwMDAwMCBuIAowMDAwMDAwMTE5IDAwMDAwIG4gCjAwMDAwMDAxNzYgMDAwMDAgbiAKMDAwMDAwMDMzMSAwMDAwMCBuIAowMDAwMDAwNzk0IDAwMDAwIG4gCjAwMDAwMDA4NjcgMDAwMDAgbiAKdHJhaWxlcgo8PCAvU2l6ZSA3IC9Sb290IDEgMCBSID4+CnN0YXJ0eHJlZgo5NDAKJSVFT0YK";
    private const string Oracle = "ewogICJ3aWR0aCI6IDg5NiwKICAiaGVpZ2h0IjogMTI4LAogICJyZWdpb25zIjogWwogICAgewogICAgICAiaWQiOiAic3ViamVjdC9jb25zdW1lZC1vbGQtcGF0aCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDMyLAogICAgICAgIDYwLAogICAgICAgIDQwLAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9uZXctb3BhcXVlLXBhdGgiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMzYsCiAgICAgICAgNjAsCiAgICAgICAgNDAsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L2JldHdlZW4tcGF0aHMiLAogICAgICAicmVjdCI6IFsKICAgICAgICA5NiwKICAgICAgICA1NiwKICAgICAgICAxNiwKICAgICAgICAxNgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L2JlZm9yZS1vbGQtc3RhcnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMiwKICAgICAgICA2MCwKICAgICAgICA4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9hZnRlci1uZXctZW5kIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTkyLAogICAgICAgIDYwLAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L2Fib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjQsCiAgICAgICAgODQsCiAgICAgICAgMTYwLAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0LAogICAgICAgIDM2LAogICAgICAgIDE2MCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogIm4tY29udHJvbC9jb25zdW1lZC1vbGQtcGF0aCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI1NiwKICAgICAgICA2MCwKICAgICAgICA0MCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogIm4tY29udHJvbC9uZXctb3BhcXVlLXBhdGgiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzNjAsCiAgICAgICAgNjAsCiAgICAgICAgNDAsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJuLWNvbnRyb2wvYmV0d2Vlbi1wYXRocyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDMyMCwKICAgICAgICA1NiwKICAgICAgICAxNiwKICAgICAgICAxNgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJuLWNvbnRyb2wvYmVmb3JlLW9sZC1zdGFydCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIzNiwKICAgICAgICA2MCwKICAgICAgICA4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAibi1jb250cm9sL2FmdGVyLW5ldy1lbmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MTYsCiAgICAgICAgNjAsCiAgICAgICAgOCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogIm4tY29udHJvbC9hYm92ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0OCwKICAgICAgICA4NCwKICAgICAgICAxNjAsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJuLWNvbnRyb2wvYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNDgsCiAgICAgICAgMzYsCiAgICAgICAgMTYwLAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiaXNvbGF0ZWQtemVyby1jb250cm9sL2NvbnN1bWVkLW9sZC1wYXRoIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDgwLAogICAgICAgIDYwLAogICAgICAgIDQwLAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiaXNvbGF0ZWQtemVyby1jb250cm9sL25ldy1vcGFxdWUtcGF0aCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDU4NCwKICAgICAgICA2MCwKICAgICAgICA0MCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImlzb2xhdGVkLXplcm8tY29udHJvbC9iZXR3ZWVuLXBhdGhzIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNTQ0LAogICAgICAgIDU2LAogICAgICAgIDE2LAogICAgICAgIDE2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImlzb2xhdGVkLXplcm8tY29udHJvbC9iZWZvcmUtb2xkLXN0YXJ0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDYwLAogICAgICAgIDYwLAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJpc29sYXRlZC16ZXJvLWNvbnRyb2wvYWZ0ZXItbmV3LWVuZCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDY0MCwKICAgICAgICA2MCwKICAgICAgICA4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiaXNvbGF0ZWQtemVyby1jb250cm9sL2Fib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDcyLAogICAgICAgIDg0LAogICAgICAgIDE2MCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImlzb2xhdGVkLXplcm8tY29udHJvbC9iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQ3MiwKICAgICAgICAzNiwKICAgICAgICAxNjAsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2NvbnN1bWVkLW9sZC1wYXRoIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNzA0LAogICAgICAgIDYwLAogICAgICAgIDQwLAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9uZXctb3BhcXVlLXBhdGgiLAogICAgICAicmVjdCI6IFsKICAgICAgICA4MDgsCiAgICAgICAgNjAsCiAgICAgICAgNDAsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2JldHdlZW4tcGF0aHMiLAogICAgICAicmVjdCI6IFsKICAgICAgICA3NjgsCiAgICAgICAgNTYsCiAgICAgICAgMTYsCiAgICAgICAgMTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9iZWZvcmUtb2xkLXN0YXJ0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNjg0LAogICAgICAgIDYwLAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2FmdGVyLW5ldy1lbmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA4NjQsCiAgICAgICAgNjAsCiAgICAgICAgOCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICA2OTYsCiAgICAgICAgODQsCiAgICAgICAgMTYwLAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDY5NiwKICAgICAgICAzNiwKICAgICAgICAxNjAsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJwYWdlL29yaWVudGF0aW9uIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgODgyLAogICAgICAgIDExNCwKICAgICAgICA0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9CiAgXQp9Cg==";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.5.3.1")]
    public void InvisibleStrokeConsumesPathBeforeFollowingOpaqueStroke(int dpi)
    {
        byte[] pdf = Decode(Pdf, "cee9632035a89b634b746c4018760fbbd6ea58c32df29be4d4a070dc87c98fa8");
        byte[] oracleBytes = Decode(Oracle, "9d33dbf70534730e17720c0e2a683ffd5fc5d556b0466bbd4959ab7799f8d5f2");
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        int scale = dpi / 72;
        var options = new PdfRenderOptions
        {
            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,
            Annotations = PdfAnnotationRendering.View, GenerateAppearances = false,
            Background = new Rgba32(255, 255, 255, 255)
        };
        var configuration = new ImageConfiguration().Add(new PdfFormat(options));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        Assert.Equal(896 * scale, image.Width);
        Assert.Equal(128 * scale, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
        int wrong = 0, visits = 0;
        foreach (JsonElement probe in oracle.RootElement.GetProperty("regions").EnumerateArray())
        {
            JsonElement r = probe.GetProperty("rect"), rgb = probe.GetProperty("rgb");
            int left = r[0].GetInt32() * scale, bottom = r[1].GetInt32() * scale;
            int right = left + r[2].GetInt32() * scale, top = bottom + r[3].GetInt32() * scale;
            for (int y = bottom; y < top; y++)
            for (int x = left; x < right; x++)
            {
                Rgba32 value = pixels[((image.Height - 1 - y) * image.Width) + x];
                visits++;
                if (value.R != rgb[0].GetByte() || value.G != rgb[1].GetByte() || value.B != rgb[2].GetByte() || value.A != 255) wrong++;
            }
        }
        int expectedVisits = 14352;
        Assert.Equal(expectedVisits * scale * scale, visits);
        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={dpi} probes={visits} wrong={wrong}");
        Capture(pixels, image.Width, image.Height, dpi);
        Assert.Equal(0, wrong);
    }

    private static byte[] Decode(string text, string expectedSha256)
    {
        byte[] bytes = Convert.FromBase64String(text);
        Assert.Equal(expectedSha256, Convert.ToHexStringLower(SHA256.HashData(bytes)));
        return bytes;
    }

    private static void Capture(Rgba32[] pixels, int width, int height, int dpi)
    {
        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");
        if (string.IsNullOrWhiteSpace(folder)) return;
        Directory.CreateDirectory(folder);
        byte[] rgba = new byte[pixels.Length * 4];
        for (int i = 0; i < pixels.Length; i++)
        {
            rgba[i * 4] = pixels[i].R; rgba[(i * 4) + 1] = pixels[i].G;
            rgba[(i * 4) + 2] = pixels[i].B; rgba[(i * 4) + 3] = pixels[i].A;
        }
        string name = "zero-alpha-stroke-consumes-path" + "-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

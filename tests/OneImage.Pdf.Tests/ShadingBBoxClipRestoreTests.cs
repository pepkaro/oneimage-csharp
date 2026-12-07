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

// ISO 32000-1:2008 8.7.4.3 Table78: shading BBox adds a temporary clip, preserving the prior clip.
// Exact opaque black/white interiors; independent flat geometry; no external assets.
public sealed class ShadingBBoxClipRestoreTests
{
    private const string Pdf = "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgc2hhZGluZyBCQm94IHJlc3RvcmVzIHRoZSBwcmlvciBjbGlwCjEgMCBvYmoKPDwgL1R5cGUgL0NhdGFsb2cgL1BhZ2VzIDIgMCBSID4+CmVuZG9iagoyIDAgb2JqCjw8IC9UeXBlIC9QYWdlcyAvQ291bnQgMSAvS2lkcyBbMyAwIFJdID4+CmVuZG9iagozIDAgb2JqCjw8IC9UeXBlIC9QYWdlIC9QYXJlbnQgMiAwIFIgL01lZGlhQm94IFswIDAgNDE2IDE2MF0gL0Nyb3BCb3ggWzAgMCA0MTYgMTYwXSAvUmVzb3VyY2VzIDw8IC9TaGFkaW5nIDw8IC9TaDAgNSAwIFIgPj4gPj4gL0NvbnRlbnRzIDQgMCBSID4+CmVuZG9iago0IDAgb2JqCjw8IC9MZW5ndGggMjA0ID4+CnN0cmVhbQpxCjE2IDI0IDE2MCAxMTIgcmUgVyBuCjAgZyAwIEcgMTIgdyAwIEoKL1NoMCBzaAowIDMyIDE5MiAxMiByZSBmCjAgMTI0IG0gMTkyIDEyNCBsIFMKMTY4IDAgOCAxNjAgcmUgZgpRCnEKMCBnCjI1NiA1NiA5NiA0OCByZSBmCjIyNCAzMiAxNjAgMTIgcmUgZgoyMjQgMTE4IDE2MCAxMiByZSBmCjM3NiAyNCA4IDExMiByZSBmCjQwMCAxNDQgNiA2IHJlIGYKUQplbmRzdHJlYW0KZW5kb2JqCjUgMCBvYmoKPDwgL1NoYWRpbmdUeXBlIDIgL0NvbG9yU3BhY2UgL0RldmljZVJHQiAvQ29vcmRzIFs0OCA1NiAxNDQgNTZdIC9FeHRlbmQgW3RydWUgdHJ1ZV0gL0JCb3ggWzQ4IDU2IDE0NCAxMDRdIC9GdW5jdGlvbiA8PCAvRnVuY3Rpb25UeXBlIDIgL0RvbWFpbiBbMCAxXSAvQzAgWzAgMCAwXSAvQzEgWzAgMCAwXSAvTiAxID4+ID4+CmVuZG9iagp4cmVmCjAgNgowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwNjEgMDAwMDAgbiAKMDAwMDAwMDExMCAwMDAwMCBuIAowMDAwMDAwMTY3IDAwMDAwIG4gCjAwMDAwMDAzMjAgMDAwMDAgbiAKMDAwMDAwMDU3NCAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDYgL1Jvb3QgMSAwIFIgPj4Kc3RhcnR4cmVmCjc3MwolJUVPRgo=";
    private const string Oracle = "ewogICJpZCI6ICJJU08tU0gtQkJPWC1SRVNUT1JFLTAxIiwKICAibGljZW5zZSI6ICJNSVQiLAogICJjbGF1c2UiOiAiSVNPIDMyMDAwLTE6MjAwOCA4LjcuNC4zIFRhYmxlNzggQkJveDsgOC43LjQuMiIsCiAgIndpZHRoIjogNDE2LAogICJoZWlnaHQiOiAxNjAsCiAgImNvb3JkaW5hdGVzIjogIlBERiBwb2ludHMgYm90dG9tLWxlZnQiLAogICJyZWdpb25zIjogWwogICAgewogICAgICAiaWQiOiAic3ViamVjdC9zaGFkaW5nLWNlbnRlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDU2LAogICAgICAgIDY0LAogICAgICAgIDgwLAogICAgICAgIDMyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvbGF0ZXItZmlsbCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0LAogICAgICAgIDM0LAogICAgICAgIDEzNiwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvbGF0ZXItc3Ryb2tlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjQsCiAgICAgICAgMTIwLAogICAgICAgIDEzNiwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvbGF0ZXItdmVydGljYWwiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNzAsCiAgICAgICAgMjYsCiAgICAgICAgNCwKICAgICAgICAxMDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9vbGQtY2xpcC1sZWZ0LWZpbGwiLAogICAgICAicmVjdCI6IFsKICAgICAgICA4LAogICAgICAgIDM0LAogICAgICAgIDQsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L29sZC1jbGlwLXJpZ2h0LWZpbGwiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxODQsCiAgICAgICAgMzQsCiAgICAgICAgNCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3Qvb2xkLWNsaXAtbGVmdC1zdHJva2UiLAogICAgICAicmVjdCI6IFsKICAgICAgICA4LAogICAgICAgIDEyMCwKICAgICAgICA0LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9vbGQtY2xpcC1yaWdodC1zdHJva2UiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxODQsCiAgICAgICAgMTIwLAogICAgICAgIDQsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L29sZC1jbGlwLXRvcCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE3MCwKICAgICAgICAxNDAsCiAgICAgICAgNCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3Qvb2xkLWNsaXAtYm90dG9tIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTcwLAogICAgICAgIDgsCiAgICAgICAgNCwKICAgICAgICAxMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L2dhcC1iZWxvdy1zaGFkaW5nIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNTYsCiAgICAgICAgNDgsCiAgICAgICAgODAsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L2dhcC1hYm92ZS1zaGFkaW5nIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNTYsCiAgICAgICAgMTA4LAogICAgICAgIDgwLAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9nYXAtbGVmdC1zaGFkaW5nIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjQsCiAgICAgICAgNjQsCiAgICAgICAgMTYsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9nYXAtcmlnaHQtc2hhZGluZyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE1MiwKICAgICAgICA2NCwKICAgICAgICA4LAogICAgICAgIDMyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvc2hhZGluZy1jZW50ZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNjQsCiAgICAgICAgNjQsCiAgICAgICAgODAsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9sYXRlci1maWxsIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjMyLAogICAgICAgIDM0LAogICAgICAgIDEzNiwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvbGF0ZXItc3Ryb2tlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjMyLAogICAgICAgIDEyMCwKICAgICAgICAxMzYsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2xhdGVyLXZlcnRpY2FsIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzc4LAogICAgICAgIDI2LAogICAgICAgIDQsCiAgICAgICAgMTA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvb2xkLWNsaXAtbGVmdC1maWxsIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjE2LAogICAgICAgIDM0LAogICAgICAgIDQsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L29sZC1jbGlwLXJpZ2h0LWZpbGwiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzOTIsCiAgICAgICAgMzQsCiAgICAgICAgNCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvb2xkLWNsaXAtbGVmdC1zdHJva2UiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyMTYsCiAgICAgICAgMTIwLAogICAgICAgIDQsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L29sZC1jbGlwLXJpZ2h0LXN0cm9rZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDM5MiwKICAgICAgICAxMjAsCiAgICAgICAgNCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvb2xkLWNsaXAtdG9wIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzc4LAogICAgICAgIDE0MCwKICAgICAgICA0LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9vbGQtY2xpcC1ib3R0b20iLAogICAgICAicmVjdCI6IFsKICAgICAgICAzNzgsCiAgICAgICAgOCwKICAgICAgICA0LAogICAgICAgIDEyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvZ2FwLWJlbG93LXNoYWRpbmciLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNjQsCiAgICAgICAgNDgsCiAgICAgICAgODAsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2dhcC1hYm92ZS1zaGFkaW5nIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjY0LAogICAgICAgIDEwOCwKICAgICAgICA4MCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvZ2FwLWxlZnQtc2hhZGluZyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIzMiwKICAgICAgICA2NCwKICAgICAgICAxNiwKICAgICAgICAzMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2dhcC1yaWdodC1zaGFkaW5nIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzYwLAogICAgICAgIDY0LAogICAgICAgIDgsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAib3JpZW50YXRpb24tbWFya2VyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDAxLAogICAgICAgIDE0NSwKICAgICAgICA0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAicGFwZXItY29ybmVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNCwKICAgICAgICA0LAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0KICBdLAogICJtb2RlbF9jaGVja3MiOiB7CiAgICAiNzIiOiB7CiAgICAgICJ2aXNpdHMiOiAxMzY0OCwKICAgICAgIndyb25nIjogewogICAgICAgICJsaXRlcmFsIjogMCwKICAgICAgICAicGVybWFuZW50LWJib3giOiAyNjA4LAogICAgICAgICJyZXN0b3JlLXBhZ2UtaW5zdGVhZC1vZi1vbGQtY2xpcCI6IDIwOAogICAgICB9CiAgICB9LAogICAgIjE0NCI6IHsKICAgICAgInZpc2l0cyI6IDU0NTkyLAogICAgICAid3JvbmciOiB7CiAgICAgICAgImxpdGVyYWwiOiAwLAogICAgICAgICJwZXJtYW5lbnQtYmJveCI6IDEwNDMyLAogICAgICAgICJyZXN0b3JlLXBhZ2UtaW5zdGVhZC1vZi1vbGQtY2xpcCI6IDgzMgogICAgICB9CiAgICB9CiAgfSwKICAic2NvcGUiOiAiU2hhZGluZyBCQm94IGlzIHRlbXBvcmFyeTogZm9sbG93aW5nIGZpbGwvc3Ryb2tlIHVzZSB0aGUgb3JpZ2luYWwgY3VycmVudCBjbGlwLCBuZWl0aGVyIHRoZSBzaGFkaW5nIEJCb3ggbm9yIHRoZSBmdWxsIHBhZ2UuIE5vIGFscGhhLCBwYXR0ZXJuLCBncmFkaWVudCBwcmVjaXNpb24sIGJhc2ljIEJCb3ggb3IgZ2VuZXJpYyBjbGlwIGNyZWRpdC4iCn0K";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.7.4.3")]
    public void ShadingBBoxRestoresThePriorClip(int dpi)
    {
        byte[] pdf = Decode(Pdf, "2a0c5c7e673af1ae3e66696009ddc53f9375eb35288ad1c5a37785697e59aabd");
        byte[] oracleBytes = Decode(Oracle, "1436aa1d34d46bdc95d9c01ae16ccebd7d6c85bd31e8b35ee1db99115b0e39a3");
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
        Assert.Equal(416 * scale, image.Width);
        Assert.Equal(160 * scale, image.Height);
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
        int expectedVisits = 13648;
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
        string name = "sh-bbox-restore" + "-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

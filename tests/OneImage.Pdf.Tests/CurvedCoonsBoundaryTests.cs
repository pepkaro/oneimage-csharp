// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// ISO32000-1:2008 8.7.4.5.7/Table84: nonfolding Coons cubic boundary.
// Original MIT PDF; constant black patch, cubic path and flat guard controls.
public sealed class CurvedCoonsBoundaryTests
{
    private const string Pdf = "JVBERi0xLjcKJeLjz9MKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9Db3VudCAxIC9LaWRzIFszIDAgUl0gPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA0ODAgMTc2XSAvQ3JvcEJveCBbMCAwIDQ4MCAxNzZdIC9SZXNvdXJjZXMgPDwgL1NoYWRpbmcgPDwgL1BhdGNoIDUgMCBSID4+ID4+IC9Db250ZW50cyA0IDAgUiA+PgplbmRvYmoKNCAwIG9iago8PCAgL0xlbmd0aCAxMzYgPj4Kc3RyZWFtCnEgL1BhdGNoIHNoIFEKMCBnCjE4NCAyNCBtIDI4MCAyNCBsIDI4MCA5NiBsIDI0OCAxNDQgMjE2IDE0NCAxODQgOTYgYyAxODQgMjQgbCBoIGYKMzQ0IDI0IDk2IDcyIHJlIGYgMzY4IDk2IDQ4IDI0IHJlIGYKMTYgMTU2IDI0IDggcmUgZgoKZW5kc3RyZWFtCmVuZG9iago1IDAgb2JqCjw8IC9TaGFkaW5nVHlwZSA2IC9Db2xvclNwYWNlIC9EZXZpY2VHcmF5IC9CaXRzUGVyQ29vcmRpbmF0ZSA4IC9CaXRzUGVyQ29tcG9uZW50IDggL0JpdHNQZXJGbGFnIDggL0RlY29kZSBbMCAyNTUgMCAyNTUgMCAxXSAvTGVuZ3RoIDI5ID4+CnN0cmVhbQoAGBgYMBhIGGA4kFiQeGB4SHgweBhYGDgYAAAAAAplbmRzdHJlYW0KZW5kb2JqCnhyZWYKMCA2CjAwMDAwMDAwMDAgNjU1MzUgZiAKMDAwMDAwMDAxNSAwMDAwMCBuIAowMDAwMDAwMDY0IDAwMDAwIG4gCjAwMDAwMDAxMjEgMDAwMDAgbiAKMDAwMDAwMDI3NiAwMDAwMCBuIAowMDAwMDAwNDY0IDAwMDAwIG4gCnRyYWlsZXIKPDwgL1NpemUgNiAvUm9vdCAxIDAgUiA+PgpzdGFydHhyZWYKNjY0CiUlRU9GCg==";
    private const string Oracle = "ewogICJpZCI6ICJJU08tQ1VSVkVELUNPT05TLUJPVU5EQVJZLTAxIiwKICAibGljZW5zZSI6ICJNSVQiLAogICJ3aWR0aCI6IDQ4MCwKICAiaGVpZ2h0IjogMTc2LAogICJkcGlzIjogWwogICAgNzIsCiAgICAxNDQKICBdLAogICJ0b2xlcmFuY2UiOiAwLAogICJjb29yZGluYXRlcyI6ICJQREYgYm90dG9tLWxlZnQ7IGludGVnZXIgaGFsZi1vcGVuIGd1YXJkcyBzZXBhcmF0ZWQgZnJvbSBjdXJ2ZWQgZWRnZXM7IGZsYXQgY29udHJvbCBtYXRjaGVzIGRlY2xhcmVkIGd1YXJkcyBvbmx5IiwKICAicmVnaW9ucyI6IFsKICAgIHsKICAgICAgIm5hbWUiOiAiY29vbnMtcGF0Y2gvYmFzZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI4LAogICAgICAgIDI4LAogICAgICAgIDg4LAogICAgICAgIDY0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiY29vbnMtcGF0Y2gvY3VydmVkLWJ1bGdlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNTAsCiAgICAgICAgMTA0LAogICAgICAgIDQ0LAogICAgICAgIDEyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiY29vbnMtcGF0Y2gvYWJvdmUtdHJ1ZS1jdXJ2ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDYwLAogICAgICAgIDEzNiwKICAgICAgICAyNCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiY29vbnMtcGF0Y2gvbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDgsCiAgICAgICAgMjQsCiAgICAgICAgOCwKICAgICAgICAxMTIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJjb29ucy1wYXRjaC9yaWdodCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEyOCwKICAgICAgICAyNCwKICAgICAgICAxNiwKICAgICAgICAxMTIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJjb29ucy1wYXRjaC9iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0LAogICAgICAgIDgsCiAgICAgICAgOTYsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImNvb25zLXBhdGNoL2Fib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjQsCiAgICAgICAgMTQ4LAogICAgICAgIDk2LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJjdWJpYy1wYXRoL2Jhc2UiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxODgsCiAgICAgICAgMjgsCiAgICAgICAgODgsCiAgICAgICAgNjQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJjdWJpYy1wYXRoL2N1cnZlZC1idWxnZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIxMCwKICAgICAgICAxMDQsCiAgICAgICAgNDQsCiAgICAgICAgMTIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJjdWJpYy1wYXRoL2Fib3ZlLXRydWUtY3VydmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyMjAsCiAgICAgICAgMTM2LAogICAgICAgIDI0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJjdWJpYy1wYXRoL2xlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNjgsCiAgICAgICAgMjQsCiAgICAgICAgOCwKICAgICAgICAxMTIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJjdWJpYy1wYXRoL3JpZ2h0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjg4LAogICAgICAgIDI0LAogICAgICAgIDE2LAogICAgICAgIDExMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImN1YmljLXBhdGgvYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICAxODQsCiAgICAgICAgOCwKICAgICAgICA5NiwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiY3ViaWMtcGF0aC9hYm92ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE4NCwKICAgICAgICAxNDgsCiAgICAgICAgOTYsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYXQtZ3VhcmQtY29udHJvbC9iYXNlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzQ4LAogICAgICAgIDI4LAogICAgICAgIDg4LAogICAgICAgIDY0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC1ndWFyZC1jb250cm9sL2N1cnZlZC1idWxnZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDM3MCwKICAgICAgICAxMDQsCiAgICAgICAgNDQsCiAgICAgICAgMTIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJmbGF0LWd1YXJkLWNvbnRyb2wvYWJvdmUtdHJ1ZS1jdXJ2ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDM4MCwKICAgICAgICAxMzYsCiAgICAgICAgMjQsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYXQtZ3VhcmQtY29udHJvbC9sZWZ0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzI4LAogICAgICAgIDI0LAogICAgICAgIDgsCiAgICAgICAgMTEyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC1ndWFyZC1jb250cm9sL3JpZ2h0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDQ4LAogICAgICAgIDI0LAogICAgICAgIDE2LAogICAgICAgIDExMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYXQtZ3VhcmQtY29udHJvbC9iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDM0NCwKICAgICAgICA4LAogICAgICAgIDk2LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJmbGF0LWd1YXJkLWNvbnRyb2wvYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzNDQsCiAgICAgICAgMTQ4LAogICAgICAgIDk2LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJvcmllbnRhdGlvbi1tYXJrZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxOCwKICAgICAgICAxNTgsCiAgICAgICAgMjAsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogIm1hcmtlci1wYXBlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQ0LAogICAgICAgIDE1OCwKICAgICAgICAyMCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfQogIF0KfQo=";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.7.4.5.7")]
    public void CoonsPatchUsesItsCubicOuterBoundary(int dpi)
    {
        byte[] pdf = Decode(Pdf, "c0beff2b475a662e7bdc028a4b733794edca61c97027493d72b378aea8093dc8");
        byte[] oracleBytes = Decode(Oracle, "1590e644c7ec60c64212c98cff0738ff8b8bd0df0e3a207742846b4682272ccb");
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        int scale = dpi / 72;
        var options = new PdfRenderOptions
        {
            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,
            Annotations = PdfAnnotationRendering.None, GenerateAppearances = false,
            Background = new Rgba32(255, 255, 255, 255)
        };
        var configuration = new ImageConfiguration().Add(new PdfFormat(options));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        Assert.Equal(480 * scale, image.Width);
        Assert.Equal(176 * scale, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
        int visits = 0, wrong = 0;
        foreach (JsonElement p in oracle.RootElement.GetProperty("regions").EnumerateArray())
        {
            JsonElement r = p.GetProperty("rect"), rgb = p.GetProperty("rgb");
            for (int y = r[1].GetInt32() * scale; y < (r[1].GetInt32() + r[3].GetInt32()) * scale; y++)
            for (int x = r[0].GetInt32() * scale; x < (r[0].GetInt32() + r[2].GetInt32()) * scale; x++)
            {
                Rgba32 v = pixels[((image.Height - 1 - y) * image.Width) + x];
                visits++;
                if (v.R != rgb[0].GetByte() || v.G != rgb[1].GetByte() || v.B != rgb[2].GetByte() || v.A != 255) wrong++;
            }
        }
        Assert.Equal(30448 * scale * scale, visits);
        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={dpi} samples={visits} wrong={wrong}");
        Capture(pixels, image.Width, image.Height, dpi);
        Assert.Equal(0, wrong);
    }

    private static byte[] Decode(string value, string expected)
    {
        byte[] b = Convert.FromBase64String(value);
        Assert.Equal(expected, Convert.ToHexStringLower(SHA256.HashData(b)));
        return b;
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
        string name = "curved-coons-boundary-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

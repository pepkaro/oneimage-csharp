// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// ISO32000-1:2008 8.7.4.5.7/Table85: Coons flag3 shares the previous bottom edge.
// Original MIT geometry; explicit flag0 patches and independent flat controls.
public sealed class CoonsFlagThreeContinuationTests
{
    private const string Pdf = "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgQ29vbnMgZ2VvbWV0cnkKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9LaWRzIFszIDAgUl0gL0NvdW50IDEgPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA0MTYgMTYwXSAvQ3JvcEJveCBbMCAwIDQxNiAxNjBdIC9SZXNvdXJjZXMgPDwgL1NoYWRpbmcgPDwgL1MgNSAwIFIgL0MgNiAwIFIgPj4gPj4gL0NvbnRlbnRzIDQgMCBSID4+CmVuZG9iago0IDAgb2JqCjw8ICAvTGVuZ3RoIDk2ID4+CnN0cmVhbQpxIDEgMCAwIDEgMTYgMCBjbSAvUyBzaCBRCnEgMSAwIDAgMSAxNTIgMCBjbSAvQyBzaCBRCjAgZyAzMTIgMjQgNzIgOTYgcmUgZgowIGcgMTYgMTQ0IDI0IDggcmUgZgplbmRzdHJlYW0KZW5kb2JqCjUgMCBvYmoKPDwgL1NoYWRpbmdUeXBlIDYgL0NvbG9yU3BhY2UgL0RldmljZUdyYXkgL0JpdHNQZXJDb29yZGluYXRlIDggL0JpdHNQZXJDb21wb25lbnQgOCAvQml0c1BlckZsYWcgOCAvRGVjb2RlIFswIDI1NSAwIDI1NSAwIDFdIC9GaWx0ZXIgL0FTQ0lJSGV4RGVjb2RlIC9MZW5ndGggOTggPj4Kc3RyZWFtCjAwMTg0ODE4NTgxODY4MTg3ODMwNzg0ODc4NjA3ODYwNjg2MDU4NjA0ODQ4NDgzMDQ4MDAwMDAwMDAwMzE4MzgxODI4MTgxODMwMTg0ODE4NjAxODYwMjg2MDM4MDAwMD4KZW5kc3RyZWFtCmVuZG9iago2IDAgb2JqCjw8IC9TaGFkaW5nVHlwZSA2IC9Db2xvclNwYWNlIC9EZXZpY2VHcmF5IC9CaXRzUGVyQ29vcmRpbmF0ZSA4IC9CaXRzUGVyQ29tcG9uZW50IDggL0JpdHNQZXJGbGFnIDggL0RlY29kZSBbMCAyNTUgMCAyNTUgMCAxXSAvRmlsdGVyIC9BU0NJSUhleERlY29kZSAvTGVuZ3RoIDExOCA+PgpzdHJlYW0KMDAxODQ4MTg1ODE4NjgxODc4MzA3ODQ4Nzg2MDc4NjA2ODYwNTg2MDQ4NDg0ODMwNDgwMDAwMDAwMDAwNjA0ODQ4NDgzMDQ4MTg0ODE4MzgxODI4MTgxODMwMTg0ODE4NjAxODYwMjg2MDM4MDAwMDAwMDA+CmVuZHN0cmVhbQplbmRvYmoKeHJlZgowIDcKMDAwMDAwMDAwMCA2NTUzNSBmIAowMDAwMDAwMDM5IDAwMDAwIG4gCjAwMDAwMDAwODggMDAwMDAgbiAKMDAwMDAwMDE0NSAwMDAwMCBuIAowMDAwMDAwMzA1IDAwMDAwIG4gCjAwMDAwMDA0NTEgMDAwMDAgbiAKMDAwMDAwMDc0MyAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDcgL1Jvb3QgMSAwIFIgPj4Kc3RhcnR4cmVmCjEwNTYKJSVFT0YK";
    private const string Oracle = "ewogICJzY2hlbWFfdmVyc2lvbiI6IDEsCiAgImlkIjogImNvb25zLWZsYWczLXNoYXJlZC1lZGdlIiwKICAid2lkdGgiOiA0MTYsCiAgImhlaWdodCI6IDE2MCwKICAiY29vcmRpbmF0ZXMiOiAiUERGIGJvdHRvbS1sZWZ0OyBoYWxmLW9wZW4gaW5zZXQgaW50ZWdlciByZWN0YW5nbGVzIiwKICAiZHBpcyI6IFsKICAgIDcyLAogICAgMTQ0CiAgXSwKICAiYmFja2dyb3VuZCI6IFsKICAgIDI1NSwKICAgIDI1NSwKICAgIDI1NSwKICAgIDI1NQogIF0sCiAgInJlZ2lvbnMiOiBbCiAgICB7CiAgICAgICJuYW1lIjogInAwLW9sZC1wYXRjaCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQ0LAogICAgICAgIDc2LAogICAgICAgIDY0LAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDAtY29udGludWVkLXBhdGNoIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDQsCiAgICAgICAgMjgsCiAgICAgICAgNjQsCiAgICAgICAgNDAKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJwMC1hYm92ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQwLAogICAgICAgIDEyNCwKICAgICAgICA3MiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDAtYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MCwKICAgICAgICAxNiwKICAgICAgICA3MiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDAtbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDMyLAogICAgICAgIDI0LAogICAgICAgIDQsCiAgICAgICAgOTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJwMC1yaWdodCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDExNiwKICAgICAgICAyNCwKICAgICAgICA0LAogICAgICAgIDk2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDEtb2xkLXBhdGNoIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTgwLAogICAgICAgIDc2LAogICAgICAgIDY0LAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDEtY29udGludWVkLXBhdGNoIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTgwLAogICAgICAgIDI4LAogICAgICAgIDY0LAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDEtYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNzYsCiAgICAgICAgMTI0LAogICAgICAgIDcyLAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJwMS1iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE3NiwKICAgICAgICAxNiwKICAgICAgICA3MiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDEtbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE2OCwKICAgICAgICAyNCwKICAgICAgICA0LAogICAgICAgIDk2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDEtcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNTIsCiAgICAgICAgMjQsCiAgICAgICAgNCwKICAgICAgICA5NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLW9sZC1wYXRjaCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDMxNiwKICAgICAgICA3NiwKICAgICAgICA2NCwKICAgICAgICA0MAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLWNvbnRpbnVlZC1wYXRjaCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDMxNiwKICAgICAgICAyOCwKICAgICAgICA2NCwKICAgICAgICA0MAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLWFib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzEyLAogICAgICAgIDEyNCwKICAgICAgICA3MiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDItYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMTIsCiAgICAgICAgMTYsCiAgICAgICAgNzIsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLWxlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMDQsCiAgICAgICAgMjQsCiAgICAgICAgNCwKICAgICAgICA5NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLXJpZ2h0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzg4LAogICAgICAgIDI0LAogICAgICAgIDQsCiAgICAgICAgOTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJvcmllbnRhdGlvbiIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIwLAogICAgICAgIDE0NiwKICAgICAgICAxNiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiYm90dG9tLXdoaXRlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDQxNiwKICAgICAgICAxMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0KICBdLAogICJzY29wZSI6ICJGbGFnMyByZXVzZXMgcHJldmlvdXMgcG9pbnRzMTAsMTEsMTIsMSBhcyB0aGUgbmV3IGZpcnN0IGJvdW5kYXJ5LCBmb2xsb3dlZCBieTggc3VwcGxpZWQgcG9pbnRzIGFuZDIgY29sb3JzLiBDb25zdGFudC1ibGFjayByZWN0YW5ndWxhciBnZW9tZXRyeSBvbmx5LiBFeHBsaWNpdCBmbGFnMCBhbmQgaW5kZXBlbmRlbnQgZmxhdCBjb250cm9sczsgbm8gZ3JhZGllbnQvZnVuY3Rpb24vYWxsLWZsYWdzIGNyZWRpdC4iCn0K";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.7.4.5.7")]
    public void CoonsFlagThreeReusesThePreviousBottomEdge(int dpi)
    {
        byte[] pdf = Decode(Pdf, "b2f7a3c9d93fb524805e209685803db59f118743845e6f19c104b5c9315ea31c");
        byte[] oracleBytes = Decode(Oracle, "2b25fe7e88597c5243ea55b2ef1d6fa833da15122bb493359d2ecc91f7be5a47");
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
        Assert.Equal(416 * scale, image.Width);
        Assert.Equal(160 * scale, image.Height);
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
        Assert.Equal(24448 * scale * scale, visits);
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
        string name = "coons-flag3-shared-edge-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

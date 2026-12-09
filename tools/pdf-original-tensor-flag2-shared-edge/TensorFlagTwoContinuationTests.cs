// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// ISO32000-1:2008 8.7.4.5.8/Table86: tensor flag2 shares the previous right edge.
// Original MIT geometry; explicit flag0 patches and independent flat controls.
public sealed class TensorFlagTwoContinuationTests
{
    private const string Pdf = "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgdGVuc29yIGdlb21ldHJ5CjEgMCBvYmoKPDwgL1R5cGUgL0NhdGFsb2cgL1BhZ2VzIDIgMCBSID4+CmVuZG9iagoyIDAgb2JqCjw8IC9UeXBlIC9QYWdlcyAvS2lkcyBbMyAwIFJdIC9Db3VudCAxID4+CmVuZG9iagozIDAgb2JqCjw8IC9UeXBlIC9QYWdlIC9QYXJlbnQgMiAwIFIgL01lZGlhQm94IFswIDAgNTYwIDEzNl0gL0Nyb3BCb3ggWzAgMCA1NjAgMTM2XSAvUmVzb3VyY2VzIDw8IC9TaGFkaW5nIDw8IC9TIDUgMCBSIC9DIDYgMCBSID4+ID4+IC9Db250ZW50cyA0IDAgUiA+PgplbmRvYmoKNCAwIG9iago8PCAgL0xlbmd0aCA5NyA+PgpzdHJlYW0KcSAxIDAgMCAxIDE2IDAgY20gL1Mgc2ggUQpxIDEgMCAwIDEgMjAwIDAgY20gL0Mgc2ggUQowIGcgNDA4IDI0IDEyMCA3MiByZSBmCjAgZyAxNiAxMjAgMjQgOCByZSBmCmVuZHN0cmVhbQplbmRvYmoKNSAwIG9iago8PCAvU2hhZGluZ1R5cGUgNyAvQ29sb3JTcGFjZSAvRGV2aWNlR3JheSAvQml0c1BlckNvb3JkaW5hdGUgOCAvQml0c1BlckNvbXBvbmVudCA4IC9CaXRzUGVyRmxhZyA4IC9EZWNvZGUgWzAgMjU1IDAgMjU1IDAgMV0gL0ZpbHRlciAvQVNDSUlIZXhEZWNvZGUgL0xlbmd0aCAxMzAgPj4Kc3RyZWFtCjAwMTgxODE4MzAxODQ4MTg2MDJjNjA0MDYwNTQ2MDU0NDg1NDMwNTQxODQwMTgyYzE4MmMzMDJjNDg0MDQ4NDAzMDAwMDAwMDAwMDI2ODE4N2MxODkwMTg5MDMwOTA0ODkwNjA3YzYwNjg2MDY4NDg2ODMwN2MzMDdjNDgwMDAwPgplbmRzdHJlYW0KZW5kb2JqCjYgMCBvYmoKPDwgL1NoYWRpbmdUeXBlIDcgL0NvbG9yU3BhY2UgL0RldmljZUdyYXkgL0JpdHNQZXJDb29yZGluYXRlIDggL0JpdHNQZXJDb21wb25lbnQgOCAvQml0c1BlckZsYWcgOCAvRGVjb2RlIFswIDI1NSAwIDI1NSAwIDFdIC9GaWx0ZXIgL0FTQ0lJSGV4RGVjb2RlIC9MZW5ndGggMTUwID4+CnN0cmVhbQowMDE4MTgxODMwMTg0ODE4NjAyYzYwNDA2MDU0NjA1NDQ4NTQzMDU0MTg0MDE4MmMxODJjMzAyYzQ4NDA0ODQwMzAwMDAwMDAwMDAwNTQ2MDU0NDg1NDMwNTQxODY4MTg3YzE4OTAxODkwMzA5MDQ4OTA2MDdjNjA2ODYwNjg0ODY4MzA3YzMwN2M0ODAwMDAwMDAwPgplbmRzdHJlYW0KZW5kb2JqCnhyZWYKMCA3CjAwMDAwMDAwMDAgNjU1MzUgZiAKMDAwMDAwMDA0MCAwMDAwMCBuIAowMDAwMDAwMDg5IDAwMDAwIG4gCjAwMDAwMDAxNDYgMDAwMDAgbiAKMDAwMDAwMDMwNiAwMDAwMCBuIAowMDAwMDAwNDUzIDAwMDAwIG4gCjAwMDAwMDA3NzggMDAwMDAgbiAKdHJhaWxlcgo8PCAvU2l6ZSA3IC9Sb290IDEgMCBSID4+CnN0YXJ0eHJlZgoxMTIzCiUlRU9GCg==";
    private const string Oracle = "ewogICJzY2hlbWFfdmVyc2lvbiI6IDEsCiAgImlkIjogInRlbnNvci1mbGFnMi1zaGFyZWQtZWRnZSIsCiAgIndpZHRoIjogNTYwLAogICJoZWlnaHQiOiAxMzYsCiAgImNvb3JkaW5hdGVzIjogIlBERiBib3R0b20tbGVmdDsgaGFsZi1vcGVuIGluc2V0IGludGVnZXIgcmVjdGFuZ2xlcyIsCiAgImRwaXMiOiBbCiAgICA3MiwKICAgIDE0NAogIF0sCiAgImJhY2tncm91bmQiOiBbCiAgICAyNTUsCiAgICAyNTUsCiAgICAyNTUsCiAgICAyNTUKICBdLAogICJyZWdpb25zIjogWwogICAgewogICAgICAibmFtZSI6ICJwMC1vbGQtcGF0Y2giLAogICAgICAicmVjdCI6IFsKICAgICAgICA0NCwKICAgICAgICAyOCwKICAgICAgICA1MiwKICAgICAgICA2NAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAwLWNvbnRpbnVlZC1wYXRjaCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEwNCwKICAgICAgICAyOCwKICAgICAgICA1MiwKICAgICAgICA2NAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAwLWFib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDAsCiAgICAgICAgMTAwLAogICAgICAgIDEyMCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDAtYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MCwKICAgICAgICAxNiwKICAgICAgICAxMjAsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAwLWxlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMiwKICAgICAgICAyNCwKICAgICAgICA0LAogICAgICAgIDcyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDAtcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNjQsCiAgICAgICAgMjQsCiAgICAgICAgNCwKICAgICAgICA3MgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAxLW9sZC1wYXRjaCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIyOCwKICAgICAgICAyOCwKICAgICAgICA1MiwKICAgICAgICA2NAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAxLWNvbnRpbnVlZC1wYXRjaCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI4OCwKICAgICAgICAyOCwKICAgICAgICA1MiwKICAgICAgICA2NAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAxLWFib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjI0LAogICAgICAgIDEwMCwKICAgICAgICAxMjAsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAxLWJlbG93IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjI0LAogICAgICAgIDE2LAogICAgICAgIDEyMCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDEtbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIxNiwKICAgICAgICAyNCwKICAgICAgICA0LAogICAgICAgIDcyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDEtcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzNDgsCiAgICAgICAgMjQsCiAgICAgICAgNCwKICAgICAgICA3MgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLW9sZC1wYXRjaCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQxMiwKICAgICAgICAyOCwKICAgICAgICA1MiwKICAgICAgICA2NAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLWNvbnRpbnVlZC1wYXRjaCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQ3MiwKICAgICAgICAyOCwKICAgICAgICA1MiwKICAgICAgICA2NAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLWFib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDA4LAogICAgICAgIDEwMCwKICAgICAgICAxMjAsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInAyLWJlbG93IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDA4LAogICAgICAgIDE2LAogICAgICAgIDEyMCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDItbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQwMCwKICAgICAgICAyNCwKICAgICAgICA0LAogICAgICAgIDcyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicDItcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA1MzIsCiAgICAgICAgMjQsCiAgICAgICAgNCwKICAgICAgICA3MgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogIm9yaWVudGF0aW9uIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjAsCiAgICAgICAgMTIyLAogICAgICAgIDE2LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJib3R0b20td2hpdGUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgNTYwLAogICAgICAgIDEyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfQogIF0sCiAgInNjb3BlIjogIlR5cGU3IGZsYWcyIHJldXNlcyBwcmV2aW91cyBwMzMscDMyLHAzMSxwMzAgYXMgdGhlIG5ldyBwMDAscDAxLHAwMixwMDMsIGZvbGxvd2VkIGJ5MTIgc3VwcGxpZWQgcG9pbnRzIGFuZDIgY29sb3JzLiBDb25zdGFudC1ibGFjayByZWN0YW5ndWxhciBnZW9tZXRyeSBvbmx5LiBFeHBsaWNpdCBmbGFnMCBhbmQgaW5kZXBlbmRlbnQgZmxhdCBjb250cm9sczsgbm8gZ3JhZGllbnQvZnVuY3Rpb24vYWxsLWZsYWdzIGNyZWRpdC4iCn0K";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.7.4.5.8")]
    public void TensorFlagTwoReusesThePreviousRightEdge(int dpi)
    {
        byte[] pdf = Decode(Pdf, "5a6a69677104119fc9d40ec1dac3638614460496b85d396335c9b8db92a14807");
        byte[] oracleBytes = Decode(Oracle, "c76e357f0ce1ec87021585476763a7ed0dee12d54b854140ceb90479b3687e74");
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
        Assert.Equal(560 * scale, image.Width);
        Assert.Equal(136 * scale, image.Height);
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
        Assert.Equal(31360 * scale * scale, visits);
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
        string name = "tensor-flag2-shared-edge-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// ISO32000-1:2008 7.8.3,8.7.2,8.7.3.1/Table75: nested Pattern resource dictionaries are local.
// Original MIT colored tiling cells select different Type2 shading patterns under the same local Sh0 name.
// Frozen before captures; qualification receipt records later measured results.
public sealed class TilingPatternLocalShadingScopeTests
{
    private const string Pdf = "JVBERi0xLjcKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9Db3VudCAxIC9LaWRzIFszIDAgUl0gPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA2NTYgMTI4XSAvQ3JvcEJveCBbMCAwIDY1NiAxMjhdIC9SZXNvdXJjZXMgPDwgL1BhdHRlcm4gPDwgL1NoMCA3IDAgUiAvT3V0ZXJBIDUgMCBSIC9PdXRlckIgNiAwIFIgPj4gPj4gL0NvbnRlbnRzIDQgMCBSID4+CmVuZG9iago0IDAgb2JqCjw8ICAvTGVuZ3RoIDM2MiA+PgpzdHJlYW0KL1BhdHRlcm4gY3MgL1NoMCBzY24gMTYgMzIgNjQgNjQgcmUgZgovUGF0dGVybiBjcyAvT3V0ZXJBIHNjbiA5NiAzMiA2NCA2NCByZSBmCi9QYXR0ZXJuIGNzIC9PdXRlckIgc2NuIDE3NiAzMiA2NCA2NCByZSBmCi9QYXR0ZXJuIGNzIC9PdXRlckEgc2NuIDI1NiAzMiA2NCA2NCByZSBmCi9QYXR0ZXJuIGNzIC9TaDAgc2NuIDMzNiAzMiA2NCA2NCByZSBmCi9EZXZpY2VSR0IgY3MgMSAwIDAgc2MgNDE2IDMyIDY0IDY0IHJlIGYKL0RldmljZVJHQiBjcyAwIDAgMSBzYyA0OTYgMzIgNjQgNjQgcmUgZgovRGV2aWNlUkdCIGNzIDAgMSAwIHNjIDU3NiAzMiA2NCA2NCByZSBmCi9EZXZpY2VHcmF5IGNzIDAgc2MgMTYgMTEyIDI0IDggcmUgZgplbmRzdHJlYW0KZW5kb2JqCjUgMCBvYmoKPDwgL1R5cGUgL1BhdHRlcm4gL1BhdHRlcm5UeXBlIDEgL1BhaW50VHlwZSAxIC9UaWxpbmdUeXBlIDEgL0JCb3ggWzAgMCAxNiAxNl0gL1hTdGVwIDE2IC9ZU3RlcCAxNiAvTWF0cml4IFsxIDAgMCAxIDAgMF0gL1Jlc291cmNlcyA8PCAvUGF0dGVybiA8PCAvU2gwIDggMCBSID4+ID4+IC9MZW5ndGggMzYgPj4Kc3RyZWFtCi9QYXR0ZXJuIGNzIC9TaDAgc2NuIDAgMCAxNiAxNiByZSBmCmVuZHN0cmVhbQplbmRvYmoKNiAwIG9iago8PCAvVHlwZSAvUGF0dGVybiAvUGF0dGVyblR5cGUgMSAvUGFpbnRUeXBlIDEgL1RpbGluZ1R5cGUgMSAvQkJveCBbMCAwIDE2IDE2XSAvWFN0ZXAgMTYgL1lTdGVwIDE2IC9NYXRyaXggWzEgMCAwIDEgMCAwXSAvUmVzb3VyY2VzIDw8IC9QYXR0ZXJuIDw8IC9TaDAgOSAwIFIgPj4gPj4gL0xlbmd0aCAzNiA+PgpzdHJlYW0KL1BhdHRlcm4gY3MgL1NoMCBzY24gMCAwIDE2IDE2IHJlIGYKZW5kc3RyZWFtCmVuZG9iago3IDAgb2JqCjw8IC9UeXBlIC9QYXR0ZXJuIC9QYXR0ZXJuVHlwZSAyIC9TaGFkaW5nIDEyIDAgUiAvTWF0cml4IFsxIDAgMCAxIDAgMF0gPj4KZW5kb2JqCjggMCBvYmoKPDwgL1R5cGUgL1BhdHRlcm4gL1BhdHRlcm5UeXBlIDIgL1NoYWRpbmcgMTAgMCBSIC9NYXRyaXggWzEgMCAwIDEgMCAwXSA+PgplbmRvYmoKOSAwIG9iago8PCAvVHlwZSAvUGF0dGVybiAvUGF0dGVyblR5cGUgMiAvU2hhZGluZyAxMSAwIFIgL01hdHJpeCBbMSAwIDAgMSAwIDBdID4+CmVuZG9iagoxMCAwIG9iago8PCAvU2hhZGluZ1R5cGUgMiAvQ29sb3JTcGFjZSAvRGV2aWNlUkdCIC9Db29yZHMgWzAgMCAxNiAwXSAvRG9tYWluIFswIDFdIC9FeHRlbmQgW3RydWUgdHJ1ZV0gL0Z1bmN0aW9uIDw8IC9GdW5jdGlvblR5cGUgMiAvRG9tYWluIFswIDFdIC9DMCBbMSAwIDBdIC9DMSBbMSAwIDBdIC9OIDEgPj4gPj4KZW5kb2JqCjExIDAgb2JqCjw8IC9TaGFkaW5nVHlwZSAyIC9Db2xvclNwYWNlIC9EZXZpY2VSR0IgL0Nvb3JkcyBbMCAwIDE2IDBdIC9Eb21haW4gWzAgMV0gL0V4dGVuZCBbdHJ1ZSB0cnVlXSAvRnVuY3Rpb24gPDwgL0Z1bmN0aW9uVHlwZSAyIC9Eb21haW4gWzAgMV0gL0MwIFswIDAgMV0gL0MxIFswIDAgMV0gL04gMSA+PiA+PgplbmRvYmoKMTIgMCBvYmoKPDwgL1NoYWRpbmdUeXBlIDIgL0NvbG9yU3BhY2UgL0RldmljZVJHQiAvQ29vcmRzIFswIDAgMTYgMF0gL0RvbWFpbiBbMCAxXSAvRXh0ZW5kIFt0cnVlIHRydWVdIC9GdW5jdGlvbiA8PCAvRnVuY3Rpb25UeXBlIDIgL0RvbWFpbiBbMCAxXSAvQzAgWzAgMSAwXSAvQzEgWzAgMSAwXSAvTiAxID4+ID4+CmVuZG9iagp4cmVmCjAgMTMKMDAwMDAwMDAwMCA2NTUzNSBmIAowMDAwMDAwMDA5IDAwMDAwIG4gCjAwMDAwMDAwNTggMDAwMDAgbiAKMDAwMDAwMDExNSAwMDAwMCBuIAowMDAwMDAwMjk2IDAwMDAwIG4gCjAwMDAwMDA3MDkgMDAwMDAgbiAKMDAwMDAwMDk1NCAwMDAwMCBuIAowMDAwMDAxMTk5IDAwMDAwIG4gCjAwMDAwMDEyODggMDAwMDAgbiAKMDAwMDAwMTM3NyAwMDAwMCBuIAowMDAwMDAxNDY2IDAwMDAwIG4gCjAwMDAwMDE2NTQgMDAwMDAgbiAKMDAwMDAwMTg0MiAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDEzIC9Sb290IDEgMCBSID4+CnN0YXJ0eHJlZgoyMDMwCiUlRU9GCg==";
    private const string Oracle = "ewogICJzY2hlbWFfdmVyc2lvbiI6IDEsCiAgImlkIjogInRpbGluZy1jZWxsLWxvY2FsLXNoYWRpbmctcGF0dGVybi1zY29wZSIsCiAgIndpZHRoIjogNjU2LAogICJoZWlnaHQiOiAxMjgsCiAgImNvb3JkaW5hdGVzIjogIlBERiBib3R0b20tbGVmdDsgaGFsZi1vcGVuIGludGVnZXIgZ3VhcmQgcmVjdGFuZ2xlcyIsCiAgImRwaXMiOiBbCiAgICA3MiwKICAgIDE0NAogIF0sCiAgImJhY2tncm91bmQiOiBbCiAgICAyNTUsCiAgICAyNTUsCiAgICAyNTUsCiAgICAyNTUKICBdLAogICJyZWdpb25zIjogWwogICAgewogICAgICAibmFtZSI6ICJwYW5lbDAiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyMCwKICAgICAgICAzNiwKICAgICAgICA1NiwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMjU1LAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicGFuZWwxIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTAwLAogICAgICAgIDM2LAogICAgICAgIDU2LAogICAgICAgIDU2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJwYW5lbDIiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxODAsCiAgICAgICAgMzYsCiAgICAgICAgNTYsCiAgICAgICAgNTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInBhbmVsMyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI2MCwKICAgICAgICAzNiwKICAgICAgICA1NiwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicGFuZWw0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzQwLAogICAgICAgIDM2LAogICAgICAgIDU2LAogICAgICAgIDU2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAyNTUsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJwYW5lbDUiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MjAsCiAgICAgICAgMzYsCiAgICAgICAgNTYsCiAgICAgICAgNTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInBhbmVsNiIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDUwMCwKICAgICAgICAzNiwKICAgICAgICA1NiwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicGFuZWw3IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNTgwLAogICAgICAgIDM2LAogICAgICAgIDU2LAogICAgICAgIDU2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAyNTUsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJnYXAwIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgODQsCiAgICAgICAgMzYsCiAgICAgICAgOCwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImdhcDEiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNjQsCiAgICAgICAgMzYsCiAgICAgICAgOCwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImdhcDIiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNDQsCiAgICAgICAgMzYsCiAgICAgICAgOCwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImdhcDMiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMjQsCiAgICAgICAgMzYsCiAgICAgICAgOCwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImdhcDQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MDQsCiAgICAgICAgMzYsCiAgICAgICAgOCwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImdhcDUiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0ODQsCiAgICAgICAgMzYsCiAgICAgICAgOCwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImdhcDYiLAogICAgICAicmVjdCI6IFsKICAgICAgICA1NjQsCiAgICAgICAgMzYsCiAgICAgICAgOCwKICAgICAgICA1NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImJvdHRvbS13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICA2NTYsCiAgICAgICAgMTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJiZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEyLAogICAgICAgIDI0LAogICAgICAgIDYzMiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMiwKICAgICAgICAxMDAsCiAgICAgICAgNjMyLAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJvcmllbnRhdGlvbiIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIwLAogICAgICAgIDExNCwKICAgICAgICAxNiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfQogIF0sCiAgIm1vZGVscyI6IHsKICAgICJwYWdlX2JpbmRpbmdfdXNlZF9pbl9jZWxscyI6IHsKICAgICAgInBhbmVsX292ZXJyaWRlcyI6IHsKICAgICAgICAiMSI6IFsKICAgICAgICAgIDAsCiAgICAgICAgICAyNTUsCiAgICAgICAgICAwCiAgICAgICAgXSwKICAgICAgICAiMiI6IFsKICAgICAgICAgIDAsCiAgICAgICAgICAyNTUsCiAgICAgICAgICAwCiAgICAgICAgXSwKICAgICAgICAiMyI6IFsKICAgICAgICAgIDAsCiAgICAgICAgICAyNTUsCiAgICAgICAgICAwCiAgICAgICAgXQogICAgICB9LAogICAgICAid3Jvbmc3MiI6IDk0MDgsCiAgICAgICJ3cm9uZzE0NCI6IDM3NjMyCiAgICB9LAogICAgImZpcnN0X2NlbGxfYmluZGluZ19yZXVzZWQiOiB7CiAgICAgICJwYW5lbF9vdmVycmlkZXMiOiB7CiAgICAgICAgIjIiOiBbCiAgICAgICAgICAyNTUsCiAgICAgICAgICAwLAogICAgICAgICAgMAogICAgICAgIF0KICAgICAgfSwKICAgICAgIndyb25nNzIiOiAzMTM2LAogICAgICAid3JvbmcxNDQiOiAxMjU0NAogICAgfSwKICAgICJsYXN0X2NlbGxfYmluZGluZ19sZWFrc190b19BX3JlcGVhdCI6IHsKICAgICAgInBhbmVsX292ZXJyaWRlcyI6IHsKICAgICAgICAiMyI6IFsKICAgICAgICAgIDAsCiAgICAgICAgICAwLAogICAgICAgICAgMjU1CiAgICAgICAgXQogICAgICB9LAogICAgICAid3Jvbmc3MiI6IDMxMzYsCiAgICAgICJ3cm9uZzE0NCI6IDEyNTQ0CiAgICB9CiAgfSwKICAic2NvcGUiOiAiUGF0dGVybi1sb2NhbCBuZXN0ZWQgU2gwIHJlc29sdmVzIGluZGVwZW5kZW50bHkgaW4gdHdvIGNvbXBsZXRlIGNvbG9yZWQgdGlsaW5nIHJlc291cmNlIGRpY3Rpb25hcmllczsgcGFnZS1iZWZvcmUvQS1CLUEvcGFnZS1hZnRlciBwbHVzIGZsYXQgY29udHJvbHMuIgp9Cg==";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.7.3.1")]
    public void NestedShadingPatternNamesStayLocalToEachTilingCell(int dpi)
    {
        byte[] pdf = Decode(Pdf, "e23c27c6837205705f2ff33db05e803d6e5b17d35a98127b7416ba26c445f7a8");
        byte[] oracleBytes = Decode(Oracle, "676107a02412115f6618dc280c0d49a9430fc823ff2c5e20149fa99775a8ed94");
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
        Assert.Equal(656 * scale, image.Width);
        Assert.Equal(128 * scale, image.Height);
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
        Assert.Equal(43840 * scale * scale, visits);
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
        string name = "tiling-cell-local-shading-pattern-scope-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

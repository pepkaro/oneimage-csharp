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

// ISO 32000-1:2008 7.10.5 and 8.7.4.5.3: calculator branches control axial shading paint.
// Exact opaque RGB interiors; independent flat geometry; no external assets.
public sealed class CalculatorShadingBranchTests
{
    private const string Pdf = "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgY2FsY3VsYXRvciBzaGFkaW5nIGJyYW5jaCBjb250cm9scwoxIDAgb2JqCjw8IC9UeXBlIC9DYXRhbG9nIC9QYWdlcyAyIDAgUiA+PgplbmRvYmoKMiAwIG9iago8PCAvVHlwZSAvUGFnZXMgL0tpZHMgWzMgMCBSXSAvQ291bnQgMSA+PgplbmRvYmoKMyAwIG9iago8PCAvVHlwZSAvUGFnZSAvUGFyZW50IDIgMCBSIC9NZWRpYUJveCBbMCAwIDY3MiAxMjhdIC9Dcm9wQm94IFswIDAgNjcyIDEyOF0gL1Jlc291cmNlcyA8PCAvU2hhZGluZyA8PCAvQ2FsYyA1IDAgUiAvU3RpdGNoIDYgMCBSID4+ID4+IC9Db250ZW50cyA0IDAgUiA+PgplbmRvYmoKNCAwIG9iago8PCAgL0xlbmd0aCAxNzAgPj4Kc3RyZWFtCjEgZyAwIDAgNjcyIDEyOCByZSBmCnEgMTYgMjQgMTkyIDY0IHJlIFcgbiAvQ2FsYyBzaCBRCnEgMSAwIDAgMSAyMjQgMCBjbSAxNiAyNCAxOTIgNjQgcmUgVyBuIC9TdGl0Y2ggc2ggUQpxIDEgMCAwIDEgNDQ4IDAgY20gMCBnIDE2IDI0IDE5MiA2NCByZSBmIDEgZyA2NCAyNCA5NiA2NCByZSBmIFEKCmVuZHN0cmVhbQplbmRvYmoKNSAwIG9iago8PCAvU2hhZGluZ1R5cGUgMiAvQ29sb3JTcGFjZSAvRGV2aWNlR3JheSAvQ29vcmRzIFsxNiAyNCAyMDggMjRdIC9Eb21haW4gWzAgMV0gL0Z1bmN0aW9uIDcgMCBSIC9FeHRlbmQgW2ZhbHNlIGZhbHNlXSA+PgplbmRvYmoKNiAwIG9iago8PCAvU2hhZGluZ1R5cGUgMiAvQ29sb3JTcGFjZSAvRGV2aWNlR3JheSAvQ29vcmRzIFsxNiAyNCAyMDggMjRdIC9Eb21haW4gWzAgMV0gL0Z1bmN0aW9uIDggMCBSIC9FeHRlbmQgW2ZhbHNlIGZhbHNlXSA+PgplbmRvYmoKNyAwIG9iago8PCAvRnVuY3Rpb25UeXBlIDQgL0RvbWFpbiBbMCAxXSAvUmFuZ2UgWzAgMV0gL0xlbmd0aCA2MyA+PgpzdHJlYW0KeyBkdXAgMC4yNSBsdCB7IHBvcCAwIH0geyAwLjc1IGx0IHsgMSB9IHsgMCB9IGlmZWxzZSB9IGlmZWxzZSB9CmVuZHN0cmVhbQplbmRvYmoKOCAwIG9iago8PCAvRnVuY3Rpb25UeXBlIDMgL0RvbWFpbiBbMCAxXSAvUmFuZ2UgWzAgMV0gL0JvdW5kcyBbMC4yNSAwLjc1XSAvRW5jb2RlIFswIDEgMCAxIDAgMV0gL0Z1bmN0aW9ucyBbPDwgL0Z1bmN0aW9uVHlwZSAyIC9Eb21haW4gWzAgMV0gL0MwIFswXSAvQzEgWzBdIC9OIDEgPj4gPDwgL0Z1bmN0aW9uVHlwZSAyIC9Eb21haW4gWzAgMV0gL0MwIFsxXSAvQzEgWzFdIC9OIDEgPj4gPDwgL0Z1bmN0aW9uVHlwZSAyIC9Eb21haW4gWzAgMV0gL0MwIFswXSAvQzEgWzBdIC9OIDEgPj5dID4+CmVuZG9iagp4cmVmCjAgOQowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwNTkgMDAwMDAgbiAKMDAwMDAwMDEwOCAwMDAwMCBuIAowMDAwMDAwMTY1IDAwMDAwIG4gCjAwMDAwMDAzMzMgMDAwMDAgbiAKMDAwMDAwMDU1NSAwMDAwMCBuIAowMDAwMDAwNjkwIDAwMDAwIG4gCjAwMDAwMDA4MjUgMDAwMDAgbiAKMDAwMDAwMDk4MSAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDkgL1Jvb3QgMSAwIFIgPj4Kc3RhcnR4cmVmCjEyNzEKJSVFT0YK";
    private const string Oracle = "ewogICJpZCI6ICJJU08tQ0FMQ1VMQVRPUi1TSEFESU5HLUJSQU5DSC0wMSIsCiAgIndpZHRoIjogNjcyLAogICJoZWlnaHQiOiAxMjgsCiAgImNvb3JkaW5hdGVfc3lzdGVtIjogIlBERiBib3R0b20tbGVmdCBwb2ludHM7IHgseSx3aWR0aCxoZWlnaHQ7IGludGVyaW9yIGd1YXJkcyBhd2F5IGZyb20gZGlzY29udGludWl0aWVzIGFuZCBjbGlwIGVkZ2VzIiwKICAicHJvZ3JhbSI6ICJ7IGR1cCAwLjI1IGx0IHsgcG9wIDAgfSB7IDAuNzUgbHQgeyAxIH0geyAwIH0gaWZlbHNlIH0gaWZlbHNlIH0iLAogICJpbnRlcnZhbHMiOiBbCiAgICB7CiAgICAgICJkb21haW4iOiBbCiAgICAgICAgMCwKICAgICAgICAwLjI1CiAgICAgIF0sCiAgICAgICJyaWdodF9vcGVuIjogdHJ1ZSwKICAgICAgImdyYXkiOiAwCiAgICB9LAogICAgewogICAgICAiZG9tYWluIjogWwogICAgICAgIDAuMjUsCiAgICAgICAgMC43NQogICAgICBdLAogICAgICAicmlnaHRfb3BlbiI6IHRydWUsCiAgICAgICJncmF5IjogMQogICAgfSwKICAgIHsKICAgICAgImRvbWFpbiI6IFsKICAgICAgICAwLjc1LAogICAgICAgIDEKICAgICAgXSwKICAgICAgInJpZ2h0X29wZW4iOiBmYWxzZSwKICAgICAgImdyYXkiOiAwCiAgICB9CiAgXSwKICAicmVnaW9ucyI6IFsKICAgIHsKICAgICAgImlkIjogImNhbGN1bGF0b3IvbGVmdC1ibGFjayIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0LAogICAgICAgIDMyLAogICAgICAgIDMyLAogICAgICAgIDQ4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImNhbGN1bGF0b3IvbWlkZGxlLXdoaXRlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNzYsCiAgICAgICAgMzIsCiAgICAgICAgNzIsCiAgICAgICAgNDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiY2FsY3VsYXRvci9yaWdodC1ibGFjayIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE3MiwKICAgICAgICAzMiwKICAgICAgICAyOCwKICAgICAgICA0OAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJjYWxjdWxhdG9yL2xlZnQtZ3VhcmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0LAogICAgICAgIDMyLAogICAgICAgIDYsCiAgICAgICAgNDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiY2FsY3VsYXRvci9yaWdodC1ndWFyZCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIxMiwKICAgICAgICAzMiwKICAgICAgICA2LAogICAgICAgIDQ4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImNhbGN1bGF0b3IvYmVsb3ctZ3VhcmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNCwKICAgICAgICA4LAogICAgICAgIDE3NiwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImNhbGN1bGF0b3IvYWJvdmUtZ3VhcmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNCwKICAgICAgICAxMDAsCiAgICAgICAgMTc2LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3RpdGNoaW5nLWNvbnRyb2wvbGVmdC1ibGFjayIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0OCwKICAgICAgICAzMiwKICAgICAgICAzMiwKICAgICAgICA0OAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdGl0Y2hpbmctY29udHJvbC9taWRkbGUtd2hpdGUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMDAsCiAgICAgICAgMzIsCiAgICAgICAgNzIsCiAgICAgICAgNDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3RpdGNoaW5nLWNvbnRyb2wvcmlnaHQtYmxhY2siLAogICAgICAicmVjdCI6IFsKICAgICAgICAzOTYsCiAgICAgICAgMzIsCiAgICAgICAgMjgsCiAgICAgICAgNDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3RpdGNoaW5nLWNvbnRyb2wvbGVmdC1ndWFyZCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIyOCwKICAgICAgICAzMiwKICAgICAgICA2LAogICAgICAgIDQ4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN0aXRjaGluZy1jb250cm9sL3JpZ2h0LWd1YXJkIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDM2LAogICAgICAgIDMyLAogICAgICAgIDYsCiAgICAgICAgNDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3RpdGNoaW5nLWNvbnRyb2wvYmVsb3ctZ3VhcmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNDgsCiAgICAgICAgOCwKICAgICAgICAxNzYsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdGl0Y2hpbmctY29udHJvbC9hYm92ZS1ndWFyZCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0OCwKICAgICAgICAxMDAsCiAgICAgICAgMTc2LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC1jb250cm9sL2xlZnQtYmxhY2siLAogICAgICAicmVjdCI6IFsKICAgICAgICA0NzIsCiAgICAgICAgMzIsCiAgICAgICAgMzIsCiAgICAgICAgNDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC1jb250cm9sL21pZGRsZS13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDUyNCwKICAgICAgICAzMiwKICAgICAgICA3MiwKICAgICAgICA0OAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0LWNvbnRyb2wvcmlnaHQtYmxhY2siLAogICAgICAicmVjdCI6IFsKICAgICAgICA2MjAsCiAgICAgICAgMzIsCiAgICAgICAgMjgsCiAgICAgICAgNDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC1jb250cm9sL2xlZnQtZ3VhcmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0NTIsCiAgICAgICAgMzIsCiAgICAgICAgNiwKICAgICAgICA0OAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0LWNvbnRyb2wvcmlnaHQtZ3VhcmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA2NjAsCiAgICAgICAgMzIsCiAgICAgICAgNiwKICAgICAgICA0OAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0LWNvbnRyb2wvYmVsb3ctZ3VhcmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0NzIsCiAgICAgICAgOCwKICAgICAgICAxNzYsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0LWNvbnRyb2wvYWJvdmUtZ3VhcmQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0NzIsCiAgICAgICAgMTAwLAogICAgICAgIDE3NiwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfQogIF0sCiAgInRvbGVyYW5jZSI6IDAsCiAgInZpc2l0c183MiI6IDI5MTg0LAogICJtb2RlbHMiOiBbCiAgICB7CiAgICAgICJtb2RlbCI6ICJjb25zdGFudC1ibGFjayIsCiAgICAgICJzY29wZSI6ICJjYWxjdWxhdG9yIHBhbmVsIG9ubHk7IGNvbnRyb2xzIHVuY2hhbmdlZCIsCiAgICAgICJ3cm9uZ19waXhlbF92aXNpdHNfNzJfMTQ0IjogWwogICAgICAgIDM0NTYsCiAgICAgICAgMTM4MjQKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm1vZGVsIjogImNvbnN0YW50LXdoaXRlIiwKICAgICAgInNjb3BlIjogImNhbGN1bGF0b3IgcGFuZWwgb25seTsgY29udHJvbHMgdW5jaGFuZ2VkIiwKICAgICAgIndyb25nX3BpeGVsX3Zpc2l0c183Ml8xNDQiOiBbCiAgICAgICAgMjg4MCwKICAgICAgICAxMTUyMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibW9kZWwiOiAiaW52ZXJ0ZWQtYnJhbmNoZXMiLAogICAgICAic2NvcGUiOiAiY2FsY3VsYXRvciBwYW5lbCBvbmx5OyBjb250cm9scyB1bmNoYW5nZWQiLAogICAgICAid3JvbmdfcGl4ZWxfdmlzaXRzXzcyXzE0NCI6IFsKICAgICAgICA2MzM2LAogICAgICAgIDI1MzQ0CiAgICAgIF0KICAgIH0KICBdLAogICJjb250cmFjdCI6ICJOZXN0ZWQgbGVnYWwgaWZlbHNlIGluIGEgVHlwZTQgY2FsY3VsYXRvciBmdW5jdGlvbiBjb250cm9scyBUeXBlMiBheGlhbCBzaGFkaW5nIHBhaW50LiBUeXBlMyBzdGl0Y2hpbmcgYW5kIGZsYXQgY29udHJvbHMgbWF0Y2guIE5vIHF1YW50aXphdGlvbiwgZGlzY29udGludWl0eS1lZGdlIG9yIHNlbWFudGljLXBhcnNlciBjb3ZlcmFnZSBjbGFpbS4iCn0K";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "7.10.5")]
    public void CalculatorBranchesMatchStitchingAndFlatBands(int dpi)
    {
        byte[] pdf = Decode(Pdf, "5a780580c603d03f0e0a268a4ccc697dd572235b4c913477a0d329772fe5c3af");
        byte[] oracleBytes = Decode(Oracle, "e5d5d7f13bc34f01599a210905d67526c6d3db2bc0fe6fed2014e99878ba0898");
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
        Assert.Equal(672 * scale, image.Width);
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
        int expectedVisits = 29184;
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
        string name = "calculator-shading-branches" + "-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

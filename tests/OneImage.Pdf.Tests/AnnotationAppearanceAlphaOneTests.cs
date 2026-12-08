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

// ISO 32000-1:2008 12.5.5: normal annotation appearance composites at alpha one after terminal page ca zero.
// Exact opaque RGB interiors; independent flat geometry; no external assets.
public sealed class AnnotationAppearanceAlphaOneTests
{
    private const string Pdf = "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgTm9ybWFsIGFubm90YXRpb24gYXBwZWFyYW5jZSBjb21wb3NpdGVzIGF0IGFscGhhIG9uZSBhZnRlciB0ZXJtaW5hbCBwYWdlIGFscGhhIHplcm8KMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9Db3VudCAxIC9LaWRzIFszIDAgUl0gPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA1MTIgMTEyXSAvUmVzb3VyY2VzIDw8IC9YT2JqZWN0IDw8IC9BUEZvcm0gNSAwIFIgPj4gL0V4dEdTdGF0ZSA8PCAvWmVybyA2IDAgUiA+PiA+PiAvQ29udGVudHMgNCAwIFIgL0Fubm90cyBbNyAwIFJdID4+CmVuZG9iago0IDAgb2JqCjw8ICAvTGVuZ3RoIDE1MyA+PgpzdHJlYW0KMCBnIDE0NCA0MCA2NCA4IHJlIGYgMTQ0IDQ4IDggMjQgcmUgZgpxIDEgMCAwIDEgMjcyIDQwIGNtIC9BUEZvcm0gRG8gUQowIGcgNDk2IDk2IDggOCByZSBmCi9aZXJvIGdzCnEgMSAwIDAgMSA0MDAgNDAgY20gL0FQRm9ybSBEbyBRCjAgZyA0OTYgMTYgOCA4IHJlIGYKCmVuZHN0cmVhbQplbmRvYmoKNSAwIG9iago8PCAvVHlwZSAvWE9iamVjdCAvU3VidHlwZSAvRm9ybSAvRm9ybVR5cGUgMSAvQkJveCBbMCAwIDY0IDMyXSAvTWF0cml4IFsxIDAgMCAxIDAgMF0gL1Jlc291cmNlcyA8PCA+PiAvTGVuZ3RoIDMyID4+CnN0cmVhbQowIGcgMCAwIDY0IDggcmUgZiAwIDggOCAyNCByZSBmCgplbmRzdHJlYW0KZW5kb2JqCjYgMCBvYmoKPDwgL1R5cGUgL0V4dEdTdGF0ZSAvY2EgMCA+PgplbmRvYmoKNyAwIG9iago8PCAvVHlwZSAvQW5ub3QgL1N1YnR5cGUgL1N0YW1wIC9QIDMgMCBSIC9SZWN0IFsxNiA0MCA4MCA3Ml0gL0YgNCAvQm9yZGVyIFswIDAgMF0gL0FQIDw8IC9OIDUgMCBSID4+ID4+CmVuZG9iagp4cmVmCjAgOAowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAxMDggMDAwMDAgbiAKMDAwMDAwMDE1NyAwMDAwMCBuIAowMDAwMDAwMjE0IDAwMDAwIG4gCjAwMDAwMDAzOTIgMDAwMDAgbiAKMDAwMDAwMDU5NyAwMDAwMCBuIAowMDAwMDAwNzc4IDAwMDAwIG4gCjAwMDAwMDA4MjIgMDAwMDAgbiAKdHJhaWxlcgo8PCAvU2l6ZSA4IC9Sb290IDEgMCBSID4+CnN0YXJ0eHJlZgo5NDEKJSVFT0YK";
    private const string Oracle = "ewogICJ3aWR0aCI6IDUxMiwKICAiaGVpZ2h0IjogMTEyLAogICJyZWdpb25zIjogWwogICAgewogICAgICAiaWQiOiAic3ViamVjdC9mb290IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjgsCiAgICAgICAgNDIsCiAgICAgICAgNDgsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L3N0ZW0iLAogICAgICAicmVjdCI6IFsKICAgICAgICAxOCwKICAgICAgICA1MiwKICAgICAgICA0LAogICAgICAgIDE2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvaW5zaWRlLWdhcCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDMyLAogICAgICAgIDUyLAogICAgICAgIDQwLAogICAgICAgIDE2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNiwKICAgICAgICA3NiwKICAgICAgICA2NCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNiwKICAgICAgICAzMiwKICAgICAgICA2NCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDgsCiAgICAgICAgNDIsCiAgICAgICAgNCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L3JpZ2h0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgODQsCiAgICAgICAgNDIsCiAgICAgICAgNCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0LWNvbnRyb2wvZm9vdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE1NiwKICAgICAgICA0MiwKICAgICAgICA0OCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQtY29udHJvbC9zdGVtIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTQ2LAogICAgICAgIDUyLAogICAgICAgIDQsCiAgICAgICAgMTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC1jb250cm9sL2luc2lkZS1nYXAiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNjAsCiAgICAgICAgNTIsCiAgICAgICAgNDAsCiAgICAgICAgMTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC1jb250cm9sL2Fib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTQ0LAogICAgICAgIDc2LAogICAgICAgIDY0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC1jb250cm9sL2JlbG93IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTQ0LAogICAgICAgIDMyLAogICAgICAgIDY0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC1jb250cm9sL2xlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMzYsCiAgICAgICAgNDIsCiAgICAgICAgNCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0LWNvbnRyb2wvcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyMTIsCiAgICAgICAgNDIsCiAgICAgICAgNCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJvcGFxdWUtZm9ybS1jb250cm9sL2Zvb3QiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyODQsCiAgICAgICAgNDIsCiAgICAgICAgNDgsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJvcGFxdWUtZm9ybS1jb250cm9sL3N0ZW0iLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNzQsCiAgICAgICAgNTIsCiAgICAgICAgNCwKICAgICAgICAxNgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJvcGFxdWUtZm9ybS1jb250cm9sL2luc2lkZS1nYXAiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyODgsCiAgICAgICAgNTIsCiAgICAgICAgNDAsCiAgICAgICAgMTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAib3BhcXVlLWZvcm0tY29udHJvbC9hYm92ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI3MiwKICAgICAgICA3NiwKICAgICAgICA2NCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogIm9wYXF1ZS1mb3JtLWNvbnRyb2wvYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNzIsCiAgICAgICAgMzIsCiAgICAgICAgNjQsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJvcGFxdWUtZm9ybS1jb250cm9sL2xlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNjQsCiAgICAgICAgNDIsCiAgICAgICAgNCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJvcGFxdWUtZm9ybS1jb250cm9sL3JpZ2h0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzQwLAogICAgICAgIDQyLAogICAgICAgIDQsCiAgICAgICAgMjQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiemVyby1hbHBoYS1mb3JtLWNvbnRyb2wvZm9vdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQxMiwKICAgICAgICA0MiwKICAgICAgICA0OCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInplcm8tYWxwaGEtZm9ybS1jb250cm9sL3N0ZW0iLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MDIsCiAgICAgICAgNTIsCiAgICAgICAgNCwKICAgICAgICAxNgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJ6ZXJvLWFscGhhLWZvcm0tY29udHJvbC9pbnNpZGUtZ2FwIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDE2LAogICAgICAgIDUyLAogICAgICAgIDQwLAogICAgICAgIDE2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInplcm8tYWxwaGEtZm9ybS1jb250cm9sL2Fib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDAwLAogICAgICAgIDc2LAogICAgICAgIDY0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiemVyby1hbHBoYS1mb3JtLWNvbnRyb2wvYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MDAsCiAgICAgICAgMzIsCiAgICAgICAgNjQsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJ6ZXJvLWFscGhhLWZvcm0tY29udHJvbC9sZWZ0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzkyLAogICAgICAgIDQyLAogICAgICAgIDQsCiAgICAgICAgMjQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiemVyby1hbHBoYS1mb3JtLWNvbnRyb2wvcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0NjgsCiAgICAgICAgNDIsCiAgICAgICAgNCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJwYWdlL29yaWVudGF0aW9uIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDk4LAogICAgICAgIDk4LAogICAgICAgIDQsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJwYWdlL3Rlcm1pbmFsLWFscGhhLWFjdGl2ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQ5OCwKICAgICAgICAxOCwKICAgICAgICA0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAicGFnZS91cHBlci1wYXBlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDgsCiAgICAgICAgODgsCiAgICAgICAgNDcyLAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAicGFnZS9sb3dlci1wYXBlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDgsCiAgICAgICAgMTIsCiAgICAgICAgNDcyLAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9CiAgXQp9Cg==";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "12.5.5")]
    public void NormalAppearanceCompositesIndependentlyOfTerminalPageAlpha(int dpi)
    {
        byte[] pdf = Decode(Pdf, "ad5f74804beaa68d249ca7159ca347bedf4d4809860b8437a186f97c6cf4fdb4");
        byte[] oracleBytes = Decode(Oracle, "04f12344c861b80ad0ee668ad85e2a4bdb007487cb67c0b3fe0bbdccdaf03891");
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
        Assert.Equal(512 * scale, image.Width);
        Assert.Equal(112 * scale, image.Height);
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
        int expectedVisits = 10208;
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
        string name = "annotation-alpha-one" + "-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

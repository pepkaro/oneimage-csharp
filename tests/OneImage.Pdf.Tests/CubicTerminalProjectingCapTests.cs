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

// ISO 32000-1:2008 8.4.3.3/8.5.2.2: projecting cap follows the cubic terminal tangent.
// Exact opaque RGB interiors; independent flat geometry; no external assets.
public sealed class CubicTerminalProjectingCapTests
{
    private const string Pdf = "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgQ3ViaWMgdGVybWluYWwgcHJvamVjdGluZyBjYXAKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9Db3VudCAxIC9LaWRzIFszIDAgUl0gPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA4OTYgMjA4XSAvUmVzb3VyY2VzIDw8ID4+IC9Db250ZW50cyA0IDAgUiA+PgplbmRvYmoKNCAwIG9iago8PCAgL0xlbmd0aCAzMzAgPj4Kc3RyZWFtCjAgZyAwIEcgMzIgdyAyIEogMCBqIFtdIDAgZCAzMiAzMiBtIDEyOCAzMiAxMjggODAgMTI4IDEyOCBjIFMKMCBnIDAgRyAzMiB3IDAgSiAwIGogW10gMCBkIDI1NiAzMiBtIDM1MiAzMiAzNTIgODAgMzUyIDEyOCBjIFMKMCBnIDAgRyAzMiB3IDAgSiAwIGogW10gMCBkIDQ4MCAzMiBtIDU3NiAzMiA1NzYgODAgNTc2IDEyOCBjIFMKNTg3LjMxMzcwOCAxMTYuNjg2MjkyIG0gNTk4LjYyNzQxNyAxMjguMDAwMDAwIGwgNTc2LjAwMDAwMCAxNTAuNjI3NDE3IGwgNTY0LjY4NjI5MiAxMzkuMzEzNzA4IGwgaCBmCjAgZyA3ODQgOTYgMzIgNDggcmUgZgowIGcgODgwIDE5MiA4IDggcmUgZgplbmRzdHJlYW0KZW5kb2JqCnhyZWYKMCA1CjAwMDAwMDAwMDAgNjU1MzUgZiAKMDAwMDAwMDA1NCAwMDAwMCBuIAowMDAwMDAwMTAzIDAwMDAwIG4gCjAwMDAwMDAxNjAgMDAwMDAgbiAKMDAwMDAwMDI2NCAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDUgL1Jvb3QgMSAwIFIgPj4Kc3RhcnR4cmVmCjY0NgolJUVPRgo=";
    private const string Oracle = "ewogICJ3aWR0aCI6IDg5NiwKICAiaGVpZ2h0IjogMjA4LAogICJyZWdpb25zIjogWwogICAgewogICAgICAiaWQiOiAic3ViamVjdC90YW5nZW50LW9ubHktbG9iZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDExNiwKICAgICAgICAxMzIsCiAgICAgICAgMiwKICAgICAgICAyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvY2FwLWNlbnRlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEzMCwKICAgICAgICAxMzIsCiAgICAgICAgNCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3Qvc3F1YXJlLWNvcm5lciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDExNCwKICAgICAgICAxNDAsCiAgICAgICAgMSwKICAgICAgICAyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvYm9keS1jb3JlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTI0LAogICAgICAgIDExMiwKICAgICAgICA4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9sZWZ0LXBhcGVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTAwLAogICAgICAgIDEzMiwKICAgICAgICA4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9yaWdodC1wYXBlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE1NiwKICAgICAgICAxMzIsCiAgICAgICAgOCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvdG9wLXBhcGVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTEyLAogICAgICAgIDE2MCwKICAgICAgICA0OCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvcGFzdC1oYWxmLXdpZHRoLXByb2plY3Rpb24iLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMjQsCiAgICAgICAgMTQ4LAogICAgICAgIDgsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJidXR0L3RhbmdlbnQtb25seS1sb2JlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzQwLAogICAgICAgIDEzMiwKICAgICAgICAyLAogICAgICAgIDIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiYnV0dC9jYXAtY2VudGVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzU0LAogICAgICAgIDEzMiwKICAgICAgICA0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiYnV0dC9zcXVhcmUtY29ybmVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzM4LAogICAgICAgIDE0MCwKICAgICAgICAxLAogICAgICAgIDIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiYnV0dC9ib2R5LWNvcmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzNDgsCiAgICAgICAgMTEyLAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJidXR0L2xlZnQtcGFwZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMjQsCiAgICAgICAgMTMyLAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJidXR0L3JpZ2h0LXBhcGVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzgwLAogICAgICAgIDEzMiwKICAgICAgICA4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiYnV0dC90b3AtcGFwZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMzYsCiAgICAgICAgMTYwLAogICAgICAgIDQ4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiYnV0dC9wYXN0LWhhbGYtd2lkdGgtcHJvamVjdGlvbiIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDM0OCwKICAgICAgICAxNDgsCiAgICAgICAgOCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImNob3JkLWNhcC90YW5nZW50LW9ubHktbG9iZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDU2NCwKICAgICAgICAxMzIsCiAgICAgICAgMiwKICAgICAgICAyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImNob3JkLWNhcC9jYXAtY2VudGVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNTc4LAogICAgICAgIDEzMiwKICAgICAgICA0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiY2hvcmQtY2FwL3NxdWFyZS1jb3JuZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICA1NjIsCiAgICAgICAgMTQwLAogICAgICAgIDEsCiAgICAgICAgMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJjaG9yZC1jYXAvYm9keS1jb3JlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNTcyLAogICAgICAgIDExMiwKICAgICAgICA4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiY2hvcmQtY2FwL2xlZnQtcGFwZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICA1NDgsCiAgICAgICAgMTMyLAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJjaG9yZC1jYXAvcmlnaHQtcGFwZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICA2MDQsCiAgICAgICAgMTMyLAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJjaG9yZC1jYXAvdG9wLXBhcGVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNTYwLAogICAgICAgIDE2MCwKICAgICAgICA0OCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvdGFuZ2VudC1vbmx5LWxvYmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICA3ODgsCiAgICAgICAgMTMyLAogICAgICAgIDIsCiAgICAgICAgMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2NhcC1jZW50ZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICA4MDIsCiAgICAgICAgMTMyLAogICAgICAgIDQsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L3NxdWFyZS1jb3JuZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICA3ODYsCiAgICAgICAgMTQwLAogICAgICAgIDEsCiAgICAgICAgMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2JvZHktY29yZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDc5NiwKICAgICAgICAxMTIsCiAgICAgICAgOCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvbGVmdC1wYXBlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDc3MiwKICAgICAgICAxMzIsCiAgICAgICAgOCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvcmlnaHQtcGFwZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICA4MjgsCiAgICAgICAgMTMyLAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L3RvcC1wYXBlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDc4NCwKICAgICAgICAxNjAsCiAgICAgICAgNDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L3Bhc3QtaGFsZi13aWR0aC1wcm9qZWN0aW9uIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNzk2LAogICAgICAgIDE0OCwKICAgICAgICA4LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAicGFnZS9vcmllbnRhdGlvbiIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDg4MiwKICAgICAgICAxOTQsCiAgICAgICAgNCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInBhZ2UvYm90dG9tLWxlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyLAogICAgICAgIDIsCiAgICAgICAgOCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInBhZ2UvdG9wLWxlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyLAogICAgICAgIDE5NiwKICAgICAgICA4LAogICAgICAgIDgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9CiAgXQp9Cg==";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.4.3.3")]
    public void ProjectingCapUsesTerminalTangentInsteadOfEndpointChord(int dpi)
    {
        byte[] pdf = Decode(Pdf, "afa4ff1a6493997ceef09bb60930fc3fe404b8d289d9a6a5dc4fe5367bc5acf4");
        byte[] oracleBytes = Decode(Oracle, "25c6a68d04bc4169254efa75c4121b5045d4b422aefefd1697e2c3d7c190d387");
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
        Assert.Equal(208 * scale, image.Height);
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
        int expectedVisits = 2632;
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
        string name = "cubic-terminal-projecting-cap" + "-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

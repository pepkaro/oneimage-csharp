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

// ISO 32000-1:2008 8.7.4.2 Table77: sh neither uses nor alters the current color.
// Exact opaque RGB interiors; independent flat geometry; no external assets.
public sealed class ShadingPreservesCallerColorsTests
{
    private const string Pdf = "JVBERi0xLjcKJSBPcmlnaW5hbCBNSVQgZGlyZWN0IHNoYWRpbmcgcHJlc2VydmVzIGNhbGxlciBjb2xvcnMKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9Db3VudCAxIC9LaWRzIFszIDAgUl0gPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCAyNTYgMTc2XSAvQ3JvcEJveCBbMCAwIDI1NiAxNzZdIC9SZXNvdXJjZXMgPDwgL1NoYWRpbmcgPDwgL1NoMCA1IDAgUiA+PiA+PiAvQ29udGVudHMgNCAwIFIgPj4KZW5kb2JqCjQgMCBvYmoKPDwgL0xlbmd0aCAxODkgPj4Kc3RyZWFtCnEKMSAwIDAgcmcgMCAwIDEgUkcgMTIgdyAwIEoKL1NoMCBzaAo5NiAxMTIgNDggMzIgcmUgZgoxNjggMTI4IG0gMjE2IDEyOCBsIFMKUQpxCjAgMCAwIHJnIDE2IDMyIDIwOCA0OCByZSBmCjEgMCAwIHJnIDk2IDQwIDQ4IDMyIHJlIGYKMCAwIDEgcmcgMTY4IDUwIDQ4IDEyIHJlIGYKMCAwIDAgcmcgMjM2IDE2MCA2IDYgcmUgZgpRCmVuZHN0cmVhbQplbmRvYmoKNSAwIG9iago8PCAvU2hhZGluZ1R5cGUgMiAvQ29sb3JTcGFjZSAvRGV2aWNlR3JheSAvQ29vcmRzIFsxNiAxMDQgMjI0IDEwNF0gL0V4dGVuZCBbdHJ1ZSB0cnVlXSAvQkJveCBbMTYgMTA0IDIyNCAxNTJdIC9GdW5jdGlvbiA8PCAvRnVuY3Rpb25UeXBlIDIgL0RvbWFpbiBbMCAxXSAvUmFuZ2UgWzAgMV0gL0MwIFswXSAvQzEgWzBdIC9OIDEgPj4gPj4KZW5kb2JqCnhyZWYKMCA2CjAwMDAwMDAwMDAgNjU1MzUgZiAKMDAwMDAwMDA2MyAwMDAwMCBuIAowMDAwMDAwMTEyIDAwMDAwIG4gCjAwMDAwMDAxNjkgMDAwMDAgbiAKMDAwMDAwMDMyMiAwMDAwMCBuIAowMDAwMDAwNTYxIDAwMDAwIG4gCnRyYWlsZXIKPDwgL1NpemUgNiAvUm9vdCAxIDAgUiA+PgpzdGFydHhyZWYKNzY5CiUlRU9GCg==";
    private const string Oracle = "ewogICJpZCI6ICJJU08tU0gtQ09MT1ItUFJFU0VSVkUtMDEiLAogICJsaWNlbnNlIjogIk1JVCIsCiAgImNsYXVzZSI6ICJJU08gMzIwMDAtMToyMDA4IDguNy40LjIgVGFibGU3NyIsCiAgIndpZHRoIjogMjU2LAogICJoZWlnaHQiOiAxNzYsCiAgImNvb3JkaW5hdGVzIjogIlBERiBwb2ludHMgYm90dG9tLWxlZnQiLAogICJyZWdpb25zIjogWwogICAgewogICAgICAiaWQiOiAic3ViamVjdC9zaGFkaW5nLW9yLWZsYXQtYmxhY2siLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNCwKICAgICAgICAxMTIsCiAgICAgICAgNDAsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9maWxsLXJlZCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEwMCwKICAgICAgICAxMTYsCiAgICAgICAgNDAsCiAgICAgICAgMjQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L3N0cm9rZS1ibHVlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTcyLAogICAgICAgIDEyNCwKICAgICAgICA0MCwKICAgICAgICA4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9yZWQtYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMDAsCiAgICAgICAgMTA4LAogICAgICAgIDQwLAogICAgICAgIDIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9yZWQtYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMDAsCiAgICAgICAgMTQ2LAogICAgICAgIDQwLAogICAgICAgIDIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9ibHVlLWJlbG93IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTcyLAogICAgICAgIDExMiwKICAgICAgICA0MCwKICAgICAgICA2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3QvYmx1ZS1hYm92ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE3MiwKICAgICAgICAxMzgsCiAgICAgICAgNDAsCiAgICAgICAgNgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L2JhbmQtcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyMTgsCiAgICAgICAgMTEyLAogICAgICAgIDQsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9iYW5kLWxlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxOCwKICAgICAgICAxMTIsCiAgICAgICAgNCwKICAgICAgICAzMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJzdWJqZWN0L291dHNpZGUtbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDgsCiAgICAgICAgMTEyLAogICAgICAgIDQsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAic3ViamVjdC9vdXRzaWRlLWFib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjQsCiAgICAgICAgMTU2LAogICAgICAgIDE5MiwKICAgICAgICAzCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogInN1YmplY3Qvb3V0c2lkZS1iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0LAogICAgICAgIDk3LAogICAgICAgIDE5MiwKICAgICAgICAzCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvc2hhZGluZy1vci1mbGF0LWJsYWNrIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjQsCiAgICAgICAgNDAsCiAgICAgICAgNDAsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9maWxsLXJlZCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEwMCwKICAgICAgICA0NCwKICAgICAgICA0MCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvc3Ryb2tlLWJsdWUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNzIsCiAgICAgICAgNTIsCiAgICAgICAgNDAsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgImlkIjogImZsYXQvcmVkLWJlbG93IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTAwLAogICAgICAgIDM2LAogICAgICAgIDQwLAogICAgICAgIDIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9yZWQtYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMDAsCiAgICAgICAgNzQsCiAgICAgICAgNDAsCiAgICAgICAgMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2JsdWUtYmVsb3ciLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNzIsCiAgICAgICAgNDAsCiAgICAgICAgNDAsCiAgICAgICAgNgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2JsdWUtYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNzIsCiAgICAgICAgNjYsCiAgICAgICAgNDAsCiAgICAgICAgNgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2JhbmQtcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyMTgsCiAgICAgICAgNDAsCiAgICAgICAgNCwKICAgICAgICAzMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJpZCI6ICJmbGF0L2JhbmQtbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE4LAogICAgICAgIDQwLAogICAgICAgIDQsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9vdXRzaWRlLWxlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICA4LAogICAgICAgIDQwLAogICAgICAgIDQsCiAgICAgICAgMzIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9vdXRzaWRlLWFib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjQsCiAgICAgICAgODQsCiAgICAgICAgMTkyLAogICAgICAgIDMKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAiZmxhdC9vdXRzaWRlLWJlbG93IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjQsCiAgICAgICAgMjUsCiAgICAgICAgMTkyLAogICAgICAgIDMKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAib3JpZW50YXRpb24tbWFya2VyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjM3LAogICAgICAgIDE2MSwKICAgICAgICA0LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAiaWQiOiAicGFwZXItY29ybmVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNCwKICAgICAgICA0LAogICAgICAgIDgsCiAgICAgICAgOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0KICBdLAogICJtb2RlbF9jaGVja3MiOiB7CiAgICAiNzIiOiB7CiAgICAgICJ2aXNpdHMiOiA5NTUyLAogICAgICAibGl0ZXJhbF93cm9uZyI6IDAsCiAgICAgICJ3cm9uZ19tb2RlbHMiOiB7CiAgICAgICAgInBhaW50LXNoLXdpdGgtY2FsbGVyLWZpbGwiOiAyMTc2LAogICAgICAgICJsZWFrLXNoYWRpbmctYmxhY2staW50by1ib3RoLWNvbG9ycyI6IDEyODAsCiAgICAgICAgImxlYWstZ3JheS1jb2xvci1zcGFjZSI6IDEyODAKICAgICAgfQogICAgfSwKICAgICIxNDQiOiB7CiAgICAgICJ2aXNpdHMiOiAzODIwOCwKICAgICAgImxpdGVyYWxfd3JvbmciOiAwLAogICAgICAid3JvbmdfbW9kZWxzIjogewogICAgICAgICJwYWludC1zaC13aXRoLWNhbGxlci1maWxsIjogODcwNCwKICAgICAgICAibGVhay1zaGFkaW5nLWJsYWNrLWludG8tYm90aC1jb2xvcnMiOiA1MTIwLAogICAgICAgICJsZWFrLWdyYXktY29sb3Itc3BhY2UiOiA1MTIwCiAgICAgIH0KICAgIH0KICB9LAogICJzY29wZSI6ICJEaXJlY3Qgc2ggdXNlcyBpdHMgb3duIERldmljZUdyYXkgc2hhZGluZyBjb2xvcnMgYW5kIHByZXNlcnZlcyB0aGUgY2FsbGVyIERldmljZVJHQiBmaWxsIHJlZCBhbmQgc3Ryb2tlIGJsdWUgZm9yIGZvbGxvd2luZyBwYWludHMuIE5vIHBhdHRlcm4gRXh0R1N0YXRlLCBhbHBoYSwgZ3JvdXAsIGdyYWRpZW50IHJvdW5kaW5nIG9yIHVwc3RyZWFtLXBhcml0eSBjbGFpbS4iCn0K";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.7.4.2")]
    public void ShKeepsCallerFillAndStrokeColors(int dpi)
    {
        byte[] pdf = Decode(Pdf, "ccc18080bf9229a148d26b01a37cfef9e428ae99735867ac2ff7ec89ab1a6e6d");
        byte[] oracleBytes = Decode(Oracle, "3d040ff82fe23a8241d1a58e2b1b1d9900be3fb7811a3d6b8252613871a5b5fa");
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
        Assert.Equal(256 * scale, image.Width);
        Assert.Equal(176 * scale, image.Height);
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
        int expectedVisits = 9552;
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
        string name = "sh-color-preserve" + "-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

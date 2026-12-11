// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// Type7 flag3 continues from the previous bottom edge; explicit patches and flat geometry are controls.
// Original MIT PDF with independently specified interior guards and vector controls.
public sealed class TensorFlagThreeContinuationTests
{
    private const string Pdf = "JVBERi0xLjcKJeLjz9MKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9Db3VudCAxIC9LaWRzIFszIDAgUl0gPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA0MzIgMTUyXSAvQ3JvcEJveCBbMCAwIDQzMiAxNTJdIC9SZXNvdXJjZXMgPDwgL1NoYWRpbmcgPDwgL1MgNSAwIFIgL0MgNiAwIFIgPj4gPj4gL0NvbnRlbnRzIDQgMCBSID4+CmVuZG9iago0IDAgb2JqCjw8ICAvTGVuZ3RoIDk2ID4+CnN0cmVhbQpxIDEgMCAwIDEgMTYgMCBjbSAvUyBzaCBRCnEgMSAwIDAgMSAxNjAgMCBjbSAvQyBzaCBRCjAgZyAzMjggMjQgNzIgOTYgcmUgZgowIGcgMTYgMTM2IDE2IDYgcmUgZgoKZW5kc3RyZWFtCmVuZG9iago1IDAgb2JqCjw8IC9TaGFkaW5nVHlwZSA3IC9Db2xvclNwYWNlIC9EZXZpY2VHcmF5IC9CaXRzUGVyQ29vcmRpbmF0ZSA4IC9CaXRzUGVyQ29tcG9uZW50IDggL0JpdHNQZXJGbGFnIDggL0RlY29kZSBbMCAyNTUgMCAyNTUgMCAxXSAvTGVuZ3RoIDY0ID4+CnN0cmVhbQoAGEgYWBhoGHgweEh4YHhgaGBYYEhISDBIMFgwaEhoSFgAAAAAAxg4GCgYGDAYSBhgGGAoYDhIODA4MChIKAAACmVuZHN0cmVhbQplbmRvYmoKNiAwIG9iago8PCAvU2hhZGluZ1R5cGUgNyAvQ29sb3JTcGFjZSAvRGV2aWNlR3JheSAvQml0c1BlckNvb3JkaW5hdGUgOCAvQml0c1BlckNvbXBvbmVudCA4IC9CaXRzUGVyRmxhZyA4IC9EZWNvZGUgWzAgMjU1IDAgMjU1IDAgMV0gL0xlbmd0aCA3NCA+PgpzdHJlYW0KABhIGFgYaBh4MHhIeGB4YGhgWGBISEgwSDBYMGhIaEhYAAAAAABgSEhIMEgYSBg4GCgYGDAYSBhgGGAoYDhIODA4MChIKAAAAAAKZW5kc3RyZWFtCmVuZG9iagp4cmVmCjAgNwowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwMTUgMDAwMDAgbiAKMDAwMDAwMDA2NCAwMDAwMCBuIAowMDAwMDAwMTIxIDAwMDAwIG4gCjAwMDAwMDAyODEgMDAwMDAgbiAKMDAwMDAwMDQyOCAwMDAwMCBuIAowMDAwMDAwNjYzIDAwMDAwIG4gCnRyYWlsZXIKPDwgL1NpemUgNyAvUm9vdCAxIDAgUiA+PgpzdGFydHhyZWYKOTA4CiUlRU9GCg==";
    private const string Oracle = "ewogICJpZCI6ICJJU08tVEVOU09SLUZMQUczLUJPVFRPTS1FREdFLTAxIiwKICAibGljZW5zZSI6ICJNSVQiLAogICJ3aWR0aCI6IDQzMiwKICAiaGVpZ2h0IjogMTUyLAogICJkcGlzIjogWwogICAgNzIsCiAgICAxNDQKICBdLAogICJ0b2xlcmFuY2UiOiAwLAogICJjb29yZGluYXRlcyI6ICJQREYgYm90dG9tLWxlZnQgaGFsZi1vcGVuIGluc2V0IGd1YXJkcyIsCiAgInJlZ2lvbnMiOiBbCiAgICB7CiAgICAgICJuYW1lIjogImZsYWczL2luaXRpYWwiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0NCwKICAgICAgICA3NiwKICAgICAgICA2NCwKICAgICAgICA0MAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYWczL2NvbnRpbnVlZCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDQ0LAogICAgICAgIDI4LAogICAgICAgIDY0LAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhZzMvYWJvdmUiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MCwKICAgICAgICAxMjQsCiAgICAgICAgNzIsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYWczL2JlbG93IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDAsCiAgICAgICAgMTYsCiAgICAgICAgNzIsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYWczL2xlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMiwKICAgICAgICAyNCwKICAgICAgICA0LAogICAgICAgIDk2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhZzMvcmlnaHQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMTYsCiAgICAgICAgMjQsCiAgICAgICAgNCwKICAgICAgICA5NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImV4cGxpY2l0MC9pbml0aWFsIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTg4LAogICAgICAgIDc2LAogICAgICAgIDY0LAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZXhwbGljaXQwL2NvbnRpbnVlZCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE4OCwKICAgICAgICAyOCwKICAgICAgICA2NCwKICAgICAgICA0MAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImV4cGxpY2l0MC9hYm92ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE4NCwKICAgICAgICAxMjQsCiAgICAgICAgNzIsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImV4cGxpY2l0MC9iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE4NCwKICAgICAgICAxNiwKICAgICAgICA3MiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZXhwbGljaXQwL2xlZnQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNzYsCiAgICAgICAgMjQsCiAgICAgICAgNCwKICAgICAgICA5NgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImV4cGxpY2l0MC9yaWdodCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI2MCwKICAgICAgICAyNCwKICAgICAgICA0LAogICAgICAgIDk2CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC9pbml0aWFsIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzMyLAogICAgICAgIDc2LAogICAgICAgIDY0LAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC9jb250aW51ZWQiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMzIsCiAgICAgICAgMjgsCiAgICAgICAgNjQsCiAgICAgICAgNDAKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJmbGF0L2Fib3ZlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzI4LAogICAgICAgIDEyNCwKICAgICAgICA3MiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC9iZWxvdyIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDMyOCwKICAgICAgICAxNiwKICAgICAgICA3MiwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC9sZWZ0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMzIwLAogICAgICAgIDI0LAogICAgICAgIDQsCiAgICAgICAgOTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJmbGF0L3JpZ2h0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgNDA0LAogICAgICAgIDI0LAogICAgICAgIDQsCiAgICAgICAgOTYKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJvcmllbnRhdGlvbiIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIwLAogICAgICAgIDEzOCwKICAgICAgICA4LAogICAgICAgIDIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJtYXJrZXItcGFwZXIiLAogICAgICAicmVjdCI6IFsKICAgICAgICA0MCwKICAgICAgICAxMzgsCiAgICAgICAgOCwKICAgICAgICAyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiYm90dG9tLXBhcGVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDQzMiwKICAgICAgICAxMAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0KICBdCn0K";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "8.7.4.5.8")]
    public void TensorFlagThreeReusesThePreviousBottomEdge(int dpi)
    {
        byte[] pdf = Decode(Pdf, "a2de038fb2c48e13299afb2b36e30bf55915184753f74a159f9f447357d9e73a");
        byte[] oracleBytes = Decode(Oracle, "3b62eb419e940d0acc7c76595960243081a20af15f5e41266d5f3addd9cc630e");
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
        Assert.Equal(432 * scale, image.Width);
        Assert.Equal(152 * scale, image.Height);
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
        Assert.Equal(23744 * scale * scale, visits);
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
        string name = "tensor-flag3-bottom-edge-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

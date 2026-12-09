// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// ISO32000-1:2008 12.5.2/Table164 Rect; secondary7.3.10 and12.5.5.
// Individual numeric coordinate references, not an indirect rectangle-array object.
public sealed class AnnotationRectIndirectCoordinatesTests
{
    private const string Pdf = "JVBERi0xLjcKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9Db3VudCAxIC9LaWRzIFszIDAgUl0gPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCAyNjggMTA0XSAvQ3JvcEJveCBbMCAwIDI2OCAxMDRdIC9Sb3RhdGUgMCAvUmVzb3VyY2VzIDw8ID4+IC9Db250ZW50cyA0IDAgUiAvQW5ub3RzIFs3IDAgUiA2IDAgUl0gPj4KZW5kb2JqCjQgMCBvYmoKPDwgIC9MZW5ndGggNzcgPj4Kc3RyZWFtCnEKMCAwIDEgcmcgMTg4IDI0IDU2IDQwIHJlIGYKMSAwIDAgcmcgMTg4IDI0IDE0IDEwIHJlIGYKMCBnIDI1MiA4IDggOCByZSBmClEKCmVuZHN0cmVhbQplbmRvYmoKNSAwIG9iago8PCAvVHlwZSAvWE9iamVjdCAvU3VidHlwZSAvRm9ybSAvRm9ybVR5cGUgMSAvQkJveCBbLTQgNiAyNCAyNl0gL01hdHJpeCBbMSAwIDAgMSAwIDBdIC9SZXNvdXJjZXMgPDwgPj4gL0xlbmd0aCA1MiA+PgpzdHJlYW0KcQowIDAgMSByZyAtNCA2IDI4IDIwIHJlIGYKMSAwIDAgcmcgLTQgNiA3IDUgcmUgZgpRCgplbmRzdHJlYW0KZW5kb2JqCjYgMCBvYmoKPDwgL1R5cGUgL0Fubm90IC9TdWJ0eXBlIC9TdGFtcCAvUCAzIDAgUiAvUmVjdCBbMTA0IDI0IDE2MCA2NF0gL0YgNCAvQm9yZGVyIFswIDAgMF0gL0FQIDw8IC9OIDUgMCBSID4+ID4+CmVuZG9iago3IDAgb2JqCjw8IC9UeXBlIC9Bbm5vdCAvU3VidHlwZSAvU3RhbXAgL1AgMyAwIFIgL1JlY3QgWzggMCBSIDkgMCBSIDEwIDAgUiAxMSAwIFJdIC9GIDQgL0JvcmRlciBbMCAwIDBdIC9BUCA8PCAvTiA1IDAgUiA+PiA+PgplbmRvYmoKOCAwIG9iagoyMAplbmRvYmoKOSAwIG9iagoyNAplbmRvYmoKMTAgMCBvYmoKNzYKZW5kb2JqCjExIDAgb2JqCjY0CmVuZG9iagp4cmVmCjAgMTIKMDAwMDAwMDAwMCA2NTUzNSBmIAowMDAwMDAwMDA5IDAwMDAwIG4gCjAwMDAwMDAwNTggMDAwMDAgbiAKMDAwMDAwMDExNSAwMDAwMCBuIAowMDAwMDAwMjc0IDAwMDAwIG4gCjAwMDAwMDA0MDIgMDAwMDAgbiAKMDAwMDAwMDYwNCAwMDAwMCBuIAowMDAwMDAwNzI1IDAwMDAwIG4gCjAwMDAwMDA4NTggMDAwMDAgbiAKMDAwMDAwMDg3NiAwMDAwMCBuIAowMDAwMDAwODk0IDAwMDAwIG4gCjAwMDAwMDA5MTMgMDAwMDAgbiAKdHJhaWxlcgo8PCAvU2l6ZSAxMiAvUm9vdCAxIDAgUiA+PgpzdGFydHhyZWYKOTMyCiUlRU9GCg==";
    private const string Oracle = "ewogICJzY2hlbWEiOiAxLAogICJpZCI6ICJJU08tQU5OT1QtUkVDVC1JTkRJUkVDVC1DT09SRElOQVRFUy0wMSIsCiAgIndpZHRoIjogMjY4LAogICJoZWlnaHQiOiAxMDQsCiAgImNvb3JkaW5hdGVzIjogIlBERiB4IHJpZ2h0L3kgdXAsIGludGVnZXIgcmVjdGFuZ2xlcywgb3BhcXVlIGV4YWN0IFJHQiBpbnRlcmlvcnMiLAogICJyZWdpb25zIjogWwogICAgewogICAgICAibmFtZSI6ICJpbmRpcmVjdC1ibHVlLW1haW4iLAogICAgICAicmVjdCI6IFsKICAgICAgICAzOCwKICAgICAgICAzMCwKICAgICAgICAzMiwKICAgICAgICAyOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiaW5kaXJlY3QtYmx1ZS11cHBlci1sZWZ0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjMsCiAgICAgICAgMzgsCiAgICAgICAgOCwKICAgICAgICAyMAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiaW5kaXJlY3QtcmVkLW1hcmtlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIzLAogICAgICAgIDI3LAogICAgICAgIDgsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiaW5kaXJlY3QtbGVmdC13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEyLAogICAgICAgIDMwLAogICAgICAgIDQsCiAgICAgICAgMjgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJpbmRpcmVjdC1yaWdodC13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDgwLAogICAgICAgIDMwLAogICAgICAgIDQsCiAgICAgICAgMjgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJpbmRpcmVjdC1iZWxvdy13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0LAogICAgICAgIDE2LAogICAgICAgIDQ4LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJpbmRpcmVjdC1hYm92ZS13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0LAogICAgICAgIDY4LAogICAgICAgIDQ4LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJkaXJlY3QtYmx1ZS1tYWluIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTIyLAogICAgICAgIDMwLAogICAgICAgIDMyLAogICAgICAgIDI4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJkaXJlY3QtYmx1ZS11cHBlci1sZWZ0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTA3LAogICAgICAgIDM4LAogICAgICAgIDgsCiAgICAgICAgMjAKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImRpcmVjdC1yZWQtbWFya2VyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTA3LAogICAgICAgIDI3LAogICAgICAgIDgsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZGlyZWN0LWxlZnQtd2hpdGUiLAogICAgICAicmVjdCI6IFsKICAgICAgICA5NiwKICAgICAgICAzMCwKICAgICAgICA0LAogICAgICAgIDI4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZGlyZWN0LXJpZ2h0LXdoaXRlIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTY0LAogICAgICAgIDMwLAogICAgICAgIDQsCiAgICAgICAgMjgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJkaXJlY3QtYmVsb3ctd2hpdGUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxMDgsCiAgICAgICAgMTYsCiAgICAgICAgNDgsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImRpcmVjdC1hYm92ZS13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEwOCwKICAgICAgICA2OCwKICAgICAgICA0OCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC1ibHVlLW1haW4iLAogICAgICAicmVjdCI6IFsKICAgICAgICAyMDYsCiAgICAgICAgMzAsCiAgICAgICAgMzIsCiAgICAgICAgMjgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYXQtYmx1ZS11cHBlci1sZWZ0IiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTkxLAogICAgICAgIDM4LAogICAgICAgIDgsCiAgICAgICAgMjAKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYXQtcmVkLW1hcmtlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE5MSwKICAgICAgICAyNywKICAgICAgICA4LAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYXQtbGVmdC13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE4MCwKICAgICAgICAzMCwKICAgICAgICA0LAogICAgICAgIDI4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC1yaWdodC13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI0OCwKICAgICAgICAzMCwKICAgICAgICA0LAogICAgICAgIDI4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC1iZWxvdy13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE5MiwKICAgICAgICAxNiwKICAgICAgICA0OCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC1hYm92ZS13aGl0ZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDE5MiwKICAgICAgICA2OCwKICAgICAgICA0OCwKICAgICAgICA0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAib3JpZW50YXRpb24tbWFya2VyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjU0LAogICAgICAgIDEwLAogICAgICAgIDQsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInVwcGVyLXBhcGVyIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgOCwKICAgICAgICA4OCwKICAgICAgICAyNTIsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMjU1CiAgICAgIF0KICAgIH0KICBdLAogICJ2aXNpdHNfNzIiOiA2MTEyLAogICJ2aXNpdHNfMTQ0IjogMjQ0NDgsCiAgInByaW1hcnkiOiAiMTIuNS4yL1RhYmxlMTY0IiwKICAic2Vjb25kYXJ5IjogWwogICAgIjcuMy4xMCIsCiAgICAiNy45LjUiLAogICAgIjEyLjUuNSIKICBdLAogICJzY29wZSI6ICJJbmRpdmlkdWFsIG51bWVyaWMgUmVjdCByZWZlcmVuY2VzIHJlc29sdmUgYmVmb3JlIG5vcm1hbCBzdGF0aWMgYXBwZWFyYW5jZSBwbGFjZW1lbnQ7IG5vIHBhcnNlci11bml0LCBuZXcgZml0dGluZyBydWxlIG9yIHdob2xlLWFycmF5IGluZGlyZWN0aW9uIGNyZWRpdCIKfQo=";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "12.5.2")]
    public void IndirectRectCoordinatesMatchDirectAndFlatPlacement(int dpi)
    {
        byte[] pdf = Decode(Pdf, "1e6f33982189ceddf94e12b55a547221ef83914b77586a29ca9b2156cdf0ebec");
        byte[] oracleBytes = Decode(Oracle, "16ce55906027fd48dbbba46ecf2783738d7491f93f71dcc6202f22136dfcc9fa");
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
        Assert.Equal(268 * scale, image.Width);
        Assert.Equal(104 * scale, image.Height);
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
        Assert.Equal(6112 * scale * scale, visits);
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
        string name = "annotation-rect-indirect-coordinates-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}

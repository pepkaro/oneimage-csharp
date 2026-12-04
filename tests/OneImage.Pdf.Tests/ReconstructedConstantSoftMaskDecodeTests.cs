// SPDX-License-Identifier: MIT
using System.IO.Compression;
using System.Security.Cryptography;

namespace OneImage.Pdf.Tests;

// Reconstructed corroboration of the lost 800e55c constant image-SMask Decode case.
// ISO 32000-1:2008 8.9.5.2 and 11.6.5.3. Original RGB8 source and Gray8 masks.
// Both masks contain 0,85,170,255. Decode [0 0] means all transparent;
// [1 1] means all opaque. No Matte, 16-bit data or intermediate output alpha.
// First two panels use masks; last two are flat vector controls.
public class ReconstructedConstantSoftMaskDecodeTests
{
    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void ConstantDecodeOverridesEverySoftMaskSample(int dpi)
    {
        using var input = new MemoryStream(Convert.FromBase64String(
            "H4sIAAAAAAACA81UzXLTMBDO2U+xlxyLLVv+yUynhzS0dCCTkJSBodOD4mxct44VZKW0PBIv00PfAB4EVooTHNwDMMyArcTWfrurb7+V1R0PTg7Ys9jpfvn6" +
            "8Oh0YaTyLC9FAcOzc6jkQh8sRXXj3mKqpQKh9EepbhwGHsjZtXN4CO75/QrBPRZaFDIDdywyrMAnhwkcHTlYzo2j3wrY+Lkv83kFF4Fxv6Qscl1qYI3A4MlA" +
            "86+QXDfruEOc56Iv7+DCIwOLI4g4pZtgJdcqpXVM+LvR7JrKsO/vUUkIN8GjEiGu+ZpBLEpNySvgP1XBf5AB9xWWmb4CPwiMR6UViiUJY6RRGSR0B74ZCoHv" +
            "zZK9GfP3pgvng3kzZdDDQOmypjuQ8HoP5VvYVGBRZiFa3mT1ObDIDJvW2zJjnLcgA9ZRSRMx5bBt0B5iJKlrrsUJW53aCu5O1zNtLWdL27y3+dwoB+4LzLMr" +
            "00XSvJBquhIpwQO8zVOcnPbB7ee6GqM6lsuVLE3DE0pC3VErWQhNRERRUcR0SJsUok0/68Ywv9GXb51Ox/7oalOP/jL1UyXuf5n7AFM5R7tzL3fkeYN7583n" +
            "JzjH/1zu5E/lTv4HuWlj/47cdwrNh9JzvN0FURgGISxgZwvpG7BIubMxj7dtEWvZAs9v2cIkbtniuJ2vF7ZsjPHGGlqJvEBlBZ/mnxB6dDZKqe2RMNnUTke7" +
            "rZEFPnO63eejE+c7Urw+Wx0GAAA="));
        using var gzip = new GZipStream(input, CompressionMode.Decompress, leaveOpen: true);
        using var decoded = new MemoryStream();
        gzip.CopyTo(decoded);
        byte[] pdf = decoded.ToArray();
        Assert.Equal(1565, pdf.Length);
        Assert.Equal("ec1c598183d112a435ea8e35748a62fbb46308953a7b6cec9b1d1f7707229cb9",
            Convert.ToHexString(SHA256.HashData(pdf)).ToLowerInvariant());
        var image = RenderTests.Load(pdf, new PdfRenderOptions
        {
            Dpi = dpi, Annotations = PdfAnnotationRendering.None
        });
        int scale = dpi / 72;
        Assert.Equal(176 * scale, image.Width);
        Assert.Equal(64 * scale, image.Height);
        Rgb24[] pixels = image.ToArray<Rgb24>();
        Rgb24[] source = [new(255, 0, 0), new(0, 255, 0), new(0, 0, 255), new(255, 255, 255)];
        Rgb24 yellow = new(255, 255, 0);
        int checkedPixels = 0;
        foreach (var panel in new[]
        {
            (X: 8, Clear: true), (X: 48, Clear: false),
            (X: 88, Clear: true), (X: 128, Clear: false)
        })
            for (int cell = 0; cell < 4; cell++)
            {
                int left = panel.X + (cell % 2) * 16;
                int bottom = 8 + (1 - cell / 2) * 16;
                Rgb24 expected = panel.Clear ? yellow : source[cell];
                for (int y = (64 - bottom - 16 + 2) * scale; y < (64 - bottom - 2) * scale; y++)
                    for (int x = (left + 2) * scale; x < (left + 16 - 2) * scale; x++)
                    {
                        Assert.True(pixels[y * image.Width + x] == expected,
                            $"Panel {panel.X}, cell {cell}, {dpi} DPI at ({x},{y})");
                        checkedPixels++;
                    }
            }
        Assert.Equal(2304 * scale * scale, checkedPixels);
    }
}

# Original cubic dash-distance use case

- ISO 32000-1:2008 §8.4.3.6 / §8.5.2.2: dash positions are geometric user-space distances, independent of nonuniform cubic parameter t.
- [Original PDF and two selected expected images](08-Graphics/08.04-Graphics-state/08.04.03.06-Line-dash-pattern/cubic-dash-distance/).
- [Executable assertion](../../OneImage.Pdf.Tests/CubicDashDistanceTests.cs): 72 and 144 DPI, 35 exact interior regions.
- [Pinned references, focused receipts and replay](../../../tools/pdf-original-cubic-dash-distance/README.md).

One independent MIT PDF; six agreeing reference captures; two unique passing product rows, two executions; five focused analyzers, zero diagnostics. Full project CI pending. Existing holds excluded; no upstream parity credit.

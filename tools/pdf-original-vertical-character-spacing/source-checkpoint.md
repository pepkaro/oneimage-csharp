**Source-only checkpoint, 8 December 2026 UTC.** The approved cloud runner is unavailable. No fixture was generated, no reference capture or product test ran, and no GitHub draft was created for this candidate. Existing counts, reference holds, and the odd-length ASCIIHex hold remain unchanged.

Candidate `ISO-VERTICAL-TC-01`: signed character spacing in ordinary vertical writing at `Tz 100`, with `Tw 0` and no numeric `TJ` adjustments. ISO 32000-1 §9.3.2 adds `Tc` to the vertical glyph displacement; §9.4.4 gives `ty = w1 × fontSize + Tc + Tw`. Consequently positive `Tc` reduces the ordinary downward gap and negative `Tc` increases it. The primary standard copy used by the corpus has SHA-256 `9de0ca9e8570d6209e8bd48a355be8eb6ec376acfc3fc3ae97cd8730351417ff`; recheck its relevant wording before freezing the fixture. This audit also consulted the [available §9 text transcription](https://www.sinref.ru/000_uchebniki/0000_04600_raznie_13_14_2026-06/999_01-16-Adobe-ISO-32000-1-PDF-1-7_manual_2022-1/007.htm).

# Exact overlap audit

| Source | Inspected assertion and distinction |
| --- | --- |
| [Draft 122 author](https://github.com/pepkaro/oneimage-csharp/blob/41e617bda4baa13851808163b0d9e5b89d5e5a88/tools/pdf-original-vertical-cid-metrics/author.py), blob `fa7a96c37ad440ebea7c1195767777656131e9eb` | Vertical DW2/W2 origins and advances with zero character spacing; no nonzero `Tc` sequence. |
| [Draft 123 author](https://github.com/pepkaro/oneimage-csharp/blob/7f71a07a2bb5c94b26b54951f8d7b9e244d69ae7/tools/pdf-original-vertical-tj-advance/author.py), blob `9108328a17b2fb5cacf86a781f19cd304cc0d233` | Signed numeric `TJ` at Tz100 and Tc0. Tests thousandths-of-font-size adjustments, not character-spacing state. |
| [OnePDF baseline text tests](https://github.com/pepkaro/onepdf-csharp/blob/d813ec6ba9dd138f7d2a6f3b8f5a51dc9c5f4bc8/tests/OnePdf.Tests/Content/TextFormsAndLayersTests.cs), blob `1d67cb21287d450d2b1d9314c83bdfa1edb510b8` | `VerticalFontAdvancesDownward` uses two Identity-V codes with no Tc and asserts advance(0,-20). Its nonzero-Tc test is horizontal. |
| [Stock text geometry](https://github.com/pepkaro/oneimage-csharp/blob/eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12/tests/OneImage.Pdf.Tests/SpecTruth/TextPositionTests.cs), blob `7a8b3e5851d71005b137ad2571118b56c3d2abf3` | CharacterSpacing and HorizontalScalingAppliesToCharacterSpacing use horizontal authored Type3 glyphs. |
| [Canonical 102-entry ledger](https://github.com/pepkaro/oneimage-csharp/blob/e50bf0bd6d37a0b92fa8e082b02d760a0b2765dd/tools/pdf-original-corpus-v2/cases.json) | Horizontal Tc/Tw/Tz cases are related controls; no exact vertical nonzero-Tc assertion identified in the inspected index. |

Source-route evidence only: [OnePDF ContentInterpreter.Text.cs](https://github.com/pepkaro/onepdf-csharp/blob/d813ec6ba9dd138f7d2a6f3b8f5a51dc9c5f4bc8/src/OnePdf/Content/ContentInterpreter.Text.cs), blob `a15a45cb72b17bdb9f50e245e5756707c5d8b653`, has a vertical branch adding `(vy * fs) + spacing` to y. This does not establish a runtime pass or defect. Novelty remains scoped to the exact sources above, not an assertion that all unavailable historical work has been searched.

# Proposed literal geometry

Reuse only the exact original MIT geometric font from draft 122: SHA-256 `3b84fed754260e6ff2febebca17848ca39adc2840675cef8525e3a7f7b0ee3eb`. Verify the retained bytes/provenance before use; do not regenerate it and call the replacement identical. CID1 has horizontal width600, glyph outline200×300 in1000-unit font space, default vertical origin vector(300,800), and vertical displacement-1000. At font size40, its painted rectangle is8×12 points, with position-vector shift(-12,-32).

| Panel contract | Text origins y | Painted origins y | Advance per glyph |
| --- | --- | --- | --- |
| Vertical Tc+6, Tz100, start(72,144) | 144,110,76 | 112,78,44 | -34 |
| Vertical Tc-6, Tz100, start(72,144) | 144,98,52 | 112,66,20 | -46 |
| Vertical Tc0 control | 144,104,64 | 112,72,32 | -40 |

Each painted origin has x60 before panel translation. For each signed subject, use independent Identity-H controls with explicit Tm origins and flat8×12 black rectangles at these literal positions. No TJ, nondefault horizontal scaling, word-spacing eligibility, reading-order or extraction assertion.

Proposed seven panels: positive Tc, negative Tc, two explicitly positioned horizontal controls, two flat controls, and zero-Tc vertical control. Suggested page1008×176 points with144-point panel translations. Before capture, independently enumerate black/white probes at least two points inside or outside every outline. For example, a positive-Tc second-glyph probe at y86..88 distinguishes the correct78..90 band from a Tc-ignored72..84 band; a negative-Tc probe at y68..70 distinguishes66..78 from72..84. Verify all guard bands analytically before freezing; these are a design proposal, not a frozen measured oracle.

# Execution gate and preserved holds

On an authorized available cloud runner: verify exact font/source/runtime pins; author one new original MIT PDF and standalone test; freeze PDF, oracle and discriminative wrong-model checks; qualify PDFium153.0.7999.0, PDF.js6.5.438/build0a4153349 with Canvas1.1.1, and native MuPDF1.26.11 at72/144 DPI before any product grade. Only on full agreement run the focused pinned product/analyzer path. Preserve archive/readback before publishing a separate test-only draft. Normal project CI remains a separate requirement.

Keep the [nondefault-Tz vertical reference hold](https://github.com/pepkaro/oneimage-csharp/issues/6#issuecomment-7503216684) unchanged. This proposed Tc test uses only Tz100 and cannot resolve that horizontal-placement disagreement. Keep draft123's normal-scale TJ result separate. Leave the odd-length ASCIIHex hold and all other earlier holds unchanged. Current candidate accounting: zero PDFs, zero captures, zero test executions, zero new qualification or upstream-equivalence credit.

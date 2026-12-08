# Soft-mask Decode before Matte inversion

One original MIT PDF tests ISO 32000-1:2008 §8.9.5.2 and §11.6.5.3. The preblend equation is cPrime = m + alpha*(c-m), using actual values after Filter/Decode. A reader must produce the same composited result as the unblended original color.

The source color is RGB black, Matte is RGB white, and stored RGB components are 223/159. Encoded mask samples 64/192 with Decode[0 0.5] become alpha 32/96. Thus the correctly recovered source is exactly black. A second image uses the identical stored RGB data and a predecoded mask 32/96 with default Decode. Both are painted on white and black backdrops. The final panel uses only independent flat RGB fills, and all mask dimensions match their parent images. No caller soft mask, image codec, zero alpha or out-of-range component is involved.

On white, the correct RGB output is 223/159. On black, it is 0. Importantly, ignoring Decode entirely still gives 223/159 on the white backdrop: that row alone would be an inadequate witness. The black row then becomes 32/96, failing 1,152/4,608 scored pixels at72/144 DPI. Inverting the preblend with encoded values before Decode fails 2,304/9,216 pixels across both rows. The rational model also rejects ignoring Matte. The literal model has zero mismatches.

## Qualification and focused execution

Six fresh pinned captures agree on all 41 regions and 9,968/39,872 pixel visits per frame: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438/build0a4153349 with Canvas1.1.1/Node24.22.3; native MuPDF1.26.11 through PyMuPDF1.26.6. Expected PNGs use PDFium after three-engine interior agreement. No full-image equality or general channel-precision claim.

Two unique focused product rows executed once each and passed. Loaded hashes verify OneImage/OneImage.Pdf1.11.1 at eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12 and bundled OnePDF1.18.0 at 7dfb0e36ef830358c9d854328564e4e7cdd4a924. One focused compile enabled five pinned analyzers with warnings as errors and zero compiler/analyzer diagnostics. Normal project build/full CI remain pending and were not rerun; no separate current OnePDF-fork semantic grade.

The exact-source audit distinguishes OnePDF's existing plain-Matte test and separate Decode test, #95's explicitly no-Matte constant-Decode case and #103's image/caller-mask precedence tests without Matte. No broad absence or upstream-equivalence claim. This result does not validate or modify the held #103 fix. All earlier reference holds remain unchanged and excluded.

## Review and replay

[Original, oracle and expected images](https://github.com/pepkaro/oneimage-csharp/tree/review/smask-matte-decode/tests/testdata/pdf-original-v2/11-Transparency/11.06-Specifying-transparency/11.06.05.03-Soft-mask-images/matte-decode) · [Executable](https://github.com/pepkaro/oneimage-csharp/blob/review/smask-matte-decode/tests/OneImage.Pdf.Tests/SoftMaskMatteDecodeTests.cs).

The standalone test embeds and SHA-256 checks the exact PDF/oracle, uses existing public APIs and SDK inclusion, and adds no project dependency or helper. Normal lane when available: `dotnet test tests/OneImage.Pdf.Tests --filter FullyQualifiedName~SoftMaskMatteDecodeTests`.

For isolated replay put original.pdf, oracle.json and the C# source beside these tools. author.py deterministically reproduces the original bytes and proves the wrong-model distinctions with exact fractions. Verify hashes before replacing retained inputs. Set PDFJS_ROOT to the recorded exact installation, run references.py then verify-captures.py; the scorer checks every frozen file first. Rebase the historical focused response-file paths to exact SDK/product/analyzer inputs before use. focused-commands.json records discovery/execution and grade-product.py checks loaded hashes, unique row IDs, diagnostics, embedded identity and captured RGBA interiors. The private recovery retains focused runtime support; SDK/native renderer/node_modules bulk is identified by official/code hashes and dependency lockfile, not published. A missing pin is not a pass.

[Primary standard](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf), PDF pages355–357 / printed347–349, SHA-256 9de0ca9e8570d6209e8bd48a355be8eb6ec376acfc3fc3ae97cd8730351417ff. All new fixture, oracle and regression data are original MIT.

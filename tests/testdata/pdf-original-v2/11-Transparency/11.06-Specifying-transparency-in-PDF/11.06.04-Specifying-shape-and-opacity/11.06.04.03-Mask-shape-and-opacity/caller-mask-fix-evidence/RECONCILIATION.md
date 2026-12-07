# Mask fix reconciliation — merge hold

[#103](https://github.com/pepkaro/oneimage-csharp/pull/103) is the single retained fix review against main `eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12`. It supersedes historical [#26](https://github.com/pepkaro/oneimage-csharp/pull/26), whose branch and evidence remain recoverable. **This reconciled source has not been compiled or run. Keep draft and merge hold.**

The cloud runner is unavailable. This pass checks pushed source, Git blob identities, all 17 published original PDF SHA-256 values and manifest bytes. It creates no new PDF, capture or test-pass credit.

## What stays

- Keep #26's decoded-alpha **and image-dictionary-mask** predicate. An active caller mask is cleared only for a non-stencil image with decoded alpha plus an `SMask` stream or `Mask` stream/array.
- Keep the image-local state-copy helper. Other transparency parameters and the caller state on subsequent paint remain intact. No performance result is inferred from the helper layout.
- Keep #26's 17 original numerical regression rows and unchanged MIT inputs/oracles. Only the test's repository-root lookup changes: the historical `TestPaths` helper is absent on main, so use the already declared test assembly `RepoRoot` metadata.
- Keep #103's two original endpoint/stencil PDFs, frozen controls, four DPI raster rows, one OnePDF boundary row and historical before/after evidence. These are supplemental assertions, not a second implementation of the fix.

The combined plan is **22 distinct rows**: 21 raster rows plus one semantic boundary row. The 17 older rows each create independent serial and degree-4 graphs (34 image calls); the four DPI rows add four, making 38 planned product renders per lane. Those are planned counts, not executions or coverage additions.

## What is removed or left separate

#103's broad `!data.IsStencil && data.Alpha != null` override is replaced. Alpha alone does not identify a dictionary-provided mask. Plain images, stencil shape and dictionary-free embedded JPX alpha keep their caller-state path.

The historical base's clip-elision, image smoothing and pattern-stencil coverage changes are not transplanted. Sampling-grid fixes, OnePDF production, package versions and other renderer changes remain separate.

The separately passing image-SMask-versus-explicit-Mask-stream case remains queued for its own test-only publication. It is not evidence for the caller-mask fix.

## JPX and reference limits

The two retained JPX controls cover (1) active embedded alpha with **no caller mask**, and (2) ignored `SMaskInData=0` alpha under a zero caller mask. They do **not** test active embedded alpha with an active caller mask.

[PDF Association issue 215](https://github.com/pdf-association/pdf-issues/issues/215) clarifies nonzero `SMaskInData` override in PDF 2.0. The active-JPX/caller-mask route remains a separate unresolved diagnostic. Preserving its existing behavior here is not a claim that the behavior conforms.

#26's explicit/color-key, blend, stencil and JPX reference disagreements remain recorded disagreements. The 37/14 historical reference tally is not converted to consensus. #103's 12 qualified endpoint/stencil views belong to their exact two inputs and frozen interiors, not all 19 retained fixtures.

## Historical results are not current-head results

- #26 head `eae8bdeba4b5f7dcef12386948f0f669f4aa1034`: historical 17-row/final PDF-suite evidence at its historical base.
- #103 prior head `2d87b3d5090bedd44a4b3f63e8659f44c18ecf8b`: historical 5-row fix result, 15 selected stock rows and 5-row clean replay, on the prior broader predicate.

Both remain useful evidence. **Neither validates the reconciled head.** Existing JSON receipts and before/after images are retained unchanged and must be read with this scope.

## Required validation before merge

Verify source, all fixture hashes and loaded pins; run the normal project/analyzer build; discover and execute the two classes (17 + 5); record actual baseline failures and candidate outcomes; run the selected existing mask/alpha/stencil reset/restore regressions; and complete a clean-source replay. Check the actual project/CI outcomes. Keep active-JPX/caller-mask and all earlier reference holds separate.

`reconciliation.json` records exact source identities, the 17 PDF identities, preservation decisions and remaining gates. No new execution or publication-based test credit is claimed.

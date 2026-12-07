# Exact consolidated mask-code validation

Validated source commit: `3e66bd1f12eef0914612b8b9e7bc8c68f2e9bf9b`. Baseline: `eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12`. This later evidence-only commit changes no production or executable-test bytes.

| Cohort | Baseline | Candidate | Fresh-source replay |
| --- | --- | --- | --- |
| Consolidated mask regression | 13 pass / 9 fail of 22 | 22/22 pass | 22/22 pass |
| Selected existing stock regressions | 16/16 pass | 16/16 pass | 16/16 pass |

There are 38 distinct rows in these two cohorts and 114 executions over the three lanes; the separate CropBox cohort is not mask-fix coverage. The endpoint original has 400/1600 wrong baseline interior pixels at 72/144 DPI and zero on the candidate. The stencil endpoint passes both builds. Original fixture SHA-256 values, loaded core/bridge/parser DLL hashes, discovery IDs and per-row outcomes are in the receipts. No mask-reference rerenders were performed. Existing reference disagreements and the active-JPX/caller-mask diagnostic remain held.

## Merge hold

The normal unchanged project/analyzer build restored dependencies, then exited 1 reporting zero warnings and zero errors. No normal build, analyzer or full CI clearance is claimed. The direct C# compiler completed with warnings as errors, analyzers disabled, .NET SDK 10.0.403 and runtime 10.0.14. Focused execution used OnePDF 1.18.0 as pinned by OneImage.Pdf. No GitHub Actions runs existed at the validated source head when checked. Keep this draft and merge hold until the normal build/analyzer and CI requirements are resolved.

`verified-recovery.zip`: 448,482 bytes, SHA-256 `1e93e70fd2712a4afaa48222ee713d3e0b8a00230031b3b23af52849f117465e`. The immutable archive contains the full original combined runner receipt, including its separately labeled CropBox measurements; do not sum those into mask coverage. All archive member hashes were decoded and verified before publication.

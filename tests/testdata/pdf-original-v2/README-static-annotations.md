# Original static annotation display cases

Three original MIT fixtures;18 passing reference captures and6 focused product rows across separate4+2 runs. Full CI remains unresolved. Static display only.

| Clause and case | Original | Expected72 | Expected144 | Provenance |
|---|---|---|---|---|
| ISO-ANNOT-NOVIEW-DISPLAY-01 | [PDF](12-Interactive-features/12.05-Annotations/12.05.03-Annotation-flags/annotation-noview-display/original.pdf) | [PNG](12-Interactive-features/12.05-Annotations/12.05.03-Annotation-flags/annotation-noview-display/expected-72.png) | [PNG](12-Interactive-features/12.05-Annotations/12.05.03-Annotation-flags/annotation-noview-display/expected-144.png) | [Receipt](12-Interactive-features/12.05-Annotations/12.05.03-Annotation-flags/annotation-noview-display/PROVENANCE.json) |
| ISO-ANNOT-INTERACTION-FLAGS-PAINT-01 | [PDF](12-Interactive-features/12.05-Annotations/12.05.03-Annotation-flags/annotation-interaction-flags-paint/original.pdf) | [PNG](12-Interactive-features/12.05-Annotations/12.05.03-Annotation-flags/annotation-interaction-flags-paint/expected-72.png) | [PNG](12-Interactive-features/12.05-Annotations/12.05.03-Annotation-flags/annotation-interaction-flags-paint/expected-144.png) | [Receipt](12-Interactive-features/12.05-Annotations/12.05.03-Annotation-flags/annotation-interaction-flags-paint/PROVENANCE.json) |
| ISO-ANNOT-NORMAL-AP-MODE-01 | [PDF](12-Interactive-features/12.05-Annotations/12.05.05-Appearance-streams/annotation-normal-ap-mode/original.pdf) | [PNG](12-Interactive-features/12.05-Annotations/12.05.05-Appearance-streams/annotation-normal-ap-mode/expected-72.png) | [PNG](12-Interactive-features/12.05-Annotations/12.05.05-Appearance-streams/annotation-normal-ap-mode/expected-144.png) | [Receipt](12-Interactive-features/12.05-Annotations/12.05.05-Appearance-streams/annotation-normal-ap-mode/PROVENANCE.json) |

[Flag assertions](../../OneImage.Pdf.Tests/AnnotationDisplayFlagInteriorsTests.cs) and [normal-mode assertions](../../OneImage.Pdf.Tests/AnnotationNormalAppearanceModeTests.cs). [Measured evidence and replay](../../../tools/pdf-original-static-annotations/README.md). Existing reference holds remain excluded.

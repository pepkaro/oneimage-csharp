# Equivalent resource name spellings reach Form painting

Original MIT raster integration regression for ISO32000-1:2008 §7.3.5 name identity, with §7.8.3 resource dictionaries, §8.8/Table87 Do and §8.10.2/Table95 Form controls. Regular characters can be encoded directly or as # followed by two hexadecimal digits. Different spellings yielding the same bytes denote the same name.

One resource key is /Mark#41 and the other is /MarkB. The four Do operands are /MarkA, /Mark#41, /MarkB and /Mark#42. The two decoded keys are distinct, without duplicate dictionary entries. Two asymmetric bounded black Forms and independent flat path controls make lookup failure and incorrect binding observable. One1163-byte PDF1.7,496×128, six objects, three streams and40 disjoint inset guards. No fonts, images, masks, transparency, recursion, appearance synthesis or borrowed assets.

Six pinned reference views at72/144DPI passed596,640 literal interior checks, zero wrong. Twelve counterfactual comparisons rejected the frozen dictionary-decoding and operand-decoding failure models. Two focused OneImage rows passed198,880 independent product checks, zero wrong. Standalone compilation with SDK10.0.403/runtime10.0.14, five hash-verified analyzers and warnings as errors produced zero diagnostics. Normal project build/full CI remains unverified. The loaded OneImage/OneImage.Pdf1.11.1 and OnePDF/Fonts1.18 identities are recorded.

References: PDFium153.0.7999.0/pypdfium2 5.13.0; PDF.js6.5.438 build0a4153349/Canvas1.1.1/Node24.22.3; native MuPDF1.26.11/PyMuPDF1.26.6. CropBox, opaque white, annotations off, declared page transform. Agreement is on declared interiors and dimensions, not every edge or encoded PNG equality.

Existing exact name-object/content lexer assertions and ordinary Form matrix/resource behavior are recorded in source-verification.json. The proposed raster spelling-crossed lookup witness was reconciled against the initial corpus, v2 catalog and closest later assertions; this is not exhaustive absence proof for inaccessible history. No verified pinned upstream visual correspondence, full-row or suite credit. The immutable preflight source header/manifest remain the authoring record; standard-verification.json and qualification-summary.json record completed validation.

Replay node author.mjs and node self-test.mjs, then python strict-structure.py. Verify loaded pins before references.py with PDFJS_ROOT; verify-captures.py and verify-wrong-models.py score references. Run EscapedXObjectResourceNameTests and independently score its saved RGBA with verify-product-captures.py. The numbered asset folder includes verify-assets.py for the two selected PDFium expected images.

Test only; no production change, merge or release.

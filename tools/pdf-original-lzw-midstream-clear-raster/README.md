# Supplemental LZW midstream clear image raster

Original MIT PDF1.7 for ISO32000-1:2008 §7.4.4.2, supported by8.9.3/8.9.5.1. The8x1 DeviceGray8 source is00FF00FFFF00FF00. Codes256,0,255,258,256,255,0,258,257 are continuously packed as9bit words into11bytes. The second clear begins at bit36 and must restart dictionary state without restarting output or byte-aligning the input. Code258 is00FF before the clear andFF00 afterward. EOD257 has7zero tail bits. There are no malformed operands, damaged/truncated streams or recovery/security inputs.

Controls are a complete literal-only LZW stream, an unfiltered image of separately declared samples and independent black rectangles for sample indices0,2,5,7. All51guards are opaque black/white interiors; antialiased boundaries are unscored. Frozen arithmetic stale-dictionary and omitted-post-clear models each fail1440/5760subject visits at72/144. These are discrimination calculations, not malformed PDF trials or predictions of an engine's internal failure.

The exact encoder/source audit of #156 proves that its visual witness has no midstream reset; its EarlyChange and code-width-growth credit remains separate. Positive OnePDF raw table-reset assertions already cover the decoder rule and receive no new credit. This is supplemental raster integration only, with no verified pinned upstream visual mapping or suite parity claim.

Fresh qualification: six agreeing pinned reference views at72/144DPI and672960guarded visits; two unique focused product rows,224320independently rescored RGBA visits,zero wrong; five pinned analyzers and warnings as errors,zero diagnostics. Normal SDK CS1701/1702 assembly-unification defaults only, with no analyzer suppression added. Exact main source-built product cohort and loaded hashes are in focused-accounting.json. This focused result does not establish normal-project/fullCI success; the separate build hold was not retried.

The original PDF/oracle/test and all nine original authored input files stayed byte-identical. Two clean generator/model replays and positive native structure/stream checks passed before rendering. Exact primary PDF identity and inspected page-text hashes are recorded without redistributing the standard. Initial model/manifest pending-status strings are retained as frozen preflight history; the fresh qualification receipts are authoritative.

Replay with `python author.py` in a scratch copy. With the pinned dependencies available and PDFJS_ROOT set, run `python references.py` then `python verify-captures.py`. Run the checked-in xUnit class LzwMidstreamClearImageTests using the normal project's test filter; its2DPI rows require no reference engine. Optional product RGBA captures can be independently scored with verify-product-captures.py.

No production change, merge, release or full-suite claim.

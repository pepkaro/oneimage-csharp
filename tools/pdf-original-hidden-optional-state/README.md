# Hidden optional content graphics state

This independently authored MIT fixture checks ISO32000-1:2008 section8.11.3.1. Marked content that is hidden must not paint, but colour and clipping state changes still apply. A hidden section selects red and installs a rectangular clip; a later visible page-wide fill therefore paints only the clipped red upper rectangle. Direct hidden and nested-ON lower rectangles remain white. An explicit-state control and independently filled flat paths supply the same expected page geometry. A blue patch after Q checks restored caller state as a control.

The pinned OnePDF semantic tests already assert hidden-state colour/clip and nested visibility. This adds a supplemental OneImage raster integration assertion only, with no new generic optional-content, parser, numeric, Boolean-policy or upstream coverage credit. Image-owned optional content, ordinary marked-content width, intent/Usage, OCMD/VE and session state are distinct and not re-credited.

The six-object PDF1.7 has complete finite acyclic page/OCG dictionaries, matching View intents, explicit ON/OFF groups and balanced BDC/EMC/q/Q. It contains no fonts, images, external/private/copied assets, malformed data, crash or security specimen. All path objects end before state changes. Frozen interior and paper guards exclude antialiased edges and distinguish dropped state, dropped clip, dropped colour, hidden painting and inner visibility override.

Pinned PDFium, PDF.js and native MuPDF captures are scored independently at72/144 DPI before product grading. Focused controlled-source execution uses five pinned analyzers with warnings as errors and is separate from normal-project MSBuild/MTP/fullCI. No production change, merge, release or whole-image/upstream parity is claimed.

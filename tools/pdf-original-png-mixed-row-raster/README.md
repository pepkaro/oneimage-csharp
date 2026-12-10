# Supplemental mixed PNG row-filter raster integration

Original MIT5x5 RGB8 image with per-row tags None,Sub,Up,Average,Paeth in one Predictor15 Flate stream. Independently authored literal sample colors are painted by an unfiltered image control and separate flat rectangles. Insets avoid all cell edges. Yellow underpaint and paper/orientation guards detect skipped or shifted content.

Primary:ISO32000-1:2008 7.4.4.3/Table8 and7.4.4.4/Tables9-10,support8.9.3. PNG algorithms verified against https://www.w3.org/TR/PNG-Filters.html sections6.1-6.6. Only complete bounded valid zlib data is used; no malformed or security inputs.

Classification:supplemental image-to-raster integration. OnePDF already tests mixed-tag numeric decoding. No new decoder arithmetic,global standards obligation,upstream visual row or suite credit. Captures and product checks are reported separately. Normal project CI remains pending.

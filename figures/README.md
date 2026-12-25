# Figures

- `publication/`: four selected main figures, retained exactly as supplied in the refined figure kit (vector PDF/SVG and 450-dpi PNG). Original identifiers 1, 2, 4, and 5 are retained; Figure 3 was omitted during poster refinement. Captions are in the publication directory.
- `supplementary/`: all 87 original images from the full figure suite, renamed Figure S01–S87. The manifest gives the original filename, caption, and provenance; the images themselves are unchanged. S83–S87 are the original Colab output figures.

The original figure suite predates the refined figure-kit rerun. Its content is preserved rather than overwritten; numerical results used for new publication figures are archived in `results/`. Regeneration with `plot_supplementary.py` and `plot_publication.py` writes new figures to `reproduced/`. Original figure labels use the intended ED endpoint, which must be verified against the full source export before public release. All daily counts and model outcomes are simulated.

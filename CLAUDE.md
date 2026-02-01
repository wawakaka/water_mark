# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

```bash
pip install -r requirements.txt   # installs Pillow>=10.0.0
```

The project requires Python 3.6+ and uses a virtual environment at `.venv/`.

## Running the tool

```bash
# Text watermark on a single image (output defaults to <name>_watermarked.<ext>)
python watermark.py input.jpg -t "© 2024 My Name"

# Image watermark
python watermark.py input.jpg -i logo.png -o output.jpg

# Batch mode: processes all images in a folder, outputs to <folder>/watermarked/ by default
python watermark.py ./photos -t "© 2024" --batch
```

There is no test suite, linter config, or build step in this project.

## Architecture

Everything lives in `watermark.py` (single-file, ~210 lines). The structure is:

- **`add_text_watermark()`** — Composites text onto an image using a transparent RGBA overlay. Tries DejaVuSans-Bold from the system font path; falls back to Pillow's default font. Converts back to RGB before saving JPG/JPEG output.
- **`add_image_watermark()`** — Loads a watermark image, scales it relative to the target image width (preserving aspect ratio), adjusts its alpha channel for opacity, then composites it via an RGBA layer.
- **`batch_watermark()`** — Iterates over image files in a directory (non-recursive, top level only) and delegates to one of the two functions above. Creates the output folder if it doesn't exist.
- **`main()`** — `argparse`-based CLI entry point. Enforces that exactly one of `--text` or `--image` is provided, then routes to single-image or batch processing.

The common pattern across both watermark functions: convert the source to RGBA, build the watermark on a same-size transparent layer, use `Image.alpha_composite()` to merge, then convert back to RGB if the output is a lossy format.

Position calculation (shared logic in both functions) uses a 20px margin from edges for all positions except `center`.

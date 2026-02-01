# Simple Image Watermark Tool

A simple Python script to add text or image watermarks to your images locally.

## Requirements

- Python 3.6+
- Pillow library

## Installation

```bash
# Install required library
pip install Pillow
```

## Usage

### Text Watermark

**Single image:**
```bash
python watermark.py input.jpg -t "© 2024 Babang" -o output.jpg
```

**Different positions:**
```bash
# Bottom right (default)
python watermark.py photo.jpg -t "My Watermark"

# Top left
python watermark.py photo.jpg -t "My Watermark" -p top-left

# Center
python watermark.py photo.jpg -t "My Watermark" -p center
```

**Custom opacity and font size:**
```bash
python watermark.py photo.jpg -t "© Copyright" --opacity 100 --font-size 48
```

**Batch processing (entire folder):**
```bash
python watermark.py /path/to/images -t "© 2024" --batch
```

### Image Watermark

**Single image:**
```bash
python watermark.py input.jpg -i logo.png -o output.jpg
```

**Custom scale and opacity:**
```bash
python watermark.py photo.jpg -i logo.png --scale 0.15 --opacity 150
```

**Batch processing:**
```bash
python watermark.py /path/to/images -i logo.png --batch
```

### Tiled Watermark

Tile the watermark in a repeating grid across the entire image using `--tile`. Use `--density` to control how many watermarks appear (default `1.0`, lower = fewer).

**Text tiled across image:**
```bash
python watermark.py photo.jpg -t "© 2024 Babang" --tile
```

**Reduce density to half:**
```bash
python watermark.py photo.jpg -t "© 2024 Babang" --tile --density 0.5
```

**Tiled image watermark:**
```bash
python watermark.py photo.jpg -i logo.png --tile --density 0.7
```

**Batch tiling:**
```bash
python watermark.py /path/to/images -t "© 2024" --tile --density 0.5 --batch
```

## Options

```
-o, --output        Output file or folder
-t, --text          Text watermark
-i, --image         Image watermark file
-p, --position      Position: top-left, top-right, bottom-left, bottom-right, center
--opacity           Opacity (0-255, default: 128)
--font-size         Font size for text (default: 36)
--scale             Scale for image watermark (default: 0.2)
--batch             Process all images in folder
--tile              Tile watermark across the entire image
--density           Watermark density for tiling (default: 1.0, lower = fewer)
```

## Examples

### Example 1: Simple text watermark
```bash
python watermark.py vacation.jpg -t "Bali 2024"
# Creates: vacation_watermarked.jpg
```

### Example 2: Logo watermark
```bash
python watermark.py product.jpg -i company_logo.png -p bottom-right --scale 0.1
```

### Example 3: Batch watermark all photos
```bash
python watermark.py ./photos -t "© Babang Photography" --batch -o ./watermarked_photos
```

### Example 4: Subtle text watermark
```bash
python watermark.py image.jpg -t "DRAFT" -p center --opacity 50 --font-size 72
```

### Example 5: Tiled watermark at half density
```bash
python watermark.py photo.jpg -t "© Babang Photography" --tile --density 0.5 --opacity 60
```

## Tips

- **Opacity**: Lower values (50-100) create subtle watermarks, higher values (200-255) are more prominent
- **Scale**: For image watermarks, 0.1-0.3 usually works well
- **Position**: `center` is great for "DRAFT" or "SAMPLE" watermarks
- **Batch mode**: Automatically creates a 'watermarked' folder if no output specified
- **Tiling**: `--density 0.5` halves the watermark count, `0.25` quarters it. Pair with lower `--opacity` (50-80) to keep the content readable

## Supported Formats

- Input: JPG, JPEG, PNG, BMP, GIF
- Output: Same as input format
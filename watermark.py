#!/usr/bin/env python3
"""
Simple Image Watermark Tool
Supports both text and image watermarks
"""

from PIL import Image, ImageDraw, ImageFont, ImageStat
import argparse
import os

def compute_text_color(img, opacity=128):
    """Return white or grey RGBA color based on image brightness."""
    gray = img.convert('L')
    mean = ImageStat.Stat(gray).mean[0]
    if mean < 128:
        return (255, 255, 255, opacity)
    return (128, 128, 128, opacity)


def add_text_watermark(image_path, output_path, text, position='bottom-right',
                       opacity=128, font_size=36, color=(255, 255, 255), auto_color=False):
    """Add text watermark to an image"""
    
    # Open the image
    img = Image.open(image_path).convert('RGBA')

    if auto_color:
        color = compute_text_color(img)[:3]

    # Create a transparent layer for watermark
    watermark = Image.new('RGBA', img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(watermark)
    
    # Try to use a better font, fallback to default if not available
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
    except:
        font = ImageFont.load_default(size=font_size)

    # Get text bounding box
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Calculate position
    margin = 20
    if position == 'bottom-right':
        x = img.width - text_width - margin
        y = img.height - text_height - margin
    elif position == 'bottom-left':
        x = margin
        y = img.height - text_height - margin
    elif position == 'top-right':
        x = img.width - text_width - margin
        y = margin
    elif position == 'top-left':
        x = margin
        y = margin
    elif position == 'center':
        x = (img.width - text_width) // 2
        y = (img.height - text_height) // 2
    else:
        x = img.width - text_width - margin
        y = img.height - text_height - margin
    
    # Draw the text with specified opacity
    draw.text((x, y), text, fill=(*color, opacity), font=font)
    
    # Composite the watermark onto the original image
    watermarked = Image.alpha_composite(img, watermark)
    
    # Convert back to RGB if needed
    if image_path.lower().endswith(('.jpg', '.jpeg')):
        watermarked = watermarked.convert('RGB')
    
    # Save the result
    watermarked.save(output_path)
    print(f"✓ Watermarked image saved to: {output_path}")


def add_image_watermark(image_path, output_path, watermark_path, 
                        position='bottom-right', opacity=128, scale=0.2):
    """Add image watermark to an image"""
    
    # Open the main image and watermark
    img = Image.open(image_path).convert('RGBA')
    watermark = Image.open(watermark_path).convert('RGBA')
    
    # Scale the watermark
    new_width = int(img.width * scale)
    aspect_ratio = watermark.height / watermark.width
    new_height = int(new_width * aspect_ratio)
    watermark = watermark.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Adjust watermark opacity
    watermark_with_opacity = watermark.copy()
    alpha = watermark_with_opacity.split()[3]
    alpha = alpha.point(lambda p: int(p * (opacity / 255)))
    watermark_with_opacity.putalpha(alpha)
    
    # Calculate position
    margin = 20
    if position == 'bottom-right':
        x = img.width - watermark.width - margin
        y = img.height - watermark.height - margin
    elif position == 'bottom-left':
        x = margin
        y = img.height - watermark.height - margin
    elif position == 'top-right':
        x = img.width - watermark.width - margin
        y = margin
    elif position == 'top-left':
        x = margin
        y = margin
    elif position == 'center':
        x = (img.width - watermark.width) // 2
        y = (img.height - watermark.height) // 2
    else:
        x = img.width - watermark.width - margin
        y = img.height - watermark.height - margin
    
    # Create a transparent layer and paste the watermark
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    layer.paste(watermark_with_opacity, (x, y))
    
    # Composite the watermark onto the original image
    watermarked = Image.alpha_composite(img, layer)
    
    # Convert back to RGB if needed
    if image_path.lower().endswith(('.jpg', '.jpeg')):
        watermarked = watermarked.convert('RGB')
    
    # Save the result
    watermarked.save(output_path)
    print(f"✓ Watermarked image saved to: {output_path}")


def tile_watermark(image_path, output_path, text=None, watermark_path=None,
                   opacity=128, font_size=36, scale=0.2, density=1.0, font_scale=0.4):
    """Tile text or image watermark across the entire image"""

    img = Image.open(image_path).convert('RGBA')
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))

    if text:
        draw = ImageDraw.Draw(overlay)

        num_cols = max(1, round(img.width * density / 200.0))
        num_rows = max(1, round(img.height * density / 150.0))
        step_x = img.width / num_cols
        step_y = img.height / num_rows
        font_size = max(8, int(step_y * font_scale))

        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
        except:
            font = ImageFont.load_default(size=font_size)

        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        color = compute_text_color(img, opacity)

        for row in range(num_rows):
            y = int(row * step_y + (step_y - text_h) / 2)
            for col in range(num_cols):
                x = int(col * step_x + (step_x - text_w) / 2)
                draw.text((x, y), text, fill=color, font=font)

    elif watermark_path:
        wm = Image.open(watermark_path).convert('RGBA')

        new_width = int(img.width * scale)
        aspect_ratio = wm.height / wm.width
        new_height = int(new_width * aspect_ratio)
        wm = wm.resize((new_width, new_height), Image.Resampling.LANCZOS)

        alpha = wm.split()[3]
        alpha = alpha.point(lambda p: int(p * (opacity / 255)))
        wm.putalpha(alpha)

        gap_x = int((new_width * 0.4) / density)
        gap_y = int((new_height * 0.4) / density)

        for y in range(gap_y, img.height, new_height + gap_y):
            for x in range(gap_x, img.width, new_width + gap_x):
                overlay.paste(wm, (x, y))

    result = Image.alpha_composite(img, overlay)

    if image_path.lower().endswith(('.jpg', '.jpeg')):
        result = result.convert('RGB')

    result.save(output_path)
    print(f"✓ Watermarked image saved to: {output_path}")


def batch_watermark(folder_path, watermark_text=None, watermark_image=None,
                    output_folder=None, tile=False, **kwargs):
    """Apply watermark to all images in a folder"""
    
    if output_folder is None:
        output_folder = os.path.join(folder_path, 'watermarked')
    
    os.makedirs(output_folder, exist_ok=True)
    
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')
    processed = 0
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(image_extensions):
            input_path = os.path.join(folder_path, filename)
            output_path = os.path.join(output_folder, filename)
            
            try:
                if tile:
                    tile_args = {k: v for k, v in kwargs.items() if k != 'position'}
                    tile_watermark(input_path, output_path, text=watermark_text,
                                 watermark_path=watermark_image, **tile_args)
                elif watermark_text:
                    add_text_watermark(input_path, output_path, watermark_text, **kwargs)
                elif watermark_image:
                    add_image_watermark(input_path, output_path, watermark_image, **kwargs)
                processed += 1
            except Exception as e:
                print(f"✗ Error processing {filename}: {e}")
    
    print(f"\n✓ Processed {processed} images")


def main():
    parser = argparse.ArgumentParser(description='Add watermarks to images')
    parser.add_argument('input', help='Input image file or folder')
    parser.add_argument('-o', '--output', help='Output file or folder')
    parser.add_argument('-t', '--text', help='Text watermark')
    parser.add_argument('-i', '--image', help='Image watermark file')
    parser.add_argument('-p', '--position', 
                       choices=['top-left', 'top-right', 'bottom-left', 'bottom-right', 'center'],
                       default='bottom-right', help='Watermark position')
    parser.add_argument('--opacity', type=int, default=128, 
                       help='Watermark opacity (0-255, default: 128)')
    parser.add_argument('--font-size', type=int, default=36,
                       help='Font size for text watermark (default: 36)')
    parser.add_argument('--scale', type=float, default=0.2,
                       help='Scale for image watermark (default: 0.2)')
    parser.add_argument('--batch', action='store_true',
                       help='Process all images in the input folder')
    parser.add_argument('--tile', action='store_true',
                       help='Tile watermark across the entire image')
    parser.add_argument('--density', type=float, default=1.0,
                       help='Watermark density for tiling (default: 1.0, lower = fewer)')
    parser.add_argument('--font-scale', type=float, default=0.4,
                       help='Font size as fraction of tile height for tiling (default: 0.4)')

    args = parser.parse_args()
    
    # Validate arguments
    if not args.text and not args.image:
        parser.error('Either --text or --image must be provided')
    
    if args.text and args.image:
        parser.error('Cannot use both --text and --image at the same time')
    
    # Process images
    if args.batch:
        if args.text:
            batch_watermark(args.input, watermark_text=args.text,
                          output_folder=args.output, tile=args.tile,
                          position=args.position, opacity=args.opacity,
                          font_size=args.font_size, density=args.density,
                          font_scale=args.font_scale)
        else:
            batch_watermark(args.input, watermark_image=args.image,
                          output_folder=args.output, tile=args.tile,
                          position=args.position, opacity=args.opacity,
                          scale=args.scale, density=args.density,
                          font_scale=args.font_scale)
    else:
        if not args.output:
            base, ext = os.path.splitext(args.input)
            args.output = f"{base}_watermarked{ext}"
        
        if args.tile:
            tile_watermark(args.input, args.output, text=args.text,
                         watermark_path=args.image, opacity=args.opacity,
                         font_size=args.font_size, scale=args.scale,
                         density=args.density, font_scale=args.font_scale)
        elif args.text:
            add_text_watermark(args.input, args.output, args.text,
                             position=args.position, opacity=args.opacity,
                             font_size=args.font_size, auto_color=True)
        else:
            add_image_watermark(args.input, args.output, args.image,
                              position=args.position, opacity=args.opacity,
                              scale=args.scale)


if __name__ == '__main__':
    main()
#!/usr/bin/env python3
"""
BorderFade - A CLI tool to fade image edges for seamless wallpapers
"""

from abc import ABC, abstractmethod
import argparse
import glob
import sys
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np

class ImageGenerator(ABC):
    def __init__(self, fade_pixels=30, color=None, borders='horizontal', resolution=None):
        self.fade_pixels = fade_pixels
        self.color = color
        self.borders = borders
        self.resolution = resolution

    @staticmethod
    def create_fade_mask(width, height, fade_pixels, borders='horizontal'):
        """Create a mask with faded edges

        Args:
            width: Image width
            height: Image height
            fade_pixels: Number of pixels to fade
            borders: Which borders to fade - 'all', 'horizontal' (left+right), or 'vertical' (top+bottom)
        """
        mask = Image.new('L', (width, height), 255)
        mask_array = np.array(mask, dtype=np.float32)

        fade_vertical = borders in ('all', 'vertical')
        fade_horizontal = borders in ('all', 'horizontal')

        if fade_vertical:
            # Fade top edge
            for i in range(min(fade_pixels, height)):
                alpha = i / fade_pixels
                mask_array[i, :] *= alpha

            # Fade bottom edge
            for i in range(min(fade_pixels, height)):
                alpha = i / fade_pixels
                mask_array[height - 1 - i, :] *= alpha

        if fade_horizontal:
            # Fade left edge
            for i in range(min(fade_pixels, width)):
                alpha = i / fade_pixels
                mask_array[:, i] *= alpha

            # Fade right edge
            for i in range(min(fade_pixels, width)):
                alpha = i / fade_pixels
                mask_array[:, width - 1 - i] *= alpha

        return Image.fromarray(mask_array.astype(np.uint8))

    @abstractmethod
    def generate(self, image):
        """Generate the faded image based on the input image and settings"""
        pass


class ColorFadeGenerator(ImageGenerator):
    def generate(self, image):
        """Fade edges to a specific color without transparency"""
        width, height = image.size
        result = image.copy().convert('RGB')

        color_img = Image.new('RGB', (width, height), self.color)

        mask = self.create_fade_mask(width, height, self.fade_pixels, self.borders)

        # Composite: where mask is 255 (white), use original; where 0 (black), use color
        result = Image.composite(result, color_img, mask)

        return result

class AlphaFadeGenerator(ImageGenerator):
    def generate(self, image):
        width, height = image.size

        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        else:
            image = image.copy()

        mask = self.create_fade_mask(width, height, self.fade_pixels, self.borders)
        image.putalpha(mask)

        return image

class ResolutionImageGenerator(ImageGenerator):
    def generate(self, image):
        target_width, target_height = self.resolution
        orig_width, orig_height = image.size
        ratio = target_height / orig_height
        new_width = int(orig_width * ratio)
        resized = image.resize((new_width, target_height), Image.Resampling.LANCZOS)

        # Create blurred and darkened background
        blurred = image.filter(ImageFilter.GaussianBlur(90))
        darkened = Image.eval(blurred, lambda x: int(x * 0.6))
        background = darkened.resize((target_width, target_height), Image.Resampling.LANCZOS)

        final = background.copy()
        x_offset = (target_width - new_width) // 2

        # Composition: Use another generator for edge fading
        alpha_fade_generator = AlphaFadeGenerator(fade_pixels=self.fade_pixels, borders=self.borders)
        faded_resized = alpha_fade_generator.generate(resized)

        final.paste(faded_resized, (x_offset, 0), faded_resized)

        return final

class ImageFileProcessor:
    def __init__(self, generator, overwrite=False):
        self.generator = generator  # Dependency Injection
        self.overwrite = overwrite
        self.output_dir = None

    def setup_output_dir(self, output_arg):
        """Setup the output directory"""
        if output_arg:
            self.output_dir = Path(output_arg)
            self.output_dir.mkdir(parents=True, exist_ok=True)

    def load(self, path):
        return Image.open(path)

    def save(self, image, output_path, input_path):
        """Save an image to file and print success message"""
        image.save(output_path, format='PNG')
        print(f"✓ Processed: {input_path} -> {output_path}")

    def get_input_paths(self, image_args):
        """Collect all input image paths from arguments"""
        input_paths = []
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif'}

        for image_arg in image_args:
            p = Path(image_arg)
            if p.is_dir():
                # Add all image files in the directory (non-recursive)
                for f in p.iterdir():
                    if f.is_file() and f.suffix.lower() in image_extensions:
                        input_paths.append(f)
            else:
                # Handle globs and single files
                matches = glob.glob(str(p))
                for match in matches:
                    mp = Path(match)
                    if mp.is_file() and mp.suffix.lower() in image_extensions:
                        input_paths.append(mp)

        # Remove duplicates
        return list(dict.fromkeys(input_paths))

    def get_output_path(self, input_path):
        """Determine the output path for an input file"""
        if self.output_dir:
            return self.output_dir / f"{input_path.stem}.png"
        else:
            return input_path.with_suffix('.png')

    def should_process(self, output_path):
        """Check if processing should proceed based on overwrite setting"""
        return not (output_path.exists() and not self.overwrite)

    def process_image(self, input_path, output_path):
        """Process a single image and save to output path"""
        try:
            img = self.load(input_path)
            processed = self.generator.generate(img)
            self.save(processed, output_path, input_path)
            return True
        except Exception as e:
            print(f"✗ Error processing {input_path}: {e}", file=sys.stderr)
            return False

def parse_color(color_string):
    """Parse color string in format 'R,G,B', hex '#RRGGBB', or color name"""
    color_names = {
        'red': (255, 0, 0),
        'green': (0, 255, 0),
        'blue': (0, 0, 255),
        'yellow': (255, 255, 0),
        'cyan': (0, 255, 255),
        'magenta': (255, 0, 255),
        'black': (0, 0, 0),
        'white': (255, 255, 255),
        'gray': (128, 128, 128),
        'grey': (128, 128, 128),
        'orange': (255, 165, 0),
        'purple': (128, 0, 128),
        'pink': (255, 192, 203),
        'brown': (165, 42, 42),
        'lime': (0, 255, 0),
        'navy': (0, 0, 128),
        'maroon': (128, 0, 0),
        'olive': (128, 128, 0),
        'teal': (0, 128, 128),
        'silver': (192, 192, 192),
    }

    color_string_lower = color_string.lower()
    if color_string_lower in color_names:
        return color_names[color_string_lower]

    if color_string.startswith('#'):
        # Hex color
        color_string = color_string.lstrip('#')
        if len(color_string) == 6:
            return tuple(int(color_string[i:i+2], 16) for i in (0, 2, 4))
    else:
        # RGB tuple
        try:
            return tuple(map(int, color_string.split(',')))
        except:
            pass

    raise ValueError(f"Invalid color format: {color_string}. Use 'R,G,B', '#RRGGBB', or a color name like 'red'")


def parse_arguments():
    """Parse command line arguments and validate them"""
    parser = argparse.ArgumentParser(
        description='Fade image edges for seamless wallpapers',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Fade left and right edges (default)
  borderfade.py image.jpg

  # Fade all four edges
  borderfade.py image.jpg --borders all

  # Fade only top and bottom edges
  borderfade.py image.jpg --borders vertical

  # Fade edges with 50px padding
  borderfade.py image.jpg --fade 50

  # Fade to black color instead of transparent
  borderfade.py image.jpg --color 0,0,0

  # Fade to specific color (hex)
  borderfade.py image.jpg --color "#1a1a1a"

  # Process to output directory
  borderfade.py image.jpg --output ./wallpapers/

  # Process multiple images
  borderfade.py *.jpg --output ./processed/

  # Process all images in a directory
  borderfade.py ./images/ --output ./processed/

  # Resize to fit resolution
  borderfade.py image.jpg --resolution 1920x1080 --output ./resized/
        """
    )

    parser.add_argument(
        'images',
        nargs='+',
        help='Image file(s) or directory(ies) to process'
    )

    parser.add_argument(
        '-f', '--fade',
        type=int,
        default=30,
        metavar='PIXELS',
        help='Number of pixels to fade at edges (default: 30)'
    )

    parser.add_argument(
        '-b', '--borders',
        type=str,
        choices=['all', 'horizontal', 'vertical'],
        default='horizontal',
        metavar='BORDERS',
        help='Which borders to fade: "all", "horizontal" (left+right), or "vertical" (top+bottom). Default: horizontal'
    )

    parser.add_argument(
        '-c', '--color',
        type=str,
        metavar='COLOR',
        help='Fade to solid color instead of transparent. Format: "R,G,B", "#RRGGBB", or color name'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        metavar='DIR',
        help='Output directory (default: save PNG alongside originals)'
    )

    parser.add_argument(
        '-r', '--resolution',
        type=str,
        metavar='WIDTHxHEIGHT',
        help='Resize image to fit this resolution (width,height), keeping the ratio but adding blurred background on sides.'
    )

    parser.add_argument(
        '-w', '--overwrite',
        action='store_true',
        help='Overwrite existing output files (default: false)'
    )

    args = parser.parse_args()

    fade_color = None
    if args.color:
        try:
            fade_color = parse_color(args.color)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    resolution = None
    if args.resolution:
        try:
            width, height = map(int, args.resolution.split('x'))
            resolution = (width, height)
        except ValueError as e:
            print(f"Error parsing resolution: {e}", file=sys.stderr)
            sys.exit(1)

    return args, fade_color, resolution


def main():
    args, fade_color, resolution = parse_arguments()

    if resolution:
        generator = ResolutionImageGenerator(fade_pixels=args.fade, color=fade_color, borders=args.borders, resolution=resolution)
    else:
        if fade_color:
            generator = ColorFadeGenerator(fade_pixels=args.fade, color=fade_color, borders=args.borders)
        else:
            generator = AlphaFadeGenerator(fade_pixels=args.fade, borders=args.borders)

    processor = ImageFileProcessor(generator, args.overwrite)
    processor.setup_output_dir(args.output)
    input_paths = processor.get_input_paths(args.images)

    success_count = 0
    total_count = len(input_paths)
    for input_path in input_paths:
        if not input_path.exists():
            print(f"✗ File not found: {input_path}", file=sys.stderr)
            continue

        output_path = processor.get_output_path(input_path)

        if not processor.should_process(output_path):
            print(f"✗ Output file exists, use --overwrite to replace: {output_path}", file=sys.stderr)
            continue

        if processor.process_image(input_path, output_path):
            success_count += 1

    print(f"\nProcessed {success_count}/{total_count} images successfully")
    return 0 if success_count == total_count else 1

if __name__ == '__main__':
    sys.exit(main())


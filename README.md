# BorderFade

A Python CLI tool to fade image edges for seamless wallpapers or resize to fit screen resolutions with blurred backgrounds.

Solves the problem of black borders when your wallpaper doesn't match your screen size.

Options: 
- Alpha Channel Fading: Fade edges to transparent for smooth blending
- Color Fading: Fade edges to any solid color, for example to your Windows background color
- Resolution Mode: Resize image to fit screen height and add blurred background on sides as filler

## Installation

### Requirements

- Python 3.11+
- PIL/Pillow
- NumPy

### Install Dependencies

```bash
pip install Pillow numpy
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Fade edges with default 30px alpha fade:

```bash
python borderfade.py image.jpg
```

### Custom Fade Distance

Fade edges with 50px padding:

```bash
python borderfade.py image.jpg --fade 50
```

### Fade to Solid Color

Fade to black color instead of transparent:

```bash
python borderfade.py image.jpg --color 0,0,0
```

Fade to dark gray using hex color:

```bash
python borderfade.py image.jpg --color "#1a1a1a"
```

Fade to red using color name:

```bash
python borderfade.py image.jpg --color red
```

### Output Directory

Process to a specific output directory:

```bash
python borderfade.py image.jpg --output ./wallpapers/
```

If no output directory is specified, the tool will convert images to PNG format and save alongside the originals (with .png extension).

### Batch Processing

Process multiple images:

```bash
python borderfade.py *.jpg --output ./processed/
```

```bash
python borderfade.py image1.jpg image2.png image3.jpg --fade 40 --output ./faded/
```

## Command Line Options

| Option | Short | Description                                                                                                                       |
|--------|-------|-----------------------------------------------------------------------------------------------------------------------------------|
| `--fade PIXELS` | `-f` | Number of pixels to fade at edges (default: 30)                                                                                   |
| `--borders BORDERS` | `-b` | Which borders to fade: "all", "horizontal", or "vertical" (default: horizontal)                                                   |
| `--color COLOR` | `-c` | Fade to solid color instead of transparent. Format: "R,G,B", "#RRGGBB", or color name. For Windows wallpaper you will need this.  |
| `--output DIR` | `-o` | Output directory (default: save PNG alongside originals)                                                                          |
| `--resolution WIDTHxHEIGHT` | `-r` | Resize image to fit resolution. This will match the height, keep the ratio and add a blurred image to fill up the sides.          |
| `--overwrite` | `-w` | Overwrite existing output files (default: false)                                                                                  |

## Examples

See the `demo/` directory for before and after examples.

### Example 1: Alpha Fade (Default)

```bash
python borderfade.py demo/double-alaskan-rainbow.png --output demo/
```

This creates a PNG with transparent faded edges that blend seamlessly with any desktop background.

### Example 2: Fade to Desktop Color

If your desktop background is dark gray (#2b2b2b):

```bash
python borderfade.py demo/double-alaskan-rainbow.png --color "#2b2b2b" --fade 40
```

### Example 3: Gentle Fade

For a subtle effect with minimal fading:

```bash
python borderfade.py demo/double-alaskan-rainbow.png --fade 15
```

### Example 4: Heavy Fade

For a dramatic vignette effect:

```bash
python borderfade.py demo/double-alaskan-rainbow.png --fade 100
```

### Example 5: Resize to Resolution

Resize image to fit 1920x1080, adding blurred background on sides:

```bash
python borderfade.py demo/double-alaskan-rainbow.png --resolution 1920x1080 --output ./resized/
```

### Demo Examples with double-alaskan-rainbow.png

These examples use the demo image `double-alaskan-rainbow.png` to showcase the three processing modes.

#### Alpha Fade Mode

```bash
python borderfade.py demo/double-alaskan-rainbow.png --output demo/alpha/
```

Creates a PNG with transparent faded edges that blend seamlessly with any desktop background.

#### Color Fade Mode

```bash
python borderfade.py demo/double-alaskan-rainbow.png --color red --output demo/color/
```

Fades the edges to red color instead of transparent.

#### Resolution Mode

```bash
python borderfade.py demo/double-alaskan-rainbow.png --resolution 1920x1080 --output demo/resolution/
```

Resizes the image to fit 1920x1080 resolution, adding a blurred darker background on the left and right sides to fill the gaps.

## How It Works

BorderFade applies a gradient mask to the edges of your image:

1. **Alpha Channel Mode** (default): Creates a PNG with transparent edges that fade from 100% opaque to 0% transparent over the specified pixel distance
2. **Color Mode** (`--color`): Blends the edges from the original image to your specified color
3. **Resolution Mode** (`--resolution`): Resizes the image to fit the specified height while maintaining aspect ratio, then adds a slightly darker blurred version of the image as background on the left and right sides to fill the resolution width

The fade is applied to all four edges simultaneously, with corner regions getting a combined fade effect.

## Tips

- Use **alpha fade** (default) when you want the wallpaper to blend with any background
- Use **color fade** when you know your desktop background color and want to match it exactly
- Increase `--fade` value for larger images or higher resolutions
- For 4K displays, try `--fade 60` or higher for best results
- When using color fade, sample your desktop background color for perfect matching

## Demo

Check out the `demo/` directory for visual examples of the before and after effects.

### Demo Images

Here are examples of the different modes applied to the demo image `double-alaskan-rainbow.png`:

#### Original
![Original](demo/double-alaskan-rainbow.png)

#### Alpha Fade
![Alpha Fade](demo/alpha/double-alaskan-rainbow.png)

#### Color Fade
![Color Fade](demo/color/double-alaskan-rainbow.png)

#### Resolution Mode
![Resolution Mode](demo/resolution/double-alaskan-rainbow.png)

## License

MIT License - Feel free to use and modify as needed.

Demo image sourced from https://commons.wikimedia.org/wiki/File:Double-alaskan-rainbow.jpg

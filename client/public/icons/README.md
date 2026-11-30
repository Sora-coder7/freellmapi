# App Icons

This directory should contain the following PNG icon files for PWA and Android:

## Required Icons
- `icon-72x72.png` - 72x72
- `icon-96x96.png` - 96x96
- `icon-128x128.png` - 128x128
- `icon-144x144.png` - 144x144
- `icon-152x152.png` - 152x152
- `icon-192x192.png` - 192x192
- `icon-384x384.png` - 384x384
- `icon-512x512.png` - 512x512

## Generate from SVG
You can generate these from `icon.svg` using:

### Online Tools
- https://www.pwabuilder.com/imageGenerator
- https://maskable.app/editor
- https://realfavicongenerator.net/

### Command Line (ImageMagick)
```bash
# Install ImageMagick first
# macOS: brew install imagemagick
# Ubuntu: apt-get install imagemagick
# Windows: choco install imagemagick

# Generate all sizes
for size in 72 96 128 144 152 192 384 512; do
  magick icon.svg -resize ${size}x${size} icon-${size}x${size}.png
done
```

### Node.js (sharp)
```bash
npm install sharp
node -e "
const sharp = require('sharp');
const fs = require('fs');
const sizes = [72, 96, 128, 144, 152, 192, 384, 512];
const svg = fs.readFileSync('icon.svg');
sizes.forEach(size => {
  sharp(svg).resize(size, size).png().toFile(\`icon-\${size}x\${size}.png\`);
});
"
```

## Android Adaptive Icons
For Android 8.0+ adaptive icons, also create:
- `icon-foreground.svg` - Foreground layer (432x432, safe zone 288x288)
- `icon-background.svg` - Background layer (432x432)

Then use Android Studio's Image Asset Studio to generate the mipmap resources.

## Quick Generation (Recommended)
1. Open `icon.svg` in browser
2. Use https://www.pwabuilder.com/imageGenerator
3. Upload the SVG
4. Download the generated zip
5. Extract PNGs to this directory

The SVG uses the Task Manager brand colors:
- Background: `#FAF9F6` (warm cream)
- Primary: `#88B09A` (sage green)
- Accent: `#D0A8A8` (dusty pink)
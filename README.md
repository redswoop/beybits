# Beyblade X — Bit Reference Chart

A printable one-page reference chart of all Beyblade X bits with real product photos, for kids who need to visually identify bits and understand what they do.

![preview](https://img.shields.io/badge/bits-31-blue) ![preview](https://img.shields.io/badge/format-single%20page-green)

## What you get

A self-contained HTML file (`beyblade-x-bit-reference.html`) that:

- Shows all 31 bits in a color-coded grid (red = Attack, blue = Defense, green = Stamina, yellow = Balance)
- Each card has a product photo (zoomed to show the tip shape), name, abbreviation, and description
- 16G bits are badged for X-Dash compatibility
- Includes a tips box (type matchups + shape guide) and a character banner
- **Screen**: dark-themed layout with tri-fold brochure panels
- **Print**: landscape letter, one page, square grid — just Ctrl+P

## Quick start

```bash
python3 build.py
# Open beyblade-x-bit-reference.html in a browser
```

No dependencies beyond Python 3 stdlib. The HTML is ~3.9 MB because all images are base64-embedded.

## Printing tips

- Use **Chrome** for best results (File → Print or Ctrl+P)
- Set to **Landscape**, **Letter** size
- Check **"Background graphics"** in More Settings — this is required for the colored headers
- Margins: Default or Minimum both work (the layout has its own safe margins)

## Project structure

```
build.py          — generates the HTML from bits.json + images/
scrape.py         — scrapes product photos from beybxdb.com (run once)
bits.json         — structured data for all 31 bits
images/           — product photos (PNG/JPG) + character art (WebP/JPG)
CLAUDE.md         — AI assistant context file
```

## Image sources

- **beybxdb.com** (primary) — product studio shots
- **SpinCityImports / BeysAndBricks / BeyLocker** (fallback) — retailer CDN photos
- **beyblade.com** — official character art for the banner

## Bit types

| Color | Type | Strategy |
|-------|------|----------|
| Red | Attack | Fast, aggressive — beats Stamina |
| Blue | Defense | Holds center — beats Attack |
| Green | Stamina | Spins longest — beats Defense |
| Yellow | Balance | Mix of everything |

## License

Images are property of their respective owners (Takara Tomy, Hasbro, retailers). This project is for personal/educational use.

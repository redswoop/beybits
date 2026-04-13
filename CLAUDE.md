# Beyblade X Bit Reference Chart

## What this is
A printable reference chart of all Beyblade X bits with real product photos, for two kids (ages 8 and 6) who need to visually identify bits and understand what they do.

## Project structure
- `beyblade-x-bit-reference.html` — the output: self-contained HTML with base64-embedded images
- `build.py` — generates the HTML from `bits.json` + `images/`
- `scrape.py` — scrapes product photos from beybxdb.com (run once, images cached locally)
- `bits.json` — structured data for all bits (abbr, name, type, gears, line, desc, image path)
- `images/` — downloaded product photos (PNG/JPG)

## How to rebuild
```
python3 build.py
```
No dependencies beyond Python 3 stdlib.

## Image sources
- **beybxdb.com** (primary, 31 bits) — Google Sites pages, images on `lh3.googleusercontent.com`. Scraper extracts the product photo URL (not the logo which ends `=w16383`) and downloads at `=w150` for thumbnails.
- **SpinCityImports** (fallback, 8 bits) — Shopify CDN. URL pattern: `spincityimports.com/cdn/shop/files/...`. Remove `_580x` suffix for full-res.
- **BeysAndBricks** (fallback, 2 bits) — BigCommerce CDN at `cdn11.bigcommerce.com`.
- **BeyLocker** (fallback, 1 bit — Operate) — Shopify CDN at `beylocker.com/cdn/shop/files/`.
- **Fandom wiki** — returns 403, unusable.

## Current state
- 31 bits included (Custom line bits dropped — images were inconsistent style)
- Screen: dark-themed tri-fold brochure layout (title/legend panel + type panels + tips panel)
- Print: separate flowing layout with `column-count: 4`, landscape letter, `column-fill: balance`
- The screen and print layouts use different DOM elements (`.page` for screen, `.print-layout` for print) — this avoids CSS flex vs columns conflicts

## Design decisions
- Custom line bits (GR, K, TK, UF, WB, LO, Y, V, T2, Op, Ig, W) were dropped because beybxdb didn't have them and retailer images (SpinCity, BeysAndBricks) were visually inconsistent with the beybxdb studio shots
- Under Flat was reclassified from Unique to Custom per user correction
- Images are base64-embedded so the HTML is fully self-contained (one file to open and print)
- The print layout is independent from the screen layout to avoid CSS conflicts between flex panels and flowing columns

## Known issues / TODOs
- Print layout could be further tuned (column count, card sizing) once user tests actual prints
- Could re-add Custom line bits if consistent images are found (MakerWorld 3D renders were suggested but the site blocks scraping)
- The HTML is ~3.7 MB due to duplicated base64 images in screen + print DOM — could deduplicate with CSS `content` tricks or JS but not worth the complexity

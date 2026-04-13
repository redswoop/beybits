#!/usr/bin/env python3
"""Scrape Beyblade X bit product photos from beybxdb.com and build bits.json."""

import json
import os
import re
import sys
import time
import base64
import urllib.request

BITS = [
    # Attack
    {"abbr": "F", "name": "Flat", "slug": "flat", "type": "Attack", "gears": 12, "line": "XGS", "desc": "Wide flat, fast & aggressive"},
    {"abbr": "LF", "name": "Low Flat", "slug": "lowflat", "type": "Attack", "gears": 12, "line": "XGS", "desc": "Lower flat, more stable"},
    {"abbr": "GF", "name": "Gear Flat", "slug": "gearflat", "type": "Attack", "gears": 16, "line": "Basic", "desc": "Flat + 16 gears, fastest dash"},
    {"abbr": "R", "name": "Rush", "slug": "rush", "type": "Attack", "gears": 12, "line": "Basic", "desc": "Semi-flat, fast & wild"},
    {"abbr": "LR", "name": "Low Rush", "slug": "low-rush", "type": "Attack", "gears": 12, "line": "Unique", "desc": "Lower rush, grounded attack"},
    {"abbr": "GR", "name": "Gear Rush", "slug": "gear-rush", "type": "Attack", "gears": 16, "line": "Custom", "desc": "Rush + 16 gears"},
    {"abbr": "A", "name": "Accel", "slug": "accel", "type": "Attack", "gears": 16, "line": "Unique", "desc": "16 gears, explosive speed"},
    {"abbr": "K", "name": "Kick", "slug": "kick", "type": "Attack", "gears": 12, "line": "Custom", "desc": "Erratic, hard unpredictable hits"},
    {"abbr": "TK", "name": "Trans Kick", "slug": "trans-kick", "type": "Attack", "gears": 12, "line": "Custom", "desc": "Shifts behavior mid-battle"},
    {"abbr": "UF", "name": "Under Flat", "slug": "under-flat", "type": "Attack", "gears": 12, "line": "Unique", "desc": "Low-profile aggressive flat"},
    # Defense
    {"abbr": "N", "name": "Needle", "slug": "needle", "type": "Defense", "gears": 12, "line": "XGS", "desc": "Sharp tip, holds center"},
    {"abbr": "HN", "name": "High Needle", "slug": "highneedle", "type": "Defense", "gears": 12, "line": "XGS", "desc": "Tall needle, higher center"},
    {"abbr": "GN", "name": "Gear Needle", "slug": "gearneedle", "type": "Defense", "gears": 16, "line": "Basic", "desc": "Needle + 16g, counter movement"},
    {"abbr": "MN", "name": "Metal Needle", "slug": "metal-needle", "type": "Defense", "gears": 12, "line": "Basic", "desc": "Metal tip, heavy & durable"},
    {"abbr": "UN", "name": "Under Needle", "slug": "under-needle", "type": "Defense", "gears": 12, "line": "Unique", "desc": "Low needle, grounded defense"},
    {"abbr": "S", "name": "Spike", "slug": "spike", "type": "Defense", "gears": 12, "line": "XGS", "desc": "Sharp spike, stays put"},
    {"abbr": "BS", "name": "Bound Spike", "slug": "bound-spike", "type": "Defense", "gears": 12, "line": "Unique", "desc": "Rubber spike, bounces back"},
    {"abbr": "WB", "name": "Wall Ball", "slug": "wall-ball", "type": "Defense", "gears": 12, "line": "Custom", "desc": "Ball + wall ring, anti-tilt"},
    # Stamina
    {"abbr": "B", "name": "Ball", "slug": "ball", "type": "Stamina", "gears": 12, "line": "XGS", "desc": "Smooth ball, great stamina"},
    {"abbr": "O", "name": "Orb", "slug": "orb", "type": "Stamina", "gears": 12, "line": "XGS", "desc": "Rounded orb, free movement"},
    {"abbr": "LO", "name": "Low Orb", "slug": "low-orb", "type": "Stamina", "gears": 12, "line": "Custom", "desc": "Lower orb, more grounded"},
    {"abbr": "GB", "name": "Gear Ball", "slug": "gearball", "type": "Stamina", "gears": 16, "line": "Basic", "desc": "Ball + 16g, stamina + dash"},
    {"abbr": "DB", "name": "Disk Ball", "slug": "disc-ball", "type": "Stamina", "gears": 12, "line": "Unique", "desc": "Wide disk + ball, super stable"},
    {"abbr": "FB", "name": "Free Ball", "slug": "free-ball", "type": "Stamina", "gears": 12, "line": "Unique", "desc": "Spinning ball, least friction"},
    {"abbr": "G", "name": "Glide", "slug": "glide", "type": "Stamina", "gears": 16, "line": "Unique", "desc": "POM ball + anti-tilt wings"},
    {"abbr": "E", "name": "Elevate", "slug": "elevate", "type": "Stamina", "gears": 12, "line": "Basic", "desc": "Raised base, high contact angle"},
    {"abbr": "Y", "name": "Yielding", "slug": "yielding", "type": "Stamina", "gears": 12, "line": "Custom", "desc": "Ultra-low, absorbs impacts"},
    # Balance
    {"abbr": "T", "name": "Taper", "slug": "taper", "type": "Balance", "gears": 12, "line": "XGS", "desc": "Cone tip, tilts or settles"},
    {"abbr": "HT", "name": "High Taper", "slug": "hightaper", "type": "Balance", "gears": 12, "line": "Basic", "desc": "Tall taper, more movement"},
    {"abbr": "P", "name": "Point", "slug": "point", "type": "Balance", "gears": 12, "line": "XGS", "desc": "Sharp point, versatile, top tier"},
    {"abbr": "GP", "name": "Gear Point", "slug": "gearpoint", "type": "Balance", "gears": 16, "line": "Basic", "desc": "Point + 16g, balance + dash"},
    {"abbr": "TP", "name": "Trans Point", "slug": "trans-point", "type": "Balance", "gears": 12, "line": "Basic", "desc": "Transforming point, shifts mid-battle"},
    {"abbr": "H", "name": "Hexa", "slug": "hexa", "type": "Balance", "gears": 16, "line": "Unique", "desc": "Hex shape, aggressive balance"},
    {"abbr": "U", "name": "Unite", "slug": "unite", "type": "Balance", "gears": 12, "line": "Basic", "desc": "Multi-mode, versatile"},
    {"abbr": "C", "name": "Cyclone", "slug": "cyclone", "type": "Balance", "gears": 12, "line": "Basic", "desc": "Spiral movement pattern"},
    {"abbr": "L", "name": "Level", "slug": "level", "type": "Balance", "gears": 12, "line": "Unique", "desc": "Flat + raised edges, stable"},
    {"abbr": "D", "name": "Dot", "slug": "dot", "type": "Balance", "gears": 12, "line": "Basic", "desc": "Tiny contact, minimal friction"},
    {"abbr": "Q", "name": "Quake", "slug": "quake", "type": "Balance", "gears": 12, "line": "Basic", "desc": "Shaking movement pattern"},
]

# Additional CX-line bits that may not be on beybxdb
CX_BITS = [
    {"abbr": "V", "name": "Vortex", "slug": "vortex", "type": "Balance", "gears": 12, "line": "Custom", "desc": "Spinning vortex movement"},
    {"abbr": "T2", "name": "Turbo", "slug": "turbo", "type": "Attack", "gears": 16, "line": "Custom", "desc": "High-speed turbo attack"},
    {"abbr": "Op", "name": "Operate", "slug": "operate", "type": "Balance", "gears": 12, "line": "Custom", "desc": "Controlled, technical play"},
    {"abbr": "Ig", "name": "Ignition", "slug": "ignition", "type": "Attack", "gears": 12, "line": "Custom", "desc": "Explosive burst attack"},
    {"abbr": "W", "name": "Wedge", "slug": "wedge", "type": "Defense", "gears": 12, "line": "Custom", "desc": "Wedge shape, deflects hits"},
]

BASE_URL = "https://www.beybxdb.com/parts-system-guide/parts/bit/{slug}"
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch_page(url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  WARN: Failed to fetch {url}: {e}")
        return None


def extract_product_image(html):
    """Extract the product photo URL (not the site logo)."""
    # Find all googleusercontent URLs
    urls = re.findall(
        r'https://lh[0-9a-z-]+\.googleusercontent\.com/[^"\'\\<>\s]+',
        html,
    )
    unique = list(dict.fromkeys(urls))  # dedupe preserving order
    # The logo ends with =w16383, product photos end with =w1280 or similar
    product_urls = [u for u in unique if not u.endswith("=w16383")]
    if product_urls:
        return product_urls[0]
    return None


def download_image(url, filepath):
    """Download image, requesting w=300 for thumbnail size."""
    # Replace width param for smaller download
    dl_url = re.sub(r'=w\d+$', '=w300', url)
    req = urllib.request.Request(dl_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read()
            with open(filepath, "wb") as f:
                f.write(data)
            return True
    except Exception as e:
        print(f"  WARN: Failed to download image: {e}")
        return False


def main():
    os.makedirs(IMG_DIR, exist_ok=True)
    all_bits = BITS + CX_BITS
    results = []

    for bit in all_bits:
        slug = bit["slug"]
        abbr = bit["abbr"]
        name = bit["name"]
        print(f"[{abbr}] {name} ({slug})...", end=" ", flush=True)

        url = BASE_URL.format(slug=slug)
        html = fetch_page(url)
        img_path = os.path.join(IMG_DIR, f"{slug}.png")

        if html:
            img_url = extract_product_image(html)
            if img_url:
                if download_image(img_url, img_path):
                    print("OK")
                    bit["image"] = f"images/{slug}.png"
                    results.append(bit)
                    time.sleep(0.3)
                    continue
                else:
                    print("DOWNLOAD FAILED")
            else:
                print("NO IMAGE FOUND")
        else:
            print("PAGE FAILED")

        # No image — will use placeholder
        bit["image"] = None
        results.append(bit)
        time.sleep(0.3)

    # Save metadata
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bits.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved {len(results)} bits to bits.json")
    print(f"Images with photos: {sum(1 for b in results if b['image'])}")
    print(f"Missing photos: {sum(1 for b in results if not b['image'])}")


if __name__ == "__main__":
    main()

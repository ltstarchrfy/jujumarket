#!/usr/bin/env python3
"""Compress public assets to save Vercel bandwidth quota."""
from PIL import Image
import os, shutil

PUB = "/home/z/my-project/public"

def img_size(path):
    with Image.open(path) as im:
        return im.size

def compress_jpg(src, dst, max_side, quality=82):
    """Resize + recompress JPG."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    scale = min(1.0, max_side / max(w, h))
    if scale < 1.0:
        im = im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)
    return im.size

results = []

# 1. vip-popup.png (2.2MB) -> vip-popup.jpg compressed (referenced via /api/vip-popup)
src = f"{PUB}/vip-popup.png"
dst = f"{PUB}/vip-popup.jpg"
if os.path.exists(src):
    size = compress_jpg(src, dst, max_side=1000, quality=82)
    results.append(("vip-popup.png -> vip-popup.jpg", size, os.path.getsize(src), os.path.getsize(dst)))

# 2. ff-max-image.jpg
src = dst_file = f"{PUB}/ff-max-image.jpg"
if os.path.exists(src):
    before = os.path.getsize(src)
    size = compress_jpg(src, f"{PUB}/_tmp.jpg", max_side=900, quality=82)
    if os.path.getsize(f"{PUB}/_tmp.jpg") < before:
        shutil.move(f"{PUB}/_tmp.jpg", src)
        results.append(("ff-max-image.jpg", size, before, os.path.getsize(src)))

# 3. ff-old-icon.jpg
src = f"{PUB}/ff-old-icon.jpg"
if os.path.exists(src):
    before = os.path.getsize(src)
    size = compress_jpg(src, f"{PUB}/_tmp.jpg", max_side=400, quality=82)
    if os.path.getsize(f"{PUB}/_tmp.jpg") < before:
        shutil.move(f"{PUB}/_tmp.jpg", src)
        results.append(("ff-old-icon.jpg", size, before, os.path.getsize(src)))

# 4. ff-original-image.jpg
src = f"{PUB}/ff-original-image.jpg"
if os.path.exists(src):
    before = os.path.getsize(src)
    size = compress_jpg(src, f"{PUB}/_tmp.jpg", max_side=900, quality=82)
    if os.path.getsize(f"{PUB}/_tmp.jpg") < before:
        shutil.move(f"{PUB}/_tmp.jpg", src)
        results.append(("ff-original-image.jpg", size, before, os.path.getsize(src)))

# 5. avatar.jpg -> small square for favicon/apple-touch-icon
src = f"{PUB}/avatar.jpg"
if os.path.exists(src):
    before = os.path.getsize(src)
    im = Image.open(src).convert("RGB")
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((256, 256), Image.LANCZOS)
    im.save(f"{PUB}/_tmp.jpg", "JPEG", quality=85, optimize=True)
    if os.path.getsize(f"{PUB}/_tmp.jpg") < before:
        shutil.move(f"{PUB}/_tmp.jpg", src)
        results.append(("avatar.jpg", (256, 256), before, os.path.getsize(src)))

# 6. QRIS.png -> quantized PNG (keep sharp for QR scanning, stay >= 700px)
src = f"{PUB}/QRIS.png"
if os.path.exists(src):
    before = os.path.getsize(src)
    im = Image.open(src).convert("RGB")
    w, h = im.size
    scale = min(1.0, 800 / max(w, h))
    if scale < 1.0:
        im = im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
    q = im.quantize(colors=128, method=Image.MEDIANCUT, dither=Image.NONE)
    q.save(f"{PUB}/_tmp.png", "PNG", optimize=True)
    if os.path.getsize(f"{PUB}/_tmp.png") < before:
        shutil.move(f"{PUB}/_tmp.png", src)
        results.append(("QRIS.png", q.size, before, os.path.getsize(src)))

# 7. Delete unused / junk files
unused = ["vip-popup.png", "vip-popup-b64.txt", "discord-verify.png", "QRIS.jpeg",
          "mediafire-banner.jpg", "banner.png", "logo.svg",
          "ff-max-1.jpeg", "discord-verify-1.jpeg", "discord-verify-2.jpeg"]
removed = []
for f in unused:
    p = f"{PUB}/{f}"
    if os.path.exists(p):
        os.remove(p)
        removed.append(f)

print("=== COMPRESSION RESULTS ===")
total_before = total_after = 0
for name, size, b, a in results:
    total_before += b; total_after += a
    print(f"  {name}: {b/1024:.0f}KB -> {a/1024:.0f}KB  ({size[0]}x{size[1]})")
print(f"  TOTAL images: {total_before/1024:.0f}KB -> {total_after/1024:.0f}KB  (-{100-total_after*100/max(1,total_before):.0f}%)")
print(f"=== REMOVED UNUSED ({len(removed)}) ===")
for f in removed:
    print(f"  {f}")

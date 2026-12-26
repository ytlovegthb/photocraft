#!/usr/bin/env python3
"""Generate PhotoCraft Windows icon assets from base64-encoded PNG uploads."""
import base64
import io
import os
import struct
import sys
from PIL import Image

SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)


def read_png_b64(config_dir, name):
    path = os.path.join(config_dir, name)
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="ascii") as f:
        return base64.b64decode("".join(f.read().split()))


def make_png(data, size):
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    if img.size != (size, size):
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def make_ico(data, out_path):
    blobs = [make_png(data, s) for s in SIZES]
    head = struct.pack("<HHH", 0, 1, len(blobs))
    entries, payload, offset = b"", b"", 6 + 16 * len(blobs)
    for blob in blobs:
        w, h = struct.unpack(">II", blob[16:24])
        entries += struct.pack("<BBBBHHII", w % 256, h % 256, 0, 0, 1, 32, len(blob), offset)
        payload += blob
        offset += len(blob)
    with open(out_path, "wb") as f:
        f.write(head + entries + payload)


def main():
    config_dir, src_dir = sys.argv[1], sys.argv[2]
    app = read_png_b64(config_dir, "app.png.b64")
    if app is None:
        print("no custom icon payload found; building with official icons")
        return
    make_ico(app, os.path.join(src_dir, "assets/app-icon/photocraft.ico"))
    taskbar = os.path.join(src_dir, "assets/app-icon/hicolor/256x256/apps/ai.storyteller.photocraft.png")
    with open(taskbar, "wb") as f:
        f.write(make_png(app, 256))
    print("generated app icon (resource 1 + runtime 256 PNG)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate Player Detector's mod menu icon: a player standing on the detector,
and the redstone beside it lit up because of them.

The detector is drawn as the mod's model has it: a two pixel plate, lapis on
top and smooth stone round the sides, its top seen at a slant. On it stands
Steve from the chest down, cut from the default skin, and off to the right a run
of redstone dust at full power leads to a lit redstone torch.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow,
the same script generated art approach as the rest of the suite. Deterministic:
re-running produces identical bytes. Source pixels are read straight out of the
vanilla Minecraft jar (and the mod's own textures) and scaled nearest
neighbour, never smoothed.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import glob
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/player-detector-justfatlard/icon.png")

CLEAR = (0, 0, 0, 0)
_JAR = None


def minecraft_version():
    """The version this mod targets, so the icon is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def scale(pixels, n):
    """Nearest neighbour only: these are pixel textures, never smooth them."""
    return [[px for px in row for _ in range(n)] for row in pixels for _ in range(n)]

def shade(px, factor):
    return (min(255, int(px[0] * factor)), min(255, int(px[1] * factor)),
            min(255, int(px[2] * factor)), px[3])



def mod_texture(name):
    """Read one of the mod's own textures, under its assets/<id>/textures/."""
    with open(os.path.join(HERE, "src/main/resources/assets/player-detector-justfatlard/textures/" + name), "rb") as f:
        return decode_png(f.read())


def paste(canvas, sprite, left, top):
    """Lay a sprite on the canvas, its transparent pixels left out."""
    for y, row in enumerate(sprite):
        for x, px in enumerate(row):
            if px[3] > 0 and 0 <= top + y < len(canvas) and 0 <= left + x < len(canvas[0]):
                canvas[top + y][left + x] = px


def crop(pixels, left, top, width, height):
    return [row[left:left + width] for row in pixels[top:top + height]]


def solid(width, height, colour):
    return [[colour] * width for _ in range(height)]


def outline(canvas, colour):
    """A one pixel rim round everything opaque, so a shape holds its edge when
    the mod menu draws the icon at 32px."""
    h, w = len(canvas), len(canvas[0])
    out = [row[:] for row in canvas]
    for y in range(h):
        for x in range(w):
            if canvas[y][x][3]:
                continue
            if any(0 <= y + dy < h and 0 <= x + dx < w and canvas[y + dy][x + dx][3]
                   for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                out[y][x] = colour
    return out


GROUND = (0x1A, 0x1D, 0x24, 0xFF)
RIM = (0x0A, 0x0A, 0x0D, 0xFF)
# Redstone dust's colour at signal 15, as the game tints it.
POWERED = (0xFF, 0x33, 0x00)

FLOOR = 28   # the row the plate sits on
DEPTH = 3    # rows of the plate's top face seen at a slant


def tint(px, rgb):
    return (px[0] * rgb[0] // 255, px[1] * rgb[1] // 255, px[2] * rgb[2] // 255, px[3])


def plate(width):
    lapis = vanilla("block/lapis_block.png")
    stone = vanilla("block/smooth_stone.png")
    out = [[CLEAR] * (width + DEPTH) for _ in range(DEPTH + 2)]
    for r in range(DEPTH):          # the lapis top, far row first
        for x in range(width):
            out[r][x + DEPTH - r] = lapis[r * 5][x % 16]
    for y in range(2):              # the smooth stone front, two pixels
        for x in range(width):
            out[DEPTH + y][x] = shade(stone[14 + y][x % 16], 0.8)
    for r in range(DEPTH):          # and its right hand end
        for y in range(2):
            out[DEPTH - r + y][width + r] = shade(stone[14 + y][r], 0.6)
    return out


def steve():
    """Steve from the chest down, front on, from the default wide skin:
    shirt with his arms hanging at his sides, then his legs. 16 x 21."""
    skin = vanilla("entity/player/wide/steve.png")
    out = [[CLEAR] * 16 for _ in range(21)]
    chest = 3  # rows of shirt cut off the top, so the hands still show
    paste(out, crop(skin, 44, 20 + chest, 4, 12 - chest), 0, 0)   # right arm front
    paste(out, crop(skin, 20, 20 + chest, 8, 12 - chest), 4, 0)   # body front
    paste(out, crop(skin, 36, 52 + chest, 4, 12 - chest), 12, 0)  # left arm front
    paste(out, crop(skin, 4, 20, 4, 12), 4, 9)                    # right leg front
    paste(out, crop(skin, 20, 52, 4, 12), 8, 9)                   # left leg front
    return out


def build_icon():
    canvas = solid(32, 32, CLEAR)
    width = 18
    left = 1
    p = plate(width)
    paste(canvas, p, left, FLOOR - len(p))

    # The wire: dust along the floor from the plate's end to the torch.
    dust = vanilla("block/redstone_dust_line0.png")
    for x in range(left + width + DEPTH - 1, 27):
        canvas[FLOOR - 2][x] = tint(dust[7 + x % 3][8], POWERED)
        canvas[FLOOR - 1][x] = tint(dust[3][8], (0xB0, 0x10, 0x00))
    torch = vanilla("block/redstone_torch.png")
    paste(canvas, torch, 19, FLOOR - 16)

    # Standing on the plate, feet on the middle of its top.
    figure = steve()
    paste(canvas, figure, left + (width - 16) // 2 + 2, FLOOR - len(p) + 2 - len(figure))
    canvas = outline(canvas, RIM)

    ground = solid(32, 32, GROUND)
    paste(ground, canvas, 0, 0)
    return scale(ground, 4)


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)

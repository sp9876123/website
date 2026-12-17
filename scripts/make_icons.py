"""Generates the browser-tab icons from the Loyartis three-dot mark (red, grey, black).
Pure Python (no Pillow needed). Writes assets/favicon.svg, favicon-32.png, favicon-16.png,
apple-touch-icon.png (180px), icon-512.png and favicon.ico (PNG-in-ICO)."""
import pathlib, struct, zlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
RED, GREY, BLACK, WHITE = (204, 0, 0), (170, 170, 170), (17, 17, 17), (255, 255, 255)


def png(size, background=True):
    ss = 4  # supersampling for smooth edges
    big = size * ss
    r = big * 0.135
    cy = big / 2
    centers = [(big * 0.21, RED), (big * 0.5, GREY), (big * 0.79, BLACK)]
    radius_bg = big * 0.22
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            acc = [0, 0, 0, 0]
            for sy in range(ss):
                for sx in range(ss):
                    px, py = x * ss + sx + 0.5, y * ss + sy + 0.5
                    col, a = None, 0
                    if background:
                        # rounded-square white tile
                        dx = max(radius_bg - px, 0, px - (big - radius_bg))
                        dy = max(radius_bg - py, 0, py - (big - radius_bg))
                        if dx * dx + dy * dy <= radius_bg * radius_bg:
                            col, a = WHITE, 255
                    for cx, c in centers:
                        if (px - cx) ** 2 + (py - cy) ** 2 <= r * r:
                            col, a = c, 255
                    if col:
                        acc[0] += col[0]; acc[1] += col[1]; acc[2] += col[2]; acc[3] += a
            n = ss * ss
            alpha = acc[3] // n
            if alpha:
                k = acc[3] / 255
                row += bytes([int(acc[0] / k), int(acc[1] / k), int(acc[2] / k), alpha])
            else:
                row += bytes([0, 0, 0, 0])
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def ico(pngs):
    header = struct.pack("<HHH", 0, 1, len(pngs))
    entries, data, offset = b"", b"", 6 + 16 * len(pngs)
    for size, blob in pngs:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(blob), offset)
        data += blob
        offset += len(blob)
    return header + entries + data


SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<style>.k{fill:#111}@media (prefers-color-scheme:dark){.k{fill:#f2f2f2}}</style>
<circle cx="13.5" cy="32" r="8.6" fill="#c00"/><circle cx="32" cy="32" r="8.6" fill="#aaa"/><circle class="k" cx="50.5" cy="32" r="8.6"/>
</svg>
"""

if __name__ == "__main__":
    (OUT / "favicon.svg").write_text(SVG, encoding="utf-8")
    p16, p32, p48 = png(16), png(32), png(48)
    (OUT / "favicon-16.png").write_bytes(p16)
    (OUT / "favicon-32.png").write_bytes(p32)
    (OUT / "apple-touch-icon.png").write_bytes(png(180))
    (OUT / "icon-512.png").write_bytes(png(512))
    (OUT / "favicon.ico").write_bytes(ico([(16, p16), (32, p32), (48, p48)]))
    print("icons written")

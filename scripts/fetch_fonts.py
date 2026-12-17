"""One-off helper: downloads the web fonts (latin + latin-ext, needed for Polish) into assets/fonts
and writes assets/fonts/fonts.css, so the site never calls Google servers at runtime (GDPR-friendly)."""
import re, urllib.request, pathlib
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
FAMILIES = ["Inter+Tight:wght@300..700", "Inter:wght@300..700", "DM+Sans:opsz,wght@9..40,300..700", "Instrument+Serif:ital@0;1"]
out = pathlib.Path(__file__).resolve().parent.parent / "assets" / "fonts"
css_all = []
for fam in FAMILIES:
    url = "https://fonts.googleapis.com/css2?family=" + fam + "&display=swap"
    css = urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read().decode()
    blocks = re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", css, re.S)
    for subset, block in blocks:
        if subset not in ("latin", "latin-ext"):
            continue
        src = re.search(r"url\((https://[^)]+\.woff2)\)", block).group(1)
        name = re.sub(r"[^a-z0-9]+", "-", (re.search(r"font-family: '([^']+)'", block).group(1) + "-" + re.search(r"font-style: (\w+)", block).group(1) + "-" + (re.search(r"font-weight: ([\d ]+);", block).group(1)) + "-" + subset).lower()).strip("-") + ".woff2"
        f = out / name
        if not f.exists():
            f.write_bytes(urllib.request.urlopen(urllib.request.Request(src, headers=UA)).read())
        css_all.append(block.replace(src, name))
(out / "fonts.css").write_text("\n".join(css_all) + "\n", encoding="utf-8")
print(len(css_all), "font faces")

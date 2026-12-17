"""Quality checks for the built site in docs/. Run after build.py:  python scripts/check.py
Exits with an error code if any check fails."""
import json, pathlib, re, sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT / "scripts"))
from build import VARIANTS, LANGS, PAGES  # noqa: E402

# words that must never appear in the repository (placeholders, names of external sites).
# Stored reversed so this file itself does not contain them.
FORBIDDEN = [w[::-1] for w in ["tsewnoc", "molals", "ttesrev", "tnemegagnedivid"]] + ["TO FILL IN", "DO UZUPEŁNIENIA"]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.ids, self.icons, self.lang, self.switch = [], set(), [], None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                self.refs.append(a[k])
        if tag == "a" and a.get("data-lang"):
            self.switch.append((a["data-lang"], a.get("href")))
        if tag == "link" and "icon" in (a.get("rel") or ""):
            self.icons.append(a.get("href"))


def main():
    errors, pages = [], 0
    parsed = {}
    for f in DOCS.rglob("*.html"):
        p = Links()
        p.feed(f.read_text(encoding="utf-8"))
        parsed[f.resolve()] = p
    for v in VARIANTS:
        for lang in LANGS:
            for page in PAGES:
                f = DOCS / v / ("" if lang == "en" else lang) / f"{page}.html"
                if not f.exists():
                    errors.append(f"missing page {f}")
                    continue
                pages += 1
                p = parsed[f.resolve()]
                if p.lang != lang:
                    errors.append(f"{f}: html lang={p.lang}, expected {lang}")
                if not any(i and i.endswith("favicon.ico") for i in p.icons) or not any(i and i.endswith(".svg") for i in p.icons):
                    errors.append(f"{f}: favicon links missing")
                other = "pl" if lang == "en" else "en"
                if not p.switch or any(l != other for l, _ in p.switch):
                    errors.append(f"{f}: language switch to '{other}' missing")
    for f, p in parsed.items():
        for r in p.refs:
            if re.match(r"^(https?:|mailto:|tel:|data:)", r):
                continue
            u = urlsplit(r)
            target = (f.parent / unquote(u.path)).resolve() if u.path else f
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                errors.append(f"{f.relative_to(DOCS)}: broken link {r}")
            elif u.fragment and target.suffix == ".html":
                tp = parsed.get(target.resolve())
                if tp and u.fragment not in tp.ids:
                    errors.append(f"{f.relative_to(DOCS)}: missing anchor {r}")
    # structure parity between languages
    en = json.loads((ROOT / "content/en.json").read_text(encoding="utf-8"))
    pl = json.loads((ROOT / "content/pl.json").read_text(encoding="utf-8"))

    def shape(o):
        if isinstance(o, dict):
            return {k: shape(v) for k, v in o.items()}
        if isinstance(o, list):
            return [shape(i) for i in o]
        return "s"
    if shape(en) != shape(pl):
        errors.append("content/en.json and content/pl.json differ in structure")
    # forbidden words anywhere in the repository text files
    for f in ROOT.rglob("*"):
        if f.is_file() and f.name != "check.py" and ".git" not in f.parts and f.suffix in {".html", ".json", ".md", ".css", ".js", ".py", ".txt"}:
            text = f.read_text(encoding="utf-8", errors="ignore").lower()
            for w in FORBIDDEN:
                if w.lower() in text:
                    errors.append(f"{f.relative_to(ROOT)}: contains '{w}'")
    print(f"checked {pages} pages, {sum(len(p.refs) for p in parsed.values())} links/assets")
    if errors:
        print("\n".join("FAIL " + e for e in errors))
        sys.exit(1)
    print("all checks passed")


if __name__ == "__main__":
    main()

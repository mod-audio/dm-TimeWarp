"""Builds docs/dm-timewarp/<version>/manual.html in mod-audio/dm-TimeWarp with Paulo's builder (212147e), unchanged."""
import json
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])  # Paulo's tools/manual
import build_manual_html as b

repo = Path(sys.argv[2])
docs = repo / "docs" / "dm-timewarp"
config = json.loads((docs / "manual.json").read_text())
version = config["version"].lstrip("v")
page = b.render((docs / "manual.md").read_text(encoding="utf-8"), docs, config, "dm-timewarp")


def once(text, old, new):
    assert text.count(old) == 1, f"expected one {old!r} in the builder's page"
    return text.replace(old, new)


# Dave (12-21): no grey outline around the plugin screenshot. The builder draws a 1px light ring on a 22px rounded box;
# a drop-shadow follows the PNG's own transparent corners instead.
page = once(page, "</style>", ".hero-art { border-radius: 0; box-shadow: none; filter: drop-shadow(0 30px 30px rgba(0, 0, 10, .55)); }\n"
            ".cover-logo { display: block; width: 132px; height: auto; margin: 0 0 26px; }\n</style>")
# Dave (12-21): the DM Audio logo, on the cover above the eyebrow (white logo, dark cover)
logo = b.data_uri(docs / "images" / "dm-audio-logo-white.svg")
page = once(page, '<p class="cover-eyebrow">', f'<img class="cover-logo" src="{logo}" alt="DM Audio">\n      <p class="cover-eyebrow">')
out = docs / version / "manual.html"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page, encoding="utf-8")
print(f"{out}: {len(page) // 1024} KB")

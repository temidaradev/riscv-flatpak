"""Verify that every advertised application has a matching downloadable ref."""
import configparser
import csv
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
build = Path(".build")
html = (site / "index.html").read_text()
featured = json.loads((site / "featured-riscv64.json").read_text())
with (build / "catalog.tsv").open() as f:
    rows = list(csv.reader(f, delimiter="\t"))
assert len(rows) == len(set(row[0] for row in rows)) == len(set(row[1] for row in rows))
assert sorted(featured) == sorted("appstream://" + r[0] for r in rows)
assert html.count("<article ") == len(rows)
assert "{{" not in html

def read(path):
    cfg = configparser.ConfigParser(interpolation=None)
    with path.open() as f:
        cfg.read_file(f)
    return cfg

repo = read(site / "riscv.flatpakrepo")["Flatpak Repo"]
ids = set()
for app_id, cmd, version, *_ in rows:
    name = app_id.split(".")[-1]
    ids.add(name)
    ref = read(site / (app_id + ".flatpakref"))["Flatpak Ref"]
    assert ref["Name"] == app_id and ref["Url"] == repo["Url"]
    assert ref["GPGKey"] == repo["GPGKey"] and ref["Branch"] == "stable"
    assert html.count(f'id="install-{cmd}"') == 1
    assert f'href="{app_id}.flatpakref"' in html
    app = build / "apps" / name.lower()
    assert (app / "files/bin" / cmd).is_file()
    if (app / f"files/share/applications/{app_id}.desktop").exists():
        assert (site / f"{app_id}.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
for item in json.loads(Path("apps/releases.json").read_text()):
    name = item["name"]
    assert name in ids, name
    cfg = read(build / "apps" / name.lower() / "metadata")
    assert cfg["Extra Data"]["checksum"] == item["sha256"]
    assert cfg["Extra Data"]["uri"] == item["url"]
    assert cfg["Application"]["command"] == item["command"]
    assert not cfg.has_option("Context", "filesystems")
    assert ("network" in cfg.get("Context", "shared", fallback="")) == ("network" in item.get("permissions", []))
print(f"Verified {len(rows)} apps, install dialogs, references and Discover entries")

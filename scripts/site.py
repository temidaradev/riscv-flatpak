"""Render the marketplace and signed-remote installation links from the build catalog."""
import csv
import json
import shutil
import sys
from html import escape
from pathlib import Path

site = Path("/tmp/site")
page = Path("site.html").read_text()
repo = (site / "riscv.flatpakrepo").read_text().splitlines()
url = next(line for line in repo if line.startswith("Url="))
key = next(line for line in repo if line.startswith("GPGKey="))
entries = []
featured = []
with open(".build/catalog.tsv") as catalog:
    for row in csv.reader(catalog, delimiter="\t"):
        featured.append("appstream://" + row[0])
        app_id, cmd, version, summary, license_id, upstream = map(escape, row)
        name = app_id.rsplit(".", 1)[-1]
        app = Path(".build/apps") / name.lower() / "files"
        desktop = (app / f"share/applications/{app_id}.desktop").exists()
        kind = "Desktop" if desktop else "Terminal"
        if desktop:
            shutil.copy2(app / f"share/icons/hicolor/128x128/apps/{app_id}.png", site / f"{app_id}.png")
            icon = f'<img src="{app_id}.png" alt="" width="68" height="68">'
        else:
            icon = f'<svg class="icon" aria-hidden="true"><use href="#{cmd}"/></svg>'
        (site / f"{app_id}.flatpakref").write_text(f"""[Flatpak Ref]
Name={app_id}
Title={name}
Branch=stable
IsRuntime=false
SuggestRemoteName=riscv
{url}
{key}
RuntimeRepo=https://temidaradev.github.io/riscv-flatpak/riscv.flatpakrepo
""")
        args = {"lua": " -v", "sqlite3": " -version"}.get(cmd, "")
        info = ""
        if cmd == "codex":
            info = ("<p>Experimental community build with separate sign-in. "
                    "Flatpak blocks the nested sandbox for shell commands on VisionFive 2. "
                    f'Use the <a href="{upstream}/blob/main/RISCV64.md">native CLI</a> for project work.</p>')
        entries.append(f"""<article data-kind="{kind}" data-name="{name}">
<div class="top">{icon}<span class="tag">{kind}</span></div>
<h2>{name} <small>{version}</small></h2>
<p>{summary}.</p>
<div class="actions"><button class="install" data-dialog="install-{cmd}">Install <span>↓</span></button>
<a href="{upstream}">Project ↗</a></div>
<dialog id="install-{cmd}" aria-label="Install {name}">
<button class="close" aria-label="Close">×</button>
<h2>Install {name}</h2>
<p>{kind} · {version} · {license_id}</p>
<a class="download" href="{app_id}.flatpakref" download>Download .flatpakref ↓</a>
<p>Open the file with a Flatpak software center, or run these commands in a terminal.</p>
<pre>flatpak remote-add --user --if-not-exists riscv https://temidaradev.github.io/riscv-flatpak/riscv.flatpakrepo
flatpak install --user riscv {app_id}
flatpak run --user {app_id}{args}</pre>
<button class="copy">Copy commands</button>
{info}</dialog></article>""")
(site / "index.html").write_text(
    page.replace("{{apps}}", "\n".join(entries)).replace("{{key}}", escape(sys.argv[1]))
)
(site / "featured-riscv64.json").write_text(json.dumps(featured, indent=2) + "\n")

"""Render the GitHub Pages catalog from the same recipes as the remote."""
import csv
import sys
from html import escape
from pathlib import Path

page = Path("site.html").read_text()
entries = []
with open(".build/catalog.tsv") as catalog:
    for row in csv.reader(catalog, delimiter="\t"):
        app_id, cmd, version, summary = map(escape, row)
        name = app_id.rsplit(".", 1)[-1]
        entries.append(f"""<article>
<h3>{name} <small>{version}</small></h3>
<p>{summary}</p>
<pre>flatpak install --user riscv {app_id}
flatpak run {app_id} {'-version' if cmd == 'sqlite3' else '-v'}</pre>
</article>""")
Path("/tmp/site/index.html").write_text(
    page.replace("{{apps}}", "\n".join(entries)).replace("{{key}}", escape(sys.argv[1]))
)

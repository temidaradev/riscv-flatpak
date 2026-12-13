"""Create the per-application catalog entry consumed by flatpak build-update-repo."""
import configparser
import gzip
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

dest, app_id, command, version, summary, license_id, url, date = sys.argv[1:]
tree = ET.Element("components", version="0.15")
desktop = (Path(dest) / f"share/applications/{app_id}.desktop").exists()
kind = "desktop-application" if desktop else "console-application"
component = ET.SubElement(tree, "component", type=kind)
if desktop:
    ET.SubElement(component, "launchable", type="desktop-id").text = app_id + ".desktop"
    ET.SubElement(component, "icon", type="stock").text = app_id
    entry = configparser.ConfigParser(interpolation=None)
    entry.read(Path(dest) / f"share/applications/{app_id}.desktop")
    categories = ET.SubElement(component, "categories")
    for category in entry["Desktop Entry"]["Categories"].split(";"):
        if category:
            ET.SubElement(categories, "category").text = category
ET.SubElement(component, "id").text = app_id
ET.SubElement(component, "metadata_license").text = "CC0-1.0"
ET.SubElement(component, "project_license").text = license_id
ET.SubElement(component, "name").text = app_id.split(".")[-1]
ET.SubElement(component, "summary").text = summary
ET.SubElement(component, "url", type="homepage").text = url
ET.SubElement(ET.SubElement(component, "provides"), "binary").text = command
ET.SubElement(ET.SubElement(component, "releases"), "release", version=version, date=date)
path = Path(dest) / "share/app-info/xmls" / f"{app_id}.xml.gz"
path.parent.mkdir(parents=True)
path.write_bytes(gzip.compress(ET.tostring(tree, encoding="utf-8", xml_declaration=True), mtime=0))

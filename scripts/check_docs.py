"""Validate relative Markdown links and branding SVG files."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
errors = []
for file in sorted(root.rglob("*.md")):
    if ".git" in file.parts:
        continue
    for target in re.findall(r"\]\(([^\s)]+)\)", file.read_text(encoding="utf-8")):
        if target.startswith("#") or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            continue
        path = (file.parent / target.split("#", 1)[0]).resolve()
        if not path.is_relative_to(root) or not path.exists():
            errors.append(f"{file.relative_to(root)}: {target}")
for file in sorted((root / "assets" / "branding").glob("*.svg")):
    ET.parse(file)
if errors:
    raise SystemExit("\n".join(errors))
print("Documentation paths and branding SVG markup passed.")

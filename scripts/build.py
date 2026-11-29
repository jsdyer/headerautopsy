#!/usr/bin/env python3
"""Build this dependency-free static GitHub Pages site."""
from pathlib import Path
import json
from example_pages import publish_examples
from shutil import copytree, rmtree

root = Path(__file__).resolve().parents[1]
output = root / "dist"
if output.exists():
    rmtree(output)
copytree(root / "web", output)
publish_examples(output, root, json.loads((root / "tool.json").read_text()))
(output / ".nojekyll").touch()
print("Built", output.relative_to(root))

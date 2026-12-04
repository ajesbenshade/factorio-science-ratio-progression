#!/usr/bin/env python3
import base64
import json
from pathlib import Path
import zlib

ROOT = Path(__file__).resolve().parents[1]
BLUEPRINTS = ROOT / "blueprints"


def decode_blueprint(path: Path) -> dict:
    encoded = path.read_text(encoding="utf-8").strip()
    if not encoded.startswith("0"):
        raise ValueError(f"{path.name}: Factorio blueprint strings must start with 0")
    return json.loads(zlib.decompress(base64.b64decode(encoded[1:])))


def inventory(node: dict) -> list[dict]:
    if "blueprint" in node:
        blueprint = node["blueprint"]
        return [{
            "label": blueprint.get("label") or "Untitled blueprint",
            "entities": len(blueprint.get("entities", [])),
        }]
    if "blueprint_book" in node:
        return inventory(node["blueprint_book"])
    return [
        item
        for entry in node.get("blueprints", [])
        for item in inventory(entry)
    ]


def build_manifest() -> list[dict]:
    result = []
    for path in sorted(BLUEPRINTS.glob("*.txt")):
        decoded = decode_blueprint(path)
        leaves = inventory(decoded)
        root = decoded.get("blueprint_book") or decoded.get("blueprint") or {}
        result.append({
            "file": path.relative_to(ROOT).as_posix(),
            "label": root.get("label") or "Blueprint",
            "blueprints": len(leaves),
            "entities": sum(item["entities"] for item in leaves),
            "samples": [item["label"] for item in leaves[:6]],
        })
    return result


if __name__ == "__main__":
    manifest = build_manifest()
    (BLUEPRINTS / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote manifest for {len(manifest)} blueprint files")

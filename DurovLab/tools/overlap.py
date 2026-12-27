#!/usr/bin/env python3
"""Compare exact Lottie tracks against the original contest document (no rendering)."""
from collections import defaultdict
from pathlib import Path
import argparse
import csv
import hashlib
import json


def paths(items):
    for item in items:
        if item.get("ty") == "sh":
            yield item["ks"]
        if item.get("ty") == "gr":
            yield from paths(item["it"])


def digest(track):
    text = json.dumps(track, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).digest()


def tracks(layer):
    result = defaultdict(set)
    for shape in paths(layer.get("shapes", [])):
        key = digest(shape["k"])
        result["paths"].add(key)
        if shape.get("a") == 1:
            result["morphs"].add(key)
    for prop, value in layer.get("ks", {}).items():
        if isinstance(value, dict) and value.get("a") == 1 and "k" in value:
            result["transforms"].add(digest([prop, value["k"]]))
    return result


def merged(layers):
    values = defaultdict(set)
    for layer in layers:
        for category, fingerprints in tracks(layer).items():
            values[category].update(fingerprints)
    return values


def compare(source, out):
    reference = json.loads((source / "contest435.json").read_bytes())
    base = reference["layers"]
    basis = merged(base)
    documents = {}
    for file in sorted(source.glob("[0-9][0-9][0-9].json")):
        doc = json.loads(file.read_bytes())
        flat = doc["layers"] + [layer for asset in doc.get("assets", []) for layer in asset.get("layers", [])]
        documents[file.stem] = merged(flat)
    out.mkdir(exist_ok=True, parents=True)
    with (out / "shared_tracks.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["document", *basis])
        writer.writerow(["contest435", *(len(value) for value in basis.values())])
        for name, obj in documents.items():
            writer.writerow([name, *(len(obj[k] & v) for k, v in basis.items())])
    with (out / "shared_by_layer.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["contest_layer", "kind", "unique_tracks", "files_any", "files_all"])
        for layer in base:
            for kind, keys in tracks(layer).items():
                hits = [len(obj[kind] & keys) for obj in documents.values()]
                writer.writerow([layer["nm"], kind, len(keys), sum(x > 0 for x in hits), hits.count(len(keys))])

    # Compare the document with the most identical animated path tracks, layer by layer.
    nearest = max(documents, key=lambda name: len(documents[name]["morphs"] & basis["morphs"]))
    doc = json.loads((source / (nearest + ".json")).read_bytes())
    result = {
        "nearest_by_identical_morphs": nearest,
        "modified_top_level_keys": changed_keys(reference, doc),
        "same_layer_order_and_parents": layout(reference) == layout(doc),
    }
    if result["same_layer_order_and_parents"]:
        result["layers"] = [
            dict(name=a["nm"], modified=changed_keys(a, b),
                 changed_paths=len(tracks(a)["paths"] - tracks(b)["paths"]))
            for a, b in zip(base, doc["layers"])
        ]
    (out / "nearest.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")


def changed_keys(a, b):
    return sorted(k for k in a.keys() | b.keys() if k not in a or k not in b or a[k] != b[k])


def layout(doc):
    return [[layer.get(k) for k in ("ind", "nm", "ty", "parent")] for layer in doc["layers"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.pack, args.output)

#!/usr/bin/env python3
"""Fetch DurovSkins for private study. Only public metadata and Telegram CDN."""
import argparse
import base64
import concurrent.futures
import gzip
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path
from urllib.parse import urlsplit


def fetch(url):
    result = subprocess.run(
        ["curl", "--disable", "--fail", "--silent", "--max-time", "45",
         "--retry", "2", "--max-filesize", "2000000", "--proto", "=https",
         "--header", "Accept-Encoding: identity", url],
        stdout=subprocess.PIPE,
    )
    if result.returncode:
        raise RuntimeError(f"curl exited with {result.returncode} for {url.split('?')[0]}")
    return result.stdout


def document_id(file_unique_id):
    """Decode the document variant of TDLib's public unique file ID."""
    stream = iter(base64.urlsafe_b64decode(file_unique_id + "=="))
    data = bytearray()
    for byte in stream:
        if byte == 0:
            data.extend(bytes(next(stream)))
        else:
            data.append(byte)
    tag, identifier = struct.unpack("<iq", data)
    if tag != 2 or identifier <= 0:
        raise ValueError("Unexpected Telegram document ID")
    return str(identifier)


def download(root, label, identifier):
    url = f"https://t.me/i/emoji/{identifier}.json"
    dest = root / "tgs" / (label + ".tgs")
    raw = root / "pack" / (label + ".json")
    if dest.exists():
        payload = dest.read_bytes()
    else:
        meta = json.loads(fetch(url))
        cdn = urlsplit(meta["emoji"])
        if (meta["type"] != "tgs" or cdn.scheme != "https" or
                not re.fullmatch(r"cdn[0-9]+\.telesco\.pe", cdn.netloc) or
                cdn.path != "/file/sticker.tgs"):
            raise ValueError(f"Unexpected media type or hostname for {label}")
        payload = fetch(meta["emoji"])
    data = gzip.decompress(payload)
    if not json.loads(data).get("layers"):
        raise ValueError(f"Invalid Lottie data for {label}")
    if raw.exists() and raw.read_bytes() != data:
        raise ValueError(f"Existing JSON differs from Telegram for {label}")
    if not dest.exists():
        dest.write_bytes(payload)
    if not raw.exists():
        raw.write_bytes(data)
    return dict(label=label, document_id=identifier, source=url,
                bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest(),
                json_sha256=hashlib.sha256(data).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    root = args.folder
    for name in ("tgs", "pack"):
        (root / name).mkdir(parents=True, exist_ok=True)
    index = root / "twpack.json"
    if not index.exists():
        data = fetch("https://teleweb.app/api/stickers/DurovSkins")
        if json.loads(data).get("name") != "DurovSkins":
            raise ValueError("Unexpected set")
        index.write_bytes(data)
    items = json.loads(index.read_bytes())["stickers"]
    ids = [document_id(item["id"]) for item in items if item["kind"] == "tgs"]
    if len(ids) != 112 or len(ids) != len(items) or len(set(ids)) != len(items):
        raise ValueError("Pack has changed: check metadata before continuing")
    # The public post https://t.me/contest/435 contains a separate example.
    jobs = [("contest435", "5424698365210297589")]
    jobs.extend((f"{n:03d}", identifier) for n, identifier in enumerate(ids, 1))
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(download, root, label, identifier) for label, identifier in jobs]
        rows = [future.result() for future in futures]
    manifest = root / "telegram_manifest.json"
    if manifest.exists():
        if json.loads(manifest.read_bytes()) != rows:
            raise ValueError("Sources differ from the stored manifest. Compare in a new folder.")
    else:
        manifest.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"Verified {len(ids)} DurovSkins and one separate contest document.")


if __name__ == "__main__":
    main()

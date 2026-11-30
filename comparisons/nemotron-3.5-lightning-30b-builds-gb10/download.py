#!/usr/bin/env python3
"""Download pinned Nemotron checkpoints and verify Hub file sizes and digests."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
from huggingface_hub import snapshot_download

PINS = {
    "nvidia": ("nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4", "bee7596271d1495f6992ae224aefde4410e816b8"),
    "bf16": ("nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16", "a9904d24bcc1d289a1950fa9d2b978c47cf903b9"),
}
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--models", type=Path, default=Path.home()/"models")
p.add_argument("--out", type=Path, required=True)
p.add_argument("--only", nargs="+", choices=PINS, default=list(PINS))
a = p.parse_args()
result = {}
for name in a.only:
    repo, revision = PINS[name]
    with urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true") as response:
        metadata = json.load(response)
    assert metadata["sha"] == revision
    files = [f for f in metadata["siblings"] if f["rfilename"].endswith((".json", ".safetensors", ".jinja", ".txt", ".model")) or f["rfilename"] == "LICENSE"]
    target = a.models/f"nemotron35-30b-{name}-{revision[:12]}"
    snapshot_download(repo, revision=revision, local_dir=target, allow_patterns=[f["rfilename"] for f in files], max_workers=4)
    audit = []
    for f in files:
        path = target/f["rfilename"]
        digest = hashlib.sha256()
        git_digest = hashlib.sha1(f'blob {path.stat().st_size}\0'.encode())
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(8 << 20), b""):
                digest.update(block)
                git_digest.update(block)
        expected = f.get("lfs", {}).get("sha256")
        assert path.stat().st_size == f["size"], f["rfilename"]
        assert digest.hexdigest() == expected if expected else git_digest.hexdigest() == f["blobId"], f["rfilename"]
        audit.append({"file": f["rfilename"], "size_bytes": path.stat().st_size, "sha256": digest.hexdigest(), "hub_lfs_sha256": expected, "hub_git_blob": f["blobId"]})
    result[name] = {"repo": repo, "revision": revision, "directory": target.name, "files": audit}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"verified": name, "revision": revision, "bytes": sum(f["size_bytes"] for f in audit)}), flush=True)

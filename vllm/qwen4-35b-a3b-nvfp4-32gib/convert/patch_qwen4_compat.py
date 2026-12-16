#!/usr/bin/env python3
"""Build a zero-remote-code stock vLLM 0.35.0 / SGLang 1.0.0 checkpoint for Qwen4-35B-A3B.

Copies byte-identical safetensors weights from the pinned upstream commit, patches
config.json to the native qwen4_exp / Qwen4ExpForConditionalGeneration identifiers
already built into stock vLLM 0.35.0 and SGLang 1.0.0, and promotes the upstream
repo's official tokenizer-compat/ files to the root so AutoConfig and AutoTokenizer
load with trust_remote_code=False and zero .py files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download
from transformers import AutoConfig, AutoTokenizer

COMPAT_TOKENIZER_FILES = (
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
    "merges.txt",
    "chat_template.jinja",
)

ROOT_META_FILES = (
    "config.json",
    "generation_config.json",
    "hf_quant_config.json",
    "model.safetensors.index.json",
    "LICENSE",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source-repo", required=True)
    ap.add_argument("--source-revision", required=True)
    ap.add_argument("--target-repo", required=True)
    ap.add_argument("--work-dir", type=Path, required=True)
    ap.add_argument("--upload", action="store_true")
    args = ap.parse_args()

    src_dir = args.work_dir / "src"
    out_dir = args.work_dir / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    allow_patterns = [
        "*.safetensors",
        "model.safetensors.index.json",
        "config.json",
        "generation_config.json",
        "hf_quant_config.json",
        "LICENSE",
        "tokenizer-compat/*",
    ]
    print(f"Downloading pinned source {args.source_repo}@{args.source_revision} ...")
    snapshot_download(
        repo_id=args.source_repo,
        revision=args.source_revision,
        local_dir=str(src_dir),
        allow_patterns=allow_patterns,
    )

    # Hard-link byte-identical safetensors shards
    st_files = sorted(src_dir.glob("*.safetensors"))
    assert st_files, "No safetensors files downloaded"
    for st in st_files:
        dst = out_dir / st.name
        if dst.exists():
            dst.unlink()
        os.link(st, dst)

    # Copy non-config root metadata
    for fn in ROOT_META_FILES:
        if fn == "config.json":
            continue
        p = src_dir / fn
        if p.exists():
            shutil.copy2(p, out_dir / fn)

    # Promote official tokenizer-compat/ files to root
    compat_dir = src_dir / "tokenizer-compat"
    for fn in COMPAT_TOKENIZER_FILES:
        p = compat_dir / fn
        assert p.exists(), f"Missing {p}"
        shutil.copy2(p, out_dir / fn)

    # Patch config.json to native qwen4_exp identifiers
    cfg = json.loads((src_dir / "config.json").read_text())
    cfg["model_type"] = "qwen4_exp"
    cfg["architectures"] = ["Qwen4ExpForConditionalGeneration"]
    if isinstance(cfg.get("text_config"), dict):
        cfg["text_config"]["model_type"] = "qwen4_exp_text"
    if isinstance(cfg.get("vision_config"), dict):
        cfg["vision_config"]["model_type"] = "qwen4_exp_vision"
    cfg.pop("auto_map", None)
    (out_dir / "config.json").write_text(json.dumps(cfg, indent=2) + "\n")

    # Verify zero .py files
    py_files = list(out_dir.rglob("*.py"))
    assert not py_files, f"Unexpected .py files: {py_files}"

    # Verify AutoConfig + AutoTokenizer with trust_remote_code=False
    ac = AutoConfig.from_pretrained(str(out_dir), trust_remote_code=False)
    tok = AutoTokenizer.from_pretrained(str(out_dir), trust_remote_code=False)
    print(f"Verified trust_remote_code=False: config={type(ac).__name__} ({ac.model_type}), tokenizer={type(tok).__name__} ({len(tok)} tokens)")

    # Write neutral README.md model card
    card = f"""---
base_model: {args.source_repo}
license: apache-2.0
---

# {args.target_repo}

Compatibility repackaging of [`{args.source_repo}`](https://huggingface.co/{args.source_repo}) at pinned revision `{args.source_revision}` for stock `vLLM 0.35.0` and stock `SGLang 1.0.0` with `trust_remote_code=False`.

## Exact changes from upstream

- **Weights:** Byte-identical hard copy of all `{len(st_files)}` `.safetensors` shards and `model.safetensors.index.json` (zero weight modifications).
- **`config.json`:** Renamed `model_type` (`qwen4_moe` -> `qwen4_exp`), `architectures` (`Qwen4MoeForConditionalGeneration` -> `Qwen4ExpForConditionalGeneration`), `text_config.model_type` (`qwen4_moe_text` -> `qwen4_exp_text`), and `vision_config.model_type` (`qwen4_moe_vision` -> `qwen4_exp_vision`) to match the native model registration built into stock `vLLM 0.35.0` and `SGLang 1.0.0`.
- **Tokenizer:** Promoted the upstream repository's official `tokenizer-compat/` files (`tokenizer.json`, `tokenizer_config.json`, `vocab.json`, `merges.txt`, `chat_template.jinja`) to the repository root and omitted custom `.py` files so no remote code execution is required.
"""
    (out_dir / "README.md").write_text(card)

    if args.upload:
        api = HfApi()
        api.create_repo(repo_id=args.target_repo, repo_type="model", exist_ok=True)
        print(f"Uploading {out_dir} -> {args.target_repo} ...")
        api.upload_folder(
            repo_id=args.target_repo,
            repo_type="model",
            folder_path=str(out_dir),
            commit_message=f"Publish stock vLLM 0.35.0 / SGLang 1.0.0 compat checkpoint from {args.source_repo}@{args.source_revision[:12]}",
        )
        info = api.model_info(args.target_repo)
        print(f"UPLOADED {args.target_repo} @ {info.sha}")


if __name__ == "__main__":
    main()

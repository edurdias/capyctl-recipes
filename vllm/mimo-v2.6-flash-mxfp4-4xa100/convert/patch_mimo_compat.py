#!/usr/bin/env python3
"""Build a zero-remote-code stock vLLM 0.35.0 / SGLang 1.0.0 checkpoint for MiMo-V2.6-Flash-RL.

Copies byte-identical text + MTP safetensors shards from the pinned upstream commit,
patches config.json to model_type="mimo_v2_flash" and removes auto_map, and omits
all custom .py files so AutoConfig and AutoTokenizer load with trust_remote_code=False.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download
from transformers import AutoConfig, AutoTokenizer

ROOT_FILES = (
    "chat_template.jinja",
    "config.json",
    "generation_config.json",
    "merges.txt",
    "model.safetensors.index.json",
    "preprocessor_config.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source-repo", default="XiaomiMiMo/MiMo-V2.6-Flash-RL")
    ap.add_argument("--source-revision", default="9ab15d2b55a7c40b0886b26ca22ef3b52f1d9f92")
    ap.add_argument("--target-repo", default="shardiolabs/MiMo-V2.6-Flash-RL-MXFP4")
    ap.add_argument("--work-dir", type=Path, required=True)
    ap.add_argument("--upload", action="store_true")
    args = ap.parse_args()

    src_dir = args.work_dir / "src"
    out_dir = args.work_dir / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    allow_patterns = [
        "model_pp0_ep*_shard0.safetensors",
        "model_mtp.safetensors",
        *ROOT_FILES,
    ]
    print(f"Downloading pinned source {args.source_repo}@{args.source_revision} ...")
    snapshot_download(
        repo_id=args.source_repo,
        revision=args.source_revision,
        local_dir=str(src_dir),
        allow_patterns=allow_patterns,
    )

    st_files = sorted(src_dir.glob("*.safetensors"))
    assert len(st_files) == 65, f"Expected 65 safetensors files, got {len(st_files)}"
    for st in st_files:
        dst = out_dir / st.name
        if dst.exists():
            dst.unlink()
        os.link(st, dst)

    for fn in ROOT_FILES:
        if fn == "config.json":
            continue
        p = src_dir / fn
        assert p.exists(), f"Missing {p}"
        shutil.copy2(p, out_dir / fn)

    cfg = json.loads((src_dir / "config.json").read_text())
    cfg["model_type"] = "mimo_v2_flash"
    cfg.pop("auto_map", None)
    (out_dir / "config.json").write_text(json.dumps(cfg, indent=2) + "\n")

    py_files = list(out_dir.rglob("*.py"))
    assert not py_files, f"Unexpected .py files: {py_files}"

    ac = AutoConfig.from_pretrained(str(out_dir), trust_remote_code=False)
    tok = AutoTokenizer.from_pretrained(str(out_dir), trust_remote_code=False)
    print(f"Verified trust_remote_code=False: config={type(ac).__name__} ({ac.model_type}), tokenizer={type(tok).__name__} ({len(tok)} tokens)")

    card = f"""---
base_model: {args.source_repo}
license: mit
---

# {args.target_repo}

Compatibility repackaging of [`{args.source_repo}`](https://huggingface.co/{args.source_repo}) at pinned revision `{args.source_revision}` for stock `vLLM 0.35.0` and stock `SGLang 1.0.0` with `trust_remote_code=False`.

## Exact changes from upstream

- **Weights:** Byte-identical hard copy of all 64 text MXFP4/FP8 shards (`model_pp0_ep0_shard0.safetensors`..`model_pp0_ep63_shard0.safetensors`), `model_mtp.safetensors`, and `model.safetensors.index.json` (zero weight modifications).
- **`config.json`:** Changed `model_type` from `mimo_v2` to `mimo_v2_flash` and removed `auto_map` so `transformers`, stock `vLLM 0.35.0`, and stock `SGLang 1.0.0` load the configuration natively without executing `configuration_mimo_v2.py`.
- **Files omitted:** Excluded `configuration_mimo_v2.py`, `modeling_mimo_v2.py`, `dflash/`, `audio_tokenizer/`, and media documentation files.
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

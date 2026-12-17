#!/usr/bin/env python3
"""Prepare exact Nemotron-template inputs with the canonical comparison helper."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import uuid


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def prepare(tokenizer, cb, target, seed):
    def count(messages):
        ids = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True)
        return len(ids["input_ids"] if hasattr(ids, "keys") else ids)
    low, high = 0, 4096
    while count(cb.context_messages(high, seed)) < target:
        high *= 2
    while low + 1 < high:
        middle = (low + high) // 2
        if count(cb.context_messages(middle, seed)) <= target:
            low = middle
        else:
            high = middle
    messages = cb.context_messages(low, seed)
    document, request = messages[0]["content"].rsplit("\n\n", 1)
    # Nemotron retokenizes the document/padding boundary: the first " a"
    # adds two tokens, not one. Measure the whole template after each adjustment.
    for separator in ("", "!", "\n"):
        messages[0]["content"] = document + separator + "\n\n" + request
        amount = target - count(messages)
        for _ in range(4):
            if amount < 0:
                break
            messages[0]["content"] = document + separator + " a" * amount + "\n\n" + request
            actual = count(messages)
            if actual == target:
                return messages, actual
            amount += target - actual
    raise ValueError(f"Exact Nemotron chat-template padding failed at {target}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkpoint", required=True, type=Path)
    p.add_argument("--suite-root", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--max-context", type=int, default=110000)
    a = p.parse_args()
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(a.checkpoint, local_files_only=True)
    cb = load("canonical_bench", a.suite_root / "tools/shardiolabs-bench/shardiolabs_bench.py")
    # The canonical helper's one-token padding assumption does not hold here.
    result = {"tokenizer": "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4@bee7596271d1495f6992ae224aefde4410e816b8", "chat_template_sha256": hashlib.sha256((a.checkpoint / "chat_template.jinja").read_bytes()).hexdigest(), "thinking": "chat-template default; no override", "levels": {}, "long": {}}
    for target, concurrency in ((24000, 1), (24000, 4), (8000, 1), (32000, 1), (64000, 1), (110000, 1)):
        if target > a.max_context:
            continue
        rounds = []
        for _ in range(3):
            rows = []
            for _ in range(concurrency):
                seed = uuid.uuid4().int
                messages, count = prepare(tokenizer, cb, target, seed)
                rows.append({"id": f"{target}-{seed}", "messages": messages, "token_count": count, "seed": str(seed), "messages_sha256": hashlib.sha256(json.dumps(messages, sort_keys=True).encode()).hexdigest()})
            rounds.append(rows)
        result["levels" if target == 24000 else "long"][str(concurrency) if target == 24000 else str(target)] = rounds
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result) + "\n")
    manifest = {k: v for k, v in result.items() if k not in ("levels", "long")}
    for section in ("levels", "long"):
        manifest[section] = {key: [[{k: v for k, v in row.items() if k != "messages"} for row in rows] for rows in rounds] for key, rounds in result[section].items()}
    a.out.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"prepared_targets": [int(k) for k in result["long"]] + [24000], "rounds": 3}))


if __name__ == "__main__":
    main()

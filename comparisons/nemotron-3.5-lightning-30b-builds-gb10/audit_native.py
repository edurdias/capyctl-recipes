#!/usr/bin/env python3
"""Require successful packed-NVFP4 execution for every selected native module."""
import argparse
import hashlib
import json
from pathlib import Path
import re

LAYOUTS = {"mamba_in":{"mamba_in"},"mamba_out":{"mamba_out"},"attention":{"attention"},"mamba":{"mamba_in","mamba_out"},"in_attention":{"mamba_in","attention"},"combined":{"mamba_in","mamba_out","attention"}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("log",type=Path)
    p.add_argument("--layout",required=True,choices=LAYOUTS)
    p.add_argument("--config",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a = p.parse_args()
    text = a.log.read_text()
    assert "NEMOTRON30-LOAD-DONE" in text,"Native short-prompt check did not complete"
    config = json.loads(a.config.read_text())
    expected = set()
    for layer,kind in enumerate(config["layers_block_type"]):
        if kind == "mamba":
            for projection,family in (("in_proj","mamba_in"),("out_proj","mamba_out")):
                if family in LAYOUTS[a.layout]:
                    expected.add((layer,projection))
        if kind == "attention" and "attention" in LAYOUTS[a.layout]:
            expected.update((layer,projection) for projection in ("qkv_proj","o_proj"))
    records,outputs = [],[]
    for line in text.splitlines():
        for marker,target in (("NEMOTRON30-NATIVE-DENSE ",records),("NEMOTRON30-LOAD-OUTPUT ",outputs)):
            if marker in line:
                target.append(json.JSONDecoder().raw_decode(line.split(marker,1)[1])[0])
    found = {}
    for record in records:
        match = re.search(r"\.layers\.(\d+)\.mixer\.(\w+)$",record["prefix"] or "")
        if not match:
            continue
        key = (int(match[1]),match[2])
        if key not in expected:
            continue
        assert record["successful_apply"] and record["is_w4a16_nvfp4"],record
        assert "marlin" in record["kernel"].lower(),record
        assert record["weight_dtype"] in ("torch.int32","torch.uint8"),record
        found[key] = record
    assert set(found) == expected,{"missing":sorted(expected-set(found)),"found":sorted(found)}
    dtype = re.search(r"kv_cache_dtype=(torch\.[a-z0-9_]+)",text) or re.search(r"KV Cache[^\n]*dtype: (torch\.[a-z0-9_]+)",text)
    assert dtype is not None,"Actual KV dtype absent from log"
    assert dtype[1] == "torch.float8_e4m3fn",dtype[1]
    assert outputs,"Short-prompt output absent"
    report = {"passed":True,"layout":a.layout,"engine":next(iter(found.values()))["engine"],"executed_changed_fused_dense_modules":len(found),"records":[found[k] for k in sorted(found)],"lmcache":"off; no connector configured","requested_kv_dtype":"fp8_e4m3","actual_kv_dtype":dtype[1],"short_prompt_completed":True,"outputs":outputs,"private_log_sha256":hashlib.sha256(a.log.read_bytes()).hexdigest(),"qualification":"load and one short native completion only; not speed, quality, long context or state qualification"}
    a.out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("records","outputs")}),flush=True)

if __name__ == "__main__":
    main()

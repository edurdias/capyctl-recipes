#!/usr/bin/env python3
"""Convert selected Nemotron projections from pinned BF16; preserve all others."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import time
import torch
from safetensors import safe_open
from safetensors.torch import save_file
from weights import Reader, SOURCE_REVISION, NVIDIA_REVISION, MULTS, digest_tensor, family, fused_global_scale, headers, search, weight_reads

LAYOUTS = {"mamba_in":{"mamba_in"}, "mamba_out":{"mamba_out"}, "attention":{"attention"}, "mamba":{"mamba_in","mamba_out"}, "in_attention":{"mamba_in","attention"}, "combined":{"mamba_in","mamba_out","attention"}}

def audit(before_dir, after_dir, source_dir, changed):
    before, after, source = headers(before_dir), headers(after_dir), headers(source_dir)
    allowed = {base+s for base in changed for s in (".weight",".weight_scale",".weight_scale_2",".input_scale")}
    assert set(before)-set(after) == {b+".input_scale" for b in changed if b+".input_scale" in before}
    assert set(after)-set(before) == {b+s for b in changed for s in (".weight_scale",".weight_scale_2") if b+s not in before}
    preserved = Counter()
    for name, meta in before.items():
        if name in allowed:
            continue
        assert (meta["dtype"],meta["shape"]) == (after[name]["dtype"],after[name]["shape"]), name
        assert digest_tensor(before_dir,meta) == digest_tensor(after_dir,after[name]), name
        preserved[family(name)] += 1
    reader, original = Reader(after_dir), Reader(source_dir)
    reconstruction = []
    for base in changed:
        shape = source[base+".weight"]["shape"]
        assert source[base+".weight"]["dtype"] == "BF16", base
        assert after[base+".weight"]["dtype"] == "U8"
        assert after[base+".weight"]["shape"] == [shape[0],shape[1]//2]
        assert after[base+".weight_scale"]["dtype"] == "F8_E4M3"
        assert after[base+".weight_scale"]["shape"] == [shape[0],shape[1]//16]
        assert after[base+".weight_scale_2"]["dtype"] == "F32"
        for suffix in (".weight_scale",".weight_scale_2"):
            x = reader.get(base+suffix).float()
            assert torch.isfinite(x).all() and (x > 0).all(), base+suffix
        w = original.get(base+".weight").float()
        restored = reader.dequantize(base)
        assert torch.isfinite(restored).all(), base
        relative = ((restored-w).double().square().sum()/w.double().square().sum()).sqrt().item()
        reconstruction.append({"tensor":base+".weight","relative_error":relative})
        del w,restored
    return {"passed":True,"changed_matrices":len(changed),"byte_identical_preserved_tensors":dict(preserved),"tensor_payload_bytes":sum(m["data_offsets"][1]-m["data_offsets"][0] for m in after.values()),"source_reconstruction":reconstruction}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("layout",choices=LAYOUTS)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--base",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a = p.parse_args()
    assert not a.out.exists(), "Refusing to overwrite checkpoint"
    a.out.mkdir(parents=True)
    torch.set_num_threads(8)
    started = time.monotonic()
    source = Reader(a.source)
    changed = sorted(n[:-7] for n in headers(a.base) if n.endswith(".weight") and family(n) in LAYOUTS[a.layout])
    expected = sum({"mamba_in":23,"mamba_out":23,"attention":24}[f] for f in LAYOUTS[a.layout])
    assert len(changed) == expected, (len(changed),expected)
    errors, scales = [], {}
    for path in sorted(a.base.glob("*.safetensors")):
        with safe_open(path,framework="pt",device="cpu") as f:
            metadata = f.metadata()
            tensors = {n:f.get_tensor(n) for n in f.keys()}
        for base in changed:
            if base+".weight" not in tensors:
                continue
            w = source.get(base+".weight")
            with torch.inference_mode():
                packed, scale, global_scale, error = search(w,fused_global_scale(base+".weight",source,scales))
            tensors[base+".weight"] = packed.cpu()
            tensors[base+".weight_scale"] = scale.cpu()
            tensors[base+".weight_scale_2"] = global_scale.cpu()
            tensors.pop(base+".input_scale",None)
            errors.append({"tensor":base+".weight","relative_error":error})
            del w,packed,scale,global_scale
            print(f"converted {len(errors)}/{len(changed)} {base} rel={error:.6f}",flush=True)
        save_file(tensors,a.out/path.name,metadata=metadata)
        del tensors
    for path in a.base.iterdir():
        if path.is_file() and (path.suffix in (".json",".jinja",".txt",".model") or path.name == "LICENSE") and path.name not in ("config.json","hf_quant_config.json","model.safetensors.index.json"):
            shutil.copyfile(path,a.out/path.name)
    config = json.loads((a.base/"config.json").read_text())
    hf = json.loads((a.base/"hf_quant_config.json").read_text())
    for mapping in (config["quantization_config"]["quantized_layers"],hf["quantization"]["quantized_layers"]):
        for base in changed:
            mapping[base] = {"quant_algo":"W4A16_NVFP4","group_size":16}
    qc = config["quantization_config"]
    hf["producer"] = qc["producer"] = {"name":"keystone-pytorch","version":torch.__version__}
    for descriptor in (qc,hf["quantization"]):
        for field in ("ignore","exclude_modules"):
            if field in descriptor:
                descriptor[field] = [n for n in descriptor[field] if n not in changed]
    for group in qc["config_groups"].values():
        group["targets"] = [n for n in group["targets"] if n not in changed]
    qc["config_groups"]["keystone_w4a16"] = {"weights":{"dynamic":False,"num_bits":4,"type":"float","group_size":16},"input_activations":None,"targets":changed}
    for filename,data in (("config.json",config),("hf_quant_config.json",hf)):
        (a.out/filename).write_text(json.dumps(data,indent=2)+"\n")
    meta = headers(a.out)
    index = {"metadata":{"total_size":sum(m["data_offsets"][1]-m["data_offsets"][0] for m in meta.values())},"weight_map":{n:m["file"] for n,m in sorted(meta.items())}}
    (a.out/"model.safetensors.index.json").write_text(json.dumps(index,indent=2)+"\n")
    evidence = audit(a.base,a.out,a.source,changed)
    manifest = {
        "source":"nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16",
        "source_revision":SOURCE_REVISION,
        "base":"nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4",
        "base_revision":NVIDIA_REVISION,
        "layout":a.layout,
        "method":"PyTorch-only NVFP4 E2M1 packing; nearest-even; 16-weight blocks; 21 FP8-rounded block-MSE scale candidates; fresh BF16 projections",
        "software":{"torch":torch.__version__,"modelopt":"not imported or used; no installs"},
        "scale_multipliers":MULTS,
        "calibration":"weights only; W4A16; no new activation quantizers",
        "audit":evidence,
        "tensor_errors":errors,
        "weight_reads":weight_reads(a.out),
        "wall_seconds":time.monotonic()-started,
        "files":{p.name:{"bytes":p.stat().st_size,"sha256":hashlib.file_digest(p.open("rb"),"sha256").hexdigest()} for p in sorted(a.out.iterdir()) if p.is_file()},
    }
    (a.out/"conversion-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(evidence),flush=True)

if __name__ == "__main__":
    main()

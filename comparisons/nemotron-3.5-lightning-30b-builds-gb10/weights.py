#!/usr/bin/env python3
"""Bounded NVFP4 packing and stored-weight reconstruction using PyTorch only."""
import hashlib
import json
from pathlib import Path
import re
import struct
import torch
from safetensors import safe_open

SOURCE_REVISION = "a9904d24bcc1d289a1950fa9d2b978c47cf903b9"
NVIDIA_REVISION = "bee7596271d1495f6992ae224aefde4410e816b8"
MULTS = [0.60 + 0.025*i for i in range(21)]
LEVELS = [0., .5, 1., 1.5, 2., 3., 4., 6.]

def family(name):
    if name.startswith("mtp.") or ".mtp." in name:
        return "mtp"
    if ".mixer.in_proj." in name:
        return "mamba_in"
    if ".mixer.out_proj." in name:
        return "mamba_out"
    if re.search(r"\.mixer\.[qkvo]_proj\.", name):
        return "attention"
    if ".experts." in name:
        return "routed_experts"
    if ".shared_experts." in name:
        return "shared_experts"
    if name.startswith("lm_head."):
        return "head"
    if ".embeddings." in name:
        return "embedding"
    return "other"

def headers(directory):
    result = {}
    for path in sorted(Path(directory).glob("*.safetensors")):
        with path.open("rb") as stream:
            n = struct.unpack("<Q", stream.read(8))[0]
            metadata = json.loads(stream.read(n))
        for name, meta in metadata.items():
            if name != "__metadata__":
                assert name not in result, name
                result[name] = {**meta, "file": path.name, "header_bytes": n+8}
    return result

def digest_tensor(directory, meta):
    digest = hashlib.sha256()
    start, end = meta["data_offsets"]
    with (Path(directory)/meta["file"]).open("rb") as stream:
        stream.seek(meta["header_bytes"]+start)
        remaining = end-start
        while remaining:
            data = stream.read(min(8 << 20, remaining))
            if not data:
                raise EOFError(meta)
            digest.update(data)
            remaining -= len(data)
    return digest.hexdigest()

class Reader:
    def __init__(self, directory, device="cuda"):
        self.directory = Path(directory)
        self.meta = headers(directory)
        self.device = device
        self.open = {}

    def get(self, name):
        path = self.directory/self.meta[name]["file"]
        if path not in self.open:
            self.open[path] = safe_open(path, framework="pt", device="cpu")
        return self.open[path].get_tensor(name).to(self.device, copy=True)

    def dequantize(self, base):
        w = self.get(base+".weight")
        if w.dtype == torch.uint8:
            lut = torch.tensor(LEVELS+[-x for x in LEVELS], device=w.device)
            values = torch.stack((lut[(w & 15).long()], lut[(w >> 4).long()]), -1).flatten(-2)
            return values*self.get(base+".weight_scale").float().repeat_interleave(16, -1)*self.get(base+".weight_scale_2").float()
        if w.dtype == torch.float8_e4m3fn:
            return w.float()*self.get(base+".weight_scale").float()
        return w

def fused_global_scale(name, reader, cache):
    prefix, projection, _ = name.rsplit(".", 2)
    group = ("q_proj", "k_proj", "v_proj") if projection in ("q_proj", "k_proj", "v_proj") else (projection,)
    key = prefix+"."+group[0]
    if key not in cache:
        maxima = []
        for proj in group:
            w = reader.get(prefix+"."+proj+".weight")
            maxima.append(w.abs().amax().float())
            del w
        cache[key] = (torch.stack(maxima).amax()/(6*448)).clamp_min(1e-30)
    return cache[key]

def search(w, global_scale, chunk=65536):
    """Search FP8-rounded scales, then pack even E2M1 element into low nibble.

    No ModelOpt package is imported or installed. Scale search follows the Qwen
    comparison, with IEEE nearest-even midpoint handling for E2M1 codes.
    """
    w = w.float()
    blocks = w.reshape(-1, 16)
    packed = torch.empty((w.shape[0], w.shape[1]//2), dtype=torch.uint8, device=w.device)
    scales = torch.empty((len(blocks),), dtype=torch.float8_e4m3fn, device=w.device)
    levels = torch.tensor(LEVELS, device=w.device)
    mids = torch.tensor([.25,.75,1.25,1.75,2.5,3.5,5.], device=w.device)
    def codes(x):
        mag = x.abs().clamp(max=6)
        idx = torch.bucketize(mag.contiguous(), mids)
        tie = (idx < 7) & (mag == mids[idx.clamp(max=6)]) & (idx.remainder(2) == 1)
        return idx+tie.long()
    error = 0.
    for start in range(0, len(blocks), chunk):
        b = blocks[start:start+chunk]
        initial = b.abs().amax(-1)/(6*global_scale)
        best = torch.full_like(initial, float("inf"))
        chosen = torch.zeros_like(initial)
        for multiplier in MULTS:
            scale = (initial*multiplier).clamp(min=2**-9,max=448).to(torch.float8_e4m3fn).float()
            denom = (scale*global_scale)[:,None]
            x = b/denom
            rounded = torch.sign(x)*levels[codes(x)]
            err = (rounded*denom-b).square().sum(-1)
            take = err < best
            best = torch.where(take,err,best)
            chosen = torch.where(take,scale,chosen)
        x = b/(chosen*global_scale)[:,None]
        nib = codes(x).to(torch.uint8) | ((x < 0).to(torch.uint8) << 3)
        packed.view(-1,8)[start:start+len(b)] = nib[:,::2] | (nib[:,1::2] << 4)
        scales[start:start+len(b)] = chosen.to(torch.float8_e4m3fn)
        error += best.double().sum().item()
    return packed, scales.reshape(w.shape[0],w.shape[1]//16), global_scale.float().reshape(()), (error/w.double().square().sum().item())**.5

def weight_reads(directory):
    """Serialized batch-one payload estimate, not measured bandwidth or speed."""
    from collections import defaultdict
    by_family = defaultdict(float)
    for name, meta in headers(directory).items():
        kind = family(name)
        if kind in ("embedding", "mtp"):
            continue
        size = meta["data_offsets"][1]-meta["data_offsets"][0]
        by_family[kind] += size*(6/128 if kind == "routed_experts" else 1)
    return {"method":"[INFERENCE] serialized active tensor bytes/token; six of 128 routed experts; includes scales and small state, excludes embedding, MTP, activation/KV/state traffic and reuse", "by_family":dict(by_family), "total":sum(by_family.values())}

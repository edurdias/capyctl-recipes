#!/usr/bin/env python3
"""CPU-only NVFP4 format audit against known E2M1 codes, not engine qualification."""
import argparse
import json
from pathlib import Path
import tempfile
import torch
from safetensors.torch import save_file
from weights import Reader, search


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True,type=Path)
    a = p.parse_args()
    torch.set_num_threads(1)
    # Independent expected E2M1 codes: positive 0..7 and negative 9..15.
    # Negative zero has the same numeric value and is not required for packing.
    w = torch.tensor([[0,.5,1,1.5,2,3,4,6,0,-.5,-1,-1.5,-2,-3,-4,-6], [0]*16],dtype=torch.float32)
    expected = torch.tensor([[0x10,0x32,0x54,0x76,0x90,0xBA,0xDC,0xFE],[0]*8],dtype=torch.uint8)
    packed,scales,global_scale,error = search(w,torch.tensor(1.))
    assert torch.equal(packed,expected),(packed,expected)
    assert torch.equal(scales.float(),torch.tensor([[1.],[2**-9]])),scales
    assert global_scale.item() == 1. and error == 0.,error
    with tempfile.TemporaryDirectory(prefix="nemotron30-format-") as directory:
        save_file({"probe.weight":packed,"probe.weight_scale":scales,"probe.weight_scale_2":global_scale},Path(directory)/"model.safetensors")
        restored = Reader(directory,device="cpu").dequantize("probe")
        assert torch.equal(restored,w),(restored,w)
    report = {"passed":True,"method":"CPU synthetic known-code packing and safetensors reconstruction; not engine qualification","torch":torch.__version__,"device":"cpu","known_packed_bytes":packed.tolist(),"block_scales":scales.float().tolist(),"global_scale":global_scale.item(),"relative_error":error,"zero_block_finite":True,"new_installs":False}
    a.out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)

if __name__ == "__main__":
    main()

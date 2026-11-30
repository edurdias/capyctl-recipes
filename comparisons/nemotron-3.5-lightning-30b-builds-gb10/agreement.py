#!/usr/bin/env python3
"""Stored-weight next-token agreement against BF16, not engine qualification."""
import argparse
from collections import Counter
import gc
import hashlib
import json
from pathlib import Path
import time
import torch
from transformers import AutoTokenizer, GenerationConfig, NemotronHConfig, NemotronHForCausalLM
from weights import Reader, SOURCE_REVISION, NVIDIA_REVISION, LEVELS, family, fused_global_scale, search, weight_reads
from convert import LAYOUTS

def save(path, data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")

def key_for(name):
    return name.replace("model.","backbone.",1) if name.startswith("model.") else name

def assign(model, name, value, parameter=True):
    prefix, attr = name.rsplit(".",1)
    setattr(model.get_submodule(prefix),attr,torch.nn.Parameter(value,requires_grad=False) if parameter else value)

def load(model, reader):
    coverage = Counter()
    for index,name in enumerate([n for n,_ in model.named_parameters()]):
        parameter = model.get_parameter(name)
        key = key_for(name)
        if ".experts." in key and key.endswith((".up_proj",".down_proj")):
            prefix, proj = key.rsplit(".",1)
            value = torch.empty(tuple(parameter.shape),dtype=torch.bfloat16,device="cuda")
            for expert in range(value.shape[0]):
                value[expert] = reader.dequantize(f"{prefix}.{expert}.{proj}").to(torch.bfloat16)
                coverage[family(key+".weight")] += 1
        else:
            value = reader.dequantize(key[:-7]) if key.endswith(".weight") else reader.get(key)
            if value.dtype in (torch.float32,torch.float8_e4m3fn) and reader.meta[key]["dtype"] != "F32":
                value = value.to(torch.bfloat16)
            coverage[family(key)] += 1
        assert tuple(value.shape) == tuple(parameter.shape),(name,value.shape,parameter.shape)
        assert torch.isfinite(value).all(),name
        assign(model,name,value)
        del value,parameter
        if index % 50 == 0:
            print(f"loaded {index} parameters",flush=True)
    for name,_ in list(model.named_buffers()):
        value = reader.get(key_for(name))
        assign(model,name,value,False)
    assert not any(p.is_meta for p in model.parameters())
    assert not any(p.is_meta for p in model.buffers())
    return dict(coverage)

def patch(model, source, nvidia, selected):
    scales, errors = {}, []
    for name,_ in list(model.named_parameters()):
        key = key_for(name)
        kind = family(key)
        if kind not in {"mamba_in","mamba_out","attention"}:
            continue
        if kind in selected:
            w = source.get(key)
            packed,scale,global_scale,error = search(w,fused_global_scale(key,source,scales))
            lut = torch.tensor(LEVELS+[-x for x in LEVELS],device="cuda")
            value = torch.stack((lut[(packed & 15).long()],lut[(packed >> 4).long()]),-1).flatten(-2)
            value = value*scale.float().repeat_interleave(16,-1)*global_scale
            errors.append({"tensor":key,"relative_error":error})
            del w,packed,scale,global_scale
        else:
            value = nvidia.dequantize(key[:-7])
        assign(model,name,value.to(torch.bfloat16))
        del value
    return errors

def score(model, records):
    scored = []
    for i,r in enumerate(records):
        ids = torch.tensor([r["prompt_ids"]+r["answer_ids"][:-1]],device="cuda")
        logits = model(input_ids=ids,use_cache=False,logits_to_keep=len(r["answer_ids"])).logits
        assert torch.isfinite(logits).all(),r["id"]
        picked = logits[0].argmax(-1).tolist()
        mask = [a==b for a,b in zip(r["answer_ids"],picked,strict=True)]
        scored.append({"id":r["id"],"category":r["category"],"n":len(mask),"agree":sum(mask),"first_disagreement":next((j for j,ok in enumerate(mask) if not ok),len(mask)),"picked_ids":picked,"agreement_mask":mask})
        del ids,logits
        if (i+1)%10 == 0:
            print(f"scored {i+1}/{len(records)}",flush=True)
    return scored

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",required=True,type=Path)
    p.add_argument("--base",required=True,type=Path)
    p.add_argument("--results",required=True,type=Path)
    p.add_argument("--prompts",required=True,type=Path)
    p.add_argument("--max-tokens",type=int,default=64)
    p.add_argument("--variants",nargs="+",default=["nvidia","mamba_in","mamba_out","attention","in_attention","mamba","combined"],choices=["nvidia",*LAYOUTS])
    a = p.parse_args()
    a.results.mkdir(parents=True,exist_ok=True)
    torch.manual_seed(0)
    torch.set_num_threads(8)
    torch.compiler.set_stance("force_eager")
    # CUDA allocations on unified-memory systems are not fully bounded by the
    # systemd host-memory scope. Bound the caching allocator as well.
    total_cuda = torch.cuda.get_device_properties(0).total_memory
    cuda_budget = min(80 << 30, total_cuda - (32 << 30))
    torch.cuda.set_per_process_memory_fraction(cuda_budget / total_cuda)
    config = NemotronHConfig(**json.loads((a.source/"config.json").read_text()))
    config._attn_implementation = "sdpa"
    config._experts_implementation = "grouped_mm"
    source,nvidia = Reader(a.source),Reader(a.base)
    answers = a.results/"bf16-answers.json"
    with torch.inference_mode():
        if not answers.exists():
            with torch.device("meta"):
                model = NemotronHForCausalLM(config)
            model.eval()
            coverage = load(model,source)
            tokenizer = AutoTokenizer.from_pretrained(a.source,local_files_only=True)
            generation = GenerationConfig.from_pretrained(a.source,local_files_only=True)
            generation.do_sample = False
            generation.temperature = generation.top_p = generation.top_k = None
            generation.pad_token_id = tokenizer.pad_token_id or tokenizer.eos_token_id
            eos = generation.eos_token_id
            eos = set(eos if isinstance(eos,list) else [eos])
            records = []
            for prompt in json.loads(a.prompts.read_text())["prompts"]:
                text = tokenizer.apply_chat_template(prompt["messages"],tools=prompt.get("tools"),tokenize=False,add_generation_prompt=True,enable_thinking=False)
                inputs = tokenizer(text,add_special_tokens=False,return_tensors="pt").to("cuda")
                output = model.generate(**inputs,generation_config=generation,max_new_tokens=a.max_tokens,use_cache=True)
                answer = output[0,inputs["input_ids"].shape[1]:].tolist()
                end = next((i+1 for i,t in enumerate(answer) if t in eos),len(answer))
                records.append({"id":prompt["id"],"category":prompt["category"],"prompt_ids":inputs["input_ids"][0].tolist(),"answer_ids":answer[:end],"hit_cap":end==a.max_tokens and answer[end-1] not in eos})
                save(a.results/"bf16-answers.partial.json",{"records":records})
                print(f"generated {len(records)} BF16 diagnostic answers",flush=True)
                del inputs,output
            save(answers,{"source_revision":SOURCE_REVISION,"prompt_sha256":hashlib.sha256(a.prompts.read_bytes()).hexdigest(),"chat_template_sha256":hashlib.sha256((a.source/"chat_template.jinja").read_bytes()).hexdigest(),"enable_thinking":False,"max_tokens":a.max_tokens,"generation_batch_size":1,"note":"Fixed-length diagnostic continuation; not a quality/truncation gate. BF16 agreement is 100% by construction, not a separate rerun.","weight_coverage":coverage,"records":records})
            (a.results/"bf16-answers.partial.json").unlink()
            # Compare to the saved BF16 top-1 continuation, never a second
            # resident BF16 model. Rebuild NVIDIA from a fresh meta model.
            del model
        gc.collect()
        torch.cuda.empty_cache()
        available = next(int(line.split()[1]) * 1024 for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:"))
        print(json.dumps({"phase":"before_nvidia_reconstruction","mem_available_bytes":available,"cuda_allocated_bytes":torch.cuda.memory_allocated(),"cuda_reserved_bytes":torch.cuda.memory_reserved(),"cuda_allocator_budget_bytes":cuda_budget}),flush=True)
        if available < 96 << 30:
            raise RuntimeError("Less than 96 GiB available after releasing BF16; refusing reconstruction")
        with torch.device("meta"):
            model = NemotronHForCausalLM(config)
        model.eval()
        records = json.loads(answers.read_text())["records"]
        coverage = load(model,nvidia)
        reads = weight_reads(a.base)
        for variant in a.variants:
            started = time.monotonic()
            errors = patch(model,source,nvidia,LAYOUTS.get(variant,set()))
            scored = score(model,records)
            n,k = sum(r["n"] for r in scored),sum(r["agree"] for r in scored)
            # All converted projections are read once per token, including scales.
            changed = {e["tensor"][:-7] for e in errors}
            changed_tensor_names = {b+s for b in changed for s in (".weight",".weight_scale",".weight_scale_2",".input_scale")}
            before = sum(m["data_offsets"][1]-m["data_offsets"][0] for name,m in nvidia.meta.items() if name in changed_tensor_names)
            after = sum(source.meta[b+".weight"]["shape"][0]*source.meta[b+".weight"]["shape"][1]*9//16+4 for b in changed)
            report = {"variant":variant,"source_revision":SOURCE_REVISION,"nvidia_revision":NVIDIA_REVISION,"method":"BF16 reconstructed stored weights; Transformers SDPA/grouped experts; no activation quantization or inference engine; MTP inactive","bf16_answers_sha256":hashlib.sha256(answers.read_bytes()).hexdigest(),"weight_coverage":coverage,"searched_weights":errors,"summary":{"positions":n,"agree":k,"agreement":k/n,"by_category":{c:{"positions":sum(r["n"] for r in scored if r["category"]==c),"agree":sum(r["agree"] for r in scored if r["category"]==c)} for c in sorted({r["category"] for r in scored})}},"weight_reads":{"method":reads["method"],"total":reads["total"]-before+after,"saved_vs_nvidia":before-after},"seconds":time.monotonic()-started,"cuda_peak_allocated_bytes":torch.cuda.max_memory_allocated(),"software":{"torch":torch.__version__,"transformers":__import__("transformers").__version__},"records":scored}
            save(a.results/f"score-{variant}.json",report)
            print(json.dumps({"variant":variant,**report["summary"],"weight_reads":report["weight_reads"]}),flush=True)

if __name__ == "__main__":
    main()

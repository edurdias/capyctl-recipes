#!/usr/bin/env python3
"""Load a checkpoint in an approved engine, execute one short prompt, stop."""
import argparse
import json
import os
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("engine",choices=["vllm","sglang"])
    p.add_argument("--checkpoint",required=True)
    a = p.parse_args()
    assert os.getuid() != 0
    assert os.environ.get("NEMOTRON30_LOAD_ENGINE") == a.engine
    print("NEMOTRON30-LOAD-CONFIG "+json.dumps({"engine":a.engine,"checkpoint":Path(a.checkpoint).name,"lmcache":"off; no connector configured","kv_cache_dtype_requested":"fp8_e4m3","context_length":2048,"tp":1,"speculation":"off","purpose":"load-only short prompt; not speed or quality measurement"}),flush=True)
    if a.engine == "vllm":
        from vllm import LLM, SamplingParams
        llm = LLM(model=a.checkpoint,tensor_parallel_size=1,dtype="bfloat16",max_model_len=2048,gpu_memory_utilization=.65,kv_cache_memory_bytes=512 << 20,max_num_seqs=1,max_num_batched_tokens=2048,kv_cache_dtype="fp8_e4m3",enforce_eager=True,enable_prefix_caching=False,moe_backend="marlin",seed=0)
        try:
            outputs = llm.generate(["The capital of France is"],SamplingParams(temperature=0,max_tokens=16))
            print("NEMOTRON30-LOAD-OUTPUT "+json.dumps({"text":outputs[0].outputs[0].text,"token_ids":list(outputs[0].outputs[0].token_ids)}),flush=True)
        finally:
            llm.llm_engine.engine_core.shutdown()
    else:
        import sglang as sgl
        llm = sgl.Engine(model_path=a.checkpoint,host="localhost",tp_size=1,dtype="bfloat16",context_length=2048,max_total_tokens=4096,max_running_requests=1,mem_fraction_static=.45,kv_cache_dtype="fp8_e4m3",moe_runner_backend="marlin",mamba_ssm_dtype="float16",max_mamba_cache_size=8,disable_cuda_graph=True,random_seed=0,log_level="info")
        try:
            result = llm.generate("The capital of France is",{"temperature":0,"max_new_tokens":16})
            print("NEMOTRON30-LOAD-OUTPUT "+json.dumps({"text":result["text"],"finish_reason":result.get("meta_info",{}).get("finish_reason")}),flush=True)
        finally:
            llm.shutdown()
    print("NEMOTRON30-LOAD-DONE",flush=True)

if __name__ == "__main__":
    main()

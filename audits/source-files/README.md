# Published model source files

Audit date: **2026-12-02**. I audited the 48 published recipe deployments
(`{custom,llamacpp,sglang,tensorfold,vllm}/*/deployment.yaml`), not historical
comparison-run captures. **38 recipes pin a Hugging Face model source**;
one also pins a remote draft, for **39 source uses and 25 distinct repository /
revision pairs**. All 25 public, unauthenticated tree requests succeeded; none
was missing or gated at the file-list endpoint. Public listing does not prove
that a gated model's file contents can be fetched without authorization.

I added exact file allow-lists to three recipes:

- `sglang/gpt-oss-20b-32gib-gb10`
- `vllm/gpt-oss-20b-32gib-gb10`
- `vllm/gpt-oss-120b-gb10`

I left all other deployment fields and recipes unchanged, including four
pre-existing allow-lists. None of the six llama.cpp recipes pins a remote source:
they name local GGUF files, so there is no remote multi-quantization selection to
change in this audit. Custom Basal likewise names a local model.

**The corrected recipes still need a live run with CapyCTL fetching the source;
the campaign will do it.** This audit does not qualify runtime memory or engine
compatibility, and does not claim the live run has happened.

## How selection works

[ADR 0008](https://github.com/edurdias/capyctl/blob/e1cb124cb399e007e40f90ca7fd45dbbad252b94/docs/design/adr/0008-engine-installations-and-runtime-types.md)
defines the source's optional `files` list. The external form is
`model.source.huggingface.files`; these recipes use the equivalent tagged form
`model.source: {type: huggingface, repo: ..., revision: ..., files: [...]}`.

The implementation is [pattern_matches](https://github.com/edurdias/capyctl/blob/e1cb124cb399e007e40f90ca7fd45dbbad252b94/crates/capyctl-config/src/model_source.rs#L960-L991)
and the [fetch-plan filter](https://github.com/edurdias/capyctl/blob/e1cb124cb399e007e40f90ca7fd45dbbad252b94/crates/capyctl-agent/src/sources.rs#L1046-L1057):

- Patterns match the **whole, case-sensitive repository-root-relative filename**.
- `*` matches any run of characters, **including `/`**; `?` matches one character.
  There is no special recursive `**`, bracket character class, negation, or escape
  syntax. Other characters are literal. This is not shell pathname globbing.
- A literal `config.json` matches only the root file. `*.json` also matches
  `sub/config.json`. A bare directory name does not include its contents;
  `directory/*` does, including deeper descendants because `*` can match `/`.
- Lists are OR allow-lists. Missing or empty `files` includes every listed file.
- **No metadata is automatically included.** Configuration, generation config,
  tokenizer files, chat templates, processor/preprocessor files, model Python
  modules where required, and the safetensors index must survive the allow-list.

I used exact filenames for the changed sources. The lists include every shard
named by the top-level safetensors index, that index, `config.json`,
`generation_config.json`, `tokenizer.json`, `tokenizer_config.json`,
`special_tokens_map.json`, `chat_template.jinja`, `LICENSE`, and `USAGE_POLICY`.
There are no vision preprocessors in these two GPT-OSS sources. The vLLM
`o200k_base` vocabulary remains a separate, unchanged engine setup requirement.

## Loader evidence and accounting

[SGLang 0.5.21](https://github.com/sgl-project/sglang/blob/v0.5.21/python/sglang/srt/model_loader/loader.py#L487-L563)
and [vLLM 0.30.0](https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/model_executor/model_loader/default_loader.py#L165-L233)
glob root safetensors files without recursion, then filter duplicates using
`model.safetensors.index.json`. I fetched every available root index and recorded
its distinct weight filenames in [indexed-weight-files.json](indexed-weight-files.json).
For single-file exports without an index (Gemma 31B and the DFlash2 draft), the
sole root `model.safetensors` is the checkpoint. The RadixArk export's 206 weight
files are all named by its index: its unusual layer/expert and BF16/FP8 names
are not duplicate formats to exclude.

The MLX/TensorFold exports retain their indexed model shards. A separate bundled
MTP head is **not an unused duplicate**: the Nemotron and Qwen3.6 recipes use
`mtp-4bit.safetensors`. TensorFold's
[Nemotron loader](https://github.com/0xjiangjiang/tensorfold/blob/2f8e514b0b7d615df7c971627ce3c0fb7e55d93a/src/tensorfold/families/nemotron_h/model.py#L405-L434)
looks for this file beside the model and loads it in addition to the MLX model;
the [Qwen3.6 recipe](../../tensorfold/qwen3.6-35b-a3b-mlx-4bit-32gib-gb10/README.md)
identifies the same bundled draft. Inkling's [recipe](../../sglang/inkling-2-mini-shardiolabs-fp8-gb10/README.md)
uses its separate `mtp.safetensors` for DSpark. Clef decisions require the separate
`joint_head.safetensors` and `joint_head_config.json`; its existing exact allow-list
already retains both. I included these auxiliary heads in loaded weight bytes.
No weight alternatives remain unexplained in the saved listings.

The TensorFold source link above is an inspected implementation snapshot, not a
claim that the historical recipe's 0.6.5 package was re-audited byte-for-byte;
its `v0.6.5` tag was unavailable in that public mirror. The recipe evidence
establishes that these bundled heads are intentional, and I did not remove them.

**Total bytes** sums all API entries of type `file` (directories contribute zero).
**Loaded weight bytes** sums complete checkpoint shard files plus the intentional
auxiliary heads, not tensor payload lengths, resident memory, or GPU expansion.
**Fetched bytes after audit** includes selected metadata as well as weights and
respects existing allow-lists. For unchanged unfiltered sources it equals total
bytes, even when the repository also includes documentation or evaluation images:
non-runtime documentation alone is not a reason to add a pattern in this audit.

Each `<owner>--<model>--<revision>.json` preserves the dated tree listing, request
URL, pagination URLs, sizes, and public API response fields. Requests used
`https://huggingface.co/api/models/<repo>/tree/<revision>?recursive=1`, with no token,
and followed pagination when present. Index summaries record their resolve URL,
distinct shard names, and SHA-256 of the downloaded index normalized with Python
`json.dumps(index, indent=2) + "\n"`. Full tensor-to-shard maps are omitted to
avoid committing large redundant indexes. [decisions.json](decisions.json)
records per-recipe allow-lists, decisions and exact selected totals;
[recipes.json](recipes.json) and [draft-sources.json](draft-sources.json) record
all primary and draft source pins.

## Every pinned source

| Pinned source | Total repository bytes | Loaded weight bytes | Fetched bytes after audit | Patterns added? |
|---|---:|---:|---:|---|
| [`Qwen/Qwen3-4B@1cfa9a72`](Qwen--Qwen3-4B--1cfa9a7208912126459214e8b04321603b3df60c.json) | 8,060,926,626 | 8,044,982,000 | 8,060,926,626 | no pattern needed |
| [`RadixArk/Qwen3.8-Flash-Next-NVFP4@7b719225`](RadixArk--Qwen3.8-Flash-Next-NVFP4--7b719225242aacd3dbd3f9407468c2ee9a9d2594.json) | 135,253,622,894 | 135,195,303,851 | 135,253,622,894 | no pattern needed |
| [`TensorFold/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit@d9d758fb`](TensorFold--NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit--d9d758fb83953437f7263256b0d96157e2a348b8.json) | 18,544,234,457 | 18,527,064,363 | 18,544,234,457 | no pattern needed |
| [`TensorFold/Qwen3.6-35B-A3B-MLX-4bit-MTP@f84b054c`](TensorFold--Qwen3.6-35B-A3B-MLX-4bit-MTP--f84b054c5677b6e59bdb969ae61915b0983d68bb.json) | 20,904,565,638 | 20,877,599,118 | 20,904,565,638 | no pattern needed |
| [`TensorFold/Qwen3.8-Flash-Next-MLX-4bit-MTP@2b170fa6`](TensorFold--Qwen3.8-Flash-Next-MLX-4bit-MTP--2b170fa6309d5d1ee380b35636075fac7945f286.json) | 113,233,048,033 | 113,209,682,735 | 113,233,048,033 | no pattern needed |
| [`Vontra/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit@d9d758fb`](Vontra--NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit--d9d758fb83953437f7263256b0d96157e2a348b8.json) | 18,544,234,457 | 18,527,064,363 | 18,544,234,457 | no pattern needed |
| [`capyctl/FrogNano-4B-2609-MLX-4bit@f779b2f7`](capyctl--FrogNano-4B-2609-MLX-4bit--f779b2f71f8f87a1357f526a83e35be691a976cc.json) | 2,747,816,308 | 2,724,818,603 | 2,747,816,308 | no pattern needed |
| [`capyctl/Gemma-4-26B-A4B-NVFP4@241dbe07`](capyctl--Gemma-4-26B-A4B-NVFP4--241dbe0757d0fca815530e9216de6affb43565ff.json) | 17,923,318,370 | 17,881,255,628 | 17,923,318,370 | no pattern needed |
| [`capyctl/Inkling-2-Mini-NVFP4-FP8@f3a7d6f6`](capyctl--Inkling-2-Mini-NVFP4-FP8--f3a7d6f69777e2713adaffbda1460581b1dabf60.json) | 19,549,115,864 | 19,518,796,488 | 19,549,115,864 | no pattern needed |
| [`capyctl/Qwen3.6-35B-A3B-NVFP4@cb64dfd9`](capyctl--Qwen3.6-35B-A3B-NVFP4--cb64dfd952ed32865b3a7420d02d730522f498d8.json) | 23,017,328,697 | 22,983,929,120 | 23,017,311,391 | no; existing list retained |
| [`capyctl/Qwen3.8-27B-NVFP4@0ce7e69f`](capyctl--Qwen3.8-27B-NVFP4--0ce7e69f126b6b6f6fd2058373d9f81ec360adee.json) | 18,789,108,938 | 18,765,513,368 | 18,789,108,938 | no pattern needed |
| [`capyctl/Qwen3.8-27B-NVFP4@4a47ea5e`](capyctl--Qwen3.8-27B-NVFP4--4a47ea5eaf0bbc80ede6b392aa94e0dcc1980ab6.json) | 18,789,040,541 | 18,765,513,368 | 18,789,040,541 | no pattern needed |
| [`capyctl/clef-flash-NVFP4-FP8@1e72872e`](capyctl--clef-flash-NVFP4-FP8--1e72872e4c70b563038336637391e05704f2ccb4.json) | 10,649,653,524 | 10,629,483,072 | 10,649,628,691 | no; existing list retained |
| [`capyctl/gpt-oss-120b-MXFP4-FP8@628e2ca1`](capyctl--gpt-oss-120b-MXFP4-FP8--628e2ca15177aaea61dfe8cb4fbe1be9737129dc.json) | 64,328,496,997 | 64,297,890,408 | 64,328,425,385 | no; existing list retained |
| [`capyctl/gpt-oss-20b-MXFP4-FP8@66d5d29b`](capyctl--gpt-oss-20b-MXFP4-FP8--66d5d29bb56ebef0d24c0333b7646d058b581170.json) | 13,154,036,084 | 13,125,631,920 | 13,153,988,182 | no; existing list retained |
| [`google/gemma-4-31B-it-qat-w4a16-ct@52f3f65b`](google--gemma-4-31B-it-qat-w4a16-ct--52f3f65bc7a02d555763bc923bd1d9094898219d.json) | 23,297,596,043 | 23,265,352,448 | 23,297,596,043 | no pattern needed |
| [`incoai/Qwen3.6-35B-A3B-DFlash2@51ef7b69`](incoai--Qwen3.6-35B-A3B-DFlash2--51ef7b6923ad6c14cb1bb41c37a9041446496ab6.json) | 1,052,819,805 | 1,052,513,456 | 1,052,819,805 | no pattern needed |
| [`microsoft/FrogNano-4B-2609@b90468c1`](microsoft--FrogNano-4B-2609--b90468c11a913c1916b4542b4b7a530ec42024a4.json) | 9,342,825,729 | 9,319,820,920 | 9,342,825,729 | no pattern needed |
| [`nvidia/Gemma-4-26B-A4B-NVFP4@a19cfe00`](nvidia--Gemma-4-26B-A4B-NVFP4--a19cfe00be84568a6867111c9a68c9c44fdcffe6.json) | 18,825,679,760 | 18,788,485,588 | 18,825,679,760 | no pattern needed |
| [`nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4@bee75962`](nvidia--NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4--bee7596271d1495f6992ae224aefde4410e816b8.json) | 21,583,785,438 | 21,561,882,284 | 21,583,785,438 | no pattern needed |
| [`nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4@9838c915`](nvidia--NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4--9838c91537e6be21dec2f5276b784211a06fbeea.json) | 75,063,309,486 | 75,010,188,240 | 75,063,309,486 | no pattern needed |
| [`nvidia/Qwen3.6-35B-A3B-NVFP4@1355db6a`](nvidia--Qwen3.6-35B-A3B-NVFP4--1355db6a052410cfd62085d94b58866fd0f2c3c5.json) | 23,462,477,857 | 23,424,338,320 | 23,462,477,857 | no pattern needed |
| [`nvidia/Qwen3.8-27B-NVFP4@482ca0f3`](nvidia--Qwen3.8-27B-NVFP4--482ca0f3832238542f8f5295dde86b5f22711d80.json) | 21,945,291,730 | 21,921,697,280 | 21,945,291,730 | no pattern needed |
| [`openai/gpt-oss-120b@b5c939de`](openai--gpt-oss-120b--b5c939de8f754692c1647ca79fbf85e8c1e70f8a.json) | 195,764,040,609 | 65,248,893,184 | 65,276,850,729 | yes |
| [`openai/gpt-oss-20b@6cee5e81`](openai--gpt-oss-20b--6cee5e81ee83917806bbde320786a8fb61efebee.json) | 41,301,465,516 | 13,761,316,904 | 13,789,256,009 | yes |

## Measured case: fetched GPT-OSS 20B

[CapyCTL issue 332](https://github.com/edurdias/capyctl/issues/332) measured
41,301,465,516 fetched bytes and 41,273,504,288 counted weight bytes, while the
engine loaded the three root shards totaling 13,761,316,904 bytes. The unneeded
`metal/model.bin` and `original/model.safetensors` contributed 27,512,187,384
weight bytes and caused `checkpoint_unusable` before the engine started.

| Quantity | Before | After allow-list |
|---|---:|---:|
| Fetched bytes, including metadata | 41,301,465,516 (measured) | 13,789,256,009 (API-derived) |
| Checkpoint weight bytes | 41,273,504,288 (counted) | 13,761,316,904 (selected) |
| Engine-loaded checkpoint bytes | 13,761,316,904 | 13,761,316,904 |

The analogous GPT-OSS 120B source falls from 195,764,040,609 to
65,276,850,729 fetched bytes, retaining 65,248,893,184 checkpoint weight bytes.
Neither after value is presented as a new live measurement.

## Published recipe inventory

| Published recipe | Field | Pinned source | Decision |
|---|---|---|---|
| [sglang/clef-flash-shardiolabs-mixed-gb10](../../sglang/clef-flash-shardiolabs-mixed-gb10/deployment.yaml) | `model.source` | `capyctl/clef-flash-NVFP4-FP8@1e72872e4c70b563038336637391e05704f2ccb4` | existing allow-list retained; no new pattern needed |
| [sglang/frognano-4b-rtx4090](../../sglang/frognano-4b-rtx4090/deployment.yaml) | `model.source` | `microsoft/FrogNano-4B-2609@b90468c11a913c1916b4542b4b7a530ec42024a4` | no pattern needed |
| [sglang/gemma-4-26b-a4b-shardiolabs-nvfp4-gb10](../../sglang/gemma-4-26b-a4b-shardiolabs-nvfp4-gb10/deployment.yaml) | `model.source` | `capyctl/Gemma-4-26B-A4B-NVFP4@241dbe0757d0fca815530e9216de6affb43565ff` | no pattern needed |
| [sglang/gemma-4-26b-a4b-nvfp4-32gib-gb10](../../sglang/gemma-4-26b-a4b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/Gemma-4-26B-A4B-NVFP4@a19cfe00be84568a6867111c9a68c9c44fdcffe6` | no pattern needed |
| [sglang/gpt-oss-20b-32gib-gb10](../../sglang/gpt-oss-20b-32gib-gb10/deployment.yaml) | `model.source` | `openai/gpt-oss-20b@6cee5e81ee83917806bbde320786a8fb61efebee` | patterns added |
| [sglang/inkling-2-mini-shardiolabs-fp8-gb10](../../sglang/inkling-2-mini-shardiolabs-fp8-gb10/deployment.yaml) | `model.source` | `capyctl/Inkling-2-Mini-NVFP4-FP8@f3a7d6f69777e2713adaffbda1460581b1dabf60` | no pattern needed |
| [sglang/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10](../../sglang/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4@bee7596271d1495f6992ae224aefde4410e816b8` | no pattern needed |
| [sglang/nemotron-3.5-super-vl-120b-a12b-mtp-gb10](../../sglang/nemotron-3.5-super-vl-120b-a12b-mtp-gb10/deployment.yaml) | `model.source` | `nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4@9838c91537e6be21dec2f5276b784211a06fbeea` | no pattern needed |
| [sglang/qwen3-4b-gb10](../../sglang/qwen3-4b-gb10/deployment.yaml) | `model.source` | `Qwen/Qwen3-4B@1cfa9a7208912126459214e8b04321603b3df60c` | no pattern needed |
| [sglang/qwen3.6-35b-a3b-nvfp4-32gib-gb10](../../sglang/qwen3.6-35b-a3b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.6-35B-A3B-NVFP4@1355db6a052410cfd62085d94b58866fd0f2c3c5` | no pattern needed |
| [sglang/qwen3.8-27b-shardiolabs-nvfp4-gb10](../../sglang/qwen3.8-27b-shardiolabs-nvfp4-gb10/deployment.yaml) | `model.source` | `capyctl/Qwen3.8-27B-NVFP4@4a47ea5eaf0bbc80ede6b392aa94e0dcc1980ab6` | no pattern needed |
| [sglang/qwen3.8-27b-nvfp4-32gib-gb10](../../sglang/qwen3.8-27b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80` | no pattern needed |
| [sglang/qwen3.8-27b-nvfp4-dflash2-mix-gb10](../../sglang/qwen3.8-27b-nvfp4-dflash2-mix-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80` | no pattern needed |
| [sglang/qwen3.8-27b-nvfp4-gb10](../../sglang/qwen3.8-27b-nvfp4-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80` | no pattern needed |
| [sglang/qwen3.8-27b-nvfp4-mtp-eagle-gb10](../../sglang/qwen3.8-27b-nvfp4-mtp-eagle-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80` | no pattern needed |
| [sglang/qwen3.8-flash-next-nvfp4-gb10](../../sglang/qwen3.8-flash-next-nvfp4-gb10/deployment.yaml) | `model.source` | `RadixArk/Qwen3.8-Flash-Next-NVFP4@7b719225242aacd3dbd3f9407468c2ee9a9d2594` | no pattern needed |
| [tensorfold/frognano-4b-mlx-4bit-rtx4090](../../tensorfold/frognano-4b-mlx-4bit-rtx4090/deployment.yaml) | `model.source` | `capyctl/FrogNano-4B-2609-MLX-4bit@f779b2f71f8f87a1357f526a83e35be691a976cc` | no pattern needed |
| [tensorfold/nemotron-3.5-lightning-30b-a3b-4bit-gb10](../../tensorfold/nemotron-3.5-lightning-30b-a3b-4bit-gb10/deployment.yaml) | `model.source` | `Vontra/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit@d9d758fb83953437f7263256b0d96157e2a348b8` | no pattern needed |
| [tensorfold/nemotron-3.5-lightning-30b-a3b-mlx-4bit-32gib-gb10](../../tensorfold/nemotron-3.5-lightning-30b-a3b-mlx-4bit-32gib-gb10/deployment.yaml) | `model.source` | `TensorFold/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit@d9d758fb83953437f7263256b0d96157e2a348b8` | no pattern needed |
| [tensorfold/qwen3.6-35b-a3b-mlx-4bit-32gib-gb10](../../tensorfold/qwen3.6-35b-a3b-mlx-4bit-32gib-gb10/deployment.yaml) | `model.source` | `TensorFold/Qwen3.6-35B-A3B-MLX-4bit-MTP@f84b054c5677b6e59bdb969ae61915b0983d68bb` | no pattern needed |
| [tensorfold/qwen3.8-27b-nvfp4-32gib-gb10](../../tensorfold/qwen3.8-27b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80` | no pattern needed |
| [tensorfold/qwen3.8-27b-nvfp4-gb10](../../tensorfold/qwen3.8-27b-nvfp4-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80` | no pattern needed |
| [tensorfold/qwen3.8-flash-next-mlx-4bit-gb10](../../tensorfold/qwen3.8-flash-next-mlx-4bit-gb10/deployment.yaml) | `model.source` | `TensorFold/Qwen3.8-Flash-Next-MLX-4bit-MTP@2b170fa6309d5d1ee380b35636075fac7945f286` | no pattern needed |
| [vllm/frognano-4b-rtx4090](../../vllm/frognano-4b-rtx4090/deployment.yaml) | `model.source` | `microsoft/FrogNano-4B-2609@b90468c11a913c1916b4542b4b7a530ec42024a4` | no pattern needed |
| [vllm/gemma-4-26b-a4b-shardiolabs-nvfp4-gb10](../../vllm/gemma-4-26b-a4b-shardiolabs-nvfp4-gb10/deployment.yaml) | `model.source` | `capyctl/Gemma-4-26B-A4B-NVFP4@241dbe0757d0fca815530e9216de6affb43565ff` | no pattern needed |
| [vllm/gemma-4-26b-a4b-nvfp4-32gib-gb10](../../vllm/gemma-4-26b-a4b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/Gemma-4-26B-A4B-NVFP4@a19cfe00be84568a6867111c9a68c9c44fdcffe6` | no pattern needed |
| [vllm/gemma-4-31b-w4a16-32gib-gb10](../../vllm/gemma-4-31b-w4a16-32gib-gb10/deployment.yaml) | `model.source` | `google/gemma-4-31B-it-qat-w4a16-ct@52f3f65bc7a02d555763bc923bd1d9094898219d` | no pattern needed |
| [vllm/gpt-oss-120b-shardiolabs-gb10](../../vllm/gpt-oss-120b-shardiolabs-gb10/deployment.yaml) | `model.source` | `capyctl/gpt-oss-120b-MXFP4-FP8@628e2ca15177aaea61dfe8cb4fbe1be9737129dc` | existing allow-list retained; no new pattern needed |
| [vllm/gpt-oss-120b-gb10](../../vllm/gpt-oss-120b-gb10/deployment.yaml) | `model.source` | `openai/gpt-oss-120b@b5c939de8f754692c1647ca79fbf85e8c1e70f8a` | patterns added |
| [vllm/gpt-oss-20b-32gib-gb10](../../vllm/gpt-oss-20b-32gib-gb10/deployment.yaml) | `model.source` | `openai/gpt-oss-20b@6cee5e81ee83917806bbde320786a8fb61efebee` | patterns added |
| [vllm/gpt-oss-20b-shardiolabs-gb10](../../vllm/gpt-oss-20b-shardiolabs-gb10/deployment.yaml) | `model.source` | `capyctl/gpt-oss-20b-MXFP4-FP8@66d5d29bb56ebef0d24c0333b7646d058b581170` | existing allow-list retained; no new pattern needed |
| [vllm/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10](../../vllm/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4@bee7596271d1495f6992ae224aefde4410e816b8` | no pattern needed |
| [vllm/qwen3-4b-gb10](../../vllm/qwen3-4b-gb10/deployment.yaml) | `model.source` | `Qwen/Qwen3-4B@1cfa9a7208912126459214e8b04321603b3df60c` | no pattern needed |
| [vllm/qwen3.6-35b-a3b-shardiolabs-nvfp4-gb10](../../vllm/qwen3.6-35b-a3b-shardiolabs-nvfp4-gb10/deployment.yaml) | `model.draft` | `incoai/Qwen3.6-35B-A3B-DFlash2@51ef7b6923ad6c14cb1bb41c37a9041446496ab6` | no pattern needed |
| [vllm/qwen3.6-35b-a3b-shardiolabs-nvfp4-gb10](../../vllm/qwen3.6-35b-a3b-shardiolabs-nvfp4-gb10/deployment.yaml) | `model.source` | `capyctl/Qwen3.6-35B-A3B-NVFP4@cb64dfd952ed32865b3a7420d02d730522f498d8` | existing allow-list retained; no new pattern needed |
| [vllm/qwen3.6-35b-a3b-nvfp4-32gib-gb10](../../vllm/qwen3.6-35b-a3b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.6-35B-A3B-NVFP4@1355db6a052410cfd62085d94b58866fd0f2c3c5` | no pattern needed |
| [vllm/qwen3.8-27b-shardiolabs-nvfp4-gb10](../../vllm/qwen3.8-27b-shardiolabs-nvfp4-gb10/deployment.yaml) | `model.source` | `capyctl/Qwen3.8-27B-NVFP4@0ce7e69f126b6b6f6fd2058373d9f81ec360adee` | no pattern needed |
| [vllm/qwen3.8-27b-nvfp4-32gib-gb10](../../vllm/qwen3.8-27b-nvfp4-32gib-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80` | no pattern needed |
| [vllm/qwen3.8-27b-nvfp4-gb10](../../vllm/qwen3.8-27b-nvfp4-gb10/deployment.yaml) | `model.source` | `nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80` | no pattern needed |

## Validation

- Published **CapyCTL 0.2.0-rc.2** (`capyctl --version`), using the installed
  release binary: `capyctl validate config --file <deployment.yaml>` passed for
  all three changed recipes, following `.github/workflows/validate.yml`.
- `CAPYCTL_BIN=<release-binary> python3 tools/validate-drafters.py` passed:
  seven catalogs and 105 non-null numeric provenance metrics.
- `cd tools/capyctl-bench && python3 -m unittest discover -s tests -v` passed:
  **71 tests**.
- Source selection was checked against every root index: all indexed weights
  and intentional auxiliary heads survive each recipe's resulting allow-list.
  Each changed allow-list contains only saved API file entries.
- These are configuration/data checks, not engine starts or host admission tests.
  No deployment's engine, revision, resource request, or runtime option changed.

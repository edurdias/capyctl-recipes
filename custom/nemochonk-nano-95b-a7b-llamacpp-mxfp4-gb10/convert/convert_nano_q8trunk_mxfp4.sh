#!/usr/bin/env bash
# Reproducible local converter for Mistral 5 Nano (NemoChonk 95B-A7B Preview) -> Q8Trunk-MXFP4 + MTP + mmproj.
# Keeps all 90.2B routed MXFP4 experts untouched (zero expert requantization; WikiText-2 PPL 6.081 vs 6.087)
# while quantizing the ~3.4B BF16 text trunk to Q8_0 (-5 GiB VRAM, faster trunk decode).
# Runs locally from the official Hugging Face checkpoint (no third-party derivative weight redistribution).
set -euo pipefail

SRC_DIR="${1:?usage: $0 <official-hf-checkpoint-dir> <output-model-dir> [llama-cpp-dir]}"
OUT_DIR="${2:?usage: $0 <official-hf-checkpoint-dir> <output-model-dir> [llama-cpp-dir]}"
LLAMA_DIR="${3:-$HOME/llama.cpp-nemochonk}"
PY="${PYTHON:-python3}"

mkdir -p "$OUT_DIR"
TMP_BF16="$OUT_DIR/.tmp-bf16trunk-mxfp4.gguf"
TMP_MTP="$OUT_DIR/.tmp-mtp-bf16.gguf"

echo "=== 1/4 Convert official consolidated safetensors -> BF16Trunk-MXFP4 ==="
"$PY" "$LLAMA_DIR/convert_hf_to_gguf.py" "$SRC_DIR" \
  --mistral-format --outtype auto --no-mtp --outfile "$TMP_BF16"

echo "=== 2/4 Quantize BF16 trunk -> Q8_0 (routed MXFP4 experts untouched) ==="
"$LLAMA_DIR/build/bin/llama-quantize" \
  --output-tensor-type Q8_0 --token-embedding-type Q8_0 \
  --tensor-type '\.ffn_.*_exps\.=mxfp4' \
  "$TMP_BF16" "$OUT_DIR/NemoChonk-Nano-Q8Trunk-MXFP4.gguf" Q8_0 16
rm -f "$TMP_BF16"

echo "=== 3/4 Export & quantize standalone MTP head (Q8Trunk-MXFP4) ==="
"$PY" "$LLAMA_DIR/convert_hf_to_gguf.py" "$SRC_DIR" \
  --mistral-format --outtype auto --mtp --outfile "$TMP_MTP"
"$LLAMA_DIR/build/bin/llama-quantize" \
  --output-tensor-type Q8_0 --token-embedding-type Q8_0 \
  --tensor-type '\.ffn_.*_exps\.=mxfp4' \
  "$TMP_MTP" "$OUT_DIR/mtp-NemoChonk-Nano-Q8Trunk-MXFP4.gguf" Q8_0 16
rm -f "$TMP_MTP"

echo "=== 4/4 Export Pixtral-30L vision projector (optional) + copy LICENSE.md ==="
"$PY" "$LLAMA_DIR/convert_hf_to_gguf.py" "$SRC_DIR" \
  --mistral-format --outtype bf16 --mmproj \
  --outfile "$OUT_DIR/mmproj-NemoChonk-Nano-95B-A7B-Preview-bf16.gguf"
cp -f "$SRC_DIR/LICENSE.md" "$OUT_DIR/LICENSE.md"

ls -lh "$OUT_DIR"

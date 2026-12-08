#!/usr/bin/env python3
"""Render retained Qwen4-35B-A3B llama.cpp (8-16 GiB) and full 8-100 GiB overview X cards; no inference."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "capyctl-bench"))
import capyctl_bench as cb


def load_bench(relpath: str):
    d = json.loads((ROOT / relpath).read_text())
    ctx = {}
    if d.get("context_sweep"):
        ctx = {pt["label"]: pt["summary"]["decode_tps"]["median"] for pt in d["context_sweep"]["points"]}
    conc = {}
    mem = None
    if d.get("concurrency"):
        for lv in d["concurrency"]["levels"]:
            conc[lv["concurrency"]] = lv["summary"]["aggregate_tps"]["median"]
            m = lv["summary"]["memory_peak_gib"]["max"]
            mem = max(mem or 0.0, m)
    return {"ctx": ctx, "conc": conc, "mem": mem}


def render_llamacpp_card(plt, image, path: Path, dark: bool = False):
    palette = cb.mpl_theme(plt, "dark" if dark else "light")
    bg, fg, muted = ("#141b24", "#f2f4f8", "#aab6c5") if dark else ("#ffffff", "#172333", "#59687a")
    fig, axes = plt.subplots(1, 2, figsize=(16, 9), dpi=160)
    fig.patch.set_facecolor(bg)
    width, height = fig.get_size_inches() * fig.dpi

    logo = image.open(palette["logo"])
    logo_h = 46
    ax_logo = fig.add_axes((
        58 / width,
        1 - 90 / height,
        logo_h * logo.width / logo.height / width,
        logo_h / height,
    ))
    ax_logo.imshow(logo)
    ax_logo.axis("off")

    fig.subplots_adjust(left=0.075, right=0.955, top=0.655, bottom=0.25, wspace=0.22)
    fig.text(0.055, 0.875, "Qwen4-35B-A3B on 8, 12, and 16 GiB GPUs", fontsize=27, weight="bold", color=fg)
    fig.text(0.055, 0.812, "PLE shard in host RAM + Q8 KV sustains 8 concurrent streams down to 8 GiB", fontsize=19, color=fg)
    fig.text(0.055, 0.758, "CapyCTL 0.2.3 · llama.cpp 8b8662c · Unsloth GGUF · tested on RTX 4090 Laptop 16 GB (hard CUDA VRAM caps for 8 & 12 GiB)", fontsize=12.5, color=muted)

    c12_8x16 = load_bench("llamacpp/qwen4-35b-a3b-iq1s-12gib/bench/concurrency/8x16k-q8_0.json")
    c16_iq1s = load_bench("comparisons/qwen4-35b-a3b-llamacpp/bench/runs/16-iq1s-q8_0-8x32k.json")
    c16_iq2s = load_bench("comparisons/qwen4-35b-a3b-llamacpp/bench/runs/16-iq2s-q8_0-8x16k.json")
    c8_8x16 = load_bench("llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/bench/results.json")
    c8_1x32 = load_bench("llamacpp/qwen4-35b-a3b-iq1s-8gib/bench/results.json")
    c12_ctx = load_bench("llamacpp/qwen4-35b-a3b-iq1s-12gib/bench/results.json")
    c16_ctx = load_bench("llamacpp/qwen4-35b-a3b-iq2s-16gib/bench/results.json")

    streams = (1, 2, 4, 8)
    left_series = (
        (c12_8x16, "12 GiB · UD-IQ1_S 8×16k (11.20 GiB)", "#ed782f", 3.2, 8),
        (c16_iq1s, "16 GiB · UD-IQ1_S 8×32k (13.18 GiB)", "#59aa8a", 2.5, -10),
        (c16_iq2s, "16 GiB · UD-IQ2_S 8×16k (15.17 GiB)", "#4c91d5", 2.2, -6),
        (c8_8x16, "8 GiB · UD-IQ1_S 8×16k, 26 CPU MoE (7.02 GiB)", "#aa7ec7", 2.2, 2),
    )

    ax0 = axes[0]
    for data, label, color, lw, dy in left_series:
        ys = [data["conc"][c] for c in streams]
        ax0.plot(range(4), ys, marker="o", markersize=7, color=color, lw=lw, label=label)
        lbl_end = f"{ys[-1]:.0f}" if ys[-1] >= 100 else f"{ys[-1]:.1f}"
        ax0.annotate(lbl_end, (3, ys[-1]), xytext=(8, dy), textcoords="offset points",
                     ha="left", va="center", fontsize=10.5, weight="bold" if lw > 3 else "normal", color=color)

    # Right: context sweep one-stream decode
    ctx_labels = ("0.5k", "2k", "8k", "16k", "30k")
    right_series = (
        (c12_ctx, "12 GiB · UD-IQ1_S 1×32k (9.70 GiB)", "#ed782f", 3.0, 4),
        (c16_ctx, "16 GiB · UD-IQ2_S 1×32k (13.78 GiB)", "#4c91d5", 2.4, -8),
        (c8_1x32, "8 GiB · UD-IQ1_S 1×32k, 16 CPU MoE (6.81 GiB)", "#e5b84b", 2.6, 2),
        (c8_8x16, "8 GiB · UD-IQ1_S 8×16k, 26 CPU MoE (7.02 GiB)", "#aa7ec7", 2.0, -4),
    )
    ax1 = axes[1]
    for data, label, color, lw, dy in right_series:
        xs = [i for i, lbl in enumerate(ctx_labels) if lbl in data["ctx"]]
        ys = [data["ctx"][ctx_labels[i]] for i in xs]
        ax1.plot(xs, ys, marker="o", markersize=7, color=color, lw=lw, label=label if label.startswith("8 GiB · UD-IQ1_S 1×32k") else None)
        ax1.annotate(f"{ys[-1]:.1f}", (xs[-1], ys[-1]), xytext=(8, dy), textcoords="offset points",
                     ha="left", va="center", fontsize=10.5, weight="bold" if color in ("#ed782f", "#e5b84b") else "normal", color=color)

    ax0.set_xlim(-0.2, 3.55)
    ax0.set_ylim(0, 395)
    ax1.set_xlim(-0.25, 4.65)
    ax1.set_ylim(0, 132)

    for ax, title, ticks, xlabel in (
        (ax0, "Concurrency · aggregate tokens/s (Q8 KV)", ("1", "2", "4", "8"), "Concurrent streams"),
        (ax1, "Context sweep · one-stream decode tokens/s", ctx_labels, "Prompt length"),
    ):
        ax.set_facecolor(bg)
        ax.set_title(title, color=fg, fontsize=15, pad=18, loc="left", weight="bold")
        ax.set_xticks(range(len(ticks)), ticks)
        ax.set_xlabel(xlabel, color=muted, labelpad=11, fontsize=11.5)
        ax.tick_params(colors=muted, labelsize=11)
        ax.grid(axis="y", alpha=0.18, color=muted)
        for spine in ax.spines.values():
            spine.set_visible(False)

    h0, l0 = ax0.get_legend_handles_labels()
    h1, l1 = ax1.get_legend_handles_labels()
    handles = h0 + h1
    labels = l0 + l1
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.105), ncol=3, frameon=False, fontsize=10.5, labelcolor=fg)
    fig.text(0.055, 0.062, "Hard external CUDA pins cap free VRAM to 7.28 GiB (8 GiB tier) and 11.28 GiB (12 GiB tier); speeds reflect test GPU bandwidth", fontsize=10.5, color=muted)
    fig.text(0.055, 0.028, "Quality (C8, Q8 KV): UD-IQ1_S GSM8K 243/250 (97.2%) · UD-IQ2_S 239/250 (95.6%) · tools 29/30 · github.com/edurdias/capyctl-recipes", fontsize=10.5, color=muted)

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=bg)
    plt.close(fig)


def render_all_tiers_hero(plt, image, path: Path, dark: bool = False):
    palette = cb.mpl_theme(plt, "dark" if dark else "light")
    bg, fg, muted = ("#141b24", "#f2f4f8", "#aab6c5") if dark else ("#ffffff", "#172333", "#59687a")
    fig = plt.figure(figsize=(16, 9), dpi=160, facecolor=bg)
    width, height = fig.get_size_inches() * fig.dpi

    logo = image.open(palette["logo"])
    logo_h = 44
    ax_logo = fig.add_axes((
        58 / width,
        1 - 86 / height,
        logo_h * logo.width / logo.height / width,
        logo_h / height,
    ))
    ax_logo.imshow(logo)
    ax_logo.axis("off")

    fig.text(0.045, 0.875, "Qwen4-35B-A3B: measured recipes from 8 GiB to 100 GiB", fontsize=25, weight="bold", color=fg)
    fig.text(0.045, 0.822, "CapyCTL 0.2.3 · llama.cpp GGUF (8–24 GiB) and SGLang NVFP4 + DFlash2 (48–100 GiB) · temperature 0 · thinking on", fontsize=12.5, color=muted)

    # Load exact values from retained JSONs
    d8_c1 = load_bench("llamacpp/qwen4-35b-a3b-iq1s-8gib/bench/results.json")
    d8_c8 = load_bench("llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/bench/results.json")
    d12_c8 = load_bench("llamacpp/qwen4-35b-a3b-iq1s-12gib/bench/concurrency/8x16k-q8_0.json")
    d16_iq1s = load_bench("comparisons/qwen4-35b-a3b-llamacpp/bench/runs/16-iq1s-q8_0-8x32k.json")
    d16_iq2s = load_bench("comparisons/qwen4-35b-a3b-llamacpp/bench/runs/16-iq2s-q8_0-8x16k.json")
    d24 = load_bench("llamacpp/qwen4-35b-a3b-iq4xs-24gib/bench/results.json")
    d48 = load_bench("comparisons/qwen4-35b-a3b-sglang/bench/results/48gib-dflash2-ple-offload.json")
    dfull = load_bench("comparisons/qwen4-35b-a3b-sglang/bench/results/gb10-dflash2-resident.json")

    # (label, c1_tps, c8_tps, gpu_gib, gpu_note, color)
    rows = [
        ("Full · SGLang NVFP4 + DFlash2  [GB10]", dfull["conc"][1], dfull["conc"][8], 79.6, "79.6 GiB", "#ed782f"),
        ("48 GiB · SGLang NVFP4 + PLE offload  [GB10]", d48["conc"][1], d48["conc"][8], 41.5, "41.5 GiB", "#f09d51"),
        ("24 GiB · llama.cpp IQ4_XS 8×16k  [GB10]", d24["conc"][1], d24["conc"][8], 21.0, "~21 GiB*", "#59aa8a"),
        ("16 GiB · llama.cpp IQ1_S 8×32k  [4090L]", d16_iq1s["conc"][1], d16_iq1s["conc"][8], d16_iq1s["mem"], f"{d16_iq1s['mem']:.2f} GiB", "#4c91d5"),
        ("16 GiB · llama.cpp IQ2_S 8×16k  [4090L]", d16_iq2s["conc"][1], d16_iq2s["conc"][8], d16_iq2s["mem"], f"{d16_iq2s['mem']:.2f} GiB", "#6ca6e0"),
        ("12 GiB · llama.cpp IQ1_S 8×16k  [4090L cap]", d12_c8["conc"][1], d12_c8["conc"][8], d12_c8["mem"], f"{d12_c8['mem']:.2f} GiB", "#39b8a6"),
        ("8 GiB · llama.cpp IQ1_S 8×16k  [4090L cap]", d8_c8["conc"][1], d8_c8["conc"][8], d8_c8["mem"], f"{d8_c8['mem']:.2f} GiB", "#aa7ec7"),
        ("8 GiB · llama.cpp IQ1_S 1×32k  [4090L cap]", d8_c1["ctx"]["0.5k"], None, d8_c1["mem"], f"{d8_c1['mem']:.2f} GiB", "#e5b84b"),
    ]

    n = len(rows)
    ys = list(range(n - 1, -1, -1))
    positions = (
        (0.355, 0.175, 0.185, 0.545),
        (0.565, 0.175, 0.195, 0.545),
        (0.785, 0.175, 0.175, 0.545),
    )
    specs = (
        ("One-stream", "tokens/s, higher is better", [r[1] for r in rows], lambda v, _: f"{v:.1f}"),
        ("Eight-stream total", "tokens/s, higher is better", [r[2] for r in rows], lambda v, _: f"{v:.0f}" if v >= 100 else f"{v:.1f}"),
        ("GPU VRAM", "GiB, lower is better", [r[3] for r in rows], lambda _, r: r[4]),
    )

    for col_idx, ((title, unit, vals, fmt), pos) in enumerate(zip(specs, positions)):
        ax = fig.add_axes(pos)
        ax.set_facecolor(bg)
        top = max(v for v in vals if v is not None)
        for y, val, row in zip(ys, vals, rows):
            if val is None:
                ax.text(top * 0.03, y, "1 slot only", va="center", fontsize=10.5, style="italic", color=muted)
                continue
            ax.barh(y, val, color=row[5], height=0.60)
            ax.text(val + top * 0.03, y, fmt(val, row), va="center", fontsize=11, weight="bold", color=fg)
        # Subtle divider between GB10 rows (top 3) and RTX 4090 Laptop rows (bottom 5)
        ax.axhline(4.5, color=muted, alpha=0.28, lw=1.0, ls="--")
        ax.set_ylim(-0.6, n - 0.4)
        ax.set_xlim(0, top * 1.38)
        ax.set_xticks([])
        if col_idx == 0:
            ax.set_yticks(ys, [r[0] for r in rows], fontsize=11.5, color=fg)
            ax.tick_params(axis="y", length=0, pad=10)
        else:
            ax.set_yticks([])
        ax.set_title(title, loc="left", fontsize=14.5, weight="bold", color=fg, pad=24)
        ax.annotate(unit, xy=(0, 1), xycoords="axes fraction", xytext=(0, 5),
                    textcoords="offset points", fontsize=10, color=muted)
        for spine in ax.spines.values():
            spine.set_visible(False)

    fig.text(0.045, 0.112, "GSM8K (250) / Tool calls (30):  NVFP4 244–245/250 (97.6–98.0%) · IQ4_XS 242/250 (96.8%) · IQ1_S 243/250 (97.2%) · IQ2_S 239/250 (95.6%) · all 29/30 tools",
             fontsize=10.8, color=fg, weight="bold")
    fig.text(0.045, 0.072, "Dashed line separates test machines: top 3 on 1x NVIDIA GB10 (128 GB unified); bottom 5 on RTX 4090 Laptop 16 GB (4090L; external CUDA pins for 8 & 12 GiB).",
             fontsize=10.2, color=muted)
    fig.text(0.045, 0.036, "*24 GiB discrete VRAM estimated from 19.11 GiB non-PLE shard + ~2.1 GiB Q8 KV/state (39.8 GiB total unified on GB10). Source: github.com/edurdias/capyctl-recipes",
             fontsize=10.2, color=muted)

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=bg)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=HERE / "bench" / "summary")
    args = ap.parse_args()
    plt = cb.load_matplotlib("Qwen4 llama.cpp summary PNGs")
    if plt is None:
        raise SystemExit("Matplotlib required; use uv run --with matplotlib --with pillow.")
    from PIL import Image
    for dark in (False, True):
        suffix = "-dark.png" if dark else ".png"
        out1 = args.out / f"summary-wide{suffix}"
        out2 = args.out / f"all-tiers-wide{suffix}"
        render_llamacpp_card(plt, Image, out1, dark=dark)
        render_all_tiers_hero(plt, Image, out2, dark=dark)
        print("wrote", out1, "and", out2)


if __name__ == "__main__":
    main()

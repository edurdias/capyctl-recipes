#!/usr/bin/env python3
"""Render retained Qwen4-35B-A3B SGLang comparison results as light/dark X cards; no inference."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "capyctl-bench"))
import capyctl_bench as cb

SERIES = (
    ("gb10-dflash2-resident.json", "SGLang NVFP4 + DFlash2 (resident PLE)", "#ed782f", 3.2),
    ("48gib-dflash2-ple-offload.json", "48 GiB target · DFlash2 + PLE file offload", "#4c91d5", 2.2),
    ("baseline-nodraft.json", "Baseline · NVFP4, no drafts", "#89939e", 2.0),
)
CTX_LABELS = ("0.5k", "2k", "8k", "16k", "32k", "64k")
STREAMS = (1, 2, 4, 8)


def load_series(results_dir: Path):
    out = {}
    for fname, label, color, lw in SERIES:
        d = json.loads((results_dir / fname).read_text())
        ctx = {pt["label"]: pt["summary"]["decode_tps"]["median"] for pt in d["context_sweep"]["points"]}
        conc = {lv["concurrency"]: lv["summary"]["aggregate_tps"]["median"] for lv in d["concurrency"]["levels"]}
        mem = max(lv["summary"]["memory_peak_gib"]["max"] for lv in d["concurrency"]["levels"])
        out[fname] = {"label": label, "color": color, "lw": lw, "ctx": ctx, "conc": conc, "mem": mem}
    return out


def render(plt, image, data, path: Path, dark: bool = False):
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

    fig.subplots_adjust(left=0.075, right=0.955, top=0.655, bottom=0.235, wspace=0.22)
    fig.text(0.055, 0.875, "Qwen4-35B-A3B NVFP4 on SGLang", fontsize=27, weight="bold", color=fg)
    fig.text(0.055, 0.812, "DFlash2 gives +122% at C1 and +15% at C8; PLE offload fits in 41.5 GiB GPU", fontsize=19, color=fg)
    fig.text(0.055, 0.758, "CapyCTL 0.2.3 · SGLang b69214f35 · RadixArk NVFP4 + DFlash2 block 8 · tested on 1x GB10", fontsize=13, color=muted)

    # Left: concurrency aggregate throughput
    ax0 = axes[0]
    for fname, _, _, _ in SERIES:
        s = data[fname]
        ys = [s["conc"][c] for c in STREAMS]
        ax0.plot(range(len(STREAMS)), ys, marker="o", markersize=7, color=s["color"], lw=s["lw"], label=s["label"])
        # Endpoint annotations with gentle vertical separation
        y_end = ys[-1]
        y_start = ys[0]
        dy_end = 5 if fname == "gb10-dflash2-resident.json" else (4 if fname == "baseline-nodraft.json" else -13)
        dy_start = 8 if fname == "gb10-dflash2-resident.json" else (-14 if fname == "baseline-nodraft.json" else -14)
        ax0.annotate(f"{y_start:.0f}", (0, y_start), xytext=(0, dy_start), textcoords="offset points",
                     ha="center", fontsize=10.5, weight="bold" if fname.startswith("gb10") else "normal", color=s["color"])
        suffix = " (+15%)" if fname == "gb10-dflash2-resident.json" else ""
        ax0.annotate(f"{y_end:.0f}{suffix}", (3, y_end), xytext=(6, dy_end - 4), textcoords="offset points",
                     ha="left", va="center", fontsize=10.5, weight="bold" if fname.startswith("gb10") else "normal", color=s["color"])

    # Right: context sweep one-stream decode
    ax1 = axes[1]
    for fname, _, _, _ in SERIES:
        s = data[fname]
        xs = [i for i, lbl in enumerate(CTX_LABELS) if lbl in s["ctx"]]
        ys = [s["ctx"][CTX_LABELS[i]] for i in xs]
        ax1.plot(xs, ys, marker="o", markersize=7, color=s["color"], lw=s["lw"])
        ax1.annotate(f"{ys[-1]:.1f}", (xs[-1], ys[-1]), xytext=(8, 0), textcoords="offset points",
                     ha="left", va="center", fontsize=10.5, weight="bold" if fname.startswith("gb10") else "normal", color=s["color"])

    ax0.set_xlim(-0.2, 3.65)
    ax0.set_ylim(0, 235)
    ax1.set_xlim(-0.25, 5.65)
    ax1.set_ylim(0, 76)

    for ax, title, ticks, xlabel in (
        (ax0, "Short prompts · aggregate tokens/s (512 tok)", ("1", "2", "4", "8"), "Concurrent streams"),
        (ax1, "Context sweep · one-stream decode tokens/s", CTX_LABELS, "Prompt length"),
    ):
        ax.set_facecolor(bg)
        ax.set_title(title, color=fg, fontsize=15, pad=18, loc="left", weight="bold")
        ax.set_xticks(range(len(ticks)), ticks)
        ax.set_xlabel(xlabel, color=muted, labelpad=11, fontsize=11.5)
        ax.tick_params(colors=muted, labelsize=11)
        ax.grid(axis="y", alpha=0.18, color=muted)
        for spine in ax.spines.values():
            spine.set_visible(False)

    handles, labels = ax0.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.115), ncol=3, frameon=False, fontsize=11.5, labelcolor=fg)
    fig.text(0.055, 0.068, "Median of 3 concurrency rounds (512 tok) / 2 context runs (128 tok) · temperature 0 · thinking on · 48 GiB PLE offload capped at 32k", fontsize=10.8, color=muted)
    fig.text(0.055, 0.032, "Quality (C8): GSM8K 244/250 (97.6%, resident) · 245/250 (98.0%, 48 GiB PLE) · tools 29/30 · github.com/edurdias/capyctl-recipes", fontsize=10.8, color=muted)

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=bg)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=HERE / "bench" / "results")
    ap.add_argument("--out", type=Path, default=HERE / "bench" / "summary")
    args = ap.parse_args()
    plt = cb.load_matplotlib("Qwen4 SGLang summary PNGs")
    if plt is None:
        raise SystemExit("Matplotlib required; use uv run --with matplotlib --with pillow.")
    from PIL import Image
    data = load_series(args.results)
    for dark in (False, True):
        out = args.out / ("summary-wide-dark.png" if dark else "summary-wide.png")
        render(plt, Image, data, out, dark=dark)
        print("wrote", out)


if __name__ == "__main__":
    main()

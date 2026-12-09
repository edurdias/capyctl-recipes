#!/usr/bin/env python3
"""Render Qwen4-35B-A3B Atomic Engine v0.1.66-r5 vs llama.cpp (+MTP) X summary cards."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "capyctl-bench"))
import capyctl_bench as cb


def render_card(plt, image, path: Path, dark: bool = False):
    palette = cb.mpl_theme(plt, "dark" if dark else "light")
    bg, fg, muted = ("#141b24", "#f2f4f8", "#aab6c5") if dark else ("#ffffff", "#172333", "#59687a")
    p1 = json.loads((HERE / "bench" / "part1_iq1s_iq2s.json").read_text())
    p2 = json.loads((HERE / "bench" / "part2_adiq3s.json").read_text())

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

    fig.subplots_adjust(left=0.072, right=0.958, top=0.655, bottom=0.255, wspace=0.21)
    fig.text(0.055, 0.878, "Qwen4-35B-A3B: Atomic Engine r5 vs. llama.cpp (+MTP)", fontsize=26.5, weight="bold", color=fg)
    fig.text(0.055, 0.814, "Atomic wins 8 GiB single-stream; llama.cpp + MTP closes 12–16 GiB C1 and doubles C8 concurrency", fontsize=17.5, color=fg)
    fig.text(0.055, 0.760, "Same GPU: RTX 4090 Laptop 16 GB (hard CUDA VRAM pins for 8 & 12 GiB) · llama.cpp 8b8662c · Atomic Engine v0.1.66-r5 · Dec 9, 2026", fontsize=12.2, color=muted)

    # Left panel: Diverse single-stream C1 decode (4 distinct prompts, thinking on, 512t) across 8 / 12 / 16 GiB
    tiers = ["8 GiB\n(7.3 GiB free)", "12 GiB\n(11.3 GiB free)", "16 GiB\n(full card)"]
    series = [
        (
            "llama.cpp default · AD-IQ3_S (no MTP)",
            [
                p2["8g_llamacpp_default_adiq3s"]["diverse_c1"]["median_decode_tps"],
                p2["12g_llamacpp_default_adiq3s"]["diverse_c1"]["median_decode_tps"],
                None,
            ],
            "#7a8796",
        ),
        (
            "llama.cpp prev · UD-IQ1_S (no MTP)",
            [
                p1["8g_llamacpp_prev_iq1s_1x32k"]["diverse_c1"]["median_decode_tps"],
                p1["12g_llamacpp_prev_iq1s_1x32k"]["diverse_c1"]["median_decode_tps"],
                p1["16g_llamacpp_prev_iq1s_8x32k"]["diverse_c1"]["median_decode_tps"],
            ],
            "#4c91d5",
        ),
        (
            "llama.cpp + MTP n=2 · UD-IQ1_S",
            [
                p1["8g_llamacpp_mtp2_iq1s_1x32k"]["diverse_c1"]["median_decode_tps"],
                p1["12g_llamacpp_mtp2_iq1s_1x32k"]["diverse_c1"]["median_decode_tps"],
                p1["16g_llamacpp_mtp2_iq1s_8x32k"]["diverse_c1"]["median_decode_tps"],
            ],
            "#ed782f",
        ),
        (
            "Atomic Engine r5 · AD-IQ3_S",
            [
                p2["8g_atomic_r5_adiq3s"]["diverse_c1"]["median_decode_tps"],
                p2["12g_atomic_r5_adiq3s"]["diverse_c1"]["median_decode_tps"],
                p2["16g_atomic_r5_adiq3s"]["diverse_c1"]["median_decode_tps"],
            ],
            "#aa7ec7",
        ),
        (
            "Atomic Engine r5 · UD-IQ1_S",
            [
                p1["8g_atomic_r5_iq1s_32k"]["diverse_c1"]["median_decode_tps"],
                p1["12g_atomic_r5_iq1s_32k"]["diverse_c1"]["median_decode_tps"],
                p1["16g_atomic_r5_iq1s_32k"]["diverse_c1"]["median_decode_tps"],
            ],
            "#59aa8a",
        ),
    ]

    ax0 = axes[0]
    bar_w = 0.145
    gap = 0.012
    # Center valid bars within each tier group
    for ti in range(3):
        valid = [(si, series[si][1][ti], series[si][2]) for si in range(len(series)) if series[si][1][ti] is not None]
        nv = len(valid)
        for k, (si, v, color) in enumerate(valid):
            x = ti + (k - (nv - 1) / 2) * (bar_w + gap)
            b = ax0.bar([x], [v], width=bar_w, color=color, label=series[si][0] if ti == 0 else None, zorder=3)[0]
            ax0.text(
                b.get_x() + b.get_width() / 2,
                v + 3.5,
                f"{v:.0f}",
                ha="center",
                va="bottom",
                fontsize=9.5,
                weight="bold" if color in ("#ed782f", "#59aa8a", "#aa7ec7") else "normal",
                color=fg,
            )

    ax0.set_xlim(-0.52, 2.52)
    ax0.set_ylim(0, 218)
    ax0.set_xticks(range(3), tiers)
    ax0.set_ylabel("Decode tokens/s", color=muted, fontsize=11)

    # Right panel: Concurrency scaling at 16 GiB (UD-IQ1_S, 512t, thinking on)
    ax1 = axes[1]
    c_prev = p1["16g_llamacpp_prev_iq1s_8x32k"]["concurrency"]
    c_mtp2 = p1["16g_llamacpp_mtp2_iq1s_8x32k"]["concurrency"]
    c_atom = p1["16g_atomic_r5_iq1s_32k"]["concurrency"]

    ax1.plot(
        [0, 1, 2, 3],
        [c_prev["C1"]["agg_tps"], c_prev["C2"]["agg_tps"], c_prev["C4"]["agg_tps"], c_prev["C8"]["agg_tps"]],
        marker="o", markersize=7.5, lw=3.0, color="#4c91d5",
    )
    ax1.plot(
        [0, 1, 2, 3],
        [c_mtp2["C1"]["agg_tps"], c_mtp2["C2"]["agg_tps"], c_mtp2["C4"]["agg_tps"], c_mtp2["C8"]["agg_tps"]],
        marker="o", markersize=7.5, lw=3.0, color="#ed782f",
    )
    ax1.plot(
        [0, 2, 3],
        [c_atom["C1"]["agg_tps"], c_atom["C4"]["agg_tps"], c_atom["C8"]["agg_tps"]],
        marker="s", markersize=7.5, lw=2.6, ls="--", color="#59aa8a",
    )

    for idx, val, col, tag, dy in [
        (3, c_prev["C8"]["agg_tps"], "#4c91d5", "345  no MTP", 2),
        (3, c_mtp2["C8"]["agg_tps"], "#ed782f", "275  +MTP", 2),
        (3, c_atom["C8"]["agg_tps"], "#59aa8a", "169  Atomic", -2),
    ]:
        ax1.annotate(
            tag,
            (idx, val),
            xytext=(9, dy),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=10.5,
            weight="bold",
            color=col,
        )
    ax1.annotate(
        "Atomic rejects --batch > 1\non Qwen4 (FIFO queue)",
        (2.0, c_atom["C4"]["agg_tps"]),
        xytext=(-10, -48),
        textcoords="offset points",
        fontsize=9.5,
        color=muted,
        ha="center",
        arrowprops={"arrowstyle": "->", "color": muted, "lw": 1.0},
    )

    ax1.set_xlim(-0.2, 3.85)
    ax1.set_ylim(0, 390)
    ax1.set_xticks(range(4), ("1", "2", "4", "8"))
    ax1.set_xlabel("Concurrent streams (UD-IQ1_S, 16 GiB)", color=muted, labelpad=10, fontsize=11)
    ax1.set_ylabel("Aggregate tokens/s", color=muted, fontsize=11)

    for ax, title in (
        (ax0, "Single-stream C1 · 4 diverse prompts (thinking on)"),
        (ax1, "Concurrency scaling · aggregate tokens/s (16 GiB)"),
    ):
        ax.set_facecolor(bg)
        ax.set_title(title, color=fg, fontsize=14.5, pad=16, loc="left", weight="bold")
        ax.tick_params(colors=muted, labelsize=10.5)
        ax.grid(axis="y", alpha=0.18, color=muted, zorder=0)
        for spine in ax.spines.values():
            spine.set_visible(False)

    h0, l0 = ax0.get_legend_handles_labels()
    fig.legend(h0, l0, loc="lower center", bbox_to_anchor=(0.5, 0.105), ncol=3, frameon=False, fontsize=10.2, labelcolor=fg)
    fig.text(
        0.055,
        0.062,
        "Accuracy (GSM8K 250 / tools 30): llama.cpp + MTP UD-IQ1_S 246/250 (98.4%), 29/30 (257s) · Atomic r5 UD-IQ1_S 245/250 (98.0%), 29/30 (413s) · Atomic r5 AD-IQ3_S 8 GiB 242/250 (96.8%), 28/30 (709s)",
        fontsize=9.3,
        color=muted,
    )
    fig.text(
        0.055,
        0.028,
        "24 GiB / GB10 (UD-IQ4_XS 8×16k): llama.cpp --spec-type draft-mtp --spec-draft-n-max 2 lifts C1 58.5 → 91.4 tok/s (+56%) & C8 190.8 → 210.9 (+11%) for +1.13 GiB · github.com/edurdias/capyctl-recipes",
        fontsize=9.3,
        color=muted,
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=bg)
    plt.close(fig)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    out = HERE / "bench" / "summary"
    render_card(plt, Image, out / "summary-wide-dark.png", dark=True)
    render_card(plt, Image, out / "summary-wide.png", dark=False)
    print("Rendered:", out / "summary-wide-dark.png", out / "summary-wide.png")


if __name__ == "__main__":
    main()

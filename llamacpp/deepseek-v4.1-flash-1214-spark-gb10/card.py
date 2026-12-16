"""Editorial summary card for CapyCTL's DeepSeek-V4.1-Flash-1214 (Spark-110G).

Run:
    uv run --with matplotlib --with pillow --with numpy python3 \
        llamacpp/deepseek-v4.1-flash-1214-spark-gb10/card.py

Writes card.png next to this file.
"""
from pathlib import Path
import textwrap
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LOGO_PATH = REPO / "tools" / "capyctl-bench" / "assets" / "capyctl-header-light.webp"
OUT_PATH = HERE / "card.png"

# CapyCTL light-theme editorial palette
BG = "#ffffff"
SURFACE = "#f8f8f7"
HEADER_BG = "#f3f2f0"
INK = "#1c1917"
BODY = "#374151"
MUTED = "#57534e"
RULE = "#e5e4e2"
ORANGE = "#ea580c"       # Primary accent
ORANGE_DARK = "#c2410c"
AMBER = "#f59e0b"        # Secondary highlight
DEEPSEEK_BLUE = "#2563eb"
TEAL = "#0f766e"
SLATE = "#64748b"


def build_card() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": RULE,
        "axes.linewidth": 0.9,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
    })

    W, H = 1200, 1510
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=200)
    fig.patch.set_facecolor(BG)

    fx = lambda x: x / W
    fy = lambda y: 1.0 - y / H
    PAD = 54

    # ── 1. TOP HERO TITLE + CAPYCTL LOGO ────────────────────────────────────
    fig.text(fx(PAD), fy(50), "Run", fontsize=31, fontweight="bold", color=INK, va="top")
    fig.text(fx(PAD + 114), fy(50), "DeepSeek V4.1-Flash-1214", fontsize=31,
             fontweight="bold", color=DEEPSEEK_BLUE, va="top")
    fig.text(fx(PAD), fy(98),
             "763.2B full model (552B MoE + 197B Engram)  ·  100% GPU-resident on 1× 128 GB GB10  ·  Scales down to 16–64 GiB",
             fontsize=11.3, fontweight="bold", color=MUTED, va="top")

    if LOGO_PATH.exists():
        img = Image.open(LOGO_PATH)
        lh = 44
        lw = lh * img.width / img.height
        ax_logo = fig.add_axes((fx(W - PAD - lw), fy(50 + lh), fx(lw), lh / H))
        ax_logo.imshow(img)
        ax_logo.axis("off")

    fig.patches.append(FancyBboxPatch(
        (fx(PAD), fy(128)), fx(W - 2 * PAD), 2 / H,
        boxstyle="square,pad=0", facecolor=RULE, edgecolor="none",
        transform=fig.transFigure, figure=fig,
    ))

    # ── 2. EDITORIAL SUMMARY PARAGRAPHS ─────────────────────────────────────
    y = 146
    paras = [
        ("Run DeepSeek-V4.1-Flash-1214 locally on 1× 128 GB NVIDIA GB10",
         "100% GPU-resident with 4×32k Q8_0 context (22.7 tok/s C1, 53.6 tok/s C4 aggregate, 15.0 s warm start) — or down "
         "to 16–64 GiB via MoE LRU caching using CapyCTL's Spark-110G GGUF (110.45 GiB backbone + 103.00 GiB NVMe Engram) "
         "on stock llama.cpp 1.1.1-dev."),
        ("How does a 763B model fit 100% GPU-resident on 1× GB10 (121.7 GiB usable)?",
         "The 103 GiB IQ4_NL Engram streams lazily from NVMe (--ple --lazy-mode on), using zero GPU memory. Non-MoE "
         "attention, dense, and shared layers are quantized to Q6_K/Q5_K/Q4_K (6.03 GiB), while routed MoE experts use "
         "imatrix-calibrated IQ1_S + 21 IQ2_XXS layers (104.41 GiB) — 111.65 GiB GPU total (3.5–4.1 GiB free)."),
        ("Scale down to 16–80 GiB or accelerate decode with DSpark Q8_0 (7.43 GiB, k=3)",
         "MoE LRU caching (--cpu-moe --moe-cache-mib) streams cold experts over Direct I/O from NVMe so smaller hosts "
         "cache only active experts. DSpark adds +21% to +49% speedups from 48 GiB up (17.6–26.5 warm / 20.0–31.1 peak)."),
    ]
    for lead, body in paras:
        fig.text(fx(PAD), fy(y), lead, fontsize=11.5, fontweight="bold", color=INK, va="top")
        y += 21
        for bl in textwrap.wrap(body, width=113):
            fig.text(fx(PAD), fy(y), bl, fontsize=10.7, color=BODY, va="top")
            y += 18.5
        y += 11

    # ── 3. HARDWARE REQUIREMENTS TABLE (ROUNDED PILL TABLE) ─────────────────
    y_tbl_title = max(408, y + 8)
    fig.text(fx(PAD), fy(y_tbl_title),
             "Table: Deployment Profiles on 1× NVIDIA GB10 (103 GiB IQ4_NL Engram streamed from NVMe)",
             fontsize=12.4, fontweight="bold", color=INK, va="top")

    tbl_top = y_tbl_title + 28
    tbl_h = 100
    tbl_w = W - 2 * PAD
    fig.patches.append(FancyBboxPatch(
        (fx(PAD), fy(tbl_top + tbl_h)), fx(tbl_w), tbl_h / H,
        boxstyle="round,pad=0,rounding_size=0.008",
        facecolor=BG, edgecolor=RULE, linewidth=1.3,
        transform=fig.transFigure, figure=fig,
    ))
    hdr_h = 34
    fig.patches.append(FancyBboxPatch(
        (fx(PAD + 1), fy(tbl_top + hdr_h)), fx(tbl_w - 2), (hdr_h - 1) / H,
        boxstyle="round,pad=0,rounding_size=0.006",
        facecolor=HEADER_BG, edgecolor="none",
        transform=fig.transFigure, figure=fig,
    ))
    fig.patches.append(FancyBboxPatch(
        (fx(PAD), fy(tbl_top + hdr_h)), fx(tbl_w), 1.2 / H,
        boxstyle="square,pad=0", facecolor=RULE, edgecolor="none",
        transform=fig.transFigure, figure=fig,
    ))

    cols = [
        ("16–24 GiB", "6.2–7.2 tok/s", "Plain MoE cache\n14.5–20.3 GiB GPU", False),
        ("32 GiB", "8.7 tok/s", "Plain (2×32k)\n28.2 GiB GPU", False),
        ("48 GiB", "13.1 tok/s", "+DSpark (+21%)\n43.0 GiB GPU", False),
        ("64 GiB", "17.6 tok/s", "+DSpark (14.4 plain)\n52.5 GiB GPU", False),
        ("80 GiB", "21.0 tok/s", "+DSpark (+49%)\n76.2 GiB GPU", False),
        ("128 GiB (1× GB10)", "22.7 C1 · 53.6 C4", "Full GPU 4×32k (15 s)\n26.5–31.1 +DSpark", True),
    ]
    col_ws = [0.15, 0.13, 0.145, 0.165, 0.15, 0.26]
    cx = PAD
    for idx, ((hdr, val, sub, hi), cw_frac) in enumerate(zip(cols, col_ws)):
        cw = tbl_w * cw_frac
        if hi:
            fig.patches.append(FancyBboxPatch(
                (fx(cx), fy(tbl_top + tbl_h - 1)), fx(cw - 1), (tbl_h - hdr_h - 1) / H,
                boxstyle="square,pad=0", facecolor="#fff7ed", edgecolor="none",
                transform=fig.transFigure, figure=fig,
            ))
        if idx > 0:
            fig.patches.append(FancyBboxPatch(
                (fx(cx), fy(tbl_top + tbl_h)), 1.0 / W, tbl_h / H,
                boxstyle="square,pad=0", facecolor=RULE, edgecolor="none",
                transform=fig.transFigure, figure=fig,
            ))
        fig.text(fx(cx + 12), fy(tbl_top + 10), hdr, fontsize=10.4, fontweight="bold",
                 color=ORANGE_DARK if hi else INK, va="top")
        fig.text(fx(cx + 12), fy(tbl_top + hdr_h + 10), val, fontsize=11.4, fontweight="bold",
                 color=ORANGE_DARK if hi else INK, va="top")
        fig.text(fx(cx + 12), fy(tbl_top + hdr_h + 32), sub, fontsize=8.8,
                 color=MUTED, va="top", linespacing=1.35)
        cx += cw

    # ── 4. SECTION HEADER ───────────────────────────────────────────────────
    y_sec = 560
    fig.text(fx(PAD), fy(y_sec),
             "DeepSeek-V4.1-Flash-1214 (Spark-110G) Benchmarks on 1× NVIDIA GB10",
             fontsize=13.4, fontweight="bold", color=INK, va="top")

    # Grid geometry (2 rows × 2 cols)
    grid_top = 598
    gap_x = 58
    gap_y = 82
    pw = (tbl_w - gap_x) / 2.0
    ph = 324

    def style_ax(ax, title, subtitle):
        ax.set_facecolor(SURFACE)
        ax.grid(True, axis="y", color=RULE, linewidth=0.8, zorder=0)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.spines["left"].set_color(RULE)
        ax.spines["bottom"].set_color("#d6d3d1")
        ax.tick_params(labelsize=9.2, length=3, color="#d6d3d1")
        ax.set_title(title, loc="left", fontsize=11.4, fontweight="bold", color=INK, pad=22)
        ax.text(0.0, 1.045, subtitle, transform=ax.transAxes, fontsize=8.7, color=MUTED, va="bottom")

    # ── PANEL 1 (Top-Left): Decode Speed Across All Memory Tiers (16 -> 128) ─
    ax1 = fig.add_axes((fx(PAD + 34), fy(grid_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax1, "Decode Speed by Memory Tier (16 → 128 GiB)",
             "Best profile per tier · Warm C1 vs Peak C1 tok/s (256-tok probes)")
    profiles = ["16G\nPlain", "24G\nPlain", "32G\nPlain", "48G\n+DS", "64G\n+DS", "80G\n+DS", "128G\nFull", "128G\n+DS"]
    warm_s = [6.15, 7.22, 8.65, 13.05, 17.57, 21.00, 22.74, 26.50]
    peak_s = [6.32, 7.75, 8.96, 14.43, 19.95, 24.16, 22.89, 31.07]
    x = np.arange(len(profiles))
    bw = 0.37
    b_warm = ax1.bar(x - bw / 2, warm_s, bw * 0.90, color=ORANGE, zorder=3, label="Warm C1 mean")
    b_peak = ax1.bar(x + bw / 2, peak_s, bw * 0.90, color=DEEPSEEK_BLUE, zorder=3, label="Peak C1 (code)")
    for bar, val in zip(b_warm, warm_s):
        ax1.text(bar.get_x() + bar.get_width() / 2 - 0.05, val + 0.55, f"{val + 1e-6:.1f}",
                 ha="center", va="bottom", fontsize=6.9, color=ORANGE_DARK, fontweight="bold")
    for bar, val in zip(b_peak, peak_s):
        ax1.text(bar.get_x() + bar.get_width() / 2 + 0.06, val + 0.55, f"{val + 1e-6:.1f}",
                 ha="center", va="bottom", fontsize=6.9, color=DEEPSEEK_BLUE, fontweight="bold")
    ax1.set_xticks(x, profiles, fontsize=7.8)
    ax1.set_ylabel("tok/s", fontsize=9.2, color=MUTED)
    ax1.set_ylim(0, 36.5)
    ax1.legend(loc="upper left", fontsize=8.0, frameon=True, framealpha=0.94, edgecolor=RULE)

    # ── PANEL 2 (Top-Right): End-to-End Task Accuracy (5 Suites) ────────────
    ax2 = fig.add_axes((fx(PAD + pw + gap_x + 34), fy(grid_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax2, "End-to-End Benchmark Accuracy (5 Evals)",
             "Same weights & accuracy at every 16–128 GiB tier · temp=0 / effort=50")
    suites = ["Tools\n(30)", "GSM8K\n(250)", "HumanEval\n(164)", "AIME 25\n(30)", "HMMT 26\n(33)"]
    scores = [100.0, 97.2, 97.0, 96.67, 93.94]
    fracs = ["30/30", "243/250", "159/164", "29/30", "31/33"]
    xa = np.arange(len(suites))
    bars2 = ax2.bar(xa, scores, 0.54, color=ORANGE, zorder=3)
    for bar, sc, fr in zip(bars2, scores, fracs):
        pct = "100%" if sc == 100 else f"{sc:.1f}%"
        ax2.text(bar.get_x() + bar.get_width() / 2, sc + 0.7, f"{pct}\n({fr})",
                 ha="center", va="bottom", fontsize=8.0, color=ORANGE_DARK, fontweight="bold",
                 linespacing=1.12)
    ax2.text(0.97, 0.07, "WikiText-2 PPL (64×512): 4.9244 ± 0.0889",
             transform=ax2.transAxes, ha="right", va="bottom", fontsize=8.0,
             fontweight="bold", color=INK,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#ffffff", edgecolor=RULE, alpha=0.95))
    ax2.set_xticks(xa, suites, fontsize=8.8)
    ax2.set_ylabel("Pass Rate (%)", fontsize=9.2, color=MUTED)
    ax2.set_ylim(75, 108.5)

    # ── PANEL 3 (Bottom-Left): Plain vs +DSpark Scaling (16 -> 128 GiB) ─────
    row2_top = grid_top + ph + gap_y
    ax3 = fig.add_axes((fx(PAD + 34), fy(row2_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax3, "Plain MoE Cache vs +DSpark (16 → 128 GiB)",
             "Warm C1 tok/s · DSpark crossover at 32 GiB (+21% to +49% above)")
    vx_plain = [16, 24, 32, 48, 64]
    vy_plain = [6.15, 7.22, 8.65, 10.80, 14.42]
    vx_ds = [24, 32, 48, 64, 80, 128]
    vy_ds = [5.82, 8.74, 13.05, 17.57, 21.00, 26.50]

    ax3.plot(vx_plain, vy_plain, "-o", color=SLATE, linewidth=2.2, markersize=6.0, zorder=3,
             label="Plain (--moe-cache-mib)")
    ax3.plot(vx_ds, vy_ds, "-s", color=ORANGE, linewidth=2.3, markersize=6.2, zorder=4,
             label="+ DSpark Q8_0 (k=3)")
    ax3.scatter([128], [22.74], marker="*", s=190, color=DEEPSEEK_BLUE, zorder=6,
                label="Full GPU 4×32k (22.7 tok/s)")

    ax3.annotate("Crossover\n(32 GiB)", xy=(32, 8.74), xytext=(17, 14.5),
                 fontsize=8.0, color=MUTED, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.9))
    ax3.annotate("26.5 warm\n(31.1 peak)", xy=(128, 26.50), xytext=(90, 27.6),
                 fontsize=8.1, color=ORANGE_DARK, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=ORANGE_DARK, lw=1.0))
    ax3.annotate("Full GPU\n22.7 (53.6 C4)", xy=(128, 22.74), xytext=(86, 15.6),
                 fontsize=8.0, color=DEEPSEEK_BLUE, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=DEEPSEEK_BLUE, lw=0.9))
    ax3.set_xticks([16, 24, 32, 48, 64, 80, 128], ["16", "24", "32", "48", "64", "80", "128"])
    ax3.set_xlabel("Target GPU / Unified Memory Tier (GiB)", fontsize=8.9, color=MUTED)
    ax3.set_ylabel("tok/s", fontsize=9.2, color=MUTED)
    ax3.set_xlim(10, 136)
    ax3.set_ylim(0, 33)
    ax3.legend(loc="upper left", fontsize=7.9, frameon=True, framealpha=0.94, edgecolor=RULE)

    # ── PANEL 4 (Bottom-Right): 1x GB10 Full-GPU Concurrency Scaling ────────
    ax4 = fig.add_axes((fx(PAD + pw + gap_x + 34), fy(row2_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax4, "1× GB10 Full-GPU Concurrency (4×32k Q8_0)",
             "512-tok probes · aggregate throughput scales 2.8× to 53.6 tok/s at C4")
    streams = ["C1\n(1 stream)", "C2\n(2 streams)", "C4\n(4 streams)"]
    agg_c = [19.34, 35.33, 53.56]
    per_c = [19.73, 17.95, 13.64]
    xc = np.arange(len(streams))
    bc = ax4.bar(xc, agg_c, 0.46, color=ORANGE, zorder=3, label="Aggregate throughput (tok/s)")
    ax4.plot(xc, per_c, "-o", color=DEEPSEEK_BLUE, linewidth=2.3, markersize=7.2,
             markeredgecolor="#ffffff", markeredgewidth=1.0, zorder=5,
             label="Per-stream decode (tok/s)")

    mults = ["1.0×", "1.8×", "2.8×"]
    for i, (bar, val, m) in enumerate(zip(bc, agg_c, mults)):
        lbl = f"{val:.1f}" if i == 0 else f"{val:.1f} ({m})"
        ax4.text(bar.get_x() + bar.get_width() / 2, val + 1.4, lbl,
                 ha="center", va="bottom", fontsize=9.0, color=ORANGE_DARK, fontweight="bold")
    # Per-stream labels placed neatly below/beside the blue markers
    per_offsets = [(0.26, 2.2), (0.0, -5.2), (0.0, -5.2)]
    for i, (val, (dx, dy)) in enumerate(zip(per_c, per_offsets)):
        ax4.text(xc[i] + dx, val + dy, f"{val + 1e-6:.1f}/s",
                 ha="center", va="center", fontsize=8.3, color=DEEPSEEK_BLUE, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.22", facecolor="#ffffff", edgecolor=DEEPSEEK_BLUE,
                           linewidth=0.8, alpha=0.95), zorder=6)

    ax4.set_xticks(xc, streams, fontsize=9.1)
    ax4.set_ylabel("tok/s", fontsize=9.2, color=MUTED)
    ax4.set_ylim(0, 66)
    ax4.legend(loc="upper left", fontsize=8.0, frameon=True, framealpha=0.94, edgecolor=RULE)

    # ── 5. EDITORIAL FOOTER ─────────────────────────────────────────────────
    foot_y = row2_top + ph + 56
    fig.patches.append(FancyBboxPatch(
        (fx(PAD), fy(foot_y - 14)), fx(W - 2 * PAD), 1.2 / H,
        boxstyle="square,pad=0", facecolor=RULE, edgecolor="none",
        transform=fig.transFigure, figure=fig,
    ))
    foot1 = (
        "Measured on 1× NVIDIA GB10 (121.7 GiB usable unified memory, CUDA 13.0) with stock llama.cpp 1.1.1-dev (0da2b84) "
        "and the 103.00 GiB IQ4_NL Engram streamed lazily from NVMe (--ple --lazy-mode on). 16–48 & 80 GiB ladder points reflect conservative MoE-cache floors."
    )
    foot2 = (
        "Non-truncated accuracy: Tools 30/30 (100%), GSM8K 243/250 (97.2%, 0 trunc), HumanEval 159/159 (100%), "
        "AIME 2025 29/30 (96.7%), HMMT Feb 2026 31/32 (96.9%, 1 timeout). MIT License."
    )
    for k, ln in enumerate(textwrap.wrap(foot1, 134)):
        fig.text(fx(PAD), fy(foot_y + k * 15.5), ln, fontsize=8.5, color=MUTED, va="top")
    for k, ln in enumerate(textwrap.wrap(foot2, 134)):
        fig.text(fx(PAD), fy(foot_y + 34 + k * 15.5), ln, fontsize=8.5, color=MUTED, va="top")

    fig.text(fx(PAD), fy(H - 36),
             "Checkpoint: huggingface.co/capyctl/DeepSeek-V4.1-Flash-1214-GGUF",
             fontsize=9.3, fontweight="bold", color=ORANGE_DARK, va="top")
    fig.text(fx(W - PAD), fy(H - 36),
             "Recipes: github.com/edurdias/capyctl-recipes",
             fontsize=9.3, fontweight="bold", color=INK, ha="right", va="top")

    fig.savefig(OUT_PATH, dpi=200, facecolor=BG)
    plt.close(fig)
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    build_card()

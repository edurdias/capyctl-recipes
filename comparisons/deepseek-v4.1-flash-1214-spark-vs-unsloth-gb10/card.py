"""Editorial summary card for DeepSeek-V4.1-Flash-1214 Spark-110G-v2 on 1x GB10.

Run:
    uv run --with matplotlib --with pillow --with numpy python3 \
        comparisons/deepseek-v4.1-flash-1214-spark-vs-unsloth-gb10/card.py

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

# Palette (CapyCTL light brand + high-contrast editorial hierarchy)
BG = "#ffffff"
SURFACE = "#f8f8f7"
HEADER_BG = "#f3f2f0"
INK = "#1c1917"
BODY = "#374151"
MUTED = "#57534e"
RULE = "#e5e4e2"
ORANGE = "#ea580c"       # Spark-110G v2 (primary)
ORANGE_DARK = "#c2410c"
DEEPSEEK_BLUE = "#2563eb"
TEAL = "#0f766e"         # Unsloth UD-IQ1_S
SLATE = "#78716c"        # Spark-110G v1


def build_card() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": RULE,
        "axes.linewidth": 0.9,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
    })

    W, H = 1200, 1520
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=200)
    fig.patch.set_facecolor(BG)

    fx = lambda x: x / W
    fy = lambda y: 1.0 - y / H
    PAD = 54

    # ── 1. TOP HERO TITLE + CAPYCTL LOGO ────────────────────────────────────
    fig.text(fx(PAD), fy(52), "Run", fontsize=31, fontweight="bold", color=INK, va="top")
    fig.text(fx(PAD + 114), fy(52), "DeepSeek V4.1-Flash-1214", fontsize=31,
             fontweight="bold", color=DEEPSEEK_BLUE, va="top")
    fig.text(fx(PAD), fy(100),
             "763.2B full model (552B MoE + 197B Engram)  ·  100% GPU-resident on 1× 128 GB GB10  ·  Scales down to 16–64 GiB",
             fontsize=11.3, fontweight="bold", color=MUTED, va="top")

    if LOGO_PATH.exists():
        img = Image.open(LOGO_PATH)
        lh = 44
        lw = lh * img.width / img.height
        ax_logo = fig.add_axes((fx(W - PAD - lw), fy(52 + lh), fx(lw), lh / H))
        ax_logo.imshow(img)
        ax_logo.axis("off")

    fig.patches.append(FancyBboxPatch(
        (fx(PAD), fy(130)), fx(W - 2 * PAD), 2 / H,
        boxstyle="square,pad=0", facecolor=RULE, edgecolor="none",
        transform=fig.transFigure, figure=fig,
    ))

    # ── 2. EDITORIAL SUMMARY PARAGRAPHS ─────────────────────────────────────
    y = 148
    paras = [
        ("Run DeepSeek-V4.1-Flash-1214 locally on 1× 128 GB NVIDIA GB10",
         "100% GPU-resident with 4×32k Q8_0 context (22.7 tok/s C1, 53.6 tok/s C4 agg, 15.0 s warm start) — or down to "
         "16–64 GiB via MoE LRU caching using Spark-110G-v2 (110.45 GiB backbone + 103.00 GiB NVMe Engram) on built-in "
         "engine: llamacpp (llama.cpp 1.1.1-dev, commit 0da2b84) in CapyCTL 0.4.0+."),
        ("How does a 763B model fit 100% GPU-resident on 1× GB10 (121.7 GiB usable)?",
         "The 103 GiB IQ4_NL Engram table streams lazily from NVMe (--ple + --lazy-mode on). Quantizing non-MoE dense, "
         "attention, and shared layers from Q8_0 (8.42 GiB) to Q6_K/Q5_K/Q4_K (6.03 GiB) frees 2.39 GiB for 21 IQ2_XXS "
         "ffn_down_exps layers (104.41 GiB, 792-chunk imatrix), keeping total GPU memory at 111.65 GiB (3.5–4.1 GiB free)."),
        ("Pair with DSpark Q8_0 (7.43 GiB, k=3) from 48 GiB upward",
         "Delivers +21% to +49% single-stream speedups (26.5 warm / 31.1 tok/s peak on 128 GiB; 17.6 / 20.0 on 64 GiB), "
         "beating Unsloth UD-IQ1_S on speed & memory at every tier and leading or tying 4/5 tasks."),
    ]
    for lead, body in paras:
        fig.text(fx(PAD), fy(y), lead, fontsize=11.5, fontweight="bold", color=INK, va="top")
        y += 21
        for bl in textwrap.wrap(body, width=112):
            fig.text(fx(PAD), fy(y), bl, fontsize=10.7, color=BODY, va="top")
            y += 18.5
        y += 11

    # ── 3. HARDWARE REQUIREMENTS TABLE (ROUNDED PILL TABLE) ─────────────────
    y_tbl_title = 398
    fig.text(fx(PAD), fy(y_tbl_title),
             "Table: Measured Hardware Tiers on 1× NVIDIA GB10 (103 GiB IQ4_NL Engram streamed from NVMe)",
             fontsize=12.4, fontweight="bold", color=INK, va="top")

    tbl_top = 426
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

    # ── 4. SECTION HEADER + SEPARATE CLEAN LEGEND ROW ───────────────────────
    y_sec = 550
    fig.text(fx(PAD), fy(y_sec),
             "DeepSeek-V4.1-Flash-1214 Benchmarks: Spark-110G-v2 vs v1 vs Unsloth UD-IQ1_S (1× GB10)",
             fontsize=13.2, fontweight="bold", color=INK, va="top")

    y_leg = 578
    leg_items = [
        (PAD,       "Spark-110G v2 (110.45 GiB, Q4/5/6K dense)", ORANGE, ORANGE_DARK),
        (PAD + 410, "Unsloth UD-IQ1_S (113.97 GiB)",             TEAL,   TEAL),
        (PAD + 715, "Spark-110G v1 (110.54 GiB, Q8_0 dense)",    SLATE,  MUTED),
    ]
    for lx, lab, col, tcol in leg_items:
        fig.patches.append(FancyBboxPatch(
            (fx(lx), fy(y_leg + 12)), fx(13), 11 / H,
            boxstyle="round,pad=0,rounding_size=0.002", facecolor=col, edgecolor="none",
            transform=fig.transFigure, figure=fig,
        ))
        fig.text(fx(lx + 18), fy(y_leg + 1), lab, fontsize=9.5, fontweight="bold", color=tcol, va="top")

    # Grid geometry (2 rows × 2 cols)
    grid_top = 614
    gap_x = 58
    gap_y = 82
    pw = (tbl_w - gap_x) / 2.0
    ph = 326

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

    # ── PANEL 1 (Top-Left): Head-to-Head Warm C1 Speed Across Memory Tiers ──
    ax1 = fig.add_axes((fx(PAD + 34), fy(grid_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax1, "Decode Speed Across Memory Tiers",
             "Warm C1 tok/s (256-tok probes) · higher is better")
    tiers = ["64G\nPlain", "64G\n+DSpark", "128G\n+DSpark", "128G\nFull GPU"]
    v1_s = [12.78, 15.96, 23.87, 18.00]
    ud_s = [14.21, 17.50, 25.78, 0.0]
    v2_s = [14.42, 17.57, 26.50, 22.74]
    x = np.arange(len(tiers))
    bw = 0.27
    b1 = ax1.bar(x - bw, v1_s, bw * 0.92, color=SLATE, zorder=3)
    b2 = ax1.bar(x,      ud_s, bw * 0.92, color=TEAL, zorder=3)
    b3 = ax1.bar(x + bw, v2_s, bw * 0.92, color=ORANGE, zorder=3)
    for i, bar in enumerate(b1):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, f"{v1_s[i]:.1f}",
                 ha="center", va="bottom", fontsize=7.6, color=MUTED)
    for i, bar in enumerate(b2):
        if i == 3:
            ax1.text(bar.get_x() + bar.get_width()/2, 1.4, "No\nFit", ha="center", va="bottom",
                     fontsize=7.6, fontweight="bold", color=TEAL, linespacing=1.05)
        else:
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, f"{ud_s[i]:.1f}",
                     ha="center", va="bottom", fontsize=7.6, color=TEAL, fontweight="bold")
    for i, bar in enumerate(b3):
        ax1.text(bar.get_x() + bar.get_width()/2 + 0.02, bar.get_height() + 0.5, f"{v2_s[i]:.1f}",
                 ha="center", va="bottom", fontsize=7.8, color=ORANGE_DARK, fontweight="bold")
    ax1.set_xticks(x, tiers, fontsize=8.9)
    ax1.set_ylabel("tok/s", fontsize=9.2, color=MUTED)
    ax1.set_ylim(0, 32)

    # ── PANEL 2 (Top-Right): VRAM Ladder 16 -> 128 GiB (Plain vs +DSpark) ───
    ax2 = fig.add_axes((fx(PAD + pw + gap_x + 34), fy(grid_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax2, "Smaller-Node VRAM Ladder (16 → 128 GiB)",
             "Warm C1 tok/s · DSpark crossover at 32 GiB (+21% to +49% above)")
    # Monotonic v1 ladder curves + v2 upgraded highlights at 64 & 128 GiB
    vx_plain = [16, 24, 32, 48, 64, 80]
    vy_plain = [6.15, 7.22, 8.65, 10.80, 12.78, 14.14]
    vx_ds = [24, 32, 48, 64, 80, 128]
    vy_ds = [5.82, 8.74, 13.05, 15.96, 21.00, 23.87]

    ax2.plot(vx_plain, vy_plain, "-o", color=SLATE, linewidth=2.0, markersize=5.5, zorder=3,
             label="v1 Plain (--moe-cache-mib)")
    ax2.plot(vx_ds, vy_ds, "--s", color="#fb923c", linewidth=2.0, markersize=5.5, zorder=3,
             label="v1 + DSpark Q8_0 (k=3)")
    # v2 upgraded points
    ax2.scatter([64, 128], [17.57, 26.50], marker="D", s=68, color=ORANGE, edgecolor="#ffffff",
                linewidth=0.8, zorder=5, label="v2 + DSpark (17.6 / 26.5)")
    ax2.scatter([128], [22.74], marker="*", s=175, color=DEEPSEEK_BLUE, zorder=6,
                label="v2 Full GPU 4×32k (22.7)")

    ax2.annotate("Crossover\n(32 GiB)", xy=(32, 8.74), xytext=(20, 13.8),
                 fontsize=7.9, color=MUTED, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.9))
    ax2.annotate("v2: 26.5 warm\n(31.1 peak)", xy=(128, 26.50), xytext=(89, 27.6),
                 fontsize=8.0, color=ORANGE_DARK, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=ORANGE_DARK, lw=1.0))
    ax2.annotate("v2 Full GPU\n22.7 (53.6 C4)", xy=(128, 22.74), xytext=(85, 17.6),
                 fontsize=7.9, color=DEEPSEEK_BLUE, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=DEEPSEEK_BLUE, lw=0.9))
    ax2.set_xticks([16, 24, 32, 48, 64, 80, 128], ["16", "24", "32", "48", "64", "80", "128"])
    ax2.set_xlabel("Target GPU / Unified Memory Tier (GiB)", fontsize=8.9, color=MUTED)
    ax2.set_ylabel("tok/s", fontsize=9.2, color=MUTED)
    ax2.set_xlim(10, 136)
    ax2.set_ylim(0, 33)
    ax2.legend(loc="upper left", fontsize=7.6, frameon=True, framealpha=0.94, edgecolor=RULE)

    # ── PANEL 3 (Bottom-Left): End-to-End Task Accuracy (5 Suites) ──────────
    row2_top = grid_top + ph + gap_y
    ax3 = fig.add_axes((fx(PAD + 34), fy(row2_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax3, "End-to-End Task Accuracy (5 Benchmarks)",
             "Pass rate (%) · Tools/GSM8K/HumanEval C4 temp=0 · AIME25/HMMT26 effort=50")
    suites = ["Tools\n(30)", "GSM8K\n(250)", "HumanEval\n(164)", "AIME25\n(30)", "HMMT26\n(33)"]
    v1_a = [100.0, 97.2, 93.9, 96.67, 84.85]
    ud_a = [100.0, 96.0, 97.0, 100.0, 90.91]
    v2_a = [100.0, 97.2, 97.0, 96.67, 93.94]
    xa = np.arange(len(suites))
    bw3 = 0.27
    ba1 = ax3.bar(xa - bw3, v1_a, bw3 * 0.90, color=SLATE, zorder=3)
    ba2 = ax3.bar(xa,       ud_a, bw3 * 0.90, color=TEAL, zorder=3)
    ba3 = ax3.bar(xa + bw3, v2_a, bw3 * 0.90, color=ORANGE, zorder=3)
    for bars, col, bold, dx in [(ba1, MUTED, False, -0.02), (ba2, TEAL, True, 0.0), (ba3, ORANGE_DARK, True, 0.03)]:
        for bar in bars:
            h = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2 + dx, h + 0.6,
                     f"{h:.0f}" if h == 100 else f"{h:.1f}",
                     ha="center", va="bottom", fontsize=6.9,
                     color=col, fontweight="bold" if bold else "normal")
    ax3.set_xticks(xa, suites, fontsize=8.8)
    ax3.set_ylabel("Pass Rate (%)", fontsize=9.2, color=MUTED)
    ax3.set_ylim(78, 105)

    # ── PANEL 4 (Bottom-Right): Full-GPU Concurrency Scaling ────────────────
    ax4 = fig.add_axes((fx(PAD + pw + gap_x + 34), fy(row2_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax4, "1× GB10 Full-GPU Concurrency (4×32k Q8_0)",
             "Aggregate tok/s (512-tok out) · dense quant adds +14.0% C4 throughput")
    streams = ["C1\n(1 stream)", "C2\n(2 streams)", "C4\n(4 streams)"]
    v1_c = [17.9, 30.7, 47.0]
    v2_c = [19.34, 35.33, 53.56]
    xc = np.arange(len(streams))
    bcw = 0.30
    bc1 = ax4.bar(xc - bcw/2, v1_c, bcw, color=SLATE, zorder=3, label="Spark-110G v1 (8.42 GiB Q8_0 dense)")
    bc2 = ax4.bar(xc + bcw/2, v2_c, bcw, color=ORANGE, zorder=3, label="Spark-110G v2 (6.03 GiB Q4/5/6K dense)")
    for i, (b_old, b_new) in enumerate(zip(bc1, bc2)):
        ax4.text(b_old.get_x() + bcw/2, b_old.get_height() + 1.0, f"{v1_c[i]:.1f}",
                 ha="center", va="bottom", fontsize=8.7, color=MUTED)
        gain = (v2_c[i] - v1_c[i]) / v1_c[i] * 100.0
        ax4.text(b_new.get_x() + bcw/2, b_new.get_height() + 1.0, f"{v2_c[i]:.1f}\n(+{gain:.0f}%)",
                 ha="center", va="bottom", fontsize=8.6, color=ORANGE_DARK, fontweight="bold")
    ax4.set_xticks(xc, streams, fontsize=9.1)
    ax4.set_ylabel("Aggregate tok/s", fontsize=9.2, color=MUTED)
    ax4.set_ylim(0, 67)
    ax4.legend(loc="upper left", fontsize=8.0, frameon=True, framealpha=0.94, edgecolor=RULE)

    # ── 5. EDITORIAL FOOTER ─────────────────────────────────────────────────
    foot_y = row2_top + ph + 62
    fig.patches.append(FancyBboxPatch(
        (fx(PAD), fy(foot_y - 14)), fx(W - 2 * PAD), 1.2 / H,
        boxstyle="square,pad=0", facecolor=RULE, edgecolor="none",
        transform=fig.transFigure, figure=fig,
    ))
    foot1 = (
        "Measured on 1× NVIDIA GB10 (121.7 GiB usable unified memory, CUDA 13.0) with stock llama.cpp 1.1.1-dev (0da2b84) and the shared "
        "103.00 GiB IQ4_NL Engram streamed lazily from NVMe (--ple --lazy-mode on)."
    )
    foot2 = (
        "WikiText-2 PPL (64×512): 4.9244 (Spark-110G v2), 5.0153 (v1), 4.6119 (UD-IQ1_S). "
        "Non-truncated accuracy on Spark-110G v2: Tools 30/30, GSM8K 243/250 (0 trunc), HumanEval 159/159 (100%), AIME25 29/30, HMMT26 31/32 (96.9%, 1 timeout)."
    )
    for k, ln in enumerate(textwrap.wrap(foot1, 134)):
        fig.text(fx(PAD), fy(foot_y + k * 15.5), ln, fontsize=8.5, color=MUTED, va="top")
    for k, ln in enumerate(textwrap.wrap(foot2, 134)):
        fig.text(fx(PAD), fy(foot_y + 34 + k * 15.5), ln, fontsize=8.5, color=MUTED, va="top")

    fig.text(fx(PAD), fy(H - 36),
             "Checkpoint: huggingface.co/capyctl/DeepSeek-V4.1-Flash-1214-GGUF",
             fontsize=9.3, fontweight="bold", color=ORANGE_DARK, va="top")
    fig.text(fx(W - PAD), fy(H - 36),
             "Recipes & Data: github.com/edurdias/capyctl-recipes",
             fontsize=9.3, fontweight="bold", color=INK, ha="right", va="top")

    fig.savefig(OUT_PATH, dpi=200, facecolor=BG)
    plt.close(fig)
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    build_card()

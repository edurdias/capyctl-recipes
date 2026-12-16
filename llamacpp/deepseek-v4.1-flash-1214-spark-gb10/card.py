"""Editorial summary card for CapyCTL's DeepSeek-V4.1-Flash-1214 (Spark-110G).

Reads versioned Spark-110G v2 (b200ff4c) measurement JSONs from ./data/ and
writes ./card.png.

Run:
    uv run --with matplotlib --with pillow --with numpy python3 \
        llamacpp/deepseek-v4.1-flash-1214-spark-gb10/card.py
"""
import json
from pathlib import Path
import textwrap
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
REPO = HERE.parents[1]
COMP_DATA = REPO / "comparisons" / "deepseek-v4.1-flash-1214-spark-vs-unsloth-gb10" / "data"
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
DEEPSEEK_BLUE = "#2563eb"
TEAL = "#0f766e"
SLATE = "#64748b"


def load_versioned_metrics() -> dict:
    tiers_v2 = {r["name"]: r for r in json.loads((DATA / "gb10-v2-tier-rescreen-24-80gib.json").read_text())}
    speed_v2 = {r["name"]: r for r in json.loads((COMP_DATA / "spark-110g-v2-speed-screen.json").read_text())}
    conc_v2 = json.loads((DATA / "gb10-sec3-concurrency-v2.json").read_text())
    sustain_v2 = json.loads((DATA / "gb10-sec3-sustain-30min-v2.json").read_text())
    sec2_v2 = {r["name"]: r for r in json.loads((DATA / "gb10-sec2-dspark-matched-pmin.json").read_text())}
    p1a_lap = {r["label"]: r for r in json.loads((DATA / "rtx4090-laptop-16gib-phase1a-ubatch.json").read_text())}
    p1a_gb10 = {r["label"]: r for r in json.loads((DATA / "gb10-16gib-sim-phase1a-ubatch.json").read_text())}

    lap_ub1024 = p1a_lap["ub1024_dio1"]["turns"]
    gb10_ub1024 = p1a_gb10["ub1024_dio1"]["turns"]

    return {
        # All-v2 256-tok warm/peak C1 ladder (GB10 simulated tiers + 128 GiB native)
        "t16_gb10_warm": 7.67, "t16_gb10_peak": 7.94,  # 16gib-disk-only (6000 MiB, 1x32k Q8_0)
        "t16_lap_warm": round(sum(t["decode_tps"] for t in lap_ub1024) / len(lap_ub1024), 2),
        "t16_lap_peak": round(max(t["decode_tps"] for t in lap_ub1024), 2),
        "t16_lap_4k_ttft": lap_ub1024[0]["ttft_s"],
        "t16_gb10_4k_ttft": gb10_ub1024[0]["ttft_s"],
        "t24_warm": tiers_v2["24g_plain_base"]["warm_decode_tps"],
        "t24_peak": tiers_v2["24g_plain_base"]["peak_decode_tps"],
        "t32_warm": tiers_v2["32g_plain_tuned"]["warm_decode_tps"],
        "t32_peak": tiers_v2["32g_plain_tuned"]["peak_decode_tps"],
        "t48_plain": tiers_v2["48g_plain_base"]["warm_decode_tps"],
        "t48_warm": tiers_v2["48g_dspark_tuned"]["warm_decode_tps"],
        "t48_peak": tiers_v2["48g_dspark_tuned"]["peak_decode_tps"],
        "t64_plain": speed_v2["64gib-plain"]["warm_decode_tps"],
        "t64_warm": speed_v2["64gib-dspark"]["warm_decode_tps"],
        "t64_peak": speed_v2["64gib-dspark"]["peak_decode_tps"],
        "t80_plain": tiers_v2["80g_plain_base"]["warm_decode_tps"],
        "t80_warm": tiers_v2["80g_dspark_tuned"]["warm_decode_tps"],
        "t80_peak": tiers_v2["80g_dspark_tuned"]["peak_decode_tps"],
        "t128_full_warm": speed_v2["128gib-full-gpu"]["warm_decode_tps"],
        "t128_full_peak": speed_v2["128gib-full-gpu"]["peak_decode_tps"],
        "t128_ds_warm": speed_v2["128gib-dspark"]["warm_decode_tps"],
        "t128_ds_peak": speed_v2["128gib-dspark"]["peak_decode_tps"],
        "t128_ds_code_mean": sec2_v2["const86g_dspark_p00"]["summary"]["mean_decode_tps"],
        "conc_plain": conc_v2["fullgpu_plain"]["levels"],
        "conc_dspark": conc_v2["cache86g_dspark"]["levels"],
        "sustain": sustain_v2["summary"],
    }


def build_card() -> None:
    m = load_versioned_metrics()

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
    fig.text(fx(PAD), fy(50), "Run", fontsize=31, fontweight="bold", color=INK, va="top")
    fig.text(fx(PAD + 114), fy(50), "DeepSeek V4.1-Flash-1214", fontsize=31,
             fontweight="bold", color=DEEPSEEK_BLUE, va="top")
    fig.text(fx(PAD), fy(98),
             "763.2B full model (552B MoE + 197B Engram)  ·  GPU-resident backbone on 1× GB10  ·  Scales down to 16 GiB",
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
    s = m["sustain"]
    paras = [
        ("Run DeepSeek-V4.1-Flash-1214 locally on 1× 128 GB NVIDIA GB10 or a 16 GiB GPU",
         f"Primary profile runs a 110.45 GiB GPU-resident backbone + 103.00 GiB NVMe-backed Engram with 4×32k Q8_0 context "
         f"(22.7 tok/s C1, 49.2–53.6 C4 agg, 15.0 s start) on stock llama.cpp 1.1.1-dev (0da2b84) in CapyCTL."),
        ("How does a 763B model fit on 1× GB10 (121.7 GiB usable) and down to 16 GiB VRAM?",
         "The 103 GiB IQ4_NL Engram streams lazily from NVMe (--ple --lazy-mode on, 0 GiB GPU). Non-MoE attention, dense, "
         "and shared layers are quantized to Q6_K/Q5_K/Q4_K (6.03 GiB) + imatrix-calibrated routed experts (104.41 GiB), "
         "fitting in 111.65 GiB GPU (3.5–4.1 GiB free) or down to 14.0–14.8 GiB via Direct I/O MoE LRU caching."),
        ("Sustain 2 simultaneous agents >20 tok/s per stream on 1× GB10 with DSpark Q8_0 (k=3)",
         f"86 GiB MoE cache + DSpark (p_min=0.0) sustains C2 for 30 min at P25={s['per_stream_decode_p25']:.1f} / "
         f"P50={s['per_stream_decode_p50']:.1f} tok/s per stream ({s['agg_tps_p50']:.1f} agg, 0 failures) and "
         f"35.6–42.6 tok/s at C1; physical 16 GiB RTX 4090 Laptop delivers 5.1–5.3 tok/s."),
    ]
    for lead, body in paras:
        fig.text(fx(PAD), fy(y), lead, fontsize=11.4, fontweight="bold", color=INK, va="top")
        y += 20
        for bl in textwrap.wrap(body, width=114):
            fig.text(fx(PAD), fy(y), bl, fontsize=10.5, color=BODY, va="top")
            y += 18.0
        y += 10

    # ── 3. HARDWARE PROFILES TABLE (ROUNDED PILL TABLE) ─────────────────────
    y_tbl_title = max(408, y + 6)
    fig.text(fx(PAD), fy(y_tbl_title),
             "Table: Measured Deployment Profiles (Spark-110G, 103 GiB IQ4_NL Engram on NVMe; 16–80 GiB GB10-simulated)",
             fontsize=11.8, fontweight="bold", color=INK, va="top")

    tbl_top = y_tbl_title + 26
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
        ("16 GiB", f"{m['t16_lap_warm']:.1f} / {m['t16_gb10_warm']:.1f} t/s", "4090 Laptop / GB10 sim\n14.0–14.8 GiB VRAM", False),
        ("24–32 GiB", f"{m['t24_warm']:.1f}–{m['t32_warm'] + 1e-6:.1f} t/s", "Plain MoE cache (sim)\n18.1–27.9 GiB GPU", False),
        ("48 GiB", f"{m['t48_warm']:.1f} tok/s", "+DSpark (+40%, sim)\n42.8 GiB GPU", False),
        ("64 GiB", f"{m['t64_warm']:.1f} tok/s", "+DSpark (14.4 plain)\n52.5 GiB GPU", False),
        ("80 GiB", f"{m['t80_warm']:.1f} tok/s", "+DSpark (+57%, sim)\n76.0 GiB GPU", False),
        ("128 GiB (1× GB10)", f"C2: {s['per_stream_decode_p25']:.1f} P25/s", "86G+DS: 47.3 agg (30m)\nFull GPU: 22.7 C1 / 49–54 C4", True),
    ]
    col_ws = [0.16, 0.145, 0.145, 0.145, 0.145, 0.26]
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
        fig.text(fx(cx + 10), fy(tbl_top + 10), hdr, fontsize=10.2, fontweight="bold",
                 color=ORANGE_DARK if hi else INK, va="top")
        fig.text(fx(cx + 10), fy(tbl_top + hdr_h + 10), val, fontsize=11.0, fontweight="bold",
                 color=ORANGE_DARK if hi else INK, va="top")
        fig.text(fx(cx + 10), fy(tbl_top + hdr_h + 32), sub, fontsize=8.4,
                 color=MUTED, va="top", linespacing=1.35)
        cx += cw

    # ── 4. SECTION HEADER ───────────────────────────────────────────────────
    y_sec = tbl_top + tbl_h + 22
    fig.text(fx(PAD), fy(y_sec),
             "DeepSeek-V4.1-Flash-1214 (Spark-110G) Benchmarks — Versioned Measurements",
             fontsize=13.2, fontweight="bold", color=INK, va="top")

    grid_top = y_sec + 36
    gap_x = 58
    gap_y = 82
    pw = (tbl_w - gap_x) / 2.0
    ph = 322

    def style_ax(ax, title, subtitle):
        ax.set_facecolor(SURFACE)
        ax.grid(True, axis="y", color=RULE, linewidth=0.8, zorder=0)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.spines["left"].set_color(RULE)
        ax.spines["bottom"].set_color("#d6d3d1")
        ax.tick_params(labelsize=9.0, length=3, color="#d6d3d1")
        ax.set_title(title, loc="left", fontsize=11.2, fontweight="bold", color=INK, pad=22)
        ax.text(0.0, 1.045, subtitle, transform=ax.transAxes, fontsize=8.5, color=MUTED, va="bottom")

    # ── PANEL 1 (Top-Left): Decode Speed Across All Memory Tiers (v2 only!) ─
    ax1 = fig.add_axes((fx(PAD + 34), fy(grid_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax1, "Decode Speed by Memory Tier (16 → 128 GiB)",
             "Best profile per tier · Warm C1 vs Peak C1 tok/s (16–80G GB10-sim + 4090L)")
    profiles = ["16G\n4090L", "16G\nsim", "24G\nsim", "32G\nsim", "48G\n+DS", "64G\n+DS", "80G\n+DS", "128G\nFull", "128G\n+DS"]
    warm_s = [m["t16_lap_warm"], m["t16_gb10_warm"], m["t24_warm"], m["t32_warm"], m["t48_warm"], m["t64_warm"], m["t80_warm"], m["t128_full_warm"], m["t128_ds_warm"]]
    peak_s = [m["t16_lap_peak"], m["t16_gb10_peak"], m["t24_peak"], m["t32_peak"], m["t48_peak"], m["t64_peak"], m["t80_peak"], m["t128_full_peak"], m["t128_ds_peak"]]
    x = np.arange(len(profiles))
    bw = 0.37
    b_warm = ax1.bar(x - bw / 2, warm_s, bw * 0.90, color=ORANGE, zorder=3, label="Warm C1 mean")
    b_peak = ax1.bar(x + bw / 2, peak_s, bw * 0.90, color=DEEPSEEK_BLUE, zorder=3, label="Peak C1 (code)")
    for bar, val in zip(b_warm, warm_s):
        ax1.text(bar.get_x() + bar.get_width() / 2 - 0.05, val + 0.55, f"{val + 1e-6:.1f}",
                 ha="center", va="bottom", fontsize=6.4, color=ORANGE_DARK, fontweight="bold")
    for bar, val in zip(b_peak, peak_s):
        ax1.text(bar.get_x() + bar.get_width() / 2 + 0.06, val + 0.55, f"{val + 1e-6:.1f}",
                 ha="center", va="bottom", fontsize=6.4, color=DEEPSEEK_BLUE, fontweight="bold")
    ax1.set_xticks(x, profiles, fontsize=7.3)
    ax1.set_ylabel("tok/s", fontsize=9.0, color=MUTED)
    ax1.set_ylim(0, 36.5)
    ax1.legend(loc="upper left", fontsize=7.8, frameon=True, framealpha=0.94, edgecolor=RULE)

    # ── PANEL 2 (Top-Right): End-to-End Task Accuracy (5 Evals) ─────────────
    ax2 = fig.add_axes((fx(PAD + pw + gap_x + 34), fy(grid_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax2, "End-to-End Benchmark Accuracy (5 Evals)",
             "Measured on 1× GB10 GPU-resident backbone · truncs/timeouts counted")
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
             transform=ax2.transAxes, ha="right", va="bottom", fontsize=7.9,
             fontweight="bold", color=INK,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#ffffff", edgecolor=RULE, alpha=0.95))
    ax2.set_xticks(xa, suites, fontsize=8.6)
    ax2.set_ylabel("Pass Rate (%)", fontsize=9.0, color=MUTED)
    ax2.set_ylim(75, 108.5)

    # ── PANEL 3 (Bottom-Left): Plain vs +DSpark Scaling (GB10-sim 16->128) ──
    row2_top = grid_top + ph + gap_y
    ax3 = fig.add_axes((fx(PAD + 34), fy(row2_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax3, "Plain MoE Cache vs +DSpark (GB10, 16 → 128 GiB)",
             "Warm C1 tok/s · DSpark adds +22% to +57% from 48 GiB up")
    vx_plain = [16, 24, 32, 48, 64, 80]
    vy_plain = [m["t16_gb10_warm"], m["t24_warm"], m["t32_warm"], m["t48_plain"], m["t64_plain"], m["t80_plain"]]
    vx_ds = [48, 64, 80, 128]
    vy_ds = [m["t48_warm"], m["t64_warm"], m["t80_warm"], m["t128_ds_warm"]]

    ax3.plot(vx_plain, vy_plain, "-o", color=SLATE, linewidth=2.2, markersize=6.0, zorder=3,
             label="Plain (--moe-cache-mib)")
    ax3.plot(vx_ds, vy_ds, "-s", color=ORANGE, linewidth=2.3, markersize=6.2, zorder=4,
             label="+ DSpark Q8_0 (k=3, p_min=0)")
    ax3.scatter([128], [m["t128_full_warm"]], marker="*", s=190, color=DEEPSEEK_BLUE, zorder=6,
                label=f"Full GPU 4×32k ({m['t128_full_warm']:.1f} tok/s)")

    ax3.annotate("+40% vs plain", xy=(48, m["t48_warm"]), xytext=(20, 21.0),
                 fontsize=7.9, color=ORANGE_DARK, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=ORANGE_DARK, lw=0.9))
    ax3.annotate(f"26.5 warm / 35.6 code\n(up to 42.6 peak)", xy=(128, m["t128_ds_warm"]), xytext=(70, 29.2),
                 fontsize=7.8, color=ORANGE_DARK, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=ORANGE_DARK, lw=1.0))
    ax3.annotate("Full GPU\n22.7 C1 / 49–54 C4", xy=(128, m["t128_full_warm"]), xytext=(86, 11.2),
                 fontsize=7.8, color=DEEPSEEK_BLUE, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=DEEPSEEK_BLUE, lw=0.9))
    ax3.set_xticks([16, 24, 32, 48, 64, 80, 128], ["16", "24", "32", "48", "64", "80", "128"])
    ax3.set_xlabel("Target GPU / Unified Memory Tier (GiB, 16–80 GiB GB10-sim)", fontsize=8.4, color=MUTED)
    ax3.set_ylabel("tok/s", fontsize=9.0, color=MUTED)
    ax3.set_xlim(10, 136)
    ax3.set_ylim(0, 35)
    ax3.legend(loc="upper left", fontsize=7.6, frameon=True, framealpha=0.94, edgecolor=RULE)

    # ── PANEL 4 (Bottom-Right): 1x GB10 Concurrency (Per-Stream P25 vs 20t/s)
    ax4 = fig.add_axes((fx(PAD + pw + gap_x + 34), fy(row2_top + ph), fx(pw - 36), (ph - 46) / H))
    style_ax(ax4, "1× GB10 Multi-Agent Concurrency (Per-Stream P25)",
             "4×32k Q8_0 · 86G+DSpark sustains 2 agents >20 tok/s P25 for 30 min")
    streams = ["C1\n(1 agent)", "C2\n(2 agents)", "C4\n(4 agents)"]
    p25_plain = [m["conc_plain"]["C1"]["per_stream_decode_p25"],
                 m["conc_plain"]["C2"]["per_stream_decode_p25"],
                 m["conc_plain"]["C4"]["per_stream_decode_p25"]]
    p25_ds = [m["conc_dspark"]["C1"]["per_stream_decode_p25"],
              m["conc_dspark"]["C2"]["per_stream_decode_p25"],
              m["conc_dspark"]["C4"]["per_stream_decode_p25"]]
    xc = np.arange(len(streams))
    bcw = 0.34
    b1 = ax4.bar(xc - bcw / 2, p25_plain, bcw * 0.92, color=DEEPSEEK_BLUE, zorder=3,
                 label="Full-GPU Plain (49.2 agg @ C4)")
    b2 = ax4.bar(xc + bcw / 2, p25_ds, bcw * 0.92, color=ORANGE, zorder=3,
                 label="86G + DSpark (47.3 agg @ C2 30m)")
    ax4.axhline(20.0, color=TEAL, linestyle="--", linewidth=1.4, zorder=4, label="20 tok/s P25 target")

    for bar, val in zip(b1, p25_plain):
        ax4.text(bar.get_x() + bar.get_width() / 2, val + 0.65, f"{val:.1f}",
                 ha="center", va="bottom", fontsize=8.3, color=DEEPSEEK_BLUE, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.12", facecolor=SURFACE, edgecolor="none", alpha=0.85), zorder=5)
    for idx, (bar, val) in enumerate(zip(b2, p25_ds)):
        extra = f"\n(30m: {s['per_stream_decode_p25']:.1f})" if idx == 1 else ""
        ax4.text(bar.get_x() + bar.get_width() / 2, val + 0.7, f"{val:.1f}{extra}",
                 ha="center", va="bottom", fontsize=8.0, color=ORANGE_DARK, fontweight="bold", linespacing=1.1)

    ax4.set_xticks(xc, streams, fontsize=8.8)
    ax4.set_ylabel("Per-Stream P25 (tok/s)", fontsize=9.0, color=MUTED)
    ax4.set_ylim(0, 36.5)
    ax4.legend(loc="upper right", fontsize=7.5, frameon=True, framealpha=0.94, edgecolor=RULE)

    # ── 5. EDITORIAL FOOTER ─────────────────────────────────────────────────
    foot_y = row2_top + ph + 56
    fig.patches.append(FancyBboxPatch(
        (fx(PAD), fy(foot_y - 14)), fx(W - 2 * PAD), 1.2 / H,
        boxstyle="square,pad=0", facecolor=RULE, edgecolor="none",
        transform=fig.transFigure, figure=fig,
    ))
    foot1 = (
        "Measured on 1× NVIDIA GB10 (121.7 GiB usable, CUDA 13.0) and physical 16 GiB RTX 4090 Laptop (61 GiB RAM, NVMe) with "
        "stock llama.cpp 1.1.1-dev (0da2b84), checkpoint b200ff4c, and 103.00 GiB IQ4_NL Engram on NVMe (--ple --lazy-mode on)."
    )
    foot2 = (
        "16–80 GiB GB10 tiers simulate bounded VRAM via --moe-cache-mib + LLAMA_MOE_CACHE_DIRECT_IO=1. "
        "Eval scores count all truncations & timeouts (HumanEval 159/159 non-trunc; HMMT 31/32 excl. 1 timeout). MIT License."
    )
    for k, ln in enumerate(textwrap.wrap(foot1, 134)):
        fig.text(fx(PAD), fy(foot_y + k * 15.5), ln, fontsize=8.4, color=MUTED, va="top")
    for k, ln in enumerate(textwrap.wrap(foot2, 134)):
        fig.text(fx(PAD), fy(foot_y + 34 + k * 15.5), ln, fontsize=8.4, color=MUTED, va="top")

    fig.text(fx(PAD), fy(H - 34),
             "Checkpoint: huggingface.co/capyctl/DeepSeek-V4.1-Flash-1214-GGUF",
             fontsize=9.2, fontweight="bold", color=ORANGE_DARK, va="top")
    fig.text(fx(W - PAD), fy(H - 34),
             "Recipes & Data: github.com/edurdias/capyctl-recipes",
             fontsize=9.2, fontweight="bold", color=INK, ha="right", va="top")

    fig.savefig(OUT_PATH, dpi=200, facecolor=BG)
    plt.close(fig)
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    build_card()

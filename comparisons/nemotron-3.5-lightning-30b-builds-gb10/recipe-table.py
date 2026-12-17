#!/usr/bin/env python3
"""Render summary.svg from the retained final matrix: python3 -B recipe-table.py."""
import base64
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    matrix = json.loads((HERE / 'bench/final-matrix.json').read_text())
    logo = HERE.parents[1] / 'tools/shardiolabs-bench/assets/keystone-header-light.webp'
    encoded = base64.b64encode(logo.read_bytes()).decode()
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="960" viewBox="0 0 1400 960">',
             '<rect width="1400" height="960" fill="#fafaf9"/>',
             '<style>text{font-family:Arial,sans-serif;fill:#292524}</style>',
             f'<image x="50" y="20" width="240" height="55" href="data:image/webp;base64,{encoded}"/>']

    def text(x, y, value, size=21):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}">{escape(value)}</text>')

    text(50, 125, 'Nemotron 3.5 Lightning 30B-A3B: faster, but neither build qualifies', 30)
    text(50, 165, 'One GB10 · SGLang 0.5.22 · matched settings · no checkpoint or recipe release')
    text(50, 215, 'Short-prompt aggregate tokens/s (includes prefill)', 25)
    candidates = [('nvidia', "NVIDIA's NVFP4 checkpoint", '#89939e'),
                  ('mamba_in', 'Input only (unpublished)', '#0f766e'),
                  ('in_attention', 'Input + attention (unpublished)', '#2563eb')]
    for j, streams in enumerate([1, 2, 4, 8]):
        y = 245 + j * 106
        text(50, y + 25, f'{streams} stream(s)')
        for i, (key, label, color) in enumerate(candidates):
            value = matrix['timings'][key + '_aggregate'][j]
            width = value / 260 * 830
            yy = y + i * 28
            parts.append(f'<rect x="225" y="{yy}" width="{width:.2f}" height="23" fill="{color}"/>')
            text(235 + width, yy + 18, f'{value:.1f}', 18)
    text(50, 700, 'Full HumanEval looping: both candidates FAIL the 16.681% Wilson upper gate', 25)
    for i, (key, label, color) in enumerate(candidates):
        quality = matrix['full_quality'][key]
        y = 740 + i * 40
        parts.append(f'<rect x="50" y="{y-18}" width="18" height="18" fill="{color}"/>')
        text(85, y, f'{label}: {quality["looping"][2]}/164 loops · {quality["correct"][2]}/164 coding passes')
    text(50, 875, 'Both pass accuracy, truncation, errors and tools. I keep NVIDIA’s pinned checkpoint.', 22)
    text(50, 915, 'Both lose 110k aggregate, 24k/four-stream aggregate and every measured long-context TTFT.', 19)
    parts.append('</svg>')
    (HERE / 'summary.svg').write_text('\n'.join(parts) + '\n')


if __name__ == '__main__':
    main()

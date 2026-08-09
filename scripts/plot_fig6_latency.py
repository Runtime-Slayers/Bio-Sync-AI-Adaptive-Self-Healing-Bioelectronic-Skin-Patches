#!/usr/bin/env python3
"""
Plot Figure 6: Response Latency (Log-Scale) & Power Breakdown Comparison
Generates fig6_latency_power.png at 300 DPI in root & subrepo figures/ directories.
"""

import matplotlib.pyplot as plt
import numpy as np
import csv
import os

def read_data(filepath):
    names, vals = [], []
    with open(filepath, 'r') as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            names.append(row[0].replace('\\n', '\n'))
            vals.append(float(row[1]))
    return names, vals

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(script_dir, '..'))
    if os.path.basename(root_dir).startswith('Runtime-Slayers'):
        root_dir = os.path.abspath(os.path.join(root_dir, '..'))

    lat_file = os.path.join(root_dir, 'data', 'latency_comparison.csv')
    pow_file = os.path.join(root_dir, 'data', 'power_comparison.csv')

    systems_lat, latency = read_data(lat_file)
    systems_pow, power = read_data(pow_file)

    # Plotting
    fig, axs = plt.subplots(1, 2, figsize=(14, 6))

    # (a) Latency (Log Scale)
    y_pos = np.arange(len(systems_lat))
    axs[0].barh(y_pos, latency, align='center', color=['#2196F3', '#FF9800', '#9C27B0', '#F44336'])
    axs[0].set_yticks(y_pos)
    axs[0].set_yticklabels(systems_lat, fontsize=10)
    axs[0].invert_yaxis()  # labels read top-to-bottom
    axs[0].set_xlabel('Therapeutic Decision Latency (ms) [Log Scale]', fontsize=11)
    axs[0].set_title('(a) Therapeutic Response Latency Comparison', fontweight='bold', fontsize=12)
    axs[0].set_xscale('log')

    for i, v in enumerate(latency):
        val_str = f"{v:g}ms" if v < 1000 else f"{v/1000:g}s"
        axs[0].text(v * 1.15, i, val_str, va='center', fontsize=9, fontweight='bold')

    axs[0].set_xlim(1, 500000)
    axs[0].grid(True, which="both", ls="--", alpha=0.3)

    # (b) Relative Power Consumption Breakdown
    colors = ['#2196F3', '#9C27B0', '#FF9800']
    explode = (0.08, 0, 0)
    wedges, texts, autotexts = axs[1].pie(
        power, explode=explode, labels=systems_pow, colors=colors,
        autopct='%1.1f%%', shadow=False, startangle=140,
        textprops=dict(fontsize=10)
    )
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_weight('bold')

    axs[1].axis('equal')
    axs[1].set_title('(b) BioSync-AI Power Consumption Breakdown (mW)', fontweight='bold', fontsize=12)

    plt.suptitle('BioSync-AI Latency Efficiency and System Power Footprint Analysis', fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()

    target_fig_dirs = [
        os.path.join(root_dir, 'figures'),
        os.path.join(root_dir, 'Runtime-Slayers-Bio-Sync-AI-Adaptive-Self-Healing-Bioelectronic-Skin-Patches-f7716a0', 'figures')
    ]

    for f_dir in target_fig_dirs:
        os.makedirs(f_dir, exist_ok=True)
        fig_path = os.path.join(f_dir, 'fig6_latency_power.png')
        plt.savefig(fig_path, dpi=300, bbox_inches='tight')
        print(f"Figure 6 generated successfully: {fig_path}")

    plt.close()

if __name__ == '__main__':
    main()

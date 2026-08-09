#!/usr/bin/env python3
"""
Plot Figure 5: Multi-Dimensional Performance Radar Comparison
Generates fig5_radar_comparison.png at 300 DPI in root & subrepo figures/ directories.
"""

import matplotlib.pyplot as plt
import numpy as np
from math import pi
import csv
import os

def read_radar_csv(filepath):
    categories = []
    bio_sync = []
    fitbit = []
    pumps = []
    with open(filepath, 'r') as f:
        reader = csv.reader(f)
        next(reader) # skip header
        for row in reader:
            categories.append(row[0].replace('\\n', '\n'))
            bio_sync.append(float(row[1]))
            fitbit.append(float(row[2]))
            pumps.append(float(row[3]))
    return categories, bio_sync, fitbit, pumps

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(script_dir, '..'))
    if os.path.basename(root_dir).startswith('Runtime-Slayers'):
        root_dir = os.path.abspath(os.path.join(root_dir, '..'))

    data_file = os.path.join(root_dir, 'data', 'radar_comparison.csv')
    categories, values_biosync, values_fitbit, values_pumps = read_radar_csv(data_file)
    N = len(categories)

    # Plotting
    angles = [n / float(N) * 2 * pi for n in range(N)]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

    ax.set_theta_offset(pi / 2)
    ax.set_theta_direction(-1)
    plt.xticks(angles[:-1], categories, size=10)
    ax.set_rlabel_position(0)
    plt.yticks([0.2, 0.4, 0.6, 0.8, 1.0], ["0.2", "0.4", "0.6", "0.8", "1.0"], color="grey", size=9)
    plt.ylim(0, 1.0)

    # BioSync-AI
    val1 = values_biosync + values_biosync[:1]
    ax.plot(angles, val1, linewidth=2.5, linestyle='solid', label='BioSync-AI', color='#2196F3')
    ax.fill(angles, val1, '#2196F3', alpha=0.15)

    # Fitbit
    val2 = values_fitbit + values_fitbit[:1]
    ax.plot(angles, val2, linewidth=2, linestyle='solid', label='Fitbit/Apple Watch', color='#FF9800')
    ax.fill(angles, val2, '#FF9800', alpha=0.1)

    # Med Pumps
    val3 = values_pumps + values_pumps[:1]
    ax.plot(angles, val3, linewidth=2, linestyle='solid', label='Traditional Med. Pumps', color='#9C27B0')
    ax.fill(angles, val3, '#9C27B0', alpha=0.1)

    plt.title('Multi-Dimensional Performance Radar Comparison', size=14, y=1.1, fontweight='bold')
    plt.legend(loc='upper right', bbox_to_anchor=(1.35, 1.1), fontsize=10)
    plt.tight_layout()

    target_fig_dirs = [
        os.path.join(root_dir, 'figures'),
        os.path.join(root_dir, 'Runtime-Slayers-Bio-Sync-AI-Adaptive-Self-Healing-Bioelectronic-Skin-Patches-f7716a0', 'figures')
    ]

    for f_dir in target_fig_dirs:
        os.makedirs(f_dir, exist_ok=True)
        fig_path = os.path.join(f_dir, 'fig5_radar_comparison.png')
        plt.savefig(fig_path, dpi=300, bbox_inches='tight')
        print(f"Figure 5 generated successfully: {fig_path}")

    plt.close()

if __name__ == '__main__':
    main()

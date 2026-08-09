#!/usr/bin/env python3
"""
Plot Figure 4: Key Performance Metrics Comparison (BioSync-AI vs Existing Systems)
Generates fig4_performance_metrics.png at 300 DPI in root & subrepo figures/ directories.
"""

import matplotlib.pyplot as plt
import numpy as np
import csv
import os

def read_metrics_csv(filepath):
    metrics = []
    bio_sync = []
    fitbit = []
    pumps = []
    with open(filepath, 'r') as f:
        reader = csv.reader(f)
        next(reader) # skip header
        for row in reader:
            metrics.append(row[0].replace('\\n', '\n'))
            bio_sync.append(float(row[1]))
            fitbit.append(float(row[2]))
            pumps.append(float(row[3]))
    return metrics, bio_sync, fitbit, pumps

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(script_dir, '..'))
    if os.path.basename(root_dir).startswith('Runtime-Slayers'):
        root_dir = os.path.abspath(os.path.join(root_dir, '..'))

    data_file = os.path.join(root_dir, 'data', 'performance_comparison.csv')
    metrics, bio_sync, fitbit, pumps = read_metrics_csv(data_file)

    # Plotting
    fig, ax = plt.subplots(figsize=(10, 6))

    x = np.arange(len(metrics))
    width = 0.25

    rects1 = ax.bar(x - width, bio_sync, width, label='BioSync-AI', color='#2196F3')
    rects2 = ax.bar(x, fitbit, width, label='Fitbit/Apple Watch', color='#FF9800')
    rects3 = ax.bar(x + width, pumps, width, label='Traditional Med. Pumps', color='#9C27B0')

    ax.set_ylabel('Performance Score (%)', fontsize=12)
    ax.set_title('BioSync-AI vs. Existing Systems: Key Performance Metrics', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=10)
    ax.legend(loc='upper right', fontsize=10)
    ax.set_ylim(0, 115)

    def autolabel(rects):
        """Attach a text label above each bar."""
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.1f}%' if isinstance(height, float) else f'{height}%',
                        xy=(rect.get_x() + rect.get_width() / 2, min(height, 100)),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=8, color=rect.get_facecolor(), fontweight='bold')

    autolabel(rects1)
    autolabel(rects2)
    autolabel(rects3)

    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()

    target_fig_dirs = [
        os.path.join(root_dir, 'figures'),
        os.path.join(root_dir, 'Runtime-Slayers-Bio-Sync-AI-Adaptive-Self-Healing-Bioelectronic-Skin-Patches-f7716a0', 'figures')
    ]

    for f_dir in target_fig_dirs:
        os.makedirs(f_dir, exist_ok=True)
        fig_path = os.path.join(f_dir, 'fig4_performance_metrics.png')
        plt.savefig(fig_path, dpi=300, bbox_inches='tight')
        print(f"Figure 4 generated successfully: {fig_path}")

    plt.close()

if __name__ == '__main__':
    main()

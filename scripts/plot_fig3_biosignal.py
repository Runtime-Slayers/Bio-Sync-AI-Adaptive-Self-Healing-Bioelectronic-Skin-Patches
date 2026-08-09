#!/usr/bin/env python3
"""
Plot Figure 3: BioSync-AI Real-Time Biosignal Monitoring & Therapeutic Response
Generates fig3_biosignal_dynamics.png at 300 DPI in root & subrepo figures/ directories.
"""

import numpy as np
import matplotlib.pyplot as plt
import csv
import os

def read_csv(filepath):
    x, y = [], []
    with open(filepath, 'r') as f:
        reader = csv.reader(f)
        next(reader) # skip header
        for row in reader:
            x.append(float(row[0]))
            y.append(float(row[1]))
    return np.array(x), np.array(y)

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(script_dir, '..'))
    if os.path.basename(root_dir).startswith('Runtime-Slayers'):
        root_dir = os.path.abspath(os.path.join(root_dir, '..'))

    data_file_a = os.path.join(root_dir, 'data', 'stable_state.csv')
    data_file_b = os.path.join(root_dir, 'data', 'mild_inflammation.csv')
    data_file_c = os.path.join(root_dir, 'data', 'high_infection.csv')
    data_file_d = os.path.join(root_dir, 'data', 'servo_response.csv')

    # Read data
    t_a, bio_a = read_csv(data_file_a)
    t_b, bio_b = read_csv(data_file_b)
    t_c, bio_c = read_csv(data_file_c)
    bio_load, angle = read_csv(data_file_d)

    # Plotting
    fig, axs = plt.subplots(2, 2, figsize=(14, 8))

    # (a) Stable
    axs[0, 0].plot(t_a, bio_a, color='#2E7D32', linewidth=1.8)
    axs[0, 0].axhline(y=1.5, color='#FF9800', linestyle='--', alpha=0.8, label='Mild threshold')
    axs[0, 0].axhline(y=2.5, color='#F44336', linestyle='--', alpha=0.8, label='Critical threshold')
    axs[0, 0].set_title('(a) Homeostasis / Stable Baseline', fontweight='bold')
    axs[0, 0].set_xlabel('Time (Hours)')
    axs[0, 0].set_ylabel('Bio-Signal (a.u.)')
    axs[0, 0].set_ylim(-1, 4)
    axs[0, 0].legend(loc='upper right')
    axs[0, 0].grid(True, alpha=0.3)

    # (b) Mild Inflammation
    axs[0, 1].plot(t_b, bio_b, color='#1976D2', linewidth=1.8)
    axs[0, 1].axhline(y=1.5, color='#FF9800', linestyle='--', alpha=0.8)
    axs[0, 1].axhline(y=2.5, color='#F44336', linestyle='--', alpha=0.8)
    axs[0, 1].fill_between(t_b, -1, 4, where=(t_b > 5), color='#FF9800', alpha=0.15, label='Drug dosing active')
    axs[0, 1].set_title('(b) Mild Inflammation + Agentic Dosing', fontweight='bold')
    axs[0, 1].set_xlabel('Time (Hours)')
    axs[0, 1].set_ylabel('Bio-Signal (a.u.)')
    axs[0, 1].set_ylim(-1, 4)
    axs[0, 1].legend(loc='upper right')
    axs[0, 1].grid(True, alpha=0.3)

    # (c) High Infection
    axs[1, 0].plot(t_c, bio_c, color='#D32F2F', linewidth=1.8)
    axs[1, 0].axhline(y=1.5, color='#FF9800', linestyle='--', alpha=0.8)
    axs[1, 0].axhline(y=2.5, color='#F44336', linestyle='--', alpha=0.8)
    axs[1, 0].fill_between(t_c, -1, 5, color='#D32F2F', alpha=0.15, label='Max-dose active')
    axs[1, 0].set_title('(c) High Infection: Max Therapeutic Response', fontweight='bold')
    axs[1, 0].set_xlabel('Time (Hours)')
    axs[1, 0].set_ylabel('Bio-Signal (a.u.)')
    axs[1, 0].set_ylim(-1, 5)
    axs[1, 0].legend(loc='upper right')
    axs[1, 0].grid(True, alpha=0.3)

    # (d) Servo Angle
    axs[1, 1].plot(bio_load, angle, color='#7B1FA2', linewidth=2.2)
    axs[1, 1].axvline(x=1500, color='#FF9800', linestyle='--', alpha=0.8, label='Mild onset (1500 ADC)')
    axs[1, 1].axvline(x=3000, color='#F44336', linestyle='--', alpha=0.8, label='Severe onset (3000 ADC)')
    axs[1, 1].set_title('(d) Microfluidic Drug Pump: Servo Angle vs. Bio-Load', fontweight='bold')
    axs[1, 1].set_xlabel('Bio-Load (ADC units, 0--4095)')
    axs[1, 1].set_ylabel('Servo Angle (°)')
    axs[1, 1].legend(loc='upper left')
    axs[1, 1].grid(True, alpha=0.3)

    plt.suptitle('BioSync-AI Real-Time Biosignal Dynamics and Closed-Loop Therapeutic Response', fontsize=14, fontweight='bold', y=1.01)
    plt.tight_layout()

    target_fig_dirs = [
        os.path.join(root_dir, 'figures'),
        os.path.join(root_dir, 'Runtime-Slayers-Bio-Sync-AI-Adaptive-Self-Healing-Bioelectronic-Skin-Patches-f7716a0', 'figures')
    ]

    for f_dir in target_fig_dirs:
        os.makedirs(f_dir, exist_ok=True)
        fig_path = os.path.join(f_dir, 'fig3_biosignal_dynamics.png')
        plt.savefig(fig_path, dpi=300, bbox_inches='tight')
        print(f"Figure 3 generated successfully: {fig_path}")

    plt.close()

if __name__ == '__main__':
    main()

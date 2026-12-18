#!/usr/bin/env python3
"""
Plot Figure 7: Monte Carlo Safety Outcome & LX7 Clock Latency Distribution
Generates fig7_monte_carlo_safety.png at 300 DPI in root & subrepo figures/ directories.
"""

import sys
import os

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, script_dir)
    
    # Import and run Monte Carlo safety test
    import monte_carlo_safety_test
    print("Running Monte Carlo Safety Test & Generating Figure 7...")
    monte_carlo_safety_test.run_monte_carlo()
    print("Figure 7 generated successfully at 300 DPI.")

if __name__ == '__main__':
    main()

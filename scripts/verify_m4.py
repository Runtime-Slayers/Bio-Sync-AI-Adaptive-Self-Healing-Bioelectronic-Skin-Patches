import os
import sys

def verify_m4():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.abspath(os.path.join(script_dir, '..'))
    if os.path.basename(base_dir).startswith("Runtime-Slayers"):
        base_dir = os.path.abspath(os.path.join(base_dir, '..'))
    
    files_to_check = [
        os.path.join(base_dir, "docs", "TECHNICAL_RESEARCH_QUESTIONS_AUDIT.md"),
        os.path.join(base_dir, "docs", "FUNDING_PITCH_DECK_EXECUTIVE_SUMMARY.md"),
        os.path.join(base_dir, "Runtime-Slayers-Bio-Sync-AI-Adaptive-Self-Healing-Bioelectronic-Skin-Patches-f7716a0", "docs", "TECHNICAL_RESEARCH_QUESTIONS_AUDIT.md"),
        os.path.join(base_dir, "Runtime-Slayers-Bio-Sync-AI-Adaptive-Self-Healing-Bioelectronic-Skin-Patches-f7716a0", "docs", "FUNDING_PITCH_DECK_EXECUTIVE_SUMMARY.md"),
        os.path.join(base_dir, "joms_submission", "main.tex"),
        os.path.join(base_dir, "Runtime-Slayers-Bio-Sync-AI-Adaptive-Self-Healing-Bioelectronic-Skin-Patches-f7716a0", "README.md"),
        os.path.join(base_dir, "README.md"),
    ]
    
    print("[VERIFY M4] Checking existence and contents of M4 deliverables...")
    all_passed = True
    
    for fpath in files_to_check:
        if not os.path.exists(fpath):
            print(f"  [FAIL] Missing file: {fpath}")
            all_passed = False
        else:
            size = os.path.getsize(fpath)
            print(f"  [PASS] Found: {os.path.relpath(fpath, base_dir)} ({size} bytes)")
            
    # Key content check for TECHNICAL_RESEARCH_QUESTIONS_AUDIT.md
    audit_file = os.path.join(base_dir, "docs", "TECHNICAL_RESEARCH_QUESTIONS_AUDIT.md")
    if os.path.exists(audit_file):
        with open(audit_file, "r", encoding="utf-8") as f:
            content = f.read()
            required_keywords = [
                "Hardware Interrupt vs. AI Inference Race Condition",
                "Quantization vs. Biomarker Dynamic Range",
                "Hagen-Poiseuille Non-Linearity Compensation",
                "On-Device Continuous Learning without Overfitting",
                "TRL 3-4 to TRL 6 Benchtop Roadmap",
                "Sensirion SLF3S",
                "Bartels mp6",
                "AD5940",
                "Piecewise Non-Uniform Dynamic Scaling",
                "0.67",
                "1500, 3000"
            ]
            for kw in required_keywords:
                if kw not in content:
                    print(f"  [FAIL] Keyword '{kw}' missing in {audit_file}")
                    all_passed = False
                else:
                    print(f"  [PASS] Keyword '{kw}' verified in Technical Audit")

    # Key content check for FUNDING_PITCH_DECK_EXECUTIVE_SUMMARY.md
    pitch_file = os.path.join(base_dir, "docs", "FUNDING_PITCH_DECK_EXECUTIVE_SUMMARY.md")
    if os.path.exists(pitch_file):
        with open(pitch_file, "r", encoding="utf-8") as f:
            content = f.read()
            required_pitch_keywords = [
                "$150,000",
                "Problem",
                "Solution",
                "Competitive",
                "Market",
                "Roadmap",
                "TRL 6",
                "ISO 10993",
                "IEC 60601"
            ]
            for kw in required_pitch_keywords:
                if kw not in content:
                    print(f"  [FAIL] Keyword '{kw}' missing in {pitch_file}")
                    all_passed = False
                else:
                    print(f"  [PASS] Keyword '{kw}' verified in Pitch Summary")

    # main.tex check
    tex_file = os.path.join(base_dir, "joms_submission", "main.tex")
    if os.path.exists(tex_file):
        with open(tex_file, "r", encoding="utf-8") as f:
            content = f.read()
            if "sec:research_audit" in content and "sec:pitch_dossier" in content:
                print("  [PASS] main.tex contains research audit and pitch dossier sections")
            else:
                print("  [FAIL] main.tex missing research audit or pitch dossier sections")
                all_passed = False

    if all_passed:
        print("\n[SUCCESS] All M4 verification checks PASSED cleanly!")
        sys.exit(0)
    else:
        print("\n[FAILURE] Some M4 verification checks failed.")
        sys.exit(1)

if __name__ == "__main__":
    verify_m4()

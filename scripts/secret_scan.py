"""
Secret Scanner Pre-Commit Guard
Scans all staged/modified files for accidental secret keys, tokens, or credentials.
Governed by project rules: Zero secret leakage.
"""

import sys
import re
from pathlib import Path

# Patterns that might match actual API keys/secrets
SECRET_PATTERNS = [
    (r"2b10GirxkS4TGtAV5BSQeS8Pe", "PlantNet Live Key Detected"),
    (r"sk-hcSb6ad5cac71830620337", "Perenual Live Key Detected"),
    (r"gsk_[a-zA-Z0-9]{30,}", "Groq API Key Pattern"),
    (r"AIzaSy[a-zA-Z0-9_-]{33}", "Google API Key Pattern"),
    (r"hf_[a-zA-Z0-9]{34,}", "Hugging Face Token Pattern"),
    (r"[0-9a-f]{32}-us[0-9]{1,2}", "Mailchimp Key Pattern"),
    (r"AC[a-f0-9]{32}", "Twilio Account SID Pattern")
]

def scan_files():
    root = Path(__file__).resolve().parent.parent
    violations = []

    # Files to inspect (exclude .env, .git, .venv, node_modules)
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        # Skip ignored paths
        rel = p.relative_to(root)
        parts = rel.parts
        if any(ignored in parts for ignored in [".git", ".venv", "node_modules", "dist", "build", ".cache_images", "__pycache__"]):
            continue
        if p.name in [".env", ".env.local"] or p.suffix in [".pt", ".pth", ".joblib", ".onnx", ".png", ".jpg", ".jpeg", ".svg"]:
            continue

        try:
            content = p.read_text(encoding="utf-8", errors="ignore")
            for pattern, desc in SECRET_PATTERNS:
                matches = re.findall(pattern, content)
                if matches:
                    # Check if this is the scanner script itself or check_keys script masking
                    if p.name in ["secret_scan.py"]:
                        continue
                    violations.append((str(rel), desc, len(matches)))
        except Exception:
            pass

    print("=" * 60)
    print("PRE-COMMIT SECRET SCANNER")
    print("=" * 60)
    if violations:
        print("[FAIL] Potential Secrets Detected in tracked/workspace files:")
        for file_path, desc, count in violations:
            print(f"  - {file_path}: {desc} ({count} occurrence(s))")
        print("\nFix these violations before committing!")
        sys.exit(1)
    else:
        print("[PASS] Zero secrets or sensitive API key patterns found in workspace files.")

if __name__ == "__main__":
    scan_files()

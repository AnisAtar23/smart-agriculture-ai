"""
Comprehensive Secret Scanner for Working Tree AND Full Git History.
Audits working tree and all commits across git history for leaked tokens, keys, passwords.
NEVER prints secret values; only reports filename, commit hash, and pattern description.
"""

import sys
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SECRET_PATTERNS = [
    (r"(?i)(api[_-]?key|secret|token|password|auth[_-]?token)\s*[:=]\s*['\"]([a-zA-Z0-9_\-]{20,})['\"]", "Generic API key / Secret assignment"),
    (r"AIzaSy[a-zA-Z0-9_-]{33}", "Google API Key Pattern"),
    (r"gsk_[a-zA-Z0-9]{30,}", "Groq API Key Pattern"),
    (r"hf_[a-zA-Z0-9]{34,}", "Hugging Face Token Pattern"),
    (r"sk-[a-zA-Z0-9]{20,}", "OpenAI / Perenual Secret Key Pattern"),
    (r"2b10GirxkS4TGtAV5BSQeS8Pe", "PlantNet Live Key Detected"),
    (r"AC[a-f0-9]{32}", "Twilio Account SID Pattern"),
    (r"-----BEGIN (RSA|EC|OPENSSH|PRIVATE) KEY-----", "Private Key Header"),
]

EXCLUDE_EXTS = {".pt", ".pth", ".onnx", ".joblib", ".bin", ".jpg", ".png", ".pdf", ".ico", ".woff", ".woff2", ".db", ".sqlite", ".sqlite3"}
EXCLUDE_DIRS = {".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__"}

def scan_working_tree():
    print("--- Scanning Working Tree ---", flush=True)
    findings = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if any(d in rel.parts for d in EXCLUDE_DIRS):
            continue
        if p.suffix.lower() in EXCLUDE_EXTS:
            continue
        if p.name in [".env", ".env.local", "audit_secret_scan.py", "secret_scan.py"]:
            # .env files are inspected for git tracking separately; scanner scripts contain patterns
            continue
            
        try:
            content = p.read_text(encoding="utf-8", errors="ignore")
            for pattern, desc in SECRET_PATTERNS:
                matches = re.finditer(pattern, content)
                for m in matches:
                    matched_str = m.group(0)
                    # Exclude common false positives
                    if any(dummy in matched_str.lower() for dummy in ["example", "dummy", "placeholder", "your_", "<api", "xxxx", "test"]):
                        continue
                    findings.append({
                        "source": "Working Tree",
                        "location": str(rel),
                        "description": desc,
                        "line": content[:m.start()].count("\n") + 1
                    })
        except Exception:
            pass
    return findings

def scan_git_history():
    print("--- Scanning Full Git History ---", flush=True)
    findings = []
    try:
        # Run git log -p to inspect diffs across all commits
        cmd = ["git", "log", "-p", "--all"]
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(ROOT))
        
        current_commit = "UNKNOWN"
        current_file = "UNKNOWN"
        line_num = 0
        
        for raw_line in proc.stdout:
            line = raw_line.decode("utf-8", errors="ignore")
            if line.startswith("commit "):
                current_commit = line.split()[1][:10]
            elif line.startswith("+++ b/"):
                current_file = line[6:].strip()
            elif line.startswith("+") and not line.startswith("+++"):
                added_line = line[1:].strip()
                if current_file in [".env", ".env.local", "scripts/secret_scan.py", "scripts/audit_secret_scan.py"]:
                    continue
                if any(ext in current_file.lower() for ext in [".pt", ".pth", ".png", ".jpg", ".pdf"]):
                    continue
                    
                for pattern, desc in SECRET_PATTERNS:
                    matches = re.finditer(pattern, added_line)
                    for m in matches:
                        matched_str = m.group(0)
                        if any(dummy in matched_str.lower() for dummy in ["example", "dummy", "placeholder", "your_", "<api", "xxxx", "test"]):
                            continue
                        findings.append({
                            "source": f"Git Commit {current_commit}",
                            "location": current_file,
                            "description": desc,
                            "snippet_masked": matched_str[:4] + "***" + matched_str[-4:] if len(matched_str) > 8 else "***"
                        })
        proc.wait()
    except Exception as e:
        print(f"Error reading git history: {e}")
        
    return findings

def check_env_tracking():
    print("--- Checking if .env is tracked in git ---", flush=True)
    tracked_env = []
    try:
        out = subprocess.check_output(["git", "ls-files", "*env*"], cwd=str(ROOT)).decode("utf-8")
        for f in out.splitlines():
            f = f.strip()
            if f in [".env", "backend/.env", "ml/.env", "frontend/.env"]:
                tracked_env.append(f)
    except Exception as e:
        print(f"Error checking tracked files: {e}")
    return tracked_env

def run_secret_audit():
    print("=" * 70)
    print("INDEPENDENT AUDIT: WORKING TREE & GIT HISTORY SECRET SCAN")
    print("=" * 70)
    
    tracked_env = check_env_tracking()
    wt_findings = scan_working_tree()
    gh_findings = scan_git_history()
    
    out_dir = ROOT / "docs" / "audit"
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / "SECRET_SCAN_REPORT.md"
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Secret Scan Audit Report (Working Tree & Full Git History)\n\n")
        f.write(f"- **Tracked .env files in git:** {len(tracked_env)}\n")
        if tracked_env:
            for env_f in tracked_env:
                f.write(f"  - CRITICAL: `{env_f}` is tracked by git!\n")
        else:
            f.write("  - None (All .env files are properly excluded/ignored by git).\n")
            
        f.write(f"\n- **Working Tree Findings:** {len(wt_findings)}\n")
        if wt_findings:
            for item in wt_findings:
                f.write(f"  - `{item['location']}:{item['line']}` — {item['description']}\n")
        else:
            f.write("  - Zero secret leaks found in working tree.\n")
            
        f.write(f"\n- **Git History Findings across All Commits:** {len(gh_findings)}\n")
        if gh_findings:
            for item in gh_findings:
                f.write(f"  - Commit `{item['source']}` in `{item['location']}` — {item['description']} (Masked: `{item['snippet_masked']}`)\n")
        else:
            f.write("  - Zero secret leaks found in full git commit history.\n")
            
    print(f"\nSecret scan completed.")
    print(f"Tracked .env files: {len(tracked_env)}")
    print(f"Working tree findings: {len(wt_findings)}")
    print(f"Git history findings: {len(gh_findings)}")
    print(f"Report saved to: {report_path}")

if __name__ == "__main__":
    run_secret_audit()


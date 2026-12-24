"""
Dependency Auditor: pip freeze vs requirements.txt & backend/requirements.txt
"""

import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def run_dep_audit():
    freeze_output = subprocess.check_output([sys.executable, "-m", "pip", "freeze"]).decode("utf-8")
    installed = {}
    for line in freeze_output.splitlines():
        line = line.strip()
        if "==" in line:
            pkg, ver = line.split("==", 1)
            installed[pkg.lower().replace("-", "_")] = ver

    def parse_req(file_path):
        reqs = {}
        if not file_path.exists():
            return reqs
        for line in file_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # Handle pins like ==, >=, <=, ~=
            for op in ["==", ">=", "<=", "~="]:
                if op in line:
                    parts = line.split(op, 1)
                    pkg = parts[0].strip().lower().replace("-", "_")
                    ver = parts[1].strip()
                    reqs[pkg] = (op, ver)
                    break
            else:
                pkg = line.split()[0].lower().replace("-", "_")
                reqs[pkg] = ("UNPINNED", "")
        return reqs

    root_reqs = parse_req(ROOT / "requirements.txt")
    backend_reqs = parse_req(ROOT / "backend" / "requirements.txt")

    out_path = ROOT / "docs" / "audit" / "DEPENDENCY_AUDIT.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Dependency Audit: Installed vs Declared\n\n")
        f.write(f"- **Total Installed Packages (pip freeze):** {len(installed)}\n")
        f.write(f"- **Root requirements.txt entries:** {len(root_reqs)}\n")
        f.write(f"- **Backend requirements.txt entries:** {len(backend_reqs)}\n\n")

        f.write("## 1. Backend Requirements Audit\n\n")
        f.write("| Package | Declared Pin | Installed Version | Status |\n")
        f.write("|---|---|---|---|\n")
        for pkg, (op, req_ver) in sorted(backend_reqs.items()):
            inst_ver = installed.get(pkg, "NOT INSTALLED")
            if inst_ver == "NOT INSTALLED":
                status = "MISSING"
            elif op == "UNPINNED":
                status = "UNPINNED (Installed: " + inst_ver + ")"
            elif op == "==" and inst_ver != req_ver:
                status = f"MISMATCH (Req: {req_ver}, Inst: {inst_ver})"
            else:
                status = "OK"
            f.write(f"| `{pkg}` | `{op} {req_ver}`.strip() | `{inst_ver}` | {status} |\n")

        f.write("\n## 2. Root Requirements Audit\n\n")
        f.write("| Package | Declared Pin | Installed Version | Status |\n")
        f.write("|---|---|---|---|\n")
        for pkg, (op, req_ver) in sorted(root_reqs.items()):
            inst_ver = installed.get(pkg, "NOT INSTALLED")
            if inst_ver == "NOT INSTALLED":
                status = "MISSING"
            elif op == "UNPINNED":
                status = "UNPINNED (Installed: " + inst_ver + ")"
            elif op == "==" and inst_ver != req_ver:
                status = f"MISMATCH (Req: {req_ver}, Inst: {inst_ver})"
            else:
                status = "OK"
            f.write(f"| `{pkg}` | `{op} {req_ver}`.strip() | `{inst_ver}` | {status} |\n")

    print(f"Dependency audit completed: {out_path}", flush=True)

if __name__ == "__main__":
    run_dep_audit()


"""
Phase A Inventory and Binary Auditing Script
Produces docs/audit/FILE_INDEX.csv and docs/audit/INVENTORY_SUMMARY.md
"""

import os
import sys
import csv
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

EXCLUDE_DIRS = {
    ".git", ".venv", "venv", "node_modules", "dist", "build",
    "__pycache__", ".pytest_cache", ".ruff_cache", ".idea", ".vscode",
    ".gemini", ".agent", ".agents", ".gsd"
}

BINARY_EXTENSIONS = {".pt", ".pth", ".onnx", ".joblib", ".bin", ".pkl"}

def compute_sha256(filepath: Path) -> str:
    sha = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            sha.update(chunk)
    return sha.hexdigest()

def classify_module(rel_path: Path) -> str:
    parts = rel_path.parts
    if len(parts) == 1:
        return "root"
    if parts[0] == "backend":
        if len(parts) > 2 and parts[1] == "app":
            return f"backend.app.{parts[2]}"
        elif len(parts) > 1:
            return f"backend.{parts[1]}"
        return "backend"
    if parts[0] == "frontend":
        if len(parts) > 2 and parts[1] == "src":
            return f"frontend.src.{parts[2]}"
        elif len(parts) > 1:
            return f"frontend.{parts[1]}"
        return "frontend"
    if parts[0] == "scripts":
        return "scripts"
    if parts[0] == "docs":
        return "docs"
    if parts[0] == "models":
        return "models"
    if parts[0] == "data":
        return "data"
    return parts[0]

def count_lines(filepath: Path) -> int:
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return sum(1 for _ in f)
    except Exception:
        return 0

def run_inventory():
    print("Running Phase A Repository Inventory...", flush=True)

    reviewable_files = []
    binary_files = []
    
    # 1. Walk directory tree
    for root, dirs, files in os.walk(ROOT):
        # Modify dirs in-place to prune excluded directories
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        for file in files:
            full_path = Path(root) / file
            rel_path = full_path.relative_to(ROOT)
            
            # Check if binary model file
            if full_path.suffix.lower() in BINARY_EXTENSIONS:
                size_bytes = full_path.stat().st_size
                size_mb = round(size_bytes / (1024 * 1024), 2)
                sha = compute_sha256(full_path)
                binary_files.append({
                    "path": str(rel_path).replace("\\", "/"),
                    "size_bytes": size_bytes,
                    "size_mb": size_mb,
                    "sha256": sha
                })
                continue
                
            # Exclude media / image / cache files from reviewable code files
            if full_path.suffix.lower() in {".jpg", ".jpeg", ".png", ".svg", ".ico", ".woff", ".woff2", ".db", ".sqlite", ".sqlite3"}:
                continue
                
            lines = count_lines(full_path)
            ext = full_path.suffix.lower() if full_path.suffix else "no-ext"
            module = classify_module(rel_path)
            
            reviewable_files.append({
                "path": str(rel_path).replace("\\", "/"),
                "type": ext,
                "lines": lines,
                "module": module,
                "size_bytes": full_path.stat().st_size
            })

    # Sort reviewable files by path
    reviewable_files.sort(key=lambda x: x["path"])
    
    # 2. Check for duplicate binaries
    sha_map = {}
    for b in binary_files:
        sha_map.setdefault(b["sha256"], []).append(b["path"])
    duplicate_binaries = {sha: paths for sha, paths in sha_map.items() if len(paths) > 1}
    for b in binary_files:
        b["is_duplicate"] = len(sha_map[b["sha256"]]) > 1
        b["duplicate_group"] = sha_map[b["sha256"]] if b["is_duplicate"] else []

    # 3. Write docs/audit/FILE_INDEX.csv
    out_dir = ROOT / "docs" / "audit"
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "FILE_INDEX.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["path", "type", "lines", "module"])
        for r in reviewable_files:
            writer.writerow([r["path"], r["type"], r["lines"], r["module"]])
    print(f"Wrote {len(reviewable_files)} reviewable files to: {csv_path}", flush=True)

    # 4. Binary Inventory
    bin_csv_path = out_dir / "BINARY_MODELS.csv"
    with open(bin_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["path", "size_mb", "size_bytes", "sha256", "duplicate_with"])
        for b in binary_files:
            dups = "; ".join(p for p in b["duplicate_group"] if p != b["path"])
            writer.writerow([b["path"], b["size_mb"], b["size_bytes"], b["sha256"], dups])
    print(f"Wrote {len(binary_files)} model binaries to: {bin_csv_path}", flush=True)

    # 5. Compute metrics & dead file candidates
    total_lines = sum(r["lines"] for r in reviewable_files)
    empty_files = [r["path"] for r in reviewable_files if r["lines"] == 0 or r["size_bytes"] == 0]
    largest_files = sorted(reviewable_files, key=lambda x: x["lines"], reverse=True)[:15]

    # Type breakdown
    type_counts = {}
    type_lines = {}
    for r in reviewable_files:
        t = r["type"]
        type_counts[t] = type_counts.get(t, 0) + 1
        type_lines[t] = type_lines.get(t, 0) + r["lines"]

    # Dead file / import scan for python files
    py_files = [r["path"] for r in reviewable_files if r["type"] == ".py"]
    all_py_content = {}
    for p in py_files:
        try:
            with open(ROOT / p, "r", encoding="utf-8", errors="ignore") as f:
                all_py_content[p] = f.read()
        except Exception:
            pass

    unreferenced_candidates = []
    for p in py_files:
        stem = Path(p).stem
        if stem.startswith("__") or stem in ["main", "train", "evaluate", "secret_scan", "generate_final_100_percent_report"]:
            continue
        # Check if stem is mentioned in any other py file
        is_imported = False
        for other_p, content in all_py_content.items():
            if other_p == p:
                continue
            if stem in content:
                is_imported = True
                break
        if not is_imported:
            unreferenced_candidates.append(p)

    # 6. Initialize progress.json
    progress_path = out_dir / "progress.json"
    progress = {
        "phase": "A",
        "total_reviewable_files": len(reviewable_files),
        "total_lines": total_lines,
        "total_binaries": len(binary_files),
        "duplicate_binary_groups": len(duplicate_binaries),
        "current_batch": 0,
        "reviewed_files_count": 0,
        "completed_batches": []
    }
    with open(progress_path, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2)

    # 7. Write INVENTORY_SUMMARY.md
    summary_path = out_dir / "INVENTORY_SUMMARY.md"
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("# Phase A: Repository Inventory & Binary Audit Report\n\n")
        f.write(f"- **Total Reviewable Files:** {len(reviewable_files)}\n")
        f.write(f"- **Total Lines of Code/Text:** {total_lines:,}\n")
        f.write(f"- **Total Model Binaries:** {len(binary_files)}\n")
        f.write(f"- **Duplicate Model Binary Groups:** {len(duplicate_binaries)}\n")
        f.write(f"- **Empty / 0-byte Files:** {len(empty_files)}\n")
        f.write(f"- **Potentially Unreferenced Python Files:** {len(unreferenced_candidates)}\n\n")

        f.write("## 1. Model Binaries (*.pt, *.pth, *.joblib, *.onnx)\n\n")
        f.write("| Path | Size (MB) | SHA-256 (first 16) | Duplicate Flag |\n")
        f.write("|---|---|---|---|\n")
        for b in binary_files:
            dup_note = f"DUPLICATE of {'; '.join(p for p in b['duplicate_group'] if p != b['path'])}" if b["is_duplicate"] else "Unique"
            f.write(f"| `{b['path']}` | {b['size_mb']} MB | `{b['sha256'][:16]}...` | {dup_note} |\n")

        f.write("\n## 2. Reviewable Files by Type\n\n")
        f.write("| Extension | File Count | Total Lines |\n")
        f.write("|---|---|---|\n")
        for t in sorted(type_counts.keys(), key=lambda k: type_lines[k], reverse=True):
            f.write(f"| `{t}` | {type_counts[t]} | {type_lines[t]:,} |\n")

        f.write("\n## 3. Top 15 Largest Files by Line Count\n\n")
        f.write("| Path | Lines | Module |\n")
        f.write("|---|---|---|\n")
        for r in largest_files:
            f.write(f"| `{r['path']}` | {r['lines']:,} | `{r['module']}` |\n")

        f.write("\n## 4. Empty Files (0 Lines / 0 Bytes)\n\n")
        if empty_files:
            for p in empty_files:
                f.write(f"- `{p}`\n")
        else:
            f.write("- None\n")

        f.write("\n## 5. Potentially Unreferenced / Dead Script Candidates\n\n")
        for p in unreferenced_candidates:
            f.write(f"- `{p}`\n")

    print(f"Phase A Inventory completed. Summary saved to: {summary_path}", flush=True)

if __name__ == "__main__":
    run_inventory()


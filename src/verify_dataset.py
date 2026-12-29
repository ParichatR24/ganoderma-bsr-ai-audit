
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
RESULTS_DIR = REPO_ROOT / "results"
HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")
CHUNK_SIZE = 1024 * 1024  # 1 MB


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of a file in streaming chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest().lower()


def parse_checksum_rows(csv_path: Path) -> list[tuple[str, str]]:
    """Parse (expected_sha256, relative_path) pairs flexibly from SHA256SUMS.csv."""
    pairs: list[tuple[str, str]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        if not sample.strip():
            return pairs

        delimiter = "," if sample.count(",") >= sample.count("\t") else "\t"
        reader = csv.reader(f, delimiter=delimiter)
        rows = [row for row in reader if row and any(cell.strip() for cell in row)]
        if not rows:
            return pairs

        header = [c.strip().lower() for c in rows[0]]
        hash_keys = {"sha256", "hash", "checksum", "digest", "sha256_hash"}
        path_keys = {"path", "file", "filename", "file_path", "relative_path", "name"}

        hash_idx = next((i for i, h in enumerate(header) if h in hash_keys), None)
        path_idx = next((i for i, h in enumerate(header) if h in path_keys), None)

        data_rows = rows[1:] if (hash_idx is not None and path_idx is not None) else rows
        for row in data_rows:
            cells = [c.strip() for c in row]
            if hash_idx is not None and path_idx is not None:
                if max(hash_idx, path_idx) < len(cells):
                    expected, rel_path = cells[hash_idx], cells[path_idx]
                    if HEX64_RE.match(expected) and rel_path:
                        pairs.append((expected.lower(), rel_path))
                continue

            # Fallback for headerless CSV or standard `sha256sum` whitespace output
            if len(cells) >= 2:
                if HEX64_RE.match(cells[0]):
                    pairs.append((cells[0].lower(), cells[1]))
                elif HEX64_RE.match(cells[1]):
                    pairs.append((cells[1].lower(), cells[0]))
            elif len(cells) == 1:
                parts = cells[0].split(maxsplit=1)
                if len(parts) == 2 and HEX64_RE.match(parts[0]):
                    pairs.append((parts[0].lower(), parts[1].lstrip("*").strip()))
    return pairs


def resolve_target_file(base_dir: Path, raw_dir: Path, rel_path: str) -> Path | None:
    """Resolve a checksum entry path inside the manifest folder or data/raw."""
    cleaned = rel_path.replace("\\", "/").lstrip("./")
    candidates = [base_dir / cleaned, raw_dir / cleaned]
    for cand in candidates:
        if cand.is_file():
            return cand

    # Fallback: match strictly by unique filename under raw_dir
    name = Path(cleaned).name
    matches = [p for p in raw_dir.rglob(name) if p.is_file()]
    if len(matches) == 1:
        return matches[0]
    return None


def verify_checksums(raw_dir: Path, results_dir: Path) -> None:
    """Verify all SHA256SUMS.csv manifests found under data/raw/."""
    manifests = sorted(raw_dir.rglob("SHA256SUMS.csv"))
    print("\n=== [1/3] SHA-256 Checksum Audit ===")
    if not manifests:
        print("No SHA256SUMS.csv found in data/raw/.")
        print("If you downloaded .zip archives, extract them into data/raw/ first.")
        return

    all_rows: list[dict[str, str]] = []
    status_counts: Counter[str] = Counter()

    for manifest in manifests:
        rel_manifest = manifest.relative_to(raw_dir)
        entries = parse_checksum_rows(manifest)
        print(f"Manifest: {rel_manifest} ({len(entries)} entries parsed)")
        if not entries:
            print("  [WARN] Could not parse hash/path entries; inspect CSV headers manually.")
            continue

        for expected, rel_path in entries:
            target = resolve_target_file(manifest.parent, raw_dir, rel_path)
            if target is None:
                status = "MISSING"
                actual = ""
                resolved = ""
            else:
                actual = sha256_file(target)
                status = "OK" if actual == expected else "MISMATCH"
                resolved = str(target.relative_to(raw_dir))

            status_counts[status] += 1
            all_rows.append(
                {
                    "manifest": str(rel_manifest),
                    "listed_path": rel_path,
                    "resolved_path": resolved,
                    "status": status,
                    "expected_sha256": expected,
                    "actual_sha256": actual,
                }
            )

    if all_rows:
        out_csv = results_dir / "checksum_report.csv"
        with out_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
            writer.writeheader()
            writer.writerows(all_rows)
        print(
            f"Summary: OK={status_counts['OK']}, "
            f"MISMATCH={status_counts['MISMATCH']}, "
            f"MISSING={status_counts['MISSING']}"
        )
        print(f"Saved checksum report -> {out_csv.relative_to(REPO_ROOT)}")


def detect_split_label(json_rel_path: str) -> str | None:
    """Infer train/val/test split label from COCO JSON filename."""
    stem = Path(json_rel_path).stem.lower()
    if any(tok in stem for tok in ("all", "full", "complete", "merged")):
        return None
    for split, patterns in (
        ("train", ("train",)),
        ("val", ("val", "valid", "validation")),
        ("test", ("test",)),
    ):
        if any(re.search(rf"(^|[_\-.]){pat}($|[_\-.])", stem) for pat in patterns):
            return split
    return None


def audit_coco_annotations(raw_dir: Path, results_dir: Path) -> None:
    """Inspect COCO JSON annotation files, count classes, and check split overlap."""
    print("\n=== [2/3] COCO Annotation & Class Count Audit ===")
    json_files = sorted(raw_dir.rglob("*.json"))
    summary_rows: list[dict[str, object]] = []
    split_filenames: dict[str, set[str]] = defaultdict(set)

    for jf in json_files:
        try:
            with jf.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError):
            continue

        if not isinstance(data, dict) or not {"images", "annotations", "categories"}.issubset(
            data.keys()
        ):
            continue

        rel_jf = str(jf.relative_to(raw_dir))
        images = data.get("images", [])
        annotations = data.get("annotations", [])
        categories = {c["id"]: c.get("name", f"cat_{c['id']}") for c in data.get("categories", [])}

        class_counts: Counter[str] = Counter()
        img_has_ann: set[object] = set()
        invalid_boxes = 0

        for ann in annotations:
            cat_name = categories.get(ann.get("category_id"), f"unknown_{ann.get('category_id')}")
            class_counts[cat_name] += 1
            img_has_ann.add(ann.get("image_id"))

            bbox = ann.get("bbox")
            if not isinstance(bbox, list) or len(bbox) != 4 or bbox[2] <= 0 or bbox[3] <= 0:
                invalid_boxes += 1

        unannotated_imgs = sum(1 for img in images if img.get("id") not in img_has_ann)
        split_label = detect_split_label(rel_jf)
        if split_label:
            for img in images:
                fname = img.get("file_name")
                if fname:
                    split_filenames[split_label].add(Path(fname).name)

        row: dict[str, object] = {
            "annotation_file": rel_jf,
            "inferred_split": split_label or "combined_or_other",
            "num_images": len(images),
            "unannotated_images": unannotated_imgs,
            "num_annotations": len(annotations),
            "invalid_bboxes": invalid_boxes,
            "class_breakdown": json.dumps(dict(sorted(class_counts.items())), ensure_ascii=False),
        }
        summary_rows.append(row)

        print(f"File: {rel_jf} [split={row['inferred_split']}]")
        print(
            f"  images={len(images)} (unannotated={unannotated_imgs}), "
            f"annotations={len(annotations)}, invalid_bboxes={invalid_boxes}"
        )
        for cls_name, count in sorted(class_counts.items()):
            pct = (count / len(annotations) * 100.0) if annotations else 0.0
            print(f"    - {cls_name}: {count} ({pct:.2f}%)")

    if not summary_rows:
        print("No COCO-format annotation JSON files found in data/raw/.")
        return

    out_csv = results_dir / "dataset_summary.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)
    print(f"Saved dataset summary -> {out_csv.relative_to(REPO_ROOT)}")

    print("\n=== [3/3] Cross-Split Filename Overlap Check ===")
    splits = sorted(split_filenames.keys())
    if len(splits) < 2:
        print("Fewer than 2 distinct splits detected; skipping overlap check.")
        return

    any_overlap = False
    for i, s1 in enumerate(splits):
        for s2 in splits[i + 1 :]:
            overlap = sorted(split_filenames[s1] & split_filenames[s2])
            print(f"  {s1} vs {s2}: {len(overlap)} overlapping filename(s)")
            if overlap:
                any_overlap = True
                print(f"    examples: {overlap[:5]}")
    if not any_overlap:
        print("OK: No identical image filenames overlap across detected splits.")


def main() -> None:
    if not RAW_DIR.exists():
        print(f"[INFO] {RAW_DIR} does not exist yet. Create it and place Mendeley v2 files inside.")
        return

    zips = sorted(RAW_DIR.glob("*.zip"))
    if zips:
        print("[INFO] Zip archive(s) detected in data/raw/ (extract before full audit):")
        for z in zips:
            size_mb = z.stat().st_size / (1024 * 1024)
            print(f"  - {z.name} ({size_mb:.2f} MB)")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    verify_checksums(RAW_DIR, RESULTS_DIR)
    audit_coco_annotations(RAW_DIR, RESULTS_DIR)
    print("\nDone.")


if __name__ == "__main__":
    main()
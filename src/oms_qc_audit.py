"""Bonus QC audit & before/after comparison tool for Day 22 OMS."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from oms_lab.match import iou
from oms_lab.normalize import load_manifest_by_name, normalize_xml
from oms_lab.qc import pose_scope


LR_PAIRS = (
    (2, 3, "eyes"),
    (4, 5, "ears"),
    (6, 7, "shoulders"),
    (12, 13, "hips"),
    (14, 15, "knees"),
    (16, 17, "ankles"),
)


def audit_pose_oms_consistency(
    oms_payload: dict,
    pose_payload: dict,
    manifest_by_name: dict[str, dict],
    *,
    lr_margin_px: float = 8.0,
) -> list[dict]:
    """Cross-check Pose skeletons against OMS person boxes, scope, and image L/R ordering."""
    findings: list[dict] = []
    uid_to_meta = {row["image_uid"]: row for row in manifest_by_name.values()}
    uid_to_name = {row["image_uid"]: row["file_name"] for row in oms_payload.get("images", [])}
    uid_to_name.update({row["image_uid"]: row["file_name"] for row in pose_payload.get("images", [])})

    person_seats = {
        (b["image_uid"], b["seat"])
        for b in oms_payload.get("boxes", [])
        if b.get("label") == "person"
    }
    pose_seats: set[tuple[str, str | None]] = set()

    for sk in pose_payload.get("poses", []):
        uid = sk["image_uid"]
        fn = uid_to_name.get(uid, uid)
        seat = sk.get("seat")
        pose_seats.add((uid, seat))

        meta = uid_to_meta.get(fn) or uid_to_meta.get(uid)
        if meta is not None and not meta.get("pose_required", True):
            findings.append({
                "rule_id": "E_POSE_UNEXPECTED_IMAGE",
                "severity": "ERROR",
                "file_name": fn,
                "annotation_uid": sk["annotation_uid"],
                "detail": "skeleton present on image with pose_required=false",
            })

        if (uid, seat) not in person_seats:
            findings.append({
                "rule_id": "E_POSE_ORPHAN_SEAT",
                "severity": "ERROR",
                "file_name": fn,
                "annotation_uid": sk["annotation_uid"],
                "detail": f"no OMS person box at seat={seat!r}",
            })

        scope = pose_scope(sk["points"])
        if scope == "OUT_OF_SCOPE":
            findings.append({
                "rule_id": "E_POSE_OUT_OF_SCOPE",
                "severity": "ERROR",
                "file_name": fn,
                "annotation_uid": sk["annotation_uid"],
                "detail": "skeleton is OUT_OF_SCOPE (missing head evidence 1..5)",
            })
        elif scope == "UNCERTAIN_SCOPE":
            findings.append({
                "rule_id": "R_POSE_UNCERTAIN_SCOPE",
                "severity": "REVIEW",
                "file_name": fn,
                "annotation_uid": sk["annotation_uid"],
                "detail": "skeleton has head evidence but <6 visible joints",
            })

        by_id = {pt["id"]: pt for pt in sk["points"]}
        for even_id, odd_id, pair_name in LR_PAIRS:
            pe, po = by_id.get(even_id), by_id.get(odd_id)
            if not pe or not po:
                continue
            if pe.get("state") == "outside" or po.get("state") == "outside":
                continue
            if pe.get("x") is None or po.get("x") is None:
                continue
            if float(pe["x"]) + lr_margin_px < float(po["x"]):
                findings.append({
                    "rule_id": "R_POSE_LR_ORDER",
                    "severity": "REVIEW",
                    "file_name": fn,
                    "annotation_uid": sk["annotation_uid"],
                    "detail": (
                        f"{pair_name} image-right ID {even_id} (x={pe['x']:.1f}) is left of "
                        f"image-left ID {odd_id} (x={po['x']:.1f})"
                    ),
                })

    for b in oms_payload.get("boxes", []):
        if b.get("label") != "person":
            continue
        uid = b["image_uid"]
        fn = uid_to_name.get(uid, uid)
        meta = manifest_by_name.get(fn)
        if meta and meta.get("pose_required") and (uid, b.get("seat")) not in pose_seats:
            findings.append({
                "rule_id": "R_POSE_MISSING_PERSON",
                "severity": "REVIEW",
                "file_name": fn,
                "annotation_uid": b["annotation_uid"],
                "detail": f"person at seat={b.get('seat')} on pose_required=true image has no skeleton (verify scope)",
            })

    return findings


def audit_dark_regions(
    images_dir: Path,
    manifest_by_name: dict[str, dict],
    *,
    dark_mean_threshold: float = 20.0,
    dark_side_threshold: float = 14.0,
) -> list[dict]:
    """Measure per-image and S3/S5 region luminance to flag shadow-heavy frames needing gamma boost."""
    results: list[dict] = []
    for name in sorted(manifest_by_name):
        row = manifest_by_name[name]
        if row.get("split") != "work":
            continue
        img_path = images_dir / name
        if not img_path.is_file():
            continue
        arr = np.asarray(Image.open(img_path).convert("L"), dtype=np.float32)
        w = arr.shape[1]
        mean_luma = float(arr.mean())
        s3_luma = float(arr[:, : int(w * 0.45)].mean())
        s5_luma = float(arr[:, int(w * 0.55) :].mean())
        very_dark_pct = float((arr < 15.0).mean() * 100.0)
        flagged = mean_luma < dark_mean_threshold or s3_luma < dark_side_threshold or s5_luma < dark_side_threshold
        results.append({
            "file_name": name,
            "mean_luma": round(mean_luma, 2),
            "s3_luma": round(s3_luma, 2),
            "s5_luma": round(s5_luma, 2),
            "very_dark_pct": round(very_dark_pct, 1),
            "flagged_dark": flagged,
        })
    return results


def diff_before_after(
    before_oms: dict,
    after_oms: dict,
    before_pose: dict | None = None,
    after_pose: dict | None = None,
) -> dict:
    """Summarize exact box and pose changes between before and after exports."""
    uid_to_name = {r["image_uid"]: r["file_name"] for r in after_oms.get("images", [])}
    uid_to_name.update({r["image_uid"]: r["file_name"] for r in before_oms.get("images", [])})

    b_by_img: dict[str, list[dict]] = {}
    a_by_img: dict[str, list[dict]] = {}
    for row in before_oms.get("boxes", []):
        b_by_img.setdefault(row["image_uid"], []).append(row)
    for row in after_oms.get("boxes", []):
        a_by_img.setdefault(row["image_uid"], []).append(row)

    added_boxes, removed_boxes, modified_boxes = [], [], []
    unchanged_boxes = 0
    for uid in sorted(set(b_by_img) | set(a_by_img)):
        fn = uid_to_name.get(uid, uid)
        b_list = b_by_img.get(uid, [])
        a_list = a_by_img.get(uid, [])
        pairs = []
        for bi, b in enumerate(b_list):
            for ai, a in enumerate(a_list):
                score = iou(b["bbox"], a["bbox"])
                if score >= 0.5:
                    pairs.append((-score, bi, ai, score))
        pairs.sort()
        used_b, used_a = set(), set()
        for _neg, bi, ai, score in pairs:
            if bi in used_b or ai in used_a:
                continue
            used_b.add(bi)
            used_a.add(ai)
            b, a = b_list[bi], a_list[ai]
            diffs = []
            for key in ("label", "seat", "age", "belt", "can_review", "occluded"):
                if b.get(key) != a.get(key):
                    diffs.append(f"{key}:{b.get(key)}->{a.get(key)}")
            if score < 0.999:
                diffs.append(f"iou={score:.3f}")
            if diffs:
                modified_boxes.append({"file_name": fn, "after_uid": a["annotation_uid"], "changes": diffs})
            else:
                unchanged_boxes += 1
        for bi, b in enumerate(b_list):
            if bi not in used_b:
                removed_boxes.append({"file_name": fn, "label": b["label"], "seat": b.get("seat")})
        for ai, a in enumerate(a_list):
            if ai not in used_a:
                added_boxes.append({"file_name": fn, "label": a["label"], "seat": a.get("seat")})

    pose_summary = {"before_count": 0, "after_count": 0, "point_state_changes": 0, "seat_changes": 0}
    if before_pose is not None and after_pose is not None:
        bp = before_pose.get("poses", [])
        ap = after_pose.get("poses", [])
        pose_summary["before_count"] = len(bp)
        pose_summary["after_count"] = len(ap)
        # Match poses per image by index order or seat
        b_p_by_img: dict[str, list[dict]] = {}
        a_p_by_img: dict[str, list[dict]] = {}
        for p in bp:
            b_p_by_img.setdefault(p["image_uid"], []).append(p)
        for p in ap:
            a_p_by_img.setdefault(p["image_uid"], []).append(p)
        for uid in set(b_p_by_img) & set(a_p_by_img):
            bl, al = b_p_by_img[uid], a_p_by_img[uid]
            if len(bl) == len(al) == 1:
                if bl[0].get("seat") != al[0].get("seat"):
                    pose_summary["seat_changes"] += 1
                pm_b = {pt["id"]: pt["state"] for pt in bl[0]["points"]}
                pm_a = {pt["id"]: pt["state"] for pt in al[0]["points"]}
                pose_summary["point_state_changes"] += sum(1 for k in pm_a if pm_a[k] != pm_b.get(k))
            else:
                by_seat_b = {p.get("seat"): p for p in bl}
                for a in al:
                    b = by_seat_b.get(a.get("seat"))
                    if b is None:
                        pose_summary["seat_changes"] += 1
                        continue
                    pm_b = {pt["id"]: pt["state"] for pt in b["points"]}
                    pm_a = {pt["id"]: pt["state"] for pt in a["points"]}
                    pose_summary["point_state_changes"] += sum(1 for k in pm_a if pm_a[k] != pm_b.get(k))

    return {
        "oms": {
            "before_boxes": sum(len(v) for v in b_by_img.values()),
            "after_boxes": sum(len(v) for v in a_by_img.values()),
            "unchanged": unchanged_boxes,
            "modified": modified_boxes,
            "added": added_boxes,
            "removed": removed_boxes,
        },
        "pose": pose_summary,
    }


def run_audit(
    *,
    before_dir: Path,
    after_dir: Path,
    manifest_path: Path,
    images_dir: Path,
) -> dict:
    manifest = load_manifest_by_name(manifest_path)
    work_manifest = {k: v for k, v in manifest.items() if v.get("split") == "work"}
    b_oms = normalize_xml(before_dir / "oms.xml", work_manifest)
    a_oms = normalize_xml(after_dir / "oms.xml", work_manifest)
    b_pose = normalize_xml(before_dir / "pose.xml", {k: v for k, v in work_manifest.items() if v.get("pose_required")})
    a_pose = normalize_xml(after_dir / "pose.xml", {k: v for k, v in work_manifest.items() if v.get("pose_required")})

    before_findings = audit_pose_oms_consistency(b_oms, b_pose, work_manifest)
    after_findings = audit_pose_oms_consistency(a_oms, a_pose, work_manifest)
    dark_report = audit_dark_regions(images_dir, work_manifest)
    diff = diff_before_after(b_oms, a_oms, b_pose, a_pose)

    return {
        "before_findings": before_findings,
        "after_findings": after_findings,
        "dark_frames": [r for r in dark_report if r["flagged_dark"]],
        "all_frames_luma_count": len(dark_report),
        "diff": diff,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bonus QC audit for Day 22 OMS")
    parser.add_argument("--before", default="exports/before")
    parser.add_argument("--after", default="exports/after")
    parser.add_argument("--manifest", default="qc/pack_manifest.jsonl")
    parser.add_argument("--images-dir", default="data/images")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)

    report = run_audit(
        before_dir=Path(args.before),
        after_dir=Path(args.after),
        manifest_path=Path(args.manifest),
        images_dir=Path(args.images_dir),
    )
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
    print(json.dumps({
        "before_errors": sum(1 for r in report["before_findings"] if r["severity"] == "ERROR"),
        "before_reviews": sum(1 for r in report["before_findings"] if r["severity"] == "REVIEW"),
        "after_errors": sum(1 for r in report["after_findings"] if r["severity"] == "ERROR"),
        "after_reviews": sum(1 for r in report["after_findings"] if r["severity"] == "REVIEW"),
        "dark_frames": [d["file_name"] for d in report["dark_frames"]],
        "oms_modified": len(report["diff"]["oms"]["modified"]),
        "pose_diff": report["diff"]["pose"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

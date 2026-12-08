"""Unit tests for the bonus Day 22 OMS QC audit tool."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC = Path(__file__).resolve().parent
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from oms_qc_audit import (
    audit_dark_regions,
    audit_pose_oms_consistency,
    diff_before_after,
    main as audit_main,
)


def _manifest():
    return {
        "a.jpg": {"image_uid": "u1", "file_name": "a.jpg", "split": "work", "pose_required": True},
        "b.jpg": {"image_uid": "u2", "file_name": "b.jpg", "split": "work", "pose_required": False},
    }


def _good_points(*, swap_legs: bool = False):
    pts = []
    for pid in range(1, 18):
        if pid == 1:
            x = 200.0
        elif pid % 2 == 0:
            x = 220.0
        else:
            x = 180.0
        if swap_legs and pid == 16:
            x = 170.0
        if swap_legs and pid == 17:
            x = 230.0
        pts.append({"id": pid, "state": "visible", "x": x, "y": float(100 + pid * 10)})
    return pts


def test_audit_catches_orphan_out_of_scope_unexpected_and_lr_swap():
    manifest = _manifest()
    oms = {
        "images": [{"image_uid": "u1", "file_name": "a.jpg"}, {"image_uid": "u2", "file_name": "b.jpg"}],
        "boxes": [
            {"image_uid": "u1", "annotation_uid": "u1-b1", "label": "person", "seat": "S3", "bbox": [100, 100, 300, 400]},
            {"image_uid": "u1", "annotation_uid": "u1-b2", "label": "person", "seat": "S5", "bbox": [500, 100, 700, 400]},
        ],
    }
    bad_head_pts = [{"id": i, "state": "outside" if i <= 5 else "visible", "x": 200.0, "y": 200.0} for i in range(1, 18)]
    pose = {
        "images": [{"image_uid": "u1", "file_name": "a.jpg"}, {"image_uid": "u2", "file_name": "b.jpg"}],
        "poses": [
            # S5 person wrongly labeled S3 + swapped ankles
            {"image_uid": "u1", "annotation_uid": "u1-p1", "label": "person", "seat": "S3", "points": _good_points(swap_legs=True)},
            # Unexpected image b.jpg + OUT_OF_SCOPE + no matching person
            {"image_uid": "u2", "annotation_uid": "u2-p1", "label": "person", "seat": "S3", "points": bad_head_pts},
        ],
    }
    findings = audit_pose_oms_consistency(oms, pose, manifest)
    rules = {f["rule_id"] for f in findings}
    assert "R_POSE_LR_ORDER" in rules
    assert "R_POSE_MISSING_PERSON" in rules  # u1-b2 at S5 has no pose
    assert "E_POSE_UNEXPECTED_IMAGE" in rules
    assert "E_POSE_ORPHAN_SEAT" in rules
    assert "E_POSE_OUT_OF_SCOPE" in rules


def test_audit_clean_when_consistent_and_ordered():
    manifest = _manifest()
    oms = {
        "images": [{"image_uid": "u1", "file_name": "a.jpg"}],
        "boxes": [{"image_uid": "u1", "annotation_uid": "u1-b1", "label": "person", "seat": "S3", "bbox": [100, 100, 300, 400]}],
    }
    pose = {
        "images": [{"image_uid": "u1", "file_name": "a.jpg"}],
        "poses": [{"image_uid": "u1", "annotation_uid": "u1-p1", "label": "person", "seat": "S3", "points": _good_points()}],
    }
    assert audit_pose_oms_consistency(oms, pose, manifest) == []


def test_dark_region_detector_flags_shadow_half(tmp_path):
    img_dir = tmp_path / "images"
    img_dir.mkdir()
    dark_left = np.full((100, 100, 3), 120, dtype=np.uint8)
    dark_left[:, :45, :] = 10  # S3 half pitch dark
    Image.fromarray(dark_left).save(img_dir / "dark.jpg")
    bright = np.full((100, 100, 3), 120, dtype=np.uint8)
    Image.fromarray(bright).save(img_dir / "bright.jpg")

    manifest = {
        "dark.jpg": {"image_uid": "d1", "file_name": "dark.jpg", "split": "work"},
        "bright.jpg": {"image_uid": "b1", "file_name": "bright.jpg", "split": "work"},
    }
    rows = {r["file_name"]: r for r in audit_dark_regions(img_dir, manifest)}
    assert rows["dark.jpg"]["flagged_dark"] is True
    assert rows["bright.jpg"]["flagged_dark"] is False


def test_diff_before_after_and_cli_smoke(tmp_path):
    before_oms = {
        "images": [{"image_uid": "u1", "file_name": "a.jpg"}],
        "boxes": [{"image_uid": "u1", "annotation_uid": "u1-b1", "label": "person", "seat": "S3", "age": "adult", "belt": "unknown", "can_review": False, "occluded": False, "bbox": [10, 10, 100, 200]}],
    }
    after_oms = {
        "images": [{"image_uid": "u1", "file_name": "a.jpg"}],
        "boxes": [{"image_uid": "u1", "annotation_uid": "u1-b1", "label": "person", "seat": "S3", "age": "child", "belt": "not_fastened", "can_review": True, "occluded": False, "bbox": [10, 10, 120, 200]}],
    }
    diff = diff_before_after(before_oms, after_oms)
    assert len(diff["oms"]["modified"]) == 1
    assert "age:adult->child" in diff["oms"]["modified"][0]["changes"]

    # Smoke test CLI on minimal valid CVAT XMLs
    before_dir = tmp_path / "before"
    after_dir = tmp_path / "after"
    img_dir = tmp_path / "imgs"
    before_dir.mkdir()
    after_dir.mkdir()
    img_dir.mkdir()
    Image.new("RGB", (100, 100), color=(80, 80, 80)).save(img_dir / "a.jpg")
    manifest_path = tmp_path / "manifest.jsonl"
    manifest_path.write_text(
        json.dumps({"image_uid": "u1", "file_name": "a.jpg", "width": 100, "height": 100, "split": "work", "pose_required": True}) + "\n",
        encoding="utf-8",
    )
    oms_xml = (
        '<annotations><version>1.1</version><image name="a.jpg" width="100" height="100">'
        '<box label="person" occluded="0" xtl="10" ytl="10" xbr="90" ybr="90">'
        '<attribute name="seat">S3</attribute><attribute name="age">adult</attribute>'
        '<attribute name="belt">unknown</attribute><attribute name="can_review">false</attribute>'
        '</box></image></annotations>'
    )
    pts_xml = "".join(
        f'<points label="{i}" outside="0" occluded="0" points="{60 if i % 2 == 0 else (50 if i == 1 else 40)},{20 + i}"></points>'
        for i in range(1, 18)
    )
    pose_xml = (
        '<annotations><version>1.1</version><image name="a.jpg" width="100" height="100">'
        f'<skeleton label="person"><attribute name="seat">S3</attribute>{pts_xml}</skeleton>'
        '</image></annotations>'
    )
    for d in (before_dir, after_dir):
        (d / "oms.xml").write_text(oms_xml, encoding="utf-8")
        (d / "pose.xml").write_text(pose_xml, encoding="utf-8")
    out_json = tmp_path / "audit.json"
    code = audit_main(["--before", str(before_dir), "--after", str(after_dir), "--manifest", str(manifest_path), "--images-dir", str(img_dir), "--out", str(out_json)])
    assert code == 0
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["after_findings"] == []

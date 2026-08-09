"""Create a normalized, leakage-resistant YOLO dataset from the uploaded archive.

The source archive is never modified. The processor:
* treats six wheelchair-related labels as one ``wheelchair`` class;
* drops the distinct ``person`` boxes rather than mislabelling them;
* clamps Pascal VOC's common right/bottom one-pixel overflow;
* removes exact duplicate images; and
* assigns entire source-image groups to deterministic train/validation/test splits.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
from zipfile import ZipFile


CANONICAL_WHEELCHAIR_LABELS = {
    "wheel",
    "wheel-chairs",
    "wheelchair",
    "handicap-people",
    "people_wheelchair",
    "wheel chair",
}
SPLITS = ("train", "val", "test")


@dataclass(frozen=True)
class ImageRecord:
    image_name: str
    xml_name: str
    content_hash: str
    source_group: str


def source_group(stem: str) -> str:
    """Strip Roboflow's generated hash so augmentations remain in one split."""
    return re.sub(r"\.rf\.[^.]+$", "", stem, flags=re.IGNORECASE)


def stable_split(group: str) -> str:
    bucket = int(hashlib.sha256(group.encode("utf-8")).hexdigest(), 16) % 100
    if bucket < 80:
        return "train"
    if bucket < 90:
        return "val"
    return "test"


def normalized_label(label: str) -> str | None:
    name = label.strip().lower()
    if name in CANONICAL_WHEELCHAIR_LABELS:
        return "wheelchair"
    if name == "person":
        return None
    raise ValueError(f"Unexpected source label: {label!r}")


def read_boxes(xml: bytes) -> tuple[int, int, list[tuple[str, int, int, int, int]], int]:
    root = ET.fromstring(xml)
    size = root.find("size")
    if size is None:
        raise ValueError("Annotation has no image size")
    width = int(size.findtext("width", "0"))
    height = int(size.findtext("height", "0"))
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid image dimensions {width}x{height}")
    boxes: list[tuple[str, int, int, int, int]] = []
    ignored_people = 0
    for item in root.findall("object"):
        target = normalized_label(item.findtext("name", ""))
        if target is None:
            ignored_people += 1
            continue
        bbox = item.find("bndbox")
        if bbox is None:
            raise ValueError("Object has no bounding box")
        x_min, y_min, x_max, y_max = (
            int(float(bbox.findtext(name, "nan")))
            for name in ("xmin", "ymin", "xmax", "ymax")
        )
        # XML uses inclusive coordinates in some files, causing x_max=width+1.
        x_min, y_min = max(0, x_min), max(0, y_min)
        x_max, y_max = min(width, x_max), min(height, y_max)
        if x_min >= x_max or y_min >= y_max:
            raise ValueError(f"Non-positive box after clamping: {(x_min, y_min, x_max, y_max)}")
        boxes.append((target, x_min, y_min, x_max, y_max))
    return width, height, boxes, ignored_people


def yolo_line(box: tuple[str, int, int, int, int], width: int, height: int) -> str:
    _, x_min, y_min, x_max, y_max = box
    center_x = (x_min + x_max) / 2 / width
    center_y = (y_min + y_max) / 2 / height
    box_width = (x_max - x_min) / width
    box_height = (y_max - y_min) / height
    return f"0 {center_x:.8f} {center_y:.8f} {box_width:.8f} {box_height:.8f}"


def prepare(archive_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing output: {output_path}")
    report: dict = {
        "source_archive": str(archive_path),
        "class_names": ["wheelchair"],
        "split_strategy": "SHA-256 deterministic source-group split: 80% train, 10% val, 10% test",
        "source_split_warning": "Original test images duplicate original train images; original folders were not reused.",
        "images_by_split": Counter(),
        "boxes_by_split": Counter(),
        "ignored_person_boxes": 0,
        "boundary_clamps": 0,
        "unique_images": 0,
        "exact_duplicates_removed": 0,
        "source_groups_by_split": defaultdict(set),
    }
    output_path.mkdir(parents=True)
    for split in SPLITS:
        (output_path / "images" / split).mkdir(parents=True)
        (output_path / "labels" / split).mkdir(parents=True)

    with ZipFile(archive_path) as archive:
        infos = {info.filename: info for info in archive.infolist()}
        image_infos = [info for info in infos.values() if info.filename.lower().endswith(".jpg")]
        image_by_stem = {PurePosixPath(info.filename).with_suffix("").as_posix(): info for info in image_infos}
        records: list[ImageRecord] = []
        seen_content_hashes: set[str] = set()
        for xml_name, xml_info in infos.items():
            if not xml_name.lower().endswith(".xml"):
                continue
            stem = PurePosixPath(xml_name).with_suffix("").as_posix()
            image_info = image_by_stem.get(stem)
            if image_info is None:
                raise ValueError(f"Missing image for {xml_name}")
            content_hash = hashlib.sha256(archive.read(image_info.filename)).hexdigest()
            if content_hash in seen_content_hashes:
                report["exact_duplicates_removed"] += 1
                continue
            seen_content_hashes.add(content_hash)
            records.append(ImageRecord(
                image_name=image_info.filename,
                xml_name=xml_name,
                content_hash=content_hash,
                source_group=source_group(PurePosixPath(image_info.filename).stem),
            ))

        for record in records:
            split = stable_split(record.source_group)
            width, height, boxes, ignored_people = read_boxes(archive.read(record.xml_name))
            root = ET.fromstring(archive.read(record.xml_name))
            for item in root.findall("object"):
                bbox = item.find("bndbox")
                if bbox is not None:
                    x_max = int(float(bbox.findtext("xmax", "nan")))
                    y_max = int(float(bbox.findtext("ymax", "nan")))
                    if x_max > width or y_max > height:
                        report["boundary_clamps"] += 1
            filename = f"{record.content_hash}.jpg"
            (output_path / "images" / split / filename).write_bytes(archive.read(record.image_name))
            label_path = output_path / "labels" / split / f"{record.content_hash}.txt"
            label_path.write_text("\n".join(yolo_line(box, width, height) for box in boxes), encoding="ascii")
            report["images_by_split"][split] += 1
            report["boxes_by_split"][split] += len(boxes)
            report["ignored_person_boxes"] += ignored_people
            report["source_groups_by_split"][split].add(record.source_group)
            report["unique_images"] += 1

    (output_path / "dataset.yaml").write_text(
        f"path: {output_path.resolve().as_posix()}\n"
        "train: images/train\nval: images/val\ntest: images/test\nnames:\n  0: wheelchair\n",
        encoding="ascii",
    )
    report["images_by_split"] = dict(report["images_by_split"])
    report["boxes_by_split"] = dict(report["boxes_by_split"])
    report["source_groups_by_split"] = {key: len(value) for key, value in report["source_groups_by_split"].items()}
    (output_path / "preparation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="?", default=Path("archive.zip"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/wheelchair_yolo_v1"))
    arguments = parser.parse_args()
    print(json.dumps(prepare(arguments.archive, arguments.output), indent=2))

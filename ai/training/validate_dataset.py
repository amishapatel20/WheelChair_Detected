"""Inspect the uploaded archive before any training or conversion."""
import argparse
import json
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


def main(archive_path: Path) -> None:
    with ZipFile(archive_path) as archive:
        names = archive.namelist()
        xml_files = [name for name in names if name.lower().endswith(".xml")]
        jpg_files = [name for name in names if name.lower().endswith(".jpg")]
        labels: Counter[str] = Counter()
        for name in xml_files:
            root = ElementTree.fromstring(archive.read(name))
            labels.update(item.findtext("name", "UNKNOWN") for item in root.findall("object"))
        print(json.dumps({"images": len(jpg_files), "xml_annotations": len(xml_files), "xml_labels": labels, "warning": "Validate label mapping before training; COCO manifests may not match XML labels."}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path, nargs="?", default=Path("archive.zip"))
    main(parser.parse_args().archive)


# Dataset guidance

The uploaded `archive.zip` is retained at the repository root. Before model training, build the cleaned YOLO dataset:

```powershell
python ai/training/prepare_wheelchair_dataset.py archive.zip
```

This creates `data/processed/wheelchair_yolo_v1/` with a single `wheelchair` class. Six wheelchair synonyms are normalized; the ten distinct `person` boxes are excluded. Bounding boxes ending at `861x641` are clamped to the 860x640 image boundary. The original vendor test split is deliberately not used because it duplicates training images.

The supplied COCO JSON manifests name their category `cups`; they must not be used for wheelchair training. The XML annotations are the trusted source for the prepared dataset.

Recommended sources (check their licenses and obtain data yourself): COCO for people, Roboflow/academic wheelchair datasets for wheelchairs, MOTChallenge for tracking, UP-Fall/Le2i for fall research, and transit-agency GTFS/AVL records for routing and occupancy. This prototype uses synthetic telemetry only. Never assume a generic COCO YOLO model detects wheelchairs reliably.

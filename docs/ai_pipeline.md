# AI pipeline

`BaseDetector` defines a swappable detector contract. `YOLODetector` only runs when supplied a specialized model path; otherwise `MockDetector` represents explicit **DEMO MODE** and returns no invented detections. `EventDetector` evaluates configurable accessibility rules against scene metadata. `SimulatedFallDetector` responds only to simulator metadata and is not a pose-estimation model.

Use `python ai/training/validate_dataset.py archive.zip` before conversion/training. The existing label mismatch must be resolved before a model can be evaluated. Evaluation helpers support regression metrics; add a held-out labelled set before reporting CV mAP, MOTA/IDF1, or event F1.


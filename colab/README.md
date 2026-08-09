# Google Colab training

Use [RampGuard_YOLO_Training.ipynb](RampGuard_YOLO_Training.ipynb) to train on a free Colab GPU.

1. In Google Drive, create `MyDrive/RampGuard/`.
2. Copy the repository's `archive.zip` and [prepare_wheelchair_dataset.py](../ai/training/prepare_wheelchair_dataset.py) into that Drive folder.
3. Upload/open the notebook in Colab.
4. Choose a GPU runtime and run all cells in order.
5. Retrieve `best.pt`, `last.pt`, `test_metrics.json`, and `preparation_report.json` from `MyDrive/RampGuard/results/`.

The only learning data is the supplied archive. `yolo11n.pt` is a pretrained visual backbone used for transfer learning; it is not additional wheelchair training data. The notebook has no hardware claims and cannot establish stuck-detection performance.

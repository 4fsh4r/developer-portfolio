# TB-XVision

**Advanced research implementation — multi-task chest X-ray classification and region localization**

## What is implemented
- PyTorch DenseNet-121 / ConvNeXt-Tiny image classifier.
- Faster R-CNN region-localization model with custom class head.
- Patient-grouped classifier split and patient-grouped detector training images.
- Dataset loaders, training scripts, checkpoint saving and inference helpers.
- Grad-CAM utility.
- Streamlit PulmoLens research studio with optional checkpoint-aware classification scores and candidate-region overlays.

## Quick start
```bash
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
streamlit run app.py
```

## Data manifests
Keep image files and private datasets outside Git. Example CSVs are in `data/`.

**Classification manifest** (`data/classification_manifest.csv`):
`image,label,patient_id`

Labels must be integer IDs matching a documented dataset-specific mapping. Train:
```bash
python -m src.train_classifier --csv data/classification_manifest.csv --data-root data --classes 5 --backbone densenet121 --pretrained --out artifacts/tb_classifier.pt
```

The dashboard detects `artifacts/tb_classifier.pt` and can display class-index scores. The numeric class IDs must be mapped using the exact source dataset label dictionary; do not assume a class index is a diagnosis.

**Detection manifest** (`data/detection_manifest.csv`):
`image,xmin,ymin,xmax,ymax,label,patient_id`

Coordinates are pixel coordinates in the original image. Foreground labels must be positive integers from 1 to N; label 0 is reserved for Faster R-CNN background. Every image can have multiple rows (one per box). Train:
```bash
python -m src.train_detector --csv data/detection_manifest.csv --data-root data --classes 2 --out artifacts/tb_detector.pt
```

Evaluate on a separately curated, patient/source-held-out test manifest:
```bash
python -m src.evaluate_classifier --csv data/classification_test.csv --data-root data --checkpoint artifacts/tb_classifier.pt
python -m src.evaluate_detector --csv data/detection_test.csv --data-root data --checkpoint artifacts/tb_detector.pt
```
The detector evaluator uses TorchMetrics mAP; install `torchmetrics` and its detection extras / COCO dependencies as required by your environment.

Here `--classes` includes background. For example, one foreground region class means `--classes 2`. The dashboard detects `artifacts/tb_detector.pt` and can draw candidate boxes.

## Architecture
- Classification: DenseNet-121 baseline or ConvNeXt-Tiny challenger.
- Localization: Faster R-CNN with ResNet-50-FPN backbone and custom predictor.
- Explainability: Grad-CAM helper and dashboard action for a selected DenseNet / ConvNeXt convolutional layer.
- Evaluation scripts: locked-set classification report and Faster R-CNN mAP evaluation.
- Reliability: patient-grouped data splitting; external source validation, calibration, uncertainty and a full localization evaluation protocol are still required.

## Dataset controls
Follow TBX11K official labels and split guidance. Before combining or externally evaluating Montgomery / Shenzhen or other public datasets, audit provenance, patient identity where available, duplicate images and known cohort overlap. Image-level labels are not microbiological confirmation. Only train localization on valid annotated boxes; never fabricate boxes from image-level labels.

## Limitations and clinical boundary
This is a research implementation, not a TB diagnostic system or medical device. Chest X-ray findings are not specific to TB. The code does not establish clinical performance. No trained weights or performance claims are included; all reported metrics must come from locked, patient/source-held-out evaluation and qualified review.

# Diabetic Foot Thermogram Intelligence

**Advanced research implementation — bilateral plantar thermography and explainable deep learning**

## What is implemented
- PyTorch U-Net segmentation model for plantar-region masks.
- Patient-grouped training/validation split for segmentation.
- ConvNeXt-Tiny shared-weight Siamese model for paired left/right image classification.
- Training scripts, checkpoint saving, validation Dice / balanced accuracy, and model inference utilities.
- Grad-CAM utility for convolutional model explanations.
- Streamlit research studio with checkpoint-aware segmentation overlay, image-quality views, methodology and JSON export.

## Quick start
```bash
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
streamlit run app.py
```

## Data format
Keep data outside Git. Example manifests are in `data/`.

**Segmentation manifest** (`data/segmentation_manifest.csv`):
`image,mask,patient_id`

Each row points to a thermogram and its binary plantar-region mask. Example command:
```bash
python -m src.train_segmentation --csv data/segmentation_manifest.csv --data-root data --epochs 30 --size 256 --out artifacts/foot_unet.pt
```

After training, the dashboard detects `artifacts/foot_unet.pt` and enables a model-generated segmentation overlay.

**Bilateral classification manifest** (`data/bilateral_manifest.csv`):
`left_image,right_image,label,patient_id`

Labels must be integer class IDs derived from a separately approved clinical cohort and documented label dictionary. Train:
```bash
python -m src.train_bilateral --csv data/bilateral_manifest.csv --data-root data --classes 2 --pretrained --out artifacts/bilateral_convnext.pt
```

Evaluate on a separately curated, patient-held-out test manifest:
```bash
python -m src.evaluate_bilateral --csv data/bilateral_test.csv --data-root data --checkpoint artifacts/bilateral_convnext.pt
```

The dashboard exposes paired classification when the sidebar view is set to Bilateral set and both left/right images are supplied. A single thermogram cannot be used as a bilateral input. The dashboard displays numeric class scores only; map them with the approved label dictionary.

## Model architecture
- Segmentation: U-Net with Dice + BCE objective.
- Bilateral classification: shared-weight ConvNeXt-Tiny encoders, concatenated left/right embeddings and absolute embedding difference.
- Explainability: Grad-CAM utility; explanations require model-specific target-layer selection and expert review.
- Reliability: patient-grouped validation is implemented; external device/site validation, calibration and confidence intervals remain required research steps.

## Important dataset distinction
PT-3 is suitable for plantar segmentation experiments. Its masks are not diabetic-foot disease labels. Clinical classification requires a separate de-identified, approved patient-level dataset with clinician-defined reference outcomes. Do not manufacture labels from thermogram appearance.

## Data governance
Do not commit clinical images, masks, patient identifiers, model weights or private metadata. Use pseudonymous IDs, follow dataset terms, and keep raw data local. Ensure every split is patient-grouped; for external evaluation, hold out a site/device cohort.

## Limitations
This is a research implementation, not a medical device. RGB color-rendered thermograms do not provide calibrated temperatures. Temperature differences require radiometric data and a documented acquisition protocol. No clinical diagnosis or treatment recommendation is supported. Training scripts and model code have been added, but no weights or performance claims are included in this repository.

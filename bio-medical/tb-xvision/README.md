# TB-XVision

**Advanced research blueprint — explainable multi-task tuberculosis analysis from chest X-rays**

## 1. Problem statement
Design a research pipeline that classifies chest X-rays into carefully defined TB-related categories and localizes annotated regions when bounding-box labels are available. It should distinguish TB-like findings from non-TB abnormalities and communicate uncertainty rather than present an unqualified diagnosis.

## 2. Research objectives
- Build a patient-aware, leakage-resistant CXR data pipeline.
- Learn image-level categories and region localization in a multi-task model.
- Explore lung-field masking and bilateral context without assuming every image is perfectly symmetric.
- Add explainability, probability calibration and out-of-distribution checks.
- Evaluate cross-dataset generalization and subgroup performance.

## 3. Dataset strategy
Primary research benchmark: **TBX11K**, described as 11,200 chest X-rays with bounding-box annotations and multiple categories (healthy, sick/non-TB, active TB, latent TB and uncertain TB variants). Follow the official split and annotation definitions. Do not assume unlabeled test images have ground-truth labels.

Optional external evaluation: National Library of Medicine Montgomery and Shenzhen datasets. These are smaller and may overlap with other public TB datasets; check provenance and prevent overlap/leakage before combining or evaluating.

References:
- Official TBX11K / SymFormer repository: https://github.com/yun-liu/Tuberculosis
- NLM resource page: https://lhncbc.nlm.nih.gov/CHRB/CHRB-resources.html
- Dataset documentation: https://mlmed.org/torchxrayvision/datasets.html

## 4. Proposed advanced architecture
1. **CXR preprocessing:** DICOM/PNG ingestion, orientation and view checks, intensity normalization and image-quality audit.
2. **Lung region module:** optional U-Net lung segmentation or pretrained lung masks; compare masked and unmasked models.
3. **Backbone:** DenseNet-121 baseline plus ConvNeXt-Tiny or Swin Transformer challenger.
4. **Bilateral context:** symmetry-aware feature comparison / cross-attention between left and right lung regions; use as an experimental branch because pathology and positioning can break symmetry.
5. **Multi-task heads:** image-level classification plus bounding-box localization (e.g., RetinaNet / Faster R-CNN style head or transformer detector). Align class definitions with the dataset.
6. **Loss:** class-weighted cross-entropy or focal loss; localization loss combining box regression and classification.
7. **Explainability:** Grad-CAM / attention rollout and annotated-box overlap analysis.
8. **Reliability:** temperature scaling, ensemble uncertainty and out-of-distribution / image-quality flags.
9. **Human review:** output evidence regions and uncertainty for expert review; never return a stand-alone diagnosis.

## 5. End-to-end methodology
- Preserve source metadata and original images; track patient/source identifiers where available.
- Inspect official train/validation/test partitions and annotation definitions.
- Detect duplicate images and cross-dataset overlap before training.
- Train a DenseNet baseline; compare ConvNeXt/Swin and symmetry-aware variants.
- Train classification and localization jointly where annotations support it.
- Use source-aware evaluation: train on one source and test on a distinct source where possible.
- Tune thresholds only on validation data; report locked test results.
- Evaluate calibration, false-negative cases, non-TB mimics and subgroup performance.
- Validate explanations against boxes and expert review; saliency is not proof of causal reasoning.

## 6. Evaluation plan
**Classification:** AUROC, AUPRC, sensitivity, specificity, F1, balanced accuracy, confusion matrix, calibration (ECE / Brier).

**Localization:** mAP at stated IoU thresholds, recall, precision, IoU and box-level sensitivity.

**Reliability:** external-source performance, calibration, uncertainty coverage-risk, image-quality failure rate and subgroup metrics.

## 7. Suggested technology stack
Python, PyTorch, torchvision, timm, MONAI (optional), pydicom, OpenCV, Albumentations, pandas, scikit-learn, Captum, MLflow, FastAPI and Streamlit.

## 8. Repository implementation plan
See [BLUEPRINT.md](BLUEPRINT.md) for the system design, dataset controls, experiments, proposed folder layout, milestones and risk mitigations.

## 9. Safety and limitations
Chest X-ray patterns are not specific to TB, and dataset labels may not represent microbiological confirmation or current clinical status. Performance can shift across hospitals, scanners, patient populations and disease prevalence. This is an educational research prototype, not a diagnostic system or substitute for radiologist / clinician assessment.

## Interactive research demo
A Streamlit image-inspection application is included in `app.py`. It supports chest X-ray upload, metadata display, a mild display-only contrast view, exploratory intensity visualization and JSON inspection-report export. It intentionally does **not** produce TB predictions, lesion boxes, diagnoses or Grad-CAM because trained and validated model weights are not yet connected.

Run locally:
```bash
python -m venv .venv
# activate the environment, then:
pip install -r requirements.txt
streamlit run app.py
```

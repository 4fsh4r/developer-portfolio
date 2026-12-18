# Diabetic Foot Thermogram Intelligence

**Advanced research blueprint — deep learning for plantar infrared thermography**

## 1. Problem statement
Explore whether plantar infrared thermograms can be processed to segment foot regions, quantify left-right thermal asymmetry and learn image patterns associated with diabetic-foot risk indicators. The system is a research screening-support prototype, not a diagnostic device.

## 2. Research objectives
- Segment plantar regions and remove background / acquisition artifacts.
- Extract robust thermal-pattern representations using CNN-transformer features.
- Quantify bilateral temperature asymmetry when paired left/right images and calibration metadata are available.
- Evaluate classification only after obtaining clinically defined, patient-level labels.
- Explain model outputs with Grad-CAM / occlusion maps and calibrated uncertainty.
- Test generalization across acquisition sessions, cameras and cohorts.

## 3. Dataset strategy
Start with the public **PT-3 Plantar Thermogram Dataset** for plantar-region segmentation (733 image-mask pairs; an external validation subset is described by the dataset authors). Important: PT-3 is a segmentation benchmark; do not treat its masks as diabetic-foot disease labels. For risk classification, obtain a separate ethically approved, de-identified cohort with patient-level clinical labels, acquisition protocol and reference standard. Record licensing and consent constraints before use.

Dataset reference: https://github.com/LHHRR/Plantar-Thermogram-3-Dataset

## 4. Proposed advanced architecture
1. **Input quality gate:** image integrity, orientation, thermal palette / scale metadata checks and acquisition-quality flags.
2. **Foot segmentation:** U-Net++ or SegFormer encoder-decoder; train and validate on segmentation masks.
3. **Thermal representation:** ConvNeXt-Tiny or EfficientNetV2 backbone, optionally paired with a lightweight Swin Transformer branch.
4. **Bilateral branch:** shared-weight Siamese encoders for left/right plantar images; compute aligned regional feature differences and temperature asymmetry features only when calibrated temperature values are available.
5. **Fusion head:** gated attention over image embeddings, asymmetry features and non-identifying acquisition metadata.
6. **Prediction heads:** separate experimental heads for risk-label classification and segmentation-derived measurements. Define classes with clinical collaborators before training.
7. **Uncertainty:** temperature scaling or deep ensembles; abstain / refer for human review when confidence is low or image quality is poor.
8. **Explainability:** Grad-CAM, occlusion sensitivity and feature-ablation analysis.

## 5. End-to-end methodology
- Audit cohort provenance, label definitions, patient IDs, device types and missing metadata.
- Split by patient, never by image; keep repeat visits from one patient in a single split.
- Reserve a site/device cohort for external testing where possible.
- Standardize image dimensions without destroying thermal color information; preserve raw originals and metadata.
- Apply only clinically plausible augmentation: small rotations, flips only if laterality is tracked, mild crop/scale and sensor-noise simulation. Avoid color jitter that changes thermal meaning.
- Train segmentation first; inspect Dice, IoU and boundary errors.
- Train classification with class-weighted loss or focal loss only if imbalance warrants it.
- Compare CNN baseline, transformer baseline and fused model through ablation studies.
- Calibrate probabilities and report confidence intervals with patient-level bootstrap.
- Conduct subgroup and domain-shift analysis by camera, site, age band and acquisition condition where permitted.

## 6. Evaluation plan
**Segmentation:** Dice, IoU, sensitivity, precision, boundary F1.

**Classification:** AUROC, AUPRC, sensitivity, specificity, F1, balanced accuracy, confusion matrix, calibration (ECE / Brier score).

**Robustness:** external-cohort performance, device/site stratification, corruption tests, missing-pair analysis.

**Explainability:** localization sanity checks, expert review and occlusion / feature-ablation tests. Saliency maps are not proof of clinical reasoning.

## 7. Suggested technology stack
Python, PyTorch, MONAI (optional), timm, Albumentations, OpenCV, NumPy, pandas, scikit-learn, Captum, Grad-CAM, MLflow, FastAPI and Streamlit.

## 8. Repository implementation plan
See [BLUEPRINT.md](BLUEPRINT.md) for milestones, proposed folder layout, experiments, risks and acceptance criteria.

## 9. Safety and limitations
This project must not diagnose, prescribe treatment or replace foot examination. Thermography is sensitive to room temperature, acclimatization, camera calibration, distance, posture and recent activity. A model trained on one device or cohort may fail elsewhere. No clinical performance claim is valid until a sufficiently powered, independently validated study is completed.

## Interactive research demo
A Streamlit image-inspection application is included in `app.py`. It supports image upload, metadata display, exploratory intensity visualization and JSON inspection-report export. It intentionally does **not** produce segmentation masks, clinical risk scores, diagnoses or Grad-CAM because trained and validated model weights are not yet connected.

Run locally:
```bash
python -m venv .venv
# activate the environment, then:
pip install -r requirements.txt
streamlit run app.py
```

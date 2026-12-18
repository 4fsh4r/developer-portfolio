# Blueprint: Diabetic Foot Thermogram Intelligence

## Project identity
**Working title:** Diabetic Foot Thermogram Intelligence: A Bilateral, Explainable Deep Learning Pipeline for Plantar Thermal Pattern Analysis

**Category:** Biomedical AI / Medical imaging / Deep learning

**Core research question:** Can a quality-aware segmentation and bilateral feature-fusion pipeline produce reproducible thermal-pattern measurements and generalize across imaging devices and clinical sites?

## A. Scope and deliverables
The project has two explicitly separated tracks:
- **Track A — segmentation and measurement:** feasible to prototype using PT-3 image-mask pairs.
- **Track B — risk classification:** requires a separate cohort with clinically defined patient-level outcomes. It cannot be trained or evaluated from segmentation masks alone.

Deliverables: reproducible data audit, segmentation model, bilateral analysis module, classification research protocol, explainability report, model card, experiment tracking and a demonstration dashboard using only approved data.

## B. System architecture
`Thermogram + metadata`
→ quality / calibration checks
→ plantar segmentation
→ region normalization and measurement
→ shared-weight left/right feature encoders
→ asymmetry + image-feature fusion
→ classification / uncertainty heads
→ explanation + human-review report.

### Module details
1. **Data registry:** manifest with image path, patient pseudonym, visit ID, side, device, site, acquisition conditions, label source and consent status. Keep direct identifiers out.
2. **Preprocessing:** preserve raw image; normalize orientation and dimensions; document palette conversion. If raw temperature arrays are unavailable, do not claim absolute temperature measurement from pseudo-color RGB.
3. **Segmentation:** U-Net++ baseline; SegFormer-B0/B1 challenger. Loss: Dice + BCE (or focal Tversky if justified).
4. **Thermal feature extraction:** ConvNeXt-Tiny baseline; EfficientNetV2 comparison. Transformer branch is an experimental challenger, not assumed superior.
5. **Bilateral comparison:** Siamese shared encoder. Align left/right feet; compute region-wise embedding differences. Temperature deltas require calibrated temperature data and a documented acquisition protocol.
6. **Fusion:** gated multimodal fusion or cross-attention; include missing-modality masks so absent contralateral images do not silently become zeros.
7. **Classification:** labels and endpoint must be defined by clinicians (for example, a documented screening outcome); avoid inventing disease classes from visual appearance.
8. **Calibration / abstention:** temperature scaling, ensemble disagreement and quality-based abstention.
9. **Explainability:** Grad-CAM, occlusion maps, region ablation and explanation stability across augmentations.
10. **Serving:** FastAPI inference endpoint and Streamlit research dashboard; role-based access and audit logging if sensitive data is used.

## C. Dataset and governance
- Public starting point: PT-3 plantar IRT dataset, 733 images and masks with an external validation subset described in its repository.
- PT-3 supports segmentation research, not clinical diabetic-foot classification labels.
- Classification requires an additional approved, de-identified dataset with patient-level reference labels, consistent outcome definitions and sufficient representation across sites/devices.
- Confirm dataset terms, institutional approval, consent / waiver, retention rules and access controls.
- Maintain a dataset datasheet: provenance, inclusion criteria, exclusions, label process, device distribution and known biases.

## D. Experimental protocol
1. Create immutable raw-data manifest and checksum each file.
2. Run duplicate detection and patient-level leakage audit.
3. Establish patient-level train/validation/test partitions; use site-held-out external test when possible.
4. Train segmentation baseline and compare U-Net++ vs SegFormer.
5. Freeze segmentation protocol before evaluating downstream classification.
6. Compare: (i) CNN only, (ii) bilateral Siamese, (iii) CNN + asymmetry features, (iv) fused CNN-transformer.
7. Perform ablations for segmentation masks, bilateral branch, metadata, quality gate and augmentation.
8. Tune thresholds only on validation data; lock them before test.
9. Report patient-level bootstrap confidence intervals, calibration and subgroup results.
10. Have qualified reviewers assess error cases and explanation maps.

## E. Metrics and acceptance gates
- Segmentation: Dice, IoU, sensitivity, precision, boundary F1.
- Classification: AUROC, AUPRC, sensitivity, specificity, F1, balanced accuracy, PPV/NPV at stated prevalence, Brier score and ECE.
- Robustness: site/device-held-out results, quality-stratified metrics, missing-pair performance.
- Acceptance: no patient leakage; documented labels; external validation; confidence intervals; no unsupported clinical claims. Do not set an arbitrary target accuracy before the cohort and task are defined.

## F. Proposed repository structure
```
diabetic-foot-thermogram-intelligence/
├── README.md
├── BLUEPRINT.md
├── configs/
├── data/
│   ├── raw/                 # not committed
│   ├── processed/           # not committed
│   └── manifests/
├── notebooks/
├── src/
│   ├── data/
│   ├── preprocessing/
│   ├── segmentation/
│   ├── features/
│   ├── bilateral/
│   ├── models/
│   ├── explainability/
│   ├── evaluation/
│   └── api/
├── tests/
├── reports/
├── model_cards/
└── requirements.txt
```

## G. Phased execution
| Phase | Work | Exit evidence |
|---|---|---|
| 1. Governance | Dataset terms, cohort/label protocol, data dictionary | Approved dataset plan |
| 2. Data audit | Manifest, duplicates, patient split, quality analysis | Audit report |
| 3. Segmentation | U-Net++ and SegFormer experiments | Held-out Dice/IoU report |
| 4. Bilateral features | Alignment, Siamese encoder, asymmetry calculations | Unit tests + feature report |
| 5. Classification | Clinically defined labels, baselines and fusion | Locked validation protocol |
| 6. Explainability | Grad-CAM, occlusion, stability checks | Explanation review |
| 7. Robustness | External cohort, calibration, subgroup analysis | Model card |
| 8. Demo | API + dashboard + audit trail | Reproducible research demo |

## H. Risks and mitigations
- **No clinical labels:** do not infer them; limit initial work to segmentation and measurements.
- **Pseudo-color images:** avoid claiming Celsius temperature unless calibrated temperature data exists.
- **Small cohort:** use patient-level cross-validation and confidence intervals; avoid overfitting.
- **Device/site shift:** site-held-out evaluation and domain-shift reporting.
- **Data leakage:** split by patient and visit before augmentation.
- **Saliency overclaim:** validate explanations with perturbation and expert review.

## I. Ethical boundary
Research prototype only. Not a medical device, diagnostic tool or treatment recommendation. Any clinical deployment requires prospective validation, clinical governance, regulatory review and appropriate security/privacy controls.

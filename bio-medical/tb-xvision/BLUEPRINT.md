# Blueprint: TB-XVision

## Project identity
**Working title:** TB-XVision: A Multi-Task, Symmetry-Aware and Explainable Deep Learning Framework for Tuberculosis-Related Findings in Chest Radiographs

**Category:** Biomedical AI / Computer vision / Medical imaging

**Core research question:** Can a multi-task CXR model jointly classify TB-related categories and localize annotated regions while retaining calibration and cross-source generalization?

## A. Scope and deliverables
Build a reproducible research pipeline with:
- CXR data audit and patient/source-aware splits.
- Multi-class image-level classifier.
- Lesion-region localization head using available bounding boxes.
- Optional lung segmentation and bilateral context branch.
- Explainability and calibration reports.
- External dataset evaluation and model card.
- Research dashboard that clearly communicates uncertainty and non-diagnostic status.

## B. System architecture
`CXR image + metadata`
→ ingestion / quality control
→ normalization
→ optional lung segmentation
→ CNN / transformer encoder
→ bilateral-context feature module
→ multi-task heads
→ calibrated class probabilities + candidate regions
→ explanation / uncertainty report for human review.

### Module details
1. **Ingestion:** support PNG/JPEG and DICOM via pydicom; preserve source, view position and image metadata where permitted.
2. **Preprocessing:** orientation checks, pixel-value handling, resizing and normalization. Avoid aggressive histogram transformations that may erase clinical signals.
3. **Lung segmentation:** optional U-Net model or validated masks; compare with full-image input to detect reliance on non-lung shortcuts.
4. **Backbone:** DenseNet-121 as a reproducible baseline; compare ConvNeXt-Tiny and Swin Transformer.
5. **Bilateral context:** encode left/right lung regions with shared weights; add cross-attention or symmetry-difference features. Treat this as an ablation because disease can be asymmetric and image positioning varies.
6. **Classification head:** dataset-defined categories. TBX11K includes healthy, sick/non-TB and TB-related categories; follow official label and split definitions exactly.
7. **Localization head:** detector trained from TBX11K bounding boxes; report box-level metrics. Do not invent localization labels for datasets that provide only image-level labels.
8. **Multi-task loss:** weighted classification loss + box classification / regression loss; tune weights on validation only.
9. **Explainability:** Grad-CAM, attention visualization, occlusion sensitivity and overlap with reference boxes.
10. **Reliability:** temperature scaling, deep ensembles, out-of-distribution flags and quality-based abstention.
11. **Serving:** FastAPI inference service and Streamlit research interface; log model version and input provenance without retaining unnecessary identifiers.

## C. Dataset and governance
### Primary
- **TBX11K:** 11,200 CXRs, bounding-box annotations and multiple categories; official repository provides dataset splits and baseline research.
- Use the official split protocol; verify image/annotation mapping and class semantics.
- Check dataset license and research-use terms before redistribution.

### External / complementary
- **Montgomery County CXR** and **Shenzhen CXR** from the NLM resource collection.
- These datasets are smaller and have image-level labels; use for external classification evaluation, not box localization unless valid boxes exist.
- Check overlap with TBX11K and other cohorts. TorchXRayVision documentation explicitly warns about overlap between TBX11K and NLM TB datasets; do not create leakage by training on one and testing on overlapping samples.

## D. Experimental protocol
1. Record dataset version, license, source, patient IDs (if available), labels and annotation provenance.
2. Run duplicate and near-duplicate detection across all sources.
3. Respect official TBX11K splits; use patient-level grouping whenever identifiers permit.
4. Establish DenseNet-121 classification baseline.
5. Add localization head and evaluate classification/localization jointly.
6. Compare full-image vs lung-masked input.
7. Compare CNN vs transformer vs bilateral-context variants.
8. Run ablations for lung mask, symmetry branch, localization supervision and augmentation.
9. Tune thresholds/calibration on validation only; freeze before test.
10. Evaluate on a distinct external source with source-aware reporting.
11. Review false negatives, non-TB mimics and shortcut-learning examples with qualified readers.
12. Report patient/source-level confidence intervals and calibration.

## E. Metrics and acceptance gates
- Classification: AUROC, AUPRC, sensitivity, specificity, F1, balanced accuracy, confusion matrix, Brier score and ECE.
- Localization: mAP at specified IoU thresholds, precision, recall, IoU and box sensitivity.
- Robustness: external-source metrics, source/device stratification, subgroup analysis and quality-failure rate.
- Reliability: calibration, uncertainty coverage-risk and abstention behavior.
- Acceptance: no known train-test overlap; documented label semantics; external-source evaluation; confidence intervals; transparent limitations. Do not claim clinical readiness based on a single benchmark score.

## F. Proposed repository structure
```
tb-xvision/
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
│   ├── lung_segmentation/
│   ├── models/
│   ├── bilateral_context/
│   ├── localization/
│   ├── explainability/
│   ├── calibration/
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
| 1. Dataset audit | Licenses, provenance, labels, duplicates, splits | Data audit |
| 2. Baseline | DenseNet-121 classifier | Baseline metrics |
| 3. Multi-task | Add TB region detector | Classification + localization report |
| 4. Advanced models | ConvNeXt / Swin and bilateral context | Ablation comparison |
| 5. Explainability | Grad-CAM, box overlap, perturbation tests | Explanation report |
| 6. Reliability | Calibration, uncertainty, abstention | Reliability report |
| 7. Generalization | Source-held-out evaluation | External validation report |
| 8. Demo | API, dashboard, model card | Reproducible research demo |

## H. Risks and mitigations
- **Dataset overlap:** audit provenance and hashes; do not test on data used during training.
- **Label ambiguity:** preserve original categories and distinguish image-level labels from microbiological confirmation.
- **Shortcut learning:** inspect borders, text markers, devices and source-specific artifacts; compare lung-masked inputs.
- **Class imbalance:** use weighted sampling/loss only after quantifying distribution.
- **Domain shift:** source-held-out tests and calibration.
- **False reassurance:** uncertainty and human review; never present output as a definitive diagnosis.

## I. Ethical boundary
This is a research and educational prototype only. It must not diagnose TB, recommend treatment or replace radiologist / clinician assessment. Any intended clinical use requires independent clinical validation, appropriate approvals, regulatory review, privacy safeguards and prospective evaluation.

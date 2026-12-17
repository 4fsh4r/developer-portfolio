# Explainable Ultrasound Image Classification — research prototype

**Stack:** Python, TensorFlow/Keras, CNN, Grad-CAM (XAI)

This runnable educational baseline trains a CNN on a folder-based image dataset and provides inference plus Grad-CAM visualization for qualitative debugging.

## Setup
Python 3.10/3.11 recommended.
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Dataset layout
Use only authorized, de-identified images:
```
data/
  class_a/image001.png
  class_b/image002.png
```
Folder names become labels; the code does not assign medical meaning to them.

## Run
```bash
python train.py --data data --epochs 5
python predict.py --image path/to/authorized-image.png
```
Use `save_gradcam(model, image_path)` from `src.explain` after loading a trained model.

## Included code
- `src/data.py`: dataset loading and train/validation split.
- `src/model.py`: CNN baseline.
- `train.py`: training and model export.
- `predict.py`: single-image inference.
- `src/explain.py`: Grad-CAM heatmap utility.

## Limitations and responsible use
This is a newly authored educational baseline based on the supplied project description, not the original project model or a validated fetal screening system. No dataset, trained weights, clinical labels, or performance results are included. Outputs are not diagnostic and must never guide pregnancy or treatment decisions. Real research requires ethics approval, expert-labelled data, privacy safeguards, external validation and clinical oversight.

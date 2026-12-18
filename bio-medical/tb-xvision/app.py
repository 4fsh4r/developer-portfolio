from datetime import datetime, timezone
import json
import numpy as np
import streamlit as st
from PIL import Image, ImageOps, ImageEnhance
import matplotlib.pyplot as plt

st.set_page_config(page_title="TB-XVision", page_icon="🫁", layout="wide")
st.title("🫁 TB-XVision")
st.caption("Research workbench • chest X-ray inspection • multi-task model-ready workflow")

st.warning("RESEARCH DEMO ONLY — No trained TB classifier or lesion detector is connected. This application does not diagnose tuberculosis or provide medical advice.")

with st.sidebar:
    st.header("Study configuration")
    study_id = st.text_input("Pseudonymous study ID", value="CXR-DEMO-001")
    view = st.selectbox("Radiograph view", ["PA", "AP", "Lateral", "Unknown"])
    source = st.text_input("Dataset / source (optional)")
    st.caption("Do not enter patient names, medical record numbers or direct identifiers.")

uploaded = st.file_uploader("Upload chest X-ray", type=["png", "jpg", "jpeg", "tif", "tiff"])
if uploaded:
    try:
        image = ImageOps.exif_transpose(Image.open(uploaded)).convert("L")
        c1, c2 = st.columns([1.25, 1])
        with c1:
            st.subheader("Uploaded radiograph")
            st.image(image, use_container_width=True)
        with c2:
            st.subheader("Image inspection")
            st.metric("Image dimensions", f"{image.width} × {image.height}")
            st.metric("File size", f"{len(uploaded.getvalue()) / 1024:.1f} KB")
            st.write("**View:**", view)
            st.write("**Source:**", source or "Not supplied")
            st.write("**Format:**", uploaded.type or "Unknown")
            st.info("This is basic image inspection only. It does not verify patient identity, radiographic adequacy, TB status or clinical findings.")
        st.subheader("Exploratory visualization")
        enhanced = ImageEnhance.Contrast(image).enhance(1.15)
        a, b = st.columns(2)
        with a:
            st.write("Original grayscale")
            st.image(image, use_container_width=True)
        with b:
            st.write("Mild contrast-adjusted view (display aid only)")
            st.image(enhanced, use_container_width=True)
        gray = np.asarray(image)
        fig, ax = plt.subplots(figsize=(9, 3))
        ax.hist(gray.ravel(), bins=48)
        ax.set_title("Pixel intensity distribution (not a disease score)")
        ax.set_xlabel("Grayscale intensity")
        ax.set_ylabel("Pixel count")
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Research pipeline readiness")
        steps = [
            ("Image ingestion", "Complete"),
            ("DICOM metadata / view audit", "Not performed — PNG/JPEG upload"),
            ("Lung segmentation", "Not connected"),
            ("TB multi-class classifier", "Not connected"),
            ("Bounding-box lesion detector", "Not connected"),
            ("Grad-CAM / calibration / uncertainty", "Not connected"),
            ("External-source validation", "Not performed"),
        ]
        for label, status in steps:
            st.write(f"**{label}:** {status}")
        st.info("Next implementation stage: train a DenseNet baseline on an audited dataset, then add a localization head using valid box annotations. Image-level labels must not be treated as bounding boxes.")

        report = {
            "project": "TB-XVision",
            "mode": "inspection_only_no_model",
            "study_id": study_id,
            "view": view,
            "source": source or None,
            "image_width": image.width,
            "image_height": image.height,
            "file_size_bytes": len(uploaded.getvalue()),
            "pipeline": dict(steps),
            "prediction": None,
            "note": "No TB classification, lesion localization, diagnosis or Grad-CAM was generated.",
            "created_utc": datetime.now(timezone.utc).isoformat(),
        }
        st.download_button("Download inspection report (JSON)", json.dumps(report, indent=2), file_name="tb_xvision_inspection_report.json", mime="application/json")
    except Exception as exc:
        st.error(f"Could not read this image: {exc}")
else:
    st.info("Upload a chest X-ray to inspect it and prepare a research report. No prediction will be generated until validated model weights are integrated.")

st.divider()
st.caption("Research prototype only. CXR findings are not specific to TB. This application is not a diagnostic device and must not replace clinician or radiologist assessment.")

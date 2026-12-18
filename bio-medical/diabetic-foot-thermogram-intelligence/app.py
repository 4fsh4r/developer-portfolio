from datetime import datetime, timezone
from io import BytesIO
import json
import numpy as np
import streamlit as st
from PIL import Image, ImageOps
import matplotlib.pyplot as plt

st.set_page_config(page_title="Diabetic Foot Thermogram Intelligence", page_icon="🌡️", layout="wide")
st.title("🌡️ Diabetic Foot Thermogram Intelligence")
st.caption("Research workbench • thermal image inspection • model-ready workflow")

st.warning("RESEARCH DEMO ONLY — No trained clinical model is connected. This application does not classify diabetic-foot disease, calculate clinical risk, or provide medical advice.")

with st.sidebar:
    st.header("Study configuration")
    study_id = st.text_input("Pseudonymous study ID", value="DEMO-001")
    side = st.selectbox("Image / view", ["Left plantar", "Right plantar", "Bilateral set"])
    camera = st.text_input("Camera / device (optional)")
    calibrated = st.checkbox("Calibrated temperature data available")
    st.caption("Do not enter names, hospital IDs, contact details or other direct identifiers.")

uploaded = st.file_uploader("Upload plantar thermogram", type=["png", "jpg", "jpeg", "tif", "tiff"])
if uploaded:
    try:
        image = Image.open(uploaded)
        image = ImageOps.exif_transpose(image).convert("RGB")
        arr = np.asarray(image)
        c1, c2 = st.columns([1.25, 1])
        with c1:
            st.subheader("Uploaded image")
            st.image(image, use_container_width=True)
        with c2:
            st.subheader("Image inspection")
            st.metric("Image dimensions", f"{image.width} × {image.height}")
            st.metric("Color channels", "RGB")
            st.metric("File size", f"{len(uploaded.getvalue()) / 1024:.1f} KB")
            st.write("**Study side:**", side)
            st.write("**Device metadata:**", camera or "Not supplied")
            st.write("**Temperature calibration:**", "Declared available" if calibrated else "Not supplied")
            st.info("RGB pixel values are not calibrated temperatures. Absolute °C measurements are unavailable unless raw calibrated thermal data and acquisition metadata are provided.")
        st.subheader("Exploratory visualization")
        gray = np.asarray(image.convert("L"))
        fig, ax = plt.subplots(figsize=(9, 3))
        ax.hist(gray.ravel(), bins=48)
        ax.set_title("Image intensity distribution (not temperature distribution)")
        ax.set_xlabel("Grayscale intensity")
        ax.set_ylabel("Pixel count")
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Research pipeline readiness")
        steps = [
            ("Image ingestion", "Complete"),
            ("Metadata / calibration audit", "Needs review" if not calibrated else "Metadata declared; verify source"),
            ("Foot segmentation model", "Not connected"),
            ("Bilateral Siamese model", "Not connected"),
            ("Clinical classification model", "Not connected — requires approved labelled cohort"),
            ("Grad-CAM / uncertainty", "Not connected"),
        ]
        for label, status in steps:
            st.write(f"**{label}:** {status}")
        st.info("Next implementation stage: connect a trained segmentation model, then a separately trained and externally validated classification model. PT-3 segmentation masks alone cannot provide diabetic-foot clinical labels.")

        report = {
            "project": "Diabetic Foot Thermogram Intelligence",
            "mode": "inspection_only_no_model",
            "study_id": study_id,
            "view": side,
            "device": camera or None,
            "temperature_calibration_declared": calibrated,
            "image_width": image.width,
            "image_height": image.height,
            "file_size_bytes": len(uploaded.getvalue()),
            "pipeline": dict(steps),
            "prediction": None,
            "note": "No diagnosis, risk score, segmentation prediction or Grad-CAM was generated.",
            "created_utc": datetime.now(timezone.utc).isoformat(),
        }
        st.download_button("Download inspection report (JSON)", json.dumps(report, indent=2), file_name="thermogram_inspection_report.json", mime="application/json")
    except Exception as exc:
        st.error(f"Could not read this image: {exc}")
else:
    st.info("Upload a thermogram to inspect the image and prepare a research report. No prediction will be generated until validated model weights are integrated.")

st.divider()
st.caption("Research prototype only. Thermography depends on camera calibration, room conditions, acclimatization, posture and acquisition protocol. Not a medical device.")

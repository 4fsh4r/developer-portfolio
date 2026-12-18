from datetime import datetime, timezone
import json
import numpy as np
import streamlit as st
from PIL import Image, ImageOps
import matplotlib.pyplot as plt

st.set_page_config(page_title="ThermoSense | Research Studio", page_icon="◈", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--ink:#eaf1f5;--muted:#91a4b2;--panel:#111e2b;--panel2:#162636;--line:#263b4d;--cyan:#63e2d0;--blue:#81b9ff;--amber:#ffc879}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(ellipse at 10% 0%,#173447 0%,#0b1420 42%,#09111b 100%);color:var(--ink)}
.block-container{max-width:1440px;padding-top:2rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:#0b1723;border-right:1px solid #263b4d}
[data-testid="stSidebar"] *{color:#dce8ef}
h1,h2,h3{font-family:'Manrope',sans-serif!important;letter-spacing:-.035em;color:#f3f8fb}
p,.stMarkdown{color:#c2d0d9}
.hero{padding:30px 34px;border:1px solid #2a4658;border-radius:24px;background:linear-gradient(115deg,rgba(21,52,68,.96),rgba(18,31,47,.93));box-shadow:0 18px 60px rgba(0,0,0,.2);margin-bottom:22px}
.eyebrow{font:500 11px 'DM Mono';letter-spacing:.16em;text-transform:uppercase;color:#63e2d0}
.hero h1{font-size:36px;margin:8px 0 6px}
.hero p{font-size:14px;color:#a9bdc9;margin:0;max-width:760px}
.panel{background:linear-gradient(145deg,#142536,#101c29);border:1px solid #2a4052;border-radius:18px;padding:20px 22px;margin-bottom:14px}
.metric{background:#132434;border:1px solid #2a4052;border-radius:15px;padding:16px 18px;min-height:98px}
.metric .k{font:11px 'DM Mono';text-transform:uppercase;letter-spacing:.1em;color:#91a9b9}
.metric .v{font:700 24px 'Manrope';color:#f4f8fb;margin-top:6px}
.metric .s{font-size:11px;color:#8fa4b2;margin-top:3px}
.pill{display:inline-block;padding:5px 10px;border-radius:30px;border:1px solid #31665f;background:#14342f;color:#8cf0d8;font:11px 'DM Mono';letter-spacing:.05em}
.warning{border:1px solid #725a36;background:#302719;color:#f4d4a0;padding:12px 15px;border-radius:12px;font-size:12px}
.muted{font-size:12px;color:#8fa4b2}
div[data-testid="stFileUploader"]{border:1px dashed #45677c;border-radius:16px;background:#122536;padding:12px}
.stButton>button,.stDownloadButton>button{border-radius:11px;border:1px solid #397a78;background:#174943;color:#eafffa;font-weight:600}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#63e2d0;background:#1b5a54;color:white}
div[data-testid="stTabs"] button{font-weight:600}
hr{border-color:#263b4d}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ◈ THERMOSENSE")
    st.caption("BIOMEDICAL AI / RESEARCH SUITE")
    page = st.radio("WORKSPACE", ["Overview", "Image analysis", "Methodology", "Export & provenance"], label_visibility="visible")
    st.divider()
    st.markdown("**PROJECT STATUS**")
    st.markdown('<span class="pill">RESEARCH PROTOTYPE</span>', unsafe_allow_html=True)
    st.caption("Model weights: not connected")
    st.caption("Clinical prediction: disabled")
    st.divider()
    study_id = st.text_input("Pseudonymous study ID", "THERMO-001")
    side = st.selectbox("Image view", ["Left plantar", "Right plantar", "Bilateral set"])
    device = st.text_input("Camera / device", placeholder="Optional metadata")
    calibration = st.selectbox("Thermal data type", ["Color-rendered thermogram", "Calibrated radiometric data", "Unknown"])
    st.caption("Never enter direct patient identifiers.")

st.markdown('<div class="hero"><div class="eyebrow">ADVANCED BIOMEDICAL IMAGING / 01</div><h1>ThermoSense</h1><p>Explainable plantar thermography research studio. A structured workspace for image quality review, thermal-data provenance, bilateral analysis planning and model evaluation.</p><br><span class="pill">● MODEL-INTEGRATION READY</span> &nbsp; <span class="muted">DIABETIC FOOT THERMOGRAM CLASSIFICATION</span></div>', unsafe_allow_html=True)
st.markdown('<div class="warning">RESEARCH-ONLY WORKSPACE · No trained clinical model is connected. No diabetic-foot classification, risk score, diagnosis, segmentation mask or Grad-CAM is generated. Color-rendered RGB pixels are not calibrated temperature values.</div>', unsafe_allow_html=True)

uploaded = st.file_uploader("Import plantar thermogram", type=["png","jpg","jpeg","tif","tiff"], help="Use de-identified research images only.")
image = None
arr = None
if uploaded:
    try:
        image = ImageOps.exif_transpose(Image.open(uploaded)).convert("RGB")
        arr = np.asarray(image)
    except Exception as e:
        st.error(f"Image could not be opened: {e}")

if page == "Overview":
    st.markdown("### Research workspace")
    a,b,c,d=st.columns(4)
    for col,k,v,s in [(a,"INPUT STATUS","Ready" if image else "Awaiting image","Upload a de-identified thermogram"),(b,"IMAGE RESOLUTION",f"{image.width} × {image.height}" if image else "—","Native pixel dimensions"),(c,"THERMAL METADATA", "Declared" if calibration=="Calibrated radiometric data" else "Unverified","Calibration must be checked at source"),(d,"MODEL STATUS","Not connected","No prediction is currently available")]:
        with col: st.markdown(f'<div class="metric"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{s}</div></div>',unsafe_allow_html=True)
    st.markdown("### Analysis pathway")
    cols=st.columns(5)
    for i,(name,desc) in enumerate([("01 · Import","Image + provenance"),("02 · Quality","Orientation, artifacts"),("03 · Segment","U-Net++ / SegFormer"),("04 · Compare","Siamese bilateral branch"),("05 · Explain","Calibration + XAI")]):
        with cols[i]:
            st.markdown(f'<div class="panel"><div class="eyebrow">{name}</div><b>{desc}</b><p class="muted">{"Input stage" if i==0 and image else "Planned module"}</p></div>',unsafe_allow_html=True)
    if image:
        st.image(image, caption="Current uploaded image · not interpreted by a diagnostic model", width=500)
    else:
        st.info("Import a thermogram to activate image review and report preparation.")
elif page == "Image analysis":
    st.markdown("### Image analysis")
    if not image:
        st.info("Upload a thermogram using the import control in the sidebar area above.")
    else:
        left,right=st.columns([1.2,1])
        with left:
            st.markdown('<div class="panel"><div class="eyebrow">SOURCE IMAGE</div><h3>Plantar thermogram</h3></div>',unsafe_allow_html=True)
            st.image(image,use_container_width=True)
        with right:
            st.markdown('<div class="panel"><div class="eyebrow">ACQUISITION METADATA</div><h3>Image profile</h3></div>',unsafe_allow_html=True)
            st.metric("Dimensions",f"{image.width} × {image.height}")
            st.metric("File size",f"{len(uploaded.getvalue())/1024:.1f} KB")
            st.write("**View:**",side)
            st.write("**Device:**",device or "Not supplied")
            st.write("**Thermal format:**",calibration)
            st.write("**Channels:** RGB")
        st.markdown("### Exploratory image diagnostics")
        tab1,tab2,tab3=st.tabs(["Intensity distribution","Channel profile","Pipeline readiness"])
        with tab1:
            gray=np.asarray(image.convert("L"))
            fig,ax=plt.subplots(figsize=(9,3));fig.patch.set_facecolor("#142536");ax.set_facecolor("#142536")
            ax.hist(gray.ravel(),bins=64,color="#63e2d0",alpha=.85);ax.set_title("Grayscale pixel intensity · not temperature",color="white");ax.tick_params(colors="#a9bdc9");ax.spines[:].set_color("#40596b")
            st.pyplot(fig);plt.close(fig)
        with tab2:
            fig,ax=plt.subplots(figsize=(9,3));fig.patch.set_facecolor("#142536");ax.set_facecolor("#142536")
            for i,label in enumerate(["Red","Green","Blue"]): ax.hist(arr[:,:,i].ravel(),bins=48,histtype="step",linewidth=1.6,label=label)
            ax.legend(facecolor="#142536",labelcolor="white");ax.set_title("RGB channel distribution",color="white");ax.tick_params(colors="#a9bdc9");ax.spines[:].set_color("#40596b")
            st.pyplot(fig);plt.close(fig)
        with tab3:
            for name,status in [("Image ingestion","Complete"),("Provenance review","Manual review required"),("Foot segmentation","Model not connected"),("Bilateral Siamese encoder","Model not connected"),("Clinical classification","Requires approved labelled cohort"),("Grad-CAM / uncertainty","Model not connected")]:
                st.write(f"**{name}**  ·  {status}")
            from pathlib import Path
            checkpoint=Path("artifacts/foot_unet.pt")
            if checkpoint.exists():
                st.success("Segmentation checkpoint detected.")
                if st.button("Run plantar segmentation",key="run_foot_seg"):
                    from src.inference import segment_palm
                    mask=segment_palm(image,checkpoint)
                    fig,ax=plt.subplots(figsize=(7,5));ax.imshow(image.resize((mask.shape[1],mask.shape[0])));ax.imshow(mask,alpha=.42,cmap="winter",vmin=0,vmax=1);ax.axis("off");ax.set_title("Model-generated segmentation overlay · research only")
                    st.pyplot(fig);plt.close(fig)
            else:
                st.caption("Train the U-Net and save artifacts/foot_unet.pt to enable model-generated segmentation here.")
            if side == "Bilateral set":
                right_upload=st.file_uploader("Import paired right plantar image",type=["png","jpg","jpeg","tif","tiff"],key="paired_right_thermogram")
                bilateral_ckpt=Path("artifacts/bilateral_convnext.pt")
                if right_upload and bilateral_ckpt.exists() and st.button("Run bilateral research model",key="run_bilateral_foot"):
                    from PIL import Image as PILImage
                    from src.inference import classify_pair
                    right_image=PILImage.open(right_upload).convert("RGB")
                    scores=classify_pair(image,right_image,bilateral_ckpt)
                    st.write("Numeric model class scores · map only using the cohort's approved label dictionary")
                    st.bar_chart({f"class_{i}":float(v) for i,v in enumerate(scores)})
                    st.caption("Experimental research scores only. These are not a diabetic-foot diagnosis or clinical risk estimate.")
                elif not bilateral_ckpt.exists():
                    st.caption("Train the bilateral ConvNeXt model and save artifacts/bilateral_convnext.pt to enable paired inference.")
elif page == "Methodology":
    st.markdown("### Model architecture & research protocol")
    st.markdown('<div class="panel"><div class="eyebrow">PROPOSED PIPELINE</div><h3>Quality-aware bilateral feature fusion</h3><p>Thermogram → acquisition quality gate → plantar segmentation (U-Net++ / SegFormer) → ConvNeXt feature encoder → shared-weight Siamese comparison → gated fusion → calibrated prediction + abstention → Grad-CAM / occlusion review.</p></div>',unsafe_allow_html=True)
    for title,body in [("01 · Segmentation","Train on valid foot-region masks. Report Dice, IoU, boundary F1 and segmentation failure cases."),("02 · Bilateral analysis","Align left/right views and compare shared encoder embeddings. Absolute temperature differences require calibrated radiometric values."),("03 · Classification","Requires an independent, approved patient-level cohort with clinician-defined reference labels. Segmentation masks are not disease labels."),("04 · Reliability","Patient-level splits, external device/site validation, confidence intervals, probability calibration and abstention."),("05 · Explainability","Grad-CAM and occlusion maps with stability checks. Saliency is not proof of clinical reasoning.")]:
        with st.expander(title): st.write(body)
elif page == "Export & provenance":
    st.markdown("### Research record")
    if not image:
        st.info("Upload an image to prepare an inspection record.")
    else:
        record={"project":"ThermoSense","mode":"image_inspection_only","study_id":study_id,"view":side,"device":device or None,"thermal_data_type":calibration,"width":image.width,"height":image.height,"file_size_bytes":len(uploaded.getvalue()),"model_weights_connected":False,"prediction":None,"created_utc":datetime.now(timezone.utc).isoformat(),"notice":"No medical prediction or diagnosis generated."}
        st.json(record)
        st.download_button("↓  Download research inspection record",json.dumps(record,indent=2),file_name="thermosense_research_record.json",mime="application/json",use_container_width=True)
st.divider()
st.markdown('<p class="muted">THERMOSENSE · Biomedical AI Research Studio · Not a medical device. Clinical use requires independent validation, governance, regulatory review and qualified oversight.</p>',unsafe_allow_html=True)

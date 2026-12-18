"""RackMate operator dashboard — simulation mode only."""
import os
import tempfile
import pandas as pd
import streamlit as st
from engine import ArmSimulator, Inventory, SUPPORTED_CATEGORIES
from vision import detect_components

st.set_page_config(page_title="RackMate | IT Hardware Automation", page_icon="🦾", layout="wide")
inventory = Inventory()
if "rackmate_arm" not in st.session_state:
    st.session_state["rackmate_arm"] = ArmSimulator(inventory)
arm = st.session_state["rackmate_arm"]
st.markdown("""
<style>
.block-container {padding-top:1.5rem;max-width:1250px}
.hero {padding:1.4rem 1.6rem;border-radius:18px;color:white;background:linear-gradient(110deg,#101827,#25456d)}
.hero p {color:#d8e4f5;margin-bottom:0}
</style>
<div class="hero">
<div style="letter-spacing:.18em;font-size:.75rem;color:#a9c7ff">ROBOTICS × IT OPERATIONS</div>
<h1 style="margin:.25rem 0;color:white">🦾 RackMate</h1>
<p>Vision-assisted IT hardware sorting, robotic pick-and-place simulation and asset inventory.</p>
</div>
""", unsafe_allow_html=True)
st.caption("SIMULATION MODE · No physical robot or motor controller is connected.")
assets = inventory.list_assets()
sorted_count = sum(a["status"] == "sorted" for a in assets)
queued_count = sum(a["status"] == "queued" for a in assets)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Registered assets", len(assets))
c2.metric("Waiting to sort", queued_count)
c3.metric("Sorted (simulation)", sorted_count)
c4.metric("Robot state", "E-STOP" if arm.emergency_stopped else "Ready")

tab_ops, tab_inventory, tab_vision, tab_api = st.tabs(["Operations", "Asset inventory", "Vision intake", "API & integration"])
with tab_ops:
    left, right = st.columns([1, 1.4])
    with left:
        st.subheader("Register an IT component")
        with st.form("register_asset", clear_on_submit=True):
            label = st.text_input("Component label", placeholder="Example: 1TB NVMe SSD")
            category = st.selectbox("Component category", SUPPORTED_CATEGORIES)
            serial = st.text_input("Serial / asset tag (optional)")
            condition = st.selectbox("Condition", ["uninspected", "working", "damaged", "for_recycling"])
            submitted = st.form_submit_button("Add to intake queue", type="primary")
            if submitted:
                try:
                    inventory.add_asset(label, category, serial, condition)
                    st.success("Asset added to the queue.")
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    with right:
        st.subheader("Pick-and-place simulator")
        waiting = [a for a in assets if a["status"] != "sorted"]
        if waiting:
            selected = st.selectbox("Select component", waiting, format_func=lambda a: f"#{a['id']} · {a['label']} ({a['category']})")
            if st.button("▶ Simulate pick and place", type="primary", disabled=arm.emergency_stopped):
                try:
                    result = arm.execute(selected["id"])
                    st.session_state["last_result"] = result
                    st.success(result["message"])
                    st.write(f"**Destination bin:** {result['category']}")
                    st.write(f"**Pick / place (mm):** {result['pick_xy_mm']} → {result['place_xy_mm']}")
                    st.write(f"**Joint angles (degrees):** {result['pick_joints_deg']} → {result['place_joints_deg']}")
                    st.rerun()
                except (ValueError, RuntimeError) as exc:
                    st.error(str(exc))
        else:
            st.info("Register an asset to begin a simulation.")
        st.divider()
        if arm.emergency_stopped:
            st.error("Emergency stop is active.")
            if st.button("Reset simulation stop"):
                arm.reset_stop()
                st.rerun()
        elif st.button("Emergency stop", type="secondary"):
            arm.emergency_stop()
            st.warning("Simulation stopped.")
            st.rerun()
    result = st.session_state.get("last_result")
    if result:
        st.subheader("Last motion plan")
        trajectory = pd.DataFrame(result["pick_trajectory"] + result["place_trajectory"])
        st.line_chart(trajectory[["shoulder_deg", "elbow_deg"]])
        st.caption("Illustrative joint-angle trajectory, not measured motor telemetry.")

with tab_inventory:
    st.subheader("IT asset register")
    current = inventory.list_assets()
    if current:
        frame = pd.DataFrame(current)
        st.dataframe(frame, use_container_width=True, hide_index=True)
        st.download_button("Export inventory CSV", frame.to_csv(index=False).encode("utf-8"), "rackmate_inventory.csv", "text/csv")
    else:
        st.info("No components registered yet.")
    st.subheader("Task history")
    tasks = inventory.list_tasks()
    if tasks:
        st.dataframe(pd.DataFrame(tasks), use_container_width=True, hide_index=True)
    else:
        st.caption("No pick-and-place tasks simulated yet.")

with tab_vision:
    st.subheader("Vision-assisted intake")
    st.write("Upload a photo for a custom-trained IT-component detector. Every detection needs operator confirmation.")
    uploaded = st.file_uploader("Component photo", type=["png", "jpg", "jpeg"])
    if uploaded:
        st.image(uploaded, caption="Uploaded inspection image", use_container_width=True)
        if st.button("Detect IT components"):
            suffix = os.path.splitext(uploaded.name)[1]
            path = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(uploaded.getvalue())
                    path = tmp.name
                st.session_state["detections"] = detect_components(path)
            except Exception as exc:
                st.error(str(exc))
            finally:
                if path and os.path.exists(path):
                    os.unlink(path)
    detections = st.session_state.get("detections", [])
    if detections:
        st.dataframe(pd.DataFrame(detections), use_container_width=True, hide_index=True)
        st.warning("Review labels and categories before adding detected items to inventory.")
        for i, detection in enumerate(detections):
            with st.form(f"confirm_detection_{i}"):
                st.write(f"Detected: {detection['label']} · confidence {detection['confidence']}")
                corrected = st.selectbox("Confirm category", SUPPORTED_CATEGORIES, index=SUPPORTED_CATEGORIES.index(detection["category"]), key=f"category_{i}")
                if st.form_submit_button("Confirm and add to inventory"):
                    inventory.add_asset(detection["label"], corrected)
                    st.success("Confirmed component added.")
                    st.rerun()

with tab_api:
    st.subheader("Connect RackMate to IT systems")
    st.code("uvicorn api:app --reload", language="bash")
    st.markdown("""
**REST endpoints**
- GET /health — service health
- GET /assets and POST /assets — inventory intake
- GET /robot/status — simulator and emergency-stop state
- POST /tasks/pick-place — simulate sorting
- POST /robot/stop and POST /robot/reset — software safety controls
- GET /tasks — task history

**Potential IT integrations**
- CMDB / IT asset management: register serial numbers, component type and lifecycle status.
- Data-centre operations: route replacement parts to labelled storage bins.
- E-waste workflow: segregate damaged components for inspection and recycling.
- Hardware labs: maintain traceable component intake and handling history.
""")

"""
AgriVision - Crop Disease Prediction App
Compatible with: Python 3.13, Streamlit 1.56, TensorFlow 2.21, Keras 3.x, NumPy 2.x, Pillow 12.x

Run with:  streamlit run streamlit_app.py
"""

import os, json, warnings
import numpy as np
import streamlit as st
from PIL import Image

warnings.filterwarnings("ignore")

st.set_page_config(
    page_title="AgriVision - Leaf Disease Detector",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
[data-testid="stSidebar"] { background-color: #1a2e1a; }
[data-testid="stSidebar"] * { color: #e8f5e9 !important; }
[data-testid="stSidebar"] .stButton > button {
    background: transparent; border: none;
    color: #e8f5e9 !important; text-align: left;
    width: 100%; padding: 0.6rem 1rem;
    border-radius: 0.4rem; font-size: 0.95rem;
}
[data-testid="stSidebar"] .stButton > button:hover { background-color: #2e5c2e !important; }
.active-nav {
    background-color: #3C9F63; border-radius: 0.4rem;
    padding: 0.6rem 1rem; margin-bottom: 0.3rem;
    color: white; font-weight: 700; font-size: 0.95rem;
}
.result-card {
    background: linear-gradient(135deg,#e8f5e9,#f1f8e9);
    border-left: 5px solid #3C9F63; border-radius: 0.5rem;
    padding: 1.2rem 1.5rem; margin-top: 1rem;
}
.result-card h2 { color: #2e5c2e; margin: 0 0 .4rem 0; }
.result-card p  { color: #444; margin: 0; }
.conf-bar { height:12px; background:linear-gradient(90deg,#3C9F63,#8BC34A); border-radius:6px; }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "dashboard"

def go(page):
    st.session_state.page = page

# ── File paths ────────────────────────────────────────────────────────────────
# After running convert_model.py, this will be updated automatically.
# Tries .keras first, falls back to .h5
MODEL_KERAS  = "best_model_leaf.keras"
MODEL_H5     = "best_model_leaf.h5"
CLASS_JSON   = "class_indices.json"
DISEASE_JSON = "disease_info.json"
IMG_SIZE     = (224, 224)

# ── Model loading ─────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Loading model…")
def load_model():
    import tensorflow as tf

    candidates = []
    if os.path.exists(MODEL_KERAS):
        candidates.append(MODEL_KERAS)
    if os.path.exists(MODEL_H5):
        candidates.append(MODEL_H5)

    if not candidates:
        return None, None, _missing_msg()

    for path in candidates:
        try:
            m = tf.keras.models.load_model(path, compile=False)
            return m, None, None
        except Exception:
            pass
        try:
            import keras
            m = keras.saving.load_model(path, compile=False)
            return m, None, None
        except Exception:
            pass

    return None, None, _missing_msg()


def _missing_msg():
    return (
        "**The model could not be loaded.**\n\n"
        "Your `best_model_leaf.h5` was saved as **weights-only** with an older Keras — "
        "Keras 3 cannot reconstruct the architecture from it.\n\n"
        "### ✅ One-time fix — run in your terminal:\n"
        "```bash\n"
        "pip install h5py --break-system-packages\n"
        "python convert_model.py\n"
        "```\n"
        "The script will rebuild the architecture, load your weights, and save "
        "`best_model_leaf.keras`.\n\n"
        "Then restart Streamlit:\n"
        "```bash\n"
        "streamlit run streamlit_app.py\n"
        "```"
    )


@st.cache_data(show_spinner=False)
def load_class_indices():
    if not os.path.exists(CLASS_JSON):
        return {}
    with open(CLASS_JSON) as f:
        raw = json.load(f)
    if raw and isinstance(list(raw.values())[0], int):
        return {v: k for k, v in raw.items()}
    return {int(k): v for k, v in raw.items()}


@st.cache_data(show_spinner=False)
def load_disease_info():
    if not os.path.exists(DISEASE_JSON):
        return {}
    with open(DISEASE_JSON) as f:
        return json.load(f)


def preprocess(img):
    img = img.convert("RGB").resize(IMG_SIZE, Image.LANCZOS)
    arr = np.array(img, dtype=np.float32) / 255.0
    return np.expand_dims(arr, 0)


def predict(model, img):
    x     = preprocess(img)
    preds = model.predict(x, verbose=0)
    if isinstance(preds, (list, tuple)):
        preds = preds[0]
    probs = preds[0] if preds.ndim > 1 else preds
    idx   = int(np.argmax(probs))
    return idx, float(probs[idx]), probs


# ══════════════════════════════════════════════════════════════ PAGES

def page_dashboard():
    st.title("🌿 AgriVision — Crop Disease Prediction")
    st.markdown("""
Welcome to **AgriVision**, your AI-powered plant-health assistant.

| Feature | Description |
|---|---|
| 📷 **Scan / Upload** | Upload a leaf photo for instant disease diagnosis |
| 📚 **Disease Library** | Browse all 38 detectable disease classes |
| 📈 **Crop Yield** | Estimate yield impact from disease severity |
| 💡 **Best Practices** | Expert tips for disease prevention |
| ❓ **FAQ** | Common questions answered |
    """)
    if st.button("📷 Go to Scan / Upload", use_container_width=True):
        go("scan_upload")
    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("Detectable diseases", "38", "PlantVillage")
    c2.metric("Input resolution", "224 × 224 px", "RGB")
    c3.metric("Model", "EfficientNetB0", "Transfer learning")


def page_scan_upload():
    st.title("📷 Scan / Upload Leaf Image")
    model, warn, err = load_model()

    if err:
        st.error(err)
        with st.expander("📋 Step-by-step fix", expanded=True):
            st.markdown("""
**Step 1** — Make sure `convert_model.py` is in the same folder as `streamlit_app.py`.

**Step 2** — Open a terminal in your project folder and run:
```bash
pip install h5py --break-system-packages
python convert_model.py
```

**Step 3** — The script prints one of:
- ✅ `Weights loaded successfully` → restart Streamlit
- ❌ No architecture matched → you need to re-train with your current TF/Keras

**Step 4** — Restart:
```bash
streamlit run streamlit_app.py
```
            """)
        return

    if warn:
        st.warning(warn)

    uploaded = st.file_uploader("Upload a clear photo of the leaf", type=["jpg","jpeg","png","webp"])
    if not uploaded:
        st.info("Waiting for an image…")
        return

    img = Image.open(uploaded)
    col_img, col_res = st.columns(2)

    with col_img:
        st.image(img, caption="Uploaded leaf", use_container_width=True)

    with col_res:
        class_map  = load_class_indices()
        disease_db = load_disease_info()

        with st.spinner("Analysing…"):
            try:
                idx, conf, probs = predict(model, img)
            except Exception as e:
                st.error(f"Prediction failed: `{e}`")
                return

        cls     = class_map.get(idx, f"Class {idx}")
        display = cls.replace("___", " — ").replace("_", " ")
        pct     = int(conf * 100)

        st.markdown(f"""
        <div class="result-card">
            <h2>🔬 {display}</h2>
            <p>Confidence: <strong>{pct}%</strong></p>
        </div>
        <div style="background:#e0e0e0;border-radius:6px;height:12px;margin-top:.6rem;">
            <div class="conf-bar" style="width:{pct}%;"></div>
        </div>
        """, unsafe_allow_html=True)

        info = disease_db.get(cls) or disease_db.get(display) or {}
        if info:
            with st.expander("📋 Disease details", expanded=True):
                for field in ("description","cause","symptoms","treatment","prevention","severity"):
                    val = info.get(field)
                    if val:
                        st.markdown(f"**{field.title()}:** {val}")
        elif "healthy" in cls.lower():
            st.success("✅ This leaf appears **healthy** — no disease detected.")
        else:
            st.info("No additional details found in disease_info.json for this class.")

        with st.expander("📊 Top-5 predictions"):
            top5 = np.argsort(probs)[::-1][:5]
            st.table({
                "Disease":    [class_map.get(i, f"Class {i}").replace("___"," — ").replace("_"," ") for i in top5],
                "Confidence": [f"{probs[i]*100:.1f}%" for i in top5],
            })


def page_disease_library():
    st.title("📚 Disease Library")
    class_map  = load_class_indices()
    disease_db = load_disease_info()
    if not class_map:
        st.warning(f"`{CLASS_JSON}` not found.")
        return
    search  = st.text_input("🔍 Search", placeholder="e.g. tomato, blight, rust")
    classes = sorted(class_map.values())
    if search:
        classes = [c for c in classes if search.lower() in c.lower()]
    for cls in classes:
        display = cls.replace("___"," — ").replace("_"," ")
        info    = disease_db.get(cls, {})
        with st.expander(f"🌿 {display}"):
            if info:
                for field in ("description","cause","symptoms","treatment","prevention"):
                    val = info.get(field)
                    if val:
                        st.markdown(f"**{field.title()}:** {val}")
            else:
                st.write("No detailed information available.")


def page_crop_yield():
    st.title("📈 Crop Yield Prediction")
    st.info("Estimate potential yield loss based on disease severity.")
    crop     = st.selectbox("Crop type", ["Tomato","Potato","Corn","Apple","Grape","Other"])
    area     = st.number_input("Field area (acres)", min_value=0.1, value=1.0, step=0.1)
    severity = st.slider("Disease severity (%)", 0, 100, 20)
    baseline = st.number_input("Expected healthy yield (kg/acre)", min_value=0.0, value=3000.0)
    loss     = baseline * area * (severity / 100 * 0.8)
    est      = baseline * area - loss
    st.divider()
    c1, c2 = st.columns(2)
    c1.metric("Estimated yield",      f"{est:,.0f} kg",  f"-{severity*0.8:.0f}% from severity")
    c2.metric("Projected yield loss", f"{loss:,.0f} kg", delta_color="inverse")
    st.caption("Simplified heuristic estimate. Consult an agronomist for field-specific advice.")


def page_tips():
    st.title("💡 Tips & Best Practices")
    for title, body in [
        ("🌤️ Optimal growing conditions",  "Maintain good air circulation. Avoid overhead irrigation which keeps foliage wet."),
        ("🔍 Early detection",              "Scout fields weekly. Early infections are far easier to manage."),
        ("🧴 Fungicide & pesticide use",    "Rotate chemical classes to prevent resistance. Follow label instructions."),
        ("🌱 Resistant varieties",          "Choose certified disease-resistant cultivars for your local climate."),
        ("🧹 Sanitation",                   "Remove infected material. Clean tools between rows. Don't work in wet fields."),
        ("🔄 Crop rotation",               "Avoid planting the same family in the same plot for 2–3 years."),
        ("🌿 Biological controls",         "Consider Trichoderma or Bacillus subtilis in an integrated pest management plan."),
    ]:
        with st.expander(title):
            st.write(body)


def page_faq():
    st.title("❓ FAQ / Help")
    for q, a in [
        ("What image quality gives the best results?",
         "Well-lit, in-focus photo of a single leaf on a plain background. Avoid shadows."),
        ("Which crops & diseases can the model detect?",
         "14 crops, 38 disease/healthy classes from PlantVillage (tomato, potato, corn, apple, grape, pepper, strawberry…)."),
        ("Why is confidence low?",
         "Usually poor image quality, unseen crop/disease, or unusual angle. Try a different photo."),
        ("My model still won't load.",
         "Run `python convert_model.py` — it auto-detects the architecture and re-saves in Keras 3 native format."),
        ("Does the app store my images?",
         "No. Images are processed in memory only."),
        ("How do I add more disease classes?",
         "Fine-tune the model, then update `class_indices.json` and `disease_info.json`."),
    ]:
        with st.expander(f"**{q}**"):
            st.markdown(a)


# ══════════════════════════════════════════════════════════════ SIDEBAR
NAV = [
    ("📊 Dashboard",             "dashboard"),
    ("📷 Scan / Upload",         "scan_upload"),
    ("📈 Crop Yield Prediction", "crop_yield"),
    ("📚 Disease Library",       "disease_library"),
    ("💡 Tips & Best Practices", "tips"),
    ("❓ FAQ / Help",            "faq"),
]

with st.sidebar:
    st.markdown("<h2 style='text-align:center;margin-bottom:1.5rem;'>🌿 AgriVision</h2>", unsafe_allow_html=True)
    for label, key in NAV:
        if st.session_state.page == key:
            st.markdown(f"<div class='active-nav'>{label}</div>", unsafe_allow_html=True)
        else:
            if st.button(label, key=f"nav_{key}", use_container_width=True):
                go(key)
    st.divider()
    st.caption("© 2024 AgriVision · All rights reserved")

# ══════════════════════════════════════════════════════════════ ROUTE
{
    "dashboard":       page_dashboard,
    "scan_upload":     page_scan_upload,
    "crop_yield":      page_crop_yield,
    "disease_library": page_disease_library,
    "tips":            page_tips,
    "faq":             page_faq,
}.get(st.session_state.page, page_dashboard)()
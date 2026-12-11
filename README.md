# 🌿 AgriVision — Crop Disease Prediction App

**AgriVision** is an AI-powered plant health diagnostic web application built with **Streamlit** and **TensorFlow/Keras**. It enables farmers, agronomists, and agricultural researchers to upload leaf photographs for instant classification across **38 plant disease and healthy classes** spanning **14 crop species**, view confidence scores and top-5 predictions, browse a searchable disease reference library, estimate yield losses from disease severity, and review preventive crop management practices.

---

## 📋 Overview

### What It Does
AgriVision combines a transfer-learned **MobileNetV2** deep learning image classifier (trained on the **PlantVillage** dataset) with an interactive multi-view Streamlit dashboard. Users upload a leaf image (`JPG`, `JPEG`, `PNG`, or `WEBP`) and receive an immediate diagnosis, confidence visualization, top-5 class probabilities, and structured disease information.

### Who It Is For
- **Farmers & Growers:** Quick, accessible screening of crop leaf symptoms directly from smartphone or field photos.
- **Agronomists & Extension Officers:** Rapid triage support, top-5 differential predictions, and disease reference lookup.
- **Students & Agricultural AI Researchers:** An end-to-end reference implementation covering PlantVillage model training (`Model.ipynb`), Keras 3 model weight migration (`convert_model.py`), and Streamlit deployment (`streamlit_app.py`).

### Problem It Solves
Manual identification of foliar plant diseases is slow, error-prone, and often requires specialized laboratory or expert inspection—delaying intervention until significant crop loss has occurred. AgriVision provides instant, in-memory, browser-based leaf disease screening alongside practical yield-impact estimation and preventive guidance.

---

## ✨ Features

- **📷 Instant Leaf Disease Diagnosis (`Scan / Upload`)**
  - Supports `jpg`, `jpeg`, `png`, and `webp` leaf uploads processed strictly in memory (no images are stored on disk).
  - Preprocesses images to `224 × 224` RGB (`Image.LANCZOS` resampling and `[0, 1]` normalization) and runs cached model inference.
  - Displays the primary diagnosis card, visual confidence bar, healthy-leaf status indicator, and a **Top-5 Predictions** probability table.
- **📊 Overview Dashboard (`Dashboard`)**
  - Summarizes application capabilities, quick-launch navigation to scanning, and key model specifications (`38` classes, `224 × 224 px` RGB input, transfer learning).
- **📚 Searchable Disease Library (`Disease Library`)**
  - Lists all **38 PlantVillage classes** loaded dynamically from `class_indices.json` and `disease_info.json`.
  - Includes real-time keyword filtering (e.g., `tomato`, `blight`, `rust`) with expandable entries.
- **📈 Crop Yield Loss Estimator (`Crop Yield Prediction`)**
  - Interactive calculator to estimate projected yield and potential crop loss (`kg`) based on crop type (`Tomato`, `Potato`, `Corn`, `Apple`, `Grape`, `Other`), field area (acres), disease severity (`0–100%`), and baseline healthy yield (`kg/acre`).
- **💡 Tips & Best Practices (`Tips & Best Practices`)**
  - Actionable agronomic guidance covering growing conditions, early scouting, fungicide/pesticide rotation, resistant cultivars, sanitation, crop rotation, and biological controls.
- **❓ Interactive Help & FAQ (`FAQ / Help`)**
  - Photo capture guidelines, supported crop/disease coverage, low-confidence troubleshooting, privacy details, and model conversion troubleshooting.
- **🔄 Legacy H5-to-Keras 3 Model Converter (`convert_model.py`)**
  - Rebuilds the exact `MobileNetV2 → GlobalAveragePooling2D → Dense(128) → Dense(38)` architecture, loads weights from legacy `best_model_leaf.h5` (with `by_name` and direct `h5py` fallback injection), verifies non-zero Dense weights, and exports `best_model_leaf.keras` for **TensorFlow 2.21 / Keras 3.x** compatibility.

---

## 🛠️ Tech Stack

### Application & Model Conversion (Verified from Source Imports)
| Technology | Role in Project |
|---|---|
| **Python 3.13** (`3.13.2` in project `venv`) | Core runtime language |
| **Streamlit** (`1.56.0`) | Interactive web UI, custom CSS theming, multipage session routing, resource/data caching |
| **TensorFlow** (`2.21.0`) & **Keras** (`3.13.2`) | Deep learning model loading, `MobileNetV2` architecture reconstruction, and inference |
| **NumPy** (`2.4.4`) | Image tensor conversion, normalization, batch dimension expansion, `argmax` / `argsort` |
| **Pillow (`PIL`)** (`12.2.0`) | Image decoding, RGB conversion, and `LANCZOS` resizing *(OpenCV is not used)* |
| **h5py** (`3.14.0`) | Direct HDF5 weight inspection and fallback tensor extraction in `convert_model.py` |

### Model Training & Evaluation (`Model development/Model.ipynb`)
| Technology | Role in Notebook |
|---|---|
| **TensorFlow Datasets (`tensorflow_datasets`)** | Loading the `plant_village` dataset (`80%` train / `20%` validation split) |
| **Matplotlib** & **Seaborn** | Training/validation accuracy & loss curves and confusion matrix heatmap |
| **scikit-learn (`sklearn.metrics`)** | Classification report (precision, recall, F1-score) and confusion matrix |
| **Google Colab (`google.colab`)** | Exporting trained `best_model_leaf.h5` and `class_indices.json` artifacts |

> **Note:** `pandas` (`3.0.2`) is present in the project virtual environment as part of Streamlit's ecosystem, though it is not directly imported in the application source files.

---

## 📁 Project Structure

```text
Crop-Disease-Prediction-AgriVision-app/
├── Model development/
│   ├── Model.ipynb               # PlantVillage training, evaluation & confusion matrix notebook
│   └── Readme.md                 # Placeholder notebook readme
├── pages/                        # Legacy/modular page prototypes (unused by root streamlit_app.py)
│   ├── best_model_leaf.h5        # Copy of legacy HDF5 model weights
│   ├── crop_yield_prediction.py  # Early placeholder yield page
│   ├── dashboard.py              # Prototype dashboard with mock rainfall & detection stats
│   ├── disease_info.json         # Copy of disease description & cure mappings
│   ├── disease_library.py        # Prototype 5-disease visual card library
│   ├── faq_help.py               # Prototype FAQ page
│   ├── scan_upload.py            # Prototype leaf upload & prediction module
│   └── tips_best_practices.py    # Prototype tips & embedded YouTube videos page
├── utils/
│   ├── __init__.py
│   └── helpers.py                # Shared CSS theme, session page setter & mock stats for pages/
├── best_model_leaf.h5            # Legacy Keras HDF5 trained model (~11.4 MB)
├── best_model_leaf.keras         # Converted Keras 3 native model (~10.3 MB)
├── class_indices.json            # Index-to-label map for all 38 PlantVillage classes
├── convert_model.py              # Converts legacy .h5 weights into Keras 3 .keras format
├── disease_info.json             # Descriptions and cures for 38 plant disease/healthy classes
└── streamlit_app.py              # Primary self-contained Streamlit application entry point
```

> **Architecture Note:** `streamlit_app.py` is the active, self-contained entry point updated for Python 3.13, Streamlit 1.56, and TensorFlow 2.21 / Keras 3.x. The `pages/` and `utils/` directories preserve an earlier modular prototype structure and are not imported by `streamlit_app.py`.

---

## 🧠 Machine Learning Model & Dataset

### Architecture
The classifier defined in `Model development/Model.ipynb` and reconstructed in `convert_model.py` uses **MobileNetV2** transfer learning:

```text
Input (224 × 224 × 3 RGB, normalized to [0, 1])
  └── MobileNetV2 (alpha=1.0, ImageNet weights, include_top=False, trainable=False)
        └── GlobalAveragePooling2D()
              └── Dense(128, activation="relu")
                    └── [Dropout(0.3) during training]
                          └── Dense(38, activation="softmax")
```

- **Total Parameters:** `2,764,596` (confirmed in `convert_model.py`)
- **Dataset:** `plant_village` (`tensorflow_datasets`) split `80%` training (`1,358` batches × `32`) / `20%` validation (`340` batches, `10,861` images)
- **Training Configuration:** `Adam` optimizer, `sparse_categorical_crossentropy` loss, `10` epochs, batch size `32`

### Recorded Validation Performance (`Model development/Model.ipynb`)
- **Final Training Accuracy (Epoch 10):** `96.35%` (loss: `0.1044`)
- **Final Validation Accuracy (Epoch 10):** `95.83%` (`val_loss`: `0.1323`)
- **Validation Evaluation (`model.evaluate`):** `95.72%` accuracy (`0.1399` loss)
- **Classification Report (`10,861` validation samples):** `96%` overall accuracy, `0.94` macro-average F1, `0.96` weighted-average F1

### Supported Crops & Classes (38 Classes across 14 Crops)
Defined in [`class_indices.json`](class_indices.json):

| Crop | Detectable Classes |
|---|---|
| **Apple** (4) | Apple Scab, Black Rot, Cedar Apple Rust, Healthy |
| **Blueberry** (1) | Healthy |
| **Cherry** (2) | Powdery Mildew, Healthy |
| **Corn** (4) | Cercospora Leaf Spot / Gray Leaf Spot, Common Rust, Northern Leaf Blight, Healthy |
| **Grape** (4) | Black Rot, Esca (Black Measles), Leaf Blight (Isariopsis Leaf Spot), Healthy |
| **Orange** (1) | Huanglongbing (Citrus Greening) |
| **Peach** (2) | Bacterial Spot, Healthy |
| **Bell Pepper** (2) | Bacterial Spot, Healthy |
| **Potato** (3) | Early Blight, Late Blight, Healthy |
| **Raspberry** (1) | Healthy |
| **Soybean** (1) | Healthy |
| **Squash** (1) | Powdery Mildew |
| **Strawberry** (2) | Leaf Scorch, Healthy |
| **Tomato** (10) | Bacterial Spot, Early Blight, Late Blight, Leaf Mold, Septoria Leaf Spot, Spider Mites (Two-Spotted Spider Mite), Target Spot, Tomato Mosaic Virus, Tomato Yellow Leaf Curl Virus, Healthy |

---

## 🔄 Architecture, Data Flow & Workflows

### System Data Flow

```mermaid
flowchart LR
    A[PlantVillage Dataset<br/>TFDS 80/20 Split] --> B[Model.ipynb<br/>MobileNetV2 Training]
    B --> C[best_model_leaf.h5<br/>+ class_indices.json]
    C --> D[convert_model.py<br/>Keras 3 Conversion]
    D --> E[best_model_leaf.keras]
    F[User Leaf Upload<br/>JPG/PNG/WEBP] --> G[PIL Resize 224x224<br/>+ Normalize 0..1]
    E --> H[streamlit_app.py<br/>Cached Model Inference]
    G --> H
    I[class_indices.json<br/>+ disease_info.json] --> H
    H --> J[Diagnosis Card,<br/>Confidence & Top-5 Table]
```

### Application Workflow (`streamlit_app.py`)
1. **Initialization & Caching:** Configures wide layout and custom forest-green sidebar CSS; initializes `st.session_state.page` to `"dashboard"`.
2. **Model Loading (`@st.cache_resource`):** Attempts to load `best_model_leaf.keras` first and falls back to `best_model_leaf.h5` (`compile=False`) via `tf.keras.models.load_model` or `keras.saving.load_model`. If neither succeeds, renders step-by-step instructions to run `convert_model.py`.
3. **Metadata Loading (`@st.cache_data`):** Loads `class_indices.json` (normalizing integer-to-label lookup) and `disease_info.json`.
4. **Preprocessing & Inference:** Converts uploaded image to `RGB`, resizes to `(224, 224)` with `Image.LANCZOS`, scales pixels to `float32 / 255.0`, adds batch dimension `(1, 224, 224, 3)`, and predicts 38-class softmax probabilities.
5. **Routing:** Dispatches the selected sidebar route (`dashboard`, `scan_upload`, `crop_yield`, `disease_library`, `tips`, `faq`) to its corresponding page handler.

### User Workflow
1. Launch AgriVision and start on the **Dashboard** overview.
2. Navigate to **📷 Scan / Upload** via the sidebar or dashboard CTA button.
3. Upload a well-lit, focused photo of a single leaf.
4. Review the predicted crop/disease label, confidence bar, disease details (if available), and **Top-5 Predictions** breakdown.
5. Optionally explore **📚 Disease Library** to search conditions, **📈 Crop Yield Prediction** to estimate yield impact from disease severity (`loss = baseline * area * (severity / 100 * 0.8)`), or **💡 Tips & Best Practices** for prevention strategies.

---

## ⚙️ Setup & Installation

### Prerequisites
- **Python 3.10 – 3.13** (verified on **Python 3.13.2**)
- `pip` package manager

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd Crop-Disease-Prediction-AgriVision-app
```

### 2. Create and Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
*(This repository does not include a `requirements.txt` file; install the verified runtime packages directly.)*

**For running the Streamlit application & model converter:**
```bash
pip install streamlit tensorflow keras numpy pillow h5py
```

**Optional — for running `Model development/Model.ipynb`:**
```bash
pip install tensorflow-datasets matplotlib scikit-learn seaborn
```

### 4. (Optional) Convert Legacy `.h5` Weights to `.keras`
`best_model_leaf.keras` is already included in the repository root. If you retrain or replace `best_model_leaf.h5` with an older Keras HDF5 file and encounter Keras 3 loading issues, regenerate the native `.keras` file:
```bash
python convert_model.py
```

### 5. Run the Application
```bash
streamlit run streamlit_app.py
```
Open the local URL displayed in your terminal (typically `http://localhost:8501`).

---

## 📝 Known Notes & Caveats

- **Dashboard Metric Label:** The `page_dashboard()` metric card in `streamlit_app.py` currently displays `"EfficientNetB0"` as a UI label, whereas the trained weights (`best_model_leaf.h5` / `best_model_leaf.keras`), `Model.ipynb`, and `convert_model.py` all use **MobileNetV2**.
- **Yield Calculation:** The **Crop Yield Prediction** page uses a simplified deterministic severity heuristic (`loss = baseline * area * (severity / 100 * 0.8)`), not a trained regression model.
- **Disease Metadata Keys:** In `disease_info.json`, entries store `"description"` and `"cure"` fields (and a few TFDS class keys such as `Cherry_(including_sour)___Powdery_mildew` or `Corn_(maize)___Common_rust_` differ slightly from `class_indices.json` keys like `Cherry___Powdery_mildew` and `Corn___Common_rust`). `streamlit_app.py` looks up `"description"`, `"cause"`, `"symptoms"`, `"treatment"`, `"prevention"`, and `"severity"`, falling back gracefully when fields are absent.
- **Privacy:** Uploaded leaf images are processed purely in memory during the Streamlit session and are not saved to disk.

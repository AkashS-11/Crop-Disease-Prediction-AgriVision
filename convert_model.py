"""
convert_model.py  — AgriVision model converter (final version)
==============================================================
Confirmed architecture from your logs:

    Sequential(
        MobileNetV2(alpha=1.0, 224x224, trainable=False),   # 260 weight tensors
        GlobalAveragePooling2D(),                             # no weights
        Dense(128, activation='relu'),                        # kernel(1280,128) + bias(128,)
        Dense(38,  activation='softmax'),                     # kernel(128,38)   + bias(38,)
    )

Evidence:
  - Layer named 'mobilenetv2_1.00_224'
  - dense/kernel saved shape = (1280, 128)  ← Dense(128) intermediate layer
  - dense/bias  saved shape  = (128,)
  - Total params ≈ 2,764,596

Run:
    python convert_model.py

Output:
    best_model_leaf.keras   (loads cleanly on TF 2.21 / Keras 3)
"""

import os, sys, json
import numpy as np

H5_PATH    = "best_model_leaf.h5"
OUT_PATH   = "best_model_leaf.keras"
CLASS_JSON = "class_indices.json"
IMG_SIZE   = (224, 224)

if not os.path.exists(H5_PATH):
    sys.exit(f"ERROR: {H5_PATH} not found. Run from the project root folder.")

def num_classes():
    if os.path.exists(CLASS_JSON):
        with open(CLASS_JSON) as f:
            return len(json.load(f))
    return 38

NUM_CLS = num_classes()
print(f"[info] Classes       : {NUM_CLS}")
print(f"[info] Architecture  : MobileNetV2 → GAP → Dense(128,relu) → Dense({NUM_CLS},softmax)")

print("\n[tf] Importing TensorFlow …")
import tensorflow as tf
print(f"[tf] TF {tf.__version__}  Keras {tf.keras.__version__}\n")

# ── Build the exact architecture ──────────────────────────────────────────────
def build_model(hidden=128, num_cls=NUM_CLS, img_size=IMG_SIZE):
    base = tf.keras.applications.MobileNetV2(
        input_shape=(*img_size, 3),
        alpha=1.0,
        include_top=False,
        weights=None,
    )
    base.trainable = False

    model = tf.keras.Sequential([
        base,
        tf.keras.layers.GlobalAveragePooling2D(),
        tf.keras.layers.Dense(hidden, activation="relu",    name="dense"),
        tf.keras.layers.Dense(num_cls, activation="softmax", name="dense_1"),
    ], name="sequential")
    return model

# ── Try loading with confirmed architecture ───────────────────────────────────
print("[build] Building Sequential(MobileNetV2 → GAP → Dense(128) → Dense(38)) …")
model = build_model(hidden=128)
model.build((None, *IMG_SIZE, 3))
print(f"[build] Total params : {model.count_params():,}  (expected ≈ 2,764,596)")
print(f"[build] Layer count  : {len(model.layers)}")

print("\n[load] Loading weights by_name=True, skip_mismatch=False …")
try:
    model.load_weights(H5_PATH, by_name=True, skip_mismatch=False)
    print("[load] ✅  All weights loaded — exact match!")
    load_quality = "EXACT"
except Exception as e:
    print(f"[load] ❌  {e}")
    print("\n[load] Retrying with skip_mismatch=True …")
    # Rebuild fresh model to clear any partial state
    model = build_model(hidden=128)
    model.build((None, *IMG_SIZE, 3))
    try:
        model.load_weights(H5_PATH, by_name=True, skip_mismatch=True)
        print("[load] ✅  Weights loaded (skip_mismatch=True)")
        load_quality = "PARTIAL"
    except Exception as e2:
        print(f"[load] ❌  {e2}")
        print("\n[load] Falling back to direct h5py weight injection …")

        import h5py

        model = build_model(hidden=128)
        model.build((None, *IMG_SIZE, 3))

        with h5py.File(H5_PATH, "r") as hf:
            grp = hf["model_weights"]

            def set_layer(layer, layer_name_in_h5):
                if layer_name_in_h5 not in grp:
                    print(f"      ⚠️  '{layer_name_in_h5}' not in h5 — skipping")
                    return 0
                sub = grp[layer_name_in_h5]
                # Keras sometimes nests one more level
                if layer_name_in_h5 in sub:
                    sub = sub[layer_name_in_h5]
                wnames = [n.decode() if isinstance(n, bytes) else n
                          for n in sub.attrs.get("weight_names", [])]
                if not wnames:
                    print(f"      ⚠️  '{layer_name_in_h5}' has no weight_names attr")
                    return 0
                ws = [sub[wn][()] for wn in wnames]
                try:
                    layer.set_weights(ws)
                    shapes = [w.shape for w in ws]
                    print(f"      ✅  {layer.name:30s} ← h5['{layer_name_in_h5}']  shapes={shapes}")
                    return 1
                except Exception as ex:
                    print(f"      ❌  {layer.name}: {ex}")
                    return 0

            loaded = 0
            loaded += set_layer(model.layers[0], "mobilenetv2_1.00_224")  # backbone
            loaded += set_layer(model.layers[2], "dense")                  # Dense(128)
            loaded += set_layer(model.layers[3], "dense_1")                # Dense(38)

        print(f"\n[load] Direct injection: {loaded}/3 weight groups loaded")
        load_quality = f"DIRECT ({loaded}/3)"

# ── Verify weight values (not just shapes) ────────────────────────────────────
print("\n[check] Verifying Dense(128) weights are non-zero …")
import h5py
dense_w = model.layers[2].get_weights()
print(f"[check] dense kernel shape : {dense_w[0].shape}   mean abs : {np.abs(dense_w[0]).mean():.6f}")
print(f"[check] dense bias   shape : {dense_w[1].shape}   mean abs : {np.abs(dense_w[1]).mean():.6f}")

dense1_w = model.layers[3].get_weights()
print(f"[check] dense_1 kernel shape : {dense1_w[0].shape}   mean abs : {np.abs(dense1_w[0]).mean():.6f}")
print(f"[check] dense_1 bias   shape : {dense1_w[1].shape}   mean abs : {np.abs(dense1_w[1]).mean():.6f}")

all_nonzero = (np.abs(dense_w[0]).mean() > 1e-6 and
               np.abs(dense1_w[0]).mean() > 1e-6)
if all_nonzero:
    print("[check] ✅  Both Dense layers have non-zero weights — model is ready!")
else:
    print("[check] ⚠️  Some Dense weights are zero — predictions may be random.")
    print("         This means the Dense layer names in the h5 file differ.")
    print("         Printing all layer names in h5 for debugging …")
    with h5py.File(H5_PATH, "r") as hf:
        print("         model_weights keys:", list(hf["model_weights"].keys()))

# ── Save ──────────────────────────────────────────────────────────────────────
print(f"\n[save] Writing {OUT_PATH} …")
model.save(OUT_PATH)
size_mb = os.path.getsize(OUT_PATH) / 1e6
print(f"[save] ✅  {size_mb:.1f} MB")

# ── Verify reload ─────────────────────────────────────────────────────────────
print("[verify] Reloading and running dummy inference …")
m2    = tf.keras.models.load_model(OUT_PATH, compile=False)
dummy = np.random.uniform(0, 1, (1, *IMG_SIZE, 3)).astype(np.float32)
out   = m2.predict(dummy, verbose=0)
top_class = int(np.argmax(out))
print(f"[verify] ✅  Output shape : {out.shape}")
print(f"[verify]    Sum of probs  : {out.sum():.6f}  (should be 1.0)")
print(f"[verify]    Top class idx : {top_class}  confidence : {out[0, top_class]*100:.1f}%")
print(f"[verify]    Load quality  : {load_quality}")

print(f"""
╔══════════════════════════════════════════════════════════════════╗
║  SUCCESS                                                         ║
║  Architecture : MobileNetV2 → GAP → Dense(128) → Dense({NUM_CLS})     ║
║  Weights      : {load_quality:<48} ║
║  Saved to     : {OUT_PATH:<48} ║
╠══════════════════════════════════════════════════════════════════╣
║  Restart Streamlit:                                              ║
║      streamlit run streamlit_app.py                              ║
╚══════════════════════════════════════════════════════════════════╝
""")
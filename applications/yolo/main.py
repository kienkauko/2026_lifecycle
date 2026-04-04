import os
import time
import cv2
import numpy as np
from PIL import Image
from flask import Flask, jsonify, request
from torch import hub

app = Flask(__name__)
# --- Global Model State ---
model = None

VALID_SIZES = {"n", "m", "l", "x"}

@app.route("/init-model/<size>", methods=["GET", "POST"])
def load_model(size):
    global model
    if size not in VALID_SIZES:
        return jsonify({"success": False, "error": f"Invalid size '{size}'. Use one of: n, m, l, x"}), 400
    weights = f"yolov5{size}.pt"
    print(f"Loading '{weights}' from local files...")
    model = hub.load(
        'ultralytics/yolov5',
        'custom',
        path=weights,
        source='local'
    )
    model.to('cpu')
    print("Model loaded successfully.")
    return jsonify({"success": True, "model": weights}), 200

@app.route("/model-info", methods=["GET", "POST"])
def get_model_info():
    if model is None:
        return jsonify({"success": False}), 200
    return jsonify({"success": True}), 200

@app.route("/detect", methods=["POST"])
def handle_image_upload():
    if 'image' not in request.files:
        return jsonify({"success": False, "error": "No 'image' file part"}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({"success": False, "error": "No selected file"}), 400

    try:
        start_time = time.monotonic()

        img_pil = Image.open(file.stream)
        frame = np.array(img_pil)

        if len(frame.shape) == 3 and frame.shape[2] == 3:
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        elif len(frame.shape) == 3 and frame.shape[2] == 4:
            frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)

        results = model(frame)
        end_time = time.monotonic()
        processing_time_s = round((end_time - start_time), 2)
        return jsonify({
            "success": True,
            "processing_time_s": processing_time_s,
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/terminate", methods=["GET", "POST"])
def terminate():
    os._exit(0)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))

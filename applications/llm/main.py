from flask import Flask, jsonify, request
from llama_cpp import Llama
import time
import os
import threading  # Add this line

# --- ANSI Color Codes ---
class TextColor:
    RESET = '\033[0m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    RED = '\033[91m'

def colored_print(text: str, color_code: str):
    print(f"{color_code}{text}{TextColor.RESET}")

app = Flask(__name__)

# --- Configuration & Global Variables ---
LLAMA_MODEL_PATH = "gemma-2-2b-it-Q8_0.gguf"
IMAGE_OUTPUT_FOLDER = "generated_images"

text2text_model = None
text2image_pipe = None
loading_times = {"text2text": 0.0, "text2image": 0.0}

if not os.path.exists(IMAGE_OUTPUT_FOLDER):
    os.makedirs(IMAGE_OUTPUT_FOLDER)

@app.route("/init-model", methods=["GET"])
def initialize_models():
    global text2text_model, text2image_pipe, loading_times

    # Initialize LLM
    start = time.perf_counter()
    try:
        text2text_model = Llama(model_path=LLAMA_MODEL_PATH, n_ctx=2048, n_gpu_layers=0, verbose=False)
        loading_times["text2text"] = round(time.perf_counter() - start, 2)
        colored_print(f"Llama loaded: {loading_times['text2text']}s", TextColor.GREEN)
        return jsonify({
        "status": "ready" if text2text_model else "partial_failure",
        "loading_times_seconds": loading_times,
    })
    except Exception as e:
        colored_print(f"LLM Error: {e}", TextColor.RED)
        return jsonify({"error": str(e)}), 500


@app.route("/loading-stats", methods=["GET"])
def get_loading_stats():
    """Returns the time taken to initialize models on startup."""
    return jsonify({
        "status": "ready" if text2text_model else "partial_failure",
        "loading_times_seconds": loading_times,
    })

# ---- Reintialize the model with different value of allocated GPU resource ---- #
@app.route("/reinit-model", methods=["GET"])
def reinitialize_models():
    global text2text_model
    num_layer = request.args.get("layer", default=-1, type=int)

    try:
        text2text_model = Llama(model_path=LLAMA_MODEL_PATH, n_ctx=2048, n_gpu_layers=num_layer, verbose=False)
        colored_print(f"Llama reloaded with {num_layer} GPU layers", TextColor.GREEN)
        return jsonify({"message": f"GPU layer has been changed to {num_layer}"})
    except Exception as e:
        colored_print(f"LLM Error: {e}", TextColor.RED)
        return jsonify({"error": str(e)}), 500


# --- Text-to-Text Endpoint ---
@app.route("/text2text", methods=["GET"])
def query():
    prompt = request.args.get("prompt", "")

    max_tokens = request.args.get("max_tokens", request.args.get("token", 200, type=int), type=int)

    if not text2text_model or not prompt:
        return jsonify({"error": "Model not ready or prompt missing"}), 400

    start_time = time.perf_counter()
    try:
        # Inference
        out = text2text_model(prompt, max_tokens=max_tokens, stream=False)
        end_time = time.perf_counter()

        # Calculate Metrics
        duration = end_time - start_time
        tokens_generated = out["usage"]["completion_tokens"]
        # TPS = Tokens Per Second
        tps = round(tokens_generated / duration, 2) if duration > 0 else 0

        return jsonify({
            "reply": out["choices"][0]["text"].strip(),
            "performance": {
                "processing_time_second": round(duration, 3),
                "tokens_per_second": tps,
                "input_tokens": out["usage"]["prompt_tokens"],
                "output_tokens": out["usage"]["completion_tokens"],
                "total_tokens": out["usage"]["total_tokens"]
            }
        })
    except Exception as e:
        import traceback
        colored_print(f"Text2Text Error: {traceback.format_exc()}", TextColor.RED)
        return jsonify({"error": str(e)}), 500

# --- Text=to-text returns immediately ---
# --- Text-to-text returns immediately ---
@app.route("/text2text/active", methods=["GET"])
def query_active():  # Renamed to avoid duplicate function name
    prompt = request.args.get("prompt", "")
    max_tokens = request.args.get("max_tokens", 300, type=int)
    
    if not text2text_model or not prompt:
        return jsonify({"error": "Model not ready or prompt missing"}), 400

    def run_inference():
        try:
            out = text2text_model(prompt, max_tokens=max_tokens, stream=False)
            colored_print(f"Background inference complete: {out['usage']['completion_tokens']} tokens", TextColor.CYAN)
        except Exception as e:
            colored_print(f"Background inference error: {e}", TextColor.RED)

    # Start inference in background thread
    thread = threading.Thread(target=run_inference)
    thread.start()

    return jsonify({
        "status": "accepted",
        "message": "Inference started in background"
    }), 202  # 202 Accepted is the proper status code



if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8000)

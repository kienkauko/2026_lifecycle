# LLM Application

A Flask-based LLM inference server designed for serverless lifecycle measurement. On startup, only basic libraries are loaded — the model is initialized on demand via endpoints, enabling explicit control over state transitions (Warm CPU -> Warm Model -> Active).

**Docker image:** `kienkauko/llm_app:v2`
**Source:** [kenphunggg/sample_app/measure_llm](https://github.com/kenphunggg/sample_app/tree/main/measure_llm) — `main.py` has been modified to add extra endpoints.

## Endpoints

### `GET /init-model`
Initializes the LLM model. Transitions the container from **Warm CPU** to **Warm Model**.

```bash
curl -X GET http://<host>/init-model
```

### `GET /loading-stats`
Returns whether the model has been initialized and its loading time.

```bash
curl -X GET http://<host>/loading-stats
```

### `GET /reinit-model`
Reinitializes the model with a specified number of GPU layers. By default, GPU is disabled (`layer=0`). Set `layer=-1` to use the entire GPU.

```bash
curl -G http://<host>/reinit-model --data-urlencode "layer=X"
```

### `GET /text2text`
Runs inference on a prompt. **Blocks until completion** — use this to measure the Active state duration.

```bash
curl -G http://<host>/text2text \
  --data-urlencode "prompt=X" \
  --data-urlencode "max_tokens=Y"
```

> Set `max_tokens` to a high value to extend the Active state window and capture more resource samples.

### `GET /text2text/active`
Runs inference in a **background thread** and returns `202 Accepted` immediately.

```bash
curl -G http://<host>/text2text/active \
  --data-urlencode "prompt=X" \
  --data-urlencode "max_tokens=Y"
```

## Important Notes

1. **Model file not included.** The LLM model (`gemma-2-2b-it-Q8_0.gguf`) is too large for the repository. Download it and place it in the same folder as `main.py` following the instructions in the source repo above.

2. **GPU requirement.** The current `main.py` and `Dockerfile` require a machine with GPU. A CPU-only image (`kienkauko/llm_app:v1`) is available, but its bundled `main.py` is outdated. To use the latest version on a CPU machine, inject the current `main.py` into the `v1` image and repackage with Docker.

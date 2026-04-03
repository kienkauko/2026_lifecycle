import os
import sys
import time
import csv
import json
import random
import subprocess
import multiprocessing
from datetime import datetime

# Allow imports from parent directory (controller/)
# sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import variables as var
from functions import get_pod_counts


# =============================================================================
# RESOURCE WORKER (reused from controller/main.py)
# =============================================================================

def _resource_worker(stop_event, interval, output_path):
    import psutil

    rows = []
    psutil.cpu_percent(interval=None)

    while not stop_event.is_set():
        ts = time.time()
        cpu = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory()

        rows.append({
            "time": ts,
            "cpu": cpu,
            "ram_pct": mem.percent,
            "ram_mb": round(mem.used / (1024 * 1024), 2)
                    })
        stop_event.wait(interval)

    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["time", "cpu", "ram_pct", "ram_mb"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"[resource] Saved {len(rows)} rows -> {output_path}")


def start_resource_collection(output_path):
    stop_event = multiprocessing.Event()
    proc = multiprocessing.Process(
        target=_resource_worker,
        args=(stop_event, var.RESOURCE_INTERVAL, output_path),
    )
    proc.start()
    print(f"[resource] Collection started (interval={var.RESOURCE_INTERVAL}s)")
    return proc, stop_event


def stop_resource_collection(proc, stop_event):
    stop_event.set()
    proc.join()
    if proc.is_alive():
        proc.terminate()
    print("[resource] Collection stopped.")


# =============================================================================
# REQUEST HELPERS
# =============================================================================

def send_simple_request(url):
    """Send a simple GET/POST request (no image). Returns (load_time, response_text)."""
    try:
        t0 = time.time()
        result = subprocess.run(
            ["curl", "-s", "--fail", "-X", "POST", url],
            capture_output=True, text=True, timeout=200,
        )
        load_time = round(time.time() - t0, 6)
        print(f"  [request] Response: {result.stdout[:500]}")
        return load_time, result.stdout
    except Exception as e:
        load_time = round(time.time() - t0, 6)
        print(f"  [request] Error: {e}")
        return load_time, str(e)


def send_image_request(url, image_dir):
    """Send a POST request with a random image. Returns (load_time, response_text)."""
    try:
        image = random.choice(os.listdir(image_dir))
        image_path = os.path.join(image_dir, image)
        t0 = time.time()
        result = subprocess.run(
            ["curl", "-s", "--fail", "-X", "POST",
             "-F", f"image=@{image_path}", url],
            capture_output=True, text=True, timeout=200,
        )
        load_time = round(time.time() - t0, 6)
        print(f"  [request] Response: {result.stdout[:500]}")
        return load_time, result.stdout
    except Exception as e:
        load_time = round(time.time() - t0, 6)
        print(f"  [request] Error: {e}")
        return load_time, str(e)


# =============================================================================
# CSV HELPERS
# =============================================================================

def write_timestamps_csv(filepath, timestamps, rep):
    """Append timestamp rows to CSV. Creates file with header if it doesn't exist."""
    file_exists = os.path.isfile(filepath)
    with open(filepath, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["state", "time", "rep"])
        if not file_exists:
            writer.writeheader()
        for state, ts in timestamps.items():
            writer.writerow({"state": state, "time": ts, "rep": rep})
    print(f"  [csv] Written rep {rep} timestamps -> {filepath}")


# =============================================================================
# MAIN LIFECYCLE MEASUREMENT
# =============================================================================

def run_lifecycle():
    now_str = datetime.now().strftime("%Y_%m_%d_%H%M")

    os.makedirs(var.DATA_DIR, exist_ok=True)
    os.makedirs(var.RESOURCE_DIR, exist_ok=True)

    resource_csv = os.path.join(var.RESOURCE_DIR, f"{now_str}_lifecycle_resource.csv")
    timedata_csv = os.path.join(var.DATA_DIR, f"{now_str}_timedata.csv")

    # ── Start resource collection ──
    print("\n[lifecycle] Starting resource collection...")
    resource_proc, resource_stop = start_resource_collection(resource_csv)

    # ======================================================================
    # PHASE 1: Null state -> Warm CPU (cold start)
    # ======================================================================
    print("\n========== PHASE 1: Null -> Warm CPU ==========")
    repetition = 0
    while repetition < var.REPETITIONS:
        rep = repetition + 1
        print(f"\n--- Phase 1 | Repetition {rep}/{var.REPETITIONS} ---")

        timestamps = {}

        # Null state collection
        print("Collecting Null state ...")
        timestamps["null_state_start"] = time.time()
        time.sleep(var.STATE_COLLECT_TIME)
        timestamps["null_state_end"] = time.time()

        # Warm disk -> Warm CPU: trigger cold start with simple request
        print("Triggering Warm Disk -> Warm CPU (sending simple request)...")
        timestamps["null_to_warm_cpu_start"] = time.time()
        load_time, response = send_simple_request(var.WARM_URL)
        timestamps["null_to_warm_cpu_end"] = time.time()
        print(f"  Load time: {load_time}s")

        # Write timestamps
        write_timestamps_csv(timedata_csv, timestamps, rep)

        time.sleep(5)
        repetition += 1

        # Check if there are no pods in the namespace; if none, skip waiting
        while True:
            counts = get_pod_counts(var.NAMESPACE)
            total = counts["running"] + counts["pending"] + counts["terminating"]
            print(f"  Pods in '{var.NAMESPACE}': running={counts['running']}, "
                f"pending={counts['pending']}, terminating={counts['terminating']}")
            if total == 0:
                print("  No pods found, proceeding to next repetition.")
                break
            else:
                print("  Pods still present, waiting for 5s before re-checking...")
                time.sleep(5)

    # ======================================================================
    # USER INPUT: Change config before Phase 2
    # ======================================================================
    print("\n========== CONFIG CHANGE ==========")
    while True:
        user_input = input("Change config now, input 1 for yes, ready: ")
        if user_input.strip() == "1":
            break

    # ======================================================================
    # PHASE 2: Warm CPU state -> Active (inference request)
    # ======================================================================
    print("\n========== PHASE 2: Warm CPU -> Active ==========")
    repetition = 0
    while repetition < var.REPETITIONS:
        rep = repetition + 1
        print(f"\n--- Phase 2 | Repetition {rep}/{var.REPETITIONS} ---")

        timestamps = {}

        # Warm CPU state collection
        print("Collecting Warm CPU state ...")
        timestamps["warm_cpu_state_start"] = time.time()
        time.sleep(var.STATE_COLLECT_TIME)
        timestamps["warm_cpu_state_end"] = time.time()

        # Active state: send inference request with random image
        print("Collecting Active state ...")
        timestamps["active_state_start"] = time.time()
        load_time, response = send_image_request(var.REQUEST_URL, var.IMAGE_DIR)
        timestamps["active_state_end"] = time.time()
        print(f"  Load time: {load_time}s")

        # Write timestamps (appends to the same CSV)
        write_timestamps_csv(timedata_csv, timestamps, rep)

        time.sleep(5)
        repetition += 1

    # ── Stop resource collection ──
    stop_resource_collection(resource_proc, resource_stop)

    print("\n=== Lifecycle measurement complete ===")
    print(f"  Timedata CSV : {timedata_csv}")
    print(f"  Resource CSV : {resource_csv}")


if __name__ == "__main__":
    run_lifecycle()

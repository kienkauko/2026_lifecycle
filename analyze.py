import csv
import numpy as np

# ── Configuration ──
DATETIME = "2026_04_01_1106"
EXCLUDE_NULL = True

RESOURCE_FILE = f"../data/lifecycle/resource/{DATETIME}_lifecycle_resource.csv"
TIMESTAMPS_FILE = f"../data/lifecycle/timestamps/{DATETIME}_timedata.csv"

# States we expect in order per repetition
STATES = ["null", "null_to_warm_cpu", "warm_cpu", "active"]

# Mapping: state name -> (start_key, end_key) in the timestamps CSV
STATE_KEYS = {
    "null":              ("null_state_start",       "null_state_end"),
    "null_to_warm_cpu":  ("null_to_warm_cpu_start", "null_to_warm_cpu_end"),
    "warm_cpu":          ("warm_cpu_state_start",   "warm_cpu_state_end"),
    "active":            ("active_state_start",     "active_state_end"),
}


def load_resource(path):
    """Load resource CSV into list of dicts with float values."""
    with open(path) as f:
        reader = csv.DictReader(f)
        rows = []
        for r in reader:
            rows.append({
                "time": float(r["time"]),
                "cpu": float(r["cpu"]),
                "ram_pct": float(r["ram_pct"]),
                "ram_mb": float(r["ram_mb"]),
            })
    return rows


def load_timestamps(path):
    """Load timestamps CSV and group by rep. Returns {rep: {state_key: time}}."""
    reps = {}
    with open(path) as f:
        reader = csv.DictReader(f)
        for r in reader:
            rep = int(r["rep"])
            reps.setdefault(rep, {})[r["state"]] = float(r["time"])
    return reps


def slice_resource(resource, t_start, t_end):
    """Return resource rows where time >= t_start and time <= t_end."""
    return [r for r in resource if t_start <= r["time"] <= t_end]


def avg_resource(rows):
    """Time-weighted average of cpu, ram_pct, ram_mb over a slice of resource rows."""
    if not rows:
        return {"cpu": float("nan"), "ram_pct": float("nan"), "ram_mb": float("nan")}
    if len(rows) == 1:
        return {"cpu": rows[0]["cpu"], "ram_pct": rows[0]["ram_pct"], "ram_mb": rows[0]["ram_mb"]}

    # Each sample's weight = duration until the next sample
    weights = []
    for i in range(len(rows) - 1):
        weights.append(rows[i + 1]["time"] - rows[i]["time"])
    # Last sample gets same weight as second-to-last
    weights.append(weights[-1])

    total_w = sum(weights)
    return {
        "cpu": sum(r["cpu"] * w for r, w in zip(rows, weights)) / total_w,
        "ram_pct": sum(r["ram_pct"] * w for r, w in zip(rows, weights)) / total_w,
        "ram_mb": sum(r["ram_mb"] * w for r, w in zip(rows, weights)) / total_w,
    }


def analyze(resource_path=RESOURCE_FILE, timestamps_path=TIMESTAMPS_FILE,
            exclude_null=EXCLUDE_NULL):
    resource = load_resource(resource_path)
    reps_ts = load_timestamps(timestamps_path)

    # Per-rep results: {state: [{cpu, ram_mb, duration}, ...]}
    per_rep = {s: [] for s in STATES}

    for rep in sorted(reps_ts):
        ts = reps_ts[rep]
        rep_data = {}

        for state in STATES:
            start_key, end_key = STATE_KEYS[state]
            if start_key not in ts or end_key not in ts:
                continue

            t_start = ts[start_key]
            t_end = ts[end_key]
            duration = t_end - t_start
            rows = slice_resource(resource, t_start, t_end)
            avg = avg_resource(rows)

            rep_data[state] = {
                "cpu": avg["cpu"],
                "ram_pct": avg["ram_pct"],
                "ram_mb": avg["ram_mb"],
                "duration": duration,
                "n_samples": len(rows),
            }

        # Subtract null baseline if requested
        if exclude_null and "null" in rep_data:
            null_cpu = rep_data["null"]["cpu"]
            null_ram_pct = rep_data["null"]["ram_pct"]
            null_ram_mb = rep_data["null"]["ram_mb"]

        for state in STATES:
            if state not in rep_data:
                continue
            entry = rep_data[state].copy()
            if exclude_null and "null" in rep_data and state != "null":
                entry["cpu"] -= null_cpu
                entry["ram_pct"] -= null_ram_pct
                entry["ram_mb"] -= null_ram_mb
            per_rep[state].append(entry)

    # Print and save results
    output_lines = []
    output_lines.append(f"Resource file : {resource_path}")
    output_lines.append(f"Timestamps    : {timestamps_path}")
    output_lines.append(f"Exclude null  : {exclude_null}")
    output_lines.append(f"Total reps    : {len(reps_ts)}")
    output_lines.append("")

    for state in STATES:
        entries = per_rep[state]
        if not entries:
            continue

        cpus = [e["cpu"] for e in entries]
        ram_pcts = [e["ram_pct"] for e in entries]
        ram_mbs = [e["ram_mb"] for e in entries]
        durs = [e["duration"] for e in entries]

        output_lines.append(f"── {state} ({len(entries)} reps) ──")
        output_lines.append(f"  CPU   (%):  mean={np.mean(cpus):.2f}  std={np.std(cpus):.2f}")
        output_lines.append(f"  RAM   (%):  mean={np.mean(ram_pcts):.2f}  std={np.std(ram_pcts):.2f}")
        output_lines.append(f"  RAM  (MB):  mean={np.mean(ram_mbs):.2f}  std={np.std(ram_mbs):.2f}")
        output_lines.append(f"  Duration :  mean={np.mean(durs):.2f}s  std={np.std(durs):.2f}s")
        output_lines.append("")
        
    output_str = "\n".join(output_lines)
    print(output_str)

    result_file = f"{DATETIME}_lifecycle_result.txt"
    with open(result_file, "w") as f:
        f.write(output_str + "\n")


if __name__ == "__main__":
    analyze()

from kubernetes import client, config


def get_pod_counts(namespace="default"):
    config.load_kube_config()
    v1 = client.CoreV1Api()
    pods = v1.list_namespaced_pod(namespace=namespace)

    counts = {"running": 0, "pending": 0, "terminating": 0}
    for pod in pods.items:
        if pod.metadata.deletion_timestamp is not None:
            counts["terminating"] += 1
        elif pod.status.phase == "Running":
            counts["running"] += 1
        elif pod.status.phase == "Pending":
            counts["pending"] += 1

    return counts


if __name__ == "__main__":
    counts = get_pod_counts()
    print(f"Namespace: default")
    print(f"  Running:      {counts['running']}")
    print(f"  Pending:      {counts['pending']}")
    print(f"  Terminating:  {counts['terminating']}")

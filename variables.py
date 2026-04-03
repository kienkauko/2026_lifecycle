REPETITIONS = 100
STATE_COLLECT_TIME = 30         # seconds to observe each state
RESOURCE_INTERVAL = 0.2           # resource sampling interval (seconds), I recommend 0.1

NAMESPACE = "default"

# Simple URL to triggers cold start
WARM_URL = "http://betalab.default/model-info"

# Full inference URL (with image)
REQUEST_URL = "http://betalab.default/detect"

# Directory containing images for inference requests
IMAGE_DIR = "../val2017"

# Activator metrics endpoint
# ACTIVATOR_URL = "http://activator-service.knative-serving:18888/api/serving-requests/ksvc/betalab"

# Output directories
DATA_DIR = "../data/lifecycle/timestamps"
RESOURCE_DIR = "../data/lifecycle/resource"

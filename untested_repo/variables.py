from lib2to3.pgen2.token import COLON, SLASH
import random
from datetime import datetime
import os
from kubernetes import client, config

MASTER_HOST = "localhost"
WORKER_IP = "172.16.42.14"
WORKER_PORT = "9101"
NAMESPACE = "serverless"


COLON = ":"
SLASH = "/"
TEST_MODE = False


HEAVY_DNS = "http://measure{}.serverless.svc.cluster.local"


# Measurement parameters
STATE_COLLECT_TIME = 30  # 60
CURL_COLLECT_TIME = 30
NULL_CALCULATION_TIME = 10
DETECTION_TIME = 60  # 200
LIVE_TIME = 100  # 240
IMAGE_QUALITY = "2K"
LLM_MAX_TOKENS = 1000

# DIRECTORIES
DEFAULT_DIRECTORY = os.getcwd()
DATA_DIRECTORY = DEFAULT_DIRECTORY + "/data/"
DEPLOYMENT_PATH = DEFAULT_DIRECTORY + "/deploy_{}_gpu.yaml"
TEMPLATE_PATH = DEFAULT_DIRECTORY + "/{}_template_gpu.yaml"
RESOURCE_FOLDER = DEFAULT_DIRECTORY + "/data/resource/"
RESOURCE_FILE_NAME = "{}_pod_{}_rep_{}_{}.csv"
TIMESTAMP_FOLDER = DEFAULT_DIRECTORY + "/data/timestamp/{}/time_{}_pod_{}_rep_{}_{}.csv"


# CMD

HEAVY_IMAGE_NAME_X86 = "docker.io/kiemtcb/detection-object:4.7x86@sha256:84605786a7c1e7726ba5d689355318d70da9dd2d7aaeb72a8dd9a2690290a2a2"  # SHA code is required

WEB_X86 = "docker.io/lazyken/measure-app:v2@sha256:b391d7ef71ec0812c05fd2d06973103ee95b30c842c4ce4d375f55b36ca19a4a"
LLM_X86 = "docker.io/kienkauko/llm_app:v2@sha256:d61827cbccac2cccd33fee7acf8b0779939f63f3afc3590abb480f3bc8cac709"
LLM_X86_GPU = "docker.io/kienkauko/llm_app:v2-gpu@sha256:b31690d2319227673d5e977307da3689b2433753df2b5ca5526150f262d9bdce"
YOLO_X86 = 'docker.io/lazyken/measure-yolo:v1@sha256:19c6b78bc821ce089b2e65d5718116d2010d84d11e86043eb2263557a13452c7'

IMAGE_NAME = LLM_X86

# System cmds


# CURL_ACTIVE = "curl " + HEAVY_DNS + "/api/stream/" + STREAMING_IP + ":" + STREAMING_PORT + "/" + str(DETECTION_TIME)
# CURL_ACTIVE_INST = "curl " + HEAVY_DNS + "/api/stream/" + STREAMING_IP + ":" + STREAMING_PORT + "/" + str(DETECTION_TIME)+"/0"
# CURL_ACTIVE_INST = "curl " + HEAVY_DNS + "/api/stream/active/" + STREAMING_IP + ":" + STREAMING_PORT + "/" + str(DETECTION_TIME)
# CURL_TRIGGER = "curl " + HEAVY_DNS + "/api/active"
# CURL_TRIGGER_TIME = "curl -w \"@curl-time.txt\"  " + HEAVY_DNS + "/api/active"
# CURL_RESPONSE_TIME = "curl -F upload=@{}.jpg -w \"@curl-time.txt\"  " + HEAVY_DNS + "/api/picture"
# CURL_FPS = "curl http://detection{}.serverless.svc.cluster.local/download -o file{}.log"

CURL_INIT_MODEL = "curl " + HEAVY_DNS + "/init-model"
# CURL_ACTIVE_WEB = "curl " + HEAVY_DNS + "/list-students?duration=" + str(DETECTION_TIME)
# CURL_ONE_TIME_WEB = "curl " + HEAVY_DNS + "/processing_time/{object_id}"

CURL_ONE_TIME_LLM_TEXT = 'curl --get "' + HEAVY_DNS + '/text2text" --data-urlencode "prompt={prompt}" --data-urlencode "max_tokens={token}"'# STATE
# CURL_ACTIVE_LLM_TEXT = 'curl --get "' + HEAVY_DNS + '/text2text/active" --data-urlencode "prompt={prompt}" --data-urlencode "token={token}"'  # STATE

WARM_DISK_STATE = "warm_disk_state"
WARM_CPU_STATE = "warm_cpu_state"
WARM_MODEL_STATE = "warm_model_state"
ACTIVE_STATE = "active_state"

# ACTION

WARM_DISK_TO_WARM_CPU_PROCESS = "warm_disk_to_warm_cpu_process"
WARM_CPU_TO_WARM_MODEL_PROCESS = "warm_cpu_to_warm_model_process"
WARM_MODEL_TO_ACTIVE_PROCESS = "warm_model_to_active_process"
ACTIVE_TO_WARM_MODEL_PROCESS = "active_to_warm_model_process"
WARM_MODEL_TO_WARM_CPU_PROCESS = "warm_model_to_warm_cpu_process"
WARM_CPU_TO_WARM_DISK_PROCESS = "warm_cpu_to_warm_disk_process"


# image_quality = {
#     "SD": "./image/SD.jpg",
#     "HD": "./image/HD.jpg",
#     "FHD": "./image/FHD.jpg",
#     "2K": "./image/2K.jpg",
#     "4K": "./image/4K.jpg"

# }

#######################################################
###### changable variables#############################
jobs_status = {
    # STATE
    WARM_DISK_STATE: True,
    WARM_CPU_STATE: True,
    WARM_MODEL_STATE: True,
    ACTIVE_STATE: True,
    # ACTION
    WARM_DISK_TO_WARM_CPU_PROCESS: True,
    WARM_CPU_TO_WARM_DISK_PROCESS: True,
    WARM_CPU_TO_WARM_MODEL_PROCESS: True,
    WARM_MODEL_TO_ACTIVE_PROCESS: True,
    ACTIVE_TO_WARM_MODEL_PROCESS: True,
    WARM_MODEL_TO_WARM_CPU_PROCESS: True,
}

config.load_kube_config()
ApiV1 = client.CoreV1Api()
AppV1 = client.AppsV1Api()

localdate = datetime.now()
generate_file_time = "{}{}{}_{}h{}".format(
    localdate.day, localdate.month, localdate.year, localdate.hour, localdate.minute)


def reload():
    global jobs_status, localdate, generate_file_time
    jobs_status[WARM_DISK_STATE] = True
    jobs_status[WARM_CPU_STATE] = True
    jobs_status[WARM_MODEL_STATE] = True
    jobs_status[ACTIVE_STATE] = True
   
    jobs_status[WARM_DISK_TO_WARM_CPU_PROCESS] = True
    jobs_status[WARM_CPU_TO_WARM_DISK_PROCESS] = True
    jobs_status[WARM_CPU_TO_WARM_MODEL_PROCESS] = True
    jobs_status[WARM_MODEL_TO_ACTIVE_PROCESS] = True
    jobs_status[ACTIVE_TO_WARM_MODEL_PROCESS] = True
    jobs_status[WARM_MODEL_TO_WARM_CPU_PROCESS] = True

    localdate = datetime.now()
    generate_file_time = "{}{}{}_{}h{}".format(
        localdate.day, localdate.month, localdate.year, localdate.hour, localdate.minute)


PROMPT_EXAMPLES = [
    "Write a long paragraph explaining machine learning.",
    "Write a super long professional email asking for a deadline extension.",
    "Explain in very detail why does my Python code give this error? IndexError: list index out of range",
    "Give me an entire bachelor thesis related to AI.",
    "Create a very detail 4-week study plan to learn SQL. What to do each day",
    "Write a super long answer for this interview question: ‘What are your strengths and weaknesses?’",
]


# PROMPT_EXAMPLES_EDGE = [
#     "Explain machine learning.",
#     "Write email ask for deadline extension.",
#     "Explain IndexError: list index out of range",
#     "Write bachelor thesis related to AI.",
#     "Create a study plan to learn SQL",
#     "Write answer for: ‘What are your strengths’",
# ]

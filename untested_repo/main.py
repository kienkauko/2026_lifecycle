import time
import sys
from functional_methods import *
from variables import *



def collect_life_cycle(host: str, image: str, target_pods: int, repetition: int):  # Normal lifecycle

    timestamps = {} # dictionary to store when does the state start
    
    # NOTE: Null process
    print("Collecting Null state ...")
    timestamps["warm_disk_state_start"] = time.time() # store when state NULL starts
    time.sleep(STATE_COLLECT_TIME)
    timestamps["warm_disk_state_start"] = time.time() # store when state NULL ends

    # NOTE: Warm CPU process: we'll trigger warm CPU by editing the deployment file
    # change live-time to maximum = 240s
    k8s_API.config_live_time(LIVE_TIME, image)
    timestamps["warm_disk_to_warm_CPU_process_start"] = time.time()
    config_deploy("deploy", image)
    while jobs_status[WARM_DISK_TO_WARM_CPU_PROCESS]:
        time.sleep(0.1)
        if k8s_API.are_all_pods_ready(target_pods): # detect status 2/2 ready
            jobs_status[WARM_DISK_TO_WARM_CPU_PROCESS] = False
    timestamps["warm_disk_to_warm_CPU_process_end"] = time.time()
    sleep(5)

    # NOTE: Warm CPU state, must measure time < live time
    print("Collecting Warm CPU state ...")
    timestamps["warm_CPU_state_start"] = time.time()
    time.sleep(STATE_COLLECT_TIME)
    timestamps["warm_CPU_state_end"] = time.time()
    
    # NOTE: Here init model
    print("Initializing model ...")
    timestamps["warm_CPU_to_warm_model_process_start"] = time.time()
    result = init_model_llm(CURL_INIT_MODEL, target_pods)
    timestamps["warm_CPU_to_warm_model_process_end"] = time.time()
    print("Model initialization time is: {} seconds".format(result))
    sleep(5)

    # NOTE: Warm Model state
    print("Collecting Warm Model state ...")
    timestamps["warm_model_state_start"] = time.time()
    time.sleep(STATE_COLLECT_TIME)
    timestamps["warm_model_state_end"] = time.time()

    # NOTE: Here we create a curl request towards the running pod
    print("Collecting Active state ...")
    selected_prompt = random.choice(PROMPT_EXAMPLES)
    cmd = CURL_ONE_TIME_LLM_TEXT.replace("{prompt}", selected_prompt)
    cmd = cmd.replace("{token}", str(LLM_MAX_TOKENS))
    print(cmd)
    timestamps["active_state_start"] = time.time()
    result = get_curl_processing_time(cmd, target_pods) # this function will send curl request to process a task, and return the processing time
    timestamps["active_state_end"] = time.time()
    print("Processing time for the prompt is: {} seconds".format(result))
    sleep(5)

    # save timestamps to file
    timestamps_to_file(host, image, timestamps, target_pods, repetition)

    # NOTE: Now we delete deployment, the system goes back to Null state
    config_deploy("delete")
    print("Waiting for pod to be terminated")
    while not k8s_API.is_pod_terminated():
        sleep(1)
    print("Pod is being terminated ...")

    print("Measurement finished.")
    print("Saving timestamps..")
    print("Finished!")



if __name__ == "__main__": #For testing only


    target_pods_scale = sys.argv[1]  # number of scaling pod
    repeat_time = sys.argv[2]
    INSTANCE = sys.argv[3]  # jetson
    # this P0 process runs infintely, detect and manual terminate "terminating" pods
    event = Event()  # the event is unset when created
 

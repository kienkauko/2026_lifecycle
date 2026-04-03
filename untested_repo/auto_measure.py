import time
import main
import variables
from k8s_API import update_deployment

if __name__ == "__main__":
    
    target_pods_scale = [1]
    repeat_time = 1
    current_time = 1
    node = 'cloud' # name of machine where pods are deployed
    image = "llm"
    list_quality = []


    for target_pod in target_pods_scale:
        update_deployment(target_pod, image, node) # Update number of deployment according to target_pod
        print("Deployment has been updated to {} pods".format(target_pod))
        for rep in range(current_time, repeat_time + 1, 1):
            print("Target pod: {}, Repeat time: {}/{}, Instance: {}".format(target_pod,
                  rep, repeat_time, node))
            variables.reload()  # reset all variables
            main.collect_life_cycle(node, image, int(target_pod), int(rep)) # collect the entire lifecycle: Null -> Cold -> Warm disk -> Warm CPU -> Active
            time.sleep(10)


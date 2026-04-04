# measure_yolo
Simple yolo_app that can proccess video for analystic purpose

## How to use

First, you need to install all dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

Initialize model (available sizes from small to large: n, m, l, x) 
For example, loading `nano` model using `n`:

```bash
curl localhost:8080/init-model/n
```

Check if model is loaded

```bash
curl localhost:8080/model-info
```

Then you can use yolo to detect image now.
```bash
# curl yolo service to analyze one frame
curl -X POST -F "image=@analyze_image/4k.jpg" http://localhost:8080/detect

# It should return like this
{"processing_time_s":0.29,"success":true}
```

(Optional) Terminate the service

```bash
curl localhost:8080/terminate
```




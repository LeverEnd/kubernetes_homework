from flask import Flask, request
import time
import threading
import os
import requests

app = Flask(__name__)

@app.route('/api/message')
def message():
  return {"message": "Hello from Python V2!", "application": "Kubernetes homework"}

@app.route('/api/info')
def info():
  return {"hostname": os.getenv("HOSTNAME", "Unknown"), "version": os.getenv("VERSION", "1.0")}

@app.route('/api/compute')
def compute():
  sec = int(request.args.get("seconds", 1))
  if sec > 15:
    sec = 15
  start = time.time()
  result = 0
  while time.time() - start < sec:
    result += 2
  return {"hostname": os.getenv("HOSTNAME", "Unknown"), "execution_time": time.time() - start, "calculation": "even numbers", "result": result}

@app.route('/health')
def health():
  return {"status": "ok"}, 200

def load_generator():
  backend_url = os.getenv("BACKEND_URL", "http://python-backend:8080")
  request_interval = int(os.getenv("REQUEST_INTERVAL", "1"))
  compute_duration = int(os.getenv("COMPUTE_DURATION", "5"))
  concurrent_requests = int(os.getenv("CONCURRENT_REQUESTS", "3"))

  def send_request():
    try:
      response = requests.get(f"{backend_url}/api/compute?seconds={compute_duration}", timeout=30)
      print(f"{response.status_code}", flush=True)
    except Exception as e:
      print(f"Error: {e}", flush=True)

  while True:
    threads = []
    for req in range(concurrent_requests):
      thread = threading.Thread(target=send_request)
      thread.start()
      threads.append(thread)

    for thread in threads:
      thread.join()

    time.sleep(request_interval)

if __name__ == "__main__":
  mode = os.getenv("APP_MODE", "server")
  if mode == "server":
    app.run(host="0.0.0.0", port=5000)
  elif mode == "load-generator":
    load_generator()
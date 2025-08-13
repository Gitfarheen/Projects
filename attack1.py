import requests
import threading
import time

TARGET = "http://127.0.0.1:5000/"
THREADS = 5
REQUESTS_PER_THREAD = 5

def flood():
    session = requests.Session()
    for _ in range(REQUESTS_PER_THREAD):
        try:
            r = session.get(TARGET)
            print(f"Request sent | Status Code: {r.status_code}")
        except Exception as e:
            print(f"Error: {e}")
        time.sleep(0.1)

for i in range(THREADS):
    t = threading.Thread(target=flood)
    t.start()

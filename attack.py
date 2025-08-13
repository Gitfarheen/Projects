import requests
import threading
import time

TARGET = "http://127.0.0.1:5000/"
THREADS = 5  # Even one thread can cross the limit now
REQUESTS_PER_THREAD = 10

def flood():
    for _ in range(REQUESTS_PER_THREAD):
        try:
            r = requests.get(TARGET)
            print(f"Request sent | Status Code: {r.status_code}")
        except Exception as e:
            print(f"Error: {e}")
        time.sleep(0.1)  # Slight delay to simulate burst attack

for i in range(THREADS):
    t = threading.Thread(target=flood)
    t.start()

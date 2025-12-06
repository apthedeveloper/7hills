import os
import datetime

LOG_FILE = "reports/scan_log.txt"

def log_event(message):
    os.makedirs("reports", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(LOG_FILE, "a") as log:
        log.write(f"[{timestamp}] {message}\n")

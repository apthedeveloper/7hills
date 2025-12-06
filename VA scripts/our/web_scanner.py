import time
import csv
from zapv2 import ZAPv2

# Configuration
ZAP_URL = "http://localhost:8080"  # Ensure ZAP is running
API_KEY = "4ljftqum17ajavc1j0mtpvq93l"  # Replace with your ZAP API key
TARGET_URL = "https://demo.testfire.net/login.jsp"  # Replace with your target URL
CONTEXT_NAME = "AuthContext"
USERNAME = "admin"
PASSWORD = "admin"

# Initialize ZAP instance
zap = ZAPv2(apikey=API_KEY, proxies={'http': ZAP_URL, 'https': ZAP_URL})

# Ensure ZAP is running
print("Waiting for ZAP to start...")
time.sleep(5)
print("ZAP is running!")

# Step 1: Check if Context Exists
print("[*] Checking Context...")
existing_contexts = zap.context.context_list
if CONTEXT_NAME in existing_contexts:
    print(f"[*] Context '{CONTEXT_NAME}' already exists.")
    context_id = zap.context.context(CONTEXT_NAME)["id"]
else:
    print("[*] Creating Context...")
    context_id = zap.context.new_context(CONTEXT_NAME)
    print(f"[*] Context Created: {context_id}")

# Step 2: Add Target URL to Context
zap.context.include_in_context(CONTEXT_NAME, f"{TARGET_URL}.*")
print("[*] Target URL added to context.")

# Step 3: Check if User Exists
print("[*] Adding User...")
users_list = zap.users.users_list(context_id)
existing_user = next((user for user in users_list if user["name"] == USERNAME), None)

if existing_user:
    user_id = existing_user["id"]
    print(f"[*] User '{USERNAME}' already exists with ID {user_id}.")
else:
    user_id = zap.users.new_user(context_id, USERNAME)
    print(f"[*] User Added: {user_id}")

# Step 4: Set Authentication Method
print("[*] Setting Authentication...")
zap.authentication.set_authentication_method(
    context_id, "manualAuthentication", {}
)
zap.users.set_authentication_credentials(context_id, user_id, {
    'username': USERNAME, 'password': PASSWORD
})
zap.users.set_user_enabled(context_id, user_id, True)
print("[*] Authentication Configured.")

# Step 5: Verify Authentication
auth_status = next((user for user in zap.users.users_list(context_id) if user["id"] == str(user_id)), None)
if not auth_status or auth_status["enabled"] != "true":
    print("[X] Authentication failed. User not enabled!")
    exit(1)

# Step 6: Start Spidering
print("[*] Starting Spider as Authenticated User...")
scan_id = zap.spider.scan_as_user(contextid=context_id, userid=user_id, url=TARGET_URL, recurse=True)

if scan_id == "does_not_exist":
    print("[X] Spider scan failed to start. Check authentication and target URL!")
    exit(1)

while int(zap.spider.status(scan_id)) < 100:
    print(f"Spidering in progress: {zap.spider.status(scan_id)}%")
    time.sleep(2)
print("[✔] Spider Completed!")

# Step 7: Start Active Scan
print("[*] Starting Active Scan as Authenticated User...")
active_scan_id = zap.ascan.scan_as_user(contextid=context_id, userid=user_id, url=TARGET_URL, recurse=True)

if active_scan_id == "does_not_exist":
    print("[X] Active scan failed to start. Check user authentication!")
    exit(1)

while int(zap.ascan.status(active_scan_id)) < 100:
    print(f"Active Scan in progress: {zap.ascan.status(active_scan_id)}%")
    time.sleep(2)
print("[✔] Active Scan Completed!")

# Step 8: Retrieve and Save Results in CSV
print("[*] Retrieving Scan Results...")

alerts = zap.core.alerts()

csv_filename = "zap_scan_results.csv"

if alerts:
    with open(csv_filename, "w", newline="") as csvfile:
        csv_writer = csv.writer(csvfile)
        csv_writer.writerow(["Alert Name", "Risk Level", "URL", "CWE ID", "Description"])

        for alert in alerts:
            alert_name = alert.get("alert", "N/A")
            risk_level = alert.get("risk", "N/A")
            url = alert.get("url", "N/A")
            cwe_id = alert.get("cweid", "N/A")
            description = alert.get("desc", "N/A")

            csv_writer.writerow([alert_name, risk_level, url, cwe_id, description])

    print(f"[✔] Scan results saved to {csv_filename}")
else:
    print("[✔] No vulnerabilities found.")

print("[✔] ZAP Scanning Completed Successfully!")

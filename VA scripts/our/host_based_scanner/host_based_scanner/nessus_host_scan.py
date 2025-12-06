import requests
import json
import time

# Config
NESSUS_URL = "https://localhost:8834"
ACCESS_KEY = "9d2fed85ae6ba6c2694a7ffcd65c51990a1fbc8afe051255bb05ca3b513d15e5"
SECRET_KEY = "a43c48e7e791f413c0cb28d98f34bf8c3dcadab9da7ecaafe2a4949ebb864e88"

HEADERS = {
    "X-ApiKeys": f"accessKey={ACCESS_KEY}; secretKey={SECRET_KEY}",
    "Content-Type": "application/json"
}

# Disable SSL warnings for self-signed certs
requests.packages.urllib3.disable_warnings()

# Create session
session = requests.Session()
session.headers.update(HEADERS)
session.verify = False  # ❗Only for dev/testing

def get_scan_templates():
    print("[*] Fetching scan templates...")
    try:
        resp = session.get(f"{NESSUS_URL}/editor/scan/templates")
        resp.raise_for_status()
        data = resp.json()
        templates = {t['name']: t['uuid'] for t in data['templates']}
        for t in data['templates']:
            print(f"Template Name: {t['name']} - Title: {t['title']}")
        return templates
    except Exception as e:
        print("[❌] Error fetching scan templates:", e)
        return {}

def create_scan(template_uuid, target_ips):
    print("[*] Creating scan...")
    scan_url = f"{NESSUS_URL}/#/scans"
    scan_data = {
        "uuid": template_uuid,
        "settings": {
    "name": "Automated Scan via Script",
    "enabled": True,
    "text_targets": target_ips,
    "launch_now": True  # Launches immediately
}

    }

    try:
        response = session.post(scan_url, json=scan_data, timeout=120)
        response.raise_for_status()
        print("[✅] Scan created successfully.")
        scan_id = response.json()["scan"]["id"]
        print(f"[*] Scan ID: {scan_id}")
        return scan_id
    except requests.exceptions.RequestException as e:
        print("[❌] RequestException occurred.")
        print(e)
        if hasattr(e, 'response') and e.response is not None:
            print(f"[❌] Status Code: {e.response.status_code}")
            print(f"[❌] Response Text: {e.response.text}")
        return None
    except Exception as ex:
        print(f"[❌] General error occurred: {ex}")
        return None

def launch_scan(scan_id):
    print("[*] Launching scan...")
    launch_url = f"{NESSUS_URL}/#/scans/{scan_id}/launch"
    try:
        response = session.post(launch_url, timeout=60)
        response.raise_for_status()
        print("[✅] Scan launched successfully.")
    except requests.exceptions.RequestException as e:
        print("[❌] Failed to launch scan.")
        print(e)
        if hasattr(e, 'response') and e.response is not None:
            print(f"[❌] Response Text: {e.response.text}")
    except Exception as ex:
        print(f"[❌] Error launching scan: {ex}")

if __name__ == "__main__":
    templates = get_scan_templates()

    if not templates:
        print("[❌] Could not fetch templates. Exiting.")
        exit()

    template_name = "advanced"  # use "advanced" later if needed
    template_uuid = templates.get(template_name)

    if not template_uuid:
        print(f"[❌] Template '{template_name}' not found.")
        exit()

    print(f"[*] Using template UUID: {template_uuid}")
    time.sleep(2)

    # Get target IPs from user
    target_ips = input("Enter target IPs (comma-separated): ").strip()
    if not target_ips:
        print("[❌] No IPs entered. Exiting.")
        exit()

    scan_id = create_scan(template_uuid, target_ips)
    if scan_id:
        time.sleep(2)
        launch_scan(scan_id)

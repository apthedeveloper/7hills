import os
import subprocess
import pandas as pd
import requests
from getpass import getpass
from datetime import datetime

# NVD API Details
NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
NVD_API_KEY = "82da8031-3dcb-4569-84cc-9f27e47f9d74"

def run_powershell(command, computer=None, username=None, password=None):
    """Runs a PowerShell command locally or remotely."""
    if computer:  # Remote execution
        ps_command = f'Invoke-Command -ComputerName {computer} -Credential (New-Object PSCredential "{username}", (ConvertTo-SecureString "{password}" -AsPlainText -Force)) -ScriptBlock {{ {command} }}'
    else:  # Local execution
        ps_command = command
    
    cmd = f'powershell "{ps_command}"'
    output = subprocess.run(cmd, capture_output=True, text=True, shell=True).stdout
    return output.strip()

def get_installed_updates(computer, username, password):
    """Retrieves installed updates from a machine (local or remote)."""
    command = 'wmic qfe get HotFixID,Description,InstalledOn'
    output = run_powershell(command, computer, username, password)
    
    updates = []
    for line in output.split("\n")[1:]:
        if line.strip():
            parts = line.strip().split()
            updates.append({
                "HotFixID": parts[0],
                "Description": " ".join(parts[1:-1]),
                "InstalledOn": parts[-1] if len(parts) > 2 else "N/A"
            })
    
    return updates

def fetch_cve_data(keyword):
    headers = {"apiKey": NVD_API_KEY}
    params = {"keywordSearch": keyword, "resultsPerPage": 5}
    
    try:
        response = requests.get(NVD_API_URL, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            return response.json()
        print(f"❌ API Error {response.status_code} for {keyword}")
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    return None

def extract_cve_info(keyword):
    data = fetch_cve_data(keyword)
    cve_list = []
    
    if not data or "vulnerabilities" not in data:
        return []
    
    for item in data["vulnerabilities"]:
        cve_details = item["cve"]
        description = cve_details["descriptions"][0]["value"]
        cvss_data = cve_details.get("metrics", {}).get("cvssMetricV31", [{}])[0].get("cvssData", {})
        cvss_score = cvss_data.get("baseScore", "N/A")
        
        if cvss_score == "N/A":
            cvss_data_v2 = cve_details.get("metrics", {}).get("cvssMetricV2", [{}])[0].get("cvssData", {})
            cvss_score = cvss_data_v2.get("baseScore", "N/A")
        
        risk_factor = classify_risk(cvss_score)
        solution = cve_details.get("references", [{}])[0].get("url", "No solution available")
        
        cve_list.append({
            "CVE ID": cve_details["id"],
            "Description": description,
            "CVSS Score": cvss_score,
            "Risk Factor": risk_factor,
            "Solution": solution
        })
    
    return cve_list

def classify_risk(cvss_score):
    try:
        score = float(cvss_score)
        if score >= 9.0:
            return "Critical"
        elif 7.0 <= score < 9.0:
            return "High"
        elif 5.0 <= score < 7.0:
            return "Medium"
        else:
            return "Low"
    except ValueError:
        return "N/A"

def generate_report(results):
    """Generates an Excel report with the specified format."""
    timestamp = datetime.now().strftime("%d%m%Y_%H%M%S")
    filename = f"patch_scan_{timestamp}.xlsx"
    
    df = pd.DataFrame(results)
    df.to_excel(filename, index=False)
    print(f"[✔] Report saved as {filename}")

def scan_windows(ip, username, password):
    """Scans a Windows system for installed updates & security issues."""
    if ip:
        print(f"[⏳] Scanning {ip} as {username}...")
    else:
        print(f"[⏳] Scanning local machine as {username}...")
    
    installed_updates = get_installed_updates(ip, username, password)
    
    report_data = []
    
    for update in installed_updates:
        cve_info = extract_cve_info(update['HotFixID'])
        
        for cve in cve_info:
            report_data.append({
                "System (IP - Username)": f"{ip if ip else 'Local Machine'} - {username}",
                "CVE ID": cve['CVE ID'],
                "Description": cve['Description'],
                "CVSS Score": cve['CVSS Score'],
                "Risk Factor": cve['Risk Factor'],
                "Solution": cve['Solution']
            })
    
    return report_data

# USER INPUT AT RUNTIME
input_data = []
username = input("Enter your Windows username: ").strip()
password = getpass("Enter your Windows password: ").strip()

# Ask for IPs (if empty, scan only the local machine)
while True:
    ip = input("Enter target Windows IP (leave blank to stop adding): ").strip()
    if ip == "":
        break
    input_data.append((ip, username, password))

# If no remote IPs were entered, scan only the local machine
if not input_data:
    input_data.append((None, username, password))

# Running scans
all_results = []
for ip, username, password in input_data:
    all_results.extend(scan_windows(ip, username, password))

# Generate report
if all_results:
    generate_report(all_results)
else:
    print("No data to generate a report.")

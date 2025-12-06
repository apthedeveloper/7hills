import nmap
import socket
import pandas as pd
import time
from concurrent.futures import ThreadPoolExecutor

def banner_grab(host, port):
    """Attempts to grab the banner from an open port."""
    try:
        s = socket.socket()
        s.settimeout(3)
        s.connect((host, port))
        banner = s.recv(1024).decode().strip()
        s.close()
        return banner
    except Exception:
        return None

def nmap_scan(target):
    """Performs an advanced Nmap scan with retry logic."""
    nm = nmap.PortScanner()
    scan_results = []

    try:
        
        nm.scan(
            target,
            arguments="-sS -sU -sV -T3 -p-"

        )

        
        for host in nm.all_hosts():
            hostname = nm[host].hostname()
            for proto in nm[host].all_protocols():
                for port in nm[host][proto].keys():
                    service = nm[host][proto][port]['name']
                    version = nm[host][proto][port].get('version', 'Unknown')
                    banner = banner_grab(host, port)
                    scan_results.append({
                        "IP": host,
                        "Hostname": hostname if hostname else "N/A",
                        "Port": port,
                        "Service": service,
                        "Service Version": version,
                        "Banner": banner if banner else "N/A"
                    })
        
        return scan_results

    except Exception as e:
        error_msg = str(e).lower()
        print(error_msg)
        # if "pfstates limit reached" in error_msg:
        #     print("🚨 pfStates limit reached! Waiting 30s before retrying...")
        #     time.sleep(30)
        #     retry_count += 1
        # else:
        #     print(f"[-] Nmap scan failed: {e}")
        #     return None
    return None

def match_cve(scan_results, cve_csv_path):
    cve_data = pd.read_csv(cve_csv_path)
    matched_results = []

    for scan in scan_results:
        matched_cves = cve_data[cve_data["summary"].str.contains(scan["Service"], case=False, na=False)]

        for _, cve in matched_cves.iterrows():
            matched_results.append({
                "IP": scan["IP"],
                "Hostname": scan["Hostname"],
                "Port": scan["Port"],
                "Service": scan["Service"],
                "Service Version": scan["Service Version"],
                "Banner": scan["Banner"],
                "CVE": cve["Unnamed: 0"],
                "CVSS Score": cve["cvss"],
                "Description": cve["summary"],
                "Risk Factor": "High" if cve["cvss"] >= 7 else "Medium" if cve["cvss"] >= 4 else "Low",
                "Solution": "Patch or update software"
            })
            
    return matched_results

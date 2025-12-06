import argparse
import os
import logging
from datetime import datetime
import socket
from utils.dns_checks import check_spf, check_dkim, check_dmarc, check_mx_records, check_tls_version
from utils.threat_detection import check_blacklist, analyze_email_headers, simulate_phishing, check_malware
from utils.virustotal_api import scan_attachment
from utils.report_generator import save_to_json

# Configure logging
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(filename=f"{LOG_DIR}/scanner.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Generate a unique Scan ID
def generate_scan_id():
    return f"SCAN-{datetime.now().strftime('%Y%m%d%H%M%S')}"

# Get Email Server IP from MX Records
def get_email_server_ip(domain):
    try:
        mx_records, _ = check_mx_records(domain)
        if mx_records and isinstance(mx_records, list):
            return socket.gethostbyname(mx_records[0])  # Convert first MX record to IP
        return "❌ Unable to retrieve IP"
    except Exception:
        return "❌ Error retrieving IP"

# Calculate Risk Score
def calculate_risk(scan_results):
    """Calculate risk score based on scan findings"""
    high_risk_factors = ["Invalid", "Disabled", "High Risk", "Fail", "Listed"]
    risk_count = sum(1 for result in scan_results.values() if isinstance(result, dict) and result.get("Status") in high_risk_factors)

    if risk_count >= 3:
        return "High"
    elif risk_count == 2:
        return "Medium"
    return "Low"

def run_email_security_scan(email):
    scan_id = generate_scan_id()
    domain = email.split("@")[-1]
    email_server_ip = get_email_server_ip(domain)

    print(f"\n🔍 Running Security Scan for {email} (Scan ID: {scan_id})\n")
    logging.info(f"Starting security scan for {email} (Scan ID: {scan_id})")

    scan_results = {}  # Ensure scan_results is initialized

    try:
        # Security Checks
        spf_result, spf_status = check_spf(domain)
        dkim_result, dkim_status = check_dkim(domain)
        dmarc_result, dmarc_status = check_dmarc(domain)
        mx_result, mx_status = check_mx_records(domain)
        tls_result, tls_status = check_tls_version(domain)

        # Threat Detection
        blacklist_result, blacklist_status = check_blacklist(domain)
        headers_result, headers_status = analyze_email_headers(email)
        phishing_result, phishing_status = simulate_phishing(email)
        malware_result, malware_status = check_malware(email)

        # VirusTotal Scan
        attachment_path = "sample_attachment.pdf"
        if os.path.exists(attachment_path):
            virustotal_result, virustotal_status = scan_attachment(attachment_path)
        else:
            virustotal_result, virustotal_status = "⚠️ No file found for VirusTotal scan.", "Not Checked"

        # **Ensure Data Structure is Correct**
        scan_results = {
            "Scan ID": scan_id,
            "Email Address": email,
            "Email Domain": domain,
            "Email Server IP": email_server_ip,
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),

            # **Security Checks**
            "SPF Record": {"Result": spf_result or "N/A", "Status": spf_status or "Unknown"},
            "DKIM": {"Result": dkim_result or "N/A", "Status": dkim_status or "Unknown"},
            "DMARC": {"Result": dmarc_result or "N/A", "Status": dmarc_status or "Unknown"},
            "MX Record": {"Result": mx_result if isinstance(mx_result, list) else ["N/A"], "Status": mx_status or "Unknown"},
            "TLS Version": {"Result": tls_result or "N/A", "Status": tls_status or "Unknown"},

            # **Threat Findings**
            "Blacklist Status": {"Result": blacklist_result or "N/A", "Status": blacklist_status or "Unknown"},
            "Phishing Test": {"Result": phishing_result or "N/A", "Status": phishing_status or "Unknown"},
            "Malware Check": {"Result": malware_result or "N/A", "Status": malware_status or "Unknown"},
            "VirusTotal Scan": {"Result": virustotal_result, "Status": virustotal_status},

            # **Risk Score & Recommendations**
            "Overall Risk Score": calculate_risk(scan_results={  # Pass correct format for risk calculation
                "SPF": {"Status": spf_status},
                "DKIM": {"Status": dkim_status},
                "DMARC": {"Status": dmarc_status},
                "Blacklist": {"Status": blacklist_status},
                "Phishing": {"Status": phishing_status},
                "Malware": {"Status": malware_status},
            }),
            "Critical Issues Identified": "Yes" if calculate_risk(scan_results) == "High" else "No",
            "Recommended Actions": "Fix SPF/DKIM/DMARC, Patch Vulnerabilities, Secure Email Gateways"
        }

        # **Save results (ONLY JSON)**
        save_to_json(scan_results)

        print("\n✅ Scan completed! JSON report saved.")
        logging.info(f"Scan completed for {email} (Scan ID: {scan_id})")

    except Exception as e:
        logging.error(f"Error scanning {email}: {str(e)}")
        print(f"\n[✘] An error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Email Security Scanner")
    parser.add_argument("email", help="Enter the email to scan")
    args = parser.parse_args()

    run_email_security_scan(args.email)

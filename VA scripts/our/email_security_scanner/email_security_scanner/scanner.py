import argparse
import os
import logging
from datetime import datetime
import socket
from utils.dns_checks import check_spf, check_dkim, check_dmarc, check_mx_records, check_tls_version
from utils.threat_detection import check_blacklist, analyze_email_headers, simulate_phishing, check_malware
from utils.virustotal_api import scan_attachment
from utils.report_generator import save_to_json, save_to_csv, save_to_pdf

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
        if mx_records:
            return socket.gethostbyname(mx_records[0])  # Convert first MX record to IP
        return "❌ Unable to retrieve IP"
    except Exception:
        return "❌ Error retrieving IP"

# Calculate Risk Score
def calculate_risk(spf, dkim, dmarc, blacklist, phishing, malware):
    risk_factors = [spf, dkim, dmarc, blacklist, phishing, malware]
    high_risk_count = sum(1 for r in risk_factors if "Fail" in r or "Listed" in r or "High Risk" in r)

    if high_risk_count >= 3:
        return "High"
    elif high_risk_count == 2:
        return "Medium"
    return "Low"

def run_email_security_scan(email):
    scan_id = generate_scan_id()
    domain = email.split("@")[-1]
    email_server_ip = get_email_server_ip(domain)

    print(f"\n🔍 Running Security Scan for {email} (Scan ID: {scan_id})\n")
    logging.info(f"Starting security scan for {email} (Scan ID: {scan_id})")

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
            virustotal_result = "⚠️ No file found for VirusTotal scan."
            virustotal_status = "Not Checked"

        # Risk Score Calculation
        risk_score = calculate_risk(spf_status, dkim_status, dmarc_status, blacklist_status, phishing_status, malware_status)

        # Scan Results
        scan_results = {
            "Scan ID": scan_id,
            "Email Address": email,
            "Email Domain": domain,
            "Email Server IP": email_server_ip,
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            
            # Security Checks
            "SPF Record": {"Result": spf_result, "Status": spf_status},
            "DKIM": {"Result": dkim_result, "Status": dkim_status},
            "DMARC": {"Result": dmarc_result, "Status": dmarc_status},
            "MX Record": {"Result": mx_result, "Status": mx_status},
            "TLS Version": {"Result": tls_result, "Status": tls_status},

            # Threat Findings
            "Blacklist Status": {"Result": blacklist_result, "Status": blacklist_status},
            "Phishing Test": {"Result": phishing_result, "Status": phishing_status},
            "Malware Check": {"Result": malware_result, "Status": malware_status},
            "VirusTotal Scan": {"Result": virustotal_result, "Status": virustotal_status},

            # Risk Score & Recommendations
            "Overall Risk Score": risk_score,
            "Critical Issues Identified": "Yes" if risk_score == "High" else "No",
            "Recommended Actions": "Fix SPF/DKIM/DMARC, Patch Vulnerabilities, Secure Email Gateways"
        }

        # Save results
        save_to_json(scan_results)
        save_to_csv(scan_results)
        save_to_pdf(scan_results)

        print("\n✅ Scan completed! Reports saved in the `reports/` folder.")
        logging.info(f"Scan completed for {email} (Scan ID: {scan_id})")

    except Exception as e:
        logging.error(f"Error scanning {email}: {str(e)}")
        print(f"\n[✘] An error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Email Security Scanner")
    parser.add_argument("email", help="Enter the email to scan")
    args = parser.parse_args()

    run_email_security_scan(args.email)

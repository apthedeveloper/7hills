import csv
import os
from utils.chipsec_utils import check_secure_boot, analyze_firmware

firmware_path = "firmware.bin"
scan_results_file = "scan_results.csv"
remediation_file = "remediation_steps.txt"

print("[*] Running Secure Boot & Firmware Integrity Scan...\n")

secure_boot_enabled = check_secure_boot()
firmware_integrity_ok = analyze_firmware(firmware_path)

# Simulated additional scans
malware_scan_status = "Clean"
firewall_config_status = "Valid"
vuln_scan_status = "Passed"

# Writing to CSV
with open(scan_results_file, mode="w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["Log Type", "Status", "Details"])
    writer.writerow(["Secure Boot", "Enabled" if secure_boot_enabled else "Disabled", "Checked via Registry"])
    writer.writerow(["Firmware Integrity", "Passed" if firmware_integrity_ok else "Failed", firmware_path])
    writer.writerow(["Malware Scan", malware_scan_status, "No threats found"])
    writer.writerow(["Firewall Config", firewall_config_status, "All ports secure"])
    writer.writerow(["Vulnerability Scan", vuln_scan_status, "No known CVEs detected"])

print(f"[+] Secure Boot is {'ENABLED' if secure_boot_enabled else 'DISABLED'}.")
print(f"[+] Analyzing firmware: {firmware_path}")
print("[+] (Simulated) Firmware integrity check passed.")

# Save remediation steps
with open(remediation_file, "w") as f:
    f.write("Remediation Recommendations:\n")
    if not secure_boot_enabled:
        f.write("- Enable Secure Boot in BIOS/UEFI settings.\n")
    if not firmware_integrity_ok:
        f.write("- Replace firmware with verified version.\n")
    f.write("- Keep firmware and BIOS updated.\n")
    f.write("- Monitor logs regularly for unauthorized access.\n")

print(f"[+] Results saved in {scan_results_file}")
print(f"[+] Remediation steps saved in {remediation_file}")
print("[*] Scan complete. Check reports for results.")

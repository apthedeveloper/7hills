from modules import (
    software_scanner,
    antivirus_checker,
    misconfig_detector,
    malware_assessor,
    remediation_generator
)
import json

def main():
    print("[+] Starting Endpoint Vulnerability Scan...\n")

    installed_software = software_scanner.scan_installed_software()
    antivirus_status = antivirus_checker.check_antivirus_status()
    misconfigs = misconfig_detector.detect_misconfigurations()
    malware_risk = malware_assessor.assess_malware_protection(installed_software, antivirus_status)
    remediation_steps = remediation_generator.generate_remediation(
        installed_software, antivirus_status, misconfigs, malware_risk
    )

    result = {
        "installed_software": installed_software,
        "antivirus_status": antivirus_status,
        "misconfigurations": misconfigs,
        "malware_risk": malware_risk,
        "remediation": remediation_steps
    }

    with open("output/scan_results.json", "w") as f:
        json.dump(result, f, indent=4)

    print("\n[+] Scan completed. Results saved in output/scan_results.json")

if __name__ == "__main__":
    main()

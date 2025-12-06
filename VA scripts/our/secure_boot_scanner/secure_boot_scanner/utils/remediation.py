import os

REMEDIATION_FILE = "reports/remediation_steps.txt"

def generate_remediation_steps(secure_boot_status, firmware_results, binwalk_results):
    os.makedirs("reports", exist_ok=True)

    with open(REMEDIATION_FILE, "w") as f:
        f.write("=== Remediation Steps ===\n\n")

        # Secure Boot Recommendations
        if "Disabled" in secure_boot_status:
            f.write("⚠ Secure Boot is disabled! Enable it in your BIOS settings for better security.\n\n")
        else:
            f.write("✅ Secure Boot is enabled. No action required.\n\n")

        # Firmware Analysis Recommendations
        if "Warning" in firmware_results or "Error" in firmware_results:
            f.write("⚠ Issue detected in firmware: " + firmware_results + "\n")
            f.write("🔧 Recommended Actions:\n")
            f.write("- Update your BIOS firmware to the latest version.\n")
            f.write("- Check manufacturer documentation for secure boot configuration.\n\n")
        else:
            f.write("✅ Firmware integrity is intact. No action required.\n\n")

        # Binwalk Scan Recommendations
        if "Offset" in binwalk_results:
            f.write("⚠ Potential vulnerability found in firmware:\n")
            f.write(binwalk_results + "\n")
            f.write("🔧 Recommended Actions:\n")
            f.write("- Verify the firmware's source.\n")
            f.write("- Scan for malware using specialized tools.\n\n")
        else:
            f.write("✅ No anomalies detected in Binwalk scan.\n")


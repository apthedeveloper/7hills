def generate_remediation(software, antivirus, misconfigs, risk):
    print("[+] Generating remediation steps...")
    steps = []

    if "False" in antivirus:
        steps.append("Enable antivirus and real-time protection.")

    if misconfigs:
        if isinstance(misconfigs, str):
            steps.append(misconfigs)
        else:
            steps.extend(misconfigs)

    if risk == "Low":
        steps.append("Install additional anti-malware tools like Malwarebytes.")

    return steps

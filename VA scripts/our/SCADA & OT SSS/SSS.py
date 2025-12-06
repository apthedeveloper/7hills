import nmap
import socket
import json

def get_hostname(ip):
    """Resolve hostname; return 'Unknown-[IP]' if not found."""
    try:
        return socket.gethostbyaddr(ip)[0]
    except socket.herror:
        return f"Unknown-{ip}"

def scan_scada_devices(ip_range):
    """Scan SCADA/OT devices for vulnerabilities quickly."""
    scanner = nmap.PortScanner()

    # Fast scan (-T5), version detection (-sV), check only common ports (-F), and scan for vulnerabilities.
    scan_args = "-T5 -F -sV --script vuln"

    print(f"Scanning SCADA/OT devices in range: {ip_range}...")
    scanner.scan(ip_range, arguments=scan_args)

    results = []

    for ip in scanner.all_hosts():
        hostname = get_hostname(ip)
        vulnerabilities = []

        # Extract vulnerability data
        for proto in scanner[ip].all_protocols():
            for port, data in scanner[ip][proto].items():
                if "script" in data:
                    for script, output in data["script"].items():
                        vulnerabilities.append({
                            "type": script,
                            "description": output.strip(),
                            "severity": "High" if "CVE" in output else "Medium",
                            "remediation": "Refer to security patches."
                        })

        # Ensure vulnerabilities are never blank
        if not vulnerabilities:
            vulnerabilities.append({
                "type": "None",
                "description": "No known vulnerabilities detected.",
                "severity": "Low",
                "remediation": "Keep firmware and software updated."
            })

        results.append({
            "ip": ip,
            "hostname": hostname,  # Always present
            "vulnerabilities": vulnerabilities
        })

    return results

def main():
    ip_range = "192.168.29.0/24"  # Change as needed
    scan_results = scan_scada_devices(ip_range)

    # Save results to JSON file
    with open("scan_results.json", "w") as f:
        json.dump(scan_results, f, indent=4)

    print(json.dumps(scan_results, indent=4))

if __name__ == "__main__":
    main()

import nmap
from scripts.get_cve_data import get_cve_details

async def scan_router(ip, username, password):
    """
    Scans the router for open ports and vulnerabilities.

    Args:
        ip (str): The IP address of the router.
        username (str): Username for authentication (if ne  eded).
        password (str): Password for authentication (if needed).

    Returns:
        list: List of vulnerabilities in the specified format.
    """
    scanner = nmap.PortScanner()

    try:
        # Scan the target IP for common ports
        scanner.scan(ip, arguments='-p 1-65535 --open')
        
        results = []

        if ip in scanner.all_hosts():
            for proto in scanner[ip].all_protocols():
                ports = scanner[ip][proto].keys()

                for port in ports:
                    cve_details = get_cve_details(port)

                    for cve in cve_details:
                        results.append({
                            "IP": ip,
                            "Port": port,
                            "Vulnerability": cve["Description"],
                            "CVE": cve["CVE"],
                            "Description": cve["Description"],
                            "Solution": cve["Solution"],
                            "CV Score": cve["CV Score"],
                            "Risk Factor": cve["Risk Factor"],
                        })

        return results

    except Exception as e:
        print(f"Error scanning {ip}: {e}")
        return []

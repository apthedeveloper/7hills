from router_script import generate_report as generate_router_report

def generate_report(scan_results, company_name):
    """Generates a report using the router_script's report generator."""
    ips = [result["ip"] for result in scan_results]
    open_ports = [result for result in scan_results if result["status"] == "Open"]
    vulnerabilities = []  # Can be populated with vulnerability data if needed.

    generate_router_report(ips, open_ports, vulnerabilities)

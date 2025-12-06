import socket
import requests
import xlsxwriter
from docx import Document
from datetime import datetime
import concurrent.futures
import time

# Fetch CVE details from CIRCL CVE Search API (with caching)
cve_cache = {}

def fetch_cve_details(cve_id):
    if cve_id in cve_cache:
        return cve_cache[cve_id]
    
    url = f"https://cve.circl.lu/api/cve/{cve_id}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            description = data.get("summary", "No description available.")
            references = ", ".join(data.get("references", []))
            cvss_score = data.get("cvss", "N/A")
            result = (description, cvss_score, references)
            cve_cache[cve_id] = result
            return result
        else:
            return "No description available.", "N/A", "N/A"
    except Exception as e:
        print(f"Error fetching CVE details for {cve_id}: {e}")
        return "Error fetching data.", "N/A", "N/A"

# Scan ports for a given IP
def scan_ports(ip, ports):
    open_ports = []
    for port in ports:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                if s.connect_ex((ip, port)) == 0:
                    open_ports.append(port)
        except Exception as e:
            print(f"Error scanning port {port} on {ip}: {e}")
    return ip, open_ports

# Check for vulnerabilities and fetch CVE details
def check_vulnerabilities(ip, open_ports):
    vulnerabilities = []
    risk_scores = {
        21: ("FTP Insecure Transmission", "CVE-1999-0497"),
        22: ("SSH", "CVE-2001-0554"),
        23: ("Telnet Insecure Protocol", "CVE-1999-0619"),
        80: ("HTTP Unencrypted Traffic", "CVE-2000-0680"),
        443: ("HTTPS", "CVE-2009-3555"),
    }

    for port in open_ports:
        vuln_name, cve_id = risk_scores.get(port, ("Unknown Service", "N/A"))
        description, cvss_score, references = fetch_cve_details(cve_id)

        vulnerabilities.append({
            "ip": ip,
            "port": port,
            "vuln_name": vuln_name,
            "description": description,
            "solution": "Investigate and secure the service or close the port if unnecessary.",
            "cv_score": cvss_score,
            "risk_factor": "Critical" if cvss_score != "N/A" and float(cvss_score) >= 7 else "Medium",
            "cve": cve_id,
            "references": references,
        })

    return vulnerabilities

# Generate reports in Excel, HTML, and DOCX formats
def generate_reports(vulnerabilities):
    # Excel Report
    workbook = xlsxwriter.Workbook("router_vulnerability_report.xlsx")
    worksheet = workbook.add_worksheet()

    headers = ["IP", "Port", "Vulnerability Name", "Description", "Solution", "CV Score", "Risk Factor", "CVE", "References"]
    for col, header in enumerate(headers):
        worksheet.write(0, col, header)

    for row, vuln in enumerate(vulnerabilities, start=1):
        worksheet.write(row, 0, vuln['ip'])
        worksheet.write(row, 1, vuln['port'])
        worksheet.write(row, 2, vuln['vuln_name'])
        worksheet.write(row, 3, vuln['description'])
        worksheet.write(row, 4, vuln['solution'])
        worksheet.write(row, 5, vuln['cv_score'])
        worksheet.write(row, 6, vuln['risk_factor'])
        worksheet.write(row, 7, vuln['cve'])
        worksheet.write(row, 8, vuln['references'])

    workbook.close()
    print("Excel report saved as router_vulnerability_report.xlsx")

    # HTML Report
    html_report = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Router Vulnerability Report</title>
        <style>
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid black; text-align: left; padding: 8px; }
            th { background-color: #f2f2f2; }
        </style>
    </head>
    <body>
        <h1>Router Vulnerability Report</h1>
        <p>Scan Time: {}</p>
        <table>
            <tr>
                <th>IP</th>
                <th>Port</th>
                <th>Vulnerability Name</th>
                <th>Description</th>
                <th>Solution</th>
                <th>CV Score</th>
                <th>Risk Factor</th>
                <th>CVE</th>
                <th>References</th>
            </tr>
    """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    for vuln in vulnerabilities:
        html_report += f"""
            <tr>
                <td>{vuln['ip']}</td>
                <td>{vuln['port']}</td>
                <td>{vuln['vuln_name']}</td>
                <td>{vuln['description']}</td>
                <td>{vuln['solution']}</td>
                <td>{vuln['cv_score']}</td>
                <td>{vuln['risk_factor']}</td>
                <td>{vuln['cve']}</td>
                <td>{vuln['references']}</td>
            </tr>
        """

    html_report += """
        </table>
    </body>
    </html>
    """

    with open("router_vulnerability_report.html", "w") as f:
        f.write(html_report)
    print("HTML report saved as router_vulnerability_report.html")

    # DOCX Report
    doc = Document()
    doc.add_heading("Router Vulnerability Report", level=1)
    doc.add_paragraph(f"Scan Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    for vuln in vulnerabilities:
        doc.add_heading(f"IP: {vuln['ip']} | Port: {vuln['port']}", level=2)
        doc.add_paragraph(f"Vulnerability: {vuln['vuln_name']}")
        doc.add_paragraph(f"Description: {vuln['description']}")
        doc.add_paragraph(f"Solution: {vuln['solution']}")
        doc.add_paragraph(f"CV Score: {vuln['cv_score']} | Risk Factor: {vuln['risk_factor']}")
        doc.add_paragraph(f"CVE: {vuln['cve']}")
        doc.add_paragraph(f"References: {vuln['references']}")

    doc.save("router_vulnerability_report.docx")
    print("DOCX report saved as router_vulnerability_report.docx")

# Main function
def main():
    print("Router Vulnerability Scanner")
    target_ips = input("Enter the router IPs (comma-separated): ").strip().split(",")
    target_ips = [ip.strip() for ip in target_ips]

    print(f"Scanning ports on {', '.join(target_ips)}...")
    start_time = time.time()

    vulnerabilities = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(scan_ports, ip, range(75, 85)): ip for ip in target_ips}
        for future in concurrent.futures.as_completed(futures):
            ip, open_ports = future.result()
            vulnerabilities.extend(check_vulnerabilities(ip, open_ports))

    print(f"Scan completed in {time.time() - start_time:.2f} seconds.")
    print("Generating reports...")
    generate_reports(vulnerabilities)

if _name_ == "_main_":
    main()
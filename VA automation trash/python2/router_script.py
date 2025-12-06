
import socket
import asyncio
import json
from datetime import datetime
import xlsxwriter
from docx import Document
import time
from collections import Counter

# Function to scan a single port asynchronously
async def scan_port(ip, port):
    try:
        reader, writer = await asyncio.open_connection(ip, port)
        writer.close()
        await writer.wait_closed()
        return {"ip": ip, "port": port, "status": "Open"}
    except Exception:
        return {"ip": ip, "port": port, "status": "Closed"}

# Function to scan a range of ports asynchronously
async def scan_port_range(ip, port_range):
    tasks = [scan_port(ip, port) for port in port_range]
    return await asyncio.gather(*tasks)

# Function to divide ports into chunks
def divide_ports(start_port, end_port, chunk_size):
    return [range(i, min(i + chunk_size, end_port + 1)) for i in range(start_port, end_port + 1, chunk_size)]

# Function to check for common vulnerabilities and provide solutions
def check_vulnerabilities(ip, open_ports):
    vulnerabilities = []
    risk_scores = {
        21: ("FTP Insecure Transmission", "CVE-1999-0497", 8, "High"),
        22: ("SSH Weak Configurations", "CVE-2018-15473", 5, "Medium"),
        23: ("Telnet Insecure Protocol", "CVE-1999-0619", 9, "Critical"),
        80: ("HTTP Unencrypted Traffic", "CVE-2016-9244", 6, "Medium"),
        443: ("HTTPS Weak Configurations", "CVE-2014-3566", 6, "Medium"),
    }

    for port in set(open_ports):
        vuln_name, cve, cv_score, risk_factor = risk_scores.get(port, ("Unknown Service", "N/A", 5, "Medium"))
        description = "Service details are unknown or unspecified."
        solution = "Investigate and secure the service or close the port if unnecessary."

        if port == 23:
            description = "Telnet is outdated and insecure."
            solution = "Disable Telnet and use SSH instead."
        elif port == 80:
            description = "HTTP traffic is unencrypted and vulnerable to interception."
            solution = "Enable HTTPS with a valid SSL/TLS certificate."
        elif port == 443:
            description = "HTTPS is open. Check SSL/TLS configurations."
            solution = "Ensure strong ciphers and up-to-date certificates are used."

        vulnerabilities.append({
            "ip": ip,
            "port": port,
            "vuln_name": vuln_name,
            "cve": cve,
            "description": description,
            "solution": solution,
            "cv_score": cv_score,
            "risk_factor": risk_factor
        })
    return vulnerabilities

# Function to generate a Nessus-style report
def generate_nessus_report(ips, open_ports, vulnerabilities):
    report = {
        "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "targets": ips,
        "open_ports": open_ports,
        "vulnerabilities": vulnerabilities
    }

    # Save report in JSON format
    with open("router_vulnerability_report.json", "w") as f:
        json.dump(report, f, indent=4)
    print("Report saved as router_vulnerability_report.json")
    
    # Generate Executive Summary
    summary = Counter(v['risk_factor'] for v in vulnerabilities)
    total_issues = len(vulnerabilities)

    # Save report in DOCX format
    doc = Document()
    doc.add_heading("Nessus-Style Vulnerability Report", level=1)
    doc.add_paragraph(f"Scan Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    doc.add_paragraph(f"Total Hosts Scanned: {len(ips)}")
    doc.add_paragraph(f"Total Open Ports: {len(open_ports)}")
    doc.add_paragraph(f"Total Vulnerabilities Identified: {total_issues}")
    doc.add_paragraph(f"Critical: {summary['Critical']}, High: {summary['High']}, Medium: {summary['Medium']}, Low: {summary['Low']}")

    # Detailed Findings
    for ip in ips:
        doc.add_heading(f"Host: {ip}", level=2)

        # Open Ports
        open_ports_for_ip = [p for p in open_ports if p['ip'] == ip and p['status'] == 'Open']
        doc.add_heading("Open Ports", level=3)
        for port in open_ports_for_ip:
            doc.add_paragraph(f"Port {port['port']} - Status: {port['status']}")

        # Vulnerabilities
        doc.add_heading("Vulnerabilities", level=3)
        for vuln in [v for v in vulnerabilities if v['ip'] == ip]:
            doc.add_paragraph(f"Port {vuln['port']}: {vuln['vuln_name']} (CVE: {vuln['cve']})")
            doc.add_paragraph(f"Description: {vuln['description']}")
            doc.add_paragraph(f"Solution: {vuln['solution']}")
            doc.add_paragraph(f"Risk Score: {vuln['cv_score']} - Risk Factor: {vuln['risk_factor']}")

    doc.add_page_break()

    # Appendices
    doc.add_heading("Appendices", level=1)
    doc.add_paragraph("Severity Levels:")
    doc.add_paragraph("Critical: Requires immediate attention.")
    doc.add_paragraph("High: Should be addressed as soon as possible.")
    doc.add_paragraph("Medium: Address in a reasonable time frame.")
    doc.add_paragraph("Low: Optional to address.")

    doc.save("nessus_style_vulnerability_report.docx")
    print("Report saved as nessus_style_vulnerability_report.docx")

    # Save report in XLSX format
    workbook = xlsxwriter.Workbook("router_vulnerability_report.xlsx")
    worksheet = workbook.add_worksheet()

    # Write headers
    headers = ["IP", "Port", "Status", "Vulnerability Name", "CVE", "Description", "Solution", "CV Score", "Risk Factor"]
    for col, header in enumerate(headers):
        worksheet.write(0, col, header)

    # Write data
    for row, vuln in enumerate(vulnerabilities, start=1):
        worksheet.write(row, 0, vuln['ip'])
        worksheet.write(row, 1, vuln['port'])
        worksheet.write(row, 2, "Open" if vuln['port'] in [p['port'] for p in open_ports if p['ip'] == vuln['ip']] else "Closed")
        worksheet.write(row, 3, vuln['vuln_name'])
        worksheet.write(row, 4, vuln['cve'])
        worksheet.write(row, 5, vuln['description'])
        worksheet.write(row, 6, vuln['solution'])
        worksheet.write(row, 7, vuln['cv_score'])
        worksheet.write(row, 8, vuln['risk_factor'])

    workbook.close()
    print("Report saved as router_vulnerability_report.xlsx")

# Main function
def main():
    print("Nessus-Style Vulnerability Scanner")
    target_ips = input("Enter the router IPs (comma-separated): ").strip().split(",")
    target_ips = [ip.strip() for ip in target_ips]

    print(f"Scanning all ports on {', '.join(target_ips)}...")
    start_time = time.time()

    # Scan all ports asynchronously
    open_ports_result = []
    for ip in target_ips:
        port_chunks = divide_ports(1, 65535, 1000)  # Divide ports into chunks of 1,000
        for chunk in port_chunks:
            print(chunk)
            open_ports_result.extend(asyncio.run(scan_port_range(ip, chunk)))

    # Filter out duplicate results
    open_ports_result = list({(p['ip'], p['port'], p['status']): p for p in open_ports_result}.values())

    open_ports = [p for p in open_ports_result if p['status'] == 'Open']
    print(f"Scan completed in {time.time() - start_time:.2f} seconds.")
    print("Checking for vulnerabilities...")

    vulnerabilities = []
    for ip in target_ips:
        open_ports_for_ip = [p['port'] for p in open_ports if p['ip'] == ip]
        vulnerabilities.extend(check_vulnerabilities(ip, open_ports_for_ip))

    print("Generating report...")
    generate_nessus_report(target_ips, open_ports_result, vulnerabilities)

if __name__ == "__main__":
    main()

# import socket
# import asyncio
# import json
# from datetime import datetime
# import xlsxwriter
# from docx import Document
# import time
# from collections import Counter

# def check_vulnerabilities(ip, open_ports):
#     vulnerabilities = []
#     risk_scores = {
#         21: ("FTP Insecure Transmission", "CVE-1999-0497", 8, "High"),
#         22: ("SSH Weak Configurations", "CVE-2018-15473", 5, "Medium"),
#         23: ("Telnet Insecure Protocol", "CVE-1999-0619", 9, "Critical"),
#         80: ("HTTP Unencrypted Traffic", "CVE-2016-9244", 6, "Medium"),
#         443: ("HTTPS Weak Configurations", "CVE-2014-3566", 6, "Medium"),
#     }

#     for port in open_ports:
#         vuln_name, cve, cv_score, risk_factor = risk_scores.get(port, ("Unknown Service", "N/A", 5, "Medium"))
#         description = "Service details are unknown or unspecified."
#         solution = "Investigate and secure the service or close the port if unnecessary."

#         if port == 23:
#             description = "Telnet is outdated and insecure."
#             solution = "Disable Telnet and use SSH instead."
#         elif port == 80:
#             description = "HTTP traffic is unencrypted and vulnerable to interception."
#             solution = "Enable HTTPS with a valid SSL/TLS certificate."
#         elif port == 443:
#             description = "HTTPS is open. Check SSL/TLS configurations."
#             solution = "Ensure strong ciphers and up-to-date certificates are used."

#         vulnerabilities.append({
#             "ip": ip,
#             "port": port,
#             "vuln_name": vuln_name,
#             "cve": cve,
#             "description": description,
#             "solution": solution,
#             "cv_score": cv_score,
#             "risk_factor": risk_factor
#         })
    
#     print(vulnerabilities)
#     return vulnerabilities

# def generate_report(ips, open_ports, vulnerabilities):
#     report = {
#         "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#         "targets": ips,
#         "open_ports": open_ports,
#         "vulnerabilities": vulnerabilities
#     }

#     # Save report in JSON format
#     with open("router_vulnerability_report.json", "w") as f:
#         json.dump(report, f, indent=4)
#     print("Report saved as router_vulnerability_report.json")


#     # # Generate Executive Summary
#     # summary = Counter(v['risk_factor'] for v in vulnerabilities)
#     # total_issues = len(vulnerabilities)

#     # # Save report in DOCX format
#     # doc = Document()
#     # doc.add_heading("Nessus-Style Vulnerability Report", level=1)
#     # doc.add_paragraph(f"Scan Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
#     # doc.add_paragraph(f"Total Hosts Scanned: {len(ips)}")
#     # doc.add_paragraph(f"Total Open Ports: {len(open_ports)}")
#     # doc.add_paragraph(f"Total Vulnerabilities Identified: {total_issues}")
#     # doc.add_paragraph(f"Critical: {summary['Critical']}, High: {summary['High']}, Medium: {summary['Medium']}, Low: {summary['Low']}")

#     # # Detailed Findings
#     # for ip in ips:
#     #     doc.add_heading(f"Host: {ip}", level=2)

#     #     # Open Ports
#     #     open_ports_for_ip = [p for p in open_ports if p['ip'] == ip and p['status'] == 'Open']
#     #     doc.add_heading("Open Ports", level=3)
#     #     for port in open_ports_for_ip:
#     #         doc.add_paragraph(f"Port {port['port']} - Status: {port['status']}")

#     #     # Vulnerabilities
#     #     doc.add_heading("Vulnerabilities", level=3)
#     #     for vuln in [v for v in vulnerabilities if v['ip'] == ip]:
#     #         doc.add_paragraph(f"Port {vuln['port']}: {vuln['vuln_name']} (CVE: {vuln['cve']})")
#     #         doc.add_paragraph(f"Description: {vuln['description']}")
#     #         doc.add_paragraph(f"Solution: {vuln['solution']}")
#     #         doc.add_paragraph(f"Risk Score: {vuln['cv_score']} - Risk Factor: {vuln['risk_factor']}")

#     # doc.add_page_break()

#     # # Appendices
#     # doc.add_heading("Appendices", level=1)
#     # doc.add_paragraph("Severity Levels:")
#     # doc.add_paragraph("Critical: Requires immediate attention.")
#     # doc.add_paragraph("High: Should be addressed as soon as possible.")
#     # doc.add_paragraph("Medium: Address in a reasonable time frame.")
#     # doc.add_paragraph("Low: Optional to address.")

#     # doc.save("router_vulnerability_report.docx")
#     # print("Report saved as nessus_style_vulnerability_report.docx")

#     # # Save report in XLSX format
#     # workbook = xlsxwriter.Workbook("router_vulnerability_report.xlsx")
#     # worksheet = workbook.add_worksheet("Vulnerabilities")

#     # worksheet.write(0, 0, "IP")
#     # worksheet.write(0, 1, "Port")
#     # worksheet.write(0, 2, "Vulnerability")
#     # worksheet.write(0, 3, "CVE")
#     # worksheet.write(0, 4, "Risk Factor")
#     # worksheet.write(0, 5, "Description")
#     # worksheet.write(0, 6, "Solution")

#     # print(vulnerabilities);
#     # row = 1
#     # for vuln in vulnerabilities:
#     #     worksheet.write(row, 0, vuln["ip"])
#     #     worksheet.write(row, 1, vuln["port"])
#     #     worksheet.write(row, 2, vuln["vuln_name"])
#     #     worksheet.write(row, 3, vuln["cve"])
#     #     worksheet.write(row, 4, vuln["risk_factor"])
#     #     worksheet.write(row, 5, vuln["description"])
#     #     worksheet.write(row, 6, vuln["solution"])
#     #     row += 1

#     # workbook.close()
#     # print("Report saved as router_vulnerability_report.xlsx")

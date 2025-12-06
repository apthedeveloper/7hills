import os
from utils.report_generator.doc_report import save_docx
from utils.report_generator.json_report import save_json
from utils.report_generator.xls_report import save_xlsx

def generate_reports(result, nodetype):
    """Generates all report formats for a given result and nodetype."""
    os.makedirs("Reports", exist_ok=True) 
    save_json(result, nodetype)
    save_docx(result, nodetype)
    save_xlsx(result, nodetype)





# import datetime
# import json

# from docx import Document
# from openpyxl import Workbook


# def generate_nessus_report(ips, open_ports, vulnerabilities):
#     """Generates Nessus-style reports in JSON, DOCX, and XLSX formats."""
#     report = {
#         "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#         "targets": ips,
#         "open_ports": open_ports,
#         "vulnerabilities": vulnerabilities
#     }

#     # Save as JSON
#     with open("vulnerability_report.json", "w") as f:
#         json.dump(report, f, indent=4)
#     print("Report saved as vulnerability_report.json")

#     # Save as DOCX
#     doc = Document()
#     doc.add_heading("Nessus-Style Vulnerability Report", level=1)
#     doc.add_paragraph(f"Scan Time: {report['scan_time']}")
#     doc.add_paragraph(f"Total Hosts Scanned: {len(ips)}")
#     doc.add_paragraph(f"Total Open Ports: {len(open_ports)}")
#     doc.add_paragraph(f"Total Vulnerabilities: {len(vulnerabilities)}")

#     for ip in ips:
#         doc.add_heading(f"Host: {ip}", level=2)
#         open_ports_for_ip = [p for p in open_ports if p["ip"] == ip and p["status"] == "Open"]
#         doc.add_heading("Open Ports", level=3)
#         for port in open_ports_for_ip:
#             doc.add_paragraph(f"Port {port['port']} - Status: {port['status']}")
#         doc.add_heading("Vulnerabilities", level=3)
#         for vuln in [v for v in vulnerabilities if v["ip"] == ip]:
#             doc.add_paragraph(f"Port {vuln['port']}: {vuln['vuln_name']} (CVE: {vuln['cve']})")
#             doc.add_paragraph(f"Description: {vuln['description']}")
#             doc.add_paragraph(f"Solution: {vuln['solution']}")
#             doc.add_paragraph(f"Risk Score: {vuln['cv_score']} - Risk Factor: {vuln['risk_factor']}")
#     doc.save("vulnerability_report.docx")
#     print("Report saved as vulnerability_report.docx")

#     # Save as XLSX
#     workbook = Workbook("vulnerability_report.xlsx")
#     worksheet = workbook.add_worksheet()
#     headers = ["IP", "Port", "Vulnerability", "CVE", "Description", "Solution", "CV Score", "Risk Factor"]
#     for col, header in enumerate(headers):
#         worksheet.write(0, col, header)
#     for row, vuln in enumerate(vulnerabilities, start=1):
#         worksheet.write(row, 0, vuln['ip'])
#         worksheet.write(row, 1, vuln['port'])
#         worksheet.write(row, 2, vuln['vuln_name'])
#         worksheet.write(row, 3, vuln['cve'])
#         worksheet.write(row, 4, vuln['description'])
#         worksheet.write(row, 5, vuln['solution'])
#         worksheet.write(row, 6, vuln['cv_score'])
#         worksheet.write(row, 7, vuln['risk_factor'])
#     workbook.close()
#     print("Report saved as vulnerability_report.xlsx")

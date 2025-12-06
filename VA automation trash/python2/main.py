# import socket
# import asyncio
# import pandas as pd
# import json
# from datetime import datetime
# from collections import Counter
# from tkinter import filedialog, messagebox
# import tkinter as tk
# from xlsxwriter import Workbook
# from docx import Document

# # Port Scanning Functions
# async def scan_port(ip, port):
#     """Scans a single port asynchronously."""
#     try:
#         reader, writer = await asyncio.open_connection(ip, port)
#         writer.close()
#         await writer.wait_closed()
#         return {"ip": ip, "port": port, "status": "Open"}
#     except Exception:
#         return {"ip": ip, "port": port, "status": "Closed"}

# async def scan_port_range(ip, port_range):
#     """Scans a range of ports asynchronously."""
#     tasks = [scan_port(ip, port) for port in port_range]
#     return await asyncio.gather(*tasks)

# def divide_ports(start_port, end_port, chunk_size):
#     """Divides the port range into smaller chunks."""
#     return [range(i, min(i + chunk_size, end_port + 1)) for i in range(start_port, end_port + 1, chunk_size)]

# # Vulnerability Check Function
# def check_vulnerabilities(ip, open_ports):
#     """Checks for common vulnerabilities on open ports."""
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
#     return vulnerabilities

# # Report Generation Function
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

# # File Reading Function
# def read_csv(file_path, selected_assets):
#     """Reads a CSV or Excel file and filters devices based on selected assets."""
#     if file_path.endswith((".xlsx", ".xls")):
#         df = pd.read_excel(file_path)
#     elif file_path.endswith(".csv"):
#         df = pd.read_csv(file_path)
#     else:
#         raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")
#     return df[df["devicetype"].isin(selected_assets)].to_dict(orient="records")

# # Tkinter GUI
# def upload_file():
#     """Handles file upload."""
#     file_path = filedialog.askopenfilename(filetypes=[("Excel and CSV files", "*.xlsx;*.xls;*.csv")])
#     if file_path:
#         file_entry.delete(0, tk.END)
#         file_entry.insert(0, file_path)

# def scan_now():
#     """Starts scanning and generates reports."""
#     file_path = file_entry.get().strip()
#     selected_assets = ["router"]

#     if not file_path:
#         messagebox.showwarning("Incomplete Form", "Please upload a file.")
#         return

#     try:
#         devices = read_csv(file_path, selected_assets)
#         open_ports_result = []
#         for device in devices:
#             ip = device["ipaddress"]
#             print(f"Scanning ports on {ip}...")
#             port_chunks = divide_ports(1, 65535, 65535)
#             for chunk in port_chunks:
#                 print(chunk)
#                 open_ports_result.extend(asyncio.run(scan_port_range(ip, chunk)))

#         # Deduplicate results by IP and port
#         unique_open_ports = { (p["ip"], p["port"]): p for p in open_ports_result if p["status"] == "Open" }
#         open_ports_result = list(unique_open_ports.values())

#         vulnerabilities = []
#         for device in devices:
#             ip = device["ipaddress"]
#             open_ports = [p["port"] for p in open_ports_result if p["ip"] == ip]
#             vulnerabilities.extend(check_vulnerabilities(ip, open_ports))

#         generate_nessus_report([device["ipaddress"] for device in devices], open_ports_result, vulnerabilities)
#         messagebox.showinfo("Success", "Scanning and report generation completed!")
#     except Exception as e:
#         messagebox.showerror("Error", str(e))

# # GUI Setup
# root = tk.Tk()
# root.title("Nessus-Style Vulnerability Scanner")
# root.geometry("600x400")
# root.configure(bg="#f0f0f0")

# file_label = tk.Label(root, text="Upload File (Excel/CSV):", font=("Arial", 12), bg="#f0f0f0")
# file_label.pack(pady=5, anchor="w", padx=20)

# file_frame = tk.Frame(root, bg="#f0f0f0")
# file_frame.pack(pady=5, padx=20, fill="x")

# file_entry = tk.Entry(file_frame, font=("Arial", 12), width=40)
# file_entry.pack(side="left", fill="x", expand=True)
# file_button = tk.Button(file_frame, text="Browse", font=("Arial", 10), command=upload_file)
# file_button.pack(side="right")

# submit_button = tk.Button(root, text="Scan Now", font=("Arial", 14), bg="#4CAF50", fg="white", command=scan_now)
# submit_button.pack(pady=20)

# root.mainloop()

import socket
import asyncio
import pandas as pd
import json
from datetime import datetime
from tkinter import filedialog, messagebox
import tkinter as tk
from xlsxwriter import Workbook
from docx import Document

# Asynchronous Port Scanning
async def scan_port(ip, port, semaphore):
    """Scans a single port asynchronously."""
    async with semaphore:
        try:
            reader, writer = await asyncio.open_connection(ip, port)
            writer.close()
            await writer.wait_closed()
            return {"ip": ip, "port": port, "status": "Open"}
        except:
            return {"ip": ip, "port": port, "status": "Closed"}

async def scan_port_range(ip, port_range, max_concurrent_tasks=100):
    """Scans a range of ports asynchronously with a task limit."""
    semaphore = asyncio.Semaphore(max_concurrent_tasks)
    tasks = [scan_port(ip, port, semaphore) for port in port_range]
    return await asyncio.gather(*tasks)

def divide_ports(start_port, end_port, chunk_size):
    """Divides the port range into smaller chunks."""
    return [range(i, min(i + chunk_size, end_port + 1)) for i in range(start_port, end_port + 1, chunk_size)]

# Vulnerability Check
def check_vulnerabilities(ip, open_ports):
    """Checks for vulnerabilities on open ports."""
    vulnerabilities = []
    risk_scores = {
        21: ("FTP Insecure Transmission", "CVE-1999-0497", 8, "High"),
        22: ("SSH Weak Configurations", "CVE-2018-15473", 5, "Medium"),
        23: ("Telnet Insecure Protocol", "CVE-1999-0619", 9, "Critical"),
        80: ("HTTP Unencrypted Traffic", "CVE-2016-9244", 6, "Medium"),
        443: ("HTTPS Weak Configurations", "CVE-2014-3566", 6, "Medium"),
    }

    for port in open_ports:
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

# Report Generation
def generate_nessus_report(ips, open_ports, vulnerabilities):
    """Generates reports in JSON, DOCX, and XLSX formats."""
    report = {
        "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "targets": ips,
        "open_ports": open_ports,
        "vulnerabilities": vulnerabilities
    }

    # JSON Report
    with open("vulnerability_report.json", "w") as f:
        json.dump(report, f, indent=4)
    print("Report saved as vulnerability_report.json")

    # DOCX Report
    doc = Document()
    doc.add_heading("Nessus-Style Vulnerability Report", level=1)
    doc.add_paragraph(f"Scan Time: {report['scan_time']}")
    doc.add_paragraph(f"Total Hosts Scanned: {len(ips)}")
    doc.add_paragraph(f"Total Open Ports: {len(open_ports)}")
    doc.add_paragraph(f"Total Vulnerabilities: {len(vulnerabilities)}")

    for ip in ips:
        doc.add_heading(f"Host: {ip}", level=2)
        open_ports_for_ip = [p for p in open_ports if p["ip"] == ip and p["status"] == "Open"]
        doc.add_heading("Open Ports", level=3)
        for port in open_ports_for_ip:
            doc.add_paragraph(f"Port {port['port']} - Status: {port['status']}")
        doc.add_heading("Vulnerabilities", level=3)
        for vuln in [v for v in vulnerabilities if v["ip"] == ip]:
            doc.add_paragraph(f"Port {vuln['port']}: {vuln['vuln_name']} (CVE: {vuln['cve']})")
            doc.add_paragraph(f"Description: {vuln['description']}")
            doc.add_paragraph(f"Solution: {vuln['solution']}")
            doc.add_paragraph(f"Risk Score: {vuln['cv_score']} - Risk Factor: {vuln['risk_factor']}")
    doc.save("vulnerability_report.docx")
    print("Report saved as vulnerability_report.docx")

    # XLSX Report
    workbook = Workbook("vulnerability_report.xlsx")
    worksheet = workbook.add_worksheet()
    headers = ["IP", "Port", "Vulnerability", "CVE", "Description", "Solution", "CV Score", "Risk Factor"]
    for col, header in enumerate(headers):
        worksheet.write(0, col, header)
    for row, vuln in enumerate(vulnerabilities, start=1):
        worksheet.write(row, 0, vuln['ip'])
        worksheet.write(row, 1, vuln['port'])
        worksheet.write(row, 2, vuln['vuln_name'])
        worksheet.write(row, 3, vuln['cve'])
        worksheet.write(row, 4, vuln['description'])
        worksheet.write(row, 5, vuln['solution'])
        worksheet.write(row, 6, vuln['cv_score'])
        worksheet.write(row, 7, vuln['risk_factor'])
    workbook.close()
    print("Report saved as vulnerability_report.xlsx")

# File Reading
def read_csv(file_path, selected_assets):
    """Reads a CSV or Excel file and filters devices based on selected assets."""
    if file_path.endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_path)
    elif file_path.endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")
    return df[df["devicetype"].isin(selected_assets)].to_dict(orient="records")

# GUI Setup
def upload_file():
    file_path = filedialog.askopenfilename(filetypes=[("Excel and CSV files", "*.xlsx;*.xls;*.csv")])
    if file_path:
        file_entry.delete(0, tk.END)
        file_entry.insert(0, file_path)

def scan_now():
    file_path = file_entry.get().strip()
    selected_assets = ["router"]

    if not file_path:
        messagebox.showwarning("Incomplete Form", "Please upload a file.")
        return

    try:
        devices = read_csv(file_path, selected_assets)
        open_ports_result = []
        for device in devices:
            ip = device["ipaddress"]
            print(f"Scanning {ip}...")
            port_chunks = divide_ports(1, 65535, 1000)
            for chunk in port_chunks:
                open_ports_result.extend(asyncio.run(scan_port_range(ip, chunk)))

        # Deduplicate and filter open ports
        unique_open_ports = {(p["ip"], p["port"]): p for p in open_ports_result if p["status"] == "Open"}
        open_ports_result = list(unique_open_ports.values())

        vulnerabilities = []
        for device in devices:
            ip = device["ipaddress"]
            open_ports = [p["port"] for p in open_ports_result if p["ip"] == ip]
            vulnerabilities.extend(check_vulnerabilities(ip, open_ports))

        generate_nessus_report([device["ipaddress"] for device in devices], open_ports_result, vulnerabilities)
        messagebox.showinfo("Success", "Scanning and report generation completed!")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# GUI Design
root = tk.Tk()
root.title("Nessus-Style Vulnerability Scanner")
root.geometry("600x400")
root.configure(bg="#f0f0f0")

file_label = tk.Label(root, text="Upload File (Excel/CSV):", font=("Arial", 12), bg="#f0f0f0")
file_label.pack(pady=5, anchor="w", padx=20)

file_frame = tk.Frame(root, bg="#f0f0f0")
file_frame.pack(pady=5, padx=20, fill="x")

file_entry = tk.Entry(file_frame, font=("Arial", 12), width=40)
file_entry.pack(side="left", fill="x", expand=True)
file_button = tk.Button(file_frame, text="Browse", font=("Arial", 10), command=upload_file)
file_button.pack(side="right")

submit_button = tk.Button(root, text="Scan Now", font=("Arial", 14), bg="#4CAF50", fg="white", command=scan_now)
submit_button.pack(pady=20)

root.mainloop()

import pandas as pd
import nmap

def scan_network(ip_range, host, password):
    scanner = nmap.PortScanner()
    scanner.scan(ip_range, arguments='-p 1-65535 --open -sV --script=banner')  # Added banner grabbing
    scan_results = []

    for ip in scanner.all_hosts():
        hostname = scanner[ip].hostname() if scanner[ip].hostname() else "Unknown"  # Extract hostname
        for proto in scanner[ip].all_protocols():
            for port in scanner[ip][proto].keys():
                service = scanner[ip][proto][port].get("name", "Unknown Service")
                version = scanner[ip][proto][port].get("version", "Unknown Version")
                banner = scanner[ip][proto][port].get("product", "Unknown Banner")  # Extract banner info
                
                scan_results.append({
                    "IP": ip,
                    "Hostname": hostname,  # Add hostname
                    "Port": port,
                    "Service": service,
                    "Service Version": version,
                    "Banner": banner  # Include banner info
                })
    
    print(scan_results)
    return scan_results

def match_cve(scan_results, cve_csv_path):
    cve_data = pd.read_csv(cve_csv_path)
    matched_results = []

    for scan in scan_results:
        matched_cves = cve_data[cve_data["summary"].str.contains(scan["Service"], case=False, na=False)]

        for _, cve in matched_cves.iterrows():
            matched_results.append({
                "IP": scan["IP"],
                "Hostname": scan["Hostname"],  # Include hostname in CVE matching results
                "Port": scan["Port"],
                "Service": scan["Service"],
                "Service Version": scan["Service Version"],
                "Banner": scan["Banner"],  # Include banner info in CVE results
                "CVE": cve["Unnamed: 0"],
                "CVSS Score": cve["cvss"],
                "Description": cve["summary"],
                "Risk Factor": "High" if cve["cvss"] >= 7 else "Medium" if cve["cvss"] >= 4 else "Low",
                "Solution": "Patch or update software"
            })
            
    return matched_results


# def generate_excel_report(matched_results, output_file):
#     df = pd.DataFrame(matched_results)
#     df.to_excel(output_file, index=False)
#     print(f"Report saved as {output_file}")

# Example usage:
# scan_results = scan_network("192.168.1.0/24")
# matched_cves = match_cve(scan_results, "cve.csv")
# generate_excel_report(matched_cves, "vulnerability_report.xlsx")


# import requests
# import nmap

# # Replace with your VulDB API Key
# VULDB_API_KEY = "582a31e67565cca994d584bb2eb3a519"
# VULDB_API_URL = "https://vuldb.com/?api"

# def get_cve_vuldb(query):
#     """
#     Fetch real-time CVE details from VulDB API using a service name or port number.
    
#     Args:
#         query (str): The service name (e.g., "ssh") or port number (e.g., "22").

#     Returns:
#         list: List of vulnerabilities related to the service or port.
#     """
#     try:
#         headers = {"X-VulDB-APIKey": VULDB_API_KEY}
#         params = {"search": query}  # Search by port or service name

#         response = requests.get(VULDB_API_URL, headers=headers, params=params,)
#         data = response.json()
#         print(data)

#         vulnerabilities = []
#         for item in data.get("result", []):
#             print(data.get("result"))
#             vulnerabilities.append({
#                 "CVE": item.get("entry", "N/A"),
#                 # "Description": item.get("summary", "No description available"),
#                 # "Solution": item.get("solution", "Check vendor patches"),
#                 # "CV Score": item.get("cvss", "N/A"),
#                 # "Risk Factor": item.get("risk", "Unknown"),
#             })
        
#         return vulnerabilities if vulnerabilities else [{"CVE": "N/A", "Description": "No data found"}]

#     except Exception as e:
#         print(f"Error fetching CVE data from VulDB: {e}")
#         return [{"CVE": "N/A", "Description": "API Error", "Solution": "Try again later", "CV Score": "N/A", "Risk Factor": "Unknown"}]


# async def scan_router(ip, host, password):
#     """
#     Scans a router for open ports, detects services, and fetches vulnerabilities.

#     Args:
#         ip (str): Target IP address.

#     Returns:
#         list: List of vulnerabilities found.
#     """
#     scanner = nmap.PortScanner()

#     try:
#         # Scan open ports and detect services
#         scanner.scan(ip, arguments='-p 1-1000 --open -sV')

#         results = []

#         if ip in scanner.all_hosts():
#             for proto in scanner[ip].all_protocols():
#                 for port in scanner[ip][proto].keys():
#                     service = scanner[ip][proto][port].get("name", "Unknown Service")
#                     version = scanner[ip][proto][port].get("version", "Unknown Version")

#                     # Fetch vulnerabilities by both service name and port number
#                     cve_details_service = get_cve_vuldb(service)
#                     # cve_details_port = get_cve_vuldb(str(port))

#                     # Combine results
#                     # cve_details = cve_details_service + cve_details_port
#                     cve_details = cve_details_service
#                     print(cve_details)
#                     for cve in cve_details:
#                         results.append({
#                             "IP": ip,
#                             "Port": port,
#                             "Service": service,
#                             "Service Version": version,
#                             "CVE": cve["CVE"],
#                             # "Description": cve["Description"],
#                             # "Solution": cve["Solution"],
#                             # "CV Score": cve["CV Score"],
#                             # "Risk Factor": cve["Risk Factor"],
#                         })

#         return results

#     except Exception as e:
#         print(f"Error scanning {ip}: {e}")
#         return []


# import nmap
# from scripts.get_cve_data import get_cve_details

# async def scan_router(ip, username, password):
#     """
#     Scans the router for open ports, service versions, OS details, and vulnerabilities.

#     Args:
#         ip (str): The IP address of the router.
#         username (str): Username for authentication (if needed).
#         password (str): Password for authentication (if needed).

#     Returns:
#         list: List of vulnerabilities in the specified format.
#     """
#     scanner = nmap.PortScanner()

#     try:
#         # Scan the target IP for open ports, service versions, and OS details
#         scanner.scan(ip, arguments='-p 1-65535 --open -sV -O')

#         results = []

#         if ip in scanner.all_hosts():
#             os_guess = scanner[ip].get("osmatch", [{}])[0].get("name", "Unknown OS")  # Extract OS info

#             for proto in scanner[ip].all_protocols():
#                 ports = scanner[ip][proto].keys()

#                 for port in ports:
#                     service = scanner[ip][proto][port].get("name", "Unknown Service")
#                     version = scanner[ip][proto][port].get("version", "Unknown Version")

#                     cve_details = get_cve_details(port)

#                     for cve in cve_details:
#                         results.append({
#                             "IP": ip,
#                             "Port": port,
#                             "Service": service,
#                             "Service Version": version,
#                             "OS": os_guess,
#                             "Vulnerability": cve["Description"],
#                             "CVE": cve["CVE"],
#                             "Description": cve["Description"],
#                             "Solution": cve["Solution"],
#                             "CV Score": cve["CV Score"],
#                             "Risk Factor": cve["Risk Factor"],
#                         })

#         return results

#     except Exception as e:
#         print(f"Error scanning {ip}: {e}")
#         return []

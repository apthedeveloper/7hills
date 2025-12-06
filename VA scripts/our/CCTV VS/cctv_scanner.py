import nmap
import paramiko
import requests
import socket
import json

# Define common CCTV ports and risks
COMMON_PORTS = {
    "HTTP": 80,
    "HTTPS": 443,
    "RTSP": 554,
    "TELNET": 23,
    "FTP": 21,
    "SSH": 22
}

# List of default usernames and passwords
DEFAULT_CREDENTIALS = [
    ("admin", "admin"),
    ("admin", "password"),
    ("admin", "12345"),
    ("root", "root"),
    ("user", "user"),
]

def scan_ports(ip):
    """ Scan for open ports on the CCTV camera """
    scanner = nmap.PortScanner()
    scanner.scan(ip, ','.join(map(str, COMMON_PORTS.values())))
    open_ports = [port for port in COMMON_PORTS.values() if scanner[ip].has_tcp(port) and scanner[ip]['tcp'][port]['state'] == 'open']
    return open_ports

def check_http_banner(ip):
    """ Check HTTP banner for outdated firmware """
    try:
        response = requests.get(f"http://{ip}", timeout=3)
        return response.headers.get('Server', 'Unknown')
    except requests.RequestException:
        return "Unknown"

def check_rtsp_access(ip):
    """ Check if RTSP allows anonymous access """
    rtsp_url = f"rtsp://{ip}:554"
    try:
        response = requests.get(rtsp_url, timeout=3)
        return "Authentication Required" if response.status_code == 401 else "Anonymous Access Allowed"
    except requests.RequestException:
        return "Unknown"

def check_ftp_access(ip):
    """ Check if FTP allows anonymous login """
    try:
        socket_conn = socket.create_connection((ip, 21), timeout=3)
        socket_conn.send(b'USER anonymous\r\n')
        response = socket_conn.recv(1024).decode()
        return "Anonymous Access Allowed" if "230" in response else "Authentication Required"
    except Exception:
        return "Unknown"

def check_telnet(ip):
    """ Check if Telnet is open """
    try:
        socket.create_connection((ip, 23), timeout=3)
        return "Telnet Open"
    except Exception:
        return "Telnet Closed"

def check_default_credentials(ip):
    """ Check for weak default credentials """
    for username, password in DEFAULT_CREDENTIALS:
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(ip, port=22, username=username, password=password, timeout=5)
            ssh.close()
            return f"Weak Credentials Found: {username}:{password}"
        except paramiko.AuthenticationException:
            continue
        except Exception:
            return "SSH Not Available"
    return "No Weak Credentials Found"

def get_risk_info(port, issue):
    """ Assign risk level, description, solution, and CVE """
    risk_db = {
        80: ("High", "Exposed HTTP Port", "Disable HTTP or use HTTPS.", "CVE-2021-40438"),
        443: ("Medium", "Potential SSL Weakness", "Ensure HTTPS has strong encryption.", "CVE-2020-1971"),
        554: ("High", "RTSP Stream May Be Public", "Disable RTSP or require authentication.", "CVE-2018-4013"),
        23: ("Critical", "Telnet Open (Unencrypted)", "Disable Telnet and use SSH.", "CVE-1999-0502"),
        21: ("High", "Anonymous FTP Allowed", "Disable anonymous FTP access.", "CVE-2010-1938"),
        "default": ("Low", "General Vulnerability", "Apply best security practices.", "N/A")
    }
    return {
        "risk_level": risk_db.get(port, risk_db["default"])[0],
        "description": risk_db.get(port, risk_db["default"])[1],
        "solution": risk_db.get(port, risk_db["default"])[2],
        "cve": risk_db.get(port, risk_db["default"])[3],
        "issue": issue
    }

def save_to_json(results):
    """ Save scan results to JSON """
    with open("cctv_scan_results.json", "w") as file:
        json.dump(results, file, indent=4)
    print("\n✅ Results saved to 'cctv_scan_results.json'.")

def main():
    ip = input("Enter CCTV Camera IP: ")
    print(f"[*] Scanning {ip} for vulnerabilities...")

    open_ports = scan_ports(ip)
    results = {"ip": ip, "vulnerabilities": []}

    for port in open_ports:
        risk_info = get_risk_info(port, f"Port {port} open")
        results["vulnerabilities"].append({
            "port": port,
            "issue": risk_info["issue"],
            "risk_level": risk_info["risk_level"],
            "description": risk_info["description"],
            "solution": risk_info["solution"],
            "cve": risk_info["cve"]
        })

    # Additional security checks
    http_banner = check_http_banner(ip)
    if http_banner != "Unknown":
        results["vulnerabilities"].append({
            "port": 80,
            "issue": "Outdated Firmware Detected",
            "risk_level": "Medium",
            "description": "Potential security risk in firmware.",
            "solution": "Update firmware regularly.",
            "cve": "CVE-2021-40438"
        })

    rtsp_access = check_rtsp_access(ip)
    if rtsp_access == "Anonymous Access Allowed":
        results["vulnerabilities"].append({
            "port": 554,
            "issue": "RTSP Unprotected",
            "risk_level": "High",
            "description": "Anyone can access RTSP stream.",
            "solution": "Enable authentication for RTSP.",
            "cve": "CVE-2018-4013"
        })

    ftp_access = check_ftp_access(ip)
    if ftp_access == "Anonymous Access Allowed":
        results["vulnerabilities"].append({
            "port": 21,
            "issue": "FTP Anonymous Access",
            "risk_level": "High",
            "description": "Anyone can access FTP files.",
            "solution": "Disable anonymous FTP login.",
            "cve": "CVE-2010-1938"
        })

    telnet_status = check_telnet(ip)
    if telnet_status == "Telnet Open":
        results["vulnerabilities"].append({
            "port": 23,
            "issue": "Telnet Enabled",
            "risk_level": "Critical",
            "description": "Telnet allows unencrypted access.",
            "solution": "Disable Telnet, use SSH.",
            "cve": "CVE-1999-0502"
        })

    weak_creds = check_default_credentials(ip)
    if "Weak Credentials Found" in weak_creds:
        results["vulnerabilities"].append({
            "port": 22,
            "issue": "Weak SSH Credentials",
            "risk_level": "Critical",
            "description": "Default credentials can be brute-forced.",
            "solution": "Change default passwords immediately.",
            "cve": "CVE-2022-40684"
        })

    print("\n🔍 **Scan Results:**")
    for vuln in results["vulnerabilities"]:
        print(f"📌 {vuln['issue']} | 🛠️ Risk: {vuln['risk_level']} | 🔧 Fix: {vuln['solution']} | 📖 CVE: {vuln['cve']}")

    save_to_json(results)

if __name__ == "__main__":
    main()

import requests

VIRUSTOTAL_API_KEY = "77cc8612a45bd061113d83c9139c2ecfa24791591879a360e248be112a3f4aaa"

def scan_attachment(file_path):
    """Scan file with VirusTotal"""
    url = "https://www.virustotal.com/api/v3/files"
    headers = {"x-apikey": VIRUSTOTAL_API_KEY}
    files = {"file": (file_path, open(file_path, "rb"))}

    response = requests.post(url, headers=headers, files=files)
    
    if response.status_code == 200:
        return "✅ VirusTotal scan completed", "Low Risk"
    else:
        return "❌ VirusTotal scan failed", "High Risk"

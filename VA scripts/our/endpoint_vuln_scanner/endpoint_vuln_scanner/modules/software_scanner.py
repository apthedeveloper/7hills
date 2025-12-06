from .utils import run_powershell

def scan_installed_software():
    print("[+] Scanning for installed software...")
    cmd = "Get-WmiObject -Class Win32_Product | Select-Object Name, Version"
    output = run_powershell(cmd)
    return output.splitlines()
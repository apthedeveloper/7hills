from .utils import run_powershell

def check_antivirus_status():
    print("[+] Checking antivirus status...")
    cmd = "Get-MpComputerStatus | Select-Object AMServiceEnabled, AntispywareEnabled, RealTimeProtectionEnabled"
    output = run_powershell(cmd)
    return output
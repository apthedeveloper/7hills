from .utils import run_powershell

def detect_misconfigurations():
    print("[+] Detecting security misconfigurations...")

    firewall_status = run_powershell("Get-NetFirewallProfile | Format-Table Name, Enabled")
    update_service = run_powershell("Get-Service -Name wuauserv | Select-Object -Property Status")
    guest_account = run_powershell("Get-LocalUser -Name Guest | Select-Object -Property Enabled")
    uac_status = run_powershell("Get-ItemProperty -Path HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System -Name EnableLUA")

    output = "=== Misconfigurations ===\n"
    output += firewall_status + "\n"
    output += "Windows Update Service Status: " + update_service + "\n"
    output += "Guest Account Enabled: " + guest_account + "\n"
    output += "User Account Control (UAC): " + ("Enabled" if "1" in uac_status else "Disabled") + "\n"

    return output
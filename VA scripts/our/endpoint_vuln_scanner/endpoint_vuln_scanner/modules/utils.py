import subprocess

def run_powershell(cmd):
    result = subprocess.run(["powershell", "-Command", cmd], capture_output=True, text=True)
    return result.stdout.strip()
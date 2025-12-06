import paramiko
import requests
import socket
import asyncio
import json
import telnetlib3
import time
import winrm
from concurrent.futures import ThreadPoolExecutor
from pysnmp.hlapi.v3arch.asyncio import get_cmd, SnmpEngine, CommunityData, UdpTransportTarget, ContextData, ObjectType, ObjectIdentity
from utils.constants.constants import REPORT_PATH

def save_report(data, filename="scan_report.json"):
    """Saves scan results to JSON file."""
    with open(REPORT_PATH+filename, "w") as f:
        json.dump(data, f, indent=4)

def banner_grab(host, port):
    """Performs banner grabbing on open ports."""
    try:
        s = socket.socket()
        s.settimeout(5)
        s.connect((host, port))
        banner = s.recv(1024).decode().strip()
        s.close()
        return banner
    except Exception:
        return None


async def snmp_scan(target):
    """Scans for SNMP services."""
    try:
        transport_target = await UdpTransportTarget.create((target, 161))
        result = await get_cmd(
            SnmpEngine(),
            CommunityData('public', mpModel=1),
            transport_target,
            ContextData(),
            ObjectType(ObjectIdentity('1.3.6.1.2.1.1.1.0'))
        )
        errorIndication, errorStatus, _, varBinds = result
        if errorIndication or errorStatus:
            return None
        else:
            return [str(varBind) for varBind in varBinds]
    except Exception:
        return None

async def telnet_scan(target):
    """Checks for open Telnet services."""
    try:
        reader, writer = await telnetlib3.open_connection(target, port=23)
        response = await reader.read(100)
        writer.close()
        return response.strip()
    except Exception:
        return None


def authorized_scan_ssh(target, username, password):
    """Performs an SSH scan with retry handling."""
    retry_count = 0
    max_retries = 3

    while retry_count < max_retries:
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(target, username=username, password=password, timeout=10)

            commands = ["uname -a", "whoami", "netstat -tulnp", "ps aux --sort=-%mem | head -10"]
            results = {}
            for cmd in commands:
                stdin, stdout, stderr = ssh.exec_command(cmd)
                results[cmd] = stdout.read().decode()
            ssh.close()
            return results
        except (paramiko.AuthenticationException, paramiko.SSHException, TimeoutError) as e:
            print(f"[-] SSH Scan Failed: {e}")
            retry_count += 1
            time.sleep(5)  # Wait before retrying
    return None

def authorized_scan_winrm(target, username, password):
    """Performs a Windows WinRM scan."""
    try:
        session = winrm.Session(target, auth=(username, password), timeout=30)
        commands = ["systeminfo", "whoami", "tasklist", "netstat -ano"]
        results = {}
        for cmd in commands:
            result = session.run_cmd(cmd)
            results[cmd] = result.std_out.decode()
        return results
    except Exception as e:
        print(f"[-] WinRM Scan Failed: {e}")
        return None


def run_scans(target, username=None, password=None):
    """Runs all vulnerability scans and saves results."""
    scan_results = {"target": target, "scans": {}}


    scan_results["scans"]["snmp"] = asyncio.run(snmp_scan(target))
    scan_results["scans"]["telnet"] = asyncio.run(telnet_scan(target))

    if username and password:
        scan_results["scans"]["ssh"] = authorized_scan_ssh(target, username, password)
        scan_results["scans"]["winrm"] = authorized_scan_winrm(target, username, password)

    save_report(scan_results)
    return scan_results

if __name__ == "__main__":
    target = "192.168.50.1"
    username = "admin"
    password = "pfsense"

    results = run_scans(target, username, password)
    print(json.dumps(results, indent=4))

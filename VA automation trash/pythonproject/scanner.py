import asyncio
from utils import divide_ports, scan_port_range

def scan_assets(devices):
    """Scans assets asynchronously and returns scan results."""
    results = []
    for device in devices:
        ip = device["ipaddress"]
        port_chunks = divide_ports(1, 65535, 1000)
        for chunk in port_chunks:
            results.extend(asyncio.run(scan_port_range(ip, chunk)))
    return results

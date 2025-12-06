from router_script import check_vulnerabilities
import asyncio
import pandas as pd
from datetime import datetime


def read_csv(file_path, selected_assets):
    """Reads a CSV or Excel file and filters devices based on selected assets."""
    if file_path.endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_path)
    elif file_path.endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")

    filtered_devices = df[df["devicetype"].isin(selected_assets)]
    return filtered_devices.to_dict(orient="records")

# Function to scan a single port asynchronously
async def scan_port(ip, port):
    try:
        reader, writer = await asyncio.open_connection(ip, port)
        writer.close()
        await writer.wait_closed()
        return {"ip": ip, "port": port, "status": "Open"}
    except Exception:
        return {"ip": ip, "port": port, "status": "Closed"}

# Function to scan a range of ports asynchronously
async def scan_port_range(ip, port_range):
    tasks = [scan_port(ip, port) for port in port_range]
    return await asyncio.gather(*tasks)

# Function to divide ports into chunks
def divide_ports(start_port, end_port, chunk_size):
    return [range(i, min(i + chunk_size, end_port + 1)) for i in range(start_port, end_port + 1, chunk_size)]

# Function to scan devices

def scan_assets(devices):
    """Scans assets asynchronously and returns scan results."""
    results = []
    for device in devices:
        ip = device["ipaddress"]
        port_chunks = divide_ports(1, 65535, 1000)
        for chunk in port_chunks:
            results.extend(asyncio.run(scan_port_range(ip, chunk)))
    return results


# # import pandas as pd

# # def read_csv(file_path, selected_assets):
# #     """Reads a CSV or Excel file and filters devices based on selected assets."""
# #     if file_path.endswith((".xlsx", ".xls")):
# #         df = pd.read_excel(file_path)
# #     elif file_path.endswith(".csv"):
# #         df = pd.read_csv(file_path)
# #     else:
# #         raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")

# #     filtered_devices = df[df["devicetype"].isin(selected_assets)]
# #     return filtered_devices.to_dict(orient="records")


# import asyncio
# import pandas as pd
# from datetime import datetime


# def read_csv(file_path, selected_assets):
#     """Reads a CSV or Excel file and filters devices based on selected assets."""
#     if file_path.endswith((".xlsx", ".xls")):
#         df = pd.read_excel(file_path)
#     elif file_path.endswith(".csv"):
#         df = pd.read_csv(file_path)
#     else:
#         raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")

#     filtered_devices = df[df["devicetype"].isin(selected_assets)]
#     return filtered_devices.to_dict(orient="records")

# # Function to scan a single port asynchronously
# async def scan_port(ip, port):
#     try:
#         reader, writer = await asyncio.open_connection(ip, port)
#         writer.close()
#         await writer.wait_closed()
#         return {"ip": ip, "port": port, "status": "Open"}
#     except Exception:
#         return {"ip": ip, "port": port, "status": "Closed"}

# # Function to scan a range of ports asynchronously
# async def scan_port_range(ip, port_range):
#     tasks = [scan_port(ip, port) for port in port_range]
#     return await asyncio.gather(*tasks)

# # Function to divide ports into chunks
# def divide_ports(start_port, end_port, chunk_size):
#     return [range(i, min(i + chunk_size, end_port + 1)) for i in range(start_port, end_port + 1, chunk_size)]

# # Function to scan devices
# def scan_assets(devices):
#     """Scans assets asynchronously and returns scan results."""
#     results = []
#     for device in devices:
#         ip = device["ipaddress"]
#         port_chunks = divide_ports(70, 90, 10)
#         for chunk in port_chunks:
#             print(chunk)
#             results.extend(asyncio.run(scan_port_range(ip, chunk)))
#     return results

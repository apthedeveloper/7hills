
from scripts.router_scanner import scan_router

async def process_nodes(nodes):
    """Processes all nodes of a specific nodetype."""
    results = []  # To store the results for this nodetype

    for node in nodes:
        ip = node["ipaddress"]
        host = node["host"]
        password = node["password"]

        # Process the node and append the result
        print('working on IP: ', ip)
        result = await scan_router(ip, host, password)
        results.append(result)

    return result
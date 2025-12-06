
from scripts.router_scanner import scan_network, match_cve

async def process_nodes(nodes):
    """Processes all nodes of a specific nodetype."""
    results = []  # To store the results for this nodetype

    for node in nodes:
        ip = node["ipaddress"]
        host = node["host"]
        password = node["password"]

        # Process the node and append the result
        print('working on IP: ', ip)
        netwrok_result =  scan_network(ip, host, password)
        # netwrok_result =  [{'IP': '192.168.29.1', 'Port': 80, 'Service': 'http', 'Service Version': ''}, {'IP': '192.168.29.1', 'Port': 443, 'Service': 'http', 'Service Version': ''}, {'IP': '192.168.29.1', 'Port': 1900, 'Service': 'upnp', 'Service Version': ''}, {'IP': '192.168.29.1', 'Port': 2872, 'Service': 'upnp', 'Service Version': ''}, {'IP': '192.168.29.1', 'Port': 5068, 'Service': 'sip', 'Service Version': ''}, {'IP': '192.168.29.1', 'Port': 7443, 'Service': 'oracleas-https', 'Service Version': ''}, {'IP': '192.168.29.1', 'Port': 8080, 'Service': 'http-proxy', 'Service Version': ''}, {'IP': '192.168.29.1', 'Port': 8443, 'Service': 'https-alt', 'Service Version': ''}, {'IP': '192.168.29.1', 'Port': 54321, 'Service': 'unknown', 'Service Version': ''}, {'IP': '192.168.43.1', 'Port': 53, 'Service': 'domain', 'Service Version': '2.51'} ]
        result =  match_cve(netwrok_result, "controller/cve.csv")
        results.append(result)
    return result
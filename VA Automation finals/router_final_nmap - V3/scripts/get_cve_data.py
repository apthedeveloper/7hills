
def get_cve_details(port):
    """
    Fetch CVE details for a given port.
    You can replace this with a more robust CVE-fetching API or logic.
    """
    # This is a placeholder for an actual CVE data source.
    cve_data = {
        22: [
            {"CVE": "CVE-2020-12345", "Description": "OpenSSH vulnerability", "Solution": "Update OpenSSH to the latest version", "CV Score": "7.5", "Risk Factor": "High"},
        ],
        80: [
            {"CVE": "CVE-2021-67890", "Description": "HTTP server buffer overflow", "Solution": "Apply the latest HTTP server patch", "CV Score": "9.0", "Risk Factor": "Critical"},
        ],
     
    }
    return cve_data.get(port, [{"CVE": "N/A", "Description": "Unknown", "Solution": "Investigate and secure the service or close the port if unnecessary", "CV Score": 5.0, "Risk Factor": "Medium"}])
import binwalk

def scan_firmware(firmware_path):
    try:
        results = []
        for module in binwalk.scan(firmware_path, signature=True, quiet=True):
            for result in module.results:
                results.append(f"Offset: {result.offset}, Description: {result.description}")
        return "\n".join(results) if results else "No anomalies detected."
    except Exception as e:
        return f"Binwalk Error: {str(e)}"

import datetime
import json

def save_json(result, nodetype):
    """Generate a JSON report."""
    report = {
        "scan_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "node_type": nodetype,
        "results": result
    }
    filename = f"{nodetype}_report.json"
    with open("Reports/" + filename, "w") as f:
        json.dump(report, f, indent=4)
    print(f"Report saved as {filename}")
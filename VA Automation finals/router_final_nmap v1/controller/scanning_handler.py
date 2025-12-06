import asyncio
from controller.process_nodes import process_nodes
from utils.report_generator.report_generator import generate_reports

# Main function to process the entire dataframe
def start_scan(dataframe):
    """Processes the entire dataframe and generates reports for each nodetype."""
    loop = asyncio.get_event_loop()
    
    for entry in dataframe:
        nodename = entry["nodename"]
        nodes = entry["data"]

        print(f"Processing nodetype: {nodename}")
        result = loop.run_until_complete(process_nodes(nodes))

        # generatereport
        generate_reports(result, nodename)



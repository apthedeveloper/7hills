import os
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

def save_xlsx(result, nodetype):
    """Generate an XLSX vulnerability report."""
    directory = "Reports"
    filename = f"{nodetype}_report.xlsx"
    filepath = os.path.join(directory, filename)

    # Ensure the "Reports" directory exists
    os.makedirs(directory, exist_ok=True)

    # Create workbook and sheet
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Vulnerability Report"

    # Define headers
    headers = ["IP", "Hostname", "Port", "Service", "Banner", 
               "CVE", "CVSS Score", "Risk Factor", "Description", "Solution"]

    # Write headers
    for col, header in enumerate(headers, start=1):
        sheet.cell(row=1, column=col, value=header)

    # Write data
    for row_index, entry in enumerate(result, start=2):
        sheet.cell(row=row_index, column=1, value=entry.get("IP", "N/A"))
        sheet.cell(row=row_index, column=2, value=entry.get("Hostname", "Unknown"))
        sheet.cell(row=row_index, column=3, value=entry.get("Port", "N/A"))
        sheet.cell(row=row_index, column=4, value=entry.get("Service", "Unknown"))
        sheet.cell(row=row_index, column=5, value=entry.get("Banner", "Unknown"))
        sheet.cell(row=row_index, column=6, value=entry.get("CVE", "N/A"))
        sheet.cell(row=row_index, column=7, value=entry.get("CVSS Score", "N/A"))
        sheet.cell(row=row_index, column=8, value=entry.get("Risk Factor", "Low"))
        sheet.cell(row=row_index, column=9, value=entry.get("Description", "No details"))
        sheet.cell(row=row_index, column=10, value=entry.get("Solution", "No solution provided"))

    # Adjust column width for readability
    for col in range(1, len(headers) + 1):
        sheet.column_dimensions[get_column_letter(col)].width = 20

    # Save workbook
    try:
        workbook.save(filepath)
        print(f"Report saved as {filepath}")
    except Exception as e:
        print(f"Error saving report: {e}")


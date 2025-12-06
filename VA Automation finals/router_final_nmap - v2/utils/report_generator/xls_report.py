from openpyxl import Workbook


def save_xlsx(result, nodetype):
    """Generate an XLSX report."""
    filename = f"{nodetype}_report.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Vulnerability Report"

    # Write headers
    headers = ["IP", "Port", "Service", "CVE", "CVSS Score",  "Risk Factor", "Description", "Solution",]
    for col, header in enumerate(headers, start=1):
        sheet.cell(row=1, column=col, value=header)

    # Write data
    for row_index, entry in enumerate(result, start=2):
        sheet.cell(row=row_index, column=1, value=entry['IP'])
        sheet.cell(row=row_index, column=2, value=entry['Port'])
        sheet.cell(row=row_index, column=3, value=entry['Service'])
        sheet.cell(row=row_index, column=4, value=entry['CVE'])
        sheet.cell(row=row_index, column=7, value=entry['CVSS Score'])
        sheet.cell(row=row_index, column=8, value=entry['Risk Factor'])
        sheet.cell(row=row_index, column=5, value=entry['Description'])
        sheet.cell(row=row_index, column=6, value=entry['Solution'])
    workbook.save("Reports/" + filename)
    print(f"Report saved as {filename}")

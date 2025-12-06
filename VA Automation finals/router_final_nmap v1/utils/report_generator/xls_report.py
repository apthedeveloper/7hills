from openpyxl import Workbook


def save_xlsx(result, nodetype):
    """Generate an XLSX report."""
    filename = f"{nodetype}_report.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Vulnerability Report"

    # Write headers
    headers = ["IP", "Port", "Vulnerability", "CVE", "Description", "Solution", "CV Score", "Risk Factor"]
    for col, header in enumerate(headers, start=1):
        sheet.cell(row=1, column=col, value=header)

    # Write data
    for row_index, entry in enumerate(result, start=2):
        sheet.cell(row=row_index, column=1, value=entry['IP'])
        sheet.cell(row=row_index, column=2, value=entry['Port'])
        sheet.cell(row=row_index, column=3, value=entry['Vulnerability'])
        sheet.cell(row=row_index, column=4, value=entry['CVE'])
        sheet.cell(row=row_index, column=5, value=entry['Description'])
        sheet.cell(row=row_index, column=6, value=entry['Solution'])
        sheet.cell(row=row_index, column=7, value=entry['CV Score'])
        sheet.cell(row=row_index, column=8, value=entry['Risk Factor'])
    workbook.save("Reports/" + filename)
    print(f"Report saved as {filename}")

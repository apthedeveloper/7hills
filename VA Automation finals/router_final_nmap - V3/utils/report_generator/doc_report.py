import datetime
from docx import Document


def save_docx(result, nodetype):
    """Generate a DOCX report."""
    filename = f"{nodetype}_report.docx"
    doc = Document()
    doc.add_heading(f"{nodetype.capitalize()} Vulnerability Report", level=1)
    doc.add_paragraph(f"Scan Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    for entry in result:
        doc.add_heading(f"Host: {entry['IP']}", level=2)
        doc.add_heading("Port Information", level=3)
        doc.add_paragraph(f"Port: {entry['Port']}")
        doc.add_paragraph(f"Vulnerability: {entry['Vulnerability']}")
        doc.add_paragraph(f"CVE: {entry['CVE']}")
        doc.add_paragraph(f"Description: {entry['Description']}")
        doc.add_paragraph(f"Solution: {entry['Solution']}")
        doc.add_paragraph(f"CV Score: {entry['CV Score']} - Risk Factor: {entry['Risk Factor']}")
    doc.save("Reports/" + filename)
    print(f"Report saved as {filename}")

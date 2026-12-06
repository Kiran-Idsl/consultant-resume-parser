
from docx import Document


def extract_docx_text(file_path):

    document = Document(file_path)

    text = ""

    for paragraph in document.paragraphs:

        text += paragraph.text + "\n"

    # Extract text from tables too
    for table in document.tables:

        for row in table.rows:

            for cell in row.cells:

                text += cell.text + "\n"

    return text

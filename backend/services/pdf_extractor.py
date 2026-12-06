
import fitz


def extract_pdf_text(file_path):

    text = ""

    pdf_document = fitz.open(file_path)

    for page in pdf_document:

        text += page.get_text()

    pdf_document.close()

    return text

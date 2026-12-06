
import os
import tempfile

from fastapi import APIRouter, UploadFile, File, HTTPException

from services.pdf_extractor import extract_pdf_text
from services.docx_extractor import extract_docx_text
from services.resume_parser import parse_resume_text

router = APIRouter()

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("/api/resume/parse")
async def parse_resume(file: UploadFile = File(...)):

    filename = file.filename or ""
    extension = os.path.splitext(filename)[1].lower()

    if extension not in [".pdf", ".docx"]:

        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail="Maximum file size allowed is 5 MB"
        )

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:

            temp_file.write(content)
            temp_path = temp_file.name

        if extension == ".pdf":

            extracted_text = extract_pdf_text(temp_path)

        else:

            extracted_text = extract_docx_text(temp_path)

        if not extracted_text.strip():

            raise HTTPException(
                status_code=422,
                detail="No readable text found in resume. Scanned PDFs may require OCR."
            )

        consultant_data = parse_resume_text(extracted_text)

        return {
            "message": "Resume parsed successfully",
            "data": consultant_data
        }

    except HTTPException:
        raise

    except Exception:

        raise HTTPException(
            status_code=422,
            detail="Unable to read this resume. Please check the file format."
        )

    finally:

        if temp_path and os.path.exists(temp_path):

            os.remove(temp_path)

        await file.close()

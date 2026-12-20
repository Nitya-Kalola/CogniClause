from io import BytesIO

import fitz
from docx import Document
from fastapi import HTTPException, UploadFile

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 100

async def extract_text(file: UploadFile) -> str:
    """
    Extract text from PDF or DOCX files.
    """

    file_bytes = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File must be 10 MB or smaller.")

    filename = (file.filename or "").lower()

    # ----------- PDF -----------
    if filename.endswith(".pdf"):
        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            if len(doc) > MAX_PDF_PAGES:
                raise HTTPException(status_code=413, detail="PDF must contain 100 pages or fewer.")
            return "\n".join(page.get_text() for page in doc).strip()
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=400, detail="The PDF could not be read.") from exc

    # ----------- DOCX -----------
    if filename.endswith(".docx"):
        try:
            doc = Document(BytesIO(file_bytes))
            return "\n".join(para.text for para in doc.paragraphs).strip()
        except Exception as exc:
            raise HTTPException(status_code=400, detail="The DOCX file could not be read.") from exc

    raise HTTPException(status_code=415, detail="Only PDF and DOCX files are supported.")

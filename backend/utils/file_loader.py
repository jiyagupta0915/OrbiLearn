import fitz  # PyMuPDF
import docx
import io

async def extract_text(file):
    filename = file.filename.lower()
    content = await file.read()  # Async read for UploadFile

    if filename.endswith(".txt"):
        return content.decode('utf-8')

    elif filename.endswith(".pdf"):
        pdf_doc = fitz.open(stream=content, filetype="pdf")
        return "\n".join([page.get_text() for page in pdf_doc])

    elif filename.endswith(".docx"):
        doc_file = io.BytesIO(content)
        doc = docx.Document(doc_file)
        return "\n".join([para.text for para in doc.paragraphs])

    else:
        raise ValueError("Unsupported file type")
